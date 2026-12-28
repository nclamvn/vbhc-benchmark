"""QĐ-81 · Đối chiếu từng ý trong ô "Yêu cầu thêm" với bản nháp: ý nào không thấy, hạn và số liệu nào bị rơi. Tất định, không hỏi mô hình.
Vì sao cần: bộ kiểm cũ (loi.kiem_bo_sot, đóng băng cho cổng đo) chỉ đếm ngày đủ ba số và số có đơn vị, nên bỏ qua "trước 08/12" và cả một ý không có số ("Bắc Giang: hướng dẫn tự lấy mẫu").
thieu(yêu cầu, bài) → [{'y': câu ý, 'phu': 0..1, 'du_kien': [hạn, số chưa thấy], 'mat': True nếu cả ý gần như không có}]"""
import re
_VT = {'ttg': 'thủ tướng', 'ttgcp': 'thủ tướng chính phủ', 'pttg': 'phó thủ tướng', 'bt': 'bộ trưởng', 'byt': 'bộ y tế', 'btc': 'bộ tài chính', 'bqp': 'bộ quốc phòng', 'bca': 'bộ công an', 'bxd': 'bộ xây dựng', 'bng': 'bộ ngoại giao', 'btp': 'bộ tư pháp', 'bnv': 'bộ nội vụ',
       'gtvt': 'giao thông vận tải', 'bgtvt': 'bộ giao thông vận tải', 'tnmt': 'tài nguyên môi trường', 'btnmt': 'bộ tài nguyên môi trường', 'nnptnt': 'nông nghiệp phát triển nông thôn', 'bnn': 'bộ nông nghiệp', 'khđt': 'kế hoạch đầu tư', 'bkhđt': 'bộ kế hoạch đầu tư', 'khcn': 'khoa học công nghệ', 'tttt': 'thông tin truyền thông',
       'lđtbxh': 'lao động thương binh xã hội', 'gdđt': 'giáo dục đào tạo', 'bct': 'bộ', 'vpcp': 'văn phòng chính phủ', 'ubnd': 'ủy ban nhân dân', 'hđnd': 'hội đồng nhân dân', 'ct': 'chủ tịch', 'tw': 'trung ương', 'tp': 'thành phố', 'dn': 'doanh nghiệp', 'nq': 'nghị quyết', 'qđ': 'quyết định', 'nđ': 'nghị định', 'tt': 'thứ trưởng',
       'attp': 'an toàn thực phẩm', 'pccc': 'phòng cháy chữa cháy', 'đh': 'đại học', 'cntt': 'công nghệ thông tin', 'nn': 'nhà nước', 'nsnn': 'ngân sách nhà nước', 'cq': 'cơ quan', 'đp': 'địa phương', 'tthc': 'thủ tục hành chính', 'gpmb': 'giải phóng mặt bằng', 'đtc': 'đầu tư công', 'nhnn': 'ngân hàng nhà nước', 'cp': 'chính phủ', 'qh': 'quốc hội', 'btv': 'ban thường vụ', 'bcđ': 'ban chỉ đạo', 'vb': 'văn bản', 'cv': 'công văn', 'kl': 'kết luận'}
_DUNG = set('và các của cho về việc là có được với trong tại theo từ đến để do này đó những một khi phải cần ở ra vào lại đã sẽ bị hay hoặc trước sau ngày tháng năm giao yêu cầu dự thảo trình ký soạn ông bà đồng chí đ/c xin ý kiến thì mà'.split())
_CHU = re.compile(r'[A-Za-zÀ-ỹĐđ]+|\d+')
def _tieng(t):
    ra = set()
    for w in _CHU.findall(re.sub(r'(?<=[A-ZĐ])&(?=[A-ZĐ])', '', t)):
        w = w.lower(); ra.update(_VT[w].split() if w in _VT else [w])
    return ra - _DUNG


