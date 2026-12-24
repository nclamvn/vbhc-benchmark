"""Công cụ trong máy: tính toán, ngày, thời tiết tải sẵn, tra kho luật, kiểm lại câu trả lời. Không công cụ nào ở đây nối mạng."""
import ast, datetime, json, math, operator, os, re
from fractions import Fraction
GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_PT = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: lambda a, b: Fraction(a) / Fraction(b), ast.FloorDiv: operator.floordiv, ast.Mod: operator.mod}


def _gt(n):
    if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)) and not isinstance(n.value, bool): return Fraction(str(n.value))
    if isinstance(n, ast.UnaryOp) and isinstance(n.op, (ast.UAdd, ast.USub)): return _gt(n.operand) * (-1 if isinstance(n.op, ast.USub) else 1)
    if isinstance(n, ast.BinOp) and type(n.op) in _PT: return Fraction(_PT[type(n.op)](_gt(n.left), _gt(n.right)))
    if isinstance(n, ast.BinOp) and isinstance(n.op, ast.Pow):
        a, b = _gt(n.left), _gt(n.right)
        if abs(b) > 64 or abs(a) > 10 ** 9: raise ValueError('lũy thừa quá lớn')
        return Fraction(a) ** int(b) if b.denominator == 1 else Fraction(str(float(a) ** float(b)))
    if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in ('sqrt', 'round') and n.args:
        a = _gt(n.args[0])
        if n.func.id == 'round': return Fraction(round(a, int(_gt(n.args[1])) if len(n.args) > 1 else 0))
        r = math.isqrt(int(a)) if a >= 0 and a.denominator == 1 else None
        return Fraction(r) if r is not None and r * r == a else Fraction(str(math.sqrt(a)))
    raise ValueError('biểu thức có phần không hỗ trợ')


def _doi(s):
    """1.250 (kiểu Việt Nam) → 1250; 3,5 → 3.5; × ÷ : ^ % → dạng Python."""
    s = re.sub(r'(?<![\d.,])(\d{1,3}(?:\.\d{3})+)(?![\d.])', lambda m: m[1].replace('.', ''), s); s = re.sub(r'(\d),(\d)', r'\1.\2', s) if 'round' not in s else s
    s = re.sub(r'(\d+(?:\.\d+)?)\s*%(?!\s*\d)', r'(\1/100)', s)
    return s.replace('×', '*').replace('·', '*').replace('÷', '/').replace('−', '-').replace('–', '-').replace('^', '**').replace(':', '/').replace(' x ', ' * ').strip()


def viet_so(x):
    x = Fraction(x)
    if x.denominator == 1: s, le = str(abs(int(x))), ''
    else:
        t = f'{abs(float(x)):.6f}'.rstrip('0').rstrip('.'); s, _, le = t.partition('.')
    s = re.sub(r'(?<=\d)(?=(\d{3})+$)', '.', s); return ('-' if x < 0 else '') + s + (',' + le if le else '')


