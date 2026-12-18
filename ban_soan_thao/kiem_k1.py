"""Cổng nghiệm thu K1 của Bàn soạn thảo: đường sản phẩm phải trùng đường chấm.
  python3 ban_soan_thao/kiem_k1.py may_chua            phần không cần mô hình (chạy ở đâu cũng được)
  python3 ban_soan_thao/kiem_k1.py mac --ra <thư mục>   phần cần mô hình, trên Mac; chạy lại sẽ tiếp tục
  python3 ban_soan_thao/kiem_k1.py bao_nham <kho.jsonl> đo tỷ lệ luật thể thức báo lỗi trên văn bản thật đã ban hành
Cổng A: bản nháp trùng tệp v6 + 2.0 và 2.1 đã công bố (41 đề). Cổng B: rà thể thức trùng mốc luật (94 đề), trích trùng tệp v6 (150 đề).
Cổng C: chạy khi chặn mọi kết nối ra ngoài. Thoát mã 2 nếu có cổng không đạt.
"""
import json, os, re, sys, statistics
HERE = os.path.dirname(os.path.abspath(__file__))
def nap(f, khoa='tra_loi'): return {json.loads(l)['id']: (json.loads(l)[khoa] if khoa else json.loads(l)) for l in open(f, encoding='utf-8')}
P20, P21, V6 = 'ket_qua/m7b/p20_qwen3_8b_tinh_chinh_v6.jsonl', 'ket_qua/m7b/p21_qwen3_8b_tinh_chinh_v6.jsonl', 'ket_qua/m7b/qwen3_8b_tinh_chinh_v6.jsonl'

def truong_T1(d, a):
    cq = re.search(r'- Cơ quan ban hành: (.*)\n', d['de']).group(1)
    return (a['loai_van_ban'], cq, a['so_ky_hieu_chuan'], a['ngay_ban_hanh'], a['trich_yeu'])

