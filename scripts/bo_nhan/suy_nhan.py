#!/usr/bin/env python3
"""suy_ban_hanh_v0.2 — suy nhãn vai trò khối TẤT ĐỊNH từ PDF đã ban hành (sinh từ Word, có lớp chữ). Nhãn ghi "AI kiểm".

Bắt đầu từ bản pilot của H_B (/home/claude/hoi_dong/H_B/suy_nhan.py, sha256 133f2e85…), viết lại theo
docs/bo_nhan/luoc_do.md (QĐ-40):
- Bộ vai theo ô NĐ 30 (quoc_hieu, tieu_ngu, co_quan, so_ky_hieu, dia_danh_ngay, ten_loai, trich_yeu, vv, do_khan,
  kinh_gui, kinh_gui_muc, chu_the, can_cu, menh_lenh, dieu, muc, doan, nn_tieu, nn, o12, ky_chuc_vu, ky_ho_ten,
  pl_tieu, khac). Không dùng tên vai của vb.js; không đọc biểu thức chính quy của vb.js.
- Mỗi khối có trang, bbox (toạ độ pdfplumber, gốc góc trên trái, đơn vị pt), `dong` (từng mảnh dòng kèm số hàng),
  `dau_hieu` là SỐ ĐO thật: cỡ chữ trung vị, tỉ lệ ký tự đậm/nghiêng theo tên phông, canh, thụt so với lề trái.
- Nguyên tắc độ tin: vai được quyết bằng ĐỊNH DẠNG + VỊ TRÍ. Chữ chỉ được dùng để HẠ độ tin (khi chữ trái định dạng)
  hoặc, ở chỗ định dạng không đủ, để gán vai với độ tin tối đa `vua` (`dua_vao_chu: true`). Không khối nào chỉ dựa
  vào chữ mà được `chac`.
- Phụ lục, bảng (ô bảng), đường kẻ: `khong_ro` hoặc `khac`, không bao giờ thành vai khối ký.

Sửa các lỗi H_C (H_C_phan_bien.md §1): sập KeyError 'tu' (không còn trường tu/den); số trang giữa trang → khac;
phụ lục/bảng → khong_ro; "PHỤ LỤC" không thành ky_chuc_vu (vùng khối ký dừng ở họ tên người ký / hết trang);
dòng tràn mục Kính gửi nối vào mục; "Điều"/"Căn cứ" chỉ `chac` khi có định dạng độc lập (đậm đầu đoạn sau mệnh lệnh,
căn cứ nghiêng); ô 12 cùng dòng "Lưu: …" tách riêng khi khác cỡ chữ, nếu không thì cả khối `khong_ro`;
"Số:" và "/UBND-…" bị tách vì để trống số → gộp theo cột.

Dùng:  python3 -I suy_nhan.py <tệp.pdf> <thư_mục_ra> <loai: cong_van|thong_bao|quyet_dinh|cong_dien> [--docid ID]
Ra:    <thư_mục_ra>/<docid>.nhan.json
Chặn: từ chối PDF có docid hoặc sha256 nằm trong docs/bo_nhan/mau_kiem.json (tập kiểm).
"""
import sys, os, re, json, hashlib, unicodedata
from collections import Counter
import pdfplumber

PHIEN_BAN = 'suy_ban_hanh_v0.3'
DUONG_SCRIPT = os.path.abspath(__file__)
MAU_KIEM = os.path.join(os.path.dirname(DUONG_SCRIPT), '..', '..', 'docs', 'bo_nhan', 'mau_kiem.json')
MAU_KIEM_V2 = os.path.join(os.path.dirname(DUONG_SCRIPT), '..', '..', 'docs', 'bo_nhan', 'mau_kiem_v2.json')
NFC = lambda s: unicodedata.normalize('NFC', s)
O_ND30 = {'quoc_hieu': '1', 'tieu_ngu': '1', 'co_quan': '2', 'so_ky_hieu': '3', 'dia_danh_ngay': '4', 'ten_loai': '5a',
          'trich_yeu': '5a', 'vv': '5b', 'do_khan': '10b', 'kinh_gui': '9a', 'kinh_gui_muc': '9a', 'chu_the': '6', 'dien': '9a', 'dien_muc': '9a',
          'can_cu': '6', 'menh_lenh': '6', 'dieu': '6', 'muc': '6', 'doan': '6', 'nn_tieu': '9b', 'nn': '9b', 'o12': '12',
          'ky_chuc_vu': '7a,7b', 'ky_ho_ten': '7c', 'pl_tieu': '—', 'khac': '—'}
THU_TU_TIN = ['khong_ro', 'vua', 'chac']
RE_KE = re.compile(r'^[\s_\-–—―.·]{3,}$')
DAU_MUC = '-–+•'


