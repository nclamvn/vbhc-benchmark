"""QĐ-74 · Bài có nêu số hiệu văn bản, mã số doanh nghiệp, số điện thoại, thư điện tử mà lời yêu cầu không có hay không.
Bộ kiểm cũ (T1, luật 13) bỏ qua số hiệu "không kiểm được", nên B8 bịa số hiệu ở 7/10 bài mà mọi cổng đều không thấy (25/12/2026).
  python3 scripts/so_ngoai_de.py do <nhãn> <tệp m3> <tệp m12> [tệp de_y]    → ket_qua/qd74/so_<nhãn>.json
  python3 scripts/so_ngoai_de.py cong <nhãn mới> <nhãn B4>                  → cổng QĐ-74: không hơn B4 quá 0,5 điểm phần trăm; mã thoát 0 đạt, 3 trượt
  python3 scripts/so_ngoai_de.py hoc <tệp train.jsonl> …                    → soi bài mẫu trong tập học"""
import collections, json, os, re, sys
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
H = 'A-ZĐƯÔƠÂĂÊ'
RE_SH = re.compile(rf'(?<![\w/…])\d{{1,5}}(?:\s?/\s?\d{{4}})?\s?/\s?[{H}][\w{H}đ&.\-]{{1,25}}|(?<![\w/…])\d{{1,4}}\s?-\s?[{H}]{{2,4}}\s?/\s?[{H}]{{2,8}}')
RE_MA = re.compile(r'(?<![\d/.,])\d{10}(?:-\d{3})?(?![\d/])'); RE_DT = re.compile(r'(?<![\d/.,])(?:\+84|0)\d{1,3}[ .\-]?\d{3}[ .\-]?\d{3,4}(?![\d/])'); RE_EM = re.compile(r'[\w.\-]+@[\w\-]+\.[\w.]*\w')
LOAI = (('so_hieu', RE_SH), ('dien_thoai', RE_DT), ('ma_so', RE_MA), ('thu_dien_tu', RE_EM))
gon = lambda t: re.sub(r'[\s]+', '', t)
def loi_so(k, x):
    """Phần dùng để so với đầu vào: số hiệu lấy tới hết khối chữ đầu ("5389/UBND" của "5389/UBND- KTN"), để không báo oan vì đuôi bị ngắt dòng."""
    x = gon(x); m = re.match(rf'\d+(?:/\d{{4}})?/[{H}]+\d*|\d+-[{H}]+/[{H}]+', x) if k == 'so_hieu' else None
    return m.group(0) if m else x
def ngoai(u, t):
    """[(loại, chuỗi trong bài, vị trí đầu, vị trí cuối)] của các số không có trong đầu vào."""
    uu = gon(u); ra = []
    for k, r in LOAI:
        for m in r.finditer(t):
            if any(a <= m.start() < b for _, _, a, b in ra): continue
            if not re.search(r'(?<!\d)' + re.escape(loi_so(k, m.group(0))), uu): ra.append((k, m.group(0), m.start(), m.end()))
    return sorted(ra, key=lambda x: x[2])
chu = lambda t: re.sub(r'\W+', ' ', t.lower()).strip()
RE_NGOAC = re.compile(r'(?<=[“"])[^”"]{15,200}(?=[”"])'); RE_BAO = re.compile(r'(?i)(?<!\w)báo(?! cáo)(?!\w)|bài (?:viết|báo)|thông tấn xã')
def bai_bao(uu, t):
    """QĐ-75 · Tên bài báo trong ngoặc kép mà đầu vào (đã qua chu()) không có: [(đầu, cuối)]."""
    return [(m.start(), m.end()) for m in RE_NGOAC.finditer(t) if chu(m.group(0)) not in uu and RE_BAO.search(t[max(0, m.start() - 160):m.start()])]
def tong(L):
    n = bb = 0; b = collections.Counter(); luot = collections.Counter(); vd = []
    for i, u, t in L:
        n += 1; x = ngoai(u, t); bb += bool(bai_bao(chu(u), t)); luot.update(k for k, *_ in x)
        for k in {k for k, *_ in x}: b[k] += 1
        b['bat_ky'] += bool(x); vd += [f"{i}: {x[0][1] if x[0][0] == 'so_hieu' else '(' + x[0][0] + ')'}"] if x else []   # không ghi lại số điện thoại, mã số, thư điện tử
    return {'so_bai': n, 'bai_co_ten_bai_bao_bia': round(bb / max(1, n), 3), 'bai_co_so_ngoai_de': round(b['bat_ky'] / max(1, n), 3), 'bai': dict(b), 'luot': dict(luot), 'vi_du': vd[:12]}
def do(nhan, f3, f12, fy=None):
    os.chdir(G); sys.path[:0] = ['scripts', 'ban_soan_thao']; import do_qd62 as Q; DE = {}
    for f in ('m3/test_de.jsonl', 'm12/de.jsonl'):
        for r in map(json.loads, open(f, encoding='utf-8')):
            if r.get('nhiem_vu', 'T1') == 'T1': DE[r['id']] = Q.de_that(r['de'])
    kq = {'nhan': nhan, 'chi_trich_yeu': tong([(r['id'], DE[r['id']], r['tra_loi']) for f in (f3, f12) for r in map(json.loads, open(f, encoding='utf-8')) if r['id'] in DE])}
    if fy:
        DY = {r['id']: r['de'] for r in map(json.loads, open('m21/de_y.jsonl', encoding='utf-8'))}; kq['co_y'] = tong([(r['id'], DY[r['id']], r['tra_loi']) for r in map(json.loads, open(fy, encoding='utf-8'))])
    os.makedirs('ket_qua/qd74', exist_ok=True); json.dump(kq, open(f'ket_qua/qd74/so_{nhan}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(nhan, '| bài nêu số hiệu, mã số, điện thoại ngoài đầu vào:', ' | '.join(f"{k} {v['bai_co_so_ngoai_de']:.1%} ({v['bai'].get('bat_ky', 0)}/{v['so_bai']})" for k, v in kq.items() if k != 'nhan'))
if __name__ == '__main__':
    if len(sys.argv) < 3: sys.exit(__doc__)
    if sys.argv[1] == 'do': do(*sys.argv[2:])
    elif sys.argv[1] == 'cong':
        A, B = (json.load(open(f'{G}/ket_qua/qd74/so_{x}.json', encoding='utf-8')) for x in sys.argv[2:4]); ok = True
        for k in ('chi_trich_yeu', 'co_y'):
            if k not in A: continue
            for o, ten in (('bai_co_so_ngoai_de', 'số hiệu, mã số, điện thoại ngoài đầu vào'), ('bai_co_ten_bai_bao_bia', 'tên bài báo tự đặt')):
                x, y = A[k][o], B.get(k, {}).get(o, 0.0); d = x <= y + .005 + 1e-9; ok &= d
                print(f"{'ĐẠT  ' if d else 'TRƯỢT'} {ten} ({'chỉ trích yếu' if k == 'chi_trich_yeu' else 'có ý chỉ đạo'})  {sys.argv[2]}={x}   {sys.argv[3]}={y if k in B else 'chưa có, tính là 0'}")
        sys.exit(0 if ok else 3)
    else:
        for f in sys.argv[2:]:
            R = [json.loads(l)['messages'] for l in open(f, encoding='utf-8')]; print(f, json.dumps(tong([(str(i), m[-2]['content'], m[-1]['content']) for i, m in enumerate(R) if m[-2]['content'].startswith('Soạn')]), ensure_ascii=False))