def may_chua():
    sys.path.insert(0, HERE); import loi, tra_cuu, kiem_trung_thuc as KT
    DE = [json.loads(l) for l in open('m3/test_de.jsonl', encoding='utf-8')]; DA = nap('m3/test_dap_an.jsonl', None)
    T1 = [d for d in DE if d['nhiem_vu'] == 'T1']; T2 = [d for d in DE if d['nhiem_vu'] == 'T2']; T3 = [d for d in DE if d['nhiem_vu'] == 'T3']
    L = loi.Loi(); K = {}
    K['he_thong trùng'] = (sum(d['he_thong'] == loi.HE for d in DE), len(DE))
    K['lời yêu cầu soạn trùng đề'] = (sum(loi.de_soan(*loi.kiem_dau_vao(*truong_T1(d, DA[d['id']]['dap_an']), ngoai_pham_vi=True)[0]) == d['de'] for d in T1), len(T1))
    K['lời yêu cầu trích trùng đề'] = (sum(loi.de_trich(d['de'].split('VĂN BẢN:\n', 1)[1]) == d['de'] for d in T3), len(T3))
    tra_cuu.SOT_BAN = 'v0'; TC0 = tra_cuu.TraCuu()   # đúng mặc định của đường chấm
    CB = {d['id']: L.chuan_bi_soan(*truong_T1(d, DA[d['id']]['dap_an']), ngoai_pham_vi=True) for d in T1}
    K['lời yêu cầu có tra cứu trùng đường chấm'] = (sum(CB[d['id']]['loi_yeu_cau'] == tra_cuu.lam_giau_de(d['de'], TC0, 8) for d in T1), len(T1))
    p20, p21 = nap(P20), nap(P21); HX = {i: L.hau_xu_ly(p20[i], CB[i]) for i in CB}
    K['điền căn cứ: từ bản 2.0 ra đúng bản 2.1'] = (sum(HX[i]['ban_nhap'] == p21[i] for i in HX), len(HX))
    tk, hang = KT.cham(L.I, {i: DA[i] for i in CB}, p21); sach_cham = {h['id'] for h in hang if not (sum(x[1] not in ('dung', 'khong_kiem_duoc') for x in h['trich_dan']) + len(h['vai']) + len(h['thoi_diem']) + h['lap'])}
    K['cờ sạch trùng bộ kiểm trung thực'] = (sum(HX[i]['sach'] == (i in sach_cham) for i in HX), len(HX))
    moc = nap('m3/moc_luat.jsonl')
    K['rà thể thức trùng mốc luật'] = (sum(json.dumps({'loi': loi.ra_the_thuc(d['de'].split('VĂN BẢN:\n', 1)[1])['ma_dau']}, ensure_ascii=False) == moc[d['id']] for d in T2), len(T2))
    def tu_choi(*a):
        try: loi.kiem_dau_vao(*a); return False
        except loi.TuChoi: return True
    thu = [tu_choi('Kế hoạch', 'UBND', '1/KH-UBND', '2025-01-02', 'x'), tu_choi('Báo cáo', 'UBND', '1/BC-UBND', '2025-01-02', 'x'), tu_choi('Chỉ thị', 'UBND', '1/CT-UBND', '2025-01-02', 'x'),
           tu_choi('Công văn', '', '1/UBND-VP', '2025-01-02', 'x'), tu_choi('Công văn', 'UBND', '1/UBND-VP', '02/01/2025', 'x'), tu_choi('Công văn', 'UBND', '1/UBND-VP', '2019-12-31', 'x'),
           tu_choi('Công văn', 'UBND', 'UBND-VP', '2025-01-02', 'x'), not tu_choi('Công văn', 'UBND', '1/UBND-VP', '2025-01-02', 'x'), bool(loi.kiem_dau_vao('Công văn', 'UBND', '1/UBND-VP', '2026-02-01', 'x')[1])]
    K['chặn đầu vào'] = (sum(thu), len(thu))
    ho_tro = [i for i in CB if CB[i]['truong'][0] in loi.LOAI_SOAN]
    them = {'đề thuộc 4 loại hỗ trợ': len(ho_tro), 'bài sạch trên các đề đó (bản 2.1 đã công bố)': f'{sum(HX[i]["sach"] for i in ho_tro)}/{len(ho_tro)}', 'bài sạch cả 41 đề': f'{sum(HX[i]["sach"] for i in HX)}/{len(HX)}'}
    dat = all(a == b for a, b in K.values())
    json.dump({'cong': {k: f'{a}/{b}' for k, (a, b) in K.items()}, 'them': them, 'dat': dat}, open(f'{HERE}/ket_qua_k1_may_chua.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for k, (a, b) in K.items(): print(('ĐẠT ' if a == b else 'LỆCH'), f'{a}/{b}', k)
    print(them); print('=== K1 phần máy chứa:', 'ĐẠT' if dat else 'KHÔNG ĐẠT'); sys.exit(0 if dat else 2)

def bao_nham(kho):
    sys.path.insert(0, HERE); import loi, collections
    N = collections.Counter(); B = collections.Counter(); M = collections.Counter()
    for l in open(kho, encoding='utf-8'):
        c = json.loads(l)
        if c['loai_van_ban'] not in loi.LOAI_TRICH: continue
        nhom = 'lớp chữ sẵn' if c.get('boc_chu') == 'text_layer' else 'bản quét qua OCR'; r = loi.ra_the_thuc(c['text']); N[nhom] += 1
        if r['loi']: B[nhom] += 1
        for x in r['loi']: M[(nhom, x['ma'])] += 1
    kq = {n: {'van_ban': N[n], 'co_bao_loi': B[n], 'ty_le_pct': round(100 * B[n] / N[n], 1), 'theo_ma': {m: v for (g, m), v in M.most_common() if g == n}} for n in N}
    json.dump(kq, open(f'{HERE}/ket_qua_bao_nham_the_thuc.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print(json.dumps(kq, ensure_ascii=False, indent=1))

def mac(ra, gioi_han, model):
    os.environ['HF_HUB_OFFLINE'] = '1'; os.environ['TRANSFORMERS_OFFLINE'] = '1'
    import socket; ngoai = []
    _connect = socket.socket.connect
    def chan(self, addr, *a, **k):   # cổng C: mọi kết nối ra ngoài máy đều bị chặn và ghi lại
        host = addr[0] if isinstance(addr, tuple) else str(addr)
        if isinstance(addr, tuple) and host not in ('127.0.0.1', '::1', 'localhost'): ngoai.append(host); raise OSError(f'Bàn soạn thảo chặn kết nối ra ngoài: {host}')
        return _connect(self, addr, *a, **k)
    socket.socket.connect = chan
    sys.path.insert(0, HERE); import loi
    os.makedirs(ra, exist_ok=True)
    DE = [json.loads(l) for l in open('m3/test_de.jsonl', encoding='utf-8')]; DA = nap('m3/test_dap_an.jsonl', None)
    T1 = [d for d in DE if d['nhiem_vu'] == 'T1']; T3 = [d for d in DE if d['nhiem_vu'] == 'T3']
    if gioi_han: T1, T3 = T1[:gioi_han], T3[:gioi_han]
    try: M = loi.May(model=model) if model else loi.May()
    except Exception as e:   # lỗi nạp mô hình là lỗi cố định, chạy lại không khỏi: thoát mã 3 để gói ngoài không thử lại
        print('LỖI NẠP MÔ HÌNH (không dùng mạng):', type(e).__name__, str(e)[:400], flush=True); sys.exit(3)
    print('đã nạp mô hình, không dùng mạng', flush=True)
    def chay(ten, D, ham):
        f = f'{ra}/{ten}.jsonl'; xong = nap(f, None) if os.path.exists(f) else {}
        with open(f, 'a', encoding='utf-8') as o:
            for n, d in enumerate(D, 1):
                if d['id'] in xong: continue
                r = ham(d); r['id'] = d['id']; o.write(json.dumps(r, ensure_ascii=False) + '\n'); o.flush(); xong[d['id']] = r
                if n % 10 == 0 or n == len(D): print(f'{ten} {n}/{len(D)}', flush=True)
        return xong
    S = chay('soan', T1, lambda d: M.soan_nhap(*truong_T1(d, DA[d['id']]['dap_an']), ngoai_pham_vi=True))
    R = chay('trich', T3, lambda d: M.trich_thong_tin(d['de'].split('VĂN BẢN:\n', 1)[1]))
    p20, p21, v6 = nap(P20), nap(P21), nap(V6)
    from che_bo_sung import BIEN_SO   # QĐ-63: tệp đã công bố được che biển số; che đầu ra mới y như vậy trước khi so
    che = lambda t: BIEN_SO.sub(lambda m: (m.group(1) or '') + '[BIỂN SỐ]', t)
    lech = lambda X, khoa, ref: [i for i in X if che(X[i][khoa]) != ref[i]]
    la, lb, lt = lech(S, 'ban_nhap_tho', p20), lech(S, 'ban_nhap', p21), lech(R, 'tho', v6)
    def cho_lech(a, b): k = next((j for j, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b))); return {'tu_ky_tu': k, 'san_pham': a[max(0, k - 30):k + 40], 'da_cong_bo': b[max(0, k - 30):k + 40]}
    B = {'A1 · bản nháp thô trùng tệp 2.0 đã công bố': f'{len(S) - len(la)}/{len(S)}', 'A2 · bản nháp sau điền trùng tệp 2.1 đã công bố': f'{len(S) - len(lb)}/{len(S)}',
         'B · trích trùng tệp v6 đã công bố': f'{len(R) - len(lt)}/{len(R)}', 'C · số kết nối ra ngoài bị chặn': len(ngoai),
         'thời gian một bản nháp, trung vị (giây)': statistics.median(x['giay'] for x in S.values()), 'thời gian một lần trích, trung vị (giây)': statistics.median(x['giay'] for x in R.values()),
         'bài sạch': f"{sum(x['sach'] for x in S.values())}/{len(S)}", 'trích ra đủ 4 trường': f"{sum(x['truong'] is not None for x in R.values())}/{len(R)}",
         'lệch soạn (tối đa 5)': [dict(id=i, **cho_lech(S[i]['ban_nhap_tho'], p20[i])) for i in la[:5]], 'lệch trích (tối đa 5)': [dict(id=i, **cho_lech(R[i]['tho'], v6[i])) for i in lt[:5]], 'kết nối bị chặn': sorted(set(ngoai))[:10]}
    dat = not la and not lb and not lt and not ngoai
    B['dat'] = dat; json.dump(B, open(f'{ra}/bang_k1.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print(json.dumps(B, ensure_ascii=False, indent=1))
    print('=== K1 trên Mac:', 'ĐẠT' if dat else 'KHÔNG ĐẠT'); sys.exit(0 if dat else 2)

if __name__ == '__main__':
    os.chdir(os.path.dirname(HERE)); sys.path.insert(0, 'scripts')
    if sys.argv[1] == 'may_chua': may_chua()
    elif sys.argv[1] == 'bao_nham': bao_nham(sys.argv[2])
    else:
        import argparse; ap = argparse.ArgumentParser(); ap.add_argument('lenh'); ap.add_argument('--ra', required=True); ap.add_argument('--gioi-han', type=int, default=0); ap.add_argument('--model', default=''); a = ap.parse_args(); mac(os.path.expanduser(a.ra), a.gioi_han, a.model)
