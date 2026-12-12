"""M14 · Nâng v6 không học thêm (QĐ-30): ba cách đổi lúc suy luận, đo trên bộ đề m12 (giữ riêng) và 30 việc K3 có ý chỉ đạo.
  kt     viết tiếp phần cuối: bản thô không có "Nơi nhận" thì cho mô hình viết tiếp từ "Nơi nhận:"
  vd     văn bản mẫu: thân một văn bản cùng loại, cùng cơ quan, ban hành trước, lấy từ TẬP HUẤN LUYỆN kho v4 công khai (scripts/vi_du.py), cộng kt
  n3     ba ứng viên: bản tham lam như cũ cộng hai bản lấy mẫu (nhiệt độ 0,7), chọn bản ít cờ tất định nhất, cộng kt
Gốc so sánh là tệp đã chạy trên Mac với đúng cấu hình (v6, giao thức 2.1, chỉ mục m11, sổ bộ máy v1.1): ket_qua/m12/p20_v6_m11.jsonl và
ket_qua/m13/y_chi_dao_v6.jsonl (điều kiện "co"). Bộ đề m12 chia đôi theo số thứ tự: lẻ là tập CHỌN (đợt này), chẵn là tập KIỂM (đợt sau, chỉ chạy cách được chọn).

  python3 scripts/m14_suy_luan.py chay --tap chon|kiem|ycd --cach kt,vd,n3 --model … --adapter …   (Mac)
  python3 scripts/m14_suy_luan.py cham                                                            (máy nào cũng được)

CỔNG (đặt trước khi chạy, 08/12/2026, DECISIONS QĐ-30). So với gốc, trên tập chọn, tính theo từng đề rồi lấy trung vị:
  vd, n3 thành mặc định khi: hiệu "thiếu so với văn bản thật" ≤ −0,02 và tốt hơn ở ≥ 55% số đề; "thừa" (chữ của bản nháp không khớp văn bản thật,
     chia cho số chữ văn bản thật) không tăng quá 0,10; cờ Máy tự thêm không tăng; số bản Chưa xong không tăng; thời gian ≤ 2 lần gốc.
     n3 vượt 2 lần thời gian nhưng đạt các điều kiện khác thì chỉ thành chế độ tuỳ chọn "kỹ" (≤ 3,5 lần).
  kt thành mặc định khi: số bản Chưa xong giảm ít nhất một nửa; hiệu "thiếu" không xấu hơn +0,005; cờ Máy tự thêm không tăng.
  Cách đạt trên tập chọn phải giữ được trên tập kiểm: hiệu "thiếu" ≤ −0,01 và tốt hơn ở ≥ 50% (riêng kt: Chưa xong vẫn giảm ít nhất một nửa).
  Tập 30 việc có ý chỉ đạo: chỉ báo cáo, không dùng để chọn (đã dùng cho M13)."""
import json, os, re, sys, time, argparse, statistics, difflib
GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(GOC)
sys.path.insert(0, os.path.join(GOC, 'ban_soan_thao')); sys.path.insert(1, os.path.join(GOC, 'scripts'))
os.environ.setdefault('VBHC_SOT_BAN', 'v1.1'); os.environ.setdefault('VBHC_TRA_CUU', 'm11')
RA = 'ket_qua/m14/suy_luan_v6.jsonl'
TU = lambda s: re.findall(r'\S+', s or '')
RE_TR = {'loai': r'văn bản loại "([^"]+)"', 'cq': r'Cơ quan ban hành: (.*)', 'so': r'Số, ký hiệu: (.*)', 'ngay': r'Ngày ban hành: ngày (\d+) tháng (\d+) năm (\d{4})', 'ty': r'Trích yếu nội dung: (.*)'}

def cq_ky_hieu():
    import lzma
    raw = lzma.decompress(b''.join(open(f'kho_v4/toan_van_v4.jsonl.xz.phan0{i}', 'rb').read() for i in range(3))).decode('utf-8')
    return {c['docid']: c.get('co_quan_ky_hieu') or '' for c in (json.loads(l) for l in raw.split('\n') if l.strip())}

def tap(ten):
    if ten == 'ycd':
        import m13_y_chi_dao as M; DA = {json.loads(l)['id']: json.loads(l) for l in open('m12/dap_an.jsonl', encoding='utf-8')}
        return [dict(v, docid=DA[v['id']]['docid']) for v in M.viec()]
    DA = {json.loads(l)['id']: json.loads(l) for l in open('m12/dap_an.jsonl', encoding='utf-8')}; out = []
    for l in open('m12/de.jsonl', encoding='utf-8'):
        d = json.loads(l); so = int(d['id'].split('-')[1])
        if (ten == 'chon') != (so % 2 == 1): continue
        g = {k: re.search(p, d['de']) for k, p in RE_TR.items()}
        out.append({'id': d['id'], 'loai': g['loai'].group(1), 'co_quan': g['cq'].group(1).strip(), 'so_ky_hieu': g['so'].group(1).strip(),
                    'ngay': f"{g['ngay'].group(3)}-{int(g['ngay'].group(2)):02d}-{int(g['ngay'].group(1)):02d}", 'trich_yeu': g['ty'].group(1).strip(), 'y_chi_dao': '', 'docid': DA[d['id']]['docid']})
    return out