# ---------- hạn và số liệu
_NG = re.compile(r'(?<![\d/])(\d{1,2})\s*(?:/|-|\s+tháng\s+)\s*(\d{1,2})(?:\s*(?:/|-|\s+năm\s+)\s*(\d{4}))?(?![\d/]|\s*/)')
_TH = re.compile(r'(?<![\d/])(\d{1,2})\s*(?:/|\s+năm\s+)\s*(\d{4})(?![\d/])')
_SO = re.compile(r'(?<![\w/.,-])(\d{1,3}(?:\.\d{3})+(?:,\d+)?|\d+(?:,\d+)?)\s*(%|MW|kWh|ha|km|m2|m²|tỷ|triệu|nghìn|người|hộ|ca|liều|tấn|dự án|căn|đồng)(?![\wÀ-ỹ])', re.I)
_KH = re.compile(r'\d+[a-z]?\s*/\s*(?:\d{4}\s*/\s*)?[A-ZĐ][\w&Đ-]*|(?:TT|NĐ|NQ|QĐ|CT|KL|CV|CĐ|TB|VB|Thông tư|Nghị định|Nghị quyết|Quyết định)\s+(?:số\s+)?\d+/\d{4}(?:\s*,\s*\d+/\d{4})*')     # số hiệu văn bản: đã có bộ kiểm viện dẫn riêng
_DIA_DANH = re.compile(r'(?:^|\n|\s{2,}|\s)[A-ZĐ][\wÀ-ỹ. -]{1,30},\s+ngày\s+(?:\d{1,2}|…)\s+tháng\s+(?:\d{1,2}|…)\s+năm\s+(?:\d{4}|…)')
def bo_dia_danh(t):
    "Ngày ban hành ở dòng địa danh không phải là hạn hay ngày họp trong nội dung."
    m = _DIA_DANH.search(t[:900]); return t[:m.start()] + ' ' * (m.end() - m.start()) + t[m.end():] if m else t
def du_kien(t):
    """{('ngay', d, m) | ('thang', m, y) | ('so', số, đơn vị): chữ gốc}"""
    t = _KH.sub(' ', re.sub(r'\s+', ' ', t)); ra = {}
    for m in _NG.finditer(t):
        d, th = int(m[1]), int(m[2])
        if 1 <= d <= 31 and 1 <= th <= 12: ra.setdefault(('ngay', d, th), m[0].strip())
    for m in _TH.finditer(t):
        if 1 <= int(m[1]) <= 12: ra.setdefault(('thang', int(m[1]), int(m[2])), m[0].strip())
    for m in _SO.finditer(t): ra.setdefault(('so', m[1].lstrip('0') or '0', m[2].lower().replace('²', '2')), m[0].strip())
    return ra


_HANH_CHINH = re.compile(r'^kính\s+gửi|^(?:đồng\s+)?gửi\b|^người\s+ký|^(?:trình|báo\s+cáo)\s+(?:TTg|PTTg|BT|CT|PCT|PCN)|phụ\s+trách:|^kèm\b|^nơi\s+nhận', re.I)   # dặn về gửi, ký: nằm ở phần Nơi nhận, không phải ý của thân bài
_DV = re.compile(r'^(?:Giao\s+)?((?:Bộ|Sở|Ban|Cục|Vụ|UBND|HĐND|Ủy\s+ban|Hội\s+đồng|Công\s+an|Thanh\s+tra|Ngân\s+hàng|Văn\s+phòng|Tổng\s+cục|Tập\s+đoàn|CT\s+UBND|Chủ\s+tịch\s+UBND)(?:\s+(?:[A-ZĐÀÁẢÃẠĂẰẮẲẴẶÂẦẤẨẪẬÈÉẺẼẸÊỀẾỂỄỆÌÍỈĨỊÒÓỎÕỌÔỒỐỔỖỘƠỜỚỞỠỢÙÚỦŨỤƯỪỨỬỮỰỲÝỶỸỴ][\wÀ-ỹ&]*|và|các|tỉnh|xã|huyện|phường|thành|phố|cán|sự|nhân|dân|tế|dựng|chính|vận|tải)\b)*|B[A-ZĐ&]{1,9}(?:,\s*B[A-ZĐ&]{1,9})*|EVN|PVN|VPCP|NHNN|Hà\s+Nội|TP\.?HCM|TP\.\s*HCM)(?=[\s,])')
def _don_vi(d):
    m = _DV.match(d); return m[1] if m else ''
