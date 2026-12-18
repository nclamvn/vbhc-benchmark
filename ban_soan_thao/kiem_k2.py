"""Cổng nghiệm thu K2 của Bàn soạn thảo: máy chủ trong máy, hàng đợi, nhật ký, giao diện.
  python3 ban_soan_thao/kiem_k2.py gia                         thử với mô hình giả (máy nào cũng chạy)
  python3 ban_soan_thao/kiem_k2.py mac --model <thư mục> --ra <thư mục>   thử với mô hình thật qua đường HTTP (Mac)
Thoát mã 2 nếu có cổng không đạt."""
import argparse, http.client, json, os, re, shutil, socket, statistics, subprocess, sys, tempfile, threading, time
HERE = os.path.dirname(os.path.abspath(__file__)); GOC = os.path.dirname(HERE); os.chdir(GOC)
def nap(f, khoa='tra_loi'): return {json.loads(l)['id']: (json.loads(l)[khoa] if khoa else json.loads(l)) for l in open(f, encoding='utf-8')}

def cong_trong():
    """Xin hệ điều hành một cổng đang trống, để phép thử không vấp khi cổng cố định đã có chương trình khác dùng."""
    with socket.socket() as s: s.bind(('127.0.0.1', 0)); return s.getsockname()[1]

class May:
    def __init__(self, cong, them, du_lieu):
        self.cong = cong; self.p = subprocess.Popen([sys.executable, 'ban_soan_thao/may_chu.py', '--cong', str(cong), '--du-lieu', du_lieu] + them, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        for dong in self.p.stdout:
            if 'SẴN SÀNG' in dong: threading.Thread(target=lambda: [None for _ in self.p.stdout], daemon=True).start(); return
            print('  máy chủ:', dong.rstrip(), flush=True)
        raise SystemExit('LỖI: máy chủ không khởi động được')
    def goi(self, duong, than=None, host=None, kieu='application/json'):
        c = http.client.HTTPConnection('127.0.0.1', self.cong, timeout=600); h = {'Host': host or f'127.0.0.1:{self.cong}'}
        if than is not None: h['Content-Type'] = kieu
        c.request('POST' if than is not None else 'GET', duong, body=json.dumps(than).encode() if than is not None else None, headers=h)
        r = c.getresponse(); b = r.read(); c.close()
        try: return r.status, json.loads(b)
        except Exception: return r.status, b.decode('utf-8', 'replace')
    def cho(self, i):
        while True:
            _, d = self.goi('/api/viec/' + i)
            if d['trang_thai'] in ('xong', 'loi', 'tu_choi'): return d
            time.sleep(0.2)
    def tat(self): self.p.terminate(); self.p.wait(timeout=20)

def chup_may(ly_do):
    """Khi một việc chậm bất thường, ghi ngay các chương trình đang ăn CPU và chế độ điện, để biết máy bận gì lúc đó."""
    print(f'  --- máy lúc này ({ly_do}):', flush=True)
    for lenh in ("ps -Ao pcpu,pmem,comm -r | head -8", "pmset -g 2>/dev/null | grep -i -E 'lowpowermode|powermode'", "memory_pressure 2>/dev/null | tail -1"):
        try: print('  ' + subprocess.run(lenh, shell=True, capture_output=True, text=True, timeout=20).stdout.strip().replace('\n', '\n  '), flush=True)
        except Exception as e: print('  (không đọc được:', e, ')', flush=True)

def truong(d, a):
    return {'loai': a['loai_van_ban'], 'co_quan': re.search(r'- Cơ quan ban hành: (.*)\n', d['de']).group(1), 'so_ky_hieu': a['so_ky_hieu_chuan'], 'ngay': a['ngay_ban_hanh'], 'trich_yeu': a['trich_yeu']}

def bo_de():
    DE = [json.loads(l) for l in open('m3/test_de.jsonl', encoding='utf-8')]; DA = nap('m3/test_dap_an.jsonl', None)
    T1 = [d for d in DE if d['nhiem_vu'] == 'T1' and DA[d['id']]['dap_an']['loai_van_ban'] != 'Chỉ thị']; T3 = [d for d in DE if d['nhiem_vu'] == 'T3']
    return T1, T3, DA

def gia():
    os.environ['VBHC_GIA_M3'] = 'ket_qua/m7b/p20_qwen3_8b_tinh_chinh_v6.jsonl'   # đường ống 2.1 so với tệp v6 đã công bố, độc lập với mô hình mặc định
    tam = tempfile.mkdtemp(); M = May(cong_trong(), ['--gia', '--tra-cuu', 'cu', '--nhat-ky'], tam); K = {}; T1, T3, DA = bo_de(); p21 = nap('ket_qua/m7b/p21_qwen3_8b_tinh_chinh_v6.jsonl')
    try:
        ma, trang = M.goi('/')
        K['trang tải được, không gọi tài nguyên ngoài'] = ma == 200 and 'Bàn soạn thảo' in trang and not re.search(r'(src|href)\s*=\s*["\']?(https?:)?//', trang) and 'http://' not in trang and 'https://' not in trang
        _, tt = M.goi('/api/trang_thai'); K['trạng thái: chế độ thử, đúng bốn loại'] = tt['che_do'] == 'thu' and len(tt['loai_soan']) == 4 and tt['ket_noi_ngoai_bi_chan'] == 0
        K['từ chối ngay loại chưa học, có lý do'] = [M.goi('/api/soan', {'loai': x, 'co_quan': 'UBND', 'so_ky_hieu': '1/KH-UBND', 'ngay': '2025-05-05', 'trich_yeu': 'x'})[0] for x in ('Kế hoạch', 'Báo cáo', 'Chỉ thị')] == [422] * 3 \
            and 'chưa học' in M.goi('/api/soan', {'loai': 'Kế hoạch', 'co_quan': 'UBND', 'so_ky_hieu': '1/KH-UBND', 'ngay': '2025-05-05', 'trich_yeu': 'x'})[1]['tu_choi']
        K['từ chối thiếu trường, sai ngày, văn bản rỗng'] = M.goi('/api/soan', {'loai': 'Công văn', 'co_quan': '', 'so_ky_hieu': '1/UBND-VP', 'ngay': '2025-05-05', 'trich_yeu': 'x'})[0] == 422 \
            and M.goi('/api/soan', {'loai': 'Công văn', 'co_quan': 'UBND', 'so_ky_hieu': '1/UBND-VP', 'ngay': '05/05/2025', 'trich_yeu': 'x'})[0] == 422 and M.goi('/api/trich', {'van_ban': '  '})[0] == 422
        ids = [M.goi('/api/soan', truong(d, DA[d['id']]['dap_an']))[1]['id'] for d in T1[:4]]; truoc = [M.goi('/api/viec/' + i)[1]['truoc'] for i in ids]
        KQ = [M.cho(i) for i in ids]
        K['hàng đợi: vào trước xong trước, báo số việc đứng trước'] = all(k['trang_thai'] == 'xong' for k in KQ) and truoc == sorted(truoc) and truoc[-1] >= 1
        K['bản nháp qua HTTP trùng tệp 2.1 đã công bố'] = all(k['ket_qua']['ban_nhap'] == p21[d['id']] for k, d in zip(KQ, T1[:4]))
        sys.path.insert(0, HERE); import loi as LOI; PD = [(t, LOI.tach_phan_dau(t)) for i, t in p21.items() if i.startswith('T1')]
        K['phần đầu: tách được khối cơ quan và khối quốc hiệu ở mọi bản nháp đã công bố, không đổi chữ nào'] = len(PD) == 41 and all(r and t.startswith(r['dau_tho'] + r['noi']) and r['co_quan'] and r['so'].startswith('Số')
            and 'XÃ HỘI CHỦ NGHĨA' in r['quoc_hieu'].upper() and 'Hạnh phúc' in r['tieu_ngu'] and not any('CHỦ NGHĨA' in x.upper() or 'Hạnh phúc' in x for x in r['co_quan']) for t, r in PD) \
            and all(k['ket_qua']['phan_dau'] and k['ket_qua']['ban_nhap'].startswith(k['ket_qua']['phan_dau']['dau_tho']) for k in KQ) and LOI.tach_phan_dau('Kính gửi: Ông A\nNội dung') is None
        K['kết quả có đủ cờ, thể thức, căn cứ đã đưa'] = all(all(x in k['ket_qua'] for x in ('co', 'sach', 'the_thuc', 'can_cu_dua', 'vien_dan_dung', 'vien_dan_nguoi_soat', 'canh_bao')) and len(k['ket_qua']['can_cu_dua']) == 8 for k in KQ)
        m0 = M.goi('/api/chot', {'id': ids[0], 'ban_chot': KQ[0]['ket_qua']['ban_nhap']})[1]['muc_sua']
        m1 = M.goi('/api/chot', {'id': ids[1], 'ban_chot': KQ[1]['ket_qua']['ban_nhap'].replace('Nơi nhận', 'NƠI NHẬN') + '\nThêm một dòng do người sửa.'})[1]['muc_sua']
        K['mức sửa: 0 khi giữ nguyên, lớn hơn 0 khi có sửa'] = m0 == 0 and 0 < m1 < 0.2
        vb = T3[0]['de'].split('VĂN BẢN:\n', 1)[1]; it = M.goi('/api/trich', {'van_ban': vb})[1]['id']; kt = M.cho(it)
        K['trích trả bốn trường, chốt được'] = kt['trang_thai'] == 'xong' and set(kt['ket_qua']['truong']) == {'so_ky_hieu', 'ngay_ban_hanh', 'loai_van_ban', 'trich_yeu'} \
            and M.goi('/api/chot', {'id': it, 'ban_chot': dict(kt['ket_qua']['truong'], trich_yeu='người sửa lại')})[1]['muc_sua'] > 0
        _, tk = M.goi('/api/thong_ke')
        K['nhật ký: đủ sáu mục ở mọi phiên đã chốt, thống kê đúng'] = tk['da_chot'] == 3 and tk['du_sau_muc'] == 3 and tk['soan']['phien'] == 4 and tk['soan']['da_chot'] == 2 and tk['soan']['giu_nguyen'] == 1 and tk['trich']['phien'] == 1
        K['từ chối Host lạ và yêu cầu không phải JSON'] = M.goi('/api/trang_thai', host=f'evil.example:{M.cong}')[0] == 403 and M.goi('/api/soan', {'a': 1}, kieu='text/plain')[0] == 415 and M.goi('/api/chot', {'id': 'khong-co', 'ban_chot': 'x'})[0] == 422
        SK = [json.loads(l) for l in open(os.path.join(tam, 'nhat_ky.jsonl'), encoding='utf-8')]; dem = lambda k: sum(x['su_kien'] == k for x in SK)
        K['tệp nhật ký ghi đủ sự kiện'] = (dem('tao'), dem('chot'), dem('tu_choi')) == (5, 3, 7)
        K['lần bị từ chối chỉ ghi loại và lý do, không ghi nội dung'] = all(set(x) == {'su_kien', 'id', 'o', 'loai', 'ly_do', 'luc'} for x in SK if x['su_kien'] == 'tu_choi') and tk['tu_choi'] == 7 \
            and all(x.get('giay_sua') is not None for x in SK if x['su_kien'] == 'chot')
    finally: M.tat(); shutil.rmtree(tam, ignore_errors=True)
    K.update(gia_mac_dinh(T1, DA))
    for k, v in K.items(): print('ĐẠT ' if v else 'LỆCH', k)
    dat = all(K.values()); json.dump({'cong': K, 'dat': dat}, open(f'{HERE}/ket_qua_k2_gia.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('=== K2 với mô hình giả:', 'ĐẠT' if dat else 'KHÔNG ĐẠT'); sys.exit(0 if dat else 2)

def khop(ban, mong):
    """Bản nháp qua HTTP khớp tệp đã công bố: trùng hẳn, hoặc (từ QĐ-32) tệp công bố thiếu phần cuối và bản nháp là đúng tệp đó cộng "./." và phần cuối viết tiếp."""
    if ban == mong: return True
    if re.search(r'^\s*N[ơo]i\s+nh[ậa]n\s*:', mong, re.M): return False
    dau = ban.split('\n\nNơi nhận:\n')[0]
    return re.sub(r'\./\.$', '.', dau.rstrip()).rstrip('.;,') == mong.rstrip().rstrip('.;,')
def dien_m11(p20, ids):
    """Bản 2.1 mong đợi khi tra cứu bằng chỉ mục mở rộng: điền căn cứ tất định lên bản 2.0, cùng điều kiện M11."""
    tam = tempfile.mkdtemp(); vao, ra = os.path.join(tam, 'vao.jsonl'), os.path.join(tam, 'ra.jsonl')
    open(vao, 'w', encoding='utf-8').write(''.join(json.dumps({'id': i, 'tra_loi': p20[i]}, ensure_ascii=False) + '\n' for i in ids))
    subprocess.run([sys.executable, 'scripts/dien_can_cu.py', vao, ra], env={**os.environ, 'VBHC_TRA_CUU': 'm11', 'VBHC_SOT_BAN': 'v1.1'}, check=True)
    r = nap(ra); shutil.rmtree(tam, ignore_errors=True); return r

def gia_mac_dinh(T1, DA):
    """Máy chủ chạy với tham số mặc định (từ 08/12/2026): nhật ký tắt, chỉ mục mở rộng, chữ hiện dần, văn bản cũ, xuất .docx."""
    os.environ.pop('VBHC_GIA_M3', None)   # phần này chạy với mô hình mặc định (mo_hinh/mac_dinh.json)
    import zipfile, io
    sys.path.insert(0, HERE); import xuat_docx
    tam = tempfile.mkdtemp(); M = May(cong_trong(), ['--gia', '--du-lieu', os.path.join(tam, 'nk')], tam); K = {}
    p20 = nap(json.load(open('mo_hinh/mac_dinh.json', encoding='utf-8'))['dau_ra_m3']); ids = [d['id'] for d in T1[:2]]; mong = dien_m11(p20, ids)   # đầu ra của mô hình mặc định (máy giả phát lại đúng tệp này)
    try:
        _, tt = M.goi('/api/trang_thai')
        thay, KQ = [], []
        for d in T1[:2]:
            i = M.goi('/api/soan', truong(d, DA[d['id']]['dap_an']))[1]['id']; tam_thay = []
            while True:
                _, x = M.goi('/api/viec/' + i)
                if x.get('tam'): tam_thay.append(x['tam'])
                if x['trang_thai'] in ('xong', 'loi', 'tu_choi'): break
                time.sleep(0.05)
            thay.append(tam_thay); KQ.append(x)
        K['mặc định: tra cứu bằng chỉ mục mở rộng, bản nháp trùng điền căn cứ M11 trên tệp 2.0'] = tt['tra_cuu'] == 'm11' and all(k['trang_thai'] == 'xong' and k['ket_qua']['ban_nhap'] == mong[i] for k, i in zip(KQ, ids))
        K['chữ hiện dần: thấy bản đang viết trước khi xong, mỗi lần dài thêm, là đầu của bản thô'] = all(len(t) >= 2 and all(len(a) <= len(b) for a, b in zip(t, t[1:])) and p20[i].startswith(t[-1]) and len(t[0]) < len(p20[i]) for t, i in zip(thay, ids))
        M.goi('/api/chot', {'id': KQ[0]['id'], 'ban_chot': KQ[0]['ket_qua']['ban_nhap']})
        cu = p20[ids[0]]; a = DA[ids[0]]['dap_an']; so_moi = '999/' + a['so_ky_hieu_chuan'].split('/', 1)[1]
        ma, r = M.goi('/api/cu', {'loai': a['loai_van_ban'], 'so_ky_hieu': so_moi, 'ngay': '2026-12-15', 'trich_yeu': 'Trích yếu mới của phép thử', 'van_ban_cu': cu})
        K['từ văn bản cũ: thay số, ngày, trích yếu; chốt được; từ chối khi chưa dán'] = ma == 200 and so_moi in r['ket_qua']['ban_nhap'] and 'ngày 15 tháng 12 năm 2026' in r['ket_qua']['ban_nhap'] \
            and 'Trích yếu mới của phép thử' in r['ket_qua']['ban_nhap'] and set(r['ket_qua']['da_thay']) == {'số, ký hiệu', 'ngày tháng', 'trích yếu'} \
            and M.goi('/api/chot', {'id': r['id'], 'ban_chot': r['ket_qua']['ban_nhap']})[1]['muc_sua'] == 0 and M.goi('/api/cu', {'loai': 'Công văn', 'so_ky_hieu': '1/UBND-VP', 'ngay': '2026-01-05', 'trich_yeu': 'x', 'van_ban_cu': ' '})[0] == 422
        c = http.client.HTTPConnection('127.0.0.1', M.cong, timeout=60); vb = KQ[1]['ket_qua']['ban_nhap']
        c.request('POST', '/api/docx', body=json.dumps({'van_ban': vb, 'loai': DA[ids[1]]['dap_an']['loai_van_ban'], 'ten': '12/TB-UBND'}).encode(), headers={'Host': f'127.0.0.1:{M.cong}', 'Content-Type': 'application/json'})
        rr = c.getresponse(); b = rr.read(); c.close()
        dem = lambda x: sorted(re.sub(r'\s+|[―—–_]', '', x))
        K['xuất .docx: tệp Word hợp lệ, đủ chữ của bản nháp'] = rr.status == 200 and 'wordprocessingml' in rr.getheader('Content-Type') and 'attachment' in (rr.getheader('Content-Disposition') or '') \
            and 'word/document.xml' in zipfile.ZipFile(io.BytesIO(b)).namelist() and dem(xuat_docx.chu_trong_docx(b)) == dem(vb)
        _, tk = M.goi('/api/thong_ke')
        K['mặc định: nhật ký tắt, không ghi tệp nào xuống máy'] = tt['nhat_ky']['bat'] is False and tk['bat'] is False and tk['soan']['phien'] == 0 and not os.path.exists(os.path.join(tam, 'nk'))
    finally: M.tat(); shutil.rmtree(tam, ignore_errors=True)
    return K

def mac(model, ra, n, doi_chieu='cu'):
    """doi_chieu='cu': máy chủ chạy --tra-cuu cu, so với tệp 2.1 v6 đã công bố. doi_chieu='m11': máy chủ chạy mặc định (chỉ mục mở rộng),
    so với bản điền căn cứ M11 trên tệp 2.0 của lượt M11 (ket_qua/m11/p20_v6_m11.jsonl, có trên máy đã chạy M11)."""
    os.makedirs(ra, exist_ok=True); dl = os.path.join(ra, 'du_lieu_thu'); shutil.rmtree(dl, ignore_errors=True)
    T1, T3, DA = bo_de(); v6 = nap('ket_qua/m7b/qwen3_8b_tinh_chinh_v6.jsonl')
    if doi_chieu == 'm11': p21 = dien_m11(nap('ket_qua/m11/p20_v6_m11.jsonl'), [d['id'] for d in T1[:n]]); them = ['--nhat-ky']
    else: p21 = nap('ket_qua/m7b/p21_qwen3_8b_tinh_chinh_v6.jsonl'); them = ['--tra-cuu', 'cu', '--nhat-ky']
    M = May(cong_trong(), ['--model', model, '--du-lieu', dl] + them, dl); print('máy chủ thật đã sẵn sàng', flush=True)
    try:
        S = []; HIEN = []
        for d in T1[:n]:
            t0 = time.time(); i = M.goi('/api/soan', truong(d, DA[d['id']]['dap_an']))[1]['id']; tam = 0; t_dau = None
            while True:
                _, k = M.goi('/api/viec/' + i)
                if k.get('tam'): tam += 1; t_dau = t_dau or round(time.time() - t0, 1)
                if k['trang_thai'] in ('xong', 'loi', 'tu_choi'): break
                time.sleep(0.2)
            S.append((d['id'], k, time.time() - t0)); HIEN.append((tam, t_dau)); print('soạn', d['id'], k['trang_thai'], round(time.time() - t0, 1), f'(hiện dần {tam} lần, chữ đầu sau {t_dau} giây)', flush=True)
            if time.time() - t0 > 90 and len(S) <= 2: chup_may('bản nháp mất hơn 90 giây')
            if k['trang_thai'] != 'xong': print('LỖI máy chủ trả về:', k.get('loi'), flush=True); M.tat(); sys.exit(3)
        R = []
        for d in T3[:n]:
            t0 = time.time(); k = M.cho(M.goi('/api/trich', {'van_ban': d['de'].split('VĂN BẢN:\n', 1)[1]})[1]['id']); R.append((d['id'], k, time.time() - t0)); print('trích', d['id'], k['trang_thai'], round(time.time() - t0, 1), flush=True)
            if k['trang_thai'] != 'xong': print('LỖI máy chủ trả về:', k.get('loi'), flush=True); M.tat(); sys.exit(3)
        m0 = M.goi('/api/chot', {'id': S[0][1]['id'], 'ban_chot': S[0][1]['ket_qua']['ban_nhap']})[1]['muc_sua']; _, tk = M.goi('/api/thong_ke'); _, tt = M.goi('/api/trang_thai')
        B = {'bản nháp qua HTTP trùng tệp 2.1 đã công bố': f"{sum(k['trang_thai'] == 'xong' and khop(k['ket_qua']['ban_nhap'], p21[i]) for i, k, _ in S)}/{len(S)}",
             'trích qua HTTP trùng tệp v6 đã công bố': f"{sum(k['trang_thai'] == 'xong' and k['ket_qua']['tho'] == v6[i] for i, k, _ in R)}/{len(R)}",
             'D · thời gian một bản nháp qua HTTP, trung vị (giây)': round(statistics.median(t for _, _, t in S), 1), 'thời gian một lần trích qua HTTP, trung vị (giây)': round(statistics.median(t for _, _, t in R), 1),
             'chữ hiện dần: số bản nháp thấy chữ trước khi xong': f"{sum(t >= 3 for t, _ in HIEN)}/{len(HIEN)}", 'thời gian tới chữ đầu, trung vị (giây)': statistics.median(x for _, x in HIEN if x is not None) if any(x for _, x in HIEN) else None,
             'đối chiếu với': doi_chieu, 'E · nhật ký đủ sáu mục': f"{tk['du_sau_muc']}/{tk['da_chot']}", 'mức sửa khi chốt nguyên bản': m0, 'kết nối ra ngoài bị chặn': tt['ket_noi_ngoai_bi_chan'], 'chế độ': tt['che_do']}
        dat = B['bản nháp qua HTTP trùng tệp 2.1 đã công bố'] == f'{len(S)}/{len(S)}' and B['trích qua HTTP trùng tệp v6 đã công bố'] == f'{len(R)}/{len(R)}' and B['D · thời gian một bản nháp qua HTTP, trung vị (giây)'] <= 60 \
            and tk['du_sau_muc'] == tk['da_chot'] == 1 and m0 == 0 and tt['ket_noi_ngoai_bi_chan'] == 0 and tt['che_do'] == 'that' and sum(t >= 3 for t, _ in HIEN) == len(HIEN)
        B['dat'] = dat; json.dump(B, open(os.path.join(ra, 'bang_k2.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print(json.dumps(B, ensure_ascii=False, indent=1))
    finally: M.tat()
    print('=== K2 trên Mac:', 'ĐẠT' if dat else 'KHÔNG ĐẠT'); sys.exit(0 if dat else 2)

if __name__ == '__main__':
    if sys.argv[1] == 'gia': gia()
    else:
        ap = argparse.ArgumentParser(); ap.add_argument('lenh'); ap.add_argument('--model', required=True); ap.add_argument('--ra', required=True); ap.add_argument('--so', type=int, default=5); ap.add_argument('--doi-chieu', choices=('cu', 'm11'), default='cu'); a = ap.parse_args()
        mac(a.model, os.path.expanduser(a.ra), a.so, a.doi_chieu)
