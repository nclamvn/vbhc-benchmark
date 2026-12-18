"""QĐ-62 · đo một hệ trên 41 đề m3 T1 + 153 đề m12 (giao thức 2.0, cấu hình sản phẩm m11): luật 13 (tự thêm) và điểm T1.
  python3 scripts/do_qd62.py <nhãn> <tệp m3 T1> <tệp m12>   → in một dòng JSON, ghi ket_qua/qd62/do_<nhãn>.json
Bộ bắt: ban_soan_thao/loi.py ở commit ghi trong DECISIONS QĐ-62 (mọi nhánh, kể cả mốc v6, đo bằng cùng một bản).
Đầu vào đối chiếu = lời yêu cầu đã kèm tư liệu tra cứu và mục bộ máy (đúng chữ mô hình nhận)."""
import collections, contextlib, io, json, os, re, subprocess, sys
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(G); sys.path[:0] = ['scripts', 'ban_soan_thao']
os.environ.setdefault('VBHC_SOT_BAN', 'v1.1'); os.environ.setdefault('VBHC_TRA_CUU', 'm11')   # đúng cấu hình sản phẩm khi sinh bài
import loi, tra_cuu
_TC = None
def de_that(de):
    """Lời yêu cầu mô hình thật sự nhận (giao thức 2.0: kèm tư liệu tra cứu và mục bộ máy), như chay_mlx.py --tra-cuu."""
    global _TC
    if _TC is None: _TC = tra_cuu.tao()
    return tra_cuu.lam_giau_de(de, _TC, 8)
def ngay_de(de):
    m = re.search(r'Ngày ban hành:\s*ngày\s+(\d{1,2})\s+tháng\s+(\d{1,2})\s+năm\s+(\d{4})', de)
    return f'{int(m.group(3)):04d}-{int(m.group(2)):02d}-{int(m.group(1)):02d}' if m else ''
def loai(c):
    return {'ten_nguoi_tu_them': 'ten_nguoi', 'don_vi_tu_them': 'don_vi'}.get(c['ma']) or ('ngay' if loi.RE_NGAY_ND.search(c['doi_tuong']) else 'so_lieu')
def l13(f_de, f_ra):
    DE = {json.loads(l)['id']: json.loads(l) for l in open(f_de, encoding='utf-8')}
    RA = [r for r in map(json.loads, open(f_ra, encoding='utf-8')) if r.get('id') in DE and DE[r['id']]['nhiem_vu'] == 'T1' and isinstance(r.get('tra_loi'), str)]
    d = collections.Counter()
    for r in RA:
        de = de_that(DE[r['id']]['de']); k = {loai(c) for c in loi.kiem_noi_dung(r['tra_loi'], de, ngay_de(de), soan=True) if c['nhom'] == 'khong_co_trong_dau_vao'}
        t = r['tra_loi']; d['dia_danh_ho_ten'] += bool(re.search(r'\[Họ và tên\],?\s*ngày', t[:800]))
        d['bo_truong_hong'] += bool(re.search(r'(Bộ|Thứ) trưởng \[Họ và tên\]\s+(?!(?:biết|chủ|chỉ|kiểm|là|có|đã|giao|đề|ký|yêu|quyết|xem|trực|tiếp|làm|được|và|tại|về|thay|phụ|việc)\b)[a-zà-ỹđ]', t))
        d.update(k); d['bat_ky'] += bool(k); d['cho_trong'] += r['tra_loi'].count('…') + len(re.findall(r'\[[^\]\n]{1,40}\]', r['tra_loi']))
    return len(RA), d
def t1(f_ra, f_da):
    with contextlib.redirect_stdout(io.StringIO()): pass
    out = subprocess.run([sys.executable, 'scripts/cham_diem.py', f_ra, f_da], capture_output=True, text=True).stdout
    j = json.loads(out[out.index('{'):]); return j['T1']['diem'], j['T1']['the_thuc'], j['T1']['n']
if __name__ == '__main__':
    nhan, f3, f12 = sys.argv[1:4]; kq = {'nhan': nhan}
    n3, d3 = l13('m3/test_de.jsonl', f3); n12, d12 = l13('m12/de.jsonl', f12); n = n3 + n12
    for k in ('bat_ky', 'ten_nguoi', 'don_vi', 'ngay', 'so_lieu', 'dia_danh_ho_ten', 'bo_truong_hong'): kq[k] = round((d3[k] + d12[k]) / n, 3)
    kq['cho_trong_moi_bai'] = round((d3['cho_trong'] + d12['cho_trong']) / n, 1); kq['so_bai'] = n
    s3, tt3, m3 = t1(f3, 'm3/test_dap_an.jsonl'); s12, tt12, m12 = t1(f12, 'm12/dap_an.jsonl')
    kq['T1'] = round((s3 * m3 + s12 * m12) / (m3 + m12), 1); kq['the_thuc'] = round((tt3 * m3 + tt12 * m12) / (m3 + m12), 1); kq['so_bai_cham_T1'] = m3 + m12
    os.makedirs('ket_qua/qd62', exist_ok=True); json.dump(kq, open(f'ket_qua/qd62/do_{nhan}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps(kq, ensure_ascii=False))