_KHONG_NEU = re.compile(r'^(?:[^,;.]{0,40}\s)?(?:không|chưa)\s+(?:kèm|nêu|ấn\s+định|ghi|có|đặt|giao\s+thêm)\s+(?:thêm\s+)?(?:hạn|mốc|thời\s+hạn|bộ\s+nào|ai)\b', re.I)
def cac_y(y):
    """Tách ô yêu cầu thành từng ý: mỗi gạch đầu dòng một ý, câu dài thì tách theo dấu chấm phẩy, dấu chấm. Bỏ dòng dặn người soạn (vụ nào dự thảo, trình ai ký)."""
    ra = []
    for d in y.split('\n'):
        d = re.sub(r'^\s*[-–+•*]\s*', '', d).strip()
        if not d or re.search(r'dự thảo|(?:trình|để)\s+[^.;]{0,40}\bký\b|soạn\s+(?:công|thông|quyết|văn)', d, re.I) and len(d) < 260 and not ra: continue
        if re.match(r'(?:kính\s+gửi|(?:đồng\s+)?gửi|nơi\s+nhận)\s*:', d, re.I) and not _NG.search(d): continue      # cả dòng là dặn nơi nhận
        dau = re.match(r'([^:;.]{2,60}):\s+', d); goc = dau[1] if dau else _don_vi(d)
        for i, c in enumerate(re.split(r';\s+|(?<=[^\d.][^\d.])\.\s+(?=[A-ZĐÀÁẢÃẠĂẰẮẲẴẶÂẦẤẨẪẬÈÉẺẼẸÊỀẾỂỄỆÌÍỈĨỊÒÓỎÕỌÔỒỐỔỖỘƠỜỚỞỠỢÙÚỦŨỤƯỪỨỬỮỰỲÝỶỸỴ])', d)):
            c = c.strip(' .;')
            if _KHONG_NEU.search(c) and not _NG.search(c): continue                        # "không nêu hạn": lời báo cho người soạn, không phải ý phải đưa vào bài
            if len(_tieng(c)) >= 4 and not (_HANH_CHINH.search(c) and not _NG.search(c)) or _NG.search(c) and re.match(r'(?:báo\s+cáo|trình|hoàn\s+thành|xong|gửi)\b', c, re.I): ra.append((goc + ': ' if i and goc else '') + c)
    return ra


_TEN_CQ = re.compile(r'(?:hai |các |ba )?(?:Bộ trưởng |Thứ trưởng )?\b(?:Bộ|Sở|Vụ|Cục|Ban|Ủy ban nhân dân|UBND|Ngân hàng)\s+(?:[A-ZĐÀÁẢÃẠĂẰẮẲẴẶÂẦẤẨẪẬÈÉẺẼẸÊỀẾỂỄỆÌÍỈĨỊÒÓỎÕỌÔỒỐỔỖỘƠỜỚỞỠỢÙÚỦŨỤƯỪỨỬỮỰỲÝỶỸỴ][\wÀ-ỹ&]*(?:\s+(?:và\s+)?[a-zà-ỹđ]+){0,3}(?:,\s+|\s+và\s+|\s+-\s+|\s+)?){1,4}|\bB[A-ZĐ&]{1,9}\b|\b(?:P?TTg|VPCP|UBND|HĐND)\b')
_TEN_CHUNG = set('thủ tướng chính phủ phó bộ trưởng ủy ban nhân dân tỉnh thành phố địa phương cơ quan'.split())
_KQ = [(re.compile(x, re.I), re.compile(z, re.I)) for x, z in (      # kết luận người soạn đã giao: bài phải nói đúng ý ấy, không chỉ có các chữ rời
    (r'không\s+có\s+(?:căn\s+cứ|cơ\s+sở)', r'không\s+(?:có\s+)?(?:đủ\s+)?(?:căn\s+cứ|cơ\s+sở)|không\s+đúng|không\s+(?:công|chấp)\s+nhận|bác\s+(?:nội\s+dung|đơn|khiếu)'),
    (r'(?<!không )(?<!chưa )\bcó\s+(?:căn\s+cứ|cơ\s+sở)', r'(?<!không )(?<!chưa )\bcó\s+(?:căn\s+cứ|cơ\s+sở)|khiếu\s+nại\s+(?:là\s+)?đúng|đúng\s+một\s+phần|công\s+nhận'),
    (r'(?:không|chưa)\s+(?:đồng\s+ý|chấp\s+thuận|thống\s+nhất)', r'(?:không|chưa)\s+(?:đồng\s+ý|chấp\s+thuận|thống\s+nhất|có\s+cơ\s+sở|xem\s+xét)'))]
