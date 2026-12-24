"""Sửa chữ nhận dạng sai trong văn bản quét bằng thống kê của chính kho v4 (QĐ-72). Không dùng mô hình, không thêm hay bớt chữ nào: chỉ đổi một
âm tiết thành âm tiết khác cùng khung chữ (khác dấu, hoặc các cặp máy hay nhầm: đ/d, l/1/I, c/e, h/b…), khi CẢ hai phía ngữ cảnh đều ủng hộ.

Quy tắc: với ba chữ liền nhau (a, x, b), thay x bằng y khi cụm (a, y) và (y, b) đều gặp ≥ 20 lần, cụm (a, x) và (x, b) đều gặp ≤ 1/25 số đó
(1/4 nếu x không phải âm tiết tiếng Việt). Đầu hoặc cuối câu chỉ có một phía thì đòi ≥ 60 lần và ≤ 1/75; hai chữ liền nhau cùng sai thì đòi ≥ 300 lần và ≤ 1/300. Số, tên riêng viết hoa giữa câu và chữ trong số ký hiệu không đụng."""
import collections, functools, re, unicodedata
TACH = re.compile(r'[^\W\d_]+|[^\w\s]|\d[\w/.\-…]*|\s+|_')
def bo_dau(w): return ''.join(c for c in unicodedata.normalize('NFD', w.replace('đ', 'd').replace('Đ', 'D')) if unicodedata.category(c) != 'Mn')
def chu(w): return w[:1].isalpha()
_AM = re.compile('^(?:ngh|ng|nh|ch|gh|gi|kh|ph|qu|th|tr|b|c|d|đ|g|h|k|l|m|n|p|r|s|t|v|x)?(?:uyê|uya|uyu|iêu|yêu|ươu|ươi|uôi|oai|oay|oeo|uây|uao|uêu|iê|yê|ươ|uô|ia|ua|ưa|oa|oă|oe|uê|uy|uâ|uơ|ai|ao|au|ay|âu|ây|eo|êu|iu|oi|ôi|ơi|ui|ưi|ưu|oo|a|ă|â|e|ê|i|o|ô|ơ|u|ư|y)(ch|ng|nh|c|m|n|p|t)?$')
_THANH = '\u0300\u0301\u0303\u0309\u0323'
@functools.lru_cache(maxsize=None)
def hong(w):
    """Âm tiết không có trong tiếng Việt: sai khung vần, hai dấu thanh, hoặc vần khép bằng c, p, t, ch mà không mang sắc hay nặng."""
    n = unicodedata.normalize('NFD', w.lower()); t = [c for c in n if c in _THANH]; b = unicodedata.normalize('NFC', ''.join(c for c in n if c not in _THANH)); m = _AM.match(b)
    return not m or len(t) > 1 or (m.group(1) in ('c', 'p', 't', 'ch') and (not t or t[0] not in '\u0301\u0323'))
# cụm sai gặp nhiều tới mức thống kê tưởng là đúng; chỉ ghi cụm không thể hiểu cách khác
CUM_SAI = [(re.compile(r'(?<!\w)' + a + r'(?!\w)', re.I), b) for a, b in (
    (r'thâm(?=\s+(?:quyền|tra|định))', 'thẩm'), (r'chuyên(?=\s+đổi)', 'chuyển'), (r'phú(?=\s+(?:về|quy|ban|xem|giao|yêu|trước|phê))', 'phủ'), (r'(?:bỗ|bố|bồ|bô)(?=\s+sung)', 'bổ'), (r'điểu(?=\s+(?:của|kiện|chỉnh|hành|tra))', 'điều'),
    (r'tô(?=\s+chức)', 'tổ'), (r'(?<=chức\s)chúc', 'chức'), (r'chỉ(?=\s+tiết)', 'chi'), (r'quyên(?=\s+(?:địa phương|hạn|lợi))', 'quyền'), (r'quyển(?=\s+địa phương)', 'quyền'), (r'khân(?=\s+trương)', 'khẩn'), (r'câu(?=\s+(?:các Bộ|Bộ|Ủy ban))', 'cầu'),
    (r'kê(?=\s+từ\s+ngày)', 'kể'), (r'(?<=chặt\s)chế', 'chẽ'), (r'bản(?=\s+tỉnh)', 'bàn'), (r'đê(?=\s+nghị)', 'đề'), (r'[Xx][óẻe]t(?=\s+đề\s+nghị)', 'xét'))]