def goc_tho(ten):
    if ten == 'ycd': return {json.loads(l)['id']: json.loads(l)['tho'] for l in open('ket_qua/m13/y_chi_dao_v6.jsonl', encoding='utf-8') if json.loads(l)['dieu_kien'] == 'co'}
    return {json.loads(l)['id']: json.loads(l)['tra_loi'] for l in open('ket_qua/m12/p20_v6_m11.jsonl', encoding='utf-8')}

def chay(a):
    import loi, vi_du
    loi.SOT_BAN = os.environ['VBHC_SOT_BAN']; m = loi.May(a.model, a.adapter); CQ = cq_ky_hieu(); G = goc_tho(a.tap)
    os.makedirs(os.path.dirname(RA), exist_ok=True)
    xong = {(r['tap'], r['cach'], r['id']) for r in (json.loads(l) for l in open(RA, encoding='utf-8'))} if os.path.exists(RA) else set()
    with open(RA, 'a', encoding='utf-8') as o:
        for cach in a.cach.split(','):
            for v in tap(a.tap):
                if (a.tap, cach, v['id']) in xong: continue
                t0 = time.time(); A = (v['loai'], v['co_quan'], v['so_ky_hieu'], v['ngay'], v['trich_yeu'])
                if cach in ('kt', 'kt2'):   # bản đầu giải mã tham lam trùng tệp gốc, nên chỉ cần viết tiếp từ tệp gốc; kt2 thêm dấu "./." (QĐ-31)
                    cb = m.chuan_bi_soan(*A, ngoai_pham_vi=True, y_chi_dao=v['y_chi_dao']); tho, vt = m.viet_tiep_cuoi(cb, G[v['id']], cham_het=(cach == 'kt2')); kq = m.hau_xu_ly(tho, cb); kq['da_viet_tiep'] = vt
                else:
                    vd = vi_du.tim(v['loai'], CQ.get(v['docid'], ''), v['ngay'], v['trich_yeu'], docid_bo=v['docid']) if cach == 'vd' else None
                    kq = m.soan_nhap(*A, ngoai_pham_vi=True, y_chi_dao=v['y_chi_dao'], vi_du=vd[1] if vd else '', so_ung_vien=3 if cach == 'n3' else 1, ket_thuc=True)
                    kq['vi_du_docid'] = vd[0] if vd else None
                o.write(json.dumps({'tap': a.tap, 'cach': cach, 'id': v['id'], 'tra_loi': kq['ban_nhap'], 'tho': kq['ban_nhap_tho'], 'giay': round(time.time() - t0, 1),
                                    'viet_tiep': kq.get('da_viet_tiep'), 'diem': kq.get('diem_ung_vien'), 'vi_du_docid': kq.get('vi_du_docid')}, ensure_ascii=False) + '\n'); o.flush()
                print(a.tap, cach, v['id'], f'{time.time() - t0:.0f}s', flush=True)

def do(b, that):
    a, c = TU(b), TU(that); k = sum(x.size for x in difflib.SequenceMatcher(None, a, c, autojunk=False).get_matching_blocks())
    return (len(c) - k) / max(1, len(c)), (len(a) - k) / max(1, len(c))