_SOHIEU = re.compile(r'(?<![\w/])\d+[a-z]?/(?:\d{4}/)?[A-ZĐ][\w&Đ-]*(?:-[\w&Đ]+)?')
def thieu(y, bai, nguong=0.45, tach_viec=True):
    """tach_viec=False, nguong=0.5 là thước đã ghi trước cho mốc QĐ-82, QĐ-83; thước mới (28/12) xét riêng phần việc, không tính tên cơ quan."""
    v = re.search(r'^\s*N[ơo]i\s+nh[ậa]n\s*:', bai, re.M); than = bo_dia_danh(bai[:v.start()] if v else bai); D = [d for d in re.split(r'\n\s*\n|\n(?=\s*(?:\d+\s*[.)]|[a-zđ]\)|[-–+•]))', than) if d.strip()]
    co = du_kien(than); ngay = {(k[1], k[2]) for k in co if k[0] == 'ngay'}; thang = {(k[1], k[2]) for k in co if k[0] == 'thang'} | {(int(m[2]), int(m[3])) for m in _NG.finditer(_KH.sub(' ', re.sub(r'\s+', ' ', than))) if m[3]}; T = [_tieng(d) for d in D]; T += [a | b for a, b in zip(T, T[1:])]; ra = []
    for c in cac_y(y):
        w = _tieng(c); chu = {x for x in w if not x.isdigit()}
        phu = max((len(chu & t) / max(1, len(chu)) for t in T), default=0.0)
        viec = _tieng(_TEN_CQ.sub(' ', c)) - _TEN_CHUNG; viec = {x for x in viec if not x.isdigit()}       # tên cơ quan có thể nằm ở câu kết: phần việc phải thấy riêng
        if tach_viec and len(viec) >= 3: phu = min(phu, max((len(viec & t) / len(viec) for t in T), default=0.0))
        dk = [g for k, g in du_kien(c).items() if (k[1], k[2]) not in ngay and k[0] == 'ngay' or k[0] == 'thang' and (k[1], k[2]) not in thang or k[0] == 'so' and k not in co]
        if tach_viec:
            gb = _gon_so(than); dk += [m[0] for m in _SOHIEU.finditer(c) if _gon_so(m[0]).rstrip('.,;') not in gb and _gon_so(m[0]).rstrip('.,;') not in _gon_so(' '.join(dk))]
            dk += [f'kết luận “{re.search(a, c)[0]}”' for a, b in _KQ if re.search(a, c) and not re.search(b, than)]
        if phu < nguong or dk: ra.append({'y': c, 'phu': round(phu, 2), 'du_kien': dk, 'mat': phu < nguong})
    return ra


# ---------- điền lại hạn, ngày người soạn đã giao mà mô hình để trống
_TRONG = re.compile(r'(?P<ng>ngày\s+)?(?:(?P<a>…\s+tháng\s+…(?:\s+năm\s+…)?)|(?P<b>…\s*/\s*…(?:\s*/\s*…)?))|(?P<c>ngày\s+…)(?!\s*(?:tháng|/|năm))', re.I)
_SOVB = re.compile(r'(\d+[a-z]?\s*/\s*(?:\d{4}\s*/\s*)?[A-ZĐ][\w&Đ-]*)')
_HAN = re.compile(r'trước|chậm\s+nhất|hạn|muộn\s+nhất|đến\s+hết|hoàn\s+thành|xong', re.I)
_gon_so = lambda x: re.sub(r'\s+', '', x).upper()
def _viet(k, goc, m):
    """Viết ngày theo đúng kiểu của chỗ trống; thiếu năm trong yêu cầu thì viết đúng như yêu cầu, không tự thêm năm."""
    co_ng = bool(m['ng']) or bool(m['c'])
    if k[0] == 'thang': return f'tháng {k[1]} năm {k[2]}'
    d, th = k[1], k[2]; nam = re.search(r'\d{4}', goc); dd = lambda x: f'{x:02d}'
    if not nam: return ('ngày ' if co_ng else '') + f'{dd(d)}/{dd(th)}'
    if m['b']: return ('ngày ' if co_ng else '') + f'{dd(d)}/{dd(th)}/{nam[0]}'
    return ('ngày ' if co_ng else '') + f'{dd(d)} tháng {dd(th) if th < 3 else th} năm {nam[0]}'


