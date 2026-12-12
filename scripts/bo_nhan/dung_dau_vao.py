#!/usr/bin/env python3
"""Dựng 3 đầu vào chữ cho vb.js từ một PDF đã ban hành (QĐ-40, H_C §2a). KHÔNG dùng nhãn của bộ suy.

(a) `layout`: chữ thật của `pdftotext -layout` (poppler). Chỉ bỏ các dòng chữ của dấu ký số (annotation:
    "Người ký:", "Email:", "Cơ quan:", "Thời gian ký:" đi thành cụm). Giữ nguyên số trang, ký tự \\f, gạch "____".
    Khoảng cách cột do pdftotext quyết, không phải do bộ suy (bỏ lỗi "cột luôn ≥ 3 dấu cách" của pilot).
(b) `nhap_m12`: kiểu bản nháp mô hình, tham số lấy từ THỐNG KÊ 153 bản nháp thật (tham_so_nhap_m12.json, do
    thong_ke_m12.py đo trên ket_qua/m12/p20_v6_m11.jsonl, trường `tra_loi`):
    - dòng nguồn = hàng chữ của PDF (ngắt cứng như PDF; bỏ số trang, bỏ dòng chỉ có gạch kẻ);
    - hàng nhiều cột: nối bằng k dấu cách, k rút từ phân bố `cach_cot_dau` (vùng đầu) / `cach_cot_cuoi` (còn lại);
    - với xác suất `ke_dau_tien_to`: thêm "————— " vào đầu hàng đầu tiên của phần đầu chỉ có cột phải (giống m12);
    - với xác suất `thut_than`: giữ thụt đầu dòng (dấu cách tỉ lệ toạ độ), còn lại không thụt;
    - DÒNG TRỐNG: chỉ đặt ở chỗ có KHOẢNG HỞ DỌC trong PDF (khoảng cách hàng > trung vị trang + 2,5 pt — tín hiệu
      giãn đoạn do văn thư đặt, bộ suy nhãn không dùng) với xác suất `trong_giua_doan` (vùng thân) hoặc
      `trong_sau_dau` (vùng đầu); trong nơi nhận: trước mỗi hàng mở bằng "-" (trừ mục đầu) với xác suất `trong_giua_nn`;
      trước hàng chót của trang có "Nơi nhận" (họ tên người ký) với xác suất `trong_truoc_ho_ten`.
      KHÔNG đặt dòng trống theo chỗ bộ suy mở đoạn (đó là mớm đáp án). `trong_giua_cau_that` ≈ 0,3% nên không chèn giữa câu.
    - Hạt giống ngẫu nhiên: "<docid>|nhap_m12|20261210".
(c) `nhap_khong_trong`: như (b) với cùng các lần rút, nhưng không có dòng trống nào (biến thể đối kháng).

Dùng: python3 -I dung_dau_vao.py <tệp.pdf> <thư_mục_ra> [--docid ID]
Ra:   <docid>.layout.txt, <docid>.nhap_m12.txt, <docid>.nhap_khong_trong.txt, <docid>.dau_vao.json
"""
import sys, os, re, json, random, hashlib, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import suy_nhan as SN

THAM_SO = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tham_so_nhap_m12.json')
RE_KY_SO = re.compile(r'^\s*(Người\s+ký|Ký\s+bởi|E-?mail|Cơ\s+quan|Thời\s+gian\s+ký|Ngày\s+ký)\s*:', re.I)


def layout(pdf_path):
    raw = subprocess.run(['pdftotext', '-layout', pdf_path, '-'], capture_output=True, check=True).stdout.decode('utf-8')
    D = raw.split('\n'); bo = set()
    for i, d in enumerate(D):
        if 'Thời gian ký:' in d: bo.add(i)
        elif RE_KY_SO.match(d) and any(RE_KY_SO.match(D[j]) or 'Thời gian ký:' in D[j] for j in range(max(0, i - 2), min(len(D), i + 3)) if j != i): bo.add(i)
    return SN.NFC('\n'.join(d for i, d in enumerate(D) if i not in bo)), len(bo)


def rut(rng, phan_bo):
    ks = sorted((int(k), v) for k, v in phan_bo.items()); tong = sum(v for _, v in ks); x = rng.random() * tong
    for k, v in ks:
        x -= v
        if x < 0: return k
    return ks[-1][0]