def cham():
    import loi
    DA = {json.loads(l)['id']: json.loads(l)['dap_an'] for l in open('m12/dap_an.jsonl', encoding='utf-8')}
    R = {}
    for l in open(RA, encoding='utf-8'): r = json.loads(l); R[(r['tap'], r['cach'], r['id'])] = r
    lo = loi.Loi(); B = {'nhan': 'M14 · suy luận v6 không học thêm; gốc là tệp Mac cùng cấu hình', 'ket_qua': {}}; md = ['# M14 · Nâng v6 không học thêm', '']
    for ten in ('chon', 'kiem', 'ycd'):
        V = {v['id']: v for v in tap(ten)}; G = goc_tho(ten)
        cachs = sorted({c for (t, c, i) in R if t == ten})
        if not cachs: continue
        def tinh(i, tho):
            v = V[i]; cb = lo.chuan_bi_soan(v['loai'], v['co_quan'], v['so_ky_hieu'], v['ngay'], v['trich_yeu'], ngoai_pham_vi=True, y_chi_dao=v['y_chi_dao'])
            kq = lo.hau_xu_ly(tho, cb); th, tu = do(kq['ban_nhap'], DA[i]['van_ban_tham_chieu'])
            return {'thieu': th, 'thua': tu, 'tu_them': sum(c['nhom'] == 'khong_co_trong_dau_vao' for c in kq['co']), 'chua_xong': any(c['nhom'] == 'chua_xong' for c in kq['co']), 'the_thuc': len(kq['the_thuc']['loi'])}
        for cach in cachs:
            ids = [i for i in V if (ten, cach, i) in R and i in G]
            if not ids: continue
            g = {i: tinh(i, G[i]) for i in ids}; x = {i: tinh(i, R[(ten, cach, i)]['tho']) for i in ids}
            d = [x[i]['thieu'] - g[i]['thieu'] for i in ids]; dt = [x[i]['thua'] - g[i]['thua'] for i in ids]
            tot = sum(z < 0 for z in d); n = len(ids)
            tg = statistics.median(R[(ten, cach, i)]['giay'] for i in ids)
            kq = {'so_de': n, 'hieu_thieu_trung_vi': round(statistics.median(d), 4), 'tot_hon': tot, 'ty_le_tot_hon': round(tot / n, 3), 'hieu_thua_trung_vi': round(statistics.median(dt), 4),
                  'tu_them_trung_vi': [statistics.median(g[i]['tu_them'] for i in ids), statistics.median(x[i]['tu_them'] for i in ids)],
                  'chua_xong': [sum(g[i]['chua_xong'] for i in ids), sum(x[i]['chua_xong'] for i in ids)], 'loi_the_thuc': [sum(g[i]['the_thuc'] for i in ids), sum(x[i]['the_thuc'] for i in ids)], 'giay_trung_vi': tg}
            if cach in ('kt', 'kt2'):
                giam = kq['chua_xong'][0] > 0 and kq['chua_xong'][1] <= kq['chua_xong'][0] / 2
                dat = giam and kq['hieu_thieu_trung_vi'] <= 0.005 and kq['tu_them_trung_vi'][1] <= kq['tu_them_trung_vi'][0]
                if ten == 'kiem': dat = giam
            else:
                co_ban = kq['hieu_thieu_trung_vi'] <= -0.02 and kq['ty_le_tot_hon'] >= 0.55 and kq['hieu_thua_trung_vi'] <= 0.10 and kq['tu_them_trung_vi'][1] <= kq['tu_them_trung_vi'][0] and kq['chua_xong'][1] <= kq['chua_xong'][0]
                if ten == 'kiem': co_ban = kq['hieu_thieu_trung_vi'] <= -0.01 and kq['ty_le_tot_hon'] >= 0.50
                GOC_GIAY = 25   # thời gian gốc một bản trên Mac (trung vị khoảng 25 giây ở M12 và M13)
                dat = co_ban and tg <= 2 * GOC_GIAY
                if cach == 'n3' and co_ban and not dat and tg <= 3.5 * GOC_GIAY: kq['che_do_ky'] = True   # chỉ thành chế độ tuỳ chọn "kỹ"
            kq['cong'] = (('ĐẠT' if dat else ('ĐẠT, chỉ làm chế độ kỹ' if kq.get('che_do_ky') else 'KHÔNG ĐẠT'))) if ten != 'ycd' else 'chỉ báo cáo'
            B['ket_qua'][f'{ten}/{cach}'] = kq
            md.append(f"- **{ten}/{cach}** ({n} đề): hiệu thiếu {kq['hieu_thieu_trung_vi']:+.3f}, tốt hơn {tot}/{n}, hiệu thừa {kq['hieu_thua_trung_vi']:+.3f}, "
                      f"Máy tự thêm {kq['tu_them_trung_vi'][0]}→{kq['tu_them_trung_vi'][1]}, Chưa xong {kq['chua_xong'][0]}→{kq['chua_xong'][1]}, lỗi thể thức {kq['loi_the_thuc'][0]}→{kq['loi_the_thuc'][1]}, {tg:.0f} giây/bản. Cổng: {kq['cong']}")
    os.makedirs('ket_qua/m14', exist_ok=True); json.dump(B, open('ket_qua/m14/bang.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    open('ket_qua/m14/bang.md', 'w', encoding='utf-8').write('\n'.join(md) + '\n'); print('\n'.join(md))

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('lenh', choices=['chay', 'cham', 'xem']); ap.add_argument('--tap', default='chon'); ap.add_argument('--cach', default='kt,vd,n3')
    ap.add_argument('--model', default='mlx-community/Qwen3-8B-4bit'); ap.add_argument('--adapter', default=None); a = ap.parse_args()
    if a.lenh == 'chay': chay(a)
    elif a.lenh == 'cham': cham()
    else:
        import vi_du; CQ = cq_ky_hieu()
        for t in ('chon', 'kiem', 'ycd'):
            V = tap(t); co = [vi_du.tim(v['loai'], CQ.get(v['docid'], ''), v['ngay'], v['trich_yeu'], docid_bo=v['docid']) for v in V]
            print(t, len(V), 'đề; có văn bản mẫu', sum(x is not None for x in co), '; độ dài mẫu trung vị', statistics.median(len(x[1]) for x in co if x) if any(co) else 0)