def _ve(t, a, b):
    """Vế câu chứa đoạn [a, b): từ dấu chấm phẩy, dấu chấm hết câu, đầu mục phía trước tới dấu tương ứng phía sau."""
    tr = [m.end() for m in re.finditer(r'[;:]\s|(?<=[^\d.][^\d.])\.\s|\n\s*\n|\n(?=\s*(?:\d+\s*[.)]|[a-zđ]\)|[-–+•]))', t[:a])]; sa = re.search(r';|(?<=[^\d.])\.(?=\s|$)|\n\s*\n|\n(?=\s*(?:\d+\s*[.)]|[a-zđ]\)|[-–+•]))', t[b:])
    return (tr[-1] if tr else 0), (b + sa.start() if sa else len(t))


_DV_CO = re.compile(r'\b(?:Bộ|Sở|Ban|Cục|UBND|HĐND|Ủy|Công an|Thanh tra|Ngân hàng|Văn phòng|Tập đoàn|Hà Nội|TP|EVN|PVN|VPCP|NHNN|B[A-ZĐ&]{1,9}|CT|địa phương|bộ|tỉnh|cơ quan)\b')
_CHUNG = set('bộ ủy ban nhân dân sở thành phố trưởng chủ tịch thủ giám đốc phó thứ giao cơ quan các và của chính phủ cùng'.split())
def _ten_dv(x): return _tieng(x) - _CHUNG
def _muc_lon(t, a):
    "Đơn vị ở đầu mục đánh số gần nhất phía trên (mục 3 của mục 3a)."
    m = list(re.finditer(r'(?:^|\n)\s*(?:\d+\s*[.)]|Điều\s+\d+\.)\s*([^\n]{3,160})', t[:a]))
    if not m: return ''
    x = re.sub(r'^(?:Giao\s+|Yêu\s+cầu\s+|Đề\s+nghị\s+)?(?:(?:Bộ|Thứ)\s+trưởng\s+(?:các\s+Bộ\s*:?\s*)?|Chủ\s+tịch\s+|Thủ\s+trưởng\s+|Giám\s+đốc\s+)?', '', m[-1][1]); return re.split(r'\s+(?:chủ\s+trì|phối\s+hợp|chỉ\s+đạo|rà\s+soát|khẩn|tiếp\s+tục|báo\s+cáo|tổng\s+hợp|xây\s+dựng(?=\s+(?:kế|đề|phương|dự))|hoàn|có\s+trách|thực\s+hiện|chủ\s+động|theo|nghiên|tập\s+trung|đôn|hướng|tổ\s+chức)|[:,;(]', x)[0]


def _dau_muc(t, a):
    """Chữ đầu mục gần nhất phía trên ("4. Ban cán sự Đảng Bộ Y tế:"), để biết việc này giao cho ai."""
    m = list(re.finditer(r'(?:^|\n)\s*(?:\d+\s*[.)]|[a-zđ]\))\s*([^\n]{3,140})', t[:a])); return m[-1][1] if m else ''