def sha256_tep(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def cong_da_dong_bang(vong=2):
    """Chỉ mở mẫu kiểm khi chạy cổng: VBHC_CHAY_CONG=<vòng> và sha256 mọi tệp trong docs/bo_nhan/dong_bang[_v2].json khớp
    (tệp đóng băng do điều phối tạo và commit trước khi chạy)."""
    if os.environ.get('VBHC_CHAY_CONG') != str(vong): return False
    goc = os.path.join(os.path.dirname(DUONG_SCRIPT), '..', '..')
    f = os.path.join(goc, 'docs', 'bo_nhan', 'dong_bang.json' if vong == 1 else f'dong_bang_v{vong}.json')
    if not os.path.exists(f): return False
    db = json.load(open(f, encoding='utf-8'))['sha256']
    return all(os.path.exists(os.path.join(goc, p)) and sha256_tep(os.path.join(goc, p)) == h for p, h in db.items())


def chan_tap_kiem(pdf_path, docid, sha):
    """Từ chối mở văn bản thuộc mẫu kiểm (QĐ-40, QĐ-41):
    - docs/bo_nhan/mau_kiem_v2.json (vòng 2): mọi docid/sha256, trừ khi VBHC_CHAY_CONG=2 và dong_bang_v2.json khớp;
    - docs/bo_nhan/mau_kiem.json (vòng 1): văn bản vai_tro=du_phong vẫn bị cấm; văn bản 'cong' nay là tập phát triển."""
    if os.path.exists(MAU_KIEM_V2):
        m = json.load(open(MAU_KIEM_V2, encoding='utf-8'))['mau']
        if (docid in {x['docid'] for x in m} or sha in {x.get('sha256') for x in m}) and not cong_da_dong_bang(2):
            sys.exit(f'TỪ CHỐI: {docid} thuộc mẫu kiểm vòng 2 (docs/bo_nhan/mau_kiem_v2.json) — chỉ mở khi VBHC_CHAY_CONG=2 và dong_bang_v2.json khớp.')
    if os.path.exists(MAU_KIEM):
        m = [x for x in json.load(open(MAU_KIEM, encoding='utf-8')).get('mau', []) if x.get('vai_tro') == 'du_phong']
        if (docid in {x['docid'] for x in m} or sha in {x.get('sha256') for x in m}) and not cong_da_dong_bang(1):
            sys.exit(f'TỪ CHỐI: {docid} là dự phòng vòng 1 (docs/bo_nhan/mau_kiem.json) — không mở.')


# ------------------------------------------------------------------ ký tự → mảnh dòng → hàng
def kieu_phong(fn):
    fn = fn.split('+')[-1]
    return ('Bold' in fn or 'Black' in fn or 'Heavy' in fn), ('Italic' in fn or 'Oblique' in fn)


def ten_phong(fn):
    return fn.split('+')[-1]


def la_hoa(s):
    c = re.sub(r'[^A-Za-zÀ-ỹĐđ]', '', s)
    return len(c) >= 2 and c == c.upper() and c != c.lower()


def tao_manh(cs):
    """Mảnh dòng (đoạn liền trên một hàng) từ danh sách ký tự đã xếp theo x."""
    ink = [c for c in cs if c['text'].strip()]
    if not ink: return None
    txt = ''; prev = None
    for c in cs:
        if not c['text'].strip():
            if txt and not txt.endswith(' '): txt += ' '
        else:
            if prev is not None and c['x0'] - prev['x1'] > 0.25 * c['size'] and not txt.endswith(' '): txt += ' '
            txt += c['text']; prev = c
    txt = NFC(txt.strip())
    bi = [kieu_phong(c['fontname']) for c in ink]
    sz = sorted(c['size'] for c in ink)
    return {'cs': cs, 'chu': txt, 'trang': ink[0].get('page_number'), 'x0': ink[0]['x0'], 'x1': max(c['x1'] for c in ink), 'top': min(c['top'] for c in ink),
            'bot': max(c['bottom'] for c in ink), 'tl_dam': sum(b for b, _ in bi) / len(bi), 'tl_nghieng': sum(i for _, i in bi) / len(bi),
            'co': sz[len(sz) // 2], 'co_min': sz[0], 'dam_dau': bi[0][0], 'nghieng_dau': bi[0][1],
            'phong': Counter(ten_phong(c['fontname']) for c in ink).most_common(1)[0][0], 'ke': bool(RE_KE.match(txt))}


def tach_manh(m, k):
    """Tách mảnh tại ký tự có mực thứ k (k ký tự mực đầu ở mảnh trái)."""
    n = 0
    for i, c in enumerate(m['cs']):
        if c['text'].strip():
            if n == k: return tao_manh(m['cs'][:i]), tao_manh(m['cs'][i:])
            n += 1
    return m, None


def gop_manh(ms):
    cs = sorted([c for m in ms for c in m['cs']], key=lambda c: c['x0'])
    return tao_manh(cs)


def hang_cua_trang(pg):
    cs = [c for c in pg.chars if c.get('upright', True) and (c['text'].strip() or c['text'] == ' ')]
    cs.sort(key=lambda c: (round(c['bottom'], 1), c['x0']))
    hang = []
    for c in cs:
        dat = None
        for r in reversed(hang[-6:]):
            if abs(r['base'] - c['bottom']) <= 0.35 * min(c['size'], r['co']): dat = r; break
        if dat is None:
            if not c['text'].strip(): continue
            dat = {'base': c['bottom'], 'co': c['size'], 'cs': []}; hang.append(dat)
        dat['cs'].append(c)
    for r in hang:
        r['top'] = min(c['top'] for c in r['cs']); r['bot'] = max(c['bottom'] for c in r['cs'])
        r['comax'] = max(c['size'] for c in r['cs'] if c['text'].strip())
    for r in list(hang):
        ink = [c for c in r['cs'] if c['text'].strip()]
        if len(ink) > 4: continue
        for h in hang:
            if h is r or h['comax'] < r['comax'] / 0.75: continue
            cy = (r['top'] + r['bot']) / 2
            if h['top'] - 1 <= cy <= h['bot'] + 1 and min(c['x0'] for c in ink) >= min(c['x0'] for c in h['cs']) - 2 and max(c['x1'] for c in ink) <= max(c['x1'] for c in h['cs']) + 30:
                h['cs'] += ink; hang.remove(r); break   # chỉ số trên/dưới thuộc dòng chữ chứa nó
    out = []
    for r in hang:
        cs = sorted(r['cs'], key=lambda c: c['x0']); segs = []; cur = []; last = None
        for c in cs:
            if c['text'].strip() and last is not None and c['x0'] - last['x1'] > 15: segs.append(cur); cur = []
            cur.append(c)
            if c['text'].strip(): last = c
        if cur: segs.append(cur)
        S = [m for m in (tao_manh(s) for s in segs) if m]
        if S: out.append({'segs': S, 'top': min(m['top'] for m in S), 'bot': max(m['bot'] for m in S)})
    out.sort(key=lambda r: (r['top'], r['segs'][0]['x0']))
    return out


def doc_pdf(pdf_path):
    """Đọc PDF → danh sách hàng (mọi trang) và lề từng trang. Dùng chung cho dung_dau_vao.py (chỉ hình học, không vai)."""
    pdf = pdfplumber.open(pdf_path)
    rows = []; trang = []
    for pn, pg in enumerate(pdf.pages, 1):
        pg = pg.dedupe_chars(tolerance=1)
        HR = hang_cua_trang(pg)
        try:
            bang = []
            for tb in pg.find_tables():   # bảng thật: ≥ 2 hàng có ≥ 2 ô có chữ, ≤ 15 cột (loại lưới giả do tô nền từng chữ)
                ex = tb.extract(); ncot = max(len(r) for r in ex) if ex else 0
                if 2 <= ncot <= 15 and sum(1 for r in ex if sum(1 for c in r if c and c.strip()) >= 2) >= 2: bang.append(tb.bbox)
        except Exception:
            bang = []
        mot = [r['segs'][0] for r in HR if len(r['segs']) == 1 and not r['segs'][0]['ke']]
        rong = [m for m in mot if m['x1'] - m['x0'] > 0.55 * pg.width]
        if len(rong) >= 3:
            xs = sorted(m['x0'] for m in rong); xe = sorted(m['x1'] for m in rong)
            L, R = xs[len(xs) // 10], xe[-1 - len(xe) // 10]
        else:
            L, R = None, None
        trang.append({'so': pn, 'rong': pg.width, 'cao': pg.height, 'L': L, 'R': R, 'bang': bang})
        for r in HR:
            r['trang'] = pn
            for m in r['segs']: m['trang'] = pn
            rows.append(r)
    Ls = [t['L'] for t in trang if t['L'] is not None]; Rs = [t['R'] for t in trang if t['R'] is not None]
    Lm = sorted(Ls)[len(Ls) // 2] if Ls else 85.0; Rm = sorted(Rs)[len(Rs) // 2] if Rs else 539.0
    for t in trang:
        if t['L'] is None: t['L'] = Lm
        if t['R'] is None: t['R'] = Rm
    for i, r in enumerate(rows): r['hang'] = i
    return rows, trang, pdf


def la_so_trang(r, t):
    if len(r['segs']) != 1: return False
    m = r['segs'][0]
    if not re.fullmatch(r'[-–\s]*\d{1,3}[-–\s]*', m['chu']): return False
    giua = abs((m['x0'] + m['x1']) / 2 - t['rong'] / 2) <= 40 or abs((m['x0'] + m['x1']) / 2 - (t['L'] + t['R']) / 2) <= 40
    return giua and (m['top'] < 0.12 * t['cao'] or m['bot'] > 0.88 * t['cao'])


def trong_bang(r, t):
    for (x0, y0, x1, y1) in t['bang']:
        cy = (r['top'] + r['bot']) / 2
        if y0 - 2 <= cy <= y1 + 2 and any(x0 - 2 <= (m['x0'] + m['x1']) / 2 <= x1 + 2 for m in r['segs']): return True
    return False


# ------------------------------------------------------------------ dấu hiệu đo được
def dau_hieu(ms, T):
    ink = [c for m in ms for c in m['cs'] if c['text'].strip()]
    sz = sorted(c['size'] for c in ink); bi = [kieu_phong(c['fontname']) for c in ink]
    t = T[ms[0]['trang'] - 1]; L, R = t['L'], t['R']
    x0 = ms[0]['x0']; x1s = [m['x1'] for m in ms]
    tam = (min(m['x0'] for m in ms) + max(x1s)) / 2
    xa = min(m['x0'] for m in ms); xb = max(x1s)
    if len(ms) > 1 and all(m['x1'] >= R - 12 for m in ms[:-1]) and min(m['x0'] for m in ms[1:]) <= L + 6: can = 'deu'
    elif abs(tam - (L + R) / 2) <= 22 and xa > L + 20 and xb < R - 20: can = 'giua'
    elif len(ms) == 1 and ms[0]['x0'] <= L + 60 and ms[0]['x1'] >= R - 12: can = 'deu'
    elif xa > L + 0.35 * (R - L): can = 'phai'
    else: can = 'trai'
    return {'co_pt': round(sz[len(sz) // 2] * 2) / 2 if sz else None,
            'dam': (sum(b for b, _ in bi) / len(bi)) >= 0.5 if bi else False,
            'nghieng': (sum(i for _, i in bi) / len(bi)) >= 0.5 if bi else False,
            'can': can, 'thut_pt': round(x0 - L, 1),
            'ty_le_dam': round(sum(b for b, _ in bi) / len(bi), 3) if bi else 0.0,
            'ty_le_nghieng': round(sum(i for _, i in bi) / len(bi), 3) if bi else 0.0,
            'dam_dau': bool(bi and bi[0][0]),
            'phong': Counter(ten_phong(c['fontname']) for c in ink).most_common(1)[0][0] if ink else None}


# ------------------------------------------------------------------ bộ suy
class Suy:
    def __init__(self, rows, T, loai):
        self.rows, self.T, self.loai = rows, T, loai
        self.khoi = []

    def L(self, m): return self.T[m['trang'] - 1]['L']
    def R(self, m): return self.T[m['trang'] - 1]['R']
    def W(self, m): return self.R(m) - self.L(m)
    def giua(self, m, tol=22):
        L, R = self.L(m), self.R(m)
        return abs((m['x0'] + m['x1']) / 2 - (L + R) / 2) <= tol and m['x0'] > L + 10 and m['x1'] < R - 10
    def phai(self, m): return (m['x0'] + m['x1']) / 2 > self.L(m) + 0.45 * self.W(m)
    def day(self, m): return m['x1'] >= self.R(m) - 12

    def them(self, vai, ms, do_tin, luat, chu=False, ly_do=None):
        ms = [m for m in ms if m]
        if not ms: return None
        k = {'vai': vai, 'ms': list(ms), 'do_tin': do_tin, 'luat': list(luat), 'dua_vao_chu': bool(chu)}
        if ly_do: k['ly_do'] = ly_do
        self.khoi.append(k); return k

    @staticmethod
    def ha(k, muc, luat=None):
        if THU_TU_TIN.index(muc) < THU_TU_TIN.index(k['do_tin']): k['do_tin'] = muc
        if luat: k['luat'].append(luat)

    # ---------------------------------------------------------- phần đầu (trang 1)
    def phan_dau(self, R1):
        """Trả về chỉ số hàng (trong R1) kết thúc phần đầu."""
        # gộp các mảnh cùng hàng, cùng cột (vd "Thái Bình, ngày     tháng   năm 2025" khi để trống ngày chờ ký số)
        R1m = []
        for r in R1[:12]:   # mảnh vắt qua đường chia cột (vd "THỦ TƯỚNG CHÍNH PHỦ  CỘNG HOÀ…" khoảng hở < 15 pt): tách ở khoảng hở lớn nhất
            moi = []
            for m in r['segs']:
                div = self.L(m) + 0.45 * self.W(m); ink = [c for c in m['cs'] if c['text'].strip()]
                if m['x0'] < div - 20 and m['x1'] > div + 20 and len(ink) > 4:
                    gaps = [(ink[k + 1]['x0'] - ink[k]['x1'], k) for k in range(len(ink) - 1)]
                    g, k = max(gaps)
                    if g >= 0.4 * ink[k]['size']:
                        a, b = tach_manh(m, k + 1)
                        if a and b and (a['x0'] + a['x1']) / 2 < div < (b['x0'] + b['x1']) / 2: moi += [a, b]; continue
                moi.append(m)
            r['segs'] = moi
        for r in R1:
            tr = [m for m in r['segs'] if not self.phai(m) and not m['ke']]; ph = [m for m in r['segs'] if self.phai(m) and not m['ke']]
            ke = [m for m in r['segs'] if m['ke']]
            segs = ([gop_manh(tr)] if tr else []) + ([gop_manh(ph)] if ph else []) + ke
            R1m.append(dict(r, segs=sorted(segs, key=lambda m: m['x0'])))
        R1 = R1m
        n = min(len(R1), 12)
        i_qh = next((i for i in range(n) for m in R1[i]['segs'] if self.phai(m) and m['tl_dam'] > .5 and la_hoa(m['chu']) and not m['ke']), None)
        if i_qh is None:
            return -1
        # cột phải: QH -> TN -> địa danh ngày tháng (nghiêng)
        trang_thai = 'qh'; i_dd = None; dd_chac = True
        for i in range(i_qh, n):
            for m in R1[i]['segs']:
                if not self.phai(m) or trang_thai == 'xong': continue
                if m['ke']: self.them('khac', [m], 'chac', ['ke_chu']); continue
                if trang_thai == 'qh' and m['tl_dam'] > .5 and la_hoa(m['chu']):
                    k = self.them('quoc_hieu', [m], 'chac', ['cot_phai', 'dam', 'in_hoa', 'dau_tien_cot_phai']); trang_thai = 'tn'
                    if 'CỘNG' not in m['chu'].upper(): self.ha(k, 'khong_ro', 'chu_trai_dinh_dang')
                elif trang_thai == 'tn' and m['tl_dam'] > .5:
                    k = self.them('tieu_ngu', [m], 'chac', ['cot_phai', 'dam', 'sau_quoc_hieu']); trang_thai = 'dd'
                    if la_hoa(m['chu']): self.ha(k, 'khong_ro', 'in_hoa_bat_thuong')
                elif trang_thai == 'dd' and m['tl_nghieng'] > .5:
                    k = self.them('dia_danh_ngay', [m], 'chac', ['cot_phai', 'nghieng', 'sau_tieu_ngu']); i_dd = i; trang_thai = 'xong'
                    if 'ngày' not in m['chu']: self.ha(k, 'vua', 'thieu_chu_ngay')
                elif trang_thai == 'dd' and re.search(r'ngày\s.*tháng', m['chu']):
                    self.them('dia_danh_ngay', [m], 'vua', ['cot_phai', 'khong_nghieng', 'chu_ngay_thang'], chu=True); i_dd = i; trang_thai = 'xong'; dd_chac = False
                else:
                    self.them('khac', [m], 'khong_ro', ['cot_phai_ngoai_luat'])
        # cột trái: cơ quan (dòng đậm cuối là cơ quan ban hành) -> Số -> V/v (liền dưới Số)
        trai = [(i, m) for i in range(0, n) for m in R1[i]['segs'] if not self.phai(m)]
        # gộp các mảnh cùng hàng, cùng cột (vd "Số:" … "/UBND-VP" khi để trống số chờ ký số)
        gop = []
        for i, m in trai:
            if m['ke']: self.them('khac', [m], 'chac', ['ke_chu']); continue
            if gop and gop[-1][0] == i: gop[-1] = (i, gop_manh([gop[-1][1], m]))
            else: gop.append((i, m))
        # khối tên cơ quan = các dòng cột trái liền mạch từ trên xuống (hở dọc < 0,9 cỡ chữ), dừng ở dòng đậm cuối của khối;
        # ô 3 (Số) = mảnh cột trái đầu tiên sau khối đó, đậm hay không (công điện TTg in đậm "Số"; 219026 "Số" nằm dưới dòng ngày)
        khoi_cq = []
        for i, m in gop:
            if not khoi_cq or (R1[i]['top'] - R1[khoi_cq[-1]]['bot'] < 0.9 * m['co'] and i != khoi_cq[-1]): khoi_cq.append(i)
            else: break
        dam_trong = [i for i in khoi_cq if any(mm['tl_dam'] > .5 for ii, mm in gop if ii == i)]
        i_cq_cuoi = max(dam_trong) if dam_trong else (khoi_cq[0] if khoi_cq and len(khoi_cq) > 1 else (khoi_cq[0] if khoi_cq else -1))
        i_so = None; trang_thai = 'cq'; i_vv_cuoi = None; vv = []
        for i, m in gop:
            if trang_thai == 'cq':
                la_so_chu = bool(re.match(r'Số\s*:', m['chu']))
                if i <= i_cq_cuoi and not la_so_chu:
                    self.them('co_quan', [m], 'chac' if dam_trong else 'vua', ['cot_trai', 'khoi_lien_mach_tren_so', 'dam' if m['tl_dam'] > .5 else 'khong_dam'])
                    continue
                k = self.them('so_ky_hieu', [m], 'chac', ['cot_trai', 'sau_khoi_co_quan'])
                if i <= i_cq_cuoi: self.ha(k, 'vua', 'tach_khoi_co_quan_theo_chu_So')
                if not re.search(r'Số|/', m['chu']): self.ha(k, 'khong_ro', 'chu_trai_dinh_dang')
                i_so = i; trang_thai = 'vv'; continue
            if trang_thai == 'vv':
                prev_bot = R1[i_vv_cuoi if i_vv_cuoi is not None else i_so]['bot']
                if R1[i]['top'] - prev_bot < 0.8 * m['co'] and m['x1'] < self.L(m) + 0.45 * self.W(m) + 30:
                    vv.append(m); i_vv_cuoi = i; continue
                trang_thai = 'xong'
        if vv:
            k = self.them('vv', vv, 'chac', ['cot_trai', 'lien_duoi_so'])
            if all(x['tl_dam'] > .5 for x in vv) and la_hoa(' '.join(x['chu'] for x in vv)):
                k['vai'] = 'do_khan'; k['do_tin'] = 'vua'; k['luat'].append('dam_in_hoa_duoi_so'); k['dua_vao_chu'] = True
        het = max([x for x in (i_qh, i_dd, i_so, i_vv_cuoi) if x is not None])
        # hàng cột trái chưa xét (sau n) không có; mảnh cột phải sau "xong" và trước het: đã gắn khac
        return het

    # ---------------------------------------------------------- thân
    def than(self, R):
        loai = self.loai
        pha = 'dau'; cur = None; prev = None; kg = None
        for r in R:
            ms = [m for m in r['segs'] if not m['ke']]
            for m in r['segs']:
                if m['ke']: self.them('khac', [m], 'chac', ['ke_chu'])
            if not ms:
                if pha == 'sau_ten_loai': pha = 'sau_ty'   # đường kẻ dưới trích yếu
                continue
            gap_max = max([b['x0'] - a['x1'] for a, b in zip(ms, ms[1:])] or [0])
            s = gop_manh(ms) if len(ms) > 1 else ms[0]
            L, Rr = self.L(s), self.R(s)
            giua, day = self.giua(s), self.day(s)
            thut = s['x0'] > L + 15
            hoa = la_hoa(s['chu']); ca_dam = s['tl_dam'] > .9; dam = s['tl_dam'] > .5
            gc = giua or abs((s['x0'] + s['x1']) / 2 - (L + Rr) / 2) <= 25   # canh giữa, kể cả dòng dài gần chạm hai lề
            khoi_moi = None
            # --- tên loại, trích yếu, chủ thể, mệnh lệnh
            if pha == 'dau' and loai != 'cong_van' and giua and dam and hoa and s['co'] >= 12.5:
                khoi_moi = self.them('ten_loai', [s], 'chac', ['giua', 'dam', 'in_hoa', 'dau_than']); pha = 'sau_ten_loai'
            elif pha == 'sau_ten_loai' and cur is not None and cur['vai'] == 'trich_yeu' and giua and dam and prev is not None and r['top'] - prev['bot'] < 0.6 * s['co']:
                cur['ms'].append(s); cur['luat'].append('dong_lien_mach'); prev = s; continue
            elif pha == 'sau_ten_loai' and dam and not hoa and (cur is None or cur['vai'] != 'trich_yeu' or prev is None or r['top'] - prev['bot'] < 0.9 * s['co']) and s['tl_nghieng'] < .5 and abs((s['x0'] + s['x1']) / 2 - (L + Rr) / 2) <= 25:   # trích yếu dài có thể gần chạm hai lề
                if cur and cur['vai'] == 'trich_yeu': cur['ms'].append(s); prev = s; continue
                khoi_moi = self.them('trich_yeu', [s], 'chac', ['giua', 'dam', 'chu_thuong', 'sau_ten_loai'])
            elif pha in ('sau_ten_loai', 'sau_ty') and loai == 'quyet_dinh' and gc and dam and hoa:
                if cur and cur['vai'] == 'chu_the': cur['ms'].append(s); prev = s; continue
                khoi_moi = self.them('chu_the', [s], 'chac', ['giua', 'dam', 'in_hoa', 'sau_trich_yeu']); pha = 'chu_the'
            elif pha == 'chu_the' and gc and dam and hoa and cur and cur['vai'] == 'chu_the':
                cur['ms'].append(s); prev = s; continue
            elif pha == 'can_cu' and loai == 'quyet_dinh' and giua and dam and hoa:
                khoi_moi = self.them('menh_lenh', [s], 'chac', ['giua', 'dam', 'in_hoa', 'sau_can_cu']); pha = 'than'
            if khoi_moi is not None:
                cur = khoi_moi; prev = s; continue
            if pha == 'sau_ten_loai': pha = 'sau_ty'
            if pha == 'chu_the': pha = 'can_cu'
            # --- Kính gửi (văn bản không phải quyết định, trước đoạn thân đầu tiên)
            if loai == 'cong_dien' and pha in ('dau', 'sau_ty') and (giua or re.search(r'(điện|Điện|Điên|điên)\s*:', s['chu'])) and s['x0'] > L + 40 and not day:
                # công điện: hàng canh giữa sau trích yếu, trước danh sách nơi nhận = dòng "… điện:" (vai dien, ô 9a)
                kg = self.them('dien', [s], 'chac' if giua else 'vua', ['cong_dien', 'giua' if giua else 'khong_giua', 'sau_trich_yeu'], chu=not giua)
                if not re.search(r'(điện|Điện|Điên|điên)\s*:?\s*$', s['chu']): self.ha(kg, 'khong_ro', 'thieu_chu_dien')
                kg['_dien'] = True; kg['_mot_noi'] = False; cur = kg; pha = 'kg'; prev = s; continue
            co_chu_kg = bool(re.match(r'Kính\s+gửi', s['chu']))
            vung_kg = loai == 'cong_van' and pha == 'dau' and s['x0'] > L + 60   # công văn: hàng không dạng đoạn giữa phần đầu và đoạn thân đầu = ô 9a
            if (vung_kg or (pha in ('dau', 'sau_ty') and loai != 'quyet_dinh' and co_chu_kg)):
                pha = 'kg'
                tin = 'chac' if vung_kg else 'vua'
                lu = ['cong_van_truoc_doan_dau', 'khong_dang_doan'] if vung_kg else ['chu_Kinh_gui', 'truoc_than']
                # tách nhãn và mục đầu nếu cùng hàng ("Kính gửi: - A;")
                mm = re.match(r'(Kính\s+gửi\s*:?)\s*(.*)$', s['chu'])
                sau = mm.group(2) if mm else ''
                if sau and sau[0] in DAU_MUC:
                    n_nhan = len(re.sub(r'\s', '', mm.group(1)))
                    a, b = tach_manh(s, n_nhan)
                    kg = self.them('kinh_gui', [a], tin, lu, chu=not vung_kg)
                    cur = self.them('kinh_gui_muc', [b], tin, ['gach_dau', 'cung_hang_nhan'])
                else:
                    kg = self.them('kinh_gui', [s], tin, lu, chu=not vung_kg); cur = kg
                if not co_chu_kg: self.ha(kg, 'khong_ro', 'thieu_chu_Kinh_gui')
                kg['_mot_noi'] = bool(sau and sau[0] not in DAU_MUC)
                prev = s; continue
            if pha == 'kg':
                la_gach = s['chu'][:1] in DAU_MUC; x_muc = kg.get('_x_muc')
                if la_gach and (x_muc is None or abs(s['x0'] - x_muc) <= 6) and s['x0'] > L + 20 and not kg.get('_mot_noi'):
                    cur = self.them('dien_muc' if kg.get('_dien') else 'kinh_gui_muc', [s], 'chac', ['gach_dau', 'duoi_nhan', 'gach_thang_hang'])
                    if x_muc is None: kg['_x_muc'] = s['x0']
                    prev = s; continue
                if cur is not kg and cur['vai'] in ('kinh_gui_muc', 'dien_muc') and not la_gach and s['x0'] > cur['ms'][0]['x0'] + 3 and r['top'] - prev['bot'] < 0.9 * s['co']:
                    cur['ms'].append(s); cur['luat'].append('dong_tran_thut_treo'); prev = s; continue
                dang_doan = (s['x0'] <= L + 60 and day) or (thut and s['x0'] < L + 60 and len(ms) == 1 and day)
                if not dang_doan and s['x0'] > L + 40:
                    if s['chu'][:1] in DAU_MUC:
                        cur = self.them('dien_muc' if kg.get('_dien') else 'kinh_gui_muc', [s], 'chac', ['gach_dau', 'duoi_nhan_kinh_gui', 'khong_dang_doan'])
                    elif cur is kg and not kg.get('_mot_noi'):
                        cur = self.them('dien_muc' if kg.get('_dien') else 'kinh_gui_muc', [s], 'vua', ['khong_gach', 'duoi_nhan_kinh_gui'], chu=True)
                    elif cur is not kg and cur['vai'] in ('kinh_gui_muc', 'dien_muc') and re.search(r'[;.]$', prev['chu']) and cur['ms'][0]['chu'][:1] not in DAU_MUC:
                        cur = self.them(cur['vai'], [s], 'vua', ['khong_gach', 'dong_truoc_ket_cham_phay'], chu=True)
                    else:
                        cur['ms'].append(s); cur['luat'].append('dong_tran_noi')
                    prev = s; continue
                pha = 'than'
            # --- đoạn
            if cur is not None and cur.get('_doan') and not thut and not giua and prev is not None:
                if self.day(prev):
                    if s['chu'][:1] in DAU_MUC and re.search(r'[.;:]$', prev['chu']):
                        pass   # mở đoạn mới bằng gạch đầu dòng sau dòng kết câu (dựa vào chữ) -> xử lý dưới như đoạn mới
                    else:
                        cur['ms'].append(s); prev = s
                        if gap_max > 60: self.ha(cur, 'khong_ro', 'nhieu_cot_ngang')
                        continue
                else:
                    k = self.phan_loai_doan(s, pha, thut=False)
                    self.ha(k, 'khong_ro', 'khong_thut_sau_dong_ngan')
                    if gap_max > 60: self.ha(k, 'khong_ro', 'nhieu_cot_ngang')
                    cur = k; prev = s; continue
            if cur is not None and cur['vai'] == 'muc' and ca_dam and hoa and prev is not None and (giua or not thut) and r['top'] - prev['bot'] < 0.6 * s['co']:
                cur['ms'].append(s); prev = s; continue
            if pha in ('sau_ty', 'dau') and loai == 'quyet_dinh':
                pha = 'can_cu'
            k = self.phan_loai_doan(s, pha, thut=thut)
            if not thut and not giua and k['vai'] != 'muc':
                self.ha(k, 'vua', 'mo_doan_khong_thut')
            if s['chu'][:1] in DAU_MUC and not thut and prev is not None and self.day(prev):
                self.ha(k, 'vua', 'mo_bang_gach_dau_chu')
            if gap_max > 60: self.ha(k, 'khong_ro', 'nhieu_cot_ngang')
            if pha in ('dau', 'sau_ty'): pha = 'than'
            cur = k; prev = s

    def phan_loai_doan(self, s, pha, thut):
        loai = self.loai
        ca_dam = s['tl_dam'] > .9; dau_dam = s['dam_dau'] and not ca_dam; ca_ng = s['tl_nghieng'] > .9
        hoa = la_hoa(s['chu']); chu = s['chu']
        la_dieu_chu = bool(re.match(r'Điều\s+\d+', chu))
        if pha == 'can_cu':
            if ca_ng: k = self.them('can_cu', [s], 'chac', ['nghieng', 'truoc_menh_lenh'])
            else: k = self.them('can_cu', [s], 'vua', ['khong_nghieng', 'truoc_menh_lenh'])
            if la_dieu_chu: self.ha(k, 'khong_ro', 'chu_Dieu_truoc_menh_lenh')
        elif ca_dam and hoa:
            k = self.them('muc', [s], 'chac', ['dam_ca_doan', 'in_hoa', 'trong_than'])
        elif ca_dam and re.match(r'[IVXLC]+\.\s', chu):
            k = self.them('muc', [s], 'vua', ['dam_ca_doan', 'chu_so_la_ma'], chu=True)
        elif loai == 'quyet_dinh' and pha == 'than' and dau_dam:
            k = self.them('dieu', [s], 'chac', ['dam_dau_doan', 'sau_menh_lenh'])
            if not la_dieu_chu: self.ha(k, 'khong_ro', 'dam_dau_khong_phai_Dieu')
        elif loai == 'quyet_dinh' and pha == 'than' and ca_dam and la_dieu_chu:
            k = self.them('dieu', [s], 'vua', ['dam_ca_doan', 'sau_menh_lenh', 'chu_Dieu'], chu=True)
        elif ca_dam or dau_dam:
            k = self.them('doan', [s], 'vua', ['dam_ca_doan' if ca_dam else 'dam_dau_doan', 'tieu_muc_ngoai_bo_vai'])
        elif ca_ng:
            k = self.them('doan', [s], 'vua', ['nghieng_ca_doan', 'trong_than'])
        else:
            k = self.them('doan', [s], 'chac', ['dung', 'thut_dau_dong' if thut else 'sat_le', 'trong_than'])
            if loai == 'quyet_dinh' and la_dieu_chu: self.ha(k, 'khong_ro', 'chu_Dieu_khong_dam')
        k['_doan'] = True
        return k

    # ---------------------------------------------------------- phần cuối
    def phan_cuoi(self, R):
        """R: các hàng từ hàng "Nơi nhận" tới hết văn bản. Trả về chỉ số (trong R) hàng cuối thuộc phần cuối.
        Vùng phần cuối dừng khi: đã có họ tên người ký và gặp mảnh cột phải/canh giữa, hoặc sang trang sau khi đã có họ tên,
        hoặc sang trang mà hàng đầu là dòng canh giữa (tiêu đề phụ lục). Vì vậy "PHỤ LỤC" và ô bảng không thể thành khối ký."""
        if not R: return -1
        co_trai = sorted(m['co'] for r in R if r['trang'] == R[0]['trang'] for m in r['segs'] if not self.phai(m) and m['chu'][:1] in DAU_MUC) or \
                  sorted(m['co'] for r in R if r['trang'] == R[0]['trang'] for m in r['segs'] if not self.phai(m) and not (m['tl_dam'] > .5 and m['tl_nghieng'] > .5))
        co_nn = co_trai[len(co_trai) // 2] if co_trai else 12.0
        nn = None; dong_luu = False; xong_ky = False; da_ky = False; het = -1
        trang_hien = R[0]['trang']
        for idx, r in enumerate(R):
            if r['trang'] != trang_hien:
                if xong_ky: break
                m0 = r['segs'][0]
                if len(r['segs']) == 1 and self.giua(m0, 40): break
                trang_hien = r['trang']
            if xong_ky and any(self.phai(m) or self.giua(m, 40) for m in r['segs']): break
            for m in r['segs']:
                if m['ke']: self.them('khac', [m], 'chac', ['ke_chu']); continue
                if self.phai(m):
                    if m['tl_dam'] > .5 and la_hoa(re.sub(r'\[.*$', '', m['chu'])):
                        self.them('ky_chuc_vu', [m], 'chac', ['cot_phai', 'dam', 'in_hoa', 'phan_cuoi']); da_ky = True
                    elif m['tl_dam'] > .5 and da_ky:
                        self.them('ky_ho_ten', [m], 'chac', ['cot_phai', 'dam', 'chu_thuong', 'duoi_chuc_vu']); xong_ky = True
                    elif da_ky and not m['tl_nghieng'] > .5 and re.fullmatch(r'(?:[A-ZĐÀ-Ỹ][a-zà-ỹđ]+\s?){2,5}', m['chu']):
                        self.them('ky_ho_ten', [m], 'vua', ['cot_phai', 'khong_dam', 'duoi_chuc_vu', 'chu_dang_ten'], chu=True); xong_ky = True
                    else:
                        self.them('khac', [m], 'khong_ro', ['cot_phai_ngoai_luat'])
                    continue
                # cột trái
                if m['tl_dam'] > .5 and m['tl_nghieng'] > .5 and nn is None:
                    # "Nơi nhận:" đậm nghiêng; dấu ":" in thường vẫn thuộc nhãn; phần chữ thường còn lại (nếu có) là mục nơi nhận đầu
                    n_dn = 0
                    ink = [c for c in m['cs'] if c['text'].strip()]
                    for c in ink:
                        bb, ii = kieu_phong(c['fontname'])
                        if bb and ii: n_dn += 1
                        else: break
                    if n_dn < len(ink) and ink[n_dn]['text'] == ':': n_dn += 1
                    a, b = tach_manh(m, n_dn)
                    nn = self.them('nn_tieu', [a], 'chac', ['dam', 'nghieng', 'cot_trai', 'dau_phan_cuoi'])
                    if not re.match(r'N[ơo]i\s+nh', a['chu']): self.ha(nn, 'khong_ro', 'chu_trai_dinh_dang')
                    if b: nn = self.them('nn', [b], 'chac', ['cung_hang_nn_tieu', 'khong_dam'])
                    continue
                if nn is None:
                    nn = self.them('nn_tieu', [m], 'vua', ['cot_trai', 'khong_dam_nghieng', 'chu_Noi_nhan'], chu=True); continue
                # tách phần cuối cỡ nhỏ hơn (ô 12 cùng dòng "Lưu")
                ink = [c for c in m['cs'] if c['text'].strip()]
                k_nho = len(ink)
                while k_nho > 0 and ink[k_nho - 1]['size'] < co_nn - 1.0: k_nho -= 1
                phan_o12 = None
                if 0 < k_nho < len(ink):
                    m, phan_o12 = tach_manh(m, k_nho)
                if m['co'] < co_nn - 1.0 and m['chu'][:1] not in DAU_MUC:
                    self.them('o12', [m], 'chac' if nn['vai'] == 'nn' else 'vua', ['cot_trai', 'co_nho_hon_noi_nhan', 'duoi_muc_nn']); continue
                if m['chu'][:1] in DAU_MUC:
                    nn = self.them('nn', [m], 'chac', ['cot_trai', 'gach_dau', 'phan_cuoi'])
                    dong_luu = bool(re.match(r'[-–+•]\s*Lưu\b', m['chu']))
                elif nn['vai'] == 'nn' and not dong_luu:
                    nn['ms'].append(m); nn['luat'].append('dong_tran_noi')
                elif nn['vai'] == 'nn' and dong_luu:
                    if re.search(r'[,;]$', nn['ms'][-1]['chu']):
                        nn['ms'].append(m); self.ha(nn, 'vua', 'noi_dong_luu_theo_dau_phay')
                    else:
                        self.them('o12', [m], 'khong_ro', ['cot_trai', 'duoi_luu', 'cung_co_noi_nhan'])
                elif nn['vai'] == 'nn_tieu':
                    nn = self.them('nn', [m], 'vua', ['cot_trai', 'khong_gach', 'duoi_nn_tieu'], chu=True)
                else:
                    self.them('khac', [m], 'khong_ro', ['cot_trai_ngoai_luat'])
                if phan_o12 is not None:
                    self.them('o12', [phan_o12], 'chac', ['co_nho_hon_noi_nhan', 'cung_hang_luu'])
            het = idx
        # khối Lưu: ô 12 cùng dòng cùng cỡ chữ ("Lưu: VT, KGVX. LT") -> không tách được bằng định dạng -> khong_ro
        for k in self.khoi:
            if k['vai'] == 'nn':
                t = ' '.join(x['chu'] for x in k['ms']).strip()
                mm = re.match(r'[-–+•]\s*Lưu\s*:(.*)$', t)
                if mm:
                    duoi = mm.group(1).strip()
                    if re.search(r'[.)]\s*[^\s.]+\.?$', duoi) and not re.fullmatch(r'[^.()]*\.', duoi) and not re.search(r'\(\d+\s*b?\)\.?$', duoi):
                        self.ha(k, 'khong_ro', 'o12_co_the_cung_dong_luu')
        return het


def kiem_cheo_chu(S):
    """Chữ chỉ dùng để HẠ độ tin khi chữ trái với vai suy từ định dạng (không bao giờ nâng)."""
    da_ml = False
    for k in S.khoi:
        t = ' '.join(m['chu'] for m in k['ms']).strip(); v = k['vai']
        if v == 'menh_lenh': da_ml = True
        if v == 'trich_yeu' and re.match(r'(Căn\s+cứ|Xét|Điều\s+\d)', t): S.ha(k, 'khong_ro', 'chu_trai_trich_yeu')
        elif v == 'can_cu' and not re.match(r'(Căn\s+cứ|Xét|Theo|Thực\s+hiện|Trên\s+cơ\s+sở)', t): S.ha(k, 'vua', 'chu_khong_dang_can_cu')
        elif v == 'menh_lenh' and not re.search(r':\s*$', t): S.ha(k, 'khong_ro', 'chu_trai_menh_lenh')
        elif v == 'chu_the' and re.search(r':\s*$', t): S.ha(k, 'khong_ro', 'chu_trai_chu_the')
        elif v == 'muc' and re.match(r'(QUYẾT|NGHỊ)\s+(ĐỊNH|QUYẾT)\s*:', t): S.ha(k, 'khong_ro', 'chu_dang_menh_lenh')
        elif v == 'doan' and S.loai == 'quyet_dinh' and not da_ml and re.match(r'(Căn\s+cứ|Xét)\b', t): S.ha(k, 'khong_ro', 'chu_dang_can_cu_ngoai_vung')
        elif v == 'ky_ho_ten' and (re.search(r'\d', t) or len(t.split()) > 6): S.ha(k, 'khong_ro', 'chu_khong_dang_ho_ten')
        elif v == 'ky_chuc_vu' and re.match(r'PH[ỤU]\s+L[ỤU]C', t): S.ha(k, 'khong_ro', 'chu_phu_luc')
        elif v == 'ten_loai' and re.search(r':\s*$', t): S.ha(k, 'khong_ro', 'chu_trai_ten_loai')


def chay(pdf_path, ra, loai, docid=None):
    docid = docid or os.path.basename(pdf_path).rsplit('.', 1)[0]
    sha_pdf = sha256_tep(pdf_path)
    chan_tap_kiem(pdf_path, docid, sha_pdf)
    rows, T, pdf = doc_pdf(pdf_path)
    # bản quét có lớp chữ OCR: không có phông đậm/nghiêng nào -> không suy được vai theo định dạng -> mọi khối khong_ro
    co_dinh_dang = any(any(kieu_phong(c['fontname'])) for r in rows for m in r['segs'] for c in m['cs'] if c['text'].strip())
    S = Suy(rows, T, loai)
    # 1) hàng khac: số trang, bảng
    dung = []
    for r in rows:
        t = T[r['trang'] - 1]
        if la_so_trang(r, t): S.them('khac', r['segs'], 'chac', ['so_trang', 'giua_le', 'mep_trang']); continue
        dung.append(r)
    # 2) phần đầu (trang 1)
    R1 = [r for r in dung if r['trang'] == 1]
    het_dau = S.phan_dau(R1)
    da_xet = set(r['hang'] for r in R1[:het_dau + 1])   # mảnh vùng đầu chưa gắn vai sẽ thành khac khong_ro ở bước quét cuối
    con = [r for r in dung if r['hang'] not in da_xet]
    # 3) phần cuối: hàng "Nơi nhận" = mảnh đậm nghiêng hẹp sát lề trái; không có thì theo chữ (vua)
    def la_nn(r):
        m = r['segs'][0]
        return m['tl_dam'] > .5 and m['tl_nghieng'] > .5 and m['x0'] < S.L(m) + 12 and (m['x1'] - m['x0'] < 110 or re.match(r'N[ơo]i\s+nh', m['chu']))
    i_nn = next((i for i, r in enumerate(con) if la_nn(r)), None)
    if i_nn is None: i_nn = next((i for i, r in enumerate(con) if re.match(r'N[ơo]i\s+nh[ậa]n', r['segs'][0]['chu'])), None)
    if i_nn is None:   # không có nơi nhận: khối ký = hàng chỉ có cột phải, đậm in hoa, ở trang cuối có thân
        i_nn = next((i for i, r in enumerate(con) if all(S.phai(m) for m in r['segs']) and r['segs'][0]['tl_dam'] > .5 and la_hoa(r['segs'][0]['chu']) and i > 3), len(con))
    than_rows = con[:i_nn]; cuoi_rows = con[i_nn:]
    # bảng trong thân -> khac khong_ro (ô bảng)
    than2 = []
    for r in than_rows:
        if trong_bang(r, T[r['trang'] - 1]): S.them('khac', r['segs'], 'khong_ro', ['o_bang'], ly_do='bang')
        else: than2.append(r)
    S.than(than2)
    # vùng cuối: tới hết trang có họ tên người ký
    het = S.phan_cuoi(cuoi_rows) if cuoi_rows else -1
    pl = cuoi_rows[het + 1:]
    hang_het_chinh = cuoi_rows[het]['hang'] if cuoi_rows and het >= 0 else (rows[-1]['hang'] if rows else -1)
    # 4) phụ lục / phần sau khối ký: dòng canh giữa đậm đầu tiên là tiêu đề phụ lục; còn lại khac (khong_ro), mỗi trang một khối
    if pl:
        tieu = []
        for r in pl:
            m = r['segs'][0]
            if len(r['segs']) == 1 and S.giua(m, 40) and (m['tl_dam'] > .5 or la_hoa(m['chu'])) and not trong_bang(r, T[r['trang'] - 1]) and len(tieu) < 4 and (not tieu or r['hang'] == tieu[-1]['hang'] + 1):
                tieu.append(r)
            elif tieu: break
        if tieu: S.them('pl_tieu', [m for r in tieu for m in r['segs']], 'khong_ro', ['giua', 'dam', 'sau_khoi_ky'], ly_do='phu_luc')
        con_lai = [r for r in pl if r not in tieu]
        theo_trang = {}
        for r in con_lai: theo_trang.setdefault(r['trang'], []).append(r)
        for tr, rs in sorted(theo_trang.items()):
            S.them('khac', [m for r in rs for m in r['segs']], 'khong_ro', ['sau_khoi_ky'], ly_do='phu_luc')
    kiem_cheo_chu(S)
    # mảnh chưa gắn vai nào (phòng hờ) -> khac khong_ro, để không mất chữ
    gan = set(id(m) for k in S.khoi for m in k['ms'])
    gan_cs = set(id(c) for k in S.khoi for m in k['ms'] for c in m['cs'])
    for r in rows:
        for m in r['segs']:
            if id(m) in gan: continue
            if all(id(c) in gan_cs for c in m['cs'] if c['text'].strip()): continue
            S.them('khac', [m], 'khong_ro', ['chua_gan'])
    # xuất
    out = []
    hang_cua = {}; hang_kt = {}
    for r in rows:
        for m in r['segs']:
            hang_cua[id(m)] = r['hang']
            for c in m['cs']: hang_kt[id(c)] = r['hang']
    for k in S.khoi:
        ms = k['ms']
        ms_sorted = sorted(ms, key=lambda m: (m['trang'], m['top'], m['x0']))
        p1 = [m for m in ms_sorted if m['trang'] == ms_sorted[0]['trang']]
        dong = []
        for m in ms_sorted:
            h = hang_cua.get(id(m))
            if h is None:   # mảnh mới tạo do gộp/tách: lấy hàng của ký tự đầu
                c0 = next(c for c in m['cs'] if c['text'].strip())
                h = hang_kt.get(id(c0), -1)
            dong.append({'trang': m['trang'], 'hang': h, 'bbox': [round(m['x0'], 1), round(m['top'], 1), round(m['x1'], 1), round(m['bot'], 1)], 'chu': m['chu']})
        x = {'vai': k['vai'], 'o_nd30': O_ND30[k['vai']], 'chu': ' '.join(m['chu'] for m in ms_sorted), 'trang': ms_sorted[0]['trang'],
             'bbox': [round(min(m['x0'] for m in p1), 1), round(min(m['top'] for m in p1), 1), round(max(m['x1'] for m in p1), 1), round(max(m['bot'] for m in p1), 1)],
             'do_tin': k['do_tin'], 'dau_hieu': dau_hieu(ms_sorted, T), 'luat': k['luat'], 'dua_vao_chu': k['dua_vao_chu'], 'dong': dong}
        if k.get('ly_do'): x['ly_do'] = k['ly_do']
        if x['dua_vao_chu'] and x['do_tin'] == 'chac': x['do_tin'] = 'vua'   # bất biến: không khối nào chỉ dựa vào chữ mà "chac"
        x['phan'] = 'phu_luc' if dong[0]['hang'] > hang_het_chinh else 'chinh'
        if not co_dinh_dang and x['vai'] != 'khac':   # bản quét lớp chữ OCR: độ tin tối đa vua (luoc_do.md "Phạm vi chấm")
            x['luat'].append('khong_co_lop_dinh_dang')
            if het_dau < 0: x['do_tin'] = 'khong_ro'; x['luat'].append('khong_nhan_ra_phan_dau')
            elif x['do_tin'] == 'chac': x['do_tin'] = 'vua'
        out.append(x)
    out.sort(key=lambda x: (x['dong'][0]['hang'], x['dong'][0]['bbox'][0]))
    meta = {'docid': docid, 'nguon_nhan': PHIEN_BAN, 'loai': loai, 'tep_pdf': os.path.basename(pdf_path), 'sha256_pdf': sha_pdf,
            'sha256_cong_cu': sha256_tep(DUONG_SCRIPT), 'pdfplumber': pdfplumber.__version__, 'so_trang': len(T),
            'le_trang': [{'trang': t['so'], 'L': round(t['L'], 1), 'R': round(t['R'], 1)} for t in T],
            'co_lop_dinh_dang': co_dinh_dang, 'nhan_kiem': 'AI kiểm', 'khoi': out}
    if ra:
        os.makedirs(ra, exist_ok=True)
        with open(os.path.join(ra, docid + '.nhan.json'), 'w', encoding='utf-8') as f:
            json.dump(meta, f, ensure_ascii=False, indent=1)
    return meta


if __name__ == '__main__':
    a = sys.argv[1:]
    docid = None
    if '--docid' in a:
        i = a.index('--docid'); docid = a[i + 1]; del a[i:i + 2]
    if len(a) < 3: sys.exit(__doc__)
    m = chay(a[0], a[1], a[2], docid)
    print(m['docid'], len(m['khoi']), dict(Counter(k['do_tin'] for k in m['khoi'] if k['vai'] != 'khac')), 'khac:', sum(k['vai'] == 'khac' for k in m['khoi']))