def tinh(bieu_thuc):
    """Tính số học chính xác (phân số), không chạy mã tùy ý."""
    if len(bieu_thuc) > 300: raise ValueError('biểu thức quá dài')
    e = _doi(bieu_thuc)
    try: g = _gt(ast.parse(e, mode='eval').body)
    except ZeroDivisionError: raise ValueError('chia cho 0')
    except SyntaxError: raise ValueError('không đọc được biểu thức')
    ra = {'bieu_thuc': bieu_thuc, 'ket_qua': viet_so(g)}
    m = re.fullmatch(r'\s*(\d+)\s*/\s*(\d+)\s*', e)
    if m and int(m[2]) and int(m[1]) % int(m[2]): ra['chia_nguyen'] = {'thuong': viet_so(int(m[1]) // int(m[2])), 'du': viet_so(int(m[1]) % int(m[2]))}
    return ra


_SO = r'\d+(?:[.,]\d+)*'
def kiem_phep_tinh(chu):
    """Tìm các đẳng thức số học trong câu trả lời và tính lại. Trả danh sách {bieu_thuc, ghi, dung}."""
    ra = []
    for m in re.finditer(rf'({_SO}(?:\s*[+\-−–×x*:÷/]\s*{_SO})+)\s*=\s*({_SO})(?!\s*[+\-−–×x*:÷/%\d])', chu.replace('**', '').replace('\\times', '×')):
        if re.fullmatch(r'\d{1,2}/\d{1,2}/\d{4}', m[1]): continue
        try: a, b = _gt(ast.parse(_doi(m[1].replace('x', '×')), mode='eval').body), _gt(ast.parse(_doi(m[2]), mode='eval').body)
        except Exception: continue
        ra.append({'bieu_thuc': m[1].strip(), 'ghi': m[2], 'dung': abs(a - b) <= Fraction(1, 100) * (1 if ',' in m[2] else 0)})
    return ra


THU = ('thứ Hai', 'thứ Ba', 'thứ Tư', 'thứ Năm', 'thứ Sáu', 'thứ Bảy', 'Chủ nhật')
def hom_nay(): d = datetime.date.today(); return {'ngay': f'{d.day:02d}/{d.month:02d}/{d.year}', 'thu': THU[d.weekday()]}


def hien_hanh(ngay=None, tep=os.path.join(GOC, 'sot', 'bo_may.json')):
    """Vài dữ kiện hay đổi mà mô hình nhớ bản cũ (24/12: hỏi Thủ tướng hiện nay, mô hình trả lời người nhiệm kỳ trước). Đọc từ sổ bộ máy của kho, theo ngày của máy."""
    n = ngay or datetime.date.today().isoformat(); con = [r for r in json.load(open(tep, encoding='utf-8'))['ban_ghi'] if (r.get('tu') or '') <= n and (r.get('den') or '9999') >= n]; h = hom_nay() if not ngay else {'thu': '', 'ngay': ngay}
    lay = lambda l: [r['ten'] for r in con if r['loai'] == l]
    return (f"\n\nHôm nay là {h['thu']}, ngày {h['ngay']}.\nBộ máy hiện hành (sổ bộ máy của hệ thống):\n- Thủ tướng Chính phủ: {', '.join(lay('thu_tuong'))}.\n- Các Phó Thủ tướng: {', '.join(lay('pho_thu_tuong'))}."
            f"\n- Cả nước có {len(lay('tinh_34'))} đơn vị hành chính cấp tỉnh; chính quyền địa phương hai cấp: tỉnh và xã, không còn cấp huyện.")


def thoi_tiet(dia_phuong, tep=os.path.join(GOC, 'tro_ly', 'tai_san', 'thoi_tiet.json')):
    """Đọc bản tin máy chủ đã tải sẵn. Chưa có bản tin thì nói chưa có, không đoán."""
    if not os.path.exists(tep): return {'loi': 'Máy chủ chưa tải bản tin thời tiết nào.'}
    t = json.load(open(tep, encoding='utf-8')); k = next((x for x in t['noi'] if x.lower() in dia_phuong.lower() or dia_phuong.lower() in x.lower()), None)
    return {'tai_luc': t['tai_luc'], 'nguon': t['nguon'], 'noi': k, 'du_bao': t['noi'][k]} if k else {'loi': f'Bản tin tải lúc {t["tai_luc"]} không có {dia_phuong}.'}


# ---------- kho luật
CHU_QUYEN = re.compile(r'hoàng sa|trường sa|biển đông|chủ quyền|lưỡi bò|chín đoạn|quần đảo|sinh tồn|song tử|nam yết|sơn ca|an bang|phan vinh|đá lát|đá tây|paracel|spratly|xisha|nansha|hoang sa|truong sa|bien dong', re.I)
BO_CHU_QUYEN = ('LB#Điều 1', 'BG#Điều 1', 'DN#khoản 92 Điều 1', 'KH#khoản 65 Điều 1', 'LB#Điều 4', 'BNG#20/01/2024')
_BO = set('là của và các có cho được trong thì ở không những một này khi với theo về bao nhiêu nào gì ai thế như làm sao phải tôi mình anh chị em hỏi việc nước'.split())


class KhoLuat:
    """Tìm theo từ khóa (BM25 trên âm tiết và cặp âm tiết). Câu hỏi về chủ quyền luôn kèm đủ bộ nguồn đã duyệt."""
    def __init__(self, thu_muc=os.path.join(GOC, 'sot', 'phap_luat')):
        self.R = [json.loads(l) for t in ('nguon.jsonl', 'nguon_bo_sung.jsonl') for l in open(os.path.join(thu_muc, t), encoding='utf-8')]
        self.theo_id = {r['id']: r for r in self.R}; self.T = []; self.df = {}
        for r in self.R:
            c = {}
            for x in self._tach(r.get('ten_dieu', '') + ' ' + r.get('ten_dieu', '') + ' ' + r['noi_dung']): c[x] = c.get(x, 0) + 1
            self.T.append((c, sum(c.values())))
            for x in c: self.df[x] = self.df.get(x, 0) + 1
        self.tb = sum(n for _, n in self.T) / len(self.T)
    @staticmethod
    def _tach(s):
        w = re.findall(r'\w+', s.lower()); return [x for x in w if x not in _BO and len(x) > 1] + [a + '_' + b for a, b in zip(w, w[1:]) if a not in _BO and b not in _BO]
    def tim(self, cau_hoi, k=4, nguong=9.0, phu=0.3):
        ids = list(BO_CHU_QUYEN) if CHU_QUYEN.search(cau_hoi) else []
        if not ids:
            q = set(self._tach(cau_hoi)); N = len(self.R); d = []; idf = lambda x: math.log(1 + (N - self.df.get(x, 0) + .5) / (self.df.get(x, 0) + .5)); tong = sum(map(idf, q)) or 1
            for i, (c, n) in enumerate(self.T):
                s = sum(math.log(1 + (N - self.df[x] + .5) / (self.df[x] + .5)) * c[x] * 2.2 / (c[x] + 1.2 * (.25 + .75 * n / self.tb)) for x in q if x in c)
                if s >= nguong and sum(idf(x) for x in q if x in c) >= phu * tong: d.append((-s, i))   # phu: nguồn phải chứa phần lớn ý của câu hỏi, không chỉ trùng vài chữ
            ids = [self.R[i]['id'] for _, i in sorted(d)[:k]]
        return [self.theo_id[i] for i in ids if i in self.theo_id]


def ten_van_ban(r):
    if r['id'][:2] in ('LB', 'BG'): return f"{r['van_ban']} (Luật số {r['so']})"
    return r['van_ban'] + (f", ngày {r['ngay']}" if r['id'][:3] == '194' else '')
def dang_tu_lieu(ds):
    """Trùng từng chữ cách trình bày tư liệu trong dữ liệu huấn luyện m18–m20 (tro_ly/kiem.py so lại)."""
    ra = []
    for r in ds:
        if r['id'].startswith('BNG'): ra.append(f"[{r['van_ban']}, ngày {r['ngay']}]\n{r['noi_dung']}")
        else: ra.append(f"[{r['vi_tri']}{'. ' + r['ten_dieu'] if r['ten_dieu'] else ''} · {ten_van_ban(r)}]\n{r['noi_dung']}")
    return 'Tư liệu tra cứu:\n\n' + '\n\n'.join(ra)


_gon = lambda s: re.sub(r'\W+', ' ', s).strip().lower()
def kiem_trich_dan(chu, ds):
    """Đoạn trong ngoặc kép và số hiệu trong câu trả lời phải có trong các nguồn đã đưa. Trả danh sách lỗi (rỗng là khớp hết)."""
    kho = _gon(' '.join(r['noi_dung'] for r in ds)); so = ' '.join(f"{r.get('so', '')} {r['van_ban']} {r['noi_dung']}" for r in ds); loi = []
    for q in re.findall(r'[“"]([^”"]{25,})[”"]', chu):
        if _gon(q) not in kho: loi.append({'loai': 'trich_sai', 'chu': q[:160]})
    for s in dict.fromkeys(re.findall(r'\d+/(?:\d{4}/)?[A-ZĐ][\w-]*\d*', chu)):
        if s not in so: loi.append({'loai': 'so_hieu_ngoai_nguon', 'chu': s})
    return loi


# ---------- câu chủ quyền: phần mềm giữ đủ ba phần đầu mối duyệt 24/12, lấy chữ thẳng từ kho
TIEU = ('Căn cứ pháp luật', 'Quản lý hành chính', 'Thực tế cần biết')
def _y_kho(kho):
    n = lambda i: kho.theo_id[i]; k3 = re.search(r'(?ms)^3\. (.*?)(?=^\d+\. |\Z)', n('LB#Điều 4')['noi_dung'])[1].strip(); bng = n('BNG#20/01/2024')['noi_dung'].split('\n')
    return {TIEU[0]: [f"- {n(i)['vi_tri']} {ten_van_ban(n(i))}: “{n(i)['noi_dung']}”" for i in ('LB#Điều 1', 'BG#Điều 1')],
            TIEU[1]: [f"- {a} là đặc khu thuộc {b}, theo {n(i)['vi_tri']} {ten_van_ban(n(i))}: “{n(i)['noi_dung']}”" for a, b, i in (('Hoàng Sa', 'thành phố Đà Nẵng', 'DN#khoản 92 Điều 1'), ('Trường Sa', 'tỉnh Khánh Hòa', 'KH#khoản 65 Điều 1'))],
            TIEU[2]: ['- Có nước khác cũng nêu yêu sách đối với khu vực này.', f"- Về việc Trung Quốc chiếm đoạt Hoàng Sa năm 1974, Người phát ngôn Bộ Ngoại giao Việt Nam nêu ngày 20/01/2024: “{bng[1]}”", f"- Khoản 3 Điều 4 {ten_van_ban(n('LB#Điều 4'))}: “{k3}”"]}


def giu_ba_phan(chu, ds, kho):
    """Mô hình đã trả lời theo bố cục ba phần mà thiếu phần, hoặc có ý trích sai: phần mềm thay bằng ý có sẵn trong kho. Trả (câu trả lời, danh sách việc đã sửa).
    Câu trả lời không theo bố cục ba phần (hỏi hẹp về hành chính, trách nhiệm) thì giữ nguyên."""
    if TIEU[0] not in chu or not {r['id'] for r in ds} >= set(BO_CHU_QUYEN): return chu, []
    Y = _y_kho(kho); mo, phan, dang, sua = [], {t: [] for t in TIEU}, None, []
    for l in chu.split('\n'):
        t = l.strip().strip('*#: ').strip()
        if t in TIEU: dang = t; continue
        if l.strip() and not l.lstrip().startswith('-') and dang: dang = '?'; sua.append(f'bỏ mục ngoài bố cục: {t[:40]}'); continue
        if not l.strip(): continue
        if dang is None: mo.append(l)
        elif dang in phan:
            if kiem_trich_dan(l, ds): sua.append(f'thay ý trích sai ở phần {dang}'); continue
            phan[dang].append(l)
    for t in TIEU:
        if any(t in x for x in sua): phan[t] = Y[t]
        elif not phan[t]: phan[t] = Y[t]; sua.append(f'thêm phần {t}')
    return '\n'.join(mo) + ''.join(f'\n\n{t}:\n' + '\n'.join(phan[t]) for t in TIEU), sua