def dien_han(y, bai, chac=0.6, hon=0.15):
    """→ (bài mới, [(hạn đã điền, câu yêu cầu)]). Chỉ điền ngày có trong yêu cầu, vào chỗ mô hình để trống, khi: cùng số hiệu văn bản đứng ngay trước; hoặc vế câu khớp từ 60% số chữ của câu yêu cầu,
    hơn chỗ trống đứng thứ hai từ 15 điểm và cùng là hạn hay cùng không phải hạn. Không chắc thì để nguyên cho người điền."""
    v = re.search(r'^\s*N[ơo]i\s+nh[ậa]n\s*:', bai, re.M); het = v.start() if v else len(bai); da = []
    viec = []
    for c in cac_y(y):
        co = du_kien(bo_dia_danh(bai[:het])); ngay = {(k[1], k[2]) for k in co if k[0] == 'ngay'}; thang = {(k[1], k[2]) for k in co if k[0] == 'thang'}
        sach = _KH.sub(lambda m: ' ' * len(m[0]), c)
        for k, goc in du_kien(c).items():
            if k[0] == 'so' or k[0] == 'ngay' and (k[1], k[2]) in ngay or k[0] == 'thang' and (k[1], k[2]) in thang: continue
            i = c.find(goc); so = _SOVB.findall(c[max(0, i - 45):i]) if i >= 0 else []; viec.append((c, k, goc, so[-1] if so else '', i))
    so_han_y = sum(bool(_HAN.search(c[max(0, i - 30):i])) for c, k, goc, so, i in viec); so_han_bai = sum(bool(_HAN.search(bai[max(0, m.start() - 30):m.start()])) for m in _TRONG.finditer(bai, 0, het))
    CT = [_ten_dv(m[1]) for m in re.finditer(r'((?:Bộ|Sở|Ban|Cục|Vụ|UBND|Ủy\s+ban|Tập\s+đoàn|Ngân\s+hàng|Thanh\s+tra|Công\s+an)\s[^,.;:\n]{2,60}?)\s+chủ\s+trì', y)]; chu_tri = CT[0] if len(CT) == 1 else set()
    dung = {}                                                                      # vị trí chỗ trống → (điểm, việc)
    for j, (c, k, goc, so, i) in enumerate(viec):
        cho = []
        for m in _TRONG.finditer(bai, 0, het):
            tr = bai[max(0, m.start() - 60):m.start()]; s2 = _SOVB.findall(tr); s2 = s2[-1] if s2 and re.search(re.escape(s2[-1]) + r'\s*(?:,|\()?\s*$', tr) else ''
            if so or s2 or re.search(r'…\s*/\s*[…A-ZĐ][^\s]*\s*$|số\s+…\s*$', tr):   # ngày của một văn bản: chỉ nhận khi trùng số hiệu
                if so and s2 and _gon_so(so) == _gon_so(s2): cho.append((2.0, m))
                continue
            if re.search(r'(?:Luật|Bộ luật|Pháp lệnh|Hiến pháp)\s[^;,.\n]{0,120}\s*$', bai[max(0, m.start() - 140):m.start()]): continue      # ngày của một luật: su_viec.dung_ngay_luat lo, không đoán theo câu (M12-0099)
            a, b = _ve(bai, m.start(), m.end()); ctx = bai[a:b]; w = {x for x in _tieng(_KH.sub(' ', c)) if not x.isdigit()}; w1 = _tieng(ctx); w2 = w1 | _tieng(_dau_muc(bai, a))
            la_han = bool(_HAN.search(c[max(0, i - 30):i]))
            if not w or la_han != bool(_HAN.search(bai[max(a, m.start() - 30):m.start()])): continue
            if len(w & w1) < 2: continue
            if la_han:                                                               # hạn giao việc: đúng đơn vị nhận việc mới điền
                nv, muc = _ten_dv(c.split(': ')[0]) if ': ' in c and re.search(_DV_CO, c.split(': ')[0]) else set(), _ten_dv(_muc_lon(bai, a))
                co_dv = bool(re.search(_DV_CO, _muc_lon(bai, a)))
                if nv and co_dv and len(nv & muc) < 0.6 * min(len(nv), len(muc) or 99): continue
                if nv and not co_dv and len(nv & w1) < 0.6 * len(nv): continue
                if not nv and co_dv and chu_tri and len(chu_tri & muc) < 0.6 * min(len(chu_tri), len(muc) or 99): continue      # hạn chung của việc do Bộ A chủ trì, không điền vào mục máy tự giao cho Bộ B (M12-0048)
                if not nv and co_dv and (so_han_bai > 1 or so_han_y > 1): continue      # yêu cầu không nói giao ai mà có nhiều hạn: không đoán
            cho.append((len(w & w2) / len(w) + 0.1 * len(w & w1) / max(1, len(w1)), m))
        cho.sort(key=lambda x: -x[0])
        if not cho or cho[0][0] < chac or len(cho) > 1 and cho[0][0] < 2 and cho[0][0] - cho[1][0] < hon: continue
        for d, m in (cho if cho[0][0] == 2.0 else cho[:1]):
            if d == 2.0 or m.start() not in dung or dung[m.start()][0] < d: dung[m.start()] = (d, j, m)
    for vt in sorted(dung, reverse=True):
        _, j, m = dung[vt]; c, k, goc, so, _i = viec[j]; moi = _viet(k, goc, m); goc_m = m[0]
        if goc_m[:1] == 'N' and moi[:1] == 'n': moi = 'N' + moi[1:]
        bai = bai[:m.start()] + moi + bai[m.end():]; da.append((moi, c))
    return bai, da[::-1]