def _giu_hoa(cu, moi): return moi.upper() if cu.isupper() and len(cu) > 1 else moi.capitalize() if cu[:1].isupper() else moi
class Sua:
    def __init__(self, van_ban):
        self.hai = collections.Counter(); self.mot = collections.Counter()
        for t in van_ban:
            tr = None
            for m in TACH.finditer(t):
                w = m.group(0)
                if w.isspace(): continue
                if chu(w):
                    k = w.lower(); self.mot[k] += 1
                    if tr: self.hai[tr, k] += 1
                    tr = k
                else: tr = None
        self.nhom = collections.defaultdict(list)
        for w, n in self.mot.items():
            if n >= 30: self.nhom[bo_dau(w)].append(w)
    @functools.lru_cache(maxsize=None)
    def ung(self, x):
        b = bo_dau(x); ra = set(self.nhom.get(b, ()))
        for a, c in (('b', 'h'), ('h', 'b'), ('c', 'e'), ('e', 'c'), ('e', 'o'), ('o', 'e'), ('l', 'i'), ('i', 'l'), ('n', 'u'), ('u', 'n'), ('ii', 'n'), ('rn', 'm'), ('vv', 'w')):
            for m in re.finditer(a, b): ra |= set(self.nhom.get(b[:m.start()] + c + b[m.end():], ()))
        return tuple(sorted(ra - {x}))
    def chua(self, t):
        t0 = t; n_cum = 0
        for r, b in CUM_SAI: t, k = r.subn(lambda m: _giu_hoa(m.group(0), b), t); n_cum += k
        ph = [m.group(0) for m in TACH.finditer(t)]; i = [k for k, w in enumerate(ph) if not w.isspace()]; doi = []
        for lan in range(2):
            n0 = len(doi)
            for j, k in enumerate(i):
                w = ph[k]
                if not chu(w) or len(w) < 2: continue
                x = w.lower(); a = ph[i[j - 1]].lower() if j and chu(ph[i[j - 1]]) else None; b = ph[i[j + 1]].lower() if j + 1 < len(i) and chu(ph[i[j + 1]]) else None
                if a is None and b is None: continue
                if w[:1].isupper() and a is not None and not w.isupper() and ph[i[j - 1]][:1].isupper() and b and ph[i[j + 1]][:1].isupper() and self.mot[x] >= 30: continue   # giữa một tên riêng dài
                R = 4 if hong(x) else 25   # chữ không phải âm tiết tiếng Việt ("quôc") thì gần như chắc là sai
                xa = self.hai[a, x] if a else None; xb = self.hai[x, b] if b else None; tot = None
                for y in self.ung(x):
                    ya = self.hai[a, y] if a else None; yb = self.hai[y, b] if b else None
                    if a and b: dat = min(ya, yb) >= 20 and xa * R <= ya and xb * R <= yb; d = min(ya, yb)
                    else: g, h = (ya, xa) if a else (yb, xb); dat = g >= 60 and h * R * 3 <= g; d = g
                    if a and b and not dat:   # chữ bên cạnh cũng sai nên một phía không so được ("Xót đê nghị"): phía kia phải áp đảo, phía này không ủng hộ x
                        g, h, o = max((ya, xa, xb), (yb, xb, xa)); dat = g >= 300 and h * 300 <= g and o <= 1; d = g
                    if dat and (tot is None or d > tot[0]): tot = (d, y)
                if tot:
                    y = tot[1]; moi = y.upper() if w.isupper() and len(w) > 1 else y.capitalize() if w[:1].isupper() else y
                    doi.append((ph[i[j - 1]] if j else '', w, moi, ph[i[j + 1]] if j + 1 < len(i) else '')); ph[k] = moi
            if len(doi) == n0: break
        t = ''.join(ph)
        for r, b in CUM_SAI: t, k = r.subn(lambda m: _giu_hoa(m.group(0), b), t); n_cum += k
        return t, doi + [('', 'cụm', 'cụm', '')] * n_cum