def nhap(pdf_path, docid, P):
    rows, T, _ = SN.doc_pdf(pdf_path)
    rng = random.Random(f'{docid}|nhap_m12|20261210')
    k_dau = rut(rng, P['cach_cot_dau']['phan_bo']); k_cuoi = rut(rng, P['cach_cot_cuoi']['phan_bo'])
    co_ke = rng.random() < P['ke_dau_tien_to']['p']; thut = rng.random() < P['thut_than']['p']
    R = []
    for r in rows:
        t = T[r['trang'] - 1]
        if SN.la_so_trang(r, t): continue
        segs = [m for m in r['segs'] if not m['ke']]
        if segs: R.append(dict(r, segs=segs))
    # vùng đầu hình học: các hàng trang 1 trước hàng một-mảnh rộng đầu tiên
    i_rong = next((i for i, r in enumerate(R) if r['trang'] == 1 and len(r['segs']) == 1 and r['segs'][0]['x1'] - r['segs'][0]['x0'] > 0.55 * T[0]['rong']), len(R))
    i_nn = next((i for i, r in enumerate(R) if re.match(r'N[ơo]i\s+nh[ậa]n', r['segs'][0]['chu'])), None)
    i_nn_het = max([i for i, r in enumerate(R) if i_nn is not None and r['trang'] == R[i_nn]['trang'] and i >= i_nn] or [-1])
    # khoảng hở dọc trung vị theo trang
    hở = {}
    for a, b in zip(R, R[1:]):
        if a['trang'] == b['trang']: hở.setdefault(b['trang'], []).append(b['top'] - a['bot'])
    med = {k: sorted(v)[len(v) // 2] for k, v in hở.items()}
    dong_ra = []; trong_m12 = []   # (chuỗi, có dòng trống trước?)
    da_ke = False; muc_nn = 0; da_trai = False
    for i, r in enumerate(R):
        t = T[r['trang'] - 1]; L = t['L']; div = L + 0.45 * (t['R'] - L)
        vung = 'dau' if i < i_rong else ('cuoi' if i_nn is not None and i_nn <= i <= i_nn_het else 'than')
        sep = ' ' * (k_dau if vung == 'dau' else k_cuoi)
        chu = sep.join(m['chu'] for m in r['segs'])
        if vung == 'dau':
            trai = any((m['x0'] + m['x1']) / 2 < div for m in r['segs'])
            if co_ke and not da_ke and da_trai and not trai: chu = '————— ' + chu; da_ke = True
            da_trai = da_trai or trai
        if thut and vung != 'dau':
            chu = ' ' * max(0, round((r['segs'][0]['x0'] - L) / 5.5)) + chu
        trong = False
        if i > 0:
            p = R[i - 1]
            ho = p['trang'] == r['trang'] and (r['top'] - p['bot']) > med.get(r['trang'], 99) + 2.5
            if vung == 'cuoi' and i > i_nn:
                if r['segs'][0]['chu'][:1] in SN.DAU_MUC and (r['segs'][0]['x0'] + r['segs'][0]['x1']) / 2 < div:
                    muc_nn += 1
                    if muc_nn > 1: trong = rng.random() < P['trong_giua_nn']['p']
                elif i == i_nn_het and all((m['x0'] + m['x1']) / 2 >= div for m in r['segs']):
                    trong = rng.random() < P['trong_truoc_ho_ten']['p']
            elif ho:
                pr = P['trong_sau_dau']['p'] if (i <= i_rong) else P['trong_giua_doan']['p']
                trong = rng.random() < pr
        dong_ra.append(chu); trong_m12.append(trong)
    m12 = ''.join(('\n' if tr else '') + d + '\n' for d, tr in zip(dong_ra, trong_m12))
    kt = ''.join(d + '\n' for d in dong_ra)
    return m12, kt, {'k_cot_dau': k_dau, 'k_cot_cuoi': k_cuoi, 'ke_tien_to': co_ke and da_ke, 'giu_thut': thut, 'so_dong_trong': sum(trong_m12),
                     'so_dong': len(dong_ra), 'hat_giong': f'{docid}|nhap_m12|20261210'}


def chay(pdf_path, ra, docid=None):
    docid = docid or os.path.basename(pdf_path).rsplit('.', 1)[0]
    sha = SN.sha256_tep(pdf_path); SN.chan_tap_kiem(pdf_path, docid, sha)
    P = json.load(open(THAM_SO, encoding='utf-8'))
    os.makedirs(ra, exist_ok=True)
    lay, bo = layout(pdf_path)
    m12, kt, meta = nhap(pdf_path, docid, P)
    for ten, nd in (('layout', lay), ('nhap_m12', m12), ('nhap_khong_trong', kt)):
        open(os.path.join(ra, f'{docid}.{ten}.txt'), 'w', encoding='utf-8').write(nd)
    meta.update({'docid': docid, 'sha256_pdf': sha, 'layout_bo_dong_ky_so': bo, 'sha256_tham_so': SN.sha256_tep(THAM_SO),
                 'sha256_cong_cu': SN.sha256_tep(os.path.abspath(__file__)), 'pdftotext': subprocess.run(['pdftotext', '-v'], capture_output=True).stderr.decode().split('\n')[0]})
    json.dump(meta, open(os.path.join(ra, f'{docid}.dau_vao.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return meta


if __name__ == '__main__':
    a = sys.argv[1:]; docid = None
    if '--docid' in a: i = a.index('--docid'); docid = a[i + 1]; del a[i:i + 2]
    if len(a) < 2: sys.exit(__doc__)
    print(json.dumps(chay(a[0], a[1], docid), ensure_ascii=False))