# ---------- số liệu còn nguyên con số mà đổi nghĩa ("kiểm đếm 93%" thành "đã giải phóng 93%"), hoặc mất chữ "trên", "khoảng"
_SO2 = re.compile(r'(?<![\w/.,-])(\d{1,3}(?:\.\d{3})+(?:,\d+)?|\d+(?:,\d+)?)\s*(%|MW|kWh|ha|km|m2|m²|tỷ|triệu|nghìn|người|hộ|ca|liều|tấn|dự án|căn|đồng|xã|phường|huyện|tỉnh|con|gia cầm|thôn|bản|trường|thẻ|hồ sơ|doanh nghiệp|cơ sở|vụ|lượt|công trình|chuyến)(?![\wÀ-ỹ])', re.I)   # thêm đơn vị đếm; thước của mốc QĐ-82 vẫn dùng _SO
_MUC = re.compile(r'(?:^|[\s(])(trên|hơn|khoảng|gần|dưới|tối đa|tối thiểu|ít nhất|không quá|chưa tới|chưa đến)\s*$', re.I)
_BO_QUA = _DUNG | set('đạt còn tổng số lượng mức tỷ lệ gồm có được trên hơn khoảng gần dưới tối đa thiểu ít nhất không quá chưa tới đến hiện nay đến mới giao làm'.split())
def _canh(t, m):
    """Chữ đứng cạnh con số: (3 chữ có nghĩa gần nhất bên trái trong cùng vế, 3 chữ bên phải)."""
    tr = re.split(r'[,;:.()\n](?=\s|$)|\s[-–]\s', t[max(0, m.start() - 90):m.start()])[-1]; sa = re.split(r'[,;:.()\n](?=\s|$)|\s[-–]\s', t[m.end():m.end() + 60])[0]; w = lambda x: [z for z in (y.lower() for y in _CHU.findall(x)) if z not in _BO_QUA and not z.isdigit()]
    return w(tr)[-3:], w(sa)[:3]
def so_lech(y, bai):
    """→ [(chữ trong yêu cầu, câu trong bài)]: con số người soạn đưa vẫn có trong bài nhưng mọi chỗ đều đi với việc khác."""
    v = re.search(r'^\s*N[ơo]i\s+nh[ậa]n\s*:', bai, re.M); than = bai[:v.start()] if v else bai; ra = []; khoa = lambda m: (m[1].lstrip('0') or '0', m[2].lower().replace('²', '2'))
    B = [(khoa(m), m) for m in _SO2.finditer(than)]
    for c in y.split('\n'):
        for m in _SO2.finditer(c):
            a, b = _canh(c, m); X = [k for q, k in B if q == khoa(m)]
            if not X or len(a + b) < 2: continue
            def khop(k):
                quanh = {z.lower() for z in _CHU.findall(than[max(0, k.start() - 130):k.end() + 110])}
                return (not a or bool(set(a) & quanh)) and (not b or a or bool(set(b) & quanh))
            if not any(khop(k) for k in X):
                k = X[0]; d = max(than.rfind(z, 0, k.start()) + len(z) for z in ('. ', '\n', '; ', ', ')); ra.append((' '.join(c[max(0, m.start() - 40):m.end()].split(' ')[1 if m.start() > 40 else 0:]).strip(' -'), than[d:k.end()].strip()))
    return ra
def giu_muc(y, bai):
    """Đề ghi "trên 60 xã", bài ghi "60 xã" (chỉ một chỗ, không có chữ chỉ mức nào): trả lại chữ "trên"."""
    v = re.search(r'^\s*N[ơo]i\s+nh[ậa]n\s*:', bai, re.M); het = v.start() if v else len(bai); da = []; khoa = lambda m: (m[1].lstrip('0') or '0', m[2].lower().replace('²', '2'))
    for c in y.split('\n'):
        for m in _SO2.finditer(c):
            q = _MUC.search(c[:m.start()])
            if not q or sum(khoa(z) == khoa(m) for z in _SO2.finditer(y)) != 1: continue
            X = [k for k in _SO2.finditer(bai[:het]) if khoa(k) == khoa(m)]
            if len(X) != 1 or _MUC.search(bai[:X[0].start()]) or re.search(r'(?:cả|đủ|tất cả|đúng)\s*$', bai[:X[0].start()]): continue
            i = X[0].start(); bai = bai[:i] + q[1].lower() + ' ' + bai[i:]; het += len(q[1]) + 1; da.append(f'{q[1].lower()} {m[0].strip()}')
    return bai, da
