"""QĐ-94 · Đọc lời giao việc bằng mô hình thay cho mẫu câu.
Phần mềm cắt lời giao việc thành từng mẩu đánh số (tất định). Mô hình gốc trên máy chỉ làm hai việc nhỏ: xếp loại từng mẩu, và chép ra vài thông tin (gửi ai, ai ký, ai cho ý kiến, họp ngày nào). Phần mềm soát lại rồi lắp thành một bản ghi theo khuôn quen thuộc cho các bước sau (chuan_yeu_cau, viet_lai, dung_than).
Nguyên tắc: không chữ nào do mô hình tự viết được vào bản ghi; mẩu nào không chắc thì coi là nội dung; số hiệu, ngày tháng không được rơi.
Hỏng ở đâu thì trả None, nơi gọi dùng lại cách đọc cũ."""
import hashlib, json, re
BAT = True      # bật khi đạt tiêu chuẩn đã ghi trong DECISIONS (QĐ-94)
bat_cho = lambda mo_hinh: bool(BAT and re.search(r'14b|30b', str(mo_hinh or '').lower()))      # gốc 14B và 30B đọc đủ đúng; gốc 8B giữ cách đọc bằng mẫu câu. QĐ-112: trước đó chỉ bật cho 14B nên trợ lý mở bằng 30B vẫn đọc bằng mẫu câu
HOA = 'A-ZĐÀÁẢÃẠĂẰẮẲẴẶÂẦẤẨẪẬÈÉẺẼẸÊỀẾỂỄỆÌÍỈĨỊÒÓỎÕỌÔỒỐỔỖỘƠỜỚỞỠỢÙÚỦŨỤƯỪỨỬỮỰỲÝỶỸỴ'
_gon = lambda s: re.sub(r'\s+', ' ', s or '').strip()
_DAU = re.compile(r'^(\s*)((?:-{1,2}>|→|>{1,2}|!!|[-–+•*▪●·]{1,3}|\.(?=\s)|\d{1,2}\s*[/.)](?!\d)|(?!v/v)\(?[a-zđ1-9][/)]|[A-HĐ]\d{1,2}\s*[–:.)-](?=\s)|[A-HĐ][.)]|[a-hđ]\.(?=\s)|[IVX]{1,4}[.)])\s*)?')
_SO_HIEU = r'\d+[a-z]?(?:/\d{4})?[/-][A-ZĐ][\w&Đ./-]*\w|\d+-[A-ZĐ]{2}[\w/-]*'
_so = lambda t: set(re.findall(r'(?<![\w/])(?:' + _SO_HIEU + r')', t)) | {re.sub(r'(?<!\d)0(?=\d)', '', x) for x in re.findall(r'(?<![\d/])\d{1,2}/\d{1,2}/\d{4}', t)}
NHAN = {'D': 'Lời dặn người soạn', 'G': 'Nơi gửi, nơi nhận', 'H': 'Thông tin cuộc họp', 'B': 'Bối cảnh, căn cứ', 'V': 'Ý kiến, việc giao', 'M': 'Tiêu đề nhóm'}


def _cau(t):
    """Tách câu, không tách trong ngoặc, sau chữ tắt có chấm, sau số."""
    ra, dau, sau = [], 0, 0
    for m in re.finditer(r'[()\[\]]|[.!?…](?=\s+["“(]?[' + HOA + r'\d])', t):
        c = m[0]
        if c in '([': sau += 1
        elif c in ')]': sau = max(0, sau - 1)
        elif sau == 0 and re.search(r'(?:^|\s)(?:TP|Tp)$', t[dau:m.start()]) and re.match(r'\.\s+(?:HCM|HN|ĐN|(?:Hồ|Hà|Đà|Cần|Hải|Huế|Vinh|Thủ|Nha|Biên|Buôn|Đông|Quảng|Nam|Thanh|Thái|Việt|Vũng|Mỹ|Long|Tân|Quy|Pleiku|Phan|Hạ|Lạng|Lào|Bắc|Hòa|Hoà|Bạc|Bến|Cà|Cao|Châu|Dĩ|Điện|Đồng|Gia|Kon|Móng|Ninh|Phú|Phủ|Rạch|Sa|Sóc|Sơn|Tam|Tây|Thuận|Trà|Tuy|Tuyên|Uông|Vĩnh|Yên)(?![\wÀ-ỹ]))', t[m.start():]): continue
        elif sau == 0 and not re.search(r'(?:^|[\s(])(?:TS|ThS|PGS|GS|St|v\.v|TL|KT|TM|TUQ|[A-ZĐ]|\d{1,2})$', t[dau:m.start()]): ra.append(t[dau:m.end()]); dau = m.end()
    ra.append(t[dau:]); return [x.strip() for x in ra if x.strip(' .')]


def _liet_ke(t):
    """"… giao: (1) …; (2) …" hoặc "a/ …; b/ …" trên một dòng → từng khoản."""
    for rx in (r'\((\d)\)\s*', r'\(([a-hđ])\)\s*', r'(?<![\w/])(\d)/\s*(?=[^\d\s])', r'(?<![\w/])([a-hđ])/\s*(?=[^\d\s])'):
        X = [m for m in re.finditer(rx, t)]; bat = [m for k, m in enumerate(X) if m[1] in '123456789abcdđegh']
        if len(bat) >= 2 and bat[0][1] in '1a' and bat[1][1] in '2b':
            ra = [t[:bat[0].start()]] + [t[m.end():(bat[k + 1].start() if k + 1 < len(bat) else len(t))] for k, m in enumerate(bat)]; return [ra[0].strip()] + [x.strip(' ;') for x in ra[1:]]
    return None


_COT_BO = re.compile(r'^(?:TT|STT|Số\s+TT|#)$', re.I)
_COT_CHU = re.compile(r'chủ\s+trì|đầu\s+mối|cơ\s+quan|đơn\s+vị|ai\s+làm|tỉnh|địa\s+phương', re.I)
_COT_CUNG = re.compile(r'cùng|phối\s+hợp', re.I)
_COT_HAN = re.compile(r'hạn|thời\s+gian|khi\s+nào|xong', re.I)
def _hang(dau, o):
    chu, cung, han, con = '', '', '', []
    for h, c in zip(dau, o):
        c = c.strip()
        if not c or _COT_BO.match(h.strip()): continue
        if _COT_CUNG.search(h): cung = c
        elif _COT_CHU.search(h) and not chu: chu = c
        elif _COT_HAN.search(h): han = c
        else: con.append(c)
    t = '; '.join(con)
    if chu: t = chu + (f' chủ trì, cùng {cung}' if cung else '') + ': ' + t
    return t.rstrip(' .;') + (f'; hạn {han}' if han else '')


def _loai_dau(m):
    m = re.sub(r'[^\wĐđ]', '', m or '') or (m or '').strip()[:1]; return '1' if m[:1].isdigit() else 'a' if m[:1].islower() else 'A' if m[:1].isupper() else m[:1]


def cat(y):
    """→ [{'t': chữ, 'dong': số dòng gốc, 'cap': cấp thụt, 'dau': có dấu đầu dòng}]"""
    L = [d.replace('\t', '  ').rstrip() for d in (y or '').split('\n')]; ra, i = [], 0
    while i < len(L):
        d = L[i]
        if not d.strip(): i += 1; continue
        if d.count('|') >= 1:
            j = i
            while j < len(L) and L[j].count('|') >= 1: j += 1
            K = [[c.strip() for c in x.strip().strip('|').split('|')] if x.strip().startswith('|') or x.strip().endswith('|') and x.count('|') > len(L[i].split('|')) - 1 else [c.strip() for c in x.split('|')] for x in L[i:j]]; K = [k for k in K if not all(re.fullmatch(r'[-: ]*', c) for c in k)]
            if len(K) >= 2 and all(len(c.split()) <= 6 for c in K[0]):
                for n, k in enumerate(K[1:]):
                    t = _hang(K[0], k + [''] * (len(K[0]) - len(k)))
                    if t: ra.append({'t': t, 'dong': i + 1 + n, 'cap': 0, 'dau': True, 'bang': True})
                i = j; continue
        m = _DAU.match(d); t = re.sub(r'^([^>:]{2,32}?)\s+>\s+(?=\S)', r'\1: ', d[m.end():].strip()); cap = len(m[1]) // 2 + (1 if m[2] and re.match(r'(?:\+\+|>>?\s*>)', m[2]) else 0); co = bool(m[2])
        if not t: i += 1; continue
        lk = _liet_ke(t)
        if lk:
            for k, x in enumerate(lk):
                for c in (_cau(x) if k == 0 else [x]): ra.append({'t': c, 'dong': i, 'cap': cap + (1 if k else 0), 'dau': co if k == 0 else True, 'lk': k})
        else:
            for c in _cau(t): ra.append({'t': c, 'dong': i, 'cap': cap, 'dau': co, 'kieu': _loai_dau(m[2])})
        i += 1
    return ra


HE = 'Bạn là chuyên viên văn thư. Bạn đọc bản ghi nhanh của người giao việc soạn văn bản và chỉ xếp loại, không viết lại, không giải thích.'
def hoi_nhan(P, loai, trich_yeu):
    hop = 'H = thông tin cuộc họp hoặc chuyến đi: ngày, địa điểm, ai chủ trì, những ai dự\n' if loai == 'Thông báo' else ''; vd = '"Họp sáng 05/3/2024 ở trụ sở, có Sở Y tế, Sở Tài chính" = H\n' if loai == 'Thông báo' else ''
    return [{'role': 'system', 'content': HE}, {'role': 'user', 'content': f'''Dưới đây là bản ghi nhanh giao soạn một {loai.lower()} ({_gon(trich_yeu)}), đã cắt thành {len(P)} mẩu đánh số. Xếp mỗi mẩu vào đúng một loại:
D = lời dặn riêng cho người soạn: nhờ soạn, chuyển phòng nào làm, chào hỏi, cách viết ngắn hay dài, cách trình bày, chỗ cần để ý khi viết, nhắc không có hạn, nhắc đừng ghi gì, ai ký, xong trình ai
G = văn bản này gửi cho ai, nơi nhận, sao gửi
{hop}B = bối cảnh, căn cứ: văn bản nào gửi đến, ai đã báo cáo hay góp ý, sự việc gì đã xảy ra, ai đã cho ý kiến
V = nội dung lãnh đạo muốn nói: nhận xét, kết luận, đồng ý hay không, yêu cầu, giao việc cho cơ quan nào, thời hạn của việc
M = chỉ là tiêu đề của nhóm các câu đứng ngay sau, bản thân chưa thành ý

Ví dụ:
"Em soạn hộ chị cái công văn nhé" = D
"Đề nghị Phòng Tổng hợp dự thảo công văn gửi Sở Y tế về việc mua thuốc, Phó Giám đốc ký thay" = D
"Chuyển Phòng Tổng hợp." = D
"Đ/c An ký" = D
"Không cần kể dài" = D
"Để ý chỗ tên cơ quan, viết cho đủ" = D
"Phần số liệu lập thành bảng kèm theo" = D
"Gửi Sở Y tế và UBND các huyện" = G
{vd}"Sở Y tế có Tờ trình 12/TTr-SYT ngày 02/3/2024 xin mua thiết bị" = B
"Giám đốc Sở Y tế rà lại danh mục, báo cáo trước 20/3/2024" = V
"Chủ tịch giao 2 sở: Y tế, Tài chính" = V
"Đồng ý với đề nghị của Sở" = V
"Sở Tài chính:" = M
Phân vân giữa D và V thì chọn V.

Các mẩu:
''' + '\n'.join(f"{k}. {p['t']}" for k, p in enumerate(P, 1)) + f'\n\nTrả lời đúng {len(P)} dòng, mỗi dòng dạng "số=loại", ví dụ "1=D".'}]


ma_loi = lambda tin: hashlib.sha256(json.dumps(tin, ensure_ascii=False).encode('utf-8')).hexdigest()[:16]      # để tính lại từ nhật ký mà không cần mô hình
def doc_nhan(ra, n):
    N = {int(a): b for a, b in re.findall(r'(?m)^\W*(\d{1,3})\s*[=:.)]\s*\W?([DGHBVM])\b', ra)}
    return [N.get(k) for k in range(1, n + 1)]


O = [('GUI', 'văn bản gửi tới những nơi nào (phần Kính gửi)'), ('NHAN', 'nơi nhận thêm, sao gửi'), ('KY', 'ai ký văn bản: chức vụ và tên'), ('YKIEN', 'lãnh đạo nào cho ý kiến hoặc kết luận: chức vụ và tên'), ('NGAY', 'cuộc họp diễn ra ngày nào'), ('NOI', 'cuộc họp ở đâu'), ('DU', 'những ai dự họp hoặc cùng đi')]
_CHEP = 'Bạn là chuyên viên văn thư. Bạn chép lại thông tin có sẵn trong bản ghi, đúng từng chữ, không thêm, không viết đủ chữ tắt, không đoán.'
def hoi_gui(L, loai, trich_yeu):
    """Chỉ đưa các câu dặn và câu nói nơi gửi, để mô hình khỏi lấy nhầm cơ quan nhắc tới trong nội dung."""
    return [{'role': 'system', 'content': _CHEP}, {'role': 'user', 'content': f'''Người giao việc dặn người soạn một {loai.lower()} ({_gon(trich_yeu)}) các câu sau:

''' + '\n'.join('- ' + x for x in L) + '''

Chép ra ba mục, mỗi mục một dòng, đúng chữ trong các câu trên, nhiều nơi thì cách nhau bằng dấu chấm phẩy. Không nói thì viết KHÔNG.
GUI: tên những nơi văn bản này gửi tới (phần Kính gửi)
NHAN: tên những nơi được nhận thêm, sao gửi
KY: tên và chức vụ người ký văn bản này

Ví dụ với hai câu "Phòng A làm CV gửi Sở YT và UBND huyện B, gửi thêm Sở TC để biết" và "Đ/c An ký" thì trả lời:
GUI: Sở YT; UBND huyện B
NHAN: Sở TC
KY: Đ/c An'''}]


def hoi_o(y, loai, trich_yeu):
    ds = O[3:] if loai == 'Thông báo' else O[3:4]
    return [{'role': 'system', 'content': _CHEP}, {'role': 'user', 'content': f'Bản ghi nhanh giao soạn một {loai.lower()} ({_gon(trich_yeu)}):\n\n{y.strip()}\n\nChép ra các mục sau, mỗi mục một dòng, đúng chữ trong bản ghi, nhiều nơi thì cách nhau bằng dấu chấm phẩy. Bản ghi không nói thì viết KHÔNG.\n' + '\n'.join(f'{a}: {b}' for a, b in ds)}]


def _noi(v):
    """"Vụ CN: làm CV gửi Bộ KHĐT và UBND TP HN v/v gỡ vướng" → ["Bộ KHĐT", "UBND TP HN"]"""
    ra = []
    for z in re.split(r'\s*;\s*|\s*(?:[Đđ]ồng\s+)?[Kk]ính\s+gửi:?\s+', v):
        z = re.sub(r'\s*\((?:ghi|kèm|nhớ|để)[^)]*\)?', '', _gon(z)).strip(' .,;"/'); m = [x for x in re.finditer(r'(?<![\wÀ-ỹ])(?:gửi|tới|nơi\s+nhận)(?:\s+(?:thêm|cho|tới|đến|cả|thẳng|riêng|kèm|đích\s+danh|có|nhớ|là))*:?\s+(?=\S)', z, re.I)]
        if m: z = z[m[-1].end():]
        z = re.sub(r'^Điện\s+(?=(?:BT|Bộ|CT|Chủ|Thủ|các|UBND|Ban))', '', z)
        z = z if re.match(r'(?:Ban|Ủy\s+ban|UB|BCĐ|Tổ|Hội\s+đồng)', z) else re.sub(r'\s+về\s.*$', '', z)
        z = re.sub(r'\s*(?:,\s*)?(?:(?<![\wÀ-ỹ])v/v\s|\(?(?<![\wÀ-ỹ])để\s+(?:báo|b/c|biết|theo|phối|thực)|(?<![\wÀ-ỹ])(?:đ/c|đồng chí|anh|chị)\s+[^,;]{2,30}\s+ký|(?<![\wÀ-ỹ])(?:PCN|BTCN|PCT|PCVP|Phó\s+(?:Chủ\s+nhiệm|Chủ\s+tịch|Giám\s+đốc|Chánh))[^,;]{0,40}\s+ký|(?<![\wÀ-ỹ])trình\s).*$', '', z, flags=re.I).strip(' .,;')
        if len(z) > 1 and not re.match(r'(?:không|kèm|bản|tài\s+liệu|phụ\s+lục|như\s+trên|các\s+nơi)\b', z, re.I): ra += [x.strip(' .,;') for x in re.split(r'\s+và\s+(?=(?:[BSC]ộ\s|UBND|HĐND|Ủy\s+ban|Sở\s|B[A-ZĐ]{1,8}\b|PTTg|TTg|TP|tỉnh\s|các\s|Thành\s+ủy|Tỉnh\s+ủy|Đài|[Bb]áo\s|Cục\s|Hội\s|Hiệp\s|Tổng\s|Tập\s+đoàn|Ngân\s+hàng|Công\s+ty|Chủ\s+tịch))', z) if x.strip(' .,;')]
    return ra


_chu = lambda s: re.sub(r'[^\wÀ-ỹ&/+]+', ' ', s.lower()).strip()
def _mo(s):
    import chuan_yeu_cau as C
    s = re.sub(r'(?<![\wÀ-ỹ])(BT|CT)(?=\s+(?:Bộ|UBND|Ủy|các|B[A-ZĐ]|HĐ))', lambda m: {'BT': 'Bộ trưởng', 'CT': 'Chủ tịch'}[m[1]], s); return _chu(C.mo_viet_tat('Gửi ' + s))


def _co_that(x, y):
    """Nơi gửi mô hình trả lời có thật trong phần đã đọc không: mở chữ tắt cả hai bên rồi so từng tiếng. "Bộ TNMT" và "Bộ Tài nguyên và Môi trường" là một; tên không có trong đề thì không nhận."""
    a = [w for w in _mo(x).split()[1:] if w not in ('và', 'các', 'đồng', 'chí', 'đ', 'c')]; b = set(_mo(y).split()); return bool(a) and all(w in b for w in a)


_DUNG_DAU = r'(?:BT|Bộ\s+trưởng|CT|Chủ\s+tịch|Thủ\s+trưởng|Thống\s+đốc|Tổng\s+[Gg]iám\s+đốc)'
def _them_chuc(x, y):
    """Đề ghi "BT Bộ CA, CT UBND TP" mà mô hình chép "Bộ CA; UBND TP": gửi đích danh người đứng đầu thì giữ chức danh."""
    m = re.search(r'(?<![\wÀ-ỹ])(' + _DUNG_DAU + r')\s+' + re.escape(x) + r'(?![\wÀ-ỹ])', y); return m[1] + ' ' + x if m and not re.match(_DUNG_DAU, x) else x


_NGUOI = r'(?:PTTg|TTg|Phó\s+TTg|Phó\s+Thủ\s+tướng|Thủ\s+tướng|LĐCP|Lãnh\s+đạo\s+Chính\s+phủ|Bộ\s+trưởng|Chủ\s+nhiệm|Chủ\s+tịch|Giám\s+đốc)(?:\s+(?:TT|Thường\s+trực))?(?:\s+(?:CP|Chính\s+phủ))?(?:\s+[' + HOA + r'][a-zà-ỹđ]+){0,4}'
def _o_mot(a, v, Y, y):
    if not v or re.match(r'KH[ÔO]NG(?![\wÀ-ỹ])', v, re.I): return None
    if a in ('GUI', 'NHAN'): return [_them_chuc(x, y) for x in _noi(v) if ' ' + _chu(x) + ' ' in Y or _co_that(x, y) or _co_that(re.sub(r'\s*\([^)]*\)', '', x), y)]
    if a == 'DU': X = [_gon(z).strip(' .;,"') for z in re.split(r'\s*;\s*', v)]; return '; '.join(x for x in X if x and (' ' + _chu(x) + ' ' in Y or _co_that(re.sub(r'\s*\([^)]*\)', '', x), y)))
    if a == 'YKIEN': m = re.search(_NGUOI, v); v = m[0] if m else v
    v = v.split(';')[0]; return v.strip(' .;,') if ' ' + _chu(v) + ' ' in Y or a in ('NOI', 'YKIEN') and _co_that(v, y) else ''


def doc_o(ra, y, loai):
    """Chỉ nhận chữ có thật trong phần đã đưa cho mô hình đọc."""
    Y = ' ' + _chu(y) + ' '; F = {}
    for a, _ in O:
        F[a] = [] if a in ('GUI', 'NHAN') else ''
        for m in re.finditer(r'(?m)^\W*' + a + r'\W*:[ \t]*(.*)$', ra):
            x = _o_mot(a, _gon(m[1]).strip(' "“”/;'), Y, y)
            if x: F[a] = x; break
    return F


_CD = r'(?:PTTg|TTg|Phó\s+Thủ\s+tướng|Thủ\s+tướng|Phó\s+TTg)'
_TV = r'(?:công\s+văn|CV|thông\s+báo|TB|công\s+điện|CĐ|văn\s+bản|VB)(?![\wÀ-ỹ])(?!\s+(?:số\s+)?\d)'      # chính bản đang soạn, không phải văn bản có số
_CAU_DAN = re.compile(r'(?:(?<![\wÀ-ỹ])(?:nhé|nha|em\s+ơi|(?:các\s+)?em\s+(?:soạn|làm|viết|ghi|nhớ|xem|lo|thảo|để|đưa|gom|tách|lập|kèm)|(?:giúp|hộ)\s+(?:anh|chị|em|mình|tôi|cái|với)|nhờ\s+(?:em|anh|chị|đồng\s+chí|đ/c|các\s+(?:em|đồng\s+chí))|cho\s+(?:anh|chị|mình)\s)(?![\wÀ-ỹ])'
    r'|(?<![\wÀ-ỹ])(?:soạn|làm|viết|thảo|lập|dự\s+thảo|ra)\s+(?:\S+\s+){0,3}?' + _TV.replace('|văn\\s+bản|VB', '') +
    r'|(?<!đăng\s)(?<![\wÀ-ỹ])ký(?![\wÀ-ỹ])(?!\s+(?:kết|duyệt|ban|hợp|văn|biên|hiệp|cam|thỏa|thoả|năm|quyết|nghị|số))|(?<![\wÀ-ỹ])đừng(?![\wÀ-ỹ])|không\s+(?:cần\s+(?:kể|nêu|ghi|viết|dài|diễn)|phải\s+(?:kể|diễn|nêu)|đặt\s+hạn|ấn\s+định|nêu\s+(?:số|tên|hạn|lại)|kèm\s+hạn|có\s+hạn|kể)|viết\s+(?:gọn|ngắn|đủ|rõ|cho)|ghi\s+(?:đủ|rõ\s+chức|thêm|nhé|gọn)|ngắn\s+(?:thôi|gọn\s+thôi)'
    r'|^\W*(?:kính\s+)?chào\s|^\W*(?:xin\s+)?cảm\s+ơn|^\W*trân\s+trọng|(?<![\wÀ-ỹ])nhớ\s|^\W*PHIẾU|người\s+soạn|(?<![\wÀ-ỹ])ko\s+(?:kể|ghi|cần|nêu)|(?<![\wÀ-ỹ])(?:để|lưu)\s+ý(?![\wÀ-ỹ])|(?:bản\s+)?dự\s+thảo\s+(?:cũng|không|này)|(?:thông\s+báo|công\s+văn|công\s+điện|văn\s+bản)\s+(?:cũng\s+)?không\s+ghi|phần\s+(?:mở\s+đầu|kết)(?![\wÀ-ỹ])|^\W*mở\s+đầu(?:\s+ngắn)?|trong\s+' + _TV + r'|^\W*chuyển\s+(?:Vụ|Phòng|Cục|Ban)\s|loại\s+(?:VB|văn\s+bản)\s*:|(?:lập|thành)\s+bảng\s+kèm)', re.I)
_GIAO_SOAN = re.compile(r'(?<![\wÀ-ỹ])(?:soạn|làm|viết|thảo|lập|dự\s+thảo|ra|ghi|lên|chuẩn\s+bị)\s+(?:\S+\s+){0,4}?(?:' + _TV.replace('|văn\\s+bản|VB', '') + r'|(?<=soạn\s)(?:văn\s+bản|VB)(?![\wÀ-ỹ]))|^\W*(?:CV|TB|CĐ|Công\s+văn|Công\s+điện)\s+(?:gửi|của|đôn|trả|triển|VPCP)|(?<![\wÀ-ỹ])ký\s+thay\s', re.I)
_CO_VIEC = re.compile(r'(?:chủ\s+trì|phối\s+hợp|báo\s+cáo|rà\s+soát|trình\s+(?:TTg|Thủ\s+tướng|CP|Chính\s+phủ|cấp)|trước\s+(?:ngày\s+)?\d|đồng\s+ý|(?<![\wÀ-ỹ])giao(?!\s+(?:thông|dịch|tiếp|lưu|ban|soạn|nhận))\s|yêu\s+cầu|chịu\s+trách\s+nhiệm)', re.I)


def hoi_can(P, loai, trich_yeu):
    """Hỏi lại theo cách khác: người nhận văn bản có cần đọc câu này không. Hai câu hỏi cùng ý mà trả lời khác nhau thì là chỗ không chắc."""
    return [{'role': 'system', 'content': HE}, {'role': 'user', 'content': f'''Người giao việc nói với người soạn các câu dưới đây để soạn một {loai.lower()} ({_gon(trich_yeu)}). Có câu nói nội dung phải đưa vào văn bản, có câu chỉ để người soạn biết cách làm.
Với từng câu, hỏi: người nhận văn bản có cần đọc được ý của câu này trong văn bản không?
CÓ: sự việc, căn cứ, ý kiến của lãnh đạo, việc giao cho cơ quan, thời hạn của việc.
KHÔNG: câu giao soạn văn bản (ai soạn, soạn gì, gửi ai, ai ký), dặn viết ngắn hay dài, dặn đừng ghi điều gì, dặn dùng chữ nào, nhắc rằng không có hạn, ai ký, gửi ai.
LẪN: một câu có cả hai phần.

''' + '\n'.join(f"{k}. {p['t']}" for k, p in enumerate(P, 1)) + f'\n\nTrả lời đúng {len(P)} dòng, mỗi dòng dạng "số=CÓ", "số=KHÔNG" hoặc "số=LẪN".'}]


def doc_can(ra, n):
    N = {int(a): {'C': 'C', 'K': 'K', 'L': 'L'}[b[0].upper()] for a, b in re.findall(r'(?mi)^\W*(\d{1,3})\s*[=:.)]\s*\W?(CÓ|KHÔNG|LẪN)(?![\wÀ-ỹ])', ra)}
    return [N.get(k) for k in range(1, n + 1)]


def hoi_phan(P, K):
    return [{'role': 'system', 'content': 'Bạn là chuyên viên văn thư. Bạn chỉ chép lại chữ có sẵn, đúng từng chữ, không viết thêm, không viết đủ chữ tắt.'}, {'role': 'user', 'content': '''Mỗi câu dưới đây là lời người giao việc nói với người soạn văn bản, có thể lẫn lời dặn (nhờ soạn, cách viết, đừng ghi gì, ai ký, gửi ai) với nội dung phải đưa vào văn bản. Với mỗi câu, chép lại đúng từng chữ phần nội dung phải đưa vào văn bản, bỏ phần dặn. Cả câu chỉ là lời dặn thì ghi KHÔNG. Cả câu là nội dung thì chép cả câu.

Ví dụ:
"Mở đầu viết ngắn thôi: mưa lớn làm sạt lở ở 3 huyện" → mưa lớn làm sạt lở ở 3 huyện
"Sở Y tế rà lại danh mục, cái này nhớ ghi đủ nhé" → Sở Y tế rà lại danh mục
"Phòng A làm CV gửi Sở YT về mua thuốc, theo Tờ trình 12/TTr-SYT ngày 02/3/2024" → theo Tờ trình 12/TTr-SYT ngày 02/3/2024
"Em viết giúp cái công văn gửi Sở Y tế về việc mua thuốc ấy nhé" → KHÔNG
"Để ý chỗ này viết cho đúng tên cơ quan" → KHÔNG
"Không có hạn, đừng tự đặt" → KHÔNG

Các câu:
''' + '\n'.join(f"{n}. {P[k]['t']}" for n, k in enumerate(K, 1)) + f'\n\nTrả lời đúng {len(K)} dòng, mỗi dòng dạng "số=phần chép".'}]


def doc_phan(ra, P, K):
    """→ {mẩu: phần chép ('' nếu cả câu là lời dặn)}; phần chép không đúng từng chữ thì không nhận."""
    kq = {}
    for a, b in re.findall(r'(?m)^\W*(\d{1,3})\s*[=:.)→]+\s*(.*)$', ra):
        n = int(a) - 1; b = _gon(b).strip(' "“”')
        if not 0 <= n < len(K) or K[n] in kq: continue
        if re.match(r'KHÔNG\W*$', b): kq[K[n]] = ''; continue
        g = _gon(P[K[n]]['t']); i = g.lower().find(b.lower().rstrip(' .;,'))
        if b and i >= 0 and len(b.split()) >= 2: kq[K[n]] = g[i:i + len(b)].strip(' ;,')
    return kq


_co_ma = lambda t: {x for x in _so(t) if re.search(r'[A-ZĐ]', x)}
def _tieu_de(P, k):
    "Đúng là tiêu đề: ngắn, đứng trên một nhóm, sau dấu hai chấm không còn chữ."
    p, t = P[k], P[k]['t']; sau = k + 1 < len(P) and (P[k + 1]['dong'] > p['dong'] or P[k + 1].get('lk'))
    return bool(sau and len(t.split()) <= 16 and not _so(t) and not re.search(r':\s+\S', t) and not t.rstrip().endswith('.'))


_O_PHIEU = re.compile(r'\W*(?:Loại\s+(?:VB|văn\s+bản)|Người\s+(?:ký|soạn|giao)|Ký\s+thay|Độ\s+(?:khẩn|mật)|Đơn\s+vị\s+soạn)\s*:', re.I)      # ô của phiếu giao việc
_CHI_TEN = r'\W*(?:PCN|BTCN|PTTg|TTg|PCT|CT|[Đđ]/c|[Đđ]ồng\s+chí|[Aa]nh|[Cc]hị|Phó\s+Chủ\s+nhiệm)(?:\s+[' + HOA + r'][a-zà-ỹđ]+){1,4}[.]?'      # chỉ là tên một người
def can_hoi(P, N, C):
    """Các mẩu phải hỏi tách phần: hai lần trả lời không khớp nhau, hoặc có dấu hiệu lẫn lời dặn."""
    def can(k):
        t, n, c = P[k]['t'], N[k], C[k]
        if n == 'D' and c == 'K': return not (_CAU_DAN.search(t) or _GIAO_SOAN.search(t)) and len(t.split()) > 5
        if n == 'M' and _tieu_de(P, k) and not _CAU_DAN.search(t): return False
        if n == 'G': return c == 'C' and bool(_CO_VIEC.search(t))
        return n in ('D', None) or c in ('K', 'L', None) or bool(_CAU_DAN.search(t) or _GIAO_SOAN.search(t))
    return [k for k in range(len(P)) if can(k)]


def soat(P, N, C=None, F_=None, loai='', cq=''):
    """Gộp các lần hỏi. Hai lần cùng nói là lời dặn thì là lời dặn. Không khớp thì theo phần chép; không có phần chép dùng được thì giữ làm nội dung, trừ câu có dấu hiệu rõ là lời dặn. → (mẩu, nhãn) đã soát"""
    C = C or [None] * len(P); F_ = F_ or {}; N = list(N); P = [dict(p) for p in P]
    def nd(t): return 'H' if loai == 'Thông báo' and re.search(r'(?<![\wÀ-ỹ])họp(?![\wÀ-ỹ])', t, re.I) and re.search(r'\d{1,2}/\d{1,2}', t) else 'V' if _CO_VIEC.search(t) else 'B'
    for k, p in enumerate(P):
        t = p['t']; dan = bool(_CAU_DAN.search(t) or _GIAO_SOAN.search(t)); viec = bool(_CO_VIEC.search(t))
        if N[k] is None: N[k] = 'D' if C[k] == 'K' else nd(t)
        if k < 4 and re.match(r'\W*(?:Tiêu\s+đề|' + (r'Chủ\s+đề|Từ|Tới|' if k == 0 else '') + r'Subject|Re|Fwd|From|To|Cc|Ngày\s+gửi|Người\s+gửi|Người\s+nhận)\s*:\s*\S', t, re.I) and not re.search(r'(?<![\wÀ-ỹ])(?:chủ\s+trì|phối\s+hợp|yêu\s+cầu)(?![\wÀ-ỹ])', t): N[k] = 'D'; continue      # dòng đầu của thư điện tử: "Tiêu đề: [GẤP] CV hồ sơ …"
        if N[k] in 'BVMD' and re.match(r'\W*(?:(?:Trong|Ở|Còn)\s+)?(?:phần|đoạn)\s+(?:nội\s+dung|thân(?:\s+bài)?|mở(?:\s+(?:đầu|bài))?|kết(?:\s+(?:luận|bài))?|chính|dưới|trên)\s+(?:thì\s+|chỉ\s+|em\s+|nhớ\s+)?(?:không\s+cần|đừng|viết|ghi|nêu|bỏ|để|tránh|không\s+(?:kể|nêu|ghi|viết|khen))(?![\wÀ-ỹ])', t, re.I): N[k] = 'D'; continue      # "Trong phần nội dung không cần khen chê hay kể quá trình."
        if _O_PHIEU.match(t) or re.fullmatch(_CHI_TEN, t): N[k] = 'D'; continue
        if N[k] in 'BVG' and C[k] == 'K' and len(t.split()) <= 8 and _tieu_de(P, k) and not dan and not re.search(r'(?<![\wÀ-ỹ])(?:gửi|nhận|điện)(?![\wÀ-ỹ])', t, re.I) and (p.get('kieu') == 'A' or t.rstrip().endswith(':') or re.fullmatch(_CQ_TAT + r'(?:\s*[+,&]\s*' + _CQ_TAT + r')*\s*:?', t)): N[k] = 'M'; continue
        if N[k] in 'BVM' and t.isupper() and len(t.split()) >= 2 and re.match(r'\W*(?:PHIẾU|GIẤY|BẢN|YÊU\s+CẦU\s+SOẠN|GIAO\s+VIỆC)', t): N[k] = 'D'; continue      # tên của tờ phiếu
        if k < 3 and N[k] in 'BVM' and re.search(r'(?<![\wÀ-ỹ])(?:cần|sẽ|để|phải)\s+(?:thông\s+báo|truyền\s+đạt)\s+ý\s+kiến\s', t) and not _co_ma(t): N[k] = 'D'; continue
        if N[k] in 'BVD' and len(t.split()) <= 12 and re.search(r'(?<![\wÀ-ỹ])(?:không|ko|chưa)\s+(?:đặt|ghi|nêu|ấn\s+định|có|cần|phải)\s+(?:thêm\s+)?(?:thời\s+)?(?:hạn|mốc)(?![\wÀ-ỹ])', t, re.I) and not _co_ma(t): N[k] = 'D'; continue
        if N[k] == 'H' and loai != 'Thông báo': N[k] = nd(t)
        if loai == 'Thông báo' and k < 3 and N[k] in 'BVMD' and _GIAO_SOAN.search(t) and C[k] != 'K' and not re.search(r'(?<![\wÀ-ỹ])giao\s|yêu\s+cầu|chủ\s+trì,', t): N[k] = 'H'; continue      # câu giao soạn thông báo có nói ngày, nơi họp
        if loai == 'Công điện' and k < 4 and re.match(r'\W*Điện(?:\s+gửi|\s+tới|\s*:)', t): N[k] = 'G'; continue
        if loai == 'Thông báo' and (N[k] in 'BVM' or N[k] == 'D' and C[k] != 'K') and k < 8 and _TB_KL.match(t) and not re.search(r'(?<![\wÀ-ỹ])giao\s|yêu\s+cầu|báo\s+cáo', t): N[k] = 'H'; continue
        if N[k] == 'M' and not _tieu_de(P, k): N[k] = 'D' if dan and not viec and C[k] != 'C' or (C[k] == 'K' and len(t.split()) <= 5 and not re.search(r'\d|:', t)) else 'V' if viec else 'B'
        if N[k] == 'M' and (g := re.match(r'\W*\((\d{1,2})\)\s', t)) and not t.rstrip().endswith(':') and any(re.match(r'\W*\(%d\)\s' % (int(g[1]) + e), P[j]['t']) for e, j in ((1, k + 1), (-1, k - 1)) if 0 <= j < len(P)): N[k] = 'V'      # "(1) NĐ quy định chi tiết …;" rồi "(2) NĐ về …": một dãy, không phải đề mục
        if re.match(r'\W*(?:Đồng\s+)?[Kk]ính\s+gửi|\W*Đồng\s+gửi', t): N[k] = 'G'; continue
        if N[k] == 'G' and re.search(r'Văn\s+phòng\s+Chính\s+phủ', cq) and re.search(r'gửi\s+(?:cho\s+|về\s+)?(?:VPCP|Văn\s+phòng\s+Chính\s+phủ)', t) and not re.search(r'nơi\s+nhận|kính\s+gửi', t, re.I): N[k] = 'V'; continue      # gửi về chính cơ quan ban hành là việc giao, không phải nơi nhận
        if N[k] in 'GD' and re.match(r'\W*(?:Gửi|Báo\s+cáo|Nộp|Trình)\s+[^.;]{2,200}?\s+(?:trước|chậm\s+nhất|muộn\s+nhất|trong)\s+(?:ngày\s+|tháng\s+|quý\s+)?\d', t) and not re.search(r'(?<![\wÀ-ỹ])ký(?![\wÀ-ỹ])', t) and not (N[k] == 'D' and C[k] == 'K' and re.search(r'bản\s+thảo|(?<![\wÀ-ỹ])duyệt|\d\s*(?:h|giờ)(?![\wÀ-ỹ])', t, re.I)): N[k] = 'V'; continue      # "Gửi BCA trước 02/3/2026": việc có hạn, không phải nơi nhận
        if N[k] == 'G' and not dan and not re.search(r'(?<![\wÀ-ỹ])(?:gửi|nhận|kính|điện|thêm|sao|nơi|đồng|chuyển|cho|tới|đến|cc)(?![\wÀ-ỹ])', t, re.I) and re.match(r'\W*(?:Giữ|Bảo\s+đảm|Đảm\s+bảo|Làm|Rà|Soát|Lo|Siết|Kiểm|Tăng|Không|Chú\s+ý|Tập\s+trung|Phối|Báo\s+cáo|Hoàn|Xử|Gỡ|Thực\s+hiện|Triển)(?![\wÀ-ỹ])', t): N[k] = 'V'; continue      # "Giữ chắc QP, AN.": việc phải làm, không phải danh sách nơi nhận
        if loai != 'Thông báo' and N[k] == 'B' and re.match(r'\W*(?:Tất\s+cả|Các\s+(?:bộ|nơi|cơ\s+quan|địa\s+phương)[^.;:]{0,40}?)\s+(?:tiếp\s+tục|phải|cần|vẫn)\s', t): N[k] = 'V'; continue      # "Tất cả tiếp tục làm theo Chỉ thị …"
        if N[k] == 'G':
            if k in F_ and F_[k] and C[k] == 'C' and not dan: N[k] = 'V'
            continue
        if N[k] == 'D' and t.rstrip().endswith(':') and _tieu_de(P, k) and not dan: N[k] = 'M'; continue
        if N[k] == 'D' and C[k] == 'K' and (dan or not (F_.get(k) or (viec and k not in F_))): continue      # hai lần cùng nói là lời dặn; không có dấu hiệu lời dặn thì phần chép là lần hỏi thứ ba
        if N[k] == 'D' and C[k] == 'K': N[k] = nd(t); continue
        if k in F_:
            e = '' if re.fullmatch(_CHI_TEN, F_[k]) else F_[k]; thua = len(re.findall(r'[\wÀ-ỹ]+', t.replace(e, ' '))) if e and e in t else 0; ca = (len(e) > 0.9 * len(t) or bool(_CAU_DAN.search(e))) and not (C[k] == 'L' and thua >= 3 and N[k] in 'BVH'); ma = bool(_co_ma(e) or re.search(r'\d{1,2}/\d{1,2}', e))
            if e == '': N[k] = 'D' if N[k] == 'D' or C[k] in ('K', 'L') or dan else N[k]
            elif _GIAO_SOAN.search(t) and (k < 3 or N[k] == 'D' or C[k] != 'C') and not ma and not re.search(r'chủ\s+trì|phối\s+hợp|(?<![\wÀ-ỹ])giao\s+(?:Bộ|Sở|UBND|B[A-ZĐ])|yêu\s+cầu|trước\s+(?:ngày\s+)?\d', e): N[k] = 'D'      # câu giao soạn, phần còn lại chỉ nhắc chủ đề
            elif N[k] == 'D': N[k] = 'D' if dan and ca else nd(e)
            elif C[k] == 'K' and dan and ca and not viec: N[k] = 'D'
            kem_ = re.search(r'[;,.]\s*((?:có\s+)?(?:gửi\s+)?kèm\s+(?:theo\s+)?(?:cả\s+)?bản\s+(?:sao|chụp)[^.;]{0,40}?)\W*$', t, re.I)      # "…; gửi kèm bản sao bài báo": mô hình lược mất thì ghi lại
            if kem_ and N[k] == 'B' and 'kèm' not in e.lower(): e = e.rstrip(' .;,') + '; ' + kem_[1]
            if N[k] in 'BVH' and not ca: p['goc'] = t; p['t'] = e
            elif N[k] in 'BV' and _GIAO_SOAN.search(t):                              # "CV triển khai kết luận … (TB 229-TB/VPTW …)": bỏ chữ gọi tên bản đang soạn
                m = re.match(r'\W*(?:(?:[Ll]àm|[Ss]oạn|[Vv]iết|[Tt]hảo|[Dd]ự\s+thảo)\s+)?' + _TV + r'\s+(?:gửi\s+[^,;.]+[,;]\s*)?', t)
                if m and len(t) - m.end() > 20: p['goc'] = t; p['t'] = _hoa(t[m.end():])
        elif N[k] == 'D' and not dan and (viec or _so(t) or len(t.split()) > 14): N[k] = nd(t)
    if loai == 'Công văn':                                                           # "Văn bản đến: Công ty A, văn bản số 14/A" rồi "A đề xuất …": điều người gửi xin là bối cảnh, không phải việc giao
        for k in range(1, len(N)):
            g = re.match(r'\W*([^,:;]{2,60}?)\s+(?:đề\s+xuất|đề\s+nghị|kiến\s+nghị|xin|muốn|phản\s+ánh|cho\s+biết|nêu|trình\s+bày)\s', P[k]['t']) if N[k] == 'V' and N[k - 1] == 'B' and any(n == 'V' for n in N[k + 1:]) else None
            if g and not re.match(r'\W*' + _CD, g[1]) and re.search(r'(?<![\wÀ-ỹ])(?:văn\s+bản|VB|công\s+văn|CV|đơn|tờ\s+trình|TTr|báo\s+cáo|BC)(?![\wÀ-ỹ])', P[k - 1]['t'], re.I) and ' ' + _mo(g[1]).split(' ', 1)[-1] + ' ' in ' ' + _mo(P[k - 1]['t']) + ' ': N[k] = 'B'
    if loai == 'Thông báo':                                                          # "TTg gặp IAEA tại Davos." ở cuối đề không phải thông tin về cuộc họp
        for k in range(1, len(N)):
            if N[k] == 'H' and 'V' in N[:k] and not re.search(r'(?<![\wÀ-ỹ])(?:họp|dự|đi\s+cùng|cùng\s+đi|báo\s+cáo|chủ\s+trì|địa\s+điểm|thời\s+gian|thành\s+phần|đại\s+biểu)(?![\wÀ-ỹ])', P[k]['t'], re.I) and not (_GIAO_SOAN.search(P[k]['t']) or _CAU_DAN.search(P[k]['t'])): N[k] = 'V'
    if loai == 'Công điện':                                                          # "PTTg A, thay mặt CP, TTg, gửi lời chia buồn tới gia đình nạn nhân": lời của người ký, đứng trước các việc giao
        for k in range(1, len(N)):
            g = re.match(r'\W*(?:(?:Tiếp\s+theo|Rồi|Sau\s+đó|Tiếp|Có)\s+)?(?:là\s+|đến\s+|tới\s+)?(?:câu\s+|đoạn\s+|phần\s+)?(?:lời\s+)?(?:của\s+)?(?:(?P<ai>' + _CD + r')(?:\s+(?:CP|Chính\s+phủ))?\s*)?[:,]?\s*(?:gửi\s+lời\s+|có\s+lời\s+)?(?P<vb>chia\s+buồn)\s+(?=(?:với|tới|đến|cùng)\s)', P[k]['t'], re.I) if N[k] in 'VB' and all(n != 'V' for n in N[:k]) else None
            if g and not re.search(r'(?<![\wÀ-ỹ])(?:yêu\s+cầu|giao\s+(?:Bộ|UBND|B[A-ZĐ]))', P[k]['t']):      # "Tiếp theo là lời Thủ tướng: chia buồn với …; khen …"
                N[k] = 'B'; ai_ = ('Thủ tướng Chính phủ' if not g['ai'] or not re.match(r'P', g['ai'], re.I) else 'Phó Thủ tướng Chính phủ') if g['ai'] or 'Thủ tướng' in cq else ''; P[k] = {**P[k], 'goc': None, 't': (_hoa(ai_ + ' gửi lời ') if ai_ else 'Gửi lời ') + 'chia buồn ' + re.sub(r'(?<=[;,] )khen(?:\s+ngợi)?(?=\s)', 'biểu dương', P[k]['t'][g.end():])}; continue
            g = re.match(r'\W*(?:(?:Rồi|Sau\s+đó|Tiếp\s+theo)\s+)?(?:là\s+)?(?:câu\s+)?chuyển\s+(?:ý|đoạn|tiếp)\s*[:,]\s*(?=\S)', P[k]['t'], re.I) if N[k] in 'VB' and all(n != 'V' for n in N[:k]) else None
            if g: N[k] = 'B'; P[k] = {**P[k], 'goc': None, 't': _hoa(P[k]['t'][g.end():])}; continue
            if N[k] == 'V' and all(n != 'V' for n in N[:k]) and re.search(r'(?:gửi|bày\s+tỏ|chuyển)\s+lời\s+(?:thăm\s+hỏi|chia\s+buồn)|(?:gửi|có)\s+lời\s+chia|xin\s+chia\s+buồn', P[k]['t'], re.I) and re.match(r'\W*(?:' + _CD + r'|TM\.?|Thay\s+mặt|CP|Chính\s+phủ|Gửi|Có\s+lời|Lời)', P[k]['t']) and not re.search(r'(?<![\wÀ-ỹ])(?:yêu\s+cầu|giao|chỉ\s+đạo)(?![\wÀ-ỹ])|;', P[k]['t']): N[k] = 'B'
    if loai in ('Công điện', 'Công văn'):                                             # "UBND Phú Thọ, Đắk Lắk: dốc sức tìm …" đứng ngay trên "UBND các tỉnh: …", "Bộ GD&ĐT: …": cùng một dãy giao việc
        co_quan_ = r'\W*(?:(?:CT|Chủ\s+tịch|BT|Bộ\s+trưởng)\s+)?(?:UBND|Ủy\s+ban|Bộ\s+[' + HOA + r']|B[A-ZĐ&]{2,8}(?![\wÀ-ỹ])|Sở\s+[' + HOA + r']|Công\s+an\s|Các\s+(?:bộ|tỉnh|địa\s+phương))[^:;.\d]{0,70}:\s+(?=[a-zà-ỹđ])'
        for k in range(len(N) - 2, -1, -1):
            if N[k] == 'B' and N[k + 1] == 'V' and P[k].get('kieu') == P[k + 1].get('kieu') and P[k].get('cap') == P[k + 1].get('cap') and re.match(co_quan_, P[k + 1]['t']) and (g := re.match(co_quan_, P[k]['t'])) and not re.match(r'(?:đã|đang|vừa|có|đề\s+nghị|đề\s+xuất|kiến\s+nghị|xin|báo\s+cáo\s+(?:số|ngày|là|rằng)|góp|cho\s+(?:biết|rằng|ý)|chưa|không\s+có|văn\s+bản|công\s+văn|tờ\s+trình|thống\s+nhất|ủng\s+hộ|tán|nói|bảo|trả\s+lời)(?![\wÀ-ỹ])', P[k]['t'][g.end():], re.I) and not _co_ma(P[k]['t']): N[k] = 'V'
    if not any(n == 'V' for n in N): N = [n if n in 'GH' or (n == 'D' and (C[k] == 'K' or _CAU_DAN.search(P[k]['t']) or _GIAO_SOAN.search(P[k]['t']))) else 'V' for k, n in enumerate(N)]
    giu = _co_ma(' '.join(P[k]['t'] for k in range(len(P)) if N[k] in 'BVH')); _ngay = lambda t: set(re.findall(r'(?<![\d/])\d{1,2}/\d{1,2}/\d{4}', t)); co_ngay = _ngay(' '.join(P[k]['t'] for k in range(len(P)) if N[k] in 'BVH'))
    for k, p in enumerate(P):                                                        # số hiệu chỉ có trong câu bị coi là lời dặn: câu ấy là bối cảnh
        if N[k] == 'D' and not p.get('chac') and (_co_ma(p['t']) - giu or loai != 'Thông báo' and k < 2 and _ngay(p['t']) - co_ngay and not re.search(r'(?<![\wÀ-ỹ])(?:ký|phát|ban\s+hành|hôm\s+nay|gấp|trong\s+ngày|ngày\s+(?:gửi|đi|ra))(?![\wÀ-ỹ])', p['t'], re.I)):
            N[k] = 'B'; m = re.match(r'\W*(?:(?:[Ll]àm|[Ss]oạn|[Vv]iết|[Tt]hảo|[Dd]ự\s+thảo)\s+)?' + _TV + r'\s+(?:gửi\s+[^,;.]+[,;]\s*)?', p['t'])
            if m and len(p['t']) - m.end() > 20: p['goc'] = p['t']; p['t'] = _hoa(re.sub(r'^(?:để\s+)?(?:giao|về|v/v|về\s+việc|đề\s+nghị|yêu\s+cầu)\s+(?=xử|giải|trả|thực|triển|rà|soát|báo|xem)', 'Về việc ', p['t'][m.end():]))
    return P, N


_MUC_BO = re.compile(r'^(?:chung|chuyện\s+chung|phần\s+chung|mở(?:\s+đầu)?|nội\s+dung(?:\s+giao)?|yêu\s+cầu|(?:các\s+|những\s+)?việc(?:\s+(?:xếp\s+theo\s+hạn|phải\s+làm|cần\s+làm|cần\s+giao|giao|được\s+giao))?|(?:phân|giao|chia)\s+việc|đánh\s+giá|kết\s+luận|ý\s+kiến(?:\s+chỉ\s+đạo)?|chia\s+ra|cụ\s+thể|sắp\s+tới|đã\s+qua|còn\s+lại|khác)\s*:?$', re.I)
_THU_TU = re.compile(r'^(?:À\s*,?\s+)?(?:(?:(?:Yêu\s+cầu|Việc|Ý|Nội\s+dung)\s+thứ\s+(?:nhất|hai|ba|tư|năm|sáu|bảy)(?=\s+là|\s*,)|Thứ\s+(?:nhất|hai|ba|tư|năm|sáu|bảy)|(?:Một|Hai|Ba|Bốn|Năm|Sáu|Bảy|Tám|Chín)(?=\s+là|\s*,)|(?:Việc|Yêu\s+cầu|Ý)\s+thứ\s+(?:nhất|hai|ba|tư|năm|sáu|bảy)(?=\s*:)|(?:Đầu\s+tiên|Trước\s+hết|Cuối\s+cùng|Còn\s+nữa|Ngoài\s+ra|Rồi|Vậy\s+thôi))\s*[,:]?\s+(?:(?:là|thì)\s+)?)', re.I)
_hoa = lambda s: s[:1].upper() + s[1:]


_HO = set('Nguyễn Trần Lê Phạm Hoàng Huỳnh Phan Vũ Võ Đặng Bùi Đỗ Hồ Ngô Dương Lý Cao Mai Đinh Trịnh Đào Hà Tô Lương Tạ Phùng Lâm Đoàn Kiều Thái Châu Chu Quách Vương Giàng Trương Triệu Tống Từ La Lại Lưu Mạc Nghiêm Ninh Ông Quang Tăng Thạch Tôn Trang Viên Văn Vi Đậu Đàm Điêu Đồng Khuất Khổng Doãn Diệp Cù Bạch Bế Âu An Hứa Khúc Kim Lò Lù Lường Ma Mã Nông Hầu Sùng Thào Tẩn Vàng Vừ Hầu Y Rơ Siu Ksor'.split())
def ten_ky(ky, y, cq, loai, danh_ba=None):
    """"Đ/c Nguyễn Sỹ Hiệp ký", "a Sỹ Hiệp", "anh Lục" → (chức, họ tên, ghi chú). Chỉ có tên gọi thì tìm họ tên đủ trong chính bản ghi, rồi trong danh bạ; tìm bằng danh bạ thì phải báo."""
    ky = re.sub(r'[\s,;(]+(?:ký\s+)?thay\s+(?:mặt\s+)?(?:Bộ\s+trưởng|BT|Chủ\s+nhiệm|CN|Chủ\s+tịch|Giám\s+đốc|Thủ\s+tướng).*$', '', _gon(ky))
    m = re.match(r'(.{3,}?)[\s,;(]+(?:sẽ\s+|để\s+)?ký(?![\wÀ-ỹ])', _gon(ky), re.I); ky = m[1] if m else ky
    ky = _gon(re.sub(r'\b(?:ký(?:\s+thay)?(?:\s+\S+)?|trình|để|xong|gửi|nhé|em)\b', ' ', ky, flags=re.I)).strip(' .,;:()')
    if not ky: return '', '', ''
    c = re.search(r'(?:Phó\s+(?:Thủ\s+tướng(?:\s+Thường\s+trực)?|Chủ\s+nhiệm|Chủ\s+tịch(?:\s+Thường\s+trực)?|Giám\s+đốc|Cục\s+trưởng|Chánh\s+Văn\s+phòng)|Bộ\s+trưởng(?:,\s*Chủ\s+nhiệm)?|Chủ\s+nhiệm|Chủ\s+tịch|Giám\s+đốc|Cục\s+trưởng|Chánh\s+Văn\s+phòng|Thủ\s+tướng|PTTg(?:\s+(?:TT|Thường\s+trực))?|TTg|PCN|BT\s?[-,]\s?CN|BTCN|BT|PCT|CT|PGĐ|GĐ|PCVP|CVP|Lãnh\s+đạo\s+Chính\s+phủ|LĐCP)', ky); chuc = c[0] if c else ''
    ten = _gon((ky[:c.start()] + ' ' + ky[c.end():]) if c else ky); ten = _gon(re.sub(r'(?<![\wÀ-ỹ])(?:đ/c|đồng\s+chí|anh|chị|a|c|ông|bà|các)(?![\wÀ-ỹ])', ' ', ten, flags=re.I)).strip(' .,;:()'); ten = ' '.join(re.findall(r'[' + HOA + r'][a-zà-ỹđ]*', ten)); ghi = ''
    if ten and len(ten.split()) < 3:
        D = {_gon(x) for x in re.findall(r'(?:[' + HOA + r'][a-zà-ỹđ]+\s+){1,3}' + re.escape(ten) + r'(?![\wÀ-ỹ])', y)}; D = {x for x in D if not re.match(r'(?:Bộ|Phó|Chủ|Thủ|Trình|Đồng|Anh|Chị|Cục|Vụ)\s', x)}
        if len(D) == 1: ten = D.pop()
        else:
            K = [x for x in (danh_ba or {}).get(cq, []) if x.endswith(' ' + ten)]
            if len(K) == 1: ghi = f'yêu cầu chỉ ghi “{ten}”, máy điền {K[0]} theo danh bạ, kiểm lại'; ten = K[0]
            elif len(ten.split()) < 2 or len(ten.split()) == 2 and ten.split()[0] not in _HO: ghi = f'yêu cầu chỉ ghi “{ten}”, điền họ tên đủ'; ten = ''
    if not chuc and re.search(r'Văn\s+phòng\s+Chính\s+phủ', cq): chuc = 'PCN'
    if re.fullmatch(r'BT\s?[-,]\s?CN|Bộ\s+trưởng,\s*Chủ\s+nhiệm', chuc): chuc = 'BTCN'
    if chuc in ('BT', 'Bộ trưởng', 'Chủ nhiệm') and re.search(r'Văn\s+phòng\s+Chính\s+phủ', cq): chuc = 'BTCN'
    return chuc, ten, ghi


def ten_day(x, y):
    """"PTTg Hà" mà bản ghi có đúng một "PTTg Trần Hồng Hà" thì dùng họ tên đủ."""
    m = re.match(r'^(' + _CD + r'(?:\s+(?:TT|Thường\s+trực))?(?:\s+(?:CP|Chính\s+phủ))?)\s+([' + HOA + r'][a-zà-ỹđ]+(?:\s+[' + HOA + r'][a-zà-ỹđ]+)?)$', _gon(x))
    if not m: return x
    D = {_gon(k) for k in re.findall(_CD + r'(?:\s+(?:TT|Thường\s+trực))?(?:\s+(?:CP|Chính\s+phủ))?\s+((?:[' + HOA + r'][a-zà-ỹđ]+\s+){1,3}' + re.escape(m[2]) + r')(?![\wÀ-ỹ])', y)}
    return m[1] + ' ' + D.pop() if len(D) == 1 else m[1] if len(m[2].split()) == 1 else x


_BO_HOP = set('họp cuộc hội nghị thông báo tb kl kết luận chủ trì dự có tại ở ngày sáng chiều tối của các và với cùng thành phần tham do là về v/v việc trụ sở mời đi làm chuyến buổi phó thủ tướng thường trực chính phủ đã pttg ttg cp trực tuyến'.split())
_DU = re.compile(r'^(?:(?:Tham\s+)?[Dd]ự(?:\s+(?:họp|thì))?(?:\s+(?:có|gồm|ở\s+[^:]{2,20}))?|Mời|Có\s+mặt|Cùng\s+(?:dự|đi)(?:\s+có)?|Thành\s+phần(?:\s+dự)?|TP|Có)\s*[:\s]\s*')
_TB_KL = re.compile(r'^\W*(?:(?:Đây\s+là\s+)?(?:Ra\s+|cái\s+)?(?:Thông\s+báo|TB)\s+(?:ý\s+kiến\s+)?(?:kết\s+luận|KL)|(?:PTTg|TTg|Phó\s+Thủ\s+tướng|Thủ\s+tướng)[^.;:]{0,60}?\s+(?:đã\s+)?chủ\s+trì|Chủ\s+trì\s*:|Chủ\s+đề\s*:)', re.I)
def hop_thieu(P, N, F, trich_yeu):
    """Thông tin họp nằm trong mẩu H mà các ô chép ra chưa có, không để rơi. → (phần nối vào dòng Dự, các mẩu để nguyên)"""
    co = set(_chu(' '.join([F.get('NGAY') or '', F.get('NOI') or '', F.get('DU') or '', F.get('YKIEN') or '', trich_yeu or ''])).split()) | _BO_HOP; du, ra = [], []
    for p, n in zip(P, N):
        t = _gon(p['t'])
        if n != 'H' or p.get('bao_') or _TB_KL.match(t) or re.fullmatch(r'\W*[^,;:.]{2,50}?\s+(?:đã\s+)?báo\s+cáo[^,;:.]{0,12}[.]?', t) or (_GIAO_SOAN.search(t) and F.get('NGAY')) or len([w for w in _chu(t).split() if w not in co and not (w.isdigit() and len(w) < 2)]) < (2 if len(t.split()) < 8 else 4): continue
        if _DU.match(t) and not re.match(r'Dự\s+(?:báo|kiến|án|thảo|toán|phòng)', t): du.append(_DU.sub('', t).strip(' .;,'))
        elif re.match(r'[^.;:]{3,30}:\s+\S', t) and not re.match(r'\W*(?:Trước|Sau|Bên\s+lề)\s', t): du.append(t.strip(' .;,'))
        else: ra.append(t)
    return du, ra


_CQ_TAT = r'(?:(?:các\s+)?[Bb]ộ(?:\s+(?:liên\s+quan|[A-ZĐ&]{2,8}|[' + HOA + r'][a-zà-ỹđ]+))?|B?[A-ZĐ&]{2,8}|UBND(?:\s+[^+>,;:]{2,30})?|(?:[Tt]ỉnh|Sở|Cục|TP)\s+[^+>,;:]{2,30}|các\s+(?:bộ|sở|tỉnh|cơ\s+quan))'
def bo_mui_ten(t):
    """Ghi nhanh bằng ký hiệu: "KHĐT + các bộ --> tiếp thu" → "KHĐT và các bộ: tiếp thu"; "ko khớp --> tỉnh chịu trách nhiệm" → "nếu ko khớp thì tỉnh …"; mũi tên khác thành dấu phẩy."""
    t = re.sub(r'\s*(?:-{1,2}>|=>|→|⇒)\s*', ' → ', t)
    t = re.sub(r'^(' + _CQ_TAT + r'(?:\s*[+,&]\s*' + _CQ_TAT + r')*)\s+→\s+', lambda m: re.sub(r'\s*\+\s*', ', ', m[1]) + ': ', t)
    t = re.sub(r'^(?:[Nn]ếu\s+)?((?:[Kk]o|[Kk]hông|[Cc]hưa|[Vv]ướng|[Vv]ượt|[Qq]uá|[Cc]ó\s+(?:phát|vướng|sai|khó)|[Cc]ần)\s[^→.;]{2,60}?)\s+→\s+', lambda m: 'Nếu ' + m[1][0].lower() + m[1][1:] + ' thì ', t); t = re.sub(r'^([^→]{1,200}:)\s*→\s*', r'\1 ', t).replace(' → ', ', ')
    return re.sub(r'(?<=[\wÀ-ỹ)])\s+\+\s+(?=[\wÀ-ỹ(])', ' và ', t) if t.count(' + ') == 1 else re.sub(r'(?<=[\wÀ-ỹ)])\s+\+\s+(?=[\wÀ-ỹ(])', ', ', t)


def _bo_dau(t):
    import chuan_yeu_cau as C
    return re.sub(r'^(' + '|'.join(sorted(map(re.escape, C.BO), key=len, reverse=True)) + r')(?=\s)', r'Bộ \1', t)


_TINH = r'(?:HCM|Hồ\s+Chí\s+Minh|[' + HOA + r'][a-zà-ỹđ]+(?:\s*-\s*|\s+)[' + HOA + r'][a-zà-ỹđ]+(?:\s+[' + HOA + r'][a-zà-ỹđ]+)?|Huế)'
def du_dia_danh(L, y):
    """“UBND TP” khi cả đề chỉ nói một thành phố: ghi đủ tên. “Thành ủy, HĐND, UBND TP Cần Thơ”: ba nơi cùng một địa danh."""
    G = []
    for x in map(_gon, L):                                                           # mô hình tách "Bộ trưởng YT, QP, CA" thành ba nơi: ghép lại đúng như đề
        if G and re.match(r'(?:Bộ\s+trưởng|BT)\s', G[-1]) and len(x.split()) <= 6 and not re.match(r'(?:Chủ\s+tịch|CT\s+(?:UB|HĐ|Hội|nước)|BT\s|Bộ\s+trưởng|Thống\s+đốc|Tổng\s|Giám\s+đốc|Thủ\s+trưởng|UB[A-ZĐ]|HĐND)', x) and (G[-1] + ', ' + x).lower() in _gon(y).lower(): G[-1] += ', ' + x
        else: G.append(x)
    L = G
    L = [re.sub(r'^(?:Bộ\s+trưởng|BT)\s*:?\s+(?=(?!Bộ|các)[^;]*?,)(?=[A-ZĐ&]{2,8}\s*,(?!\s*(?:BT|CT\s+(?:UB|HĐ|Hội|nước)|UB[A-ZĐ]*|HĐND|VPCP|TTg|PTTg|NHNN|TTCP|Bộ|Chủ|Ủy|Tổng|Tập|Thống|Giám|Thủ|các|Các)(?![a-zà-ỹ]))|[^,;]{3,40},\s*(?!(?:BT|CT|UBND|HĐND|VPCP|TTg|PTTg|NHNN|TTCP|Bộ|Chủ|Ủy)\s)(?:[A-ZĐ&]{2,8}(?![\wÀ-ỹ])|[' + HOA + r'][a-zà-ỹđ]+\s))', 'Bộ trưởng các Bộ ', _gon(x)) if x else x for x in L]      # "Bộ trưởng TC, CT, KHCN"
    ra = [z for x in L for z in (re.split(r'\s*,\s*|\s+và\s+', x) if re.match(r'(?:Thành\s+ủy|Tỉnh\s+ủy|HĐND|UBND)\s*(?:,|và\s)', _gon(x)) else [x])]; cap = {'tp': r'(?:TP|Tp|tp|[Tt]hành\s+phố)', 'tinh': r'(?:[Tt]ỉnh|T\.)'}
    for k, x in enumerate(ra):
        m = re.fullmatch(r'((?:Chủ\s+tịch\s+|CT\s+)?(?:UBND|Ủy\s+ban\s+nhân\s+dân|HĐND|Hội\s+đồng\s+nhân\s+dân)\s+)(TP|Tp|tp|[Tt]hành\s+phố|[Tt]ỉnh)\.?', _gon(x))
        if m:
            c = 'tinh' if m[2].lower() == 'tỉnh' else 'tp'; D = {re.sub(r'\s+', ' ', 'Hồ Chí Minh' if d == 'HCM' else d) for d in re.findall(cap[c] + r'\s*\.?\s*(' + _TINH + r')(?![\wÀ-ỹ])', y)}
            if len(D) == 1: ra[k] = m[1] + m[2] + ' ' + D.pop()
    for k, x in enumerate(ra):
        if not re.fullmatch(r'Thành\s+ủy|Tỉnh\s+ủy|HĐND|UBND|Hội\s+đồng\s+nhân\s+dân|Ủy\s+ban\s+nhân\s+dân', _gon(x)): continue
        g = next((re.search(r'(?:UBND|Ủy\s+ban\s+nhân\s+dân|HĐND)\s+((?:TP|tỉnh|thành\s+phố)\.?\s+.+)$', z, re.I) for z in ra[k + 1:k + 4]), None) if k + 1 < len(ra) else None
        g = g or next((m for z in ra[k + 1:k + 4] if (m := re.search(r'(?:UBND|Ủy\s+ban\s+nhân\s+dân|HĐND)\s+((?:TP|tỉnh|thành\s+phố)\.?\s+.+)$', z, re.I))), None)
        if g and _co_that(x + ', ' + ra[k + 1], y): ra[k] = _gon(x) + ' ' + (re.sub(r'^(?:TP|tỉnh|thành\s+phố)\.?\s+', '', g[1], flags=re.I) if 'ủy' in x and 'Ủy ban' not in x else g[1])
    return ra


def du_ten(t, y):
    """“trình PTTg Hà” mà cả đề chỉ có một PTTg tên Hà: ghi đủ họ tên."""
    def f(m):
        D = {_gon(k) for k in re.findall(r'(?:PTTg|Phó\s+TTg|Phó\s+Thủ\s+tướng)(?:\s+(?:TT|Thường\s+trực))?(?:\s+(?:CP|Chính\s+phủ))?\s+((?:[' + HOA + r'][a-zà-ỹđ]+\s+){1,3}' + re.escape(m[2]) + r')(?![\wÀ-ỹ])', y)}
        return m[1] + ' ' + (D.pop() if len(D) == 1 else m[2])
    return re.sub(r'((?:PTTg|Phó\s+TTg|Phó\s+Thủ\s+tướng)(?:\s+(?:CP|Chính\s+phủ))?)\s+(?!Chính|Thường|Trực)([' + HOA + r'][a-zà-ỹđ]+)(?!\s+[' + HOA + r'])(?![\wÀ-ỹ])', f, t)


def noi_nhan_du(L):
    """Từng nơi nhận thành một tên đọc được: "TC", "Tư pháp" đứng một mình là bộ; "tỉnh" là UBND các tỉnh; mã vụ đi liền sau "các Vụ" thì gộp."""
    import chuan_yeu_cau as CY
    ra = []; bo = sum(bool(re.match(r'(?:[Cc]ác\s+)?[Bb]ộ\s|B[A-ZĐ&]{2,}', _gon(x))) or _gon(x) in CY.BO or _gon(x) in CY.BO.values() for x in L)
    L = [z for x in L for z in re.split(r'\x00', re.sub(r'^((?:Bộ|UBND|Ủy|Sở|B[A-ZĐ])[^;]{2,60}?)(?:,|\s+và)\s+(?:các\s+)?(?:cơ\s+quan|đơn\s+vị)(?:,\s*(?:đơn\s+vị|địa\s+phương))?\s+(?:có\s+)?liên\s+quan$', '\\1\x00các cơ quan liên quan', _gon(x)))]      # "Bộ Tư pháp và cơ quan liên quan" là hai nơi nhận
    for x in map(_gon, L):
        if ra and re.fullmatch(r'Vụ\s+[A-ZĐ]{2,6}', x) and re.fullmatch(r'(?:Vụ|các\s+Vụ)\s+[A-ZĐ]{2,6}(?:,\s*[A-ZĐ]{2,6})*', ra[-1]): ra[-1] = 'các Vụ ' + ra[-1].split('ụ ', 1)[1] + ', ' + x[3:]; continue
        if ra and re.match(r'(?:[Cc]ác\s+)?[Vv]ụ(?=[\s:])', ra[-1]) and re.fullmatch(r'[A-ZĐ][A-ZĐ.]{0,5}|Cổng\s.*', x): ra[-1] += ', ' + x; continue
        if (x in CY.BO or x in CY.BO.values()) and (x != 'TP' or bo >= 2): x = 'Bộ ' + (CY.BO.get(x) or x)
        elif x.isupper() and x.title() in _tinh_that(): x = 'UBND tỉnh ' + x.title()
        elif re.fullmatch(r'(?:UBND|Ủy\s+ban\s+nhân\s+dân)\s+(.+)', x) and x.split(' ', 1)[1] in _tinh_that(): import dung_than as DT; x = 'UBND ' + ('thành phố ' if x.split(' ', 1)[1] in DT._TPTW else 'tỉnh ') + x.split(' ', 1)[1]
        elif x == 'tỉnh': x = 'UBND các tỉnh, thành phố'
        elif x == 'địa phương': x = 'các địa phương'
        ra.append(x)
    import dung_than as DT; r2 = []                                                  # "UBND Cần Thơ, An Giang, Hậu Giang": mọi tên đều là UBND
    for x in ra:
        g = re.fullmatch(r'((?:Chủ\s+tịch\s+|CT\s+)?)(?:UBND|Ủy\s+ban\s+nhân\s+dân)\s+(?:các\s+)?(?:(?:tỉnh|thành\s+phố|TP\.?)(?:,\s*(?:thành\s+phố|TP))?\s*:?\s+)?(\S.*)', _gon(x)); T = [z.strip() for z in re.split(r',|\s+và\s+', g[2])] if g else []; T = [re.sub(r'^(?:tỉnh|thành\s+phố|TP\.?)\s+', '', z) for z in T]
        if g and T and all(z in _tinh_that() for z in T): r2.append([g[1], T, x]); continue
        if r2 and isinstance(r2[-1], str) and re.fullmatch(r'(?:UBND|HĐND|(?:Ủy\s+ban|Hội\s+đồng)\s+nhân\s+dân)\s+(?:các\s+)?(?:tỉnh|huyện|thị\s+xã)(?:,\s*thị\s+xã)?', _gon(r2[-1])) and re.fullmatch(r'(?:TP|TX|[Tt]hành\s+phố|[Tt]hị\s+xã)', _gon(x)): r2[-1] = re.sub(r'^(UBND|HĐND|(?:Ủy\s+ban|Hội\s+đồng)\s+nhân\s+dân)\s+(?!các)', r'\1 các ', _gon(r2[-1])) + ', ' + {'TP': 'thành phố', 'TX': 'thị xã'}.get(_gon(x), _gon(x).lower()); continue      # "UBND huyện, TP"
        if r2 and isinstance(r2[-1], list) and _gon(x) in _tinh_that(): r2[-1][1].append(_gon(x)); continue
        r2.append(x)
    ra = [x if isinstance(x, str) else x[2] if len(x[1]) == 1 else x[0] + 'UBND các ' + ('tỉnh, thành phố' if any(z in DT._TPTW for z in x[1]) and any(z not in DT._TPTW for z in x[1]) else 'thành phố' if x[1][0] in DT._TPTW else 'tỉnh') + ': ' + ', '.join(dict.fromkeys(x[1])) for x in r2]
    for i in range(len(ra) - 2, -1, -1):                                             # "Thành ủy, HĐND, UBND TP Cần Thơ": cả ba của Cần Thơ
        q = re.fullmatch(r'(Thành\s+ủy|Tỉnh\s+ủy|HĐND|Hội\s+đồng\s+nhân\s+dân)', _gon(ra[i])); d = re.fullmatch(r'(?:UBND|HĐND|Ủy\s+ban\s+nhân\s+dân|Hội\s+đồng\s+nhân\s+dân)\s+((?:tỉnh|thành\s+phố|TP\.?)\s+)(\S.*)', _gon(ra[i + 1])) or re.fullmatch(r'()(?:Thành\s+ủy|Tỉnh\s+ủy)\s+(\S.*)', _gon(ra[i + 1]))
        if q and d and (d[1] or 'ủy' in q[1]): ra[i] += ' ' + (d[2] if 'ủy' in q[1] else d[1] + d[2])
    return ra


def du_bo_gui(G, dan):
    """"gửi BT các bộ CA, XD, TC, TP và CT UBND …": mô hình chép thiếu một bộ trong dãy (hay nhầm TP là thành phố) thì thêm vào. dan: các câu nói việc soạn, gửi."""
    ten = lambda z: CY_.BO.get(re.sub(r'^B(?=[A-ZĐ])', '', z)) or CY_.BO.get(z) or z
    import chuan_yeu_cau as CY_
    co = lambda b: any(re.search(r'(?<![\wÀ-ỹ])' + re.escape(b.lower()) + r'(?![\wÀ-ỹ])', _mo(q)) or b in {ten(z.strip()) for z in re.split(r'\s*[,:]\s*|\s+và\s+|(?:Bộ\s+trưởng|BT)\s+|(?:[Cc]ác\s+)?[Bb]ộ\s+', q)} for q in G); G = list(G)
    for m in re.finditer(r'(?<![\wÀ-ỹ])(?:gửi|điện|tới|cho)\s+(?:cho\s+|tới\s+)?((?:BT|Bộ\s+trưởng|[Cc]ác|[Bb]ộ|\s)*)((?:(?:' + CY_._B + r')\s*(?:,|\s+và|\s+với)\s*){2,}(?:' + CY_._B + r'))(?!\s+(?:[' + HOA + r'][a-zà-ỹđ]|UBND|HĐND)|[\wÀ-ỹ&])', dan):
        X = [ten(z) for z in re.split(r'\s*,\s*|\s+(?:và|với)\s+', m[2])]; thieu = [b for b in X if not co(b)]
        if thieu and len(thieu) * 2 < len(X):
            G = [q for q in G if not ('Tư pháp' in thieu and re.fullmatch(r'(?:TP|Thành\s+phố)(?:\s+[' + HOA + r'][a-zà-ỹđ]+)*', _gon(q)) and _gon(q) not in dan)]
            k = max((i for i, q in enumerate(G) if any(re.search(r'(?<![\wÀ-ỹ])' + re.escape(b.lower()) + r'(?![\wÀ-ỹ])', _mo(q)) for b in X if b not in thieu)), default=len(G) - 1); nhom = bool(G) and re.match(r'(?:(?:BT|Bộ\s+trưởng)\s+)?[Cc]ác\s+[Bb]ộ[\s:]', _gon(G[k])); G[k:k + 1] = [_gon(G[k]) + ', ' + ', '.join(thieu)] if nhom else G[k:k + 1] + ['Bộ ' + b for b in thieu]
    return G


def tach_gui(L, y):
    """"sáu bộ QP; CA; …" → "Bộ QP"; "Ủy ban Quốc gia và Ban Chỉ đạo nói trên" → hai nơi, ghi đủ tên đã có trong đề."""
    ra = []
    for x in map(_gon, L or []):
        x = re.sub(r'^(?:hai|ba|bốn|năm|sáu|bảy|tám|chín|\d{1,2})\s+[Bb]ộ\s*:?\s+(?=[' + HOA + r'])', 'Bộ ', x)
        g = re.fullmatch(r'((?:Ủy\s+ban|UBQG|Ban\s+Chỉ\s+đạo|BCĐ|Hội\s+đồng)[^,;]{0,60}?)\s+(?:và|,)\s+((?:Ủy\s+ban|UBQG|Ban\s+Chỉ\s+đạo|BCĐ|Hội\s+đồng)[^,;]{0,60}?)(\s+(?:nói|nêu|kể)\s+trên)?', x); X = [g[1], g[2]] if g else [re.sub(r'\s+(?:nói|nêu|kể)\s+trên$', '', x)]
        for z in X:
            k = {'ủy ban quốc gia': r'(?:UBQG|Ủy\s+ban\s+[Qq]uốc\s+gia)', 'ubqg': r'(?:UBQG|Ủy\s+ban\s+[Qq]uốc\s+gia)', 'ban chỉ đạo': r'(?:BCĐ|Ban\s+[Cc]hỉ\s+đạo)', 'bcđ': r'(?:BCĐ|Ban\s+[Cc]hỉ\s+đạo)'}.get(z.lower())
            if k:
                D = {_gon(m[0]) for m in re.finditer(r'(?<![\wÀ-ỹ])' + k + r'\s+(?!nói|nêu|kể|trên|và|này|họp|có|đã)[^:;.\n]{5,90}?(?=,\s*(?:Bộ|UBND|B[A-ZĐ]|các)|\s+(?:chỉ\s+đạo|trực|chủ\s+trì|phối\s+hợp|tổ\s+chức|theo\s+dõi|đôn\s+đốc|có|cùng|và\s+Ban)(?![\wÀ-ỹ])|[:;.\n]|$)', y)}
                if len(D) == 1: z = D.pop()
            ra.append(z)
    return ra


def bo_noi_tren(x, t, gui=()):
    """“5 Bộ nói trên”: đúng 5 bộ có tên trong phần bối cảnh thì ghi tên, không đủ thì để nguyên."""
    import chuan_yeu_cau as CY
    SO = ('hai', 'ba', 'bốn', 'năm', 'sáu', 'bảy', 'tám')
    if re.fullmatch(r'(?:(?:\d|hai|ba|bốn|năm|sáu|bảy|tám|các)\s+)?[Bb]ộ\s+(?:đã\s+|có\s+)?(?:góp|cho|có|tham\s+gia)?\s*ý(?:\s+kiến)?', _gon(x)):      # "bốn Bộ đã góp ý", mà đề có "Bốn Bộ cũng đã góp ý: Ngoại giao (…), Tư pháp (…)"
        h = re.search(r'(?<![\wÀ-ỹ])(\d|hai|ba|bốn|năm|sáu|bảy|tám)\s+[Bb]ộ\s[^:.;]{0,30}?ý(?:\s+kiến)?[^:.;]{0,12}:\s*([^\n]+)', t, re.I); L = list(dict.fromkeys(re.findall(CY._TB, re.sub(r'\([^)]*\)', '', h[2])))) if h else []
        if h and len(L) == (int(h[1]) if h[1].isdigit() else SO.index(h[1].lower()) + 2): return ['Bộ ' + z for z in L]
    g = re.fullmatch(r'(?:các\s+)?(\d{1,2}|hai|ba|bốn|năm|sáu|bảy|tám)\s+[Bb]ộ(?:,?\s+(?:cơ\s+quan|ngành))?(?:(?:\s+(?:nói|kể|nêu|ở))?\s*(?:trên|này|ấy|đó)|\s+(?:đã\s+)?(?:góp|cho|có|tham\s+gia)\s+ý(?:\s+kiến)?(?:\s+(?:trên|ở\s+trên))?)', _gon(x))
    if not g: return [x]
    n = int(g[1]) if g[1].isdigit() else SO.index(g[1].lower()) + 2
    L = list(dict.fromkeys('Bộ ' + (CY.BO.get(m[1]) or m[1]) for m in re.finditer(r'(?<![\wÀ-ỹ])(?:Bộ\s+|B(?=[A-ZĐ]))(' + CY._B + '|' + CY._TB + r')(?![\wÀ-ỹ&])', t))); L2 = [z for z in L if not any(_co_that(z, q) for q in gui)]; return L if len(L) == n else L2 if len(L2) == n else [x]


def nhan_ngoac(P, N, T, F):
    """Đề ghi nhãn trong ngoặc vuông: "[Tỉnh – a] Chịu trách nhiệm…", "[Tỉnh – b] …" → tiêu đề "Chủ tịch UBND các tỉnh:" và các ý con; "[Bộ Y tế] …" → "Bộ Y tế: …"; "[Vì sao]", "[Đầu mối]" chỉ là nhãn, bỏ. Không để mất cơ quan phải làm."""
    if sum(bool(re.match(r'\W{0,3}\[(?!(?:HỌ|MÃ|SỐ|ĐỊA|BIỂN|NGƯỜI|TÊN)\s)[^\]\d][^\]]{1,40}\]\s*\S', t)) for t in T) < 2:
        return P, N, [re.sub(r'\s*[–-]\s*:?$', ':', t) if n == 'M' else t for n, t in zip(N, T)]
    P2, N2, T2, cu = [], [], [], None; tinh = next((x for x in F.get('GUI') or [] if re.search(r'(?:UBND|Ủy\s+ban\s+nhân\s+dân)\s+(?:các\s+)?tỉnh', x)), 'Các tỉnh')
    for p, n, t in zip(P, N, T):
        g = re.match(r'\W{0,3}\[(?!(?:HỌ|MÃ|SỐ|ĐỊA|BIỂN|NGƯỜI|TÊN)\s)([^\]]{2,40})\]\s*(?=\S)', t)
        if not g or n in 'DGH':
            if n in 'DGH' or p['dong'] != (P2[-1]['dong'] if P2 else None): cu = None if not g else cu
            P2.append(p); N2.append(n); T2.append(t); continue
        x = re.sub(r'(?:\s*[–\-,.:]\s*|\s+)(?:việc\s+|ý\s+)?(?:[a-zđ]|\d{1,2})$', '', g[1]).strip(); con = x != g[1].strip(); t = t[g.end():]; ten = tinh if re.fullmatch(r'(?:[Cc]ác\s+)?[Tt]ỉnh', x) else x
        cq = bool(re.match(r'(?:(?:[Cc]ác\s+)?[Bb]ộ\s|Sở\s|Cục\s|UBND|Ủy\s|Ngân\s+hàng|NHNN|Thanh\s+tra|Tập\s+đoàn|Công\s+an|Văn\s+phòng|VPCP|B[A-ZĐ&]{1,7}$|(?:[Cc]ác\s+)?[Tt]ỉnh$|(?:[Cc]ác\s+)?[Đđ]ịa\s+phương|Xã$|Huyện$)', x))
        if con and n == 'V':
            if x != cu: P2.append({**p, 't': ten + ':', 'cap': p['cap'], 'kieu': 'A'}); N2.append('M'); T2.append(ten + ':')
            cu = x; P2.append({**p, 'cap': p['cap'] + 1}); N2.append(n); T2.append(_hoa(t)); continue
        cu = None; P2.append({**p, 'kieu': 'A'}); N2.append(n)
        T2.append(ten + ': ' + t[:1].lower() + t[1:] if cq and not re.match(re.escape(x), t) else ('Căn cứ ' if n == 'B' and re.match(r'(?:Dựa\s+vào|Căn\s+cứ|Theo)$', x) and not re.match(r'(?:Căn|Theo)', t) else '') + _hoa(t))
    return P2, N2, T2


_SO_CHU = {'nhất': 1, 'một': 1, 'hai': 2, 'ba': 3, 'tư': 4, 'bốn': 4, 'năm': 5, 'sáu': 6, 'bảy': 7, 'tám': 8}
_AI = re.compile(r'^(?:Ai\s+làm|Người\s+làm|Đầu\s+mối|Nơi\s+chủ\s+trì|Đơn\s+vị\s+(?:chủ\s+trì|thực\s+hiện)|Cơ\s+quan\s+(?:chủ\s+trì|thực\s+hiện)|Chủ\s+trì)\s*:\s*(?=\S)', re.I)
_CUNG = re.compile(r'^(?:Làm\s+cùng|Cùng\s+làm|Phối\s+hợp(?:\s+cùng)?|(?:Đơn\s+vị|Cơ\s+quan|Nơi)\s+phối\s+hợp)\s*:\s*(?=\S)', re.I)
def _chu_hoa(t):
    """"CHỦ TỊCH UBND TỈNH KON TUM" → "Chủ tịch UBND tỉnh Kon Tum": đề mục viết hoa cả dòng."""
    import chuan_yeu_cau as CY
    if not re.search(r'[' + HOA + r']{3,}\s+[' + HOA + r']{2,}', t): return t
    for x in sorted([v for v in CY.BO.values()] + list(_tinh_that()), key=len, reverse=True): t = t.replace(x.upper(), x)
    for a, b in (('CHỦ TỊCH', 'Chủ tịch'), ('ỦY BAN NHÂN DÂN', 'Ủy ban nhân dân'), ('THÀNH PHỐ', 'thành phố'), ('TỈNH', 'tỉnh'), ('BỘ TRƯỞNG', 'Bộ trưởng'), ('CÁC BỘ', 'Các Bộ'), ('BỘ', 'Bộ'), ('CÁC', 'các'), ('CƠ QUAN', 'cơ quan'), ('ĐỊA PHƯƠNG', 'địa phương'), ('NGÂN HÀNG NHÀ NƯỚC', 'Ngân hàng Nhà nước'), ('VĂN PHÒNG CHÍNH PHỦ', 'Văn phòng Chính phủ'), ('THANH TRA CHÍNH PHỦ', 'Thanh tra Chính phủ'), ('TẬP ĐOÀN', 'Tập đoàn'), ('TỔNG CÔNG TY', 'Tổng công ty'), ('VÀ', 'và'), ('LIÊN QUAN', 'liên quan')): t = re.sub(r'(?<![' + HOA + r'])' + a + r'(?![' + HOA + r'])', b, t)
    return _hoa(t)


import chuan_yeu_cau as _CY; CY_B = r'(?:' + _CY._B + r')(?=[\s,:–])'
def nhan_dong(P, N, T, F, loai, y, trich_yeu):
    """Đề ghi mỗi dòng một nhãn ("Ai làm: … / Làm cùng: … / Làm trước: …", "Tỉnh, việc 1: …", "Kiến nghị 2, kho tang vật: …", "Hạn việc thứ hai: …"): nhãn là cách ghi của người soạn, đưa thông tin về đúng câu rồi bỏ nhãn."""
    P, N, T = [dict(p) for p in P], list(N), [_chu_hoa(t) if n == 'M' else t for n, t in zip(N, T)]
    if loai == 'Công văn':                                                           # "Thành viên CP đã cho ý kiến, …; BT GTVT tiếp thu, hoàn thiện Báo cáo": vế sau là việc giao
        for k in range(len(P) - 1, -1, -1):
            g = re.match(r'([^;]{10,}?(?<![\wÀ-ỹ])đã\s[^;]*);\s+((?:(?:BT|Bộ\s+trưởng|CT|Chủ\s+tịch)\s+)?(?:Bộ\s|B[A-ZĐ&]{2,}\s|[A-ZĐ&]{3,}\s|Sở\s|UBND\s|Ủy\s)[^;,]{0,60}?(?:tiếp\s+thu|hoàn\s+thiện|rà\s+soát|khẩn\s+trương|nghiên\s+cứu)(?![\wÀ-ỹ])[^;]*)$', T[k]) if N[k] == 'B' and any(n == 'V' for n in N[k + 1:]) and not any(n == 'B' for n in N[k + 1:]) else None
            if g: P[k:k + 1] = [{**P[k], 't': g[1]}, {**P[k], 't': g[2], 'goc': None}]; N[k:k + 1] = ['B', 'V']; T[k:k + 1] = [g[1].rstrip(' .;') + '.', _hoa(g[2])]
    if loai == 'Công văn' and not F.get('YKIEN'):
        g = re.search(r'(?:^|[.\n])\W*Người\s+(?:chỉ\s+đạo|cho\s+ý\s+kiến|giao\s+việc)\s*[:>–]\s*(' + _CD + r'[^.;,\n]{0,60})', y)
        if g: F['YKIEN'] = _gon(g[1])
    if loai == 'Công văn' and not re.search(_CD + r'(?:\s+(?:TT|Thường\s+trực|CP|Chính\s+phủ))*\s+[' + HOA + r'][a-zà-ỹđ]+\s+[' + HOA + r']', F.get('YKIEN') or ''):      # "công văn truyền đạt ý kiến PTTg Trịnh Đình Dũng", mà chỗ khác chỉ ghi "Ý PTTg:"
        g = re.search(r'(?:truyền\s+đạt|chuyển|nêu|thông\s+báo|báo|theo|triển\s+khai)\s+(?:lại\s+)?ý(?:\s+kiến)?(?:\s+chỉ\s+đạo)?(?:\s+của)?\s+(' + _CD + r'(?:\s+(?:TT|Thường\s+trực|CP|Chính\s+phủ))*(?:\s+[' + HOA + r'][a-zà-ỹđ]+){2,4})', y)
        if g: F['YKIEN'] = _gon(g[1])
        elif not F.get('YKIEN') and (g := re.search(r'(?:truyền\s+đạt|chuyển|nêu|thông\s+báo|báo|theo|triển\s+khai)\s+(?:lại\s+)?(?:ý(?:\s+kiến)?(?:\s+chỉ\s+đạo)?|chỉ\s+đạo|yêu\s+cầu)(?:\s+của)?\s+(' + _CD + r')(?:\s+(?:CP|Chính\s+phủ))?(?![\wÀ-ỹ])', y)):      # "báo ý kiến TTg về …": tên ghi ở chỗ khác, hay không ghi
            pho = bool(re.match(r'P|Phó', g[1])); h = next((m for m in re.finditer(r'(?<![\wÀ-ỹ])(' + _CD + r')((?:\s+(?:TT|Thường\s+trực|CP|Chính\s+phủ))*(?:\s+[' + HOA + r'][a-zà-ỹđ]+){2,4})', y) if bool(re.match(r'P|Phó', m[1])) == pho), None); F['YKIEN'] = _gon(h[0]) if h else g[1]
    for k, t in enumerate(T):
        if N[k] in 'DGH' or not t: continue
        g = re.match(r'(' + _CD + r'[^,.;:]{0,40}?)\s+(?:(?:đã\s+)?(?:xem|đọc|nghe)(?:\s+(?:xong|rồi|hết|kỹ))?\s*,?\s+(?:và\s+)?)?(?:(?:có|cho|nêu)\s+ý\s+kiến|nói|nhấn\s+mạnh|lưu\s+ý|dặn)(?:\s+(?:trước\s+hết|trước\s+tiên|thêm|luôn))?\s+(?:là|rằng)\s+(?=\S.{15})', t)
        if g and N[k] == 'V' and (loai != 'Công văn' or F.get('YKIEN')): t = _hoa(t[g.end():])
        t = re.sub(r',?\s*(?:và\s+)?(?:việc|nhiệm\s+vụ)\s+(?:sắp\s+|thời\s+gian\s+)?tới\s+(?:là|gồm)\W*$', '', t)
        t = re.sub(r'^Vẫn\s+(?:là\s+)?((?:\d+|hai|ba|bốn|năm|sáu|bảy|tám|các)\s+(?:bộ|tỉnh|cơ\s+quan|đơn\s+vị|địa\s+phương))\s+(?:này|trên|ấy|đó)\s*[–:-]\s*', lambda m: _hoa(m[1]) + ' nêu trên: ', t, flags=re.I)
        g = re.match(r'(?:KN|Kiến\s+nghị|Đề\s+nghị|Mục|KL|Kết\s+luận|Ý)\s*(?:số\s+|thứ\s+)?\d{1,2}(?!-[A-ZĐ]{2,}/)\s*[,.:–-]\s*(?=\S)', t)
        if g:
            r = t[g.end():]; h = re.match(r'([^:]{3,150}?)\s*:\s*(?=\S)', r) if re.match(r'(?:KN|Kiến|Đề|Mục)', t) else None; t = (('Về ' + (h[1] if re.match(r'\S*[' + HOA + r'0-9]', h[1]) else h[1][:1].lower() + h[1][1:]) + ': ' + r[h.end():]) if h and not re.match(r'(?:Bộ|Các|UBND|Ủy|[Tt]ỉnh|Về)(?![\wÀ-ỹ])', h[1]) else _hoa(r))
        t = re.sub(r',?\s*' + _CD + r'(?:\s+[' + HOA + r'][a-zà-ỹđ]+){0,4}\s+(?:đã\s+)?chốt(?:\s+ngay)?(?:\s+(?:tại|ở)\s+(?:cuộc\s+|buổi\s+)?họp)?\s+(?:là|hạn(?:\s+là)?|mốc(?:\s+là)?)\s+(?=(?:trong|trước|hạn|chậm|muộn|đến)\s)', ' ', t)      # "…, Phó Thủ tướng chốt ngay tại họp là trong ngày 09/01/2026": hạn của việc đang nói
        if F.get('YKIEN') or loai != 'Công văn': t = re.sub(r'^Ý(?:\s+kiến)?(?:\s+chỉ\s+đạo)?(?:\s+của)?\s+' + _CD + r'[^:;,.]{0,40}:\s*(?=\S)', '', t)
        if N[k] == 'V': t = re.sub(r'^Yêu\s+cầu(?:\s+chung)?\s*:\s*(?:đây\s+là\s+)?việc\s+(?:này\s+)?(?:là\s+)?((?:rất\s+)?(?:quan\s+trọng|cấp\s+bách|khẩn\s+cấp|gấp)(?:(?:,|\s+và)\s*(?:rất\s+)?(?:quan\s+trọng|cấp\s+bách|khẩn\s+cấp|gấp))*)\s*[,;]\s*(?:phải\s+)?(?=\S)', r'Đây là việc \1, yêu cầu các cơ quan, địa phương ', t)      # "Yêu cầu chung: việc quan trọng, cấp bách, bảo đảm tiến độ"
        if N[k] == 'V': t = re.sub(r'^Mục\s+đích(?:\s+(?:là|chung))?\s*:\s*(?:để\s+|nhằm\s+)?(?=\S)', 'Các nội dung trên nhằm ', t)
        t = re.sub(r'^Tất\s+cả\s+(?=(?:tiếp\s+tục|phải|cần|vẫn)\s)', 'Các bộ, ngành, địa phương ', t)
        t = re.sub(r'^' + _CD + r'(?:\s+(?:TT|Thường\s+trực|CP|Chính\s+phủ))*(?:\s+[' + HOA + r'][a-zà-ỹđ]+){0,4}\s*:\s*(?=\S.{8})', '', t) if N[k] == 'V' and F.get('YKIEN') else t      # "TTg: giao Bộ đứng ra tổ chức"
        t = re.sub(r'(?:(?<=^)|(?<=[.;]\s))' + _CD + r'(?:\s+[' + HOA + r'][a-zà-ỹđ]+){0,4}\s+(?:nói|nêu|nhấn|khẳng\s+định)\s*(?:rõ|mạnh)?\s*(?::|là|rằng)\s*(\S)', lambda m: m[1].upper(), t)
        t = re.sub(r'^Chưa\s+(?:được|tốt)\s*:\s*(\S)', lambda m: _hoa(m[1]) if re.search(r'(?<![\wÀ-ỹ])(?:thực\s+tế|nhưng|tuy|song)(?![\wÀ-ỹ])', t, re.I) else 'Tuy nhiên, ' + m[1], t); t = re.sub(r'^(?:Câu\s+)?[Cc]hốt(?:\s+(?:lại|là))?\s*:\s*(?=(?:chỉ|không|giữ|bỏ|vẫn|từ\s+nay|thôi|dùng)\s)', 'Thống nhất ', t) if N[k] in 'BV' else t; t = re.sub(r'^(?:Tiền|Kinh\s+phí)\s*:\s*(?=\S)', 'Về kinh phí: ', t); t = re.sub(r'^Mốc(?:\s+(?:chính|tiến\s+độ|thời\s+gian))?\s*:\s*(?=\S)', 'Về tiến độ: ', t)
        t = re.sub(r'^Hạn\s+((?:gửi|trình|báo\s+cáo|nộp|hoàn\s+thành|xong)(?:\s+[^:]{2,40})?)\s*:\s*(?=(?:trước|trong|chậm|muộn|đến)\s)', lambda m: _hoa(m[1]) + ' ', t); t = re.sub(r'^(?:Có\s+)?[Kk]èm\s+(?:theo\s+)?bản\s+(?:chụp|sao)\W*$', 'Bản chụp gửi kèm theo.', t)
        g = re.match(r'((?:Bộ|UBND|Ủy|Sở|B[A-ZĐ])[^,:.;]{1,50}?),\s*(việc\s+(?!\d|thứ)[^:,;.]{3,50}?)\s*:\s*(\S)', t) if N[k] in 'BV' else None
        if g: t = f'Đối với {g[2]}, {g[1]} {g[3].lower()}' + t[g.end():]              # "Bộ Y tế, việc thi công: dồn lực làm nốt …"
        g = re.match(r'\((?:i{1,3}|iv|v|vi{1,3})\)\s*(?=\S)', t) or (re.match(r'\(\d{1,2}\)\s*(?=\S)', t) if not P[k].get('lk') and sum(bool(re.match(r'\W*\(\d{1,2}\)\s', q.get('goc') or q['t'])) for q in P) >= 2 else None)
        if g:
            t = _hoa(t[g.end():])
            if N[k] in 'BV': P[k]['i_'] = True
        t = re.sub(r'(?:(?<=^)|(?<=[.]\s))(?:Mấy|Các|Những|Có\s+mấy)\s+(?:điểm|ý|nội\s+dung|chỗ)\s+(?:phải|cần)\s+(?:viết|làm|nêu|nói)\s+rõ(?:\s+(?:hơn|thêm))?\s*:$', 'Trong đó, làm rõ hơn các nội dung sau:', t)
        t = re.sub(r'^Phần\s+([^,.;:]{3,40}?)\s+thì\s+', lambda m: _hoa(m[1]) + ': ', t, flags=re.I); t = re.sub(r'^Chung\s+cho\s+(?:cả\s+)?((?:bộ|tỉnh|các)[^,.;:]{0,40}?)\s+(?:là|thì)\s+', lambda m: ('Các ' if not m[1].startswith('các') else 'C') + (m[1] if not m[1].startswith('các') else m[1][1:]) + ': ', t, flags=re.I)
        t = re.sub(r'\s*[,;]\s*(?:thời\s+)?hạn\s+((?:báo\s+cáo|trình|gửi|nộp|hoàn\s+thành)(?:\s+[^.;,:]{1,40}?)?)\s+là\s+(?=(?:trong|trước|chậm|muộn|đến|quý|tháng|ngày)\s)', r', \1 ', t)      # "…, hạn báo cáo Chính phủ là trong tháng 6/2023"
        t = re.sub(r'^Vượt\s+(?:quá\s+)?(?:thẩm\s+quyền|TQ)\s*:\s*(?=\S)', 'Trường hợp vượt thẩm quyền, ', t); t = re.sub(r'^Làm\s+(?:trước|sau|tiếp)\s*:\s*(?=\S)', '', t); t = re.sub(r'^Dặn(?:\s+(?:thêm|dò))?\s*:\s*(?=\S)', '', t); T[k] = _hoa(t)
        g = N[k] == 'B' and re.match(r'Đã\s+có\s*:\s*(?=(?:Nghị|NQ|Chỉ|CT|Công|CĐ|CV|Thông|TB|Quyết|QĐ|Kết|KL|[Vv]ăn|VB)[^:]*\d)', t)
        if g: T[k] = 'Căn cứ ' + t[g.end():]
        T[k] = re.sub(r'^Theo\s+dõi\s*[–:-]\s*([^.;]{3,120}?)\s+đôn\s+đốc', r'\1 theo dõi, đôn đốc', T[k])
        T[k] = re.sub(r'^Đã\s+làm\s*:\s*(?=\S)', '', T[k]); T[k] = re.sub(r'^Bám\s*:\s*(?=(?:Nghị|NQ|Chỉ|CT|Công|CĐ|CV|Thông|TB|Quyết|QĐ|Kết|KL|[Vv]ăn|VB)[^:]*\d)', 'Thực hiện nghiêm ', T[k]); T[k] = _hoa(T[k])
        g = N[k] == 'B' and re.fullmatch(r'(Phiên\s+họp|Cuộc\s+họp|Hội\s+nghị)\s*:\s*((?:sáng|chiều|tối)?\s*(?:ngày\s+)?\d{1,2}/\d{1,2}/\d{4})\W*', T[k])
        if g and (h := re.search(_gon(g[1]) + r'\s.+$', _gon(trich_yeu or ''))): T[k] = h[0].rstrip(' .') + ' được tổ chức ' + ('' if re.match(r'sáng|chiều|tối|ngày', _gon(g[2])) else 'ngày ') + _gon(g[2]) + '.'
    for k, t in enumerate(T):                                                        # 'Tên đủ của Đề án 06: "Phát triển …"': tên đủ ở lần nhắc đầu tiên
        g = N[k] in 'BV' and re.match(r'Tên\s+(?:đầy\s+)?đủ\s+(?:của\s+)?([^:"“]{3,60}?)\s*(?::|là)\s*["“]?([^"”]{15,300})["”]?\W*$', t)
        if not g: continue
        x = re.compile(r'(?<![\wÀ-ỹ])(?:với\s+)?' + re.escape(g[1]) + r'(?![\wÀ-ỹ])'); j = next((j for j in range(len(P)) if j != k and N[j] in 'BV' and x.search(T[j])), None); loai_ = re.match(r'Đề\s+án|Chương\s+trình|Dự\s+án|Kế\s+hoạch|Chiến\s+lược', g[1]); ten_ = (loai_[0] + ' ' if loai_ and not g[2].startswith(loai_[0]) else '') + '"' + g[2].strip(' .') + '"'
        if j is None: T[k] = f'{g[1]} là {ten_}.'
        else: T[j] = x.sub(lambda m: ('với ' if m[0].startswith('với') or re.search(r'gắn\s$', T[j][:m.start()]) else '') + f'{ten_} ({g[1]})', T[j], count=1); T[k] = ''
    T = [re.sub(r'(?:(?<=^)|(?<=[.;]\s))(?:[Ee]m\s+)?[Tt]óm(?:\s+tắt|\s+lại|\s+gọn)*(?:\s+(?:trong|khoảng|độ|chừng))?\s+(?:\d+|hai|ba|vài)(?:\s*[-–]\s*\d+)?\s+(?:câu|dòng)(?:\s+thôi)?\s*:\s*(\S)', lambda m: m[1].upper(), x) for x in T]      # "Tóm 2-3 câu: quy hoạch …" là lời dặn đứng đầu nội dung
    for k in range(len(P) - 1):                                                      # "Nguồn: bài trên VnExpress ngày …, nói về việc …; gửi kèm bản sao bài báo" rồi "Nội dung bài: Vicem lỗ …"
        g = re.match(r'(?:Nguồn(?:\s+tin)?\s*:\s*)?((?:Bài|bài)(?:\s+(?:báo|viết|đăng))?\s+(?:trên|của|đăng)\s[^;:]*?)(?:\s*[;,]\s*(?:có\s+)?(?:gửi\s+)?kèm\s+(?:theo\s+)?bản\s+(?:sao|chụp)(?:\s+bài(?:\s+(?:báo|viết))?)?)?\W*$', T[k]) if N[k] == 'B' == N[k + 1] else None
        h = re.match(r'(?:Nội\s+dung(?:\s+(?:chính\s+)?(?:của\s+)?bài(?:\s+(?:báo|viết))?)?|Bài(?:\s+(?:báo|viết))?\s+(?:nêu|nói|viết|phản\s+ánh|cho\s+biết)(?:\s+rằng)?|Theo\s+bài(?:\s+(?:báo|viết))?)\s*[:,]?\s*(?=\S)', T[k + 1]) if g else None
        if h: b_ = re.sub(r'\s*,\s*(?:nói|viết|đưa\s+tin|phản\s+ánh)\s+về\s+(?:việc\s+)?(?=\S)', ' về việc ', re.sub(r'^bài(?:\s+(?:báo|viết|đăng))?(?:\s+đăng)?\s+', 'bài báo ', g[1], flags=re.I), count=1); T[k + 1] = 'Theo ' + b_.strip() + (' (bản chụp gửi kèm)' if 'kèm' in T[k][g.end(1):] else '') + ', ' + T[k + 1][h.end():]; T[k] = ''
    for k in range(len(P) - 1):                                                      # "PTTg A chỉ đạo: BXD chủ trì, BTC và các cơ quan liên quan phối hợp." rồi "Việc cần làm: rà soát …": một việc
        g = re.fullmatch(r'(?:(?:TTg|PTTg|Thủ\s+tướng|Phó\s+Thủ\s+tướng)[^:,;.]{0,60}?\s(?:đã\s+)?(?:chỉ\s+đạo|giao|yêu\s+cầu|có\s+ý\s+kiến|cho\s+ý\s+kiến)\s*:?\s*)?(?:[Gg]iao\s+)?((?:B[A-ZĐ&]{1,8}|Bộ\s|UBND\s|Ủy\s|Văn\s|VPCP|Ngân\s|NHNN|Thanh\s|TTCP)[^,;:.]{0,70}?)\s+chủ\s+trì\s*[,;]\s*([^;:.]{2,140}?)\s+(?:cùng\s+)?phối\s+hợp\W*', T[k]) if N[k] in 'BV' and N[k + 1] == 'V' and P[k].get('cap') == P[k + 1].get('cap') else None
        if g and T[k + 1] and not _AI.match(T[k + 1]) and not re.match(r'\W*(?:' + _CD + r'|B[A-ZĐ&]{1,8}|Bộ|UBND|Ủy|Các\s+(?:bộ|cơ|tỉnh|địa)|VPCP|Văn\s+phòng)', T[k + 1]):
            T[k] = f'Giao {g[1].strip()} chủ trì, phối hợp với {g[2].strip()} ' + re.sub(r'^(?:Việc\s+(?:cần|phải)\s+làm|Nội\s+dung|Nhiệm\s+vụ|Yêu\s+cầu)\s*:?\s*', '', T[k + 1])[:1].lower() + re.sub(r'^(?:Việc\s+(?:cần|phải)\s+làm|Nội\s+dung|Nhiệm\s+vụ|Yêu\s+cầu)\s*:?\s*', '', T[k + 1])[1:]; N[k] = 'V'; T[k + 1] = ''
    for k in range(len(P) - 1):                                                      # "Nguồn tin: mấy báo điện tử" rồi "Nhiều doanh nghiệp …"
        g = N[k] == 'B' and N[k + 1] == 'B' and re.match(r'Nguồn(?:\s+tin)?\s*:\s*(?=\S)', T[k])
        if g and len(T[k]) < 200: T[k + 1] = 'Theo phản ánh của ' + re.sub(r'^mấy\s', 'một số ', re.sub(r',\s*có\s+([^()]+?)\W*$', r' (\1)', T[k][g.end():].rstrip(' .;,'))) + ', ' + (lambda s: s[:1].lower() + s[1:])(bo_nhan_dau(T[k + 1])); T[k] = ''
    if loai != 'Thông báo':                                                          # "Hậu quả là việc kéo dài … nguyên nhân chính là …" ngay sau câu kể sự việc
        for k in range(1, len(P)):
            if N[k] == 'V' and T[k] and all(n in 'BDGH' for n in N[:k]) and 'B' in N[:k] and re.match(r'(?:Hậu\s+quả|Hệ\s+quả|Nguyên\s+nhân|Kết\s+quả\s+là|Vì\s+thế\s+mà)(?![\wÀ-ỹ])', T[k]) and not _CO_VIEC.search(T[k]): N[k] = 'B'
    viec = [k for k in range(len(P)) if N[k] == 'V' and re.match(r'\W*(?:Việc|Ý|Yêu\s+cầu)\s+(?:thứ\s+)?(?:\d|nhất|hai|ba|tư|năm|sáu)\s*:', P[k].get('goc') or P[k]['t'], re.I)]
    for k, t in enumerate(T):                                                        # "Hạn việc thứ hai: trình Chính phủ trong ngày 11/3/2023": nối vào việc thứ hai
        g = re.match(r'(?:Hạn|Thời\s+hạn)\s+(?:của\s+)?(?:việc|ý|yêu\s+cầu)\s+(?:thứ\s+)?(\d|nhất|hai|ba|tư|năm|sáu)\s*:\s*(\S.*)$', t, re.I | re.S)
        if not g: continue
        i = int(g[1]) if g[1].isdigit() else _SO_CHU.get(g[1].lower(), 0)
        if re.search(r'không\s+(?:ấn\s+định|có|đặt|ghi)|chưa', g[2], re.I): T[k] = ''
        elif 1 <= i <= len(viec): T[viec[i - 1]] = T[viec[i - 1]].rstrip(' .;,') + '; ' + g[2][:1].lower() + g[2][1:]; T[k] = ''
    for k in range(len(P) - 1):                                                      # "chủ trì, phối hợp với X và cơ quan liên quan" đứng riêng một dòng, chưa nói làm gì: nối với việc ngay sau
        g = N[k] == 'V' and N[k + 1] == 'V' and P[k].get('cap') == P[k + 1].get('cap') and P[k].get('kieu') and P[k].get('kieu') == P[k + 1].get('kieu') and re.fullmatch(r'(Chủ\s+trì,?\s+(?:phối\s+hợp\s+với|cùng)\s+[^;:.]{5,160}?)\W*', re.sub(r'^(Chủ\s+trì),?\s+có\s+(.{5,160}?)\s+(?:cùng\s+)?phối\s+hợp(?=\W*$)', r'\1, phối hợp với \2', T[k]))
        if g and not re.search(r'(?<![\wÀ-ỹ])(?:rà|kiểm\s+tra|xử|tổ\s+chức|xây\s+dựng|huy\s+động|hướng\s+dẫn|báo\s+cáo|trình|làm|lập|đánh\s+giá|giám\s+sát|thực\s+hiện|triển\s+khai|giải\s+quyết|theo\s+dõi|đôn\s+đốc|để|soạn|sửa|lo|tìm|khắc\s+phục|nghiên\s+cứu|bố\s+trí|thống\s+nhất|cho)(?![\wÀ-ỹ])', g[1]): T[k + 1] = g[1] + ' ' + T[k + 1][:1].lower() + T[k + 1][1:]; T[k] = ''
    _dt = re.compile(r'\W*(?:rà|kiểm|xử|tổ\s+chức|xây|huy|hướng|báo|trình|làm|lập|đánh|giám|thực\s+hiện|triển|giải|theo\s+dõi|đôn|soạn|sửa|lo|tìm|khắc|nghiên|bố\s+trí|thống|cho|chủ\s+trì|phối|cùng|có|không|phải|xong|hoàn|đẩy|tăng|giữ|gỡ|tháo|siết|chuẩn|mở|ra|cấp|đưa|thu|chỉ|yêu|đề\s+nghị|giao|gửi|ban|quy\s+định|khoản|nguồn|sớm|tiếp|bảo|đảm|chú|tập|nâng|phân|kiện|mời)(?![\wÀ-ỹ])', re.I)
    k = 0
    while k < len(P):                                                                # "đồng ý cho làm 02 hồ sơ: (1) Nghệ thuật Chèo; (2) Võ cổ truyền Bình Định.": kể tên, không phải các việc, giữ liền một câu
        if N[k] in 'BVM' and T[k].rstrip().endswith(':') and P[k].get('lk') == 0:
            j = k + 1
            while j < len(P) and P[j].get('lk') and P[j]['dong'] == P[k]['dong'] and N[j] in 'BVM': j += 1
            L = list(range(k + 1, j))
            if len(L) >= 2 and all(T[q] and len(T[q].split()) <= 12 and not _dt.match(T[q]) and not _CO_VIEC.search(T[q]) and not T[q].rstrip().endswith(':') for q in L):
                T[k] = T[k].rstrip() + ' ' + '; '.join(f'({i}) ' + T[q].strip(' .;') for i, q in enumerate(L, 1)) + '.'; N[k] = 'V' if N[k] == 'M' else N[k]; P[k]['lk'] = None
                for q in reversed(L): del P[q], N[q], T[q]
        k += 1
    for k in range(1, len(P) - 1):                                                   # "(1) Tỉnh tiếp thu …" / "Mục tiêu: khớp chỉ tiêu …" / "(2) …": mục tiêu là vế của ý (1)
        g = re.match(r'Mục\s+(?:tiêu|đích)\s*:\s*(\S.+)$', _gon(P[k].get('goc') or P[k]['t']).lstrip('-–+•* ')) if N[k] in 'BV' and P[k - 1].get('i_') and P[k + 1].get('i_') else None
        if g: T[k - 1] = T[k - 1].rstrip(' .;') + '; mục tiêu là ' + g[1][:1].lower() + g[1][1:]; T[k] = ''; P[k + 1]['sau_i'] = True
    for k in range(1, len(P)):                                                       # "Đồng ý … với 2 nghị định: (1) …; (2) …" rồi "Đúng như đề xuất của Bộ A và ý kiến Bộ B nêu trên.": vế của câu đồng ý
        g = re.match(r'\W*((?:[Đđ]úng|[Tt]heo\s+đúng)\s+(?:như\s+|theo\s+|với\s+)?(?:đề\s+xuất|đề\s+nghị|kiến\s+nghị|ý\s+kiến)\s+của\s+[^;:]{5,200}?)\W*$', T[k]) if N[k] in 'BV' else None
        j = next((j for j in range(k - 1, -1, -1) if N[j] in 'VM' and re.search(r'đồng\s+ý|thống\s+nhất|chấp\s+thuận|cho\s+phép', T[j], re.I)), None) if g else None
        if j is not None and k - j <= 6: T[j] = T[j].rstrip(' .;:') + ', ' + g[1][:1].lower() + g[1][1:] + (':' if T[j].rstrip().endswith(':') else ''); T[k] = ''
    for k in range(1, len(P)):                                                       # "(i) …", "(ii) …" ở các dòng ngay dưới câu "… các nội dung sau:"
        if P[k].get('i_') and (P[k - 1].get('i_') and P[k - 1].get('con_') or T[k - 1].rstrip().endswith(':')): P[k] = {**P[k], 'cap': (P[k - 1]['cap'] if P[k - 1].get('con_') else P[k - 1]['cap'] + 1), 'con_': True, 'lk': 1}
        elif P[k - 1].get('con_') and N[k] in 'BVM': P[k]['het'] = True
    for k, t in enumerate(T):                                                        # "Quy chế làm việc của CP: kèm NĐ 39/2022/NĐ-CP ngày …": đặt vào chỗ nhắc tới quy chế
        g = re.match(r'((?:Quy\s+chế|Quy\s+định|Kế\s+hoạch|Đề\s+án|Chương\s+trình|Chiến\s+lược|Điều\s+lệ)[^:]{0,60}?)\s*:\s*(?:ban\s+hành\s+)?kèm\s+(?:theo\s+)?((?:NĐ|Nghị\s+định|QĐ|Quyết\s+định|NQ|Nghị\s+quyết|TT|Thông\s+tư)\s+(?:số\s+)?\d\S*(?:\s+ngày\s+[\d/]+)?)', t)
        j = next((j for j in range(len(P)) if g and j != k and N[j] in 'BV' and g[1] in T[j] and g[2].split()[-1] not in T[j]), None)
        dk_ = re.search(r'((?:(?:khoản|điểm)\s+[\da-zđ]+(?:\s*,\s*[\da-zđ]+)*\s+)?Điều\s+\d+(?:(?:\s*,\s*|\s+và\s+)(?:(?:khoản|điểm)\s+[\da-zđ]+(?:\s*,\s*[\da-zđ]+)*\s+)?Điều\s+\d+)*)\W*$', t[g.end():], re.I) if g else None      # "chú thích cuối trang khoản 1, 2 Điều 13": văn bản dựng ra không có chú thích cuối trang, ghi trong ngoặc
        if j is not None: T[j] = T[j].replace(g[1], f'{g[1]} (' + (dk_[1] + '; ' if dk_ else '') + f'ban hành kèm theo {g[2].rstrip(" .;,")})', 1); T[k] = ''
    for k in range(1, len(P)):                                                       # "BGTVT: rà …; dự thảo Chỉ thị. Hạn Quý I/2025.": hạn của cả dòng ấy
        g = re.fullmatch(r'\W*(?:Thời\s+)?[Hh]ạn(?:\s+(?:chung|cuối|chót))?\s*:?\s+(?:là\s+)?((?:(?:trước|trong|chậm\s+nhất|muộn\s+nhất|cuối|đầu|hết)\s+)?(?:(?:ngày|tháng|quý|Quý|năm)\s+)?[\dIVX][\dIVX/.]*?)\W*', T[k]) if N[k] in 'VBD' and N[k - 1] == 'V' and P[k].get('dong') == P[k - 1].get('dong') and T[k - 1] else None
        if g: h_ = g[1]; P[k - 1] = {**P[k - 1], 'han_': ('chậm nhất ngày ' if re.match(r'\d{1,2}/\d{1,2}', h_) else 'trong ' if re.match(r'(?:tháng|quý|năm|\d|cuối|đầu)', h_, re.I) else '') + re.sub(r'^((?:trước|chậm\s+nhất|muộn\s+nhất))\s+(?=\d{1,2}/\d{1,2})', r'\1 ngày ', h_)}; P[k] = {**P[k], 'bo_': True}
    giu_ = [k for k in range(len(P)) if not P[k].get('bo_')]; P, N, T = [P[k] for k in giu_], [N[k] for k in giu_], [T[k] for k in giu_]
    for k in range(1, len(P)):                                                       # "…; cùng mốc 20/5 và 22/5" ngay sau "làm xong … trước 20/5/2026, báo cáo BTP trước 22/5/2026"
        g = re.search(r'[;,]\s*(?:cũng\s+)?(?:cùng|theo|như)\s+(?:mốc|hạn|thời\s+hạn)(?:\s+(?:trên|như\s+trên|đó|ấy))?\s*:?\s+(\d{1,2}/\d{1,2})(?:/\d{4})?\s+và\s+(\d{1,2}/\d{1,2})(?:/\d{4})?\W*$', T[k]) if N[k] == 'V' else None
        h = re.search(r'trước\s+(?:ngày\s+)?(' + re.escape(g[1]) + r'(?:/\d{4})?)\b.*?((?:báo\s+cáo|gửi|trình)\s[^,;.]{2,40}?)\s+trước\s+(?:ngày\s+)?(' + re.escape(g[2]) + r'(?:/\d{4})?)(?!\d)', T[k - 1]) if g else None
        if h: T[k] = T[k][:g.start()] + f', xong trước {h[1]}, {h[2]} trước {h[3]}'
    if loai != 'Thông báo':                                                          # "Thực hiện chỉ đạo của Bộ Chính trị." đứng một mình là câu cụt: nối với câu sau
        for k in range(len(P) - 1):
            g = re.fullmatch(r'\W*((?:Thực\s+hiện|Căn\s+cứ|Theo)\s+(?:chỉ\s+đạo|ý\s+kiến|chủ\s+trương|kết\s+luận|chương\s+trình|kế\s+hoạch)\s+[^;:.,]{4,90}?)\W*', T[k]) if N[k] == 'B' == N[k + 1] and T[k + 1] else None
            if g and not re.match(r'\W*(?:Căn|Xét|Thực\s+hiện|Theo)\s', T[k + 1]) and re.search(r'(?<![\wÀ-ỹ])(?:đã|ra|ban\s+hành|ký|có|giao|tổ\s+chức)(?![\wÀ-ỹ])', T[k + 1]): T[k + 1] = g[1] + ', ' + (T[k + 1][:1].lower() + T[k + 1][1:] if re.match(r'(?:Ngày|Trong|Từ|Đến|Các|Sáng|Chiều|Tối)\s', T[k + 1]) else T[k + 1]); T[k] = ''
    P3, N3, T3 = [], [], []
    for k, (p, n, t) in enumerate(zip(P, N, T)):                                     # "NHNN: hoàn thiện …; siết …; cùng BCA …; cùng KHĐT …": mỗi vế một việc, thành các điểm a, b, c
        g = re.match(r'((?:(?:Các\s+)?[Bb]ộ|B[A-ZĐ&]{2,7}|UBND|CT\s|Chủ\s+tịch|Ủy|Ngân\s+hàng|NHNN|Văn\s+phòng|VPCP|Tổng|Tập|Thanh|TTCP|Các\s|Tỉnh|Thành\s+phố|Sở|Đài|Hiệp|' + CY_B + r')[^:;.]{0,90}?)\s*(?::|\s–)\s+(.{120,})$', t, re.S) if n == 'V' and p.get('lk') is None and not re.search(r'\(\d\)|\([a-c]\)', t) else None
        ve = [z.strip() for z in re.split(r';\s+(?![^()]*\))', g[2].rstrip(' .;'))] if g else []; gop = []
        for z in ve:
            if gop and (len(z.split()) < 5 and len(gop[-1].split()) < 25 or re.match(r'(?:nhất\s+là|chú\s+ý|lưu\s+ý|trước\s+hết|không|đừng|để|kể\s+cả|trong\s+đó|kèm|cả|vướng|thiếu|vượt|quá|cần\s+thì|nếu|đồng\s+thời|nhưng|hoặc|hay|đặc\s+biệt)(?![\wÀ-ỹ])', z, re.I)): gop[-1] += '; ' + z
            else: gop.append(z)
        ke = P[k + 1] if k + 1 < len(P) else None
        if (len(gop) >= 4 or len(gop) == 3 and len(g[2]) >= 170) and not (ke and N[k + 1] == 'V' and ke.get('cap', 0) > p.get('cap', 0)):
            P3.append({**p, 'kieu': 'A', 'lk': None}); N3.append('M'); T3.append(g[1].strip() + ':')
            for i_, z in enumerate(gop, 1): P3.append({**p, 'cap': p['cap'] + 1, 'kieu': '-', 'lk': i_, 'het': None}); N3.append('V'); T3.append(_hoa(re.sub(r'^cùng\s+(?=(?:các\s+)?(?:[Bb]ộ|B?' + CY_B + r'|B[A-ZĐ]|UBND|Ủy|Ban|Sở|Công\s+an|địa\s+phương|cơ\s+quan))', 'phối hợp với ', z)))
            if p.get('han_'): P3.append({**p, 'cap': p['cap'] + 1, 'kieu': '-', 'lk': len(gop) + 1, 'het': None}); N3.append('V'); T3.append('Hoàn thành các nhiệm vụ trên ' + p['han_'])
            if ke: ke['het'] = ke.get('het') or N[k + 1] in 'BV' and ke.get('cap') == p.get('cap')
        else: P3.append(p); N3.append(n); T3.append(t.rstrip(' .;,') + '; hoàn thành ' + p['han_'] if p.get('han_') and t else t)
    P, N, T = P3, N3, T3
    khan = 'khẩn trương ' if re.search(r'(?:^|\n)\W*(?:Mức|Độ|Tính)\s+(?:độ\s+)?khẩn[^:>\n]{0,15}[:>–]\s*(?:rất\s+)?(?:khẩn|gấp|ngay|làm\s+ngay|hỏa\s+tốc)', y, re.I) else ''
    P2, N2, T2, cu, con = [], [], [], None, 0
    k = 0
    while k < len(P):
        p, n, t = P[k], N[k], T[k]
        g = re.match(r'([^,:.;]{2,40}?),\s*(?:việc|ý|nhiệm\s+vụ)\s+(?:thứ\s+)?(?:\d{1,2}|nhất|hai|ba|tư|năm|sáu|[a-zđ])\s*:\s*(?=\S)', t) if n == 'V' else None
        if g and sum(x.startswith(g[1] + ',') for x in T) >= 2:                       # "Tỉnh, việc 1: …"
            if g[1] != cu: P2.append({**p, 'kieu': 'A'}); N2.append('M'); T2.append(_hoa(g[1]) + ':'); cu = g[1]
            P2.append({**p, 'cap': p['cap'] + 1}); N2.append(n); T2.append(_hoa(t[g.end():])); k += 1; continue
        if cu and n in 'VM': p = {**p, 'het': True}
        cu = None
        g = re.match(r'(?:(?:Riêng|Còn|Phần)\s+)?((?:Bộ|UBND|Ủy|Sở|Chủ|Văn|VPCP|B[A-ZĐ])[^,:.;]{1,60}?)\s+(?:thì\s+)?(?:có|lo|phải\s+làm|nhận)\s+(hai|ba|bốn|2|3|4)\s+(?:việc|nhiệm\s+vụ)\s*[,:]\s*(?:một\s+là|thứ\s+nhất(?:\s+là)?|việc\s+thứ\s+nhất(?:\s+là)?)\s*,?\s*(?=\S)', t) if n == 'V' else None
        if g:                                                                        # "riêng Bộ trưởng Bộ Nội vụ có hai việc, một là …" rồi "hai là …"
            P2.append({**p, 'kieu': 'A'}); N2.append('M'); T2.append(_hoa(g[1]) + ':'); r = t[g.end():]; con = (int(g[2]) if g[2].isdigit() else _SO_CHU[g[2]]) - 1
            P2.append({**p, 'cap': p['cap'] + 1, 'kieu': '-'}); N2.append('V'); T2.append(_hoa(r)); k += 1
            while k < len(P) and con and N[k] == 'V' and re.match(r'\W*(?:(?:thứ\s+)?(?:hai|ba|bốn|tư)\s+là|việc\s+thứ\s+(?:hai|ba|tư))', P[k].get('goc') or P[k]['t'], re.I): P2.append({**P[k], 'cap': P[k]['cap'] + 1, 'kieu': '-'}); N2.append('V'); T2.append(T[k]); con -= 1; k += 1
            if k < len(P): P[k]['het'] = True
            continue
        g = _AI.match(t) if n in 'VBM' and loai != 'Thông báo' or n in 'VM' else None
        if g and k + 1 < len(P) and (h := _CUNG.match(T[k + 1])):                     # một cặp "Ai làm / Làm cùng" rồi tới các việc
            ai = re.sub(r',?\s*(?:mỗi\s+(?:nơi|bộ)\s+)?theo\s+(?:đúng\s+)?chức\s+năng[^,;]*$', '', t[g.end():].rstrip(' .;')); chuc_ = ai != t[g.end():].rstrip(' .;'); G = F.get('GUI') or []
            if re.search(r'(?:nêu|ghi|nói|kể)?\s*(?:ở\s+)?(?:phần|mục)\s+(?:kính\s+)?gửi|(?:nêu|nói|kể)\s+trên', ai, re.I) and G:
                ai = ', '.join(G); ai = re.sub(r'(các\s+Bộ)\s*:?\s+(?=[' + HOA + r'])([^:]+)$', lambda m: 'các Bộ: ' + re.sub(r'(?<=, )Bộ\s+(?=[' + HOA + r'])', '', m[2]), ai) if len(G) > 1 else ai
            cung = T[k + 1][h.end():].rstrip(' .;'); L = []; j = k + 2
            while j < len(P) and not _AI.match(T[j]) and N[j] != 'M': L.append(j); j += 1
            L = [q for q in L if N[q] == 'V' and T[q]]
            if L:
                dau = ai + (', theo chức năng, nhiệm vụ được giao, ' + khan + 'phối hợp với ' if chuc_ else ' ' + khan + 'chủ trì, phối hợp với ') + cung[:1].lower() * (not re.match(r'\S*[' + HOA + r'].*[' + HOA + r']|Bộ|Hiệp|Ủy|Tổng|Tập|Sở', cung)) + (cung[1:] if not re.match(r'\S*[' + HOA + r'].*[' + HOA + r']|Bộ|Hiệp|Ủy|Tổng|Tập|Sở', cung) else cung)
                if len(L) == 1: P2.append(p); N2.append('V'); T2.append(dau + ': ' + T[L[0]][:1].lower() + T[L[0]][1:])
                else:
                    P2.append({**p, 'kieu': 'A'}); N2.append('M'); T2.append(dau + ':')
                    for q in L: P2.append({**P[q], 'cap': p['cap'] + 1, 'kieu': '-'}); N2.append('V'); T2.append(T[q])
                k = j; continue
        P2.append(p); N2.append(n); T2.append(t); k += 1
    return P2, N2, T2


_NHAN_DAU = re.compile(r'^(?:Mở(?:\s+đầu)?|(?:Phần|Đoạn)\s+đầu|Lý\s+do|Nền|Bối\s+cảnh|Sự\s+việc|Tình\s+hình|Đơn\s+đến|Chỉ\s+đạo|(?:Trả|Báo)\s+kết\s+quả|Câu\s+chốt|Chốt(?:\s+lại)?|Nội\s+dung(?:\s+giao)?|Việc\s+(?:giao|mới)|Xuất\s+phát(?:\s+(?:từ|điểm))?|Chung|Đánh\s+giá|Nhận\s+xét|Nhìn\s+nhận(?:\s+chung)?|Gốc\s+việc|Nguồn\s+gốc|Xuất\s+xứ|Được|(?:Thực|Hiện)\s+trạng|Vướng(?:\s+mắc)?|Khó\s+khăn)(?:\s+(?:nêu\s+gọn|ngắn\s+(?:thôi|gọn)|viết\s+ngắn))?\s*[:–]\s*')
_VU = r'(?:TH|KTTH|KGVX|NC|CN|NN|PL|QHĐP|QHQT|ĐMDN|TKBT|TCCB|KSTT|TCCV|PTDN|KTN|KTTV|HC|KHTC|V\.?I{1,3}|V\.\d)(?![\wÀ-ỹ])'
def du_tinh_mot(x, y):
    """"UBND tỉnh" đứng một mình mà cả đề chỉ nói một tỉnh → "UBND tỉnh Bạc Liêu"."""
    x0 = x
    if re.fullmatch(r'[Tt]ỉnh', _gon(x)): x = 'UBND tỉnh'
    if not re.fullmatch(r'(?:UBND|Ủy\s+ban\s+nhân\s+dân)\s+tỉnh', _gon(x), re.I): return x
    T = {m[1] for m in re.finditer(r'(?:UBND|Ủy\s+ban\s+nhân\s+dân)\s+tỉnh\s+(' + '|'.join(sorted(map(re.escape, _tinh_that()), key=len, reverse=True)) + r')(?![\wÀ-ỹ])', _gon(y))}
    return x + ' ' + T.pop() if len(T) == 1 else x0


def ten_hai_bo(t):
    """"hai bộ là Kế hoạch và Đầu tư với Công Thương" → "Bộ Kế hoạch và Đầu tư, Bộ Công Thương"."""
    import chuan_yeu_cau as CY
    b = r'(?:B?(?:' + CY._B + r')|' + CY._TB + r')(?![\wÀ-ỹ&])'; g = re.search(r'(?:hai|ba|bốn|năm|2|3|4|5)\s+[Bb]ộ\s+(?:là|gồm)\s+(' + b + r'(?:\s*(?:,|với|và|cùng)\s+' + b + r')+)', t)
    g = g or re.search(r'(?:hai|ba|bốn|năm|2|3|4|5)\s+[Bb]ộ:?\s+(' + b + r'(?:\s*(?:,|với|và)\s+' + b + r')+)', t)      # "hai Bộ TN&MT, NN&PTNT"
    if not g: return t
    L = [CY.BO.get(re.sub(r'^B(?=[A-ZĐ])', '', x)) or CY.BO.get(x) or x for x in re.findall(b, g[1])]; return t[:g.start()] + ', '.join('Bộ ' + x for x in L) + t[g.end():]


def bo_nhan_dau(t):
    t = re.sub(r'^(Đơn|Tờ\s+trình|Công\s+văn|Văn\s+bản|Báo\s+cáo)\s+(?:nói|viết|nêu)\s+gì\s*:\s*', r'\1 ', t); t = re.sub(r'^Trả\s+kết\s+quả\s*:\s*báo\s+cáo(?:\s+lại)?\s+(?!kết)', 'Báo cáo kết quả cho ', t)
    g = re.fullmatch(r'(?:Hạn|Thời\s+hạn)(?:\s+chung)?\s*:?\s+((?:trước|trong|chậm\s+nhất|muộn\s+nhất|đến\s+hết)\s+[^,;.:]*\d[^,;:]{0,12})', t.strip(' .'), re.I)
    if g: return 'Thời hạn thực hiện: ' + g[1]
    g = _NHAN_DAU.match(t)
    if not g: return re.sub(r'^Hạn(?:\s+(?:chung|chót|cuối|cùng|riêng))*\s*:\s*(?=(?:Bộ|[Cc]ác|UBND|Ủy|Sở|B[A-ZĐ&]{1,7}|[A-ZĐ&]{2,8},|Chủ|Tỉnh|Địa)[^:]*?(?:trước|trong|chậm\s+nhất|vào|ngày)\s)', '', t)
    s = t[g.end():]; return ('Xét ' if re.match(r'(?:Công\s+văn|CV|Báo\s+cáo|BC|Tờ\s+trình|TTr|[Vv]ăn\s+bản|VB)\s+(?:số\s+)?\d', s) else '') + s


_DAU_CQ = re.compile(r'(?:Hai\s+[Bb]ộ|Bộ\s+(?!trưởng|cũng|thì|phải|sớm|vẫn|tự)[' + HOA + r']|B[A-ZĐ]{2,7}\s|UBND|Ủy\s+ban|Tổng\s+(?:[Ll]iên|[Cc]ông|[Cc]ục)|Ngân\s+hàng|Thanh\s+tra|Tập\s+đoàn|Báo\s+chí|Các\s+(?:bộ|địa|tỉnh|cơ|thành\s+viên)|Chủ\s+tịch|VPCP|Sở\s)')
_CAU_DAN_Y = re.compile(r'^(?:(?:Còn|Có|Sau\s+đây\s+là|Dưới\s+đây\s+là|Giờ\s+đến|Đến)\s+(?:mấy|vài|một\s+số|các|\d+)\s+(?:kiến\s+nghị|việc|ý|nội\s+dung|điểm|nhiệm\s+vụ)(?:\s+(?:cụ\s+thể|sau|khác|nữa|này|phải\s+làm|cần\s+làm))*|(?:(?:Trước|Đầu)\s+tiên|Trước\s+hết)?,?\s*(?:nên|cần|phải|xin)?\s*nhắc\s+lại\s+(?:gốc|đầu\s+đuôi|nguồn\s+gốc|bối\s+cảnh)[^.;:]{0,40})\W*$', re.I)
_DU_RO = re.compile(r'^\W*(?:(?:tham\s+)?dự(?:\s+(?:họp|có|gồm|(?:ở|tại)\s+[^:;,]{2,20}?(?=\s*:)))*|cùng\s+(?:đi|dự)|thành\s+phần(?:\s+dự(?:\s+họp)?)?|có\s+mặt)\s*:\s*(?=\S)', re.I)


def _xet(t):
    """"Văn bản đến: Công văn 7339/…, xin …" → "Xét Công văn 7339/…, xin …"."""
    g = re.match(r'\W*(?:Văn\s+bản|VB|CV|Công\s+văn)\s+đến\s*:\s*(?=(?:Công\s+văn|CV|Báo\s+cáo|BC|Tờ\s+trình|TTr|[Vv]ăn\s+bản|VB)\s+(?:số\s+)?\d)', t, re.I); return 'Xét ' + t[g.end():] if g else bo_nhan_dau(t)


def lap(P, N, F, y, loai, cq='', danh_ba=None, trich_yeu=''):
    """→ (bản ghi theo khuôn, {'ghi': [...], 'hieu': [(nhãn, chữ)]})"""
    ghi, ra = [], []; vb = {'Công văn': 'công văn', 'Thông báo': 'thông báo kết luận', 'Công điện': 'công điện'}[loai]
    chuc, ten, g = ten_ky(F.get('KY') or '', y, cq, loai, danh_ba); ghi += [g] if g else []
    N = ['V' if n == 'B' and loai != 'Thông báo' and re.match(r'\W*(?:(?:(?:Yêu\s+cầu|Việc|Phần)\s+)?[Cc]hung|Ai\s+làm|Làm\s+cùng|Chủ\s+trì|Phối\s+hợp)\s*:', p['t']) else n for p, n in zip(P, N)]      # "Chung: bỏ các cuộc họp chưa cần"
    if loai == 'Thông báo' and 'H' in N and re.search(r'kết\s+quả\s+(?:chỉ\s+đạo|điều\s+hành|công\s+tác|thực\s+hiện)|(?<![\wÀ-ỹ])tuần\s+\d', trich_yeu or '', re.I) and not re.search(r'cuộc\s+họp|tại\s+(?:hội\s+nghị|buổi|cuộc)|kết\s+luận', trich_yeu or '', re.I): N = [('D' if _GIAO_SOAN.search(p['t']) else 'B') if n == 'H' else n for p, n in zip(P, N)]; F = {**F, 'DU': '', 'NGAY': '', 'NOI': '', 'YKIEN': ''}      # thông báo tuần, thông báo kết quả điều hành: không có cuộc họp nào, "Hội nghị: …", "Dự: …" là việc đã làm
    F = {**F, **{a: [ten_day(z, y + '\n' + (trich_yeu or '')) for x in F.get(a) or [] for z in (re.split(r'\s*,\s*', x) if re.search(_CD + r'\s+[' + HOA + r'][a-zà-ỹđ]+$|' + _CD + r'\s+[' + HOA + r'][a-zà-ỹđ]+\s*,', x) else [x])] for a in ('GUI', 'NHAN')}, 'YKIEN': ten_day(F.get('YKIEN') or '', y)}
    cuc_ = re.match(r'\W*(Cục\s+[A-ZĐ]{2,7})\s+(?:dự\s+thảo|soạn|thảo|làm|lập|chuẩn\s+bị|viết)\s', _gon(y)); dau = f'{cuc_[1] if cuc_ else "Vụ"} soạn {vb}' + (f" của {F['YKIEN']}" if loai == 'Thông báo' and F['YKIEN'] else '')
    if F.get('YKIEN') and loai == 'Công văn': dau += ', nêu ý kiến ' + F['YKIEN']
    dau += '.' + (f' Trình {chuc}{" " + ten if ten else ""} ký.' if chuc else ''); ra.append(dau)
    if not chuc and ten: ra.append('- Người ký: ' + ten)
    soan_ = re.match(r'\W*((?:Vụ|Cục|Phòng|Ban|Văn\s+phòng|Chi\s+cục)\s+[^,;.:]{2,40}?)\s+(?:dự\s+thảo|soạn|thảo|làm|lập|chuẩn\s+bị|viết)\s', _gon(y))      # nơi soạn thảo và người ký không phải nơi nhận
    for q in ('GUI', 'NHAN'): F[q] = [x for x in F.get(q) or [] if not (soan_ and _gon(x).lower() == soan_[1].lower()) and not (ten and re.search(r'(?<![\wÀ-ỹ])' + re.escape(ten) + r'(?![\wÀ-ỹ])', _gon(x)) and re.match(r'(?:PCN|BT\s?-\s?CN|BTCN|Phó\s+Chủ\s+nhiệm|Bộ\s+trưởng,\s*Chủ\s+nhiệm|đ/c|đồng\s+chí)', _gon(x), re.I))]
    F['NHAN'] = [x for x in F.get('NHAN') or [] if not re.fullmatch(r'(?:PCN|BTCN|Phó\s+Chủ\s+nhiệm|Bộ\s+trưởng,\s+Chủ\s+nhiệm|VPCP|Vụ\s.{2,30})', _gon(x)) or _gon(x) in ('BTCN', 'PCN') and re.search(r'(?:nhận|gửi|thêm|trong\s+(?:nhà|VP)|nội\s+bộ)(?![\wÀ-ỹ])[^\n]{0,300}?(?<![\wÀ-ỹ])(?:một\s+|1\s+)?' + _gon(x) + r'(?!\s+(?:' + '[' + HOA + r'][a-zà-ỹđ]+|ký))(?![\wÀ-ỹ])', re.sub(r'ký\s+(?:thay\s+|KT\.?\s*)(?:BTCN|PCN)', '', _gon(y))) or re.fullmatch(r'Vụ\s+[A-ZĐ]{2,6}', _gon(x)) and re.search(r'(?:nhận|gửi|thêm)[^\n]{0,200}?' + re.escape(_gon(x)) + r'(?![\wÀ-ỹ])', _gon(y))]      # "nơi nhận nhớ có … Vụ TH, Vụ TKBT" thì giữ
    F['GUI'] = [z for x in F.get('GUI') or [] for z in [re.sub(r',?\s+(?:để\s+)?(?:báo|nêu|truyền\s+đạt|thông\s+báo|chuyển|theo|về\s+việc|v/v)\s+(?:lại\s+)?(?:ý\s+kiến|chỉ\s+đạo|kết\s+luận|ý)(?![\wÀ-ỹ]).*$', '', _gon(x))] if z and not re.match(r'(?:báo|nêu|truyền\s+đạt|thông\s+báo|chuyển|theo)\s+(?:lại\s+)?(?:ý|chỉ\s+đạo|kết\s+luận)', z)]      # "gửi Bộ VHTTDL, báo ý kiến PTTg X"
    if loai != 'Thông báo' and any(n in 'DG' and re.match(r'\W*(?:Báo\s+cáo|Nơi\s+nhận|(?:Đồng|Sao)\s+gửi)', p['t']) and re.search(r'(?<![\wÀ-ỹ])TTg(?:CP)?\s*(?:,|và)\s*các\s+(?:PTTg|Phó\s+(?:TTg|Thủ\s+tướng))', p['t']) for p, n in zip(P, N)) and not any(re.search(r'các\s+(?:PTTg|Phó)', _gon(x)) for x in F['NHAN']): F['NHAN'] = ['TTg', 'các PTTg'] + [x for x in F['NHAN'] if _gon(x) not in ('TTg', 'Thủ tướng')]      # "Báo cáo TTg, các PTTg": mô hình không chép
    F['GUI'] = tach_gui(F['GUI'], y)
    dan_gui = ' '.join(_gon(p.get('goc') or p['t']) for p, n in zip(P, N) if n in 'DG'); g = re.search(r'(?:[Gg]ửi|[Đđ]iện|[Kk]ính\s+gửi)\s*:?\s+(?:cho\s+|cả\s+|đủ\s+)?(\d|hai|ba|bốn|năm|sáu|bảy)\s+[Bb]ộ(?!\s+[' + HOA + r'])(?![\wÀ-ỹ])', dan_gui)
    if g and loai != 'Thông báo' and not any(re.match(r'(?:các\s+)?(?:Bộ|B[A-ZĐ])', _gon(x)) for x in F['GUI']):      # "Gửi 2 bộ và HN": hai bộ có tên trong việc giao
        import chuan_yeu_cau as CY; so_ = int(g[1]) if g[1].isdigit() else ('hai', 'ba', 'bốn', 'năm', 'sáu', 'bảy').index(g[1]) + 2
        for nh_ in ('V', 'VB'):
            L_ = list(dict.fromkeys(re.findall(r'(?<![\wÀ-ỹ])Bộ\s+(' + CY._TB + r')(?![\wÀ-ỹ])', CY.mo_viet_tat(' ; '.join(p['t'] for p, n in zip(P, N) if n in nh_)))))
            if len(L_) == so_: F['GUI'] = ['Bộ ' + z for z in L_] + F['GUI']; break
    def ub_(x):                                                                       # "HN", "Hà Nội" đứng một mình ở phần gửi là UBND
        import dung_than as DT; z = {'HN': 'Hà Nội', 'HCM': 'Hồ Chí Minh', 'TP HCM': 'Hồ Chí Minh', 'TPHCM': 'Hồ Chí Minh', 'TP.HCM': 'Hồ Chí Minh', 'ĐN': 'Đà Nẵng', 'HP': 'Hải Phòng'}.get(_gon(x), _gon(x)); return 'UBND ' + ('thành phố ' if z in DT._TPTW else 'tỉnh ') + z if z in _tinh_that() or z == 'Hồ Chí Minh' else x
    for q in ('GUI', 'NHAN'): F[q] = [ub_(x) if not any(re.search(r'(?:UBND|nhân\s+dân|tỉnh|TP|thành\s+phố)', z) for z in (F[q] or [])[:i]) else x for i, x in enumerate(F.get(q) or [])]
    bao_ = next((m[1] for m in re.finditer(r'(?<![\wÀ-ỹ])((?:Tạp\s+chí|[Bb]áo(?:\s+điện\s+tử)?)\s+[' + HOA + r'][^\d,.;:"“\n]{2,50}?)(?=\s+(?:ngày\s+)?\d{1,2}/|\s+(?:có\s+bài|đăng|đưa|phản\s+ánh|ngày)|\s*[,"“(])', y)), '')
    F['NHAN'] = [_hoa(bao_) if bao_ and re.fullmatch(r'(?:[Tt]òa(?:\s+soạn)?\s+)?[Bb]áo(?:\s+(?:đó|ấy|này|trên|nói\s+trên|đưa\s+tin))?', _gon(x)) else x for x in F['NHAN']]      # "nơi nhận nhớ có tòa báo"
    if re.search(r'(?:nơi\s+nhận|gửi)[^\n]{0,80}(?<![\wÀ-ỹ])(?:hai|2|cả\s+hai)\s+[Đđ]ài(?![\wÀ-ỹ])', y, re.I) and not re.search(r'Đài', ' '.join(F.get('NHAN') or [])): F['NHAN'] = list(F.get('NHAN') or []) + ['Đài Truyền hình Việt Nam', 'Đài Tiếng nói Việt Nam']      # "nơi nhận nhớ có hai đài"
    F['GUI'] = du_bo_gui(F['GUI'], ' '.join(_gon(p.get('goc') or p['t']) for p, n in zip(P, N) if n in 'DG' or _GIAO_SOAN.search(p.get('goc') or p['t'])))
    if loai == 'Công văn' and len(F['GUI']) > 1 and re.search(r'(?<![\wÀ-ỹ])báo\s+cáo\s+(?:TTg|Thủ\s+tướng|các\s+PTTg|PTTg)', y, re.I) and not re.search(r'gửi\s+(?:TTg|Thủ\s+tướng|các\s+PTTg|PTTg)', y, re.I):      # "Gửi Bộ A; đồng gửi Bộ B; báo cáo TTg, các PTTg": lãnh đạo ở nơi nhận, không ở Kính gửi
        la_ld = lambda x: bool(re.fullmatch(r'(?:các\s+)?(?:TTg|PTTg|(?:Phó\s+)?Thủ\s+tướng)(?:\s+Chính\s+phủ|\s*CP)?(?:\s+(?:[' + HOA + r'][a-zà-ỹđ]+\s*){2,4})?', _gon(x), re.I)); vu_ = lambda x: bool(re.match(r'(?:các\s+)?Vụ\s', _gon(x), re.I)) and 'Văn phòng Chính phủ' in cq
        if any(not la_ld(x) and not vu_(x) for x in F['GUI']): F['NHAN'] = list(F.get('NHAN') or []) + [x for x in F['GUI'] if la_ld(x) or vu_(x)]; F['GUI'] = [x for x in F['GUI'] if not la_ld(x) and not vu_(x)]
    F['GUI'], F['NHAN'] = (du_dia_danh(F.get(q) or [], y + '\n' + (trich_yeu or '')) for q in ('GUI', 'NHAN'))
    vu = [c for p, n in zip(P, N) if n in 'GDH' and re.search(r'nhận|thêm|đồng\s+gửi', p['t'], re.I) for m in re.finditer(r'(?<![\wÀ-ỹ])(?:[Cc]ác\s+)?Vụ\s*:?\s*(' + _VU + r'(?:\s*(?:,|và|với)\s*(?:Vụ\s+)?' + _VU + r')*)(?!\s+(?:soạn|thảo|làm|dự|ơi|lo|viết))', p['t']) for c in re.findall(_VU, m[1])]
    if vu: vu += [c for x in F['NHAN'] if (g := re.fullmatch(r'[Cc]ác\s+Vụ\s+((?:[A-ZĐ][A-ZĐ.\d]{0,6})(?:\s*,\s*[A-ZĐ][A-ZĐ.\d]{0,6})*)', _gon(x))) for c in re.split(r'\s*,\s*', g[1]) if c not in vu]
    if vu: F['NHAN'] = [x for x in F['NHAN'] if not re.match(r'(?:[Cc]ác\s+)?Vụ[\s:]', _gon(x)) and _gon(x) not in vu] + ['các Vụ ' + ', '.join(dict.fromkeys(vu))]      # mã vụ chép thẳng từ đề, không theo tên mô hình tự diễn giải
    F['NHAN'] = [(max((_gon(m[0]) for m in re.finditer(r'(?:Công\s+ty|Cty|Tập\s+đoàn|Tổng\s+công\s+ty)\s[^.,;:()\n]{2,80}?(?<![\wÀ-ỹ])' + re.escape(_gon(x)) + r'(?![\wÀ-ỹ])', y)), key=len, default=x) if re.fullmatch(r'[A-ZĐ]{2,8}', _gon(x)) and _gon(x) not in ('TTg', 'EVN', 'PVN', 'VNPT', 'VTV', 'VOV') else x) for x in F['NHAN']]      # "đồng gửi TMT": tên đủ như ở câu nói văn bản đến
    ct_ = [k for k, x in enumerate(F['GUI']) if re.match(r'Công\s+ty\s', _gon(x))]
    for k in ct_:                                                                    # "Công ty Hoàng Gia Phú (ghi kèm địa chỉ công ty: …)": tên đủ như trong đơn, có địa chỉ
        x = _gon(re.sub(r'\([^)]*\)?', '', F['GUI'][k])); du_ = max(re.findall(r'Công\s+ty\s(?:[^.,;:()\n]{0,90}\s)?' + re.escape(re.sub(r'^Công\s+ty\s+', '', x)) + r'(?![\wÀ-ỹ])', y), key=len, default=x); dc = re.search(r'\([^():]{0,30}địa\s+chỉ[^():]{0,20}:\s*([^()]{6,200})\)', y, re.I) if len(ct_) == 1 else None
        F['GUI'][k] = (_gon(du_) if not re.search(r'\s(?:gửi|xin|đề\s+nghị|có|với|của|đã)\s', du_) else x) + (f' (địa chỉ: {_gon(dc[1])})' if dc else '')
    F['GUI'] = [re.sub(r'((?:UBND|Ủy\s+ban\s+nhân\s+dân))\s+(?:tỉnh|TP|thành\s+phố)\s*(?:,|và)\s*(?:TP|thành\s+phố|tỉnh)(?=\W*$|\s*[,;]|\s+trực\s)', r'\1 các tỉnh, thành phố', x) for x in F['GUI']]      # "CT UBND tỉnh, TP"
    if loai in ('Công điện', 'Công văn') and any(re.search(r'(?:UBND|nhân\s+dân)\s+các\s+tỉnh,\s+(?:TP|thành\s+phố)', x) for x in F['GUI']): P = [{**p, 't': re.sub(r'^(\W*(?:(?:CT|Chủ\s+tịch)\s+)?(?:UBND|Ủy\s+ban\s+nhân\s+dân))\s+(?:các\s+)?tỉnh(?:\s*,\s*(?:TP|thành\s+phố))?\s*:', r'\1 các tỉnh, thành phố:', p['t'])} if n in 'VM' else p for p, n in zip(P, N)]
    if loai in ('Công điện', 'Công văn'):                                              # "Bình Phước nghiên cứu, tiếp thu …" mà gửi UBND tỉnh Bình Phước: ghi đủ tên cơ quan
        ub_ = {m[2]: m[1] for m in re.finditer(r'(?:UBND|Ủy\s+ban\s+nhân\s+dân)\s+((?:tỉnh|TP\.?|thành\s+phố)\s+)?(' + '|'.join(sorted(map(re.escape, _tinh_that()), key=len, reverse=True)) + r')(?![\wÀ-ỹ])', _gon(' ; '.join(F.get('GUI') or []) + ' ; ' + y))}
        for k, p in enumerate(P):
            g = re.match(r'(\W*(?:\d{1,2}[).]\s*)?)(?:(tỉnh|TP\.?|thành\s+phố)\s+)?(' + '|'.join(map(re.escape, ub_)) + r')(?=\s+[a-zà-ỹđ]|\s*:)(?!\s+(?:là|có|đã|đang|vừa|xảy|nằm)\s)', p['t'], re.I) if ub_ and N[k] == 'V' else None
            if g and g[3] in ub_: import dung_than as DT; P[k] = {**p, 't': g[1] + 'UBND ' + ('thành phố ' if g[3] in DT._TPTW else 'tỉnh ') + g[3] + p['t'][g.end():]}
    da_ = re.search(r'(?<![\wÀ-ỹ])[Dd]ự\s+án\s+([' + HOA + r'"“].{10,160})$', _gon(trich_yeu or '').rstrip(' .'))
    for k, p in enumerate(P):                                                        # "chuyển đất lúa cho dự án thủy lợi nói trên": tên dự án ở trích yếu
        g = re.search(r'(?<![\wÀ-ỹ])[Dd]ự\s+án\s+([^,.;:()]{2,40}?)\s+nói\s+trên', p['t']) if da_ and N[k] == 'B' and k <= 4 else None
        if g and g[1].lower() in da_[1].lower(): P[k] = {**p, 't': p['t'][:g.start()] + 'dự án ' + da_[1] + p['t'][g.end():]}
    if loai != 'Thông báo' and F.get('GUI'): ra.append('- Kính gửi: ' + re.sub(r'^(?:đ/c|đồng\s+chí)\s+(?=Bộ|BT|Chủ|CT)', '', re.sub(r'(?<![\wÀ-ỹ])BT(?=\s*(?:,|Bộ|B[A-ZĐ]))', 'Bộ trưởng', ', '.join(F['GUI']))) + '.')
    if loai == 'Thông báo':
        hai = re.search(r'(?:trong\s+)?(?:hai|2)?\s*(?:ngày\s+)?(\d{1,2})\s*(?:và|-|–|,)\s*(\d{1,2}/\d{1,2}/\d{4})', F.get('NGAY') or '') or re.search(r'(?:hai|2)\s+ngày\s+(\d{1,2})\s*(?:và|-|–)\s*(\d{1,2}/\d{1,2}/\d{4})', y)
        if hai: F['NGAY'] = f'trong hai ngày {hai[1]} và {hai[2]}'
        if F.get('NGAY') and not re.search(r'sáng|chiều|tối', F['NGAY'], re.I) and (g := re.search(r'(?<![\wÀ-ỹ])(sáng|chiều|tối)\s+(?:(?:ngày|hôm)\s+)?' + re.escape(re.sub(r'^\D+', '', F['NGAY'])), ' '.join(p['t'] for p, n in zip(P, N) if n in 'HDG'), re.I)): F['NGAY'] = g[0]
        ng = None if hai else re.search(r'(?:(sáng|chiều|tối)\s+)?(?:(?:ngày|hôm)\s+)?(\d{1,2}/\d{1,2}(?:/\d{4})?)$', F.get('NGAY') or '', re.I); h = [x for x in ((ng[1].lower() + ' ' if ng[1] else 'ngày ') + ng[2] if ng else F.get('NGAY') or '', f"tại {F['NOI']}" if F.get('NOI') and not re.match(r'(?:tại|ở)\s', F['NOI']) else F.get('NOI') or '') if x]
        bc = [k for k, p in enumerate(P) if N[k] in 'BVH' and len(p['t'].split()) <= 9 and re.fullmatch(r'\W*[^,;:.]{2,50}?\s+(?:đã\s+)?(?:báo\s+cáo|b/c)(?:\s+(?:tình\s+hình|dự\s+thảo|tóm\s+tắt|chung))?\s*[.]?', _gon(p['t'])) and not re.search(r'(?<![\wÀ-ỹ])(?:phải|cần|để|trước|sẽ|và(?=\s+(?:báo|b/c)))(?![\wÀ-ỹ])', p['t'])][:1]      # "KHĐT báo cáo": lời dẫn, không phải kết luận
        if not bc:                                                                   # "BCA báo cáo tiến độ Dự án …; có ý kiến BTP, BTTTT": điều đã nghe tại cuộc họp, thuộc câu "Sau khi nghe …"
            dau_ = next((k for k, p in enumerate(P) if N[k] in 'BVM'), None); g = re.match(r'\W*((?:Bộ|B[A-ZĐ&]{1,8}|UBND|Ủy|Tập|Tổng|EVN|PVN|Ngân|NHNN|VPCP|Ban|Sở)(?![a-zà-ỹ])[^,;:.]{0,60}?)\s+(?:đã\s+)?(?:báo\s+cáo|b/c)\s+(?:về\s+)?(?:tiến\s+độ|tình\s+hình|kết\s+quả|việc|dự\s+thảo|phương\s+án|nội\s+dung|công\s+tác|quá\s+trình)(?![\wÀ-ỹ])', _gon(P[dau_]['t'])) if dau_ is not None and N[dau_] == 'B' and any(n in 'BV' for n in N[dau_ + 1:]) else None
            if g and not re.search(r'(?<![\wÀ-ỹ])(?:trước|chậm\s+nhất|hằng|hàng|TTg|Thủ\s+tướng|phải|cần|sẽ|nhưng|tuy|còn)(?![\wÀ-ỹ])', P[dau_]['t']) and P[dau_]['t'].count(';') <= 1: bc = [dau_]; P = list(P); P[dau_] = {**P[dau_], 'bao_': True}
        N = list(N)
        for k in bc: N[k] = 'H'; h.append(''); h[-1:] = []
        if h or bc: ra.append('- Họp ' + ', '.join(h) + ''.join('; ' + re.sub(r'\s*[.]$', '', _bo_dau(re.sub(r'\s+đã(?=\s+báo)', '', re.sub(r'(?<!để )b/c', 'báo cáo', _gon(P[k]['t']))))) for k in bc) + '.')
        P2_, N2_ = [], []
        for k, (p, n) in enumerate(zip(P, N)):
            g = re.match(r'(.*?(?<![\wÀ-ỹ])(?:chủ\s+trì|họp)[^;.]{0,30})\s*[;.]\s*((?:cùng\s+|tham\s+)?[Dd]ự(?:\s+họp)?\s*:\s*\S.+)$', p['t'], re.S) if n == 'H' else None
            if g: P2_ += [{**p, 't': g[1].strip()}, {**p, 't': _hoa(g[2])}]; N2_ += ['H', 'H']; continue
            if n in 'HBV' and k < 6 and re.match(r'Có\s+(?:mặt\s+)?(?:BT|Bộ\s+trưởng|Thứ\s+trưởng|[Ll]ãnh\s+đạo|[Đđ]ại\s+diện|LĐ)\s', p['t']) and not any(_DU_RO.match(q['t']) for q in P): P2_.append({**p, 't': 'Dự: ' + re.sub(r'^Có\s+(?:mặt\s+)?', '', p['t'])}); N2_.append('H'); continue
            P2_.append(p); N2_.append(n)
        P, N = P2_, N2_
        if not bc and ra and ra[-1].startswith('- Họp ') and 'báo cáo' not in ra[-1]:
            g = next((g for p, n in zip(P, N) if n == 'H' and _DU_RO.match(p['t']) and (g := re.search(r'((?:Bộ|B[A-ZĐ]{2,}|UBND|VPCP|Sở)(?:\s[^,;():]{1,45}?)?)\s*\((?:báo\s+cáo|b/c|người\s+báo\s+cáo)\)', p['t']))), None)
            if g: ra[-1] = ra[-1].rstrip('.') + '; ' + re.sub(r'^.*\s(?=Bộ\s)', '', g[1]) + ' báo cáo.'; bc = [-1]
        for p in P: p['t'] = re.sub(r'\s*\((?:báo\s+cáo|b/c|người\s+báo\s+cáo)\)', '', p['t']) if _DU_RO.match(p['t']) else p['t']
        ro = [x for p, n in zip(P, N) if n == 'H' for x in [_DU_RO.sub('', _gon(p['t']))] if x and x != _gon(p['t'])]
        yh = ' '.join(p['t'] for p, n in zip(P, N) if n in 'HDG'); F['DU'] = '; '.join(x for x in re.split(r'\s*;\s*', F.get('DU') or '') if x and (_co_that(re.sub(r'\s*\([^)]*\)', '', x), yh) or ' ' + _chu(x) + ' ' in ' ' + _chu(yh) + ' '))      # "Bộ Tài chính với Bộ Văn hóa rà quy định" là việc giao, không phải người dự
        F['DU'] = '; '.join(x for x in re.split(r'\s*;\s*', re.sub(r'\s+có\s+mặt(?=\s*(?:;|$))', '', F['DU'])) if x and not re.search(r'(?<![\wÀ-ỹ])ký(?:\s+thay)?(?![\wÀ-ỹ])', x))
        if not F['DU']:                                                              # "PTTg X chủ trì, có hai Phó Trưởng Ban là Bộ trưởng A và Thứ trưởng B"
            g = next((g for p, n in zip(P, N) if n == 'H' and (g := re.search(r'chủ\s+trì,?\s+(?:cùng\s+)?có\s+(?:(?:hai|ba|các)\s+)?(Phó\s+Trưởng\s+[Bb]an\s+là\s+)?((?:Bộ\s+trưởng|Thứ\s+trưởng|[Ll]ãnh\s+đạo|[Đđ]ại\s+diện|Chủ\s+tịch)[^.;]{5,400})', p['t']))), None)
            if g: F['DU'] = ('các Phó Trưởng Ban: ' if g[1] else '') + g[2].strip(' ,')
        if ro: F['DU'] = '; '.join(x.strip(' .;') for x in ro)      # đề có dòng "Dự: …": lấy nguyên dòng ấy, không dùng bản mô hình chép lại
        if not bc and ra and ra[-1].startswith('- Họp ') and 'báo cáo' not in ra[-1]:
            g = next((g for p, n in zip(P, N) if n in 'HDG' and (g := re.search(r'(?:^|[.;,]\s*)((?:Bộ|B[A-ZĐ]{2,}|UBND|VPCP|Sở)(?:\s[^.;,:]{0,45}?)?)\s+(?:trình\s+bày\s+)?(?:báo\s+cáo|b/c)\s*(?=[;.,]|$)', p['t']))), None)
            if g and len(g[1].split()) <= 9: ra[-1] = ra[-1].rstrip('.') + '; ' + _bo_dau(re.sub(r'\s+là\s.*$', '', g[1])) + ' báo cáo.'; bc = [-1]
        ct = _chu(re.sub(r'^.*?' + _CD + r'(?:\s+(?:TT|Thường\s+trực))?(?:\s+(?:CP|Chính\s+phủ))?\s*', '', F.get('YKIEN') or (re.search(r'của\s+(' + _CD + r'(?:\s+(?:TT|Thường\s+trực))?(?:\s+(?:CP|Chính\s+phủ))?(?:\s+[' + HOA + r'][a-zà-ỹđ]+){2,4})', trich_yeu or '') or [''] * 2)[1])); nhom = []
        for x in re.split(r'\s*;\s*', F.get('DU') or ''):
            g = re.match(r'((?:Bộ|B[A-ZĐ]|UBND|VPCP|Sở|Ủy)[^,;:]{0,50}?)(?:\s+là\s+[^,;:]{3,50}?)?\s+(?:b/c|báo\s+cáo)\W*$', x)
            if g and not bc and ra and ra[-1].startswith('- Họp '): ra[-1] = ra[-1].rstrip('.') + '; ' + g[1] + ' báo cáo.'
            elif g or ct and len(ct.split()) >= 2 and re.match(r'\W*' + _CD, x) and _chu(x).endswith(ct) and len(x.split()) <= 10: continue
            elif x: nhom.append(x)
        cu = F.get('DU') or ''; F['DU'] = '; '.join(nhom)
        du, le = hop_thieu(P, N, {**F, 'DU': cu}, trich_yeu); du = [x for x in du if not re.search(r'(?<![\wÀ-ỹ])chủ\s+trì(?![\wÀ-ỹ])', x)]; F['DU'] = '; '.join(x for x in re.split(r'\s*;\s*', F.get('DU') or '') if x and not re.search(r'\schủ\s+trì$', x)); du = [x for x in [re.sub(r'\s*;\s*', '; ', _DU.sub('', F.get('DU') or '')).strip(' .;')] + du if x]
        du = [re.sub(r'^(.{3,300}?)\s+cử\s+(lãnh\s+đạo|đại\s+diện)(?:\s+(?:dự|tham\s+dự|tới|đến)(?:\s+họp)?)?$', lambda m: _gon(m[2]) + ' ' + (m[1][:1].lower() + m[1][1:] if re.match(r'(?:Các|Một|Hai)\s', m[1]) else m[1]), z) for x in du for z in re.split(r'\s*;\s*', x)]      # "Bộ Tài chính, Bộ Tư pháp cử đại diện"
        if du: ra.append('- Dự: ' + '; '.join(du) + '.')
        ra += ['- ' + x.rstrip(' ;,.') + '.' for x in le]
    _co_viec = lambda t: re.sub(r'^(.{3,60}?)\s+có\s+(?:\d+|mấy|hai|ba|bốn|năm|sáu|các)\s+(?:việc|nhiệm\s+vụ|ý|đầu\s+việc)(?:\s+(?:sau|này|phải\s+làm))?\s*:?$', r'\1:', t)      # "Bộ Y tế có 5 việc" là đề mục "Bộ Y tế:"
    P0, N0 = P, list(N); P, N, T = nhan_ngoac(P, list(N), [_co_viec(du_ten(bo_mui_ten(_gon(p['t'])), y + '\n' + (trich_yeu or ''))) for p in P], F)
    if loai == 'Công điện' and 'Thủ tướng' not in cq and not re.search(_CD + r'(?:\s+(?:TT|Thường\s+trực|CP|Chính\s+phủ))*\s+[' + HOA + r']', F.get('YKIEN') or ''):      # "công điện của VPCP truyền đạt yêu cầu của TTg X"
        g = re.search(r'(?:truyền\s+đạt|chuyển|nêu|thông\s+báo|báo|theo|triển\s+khai)\s+(?:lại\s+)?(?:ý(?:\s+kiến)?(?:\s+chỉ\s+đạo)?|yêu\s+cầu|chỉ\s+đạo|lệnh)(?:\s+của)?\s+(' + _CD + r'(?:\s+(?:TT|Thường\s+trực|CP|Chính\s+phủ))*(?:\s+[' + HOA + r'][a-zà-ỹđ]+){0,4})', y) or re.search(r'(?:^|[.\n])\W*Người\s+(?:chỉ\s+đạo|cho\s+ý\s+kiến|giao\s+việc)\s*[:>–]\s*(' + _CD + r'[^.;,\n]{0,60})', y)
        if g: F['YKIEN'] = _gon(g[1])
    if loai == 'Công văn' and not F.get('YKIEN') and 'Văn phòng Chính phủ' in cq:      # "TTg Nguyễn Văn A giao 2 Bộ: Công Thương, NN&PTNT": người giao là người cho ý kiến
        g = {_gon(m[1]) for m in re.finditer(r'(?<![\wÀ-ỹ])(' + _CD + r'(?:\s+(?:TT|Thường\s+trực|CP|Chính\s+phủ))*(?:\s+[' + HOA + r'][a-zà-ỹđ]+){2,4})\s+(?:đã\s+)?(?:giao|yêu\s+cầu|chỉ\s+đạo|đồng\s+ý)\s+(?:cho\s+)?(?:\d+\s+|hai\s+|ba\s+|các\s+)?(?:[Bb]ộ|UBND|tỉnh|B[A-ZĐ])', y)}
        if len(g) == 1: F['YKIEN'] = g.pop()
    P, N, T = nhan_dong(P, N, T, F, loai, y, trich_yeu)
    if loai == 'Công văn' and F.get('YKIEN'):                                        # "PTTg X đồng ý hết kiến nghị của Bộ A ở VB 139/…": là ý kiến, không phải bối cảnh
        for k in range(len(P)):
            g = N[k] in 'BV' and re.match(r'\W*' + _CD + r'[^.;:,]{0,60}?\s+(?:đã\s+)?((?:đồng\s+ý|nhất\s+trí|chấp\s+thuận)\s+\S.*)$', T[k], re.S)
            if not g: continue
            T[k], N[k] = _hoa(g[1]), 'V'
            v = re.search(r'(?:kiến\s+nghị|đề\s+nghị|đề\s+xuất|ý\s+kiến|báo\s+cáo)[^.;:,]{0,20}?\s+(?:của\s+)?((?:Bộ|B[A-ZĐ]|UBND|Ủy|Sở|tỉnh|Tập|Tổng|Ngân)[^.;:\d]{0,60}?)\s+(?:ở|tại|trong|nêu\s+(?:ở|tại|trong))\s+(?:(?:VB|CV|TTr|BC|[Vv]ăn\s+bản|[Cc]ông\s+văn|[Tt]ờ\s+trình|[Bb]áo\s+cáo)\s+(?:số\s+)?)?(\d{1,5}/[A-ZĐ][\w&Đ-]*)\s*[,(]?\s*(?:ngày\s+)?(\d{1,2}/\d{1,2}/\d{4})', T[k])
            if v and 'B' not in N: P, N, T = [{**P[k], 'dong': -1}] + list(P), ['B'] + list(N), [f"Xét kiến nghị của {v[1]} tại {'Tờ trình' if '/TTr' in v[2] else 'Báo cáo' if re.search(r'/BC(?![A-ZĐ])', v[2]) else 'Công văn'} số {v[2]} ngày {v[3]}."] + T
            break
    if loai != 'Thông báo':
        for k in range(len(P)):                                                      # tiêu đề: cả nhóm là bối cảnh thì đi cùng bối cảnh, còn không thì cả nhóm là việc giao
            if N[k] != 'M': continue
            nhom = []; j = k + 1
            while j < len(P) and N[j] != 'M': nhom.append(j); j += 1
            nd = [N[j] for j in nhom if N[j] not in 'DG']
            if nd and all(n == 'B' for n in nd[:2]): N[k] = 'B'
            elif 'V' in nd[:2]:
                for j in nhom: N[j] = 'V' if N[j] == 'B' else N[j]
        for k in range(1, len(P)):                                                   # "Đây là thứ đụng thẳng tới sức khỏe dân" ngay sau câu kể sự việc: vẫn là bối cảnh
            if N[k] == 'V' and all(n in 'BDGH' for n in N[:k]) and 'B' in N[:k] and re.match(r'(?:Đây|Điều\s+này|Việc\s+này|Vụ\s+này)\s+(?:là|gây|làm|ảnh\s+hưởng|đe\s+dọa|đụng)', T[k]) and not _CO_VIEC.search(T[k]): N[k] = 'B'
        dau_v = next((k for k, n in enumerate(N) if n in 'VM'), len(N))
        for k in range(dau_v + 1, len(P)):                                           # bối cảnh nằm sau việc giao: giữ đúng chỗ, trừ câu nói có văn bản gửi đến
            if N[k] == 'B' and not (_co_ma(T[k]) and re.search(r'(?<![\wÀ-ỹ])(?:có|gửi|trình)\s+(?:\S+\s+){0,3}?(?:VB|CV|TTr|BC|công\s+văn|văn\s+bản|tờ\s+trình|báo\s+cáo|đơn)(?![\wÀ-ỹ])', T[k], re.I) and not re.search(r'chủ\s+trì|phối\s+hợp|yêu\s+cầu', T[k])): N[k] = 'V'
    if F.get('YKIEN') and loai != 'Thông báo':                                       # "nhớ ghi thêm chức Chủ tịch UBQG phòng, chống AIDS …"
        g = next((g for p, n in zip(P0, N0) if (g := re.search(r'(?:ghi|nêu|viết)\s+(?:(?:thêm|cả|đủ|rõ|kèm)\s+){0,3}(?:cả\s+)?chức\s+(?:danh\s+|vụ\s+)?(?:là\s+)?((?:Chủ\s+tịch|Trưởng|Phó|Bí\s+thư|Tổ\s+trưởng|Ủy\s+viên)[^.;\n]{5,140})', p.get('goc') or p['t']))), None)
        if g and _chu(g[1]) not in _chu(F['YKIEN']): F['YKIEN'] = F['YKIEN'].rstrip(' ,.') + ', ' + g[1].strip(' ,.') + ','
        for k, t in enumerate(T):
            if N[k] in 'BVM' and re.fullmatch(r'\W*' + _CD + r'[^.;:,]{0,60}?\s+(?:đã\s+)?(?:cho|có)\s+ý\s+kiến(?:\s*:\s*giao\s+[^.;:,]{2,30}|(?:\s+(?:về|gồm|như\s+sau|ở))?\s*:?\s*(?:\d|hai|ba|bốn|năm)\s+(?:điểm|việc|ý|nội\s+dung|vấn\s+đề))?\W*', t.split(', nhớ')[0]) and any(n == 'V' for n in N[k + 1:]): T[k] = ''      # câu này đã có ở "… có ý kiến như sau:"
    if loai == 'Công điện':                                                          # "Mở đầu có lời thăm hỏi, chia buồn với gia đình nạn nhân": người giao dặn, nhưng công điện phải có câu ấy
        for k, p in enumerate(P):
            g = re.fullmatch(r'\W*(?:(?:(?:Công\s+điện|CĐ|Văn\s+bản|Bài|Phần|Đoạn)(?:\s+này)?\s+)?(?:nhớ\s+)?(?:mở\s+đầu|đầu\s+(?:công\s+điện|bài|văn\s+bản))\s*(?:phải\s+)?(?:có|bằng|là|thêm|ghi|:|,)?\s*(?:câu\s+|lời\s+)?|(?:nhớ\s+)?(?:có|thêm|gửi|ghi)\s+(?:câu\s+|lời\s+))((?:thăm\s+hỏi|chia\s+buồn)(?!\s*:)[^.;:]{0,90})\W*', _gon(p.get('goc') or p['t']), re.I) if N[k] in 'DGBVH' else None
            if not g: continue
            h = re.search(r'(' + _CD + r'(?:\s+(?:TT|Thường\s+trực|CP|Chính\s+phủ))*(?:\s+[' + HOA + r'][a-zà-ỹđ]+){2,4})\s*[(,]?\s*thay\s+mặt\s+([^).;:]{5,60}?)\s*(?:\)|[.;:,]?\s*(?:gửi|giao|chỉ|yêu|\n|$))', y)
            N[k] = 'B'; T[k] = (f'{h[1]} thay mặt {_gon(h[2]).strip(" ,")} ' if h else 'Thủ tướng Chính phủ ' if 'Thủ tướng' in cq else (F['YKIEN'] + ' ' if F.get('YKIEN') else 'Lãnh đạo Chính phủ ')) + 'gửi lời ' + g[1].strip(' ,'); P[k] = {**p, 'goc': None}
    for k in range(1, len(P)):                                                       # "Văn bản đến: Công ty CP ô tô TMT, văn bản số 14/TMT ngày 11/01." rồi "TMT đề xuất …": một câu
        g = re.match(r'\W*(?:(?:Văn\s+bản|VB|Đơn|Công\s+văn)\s+đến\s*:\s*)?((?:Công\s+ty|Cty|Tập\s+đoàn|Tổng|Hiệp\s+hội|Bộ|B[A-ZĐ]|UBND|Ủy|Sở)[^,:;]{1,90}),\s*((?:văn\s+bản|VB|công\s+văn|CV|tờ\s+trình|TTr|đơn|báo\s+cáo|BC)\s+(?:số\s+)?\d\S*(?:\s*,?\s*ngày\s+[\d/]+)?)\W*$', T[k - 1]) if N[k] == 'B' == N[k - 1] else None
        h = re.match(r'\W*([^,:;]{2,60}?)\s+((?:đề\s+xuất|đề\s+nghị|kiến\s+nghị|xin|muốn|phản\s+ánh|cho\s+biết|nêu|trình\s+bày|báo\s+cáo)\s.+)$', T[k], re.S) if g else None
        if h and ' ' + _mo(h[1]).split(' ', 1)[-1] + ' ' in ' ' + _mo(g[1]) + ' ': T[k - 1] = f'{g[1]} có {g[2]} {h[2]}'; T[k] = ''
    for k in range(1, len(P)):                                                       # "Gửi kèm bản chụp văn bản của TMT", "Gửi kèm bản chụp bài báo"
        if loai == 'Thông báo' or N[k] not in 'DGHB' or not re.fullmatch(r'\W*(?:(?:gửi|đính|có)?\s*kèm\s+(?:theo\s+)?(?:cả\s+)?bản\s+(?:chụp|sao)|bản\s+(?:chụp|sao)\s+(?:gửi\s+)?kèm)\s+(?:văn\s+bản|công\s+văn|đơn|bài\s+báo|bài\s+viết|bài)(?:\s+(?:của\s+[^.;:]{2,40}|này|trên|đó))?\W*', T[k], re.I): continue
        j = next((j for j in range(k - 1, -1, -1) if N[j] == 'B' and T[j] and (_co_ma(T[j]) or re.search(r'(?<![\wÀ-ỹ])(?:bài|báo|đơn)(?![\wÀ-ỹ])', T[j], re.I) and re.search(r'\d{1,2}/\d{1,2}', T[j]))), None)
        if j is not None and 'gửi kèm' not in T[j]: T[j] = T[j].rstrip(' .;,') + ' (bản chụp gửi kèm)'; T[k] = ''; N[k] = 'D'
    for k in range(1, len(P)):                                                       # "Cty A có 2 VB: số 45/CV-HB …" rồi "Nội dung: báo cáo giải pháp …": một câu
        g = re.match(r'\W*(?:Nội\s+dung(?:\s+(?:đơn|văn\s+bản|VB|báo\s+cáo|kiến\s+nghị))?|(?:Đơn|VB|Văn\s+bản)\s+(?:nói\s+gì|nói|nêu))\s*:\s*(\S[^:]{8,})$', T[k]) if loai != 'Thông báo' and N[k] in 'BV' and N[k - 1] == 'B' and _co_ma(T[k - 1]) else None
        if g and not re.search(r'\s(?:về|đề\s+nghị|kiến\s+nghị|xin)\s', T[k - 1]) and not _co_ma(g[1]) and len(g[1]) < 200: T[k - 1] = T[k - 1].rstrip(' .;,') + ' về việc ' + (g[1] if re.match(r'[' + HOA + r']\S*\s+[' + HOA + r']|[' + HOA + r']{2}', g[1]) else g[1][:1].lower() + g[1][1:]).rstrip(' .;,'); T[k] = ''
    for k, p in enumerate(P):                                                        # "Gửi kèm bản chụp." sau dòng nêu văn bản đến
        if k > 1 and loai != 'Thông báo' and N[k] in 'DGHBV' and not T[k - 1] and N[k - 2] == 'B' and _co_ma(T[k - 2]) and re.fullmatch(r'\W*(?:(?:gửi|đính|có)?\s*kèm\s+(?:theo\s+)?(?:cả\s+)?bản\s+(?:chụp|sao)(?:\s+gửi\s+kèm(?:\s+theo)?)?|bản\s+(?:chụp|sao)\s+gửi\s+kèm(?:\s+theo)?|(?:sao|chụp)\s+gửi\s+kèm)\W*', T[k], re.I): T[k - 2] = T[k - 2].rstrip(' .;,') + ' (bản chụp gửi kèm)'; T[k] = ''; continue
        if loai != 'Thông báo' and N[k] in 'DGH' and k and N[k - 1] == 'B' and _co_ma(T[k - 1]) and re.fullmatch(r'\W*(?:(?:Hồ\s+sơ|Tài\s+liệu|Văn\s+bản|Tờ\s+trình|Đơn)\s+(?:được\s+)?(?:gửi|đính|có)?\s*kèm(?:\s+theo)?(?:\s+(?:công\s+văn|CV|văn\s+bản))?(?:\s+này)?|(?:gửi|đính|có|kèm)?\s*kèm\s+(?:theo\s+)?(?:cả\s+)?(?:bản\s+(?:chụp|sao|photo|phô\s*tô)|CV|công\s+văn)(?:\s+(?:theo|CV|công\s+văn|văn\s+bản))?(?:\s+(?:này|đó|ấy))?|(?:bản\s+)?(?:sao|chụp)\s+(?:gửi\s+)?kèm(?:\s+theo)?(?:\s+(?:công\s+văn|CV)(?:\s+này)?)?)\W*', T[k], re.I): T[k - 1] = T[k - 1].rstrip(' .;,') + (' (hồ sơ gửi kèm)' if re.match(r'\W*(?:Hồ\s+sơ|Tài\s+liệu)', T[k]) else ' (bản chụp gửi kèm)')
    for k, t in enumerate(T):                                                        # "Thủ tướng xem tin rồi, giao hai bộ là X với Y cùng nghiên cứu": chỉ giữ phần giao việc
        if N[k] != 'V' or loai == 'Thông báo': continue
        g = re.match(r'(' + _CD + r'(?:\s+(?:TT|Thường\s+trực|CP|Chính\s+phủ))*(?:\s+[' + HOA + r'][a-zà-ỹđ]+){0,4})\s+(?:đã\s+)?(?:xem|đọc|nắm|nghe|biết)(?:\s[^,.;:]{0,30}?)?\s*,\s*(?:và\s+)?(?=giao\s)', t)
        if g and loai == 'Công văn': F['YKIEN'] = F.get('YKIEN') or g[1]; t = _hoa(t[g.end():])
        T[k] = ten_hai_bo(t)
    dan_san = False
    for k, t in enumerate(T):                                                        # "PTTg X đã đọc báo cáo … và giao:", "PTTg X có ý kiến như sau:"
        if loai == 'Công văn' and N[k] in 'BVM' and re.match(r'\W*(?:Ý\s+kiến\s+(?:của\s+)?)?' + _CD, t) and re.search(r'(?:giao|chỉ\s+đạo|yêu\s+cầu|ý\s+kiến|\sý|dặn|kết\s+luận)(?:\s+(?:như\s+sau|thế\s+này|chỉ\s+đạo))?\s*:$', t):
            g = re.match(r'(.*?\s(?:đã\s+)?(?:đọc|xem|nghiên\s+cứu|nhận|nghe)\s.*?)\s*(?:,|và|rồi)?\s*(?:đã\s+)?(?:giao|chỉ\s+đạo|yêu\s+cầu|(?:cho|có)\s+ý\s+kiến)[^:]*:$', t)
            if g and k <= dau_v: T[k], N[k] = g[1].rstrip(' ,;') + '.', 'B'
            elif F.get('YKIEN'): N[k] = 'D'
        if loai == 'Công điện' and N[k] in 'BVM' and re.match(r'\W*' + _CD, t) and re.search(r'chia\s+buồn|thăm\s+hỏi', t) and re.search(r'[;,]\s*(?:và\s+|đồng\s+thời\s+)?(?:chỉ\s+đạo|yêu\s+cầu|giao)\s*:$', t) and k + 1 < len(T):      # "PTTg X thay mặt … chia buồn …; chỉ đạo:": lời chia buồn là bối cảnh, câu dẫn việc giao đứng riêng
            T[k] = re.sub(r'\s*[;,]\s*(?:và\s+|đồng\s+thời\s+)?(?:chỉ\s+đạo|yêu\s+cầu|giao)\s*:$', '.', t); N[k] = 'B'; continue
        if loai == 'Công điện' and N[k] in 'BVM' and re.match(r'\W*' + _CD, t) and re.search(r'(?:chỉ\s+đạo|yêu\s+cầu|ý\s+kiến)[^.:;]{0,20}:$', t): dan_san = True
    khoi = []                                                                        # gộp các câu liền nhau của một dòng
    dem = {}
    for k, p in enumerate(P): dem[p['dong']] = dem.get(p['dong'], 0) + (N[k] == 'V')
    for k, p in enumerate(P):
        n, t = N[k], T[k]
        if not t or n in 'BV' and k + 1 < len(P) and _CAU_DAN_Y.match(t): continue
        t = re.sub(r'^(.{5,60}?)\s+thì\s+(?:mình\s+|ta\s+|nhớ\s+)?(?:dùng|ghi|viết)\s+(?:chữ|từ|là)\s+["“]?đề\s+nghị["”]?\s*,\s*', r'Đề nghị \1 ', t)
        if n in 'DGH' or (loai == 'Công văn' and F.get('YKIEN') and re.fullmatch(r'\W*Ý\s+kiến\s+(?:chỉ\s+đạo\s+)?(?:của\s+)?' + _CD + r'[^.;:,]{0,50}[.;:]?', t)): continue
        if khoi and n == khoi[-1]['n'] and n in 'BV' and p['dong'] == khoi[-1]['dong'] and not p.get('lk') and (n == 'B' or dem[p['dong']] <= 4) and not _THU_TU.match(t) and not re.match(r'(?:Đồng\s+ý|Nhất\s+trí|Chấp\s+thuận)\s', khoi[-1]['t']) and not (n == 'V' and not p.get('kieu') and not khoi[-1]['kieu'] and dem[p['dong']] >= 3 and _DAU_CQ.match(t)): khoi[-1]['t'] = khoi[-1]['t'].rstrip(' ;,') + (' ' if re.search(r'[.:;?!]$', khoi[-1]['t'].rstrip()) else '. ') + _hoa(t); continue
        khoi.append({'n': n, 't': _hoa(_THU_TU.sub('', t)) if n == 'V' else t, 'dong': p['dong'], 'cap': p['cap'], 'lk': p.get('lk'), 'kieu': p.get('kieu'), 'het': p.get('het')})
    k3 = []
    for x in khoi:                                                                   # "TTg X giao 2 Bộ: Công Thương, NN&PTNT" rồi "Việc: theo dõi, xử lý …": một việc, đủ người làm
        g = k3 and x['n'] == 'V' and k3[-1]['n'] == 'V' and re.fullmatch(r'\W*(?:' + _CD + r'[^:;,.]{0,40}?\s+)?[Gg]iao\s+(?:cho\s+)?(?:(?:\d|hai|ba|bốn|các)\s+)?([Bb]ộ|UBND|[Ss]ở)\s*:?\s+([^.;:]{3,120}?)\W*', k3[-1]['t'])
        if g and not _CO_VIEC.search(g[2]) and all(1 <= len(z.split()) <= 7 for z in re.split(r'\s*,\s*|\s+và\s+', g[2])):
            v = bo_nhan_dau(re.sub(r'^(?:Việc|Nhiệm\s+vụ|Yêu\s+cầu)\s*:\s*', '', x['t'])); X = [z for z in re.split(r'\s*,\s*(?!Thể\s+thao)|\s+và\s+(?=(?:Bộ|B?[A-ZĐ&]{2,}))', g[2]) if z]; k3[-1]['t'] = ', '.join(z if re.match(r'(?:Bộ|B[A-ZĐ]{2,}|UBND|Sở)', z) else g[1][:1].upper() + g[1][1:] + ' ' + z for z in X) + ': ' + v[:1].lower() + v[1:]; continue
        k3.append(x)
    khoi = k3
    if loai != 'Thông báo':                                                          # "Trong hồ sơ đang có:" + các dòng văn bản: một câu bối cảnh
        k2 = []
        for x in khoi:
            if x['n'] == 'B' and (g := re.fullmatch(r'\W*([^:\d]{3,60}?)\s*:\s*(?:(?:CV|TTr|BC|VB)\s+(?:số\s+)?|(?:công\s+văn|văn\s+bản|tờ\s+trình|báo\s+cáo)\s+(?:số\s+)?)?(\d{1,5}/[A-ZĐ][\w&Đ-]*)\s*[,;(]?\s*(?:ngày\s+)?(\d{1,2}/\d{1,2}/\d{4})\)?((?:\s*\([^()]{5,60}\))?)\W*', x['t'], re.I)) and (h := re.fullmatch(r'((?:Bộ|B[A-ZĐ]{2,}|UBND|Ủy|Sở|Tập|Tổng|Ngân|NHNN|VPCP|Thanh)[^,;]{0,50}?)\s+(?:đã\s+)?(?:(có|cho|góp|tham\s+gia)\s+ý(?:\s+kiến)?|(?:trình|gửi|có)|(xin|đề\s+nghị|kiến\s+nghị|đề\s+xuất))', re.sub(r'^Ý\s+kiến\s+(?:góp\s+ý\s+)?(?:của\s+)?((?:Bộ|B[A-ZĐ]|UBND|Ủy|Sở|Tập|Tổng|Ngân|NHNN|Thanh)[^,;]{1,50})$', r'\1 có ý kiến', g[1], flags=re.I), re.I)): x['t'] = ('ý kiến' if h[2] else 'đề nghị') + f" của {du_tinh_mot(h[1], y + ' ' + (trich_yeu or '') + ' ' + ', '.join(F.get('GUI') or []))} tại {'Tờ trình' if '/ttr' in g[2].lower() else 'Báo cáo' if re.search(r'/BC(?![A-ZĐ])', g[2]) else 'Công văn'} số {g[2]} ngày {g[3]}{g[4]}"; x['xet'] = True      # "UBND tỉnh xin: TTr 174/TTr-UBND, 20/10/2020", "Bộ A đã có ý kiến: CV …"
            elif x['n'] == 'B' and g and (h := re.match(r'(?:Việc|Nội\s+dung|Chuyện|Vấn\s+đề)\s+này\s+(?:do\s+|được\s+)?(' + _CD + r'(?:\s+[^,;:]{2,30}?)?)\s+(?:đã\s+)?(giao|chỉ\s+đạo|yêu\s+cầu|cho\s+ý\s+kiến)(?:\s+(?:từ|hồi|năm|hôm)\s[^:]{2,25})?$', g[1])): x['t'] = f"{h[1]} đã {h[2]} việc này tại {'Tờ trình' if '/TTr' in g[2] else 'Thông báo' if '/TB' in g[2] else 'Công văn'} số {g[2]} ngày {g[3]}"
            elif x['n'] == 'B' and g and not re.match(r'(?:(?i:báo\s+cáo|công\s+văn|văn\s+bản|ý\s+kiến|góp\s+ý|tờ\s+trình)\s+(?:của\s+)?)?(?:Bộ|B[A-ZĐ]{1,}|UBND|Ủy|HĐND|Sở|Tập|Tổng|Ngân|NHNN|VPCP|Văn|Thanh|TTCP|Kiểm|KTNN|Tỉnh|tỉnh|Thành|TP|Cục|Ban|Viện|Hiệp|Công\s+ty)', g[1]): pass
            elif x['n'] == 'B' and g: x['t'] = ('Tờ trình' if '/TTr' in g[2] else 'Báo cáo' if re.search(r'/BC(?![A-ZĐ])', g[2]) else 'Công văn') + f' số {g[2]} ngày {g[3]} của ' + du_tinh_mot(re.sub(r'^(?:báo\s+cáo|công\s+văn|văn\s+bản|ý\s+kiến|góp\s+ý|tờ\s+trình)\s+(?:của\s+)?', '', g[1], flags=re.I), y + ' ' + (trich_yeu or '') + ' ' + ', '.join(F.get('GUI') or [])); x['so'] = True      # "Bộ TC: 682/BTC-TCDN, 19/01/2022"
            if x.get('xet'):
                if k2 and k2[-1]['n'] == 'B' and (k2[-1].get('xet') or re.match(r'Xét\s', _xet(k2[-1]['t'])) and x['t'].startswith('ý kiến')): k2[-1]['t'] = (k2[-1]['t'] if k2[-1].get('xet') else _xet(k2[-1]['t'])).rstrip(' .;,') + '; ' + x['t']; k2[-1]['xet'] = True; continue
                x['t'] = 'Xét ' + x['t']; k2.append(x); continue
            if x.get('so') and k2 and k2[-1]['n'] == 'B' and re.fullmatch(r'[^\d:]{0,60}(?:hồ\s+sơ|văn\s+bản|căn\s+cứ|ý\s+kiến|góp\s+ý|đã\s+có)[^\d:]{0,40}:', k2[-1]['t'], re.I): k2[-1]['t'] = 'Xét ' + x['t'].rstrip(' .;,'); k2[-1]['noi'] = True; continue
            if x['n'] == 'B' and k2 and k2[-1]['n'] == 'B' and (k2[-1]['t'].endswith(':') or k2[-1].get('noi')) and (x['cap'] >= k2[-1]['cap']) and len(x['t']) < 160 and x['kieu'] in '-+*•1a' and x['kieu']: k2[-1]['t'] = k2[-1]['t'] + ('' if k2[-1]['t'].endswith(':') else ';') + ' ' + x['t'].rstrip(' .;,'); k2[-1]['noi'] = True; continue
            k2.append(x)
        khoi = k2; ty = set(_mo(re.sub(r'^(?:V/v|Về\s+việc)\s*:?\s*', '', trich_yeu or '')).split())
        khoi = [x for x in khoi if not (x['n'] == 'B' and re.match(r'(?:Việc|Về\s+việc|V/v|Về|Chủ\s+đề|Nội\s+dung)\s*:', x['t']) and ty and not _co_ma(x['t']) and len(set(_mo(x['t']).split()) & ty) >= 0.6 * len(set(_mo(x['t']).split())))]      # nhắc lại trích yếu
    B = [x for x in khoi if x['n'] == 'B'] if loai != 'Thông báo' else []; C = [x for x in khoi if x not in B]
    for x in B: x['t'] = _hoa(bo_nhan_dau(re.sub(r'\s*\((?:không|ko|đừng)\s+(?:nêu|ghi|kể|cần)[^)]*\)', '', x['t'])))
    if B and loai in ('Công văn', 'Công điện'):                                       # "Bối cảnh: KL 18-KL/TW ngày 02/4/2026; cùng ngày CP ban hành các NQ …" → "Thực hiện Kết luận …, cùng ngày Chính phủ …"
        B[0]['t'] = re.sub(r'^((?:KL|Kết\s+luận|NQ|Nghị\s+quyết|CT|Chỉ\s+thị|QĐ|Quyết\s+định)\s+(?:số\s+)?\d\S*(?:\s+ngày\s+[\d/]+)?(?:\s+của\s+[^;,.]{3,60})?)\s*;\s+(cùng\s+ngày|sau\s+đó|ngày\s+\d)', r'Thực hiện \1, \2', B[0]['t'])
    for x in B:                                                                      # "Xét Công văn số … của Bộ A, xin cho ban hành …" → "Xét đề nghị của Bộ A tại Công văn số … về việc ban hành …"
        if loai == 'Công văn': x['t'] = re.sub(r'^(?:Xét\s+|(?:Văn\s+bản|VB)\s+đến\s*:\s*)?((?:Công\s+văn|Tờ\s+trình|[Vv]ăn\s+bản|Báo\s+cáo|CV|VB|TTr|BC)\s+(?:số\s+)?\d\S*(?:\s+ngày\s+[\d/]+)?)\s+của\s+([^,;:]{3,70}),\s*(?:xin|đề\s+nghị|kiến\s+nghị)\s+(?:được\s+)?(?:cho\s+(?:phép\s+)?(?:được\s+)?)?(?=\S)', r'Xét đề nghị của \2 tại \1 về việc ', x['t'])
    if loai == 'Công văn' and len(B) == 1 and B[0].get('xet') and (g := re.match(r'\s*(?:V/v|Về\s+việc)\s*:?\s*(\S.{8,200})$', _gon(trich_yeu or ''))) and ' về ' not in B[0]['t']:      # chỉ có văn bản đến, không câu nào nói về chuyện gì: lấy ở trích yếu
        B[0]['t'] = re.sub(r'(ngày\s+\d{1,2}/\d{1,2}/\d{4})', lambda m: m[1] + ' về việc ' + (g[1] if re.match(r'[' + HOA + r']\S*\s+[' + HOA + r']', g[1]) else g[1][:1].lower() + g[1][1:]).rstrip(' .'), B[0]['t'], count=1)
    if loai == 'Công văn' and (g := re.match(r'\s*(?:V/v|Về\s+việc)\s*:?\s*(\S.{8,200})$', _gon(trich_yeu or ''))) and sum(bool(_co_ma(x['t'])) for x in B) == 1:      # "BNV đề nghị ở Tờ trình 1071/TTr-BNV ngày …" mà không nói đề nghị gì
        for x in B:
            h = re.fullmatch(r'\W*((?:Bộ|B[A-ZĐ]{2,}|UBND|Ủy|Sở|Tập|Tổng|Ngân|NHNN|Thanh|Tỉnh)[^,;:\d]{0,50}?)\s+(?:đã\s+)?(?:đề\s+nghị|đề\s+xuất|kiến\s+nghị|xin(?:\s+ý\s+kiến)?|hỏi(?:\s+ý\s+kiến)?|trình|có\s+đề\s+nghị)\s+(?:ở|tại|trong|theo|bằng)\s+((?:TTr|CV|VB|BC|[Tt]ờ\s+trình|[Cc]ông\s+văn|[Vv]ăn\s+bản|[Bb]áo\s+cáo)\s+(?:số\s+)?\d\S*\s*,?\s*(?:ngày\s+)?\d{1,2}/\d{1,2}/\d{4})\W*', x['t'])
            if h: x['t'] = f"{h[1]} có {h[2]} về việc " + (g[1] if re.match(r'[' + HOA + r']\S*\s+[' + HOA + r']', g[1]) else g[1][:1].lower() + g[1][1:]).rstrip(' .')
            if h: ty_ = set(_mo(g[1]).split()); B = [q for q in B if q is x or re.search(r'\d', q['t']) or len(set(_mo(q['t']).split()) & ty_) < 0.75 * len(set(_mo(q['t']).split()))]; break      # "Hai sự kiện: khánh thành …; lễ thông xe …" chỉ nhắc lại trích yếu
    for x in B: ra.append('- ' + x['t'].rstrip(' ;,') + ('' if x['t'].rstrip()[-1:] in '.:' else '.'))
    if loai == 'Công văn' and F.get('YKIEN') and C: ra.append('- ' + re.sub(r'\s+cho\s+ý\s+kiến$', '', F['YKIEN']) + ' có ý kiến như sau:')      # ranh giới bối cảnh và việc giao, các bước sau khỏi phải đoán
    if (loai == 'Công điện' or loai == 'Công văn' and not F.get('YKIEN') and len(C) >= 2 and all(x['n'] in 'VM' for x in C)) and B and C and not dan_san and re.search(r'Thủ\s+tướng', cq): ra.append('- Thủ tướng Chính phủ yêu cầu:')
    if loai == 'Công điện' and C and not dan_san and not re.search(r'Thủ\s+tướng', cq) and re.match(_CD, F.get('YKIEN') or ''): ra.append('- ' + re.sub(r'\s+cho\s+ý\s+kiến$', '', F['YKIEN']) + ' có ý kiến như sau:')
    muc = None
    for j, x in enumerate(C):
        t = x['t'].rstrip(' ;,')
        if x['n'] == 'M':
            t = re.sub(r'\s*:$', '', re.sub(r'\s*\((?:không|ko)\s+(?:nêu|ghi|kể)[^)]*\)', '', t)); t = re.sub(r',?\s*(?:không|ko)\s+(?:ghi\s+ngày|có\s+hạn|ghi\s+hạn|đặt\s+hạn)$', '', t); muc = None
            if re.search(r'[' + HOA + r']{3,}\s+[' + HOA + r']{2,}', t): t = re.sub('|'.join(sorted((re.escape(x.upper()) for x in _tinh_that()), key=len, reverse=True)), lambda m: next(x for x in _tinh_that() if x.upper() == m[0]), t)
            if _MUC_BO.match(t) or (j + 1 < len(C) and C[j + 1]['n'] == 'M'): continue
            t = re.sub(r'(?<=[\wÀ-ỹ])\s+(?:còn\s+(?:phải|có|cần)|có\s+trách\s+nhiệm)(?:\s+(?:làm|thêm))?$', '', t) if re.match(r'(?:(?:Bộ\s+trưởng|Chủ\s+tịch|BT|CT)\s+)?(?:Bộ|UBND|Ủy|Sở|B[A-ZĐ]|Ngân|NHNN|Thanh|TTCP|VPCP|Văn)', t) else t      # "Bộ VHTTDL còn phải:"
            t = re.sub(r'(?<![\wÀ-ỹ])(\d{1,2}|hai|ba|bốn|năm|sáu)\s+việc$', lambda m: {'2': 'hai', '3': 'ba', '4': 'bốn', '5': 'năm', '6': 'sáu'}.get(m[1], m[1]) + ' nội dung', t)
            ra.append('- ' + t + ':'); muc = x; continue
        t = re.sub(r'\s*\((?:không|ko|đừng)\s+(?:nêu|ghi|kể|cần)[^)]*\)', '', t); t = _hoa(bo_nhan_dau(t))
        if x.get('gop'): continue
        con = muc is not None and (x['cap'] > muc['cap'] or (x['cap'] == muc['cap'] and x['kieu'] != muc['kieu'] and not (muc.get('lk') is not None and not muc['kieu'])) or x['lk'])
        if x.get('het'): con = False      # hết nhóm "Tỉnh, việc 1 …": ý này đứng riêng
        if muc is not None and not con: muc = None
        sau = C[j + 1] if j + 1 < len(C) else None
        if con and sau and sau['n'] == 'V' and sau['lk'] and sau['dong'] == x['dong'] and (t.endswith(':') or not x['lk']):      # "BTP lo khâu thẩm định: (1) …; (2) …" đã nằm dưới một đề mục: giữ liền một ý, không để mất người làm
            L = []
            for q in C[j + 1:]:
                if q['n'] == 'V' and q['lk'] and q['dong'] == x['dong']: L.append(q); q['gop'] = True
                else: break
            t = t.rstrip(' .:') + ': ' + '; '.join(f"({i}) " + q['t'].rstrip(' .;,')[:1].lower() + q['t'].rstrip(' .;,')[1:] for i, q in enumerate(L, 1)); sau = None
        if not con and sau and (sau['n'] == 'V' or loai == 'Thông báo' and sau['n'] == 'B') and (sau['cap'] > x['cap'] or sau['kieu'] != x['kieu'] or sau['lk']) and (t.endswith(':') or re.search(r'(?<![\wÀ-ỹ])(?:\d{1,2}|hai|ba|bốn|năm|mấy|các)\s+(?:việc|ý|điểm|nội\s+dung|nhiệm\s+vụ|yêu\s+cầu|chuyện)(?:\s+(?:sau|này))?\s*[.]?$', t)): ra.append('- ' + t.rstrip(' .:') + ':'); muc = x; continue      # "… xin chủ trương 4 việc." rồi a, b, c, d
        t = re.sub(r'\?\s*/\s*', '? ', t); t = re.sub(r'^(?:Phần|Ý|Mục)\s+(?:đầu(?:\s+tiên)?|một|hai|ba|bốn|cuối|sau|tiếp(?:\s+theo)?|thứ\s+\w+)\s+(?:là|thì|nói)\s+[^.;:]{0,60}[.:]\s+(?=\S.{20})', '', t); t = _hoa(t); ra.append(('  + ' if con else '- ') + t + ('' if t[-1:] in '.:?!' else '.'))
    if loai == 'Thông báo': F['NHAN'] = list(dict.fromkeys((F.get('GUI') or []) + (F.get('NHAN') or [])))      # thông báo không có Kính gửi
    F['NHAN'] = [z for x in F.get('NHAN') or [] for z in (re.split(r'\s*,\s*', x) if re.search(r'(?:dự\s+họp|nói\s+trên|ở\s+trên)\s*,', x) else [x])]
    F['NHAN'] = [z for x in F.get('NHAN') or [] for z in bo_noi_tren(x, ' '.join(x['t'] for x in B), F.get('GUI') or [])]
    if F.get('DU') and any(re.search(r'dự\s+họp$', x, re.I) for x in F.get('NHAN') or []):      # "gửi 5 bộ dự họp": lấy đúng tên trong thành phần dự
        X = [re.sub(r'^(?:(?:lãnh\s+đạo|đại\s+diện|Bộ\s+trưởng|LĐ)\s+)+(?:các\s+(?:[Bb]ộ:?\s+)?)?', '', z).strip(' .:') for z in re.split(r'\s*[;,]\s*', re.sub(r'\([^)]*\)', '', F['DU']))]; X = [z for z in X if 1 < len(z) < 60 and not re.search(r'VPCP|Văn phòng Chính phủ|chuyên gia|\d', z)]; import chuan_yeu_cau as CY; XB = ['Bộ ' + (CY.BO.get(z2) or z2) for z in X if (z2 := re.sub(r'^Bộ\s+', '', z)) in CY.BO or z2 in CY.BO.values()]; F['NHAN'] = [w for x in F['NHAN'] for w in (XB if XB and re.search(r'[Bb]ộ\s+dự\s+họp$', x) else X if X and re.search(r'dự\s+họp$', x, re.I) else [x])]
    if F.get('NHAN'): ra.append('- Nơi nhận thêm: ' + '; '.join(dict.fromkeys(noi_nhan_du(F['NHAN']))) + '.')
    s = '\n'.join(ra); thieu = {x for x in _so(' '.join(p['t'] for p in P)) if re.search(r'[A-ZĐ]', x)} - _so(s)
    for p in P:                                                                      # chốt cuối: số hiệu nào còn rơi thì đưa nguyên mẩu ấy vào
        if not p.get('chac') and thieu & _so(p['t']): ra.insert(1, '- ' + _gon(p['t']).rstrip(' ;,.') + '.'); thieu -= _so(p['t'])
    ra = [re.sub(r'^(\s*[-+]\s+(?:[^:;.]{3,80}:\s+))(?=(?:[Bb]ệnh|[Dd]ịch)\s)', r'\1phòng, chống ', re.sub(r'^(\s*[-+]\s+(?:[^:;.]{3,80}:\s+))(?=(?:[Kk]inh\s+phí|[Nn]guồn\s+vốn)(?:\s+(?:cho|để)\s[^;]{3,80})?\W*$)', r'\1bảo đảm ', x)) if loai != 'Thông báo' or re.match(r'\s*[-+]\s+(?:Bộ|UBND|Ủy|B[A-ZĐ])', x) else x for x in ra]      # "BYT: bệnh lây sang người. BTC: kinh phí."
    ra = [re.sub(r'\((?:có\s+|gửi\s+)?kèm\s+(?:theo\s+)?bản\s+(?:chụp|sao)\)', '(bản chụp gửi kèm)', x) for x in ra]      # "theo Báo cáo 312 (kèm bản chụp)": tài liệu gửi kèm, không phải lời tự nhắc
    sh_ = {}                                                                         # "đã giao tại Thông báo 545" mà đề có "545/TB-VPCP": ghi đủ số hiệu
    for m in re.finditer(r'(?<![\w/])(\d{1,5})/((?:\d{4}/)?[A-ZĐ][\w&Đ-]*)', y + '\n' + (trich_yeu or '')): sh_.setdefault(m[1], set()).add(m[0])
    ra = [re.sub(r'(?<![\wÀ-ỹ])((?:Thông\s+báo|Công\s+văn|Quyết\s+định|Nghị\s+quyết|Chỉ\s+thị|Công\s+điện|Kế\s+hoạch|Nghị\s+định|Thông\s+tư|Tờ\s+trình|[Vv]ăn\s+bản))\s+(?:số\s+)?(\d{1,5})(?![\d/%]|[.,]\d|\s*[-–]\s*\d|\s+(?:ngày|tháng|người|việc|nội|điểm))', lambda m: f'{m[1]} số {next(iter(sh_[m[2]]))}' if len(sh_.get(m[2], ())) == 1 else m[0], x) for x in ra]
    ra = [re.sub(r'((?:(?:[Cc]uộc|[Pp]hiên|[Bb]uổi)\s+họp|(?<!^- )[Hh]ội\s+nghị))\s+(?=\d{1,2}/\d{1,2}(?:/\d{4})?(?!\d))', r'\1 ngày ', x) for x in ra]      # "ý kiến tại cuộc họp 24/11/2023"
    return '\n'.join(ra), {'ghi': ghi, 'hieu': [(n, _gon(p['t'])) for p, n in (zip(P, N) if len(P) == len(P0) else zip(P0, N0))], 'o': F}


_CHUNG = re.compile(r'(?:(?:\d+|hai|ba|cả\s+hai|các|mấy)\s+)?(?:[Bb]ộ|[Ss]ở|[Tt]ỉnh|[Đđ]ơn\s+vị|[Cc]ơ\s+quan)(?:\s+(?:trên|này|ấy|đó|nói\s+trên))?$')
def hoi_noi_nao(y, x):
    return [{'role': 'system', 'content': _CHEP}, {'role': 'user', 'content': f'Bản ghi giao việc:\n\n{y.strip()}\n\nNgười giao việc dặn gửi văn bản cho “{x}”. Đó là cơ quan nào? Chép tên cơ quan ấy đúng chữ trong bản ghi, nhiều cơ quan thì cách nhau bằng dấu chấm phẩy, không giải thích. Bản ghi không nói rõ thì viết KHÔNG.'}]


def ro_noi(sinh, L, y, nhan=()):
    """"gửi 2 Bộ", "gửi Bộ và UBND TP": hỏi lại là bộ nào; tên trả lời phải có thật trong đề, đúng số lượng đề nói."""
    ra = []
    for x in L:
        if not _CHUNG.fullmatch(x): ra.append(x); continue
        v = [z for w in re.split(r'\s*[;,\n]\s*|\s+và\s+(?=(?:Bộ|B[A-ZĐ]|UBND|Ủy|Sở|S[A-ZĐ]{2}|tỉnh))', re.sub(r'(?i)^.*?:\s*(?=\S)', '', _gon(sinh(hoi_noi_nao(y, x), 80)))) if (z := w.strip(' .“”"')) and _co_that(z, y) and not _CHUNG.fullmatch(z) and _mo(z) not in {_mo(q) for q in nhan}]; n = re.match(r'(\d+|hai|ba)\s|cả\s+(hai)', x.lower()); n = {'hai': 2, 'ba': 3}.get((n[1] or n[2]), 0) or int(n[1]) if n else 1 if re.match(r'(?:Bộ|bộ|sở|Sở|tỉnh|Tỉnh)$', x) else 0
        if not v or (n and len(v) != n): ra.append(x); continue
        ra += [z if re.match(r'(?:Bộ|Sở|B[A-ZĐ]|UBND|Ủy|Tỉnh|tỉnh|S[A-ZĐ]{2})', z) or not re.search(r'[Bb]ộ', x) else 'Bộ ' + z for z in v]
    return list(dict.fromkeys(ra))


def _bo_noi_bo(L, cq=''):
    "Đơn vị được giao soạn, chính cơ quan ban hành: không phải nơi nhận."
    return [x for x in L if not re.match(r'(?:(?:các\s+)?(?:đồng\s+chí|đ/c|anh\s+em|anh|chị)\s+)*(?:Vụ|Phòng|Tổ|Bộ\s+phận)\s', x) and not (cq and _mo(x) == _mo(cq))]


_CAU_NN = re.compile(r'\W*(?:Nơi\s+nhận|(?:Đồng\s+|Sao\s+)?[Gg]ửi\s+(?:thêm|cả|kèm)|(?:Đồng|Sao)\s+gửi|Công\s+văn\s+đồng\s+gửi)', re.I)
def _chia_noi(gui, nhan, L, y):
    """Nơi chỉ có trong câu "Nơi nhận …", "Gửi thêm …" thì là nơi nhận thêm, không phải Kính gửi."""
    nn = '\n'.join(x for x in L if _CAU_NN.match(x)); con = '\n'.join(x for x in y.split('\n') if not _CAU_NN.match(x)) if not L else '\n'.join(x for x in L if not _CAU_NN.match(x)); g, n = [], list(nhan)
    for x in gui:
        if nn and _co_that(x, nn) and not _co_that(x, con): n += [x] if _mo(x) not in {_mo(q) for q in n} else []
        else: g.append(x)
    return (g, n) if g or not gui else (gui, nhan)


def _tinh_that():
    import dung_than as DT
    return DT._TINH


def ky_theo_cau(L):
    """Người ký đứng ngay trước chữ "ký" ("trình anh Hiệp ký", "TTg, PTTg Vũ Đức Đam ký thay"), hoặc sau "Người ký:"."""
    for x in L:
        m = re.search(r'(?:người|cấp)\s+ký\s*(?::|là)\s*([^.;]{3,60})', x, re.I)
        if m: return m[1].strip(' ,')
        for m in re.finditer(r'(?<!đăng\s)(?<![\wÀ-ỹ])ký(?![\wÀ-ỹ])(?!\s+(?:kết|duyệt|ban|hợp|văn|biên|hiệp|cam|thỏa|thoả|năm|quyết|nghị|số))', x):
            C = [c.strip(' ()') for c in re.split(r'[,.;:()]', x[:m.start()]) if c.strip(' ()')]
            while len(C) > 1 and re.fullmatch(r'(?:sẽ|để|thì|là|người)', C[-1]): C.pop()
            if not C: continue
            c = re.sub(r'.*(?<![\wÀ-ỹ])(?:trình|gửi|để|do|xong|nhờ|cho|đưa)\s+', '', C[-1], flags=re.I); ten = lambda s: not (_gon(s) in _tinh_that() or re.search(r'(?<![\wÀ-ỹ])(?:tỉnh|thành\s+phố|TP|UBND|các\s+[Bb]ộ|liên\s+quan)(?![\wÀ-ỹ])', s)) and re.search(r'(?:(?<![\wÀ-ỹ])(?:[Đđ]/c|[Đđ]ồng\s+chí|[Aa]nh|[Cc]hị|[Aa]|[Cc]|[Ôô]ng|[Bb]à|PCN|BT\s?-\s?CN|BTCN|PTTg|TTg)|nhiệm|tướng|tịch|đốc|trưởng)\s+[' + HOA + r'][a-zà-ỹđ]+|^(?:[' + HOA + r'][a-zà-ỹđ]+\s+){1,3}[' + HOA + r'][a-zà-ỹđ]+$', s)
            if ten(c): return c
            if len(C) > 1 and re.match(r'(?:Phó|PCN|Bộ\s+trưởng|Chủ\s+nhiệm|sẽ)', c) and ten(C[-2]): return re.sub(r'.*(?<![\wÀ-ỹ])(?:trình|gửi|để|do)\s+', '', C[-2]).strip() + ', ' + c
            if re.match(r'(?:Phó\s|PCN|LĐCP|Lãnh\s+đạo|Bộ\s+trưởng|cấp\s+phó|PTTg|TTg|Thủ\s+tướng)', c): return c
    return ''


def ten_rieng(t, y, trich_yeu='', cq=''):
    """QĐ-110 · Chữ tắt chỉ hiểu được nhờ văn bản đang soạn: "tỉnh QB" khi trích yếu nói tỉnh Quảng Bình; "BCH" khi cơ quan ban hành là Ban Chỉ huy; "SCT" là sở, không phải bộ."""
    from chu_tat import _dau
    nen = (trich_yeu or '') + ' ' + (cq or '')
    for z in _tinh_that():
        w = ''.join(_dau(x.lower()) for x in z.split() if x[0].isalpha())
        if len(w) >= 2 and z in nen and w not in ('CB', 'CT', 'TP', 'VP', 'LD', 'NB', 'KH', 'QN', 'DN', 'BT', 'CM') and re.search(r'(?<![\wÀ-ỹ])(?:tỉnh|TP|UBND(?:\s+tỉnh)?)\s+' + w + r'(?![\wÀ-ỹ])', y): t = re.sub(r'(?<![\wÀ-ỹ/&-])' + w + r'(?![\wÀ-ỹ/&]|-[A-ZĐ])', z, t)
    if re.search(r'Ban\s+[Cc]hỉ\s+huy', nen): t = re.sub(r'(?<![\wÀ-ỹ/&-])BCH(?!\s+(?:Đảng|Trung\s+ương|TW|Công\s+đoàn|Đoàn|Hội))(?![\wÀ-ỹ/&]|-[A-ZĐ])', 'Ban Chỉ huy', t)
    return t


k_dau = lambda p: p['dong'] < 2 and re.search(r'(?<![\wÀ-ỹ])ký(?![\wÀ-ỹ])', p['t'])
def _sua(nhan_sua, P):
    """'[["V", "chữ"], …]' đúng số mẩu, chữ phải nằm trong mẩu gốc → (mẩu, nhãn)"""
    try: L = json.loads(nhan_sua or '')
    except ValueError: return None
    if not isinstance(L, list) or len(L) != len(P) or not all(isinstance(x, list) and len(x) == 2 and x[0] in NHAN and isinstance(x[1], str) for x in L): return None
    return [dict(p, t=x[1]) if x[1].strip() and x[1] in _gon(p['t']) else p for p, x in zip(P, L)], [x[0] for x in L]


def doc(sinh, y, loai, trich_yeu, cq='', danh_ba=None, nhan_sua=''):
    """sinh(tin nhắn, số mã tối đa) → chữ. → (bản ghi theo khuôn, thông tin) hoặc None nếu không dùng được."""
    if loai not in ('Công văn', 'Thông báo', 'Công điện') or not (y or '').strip(): return None
    hoi_, THO = sinh, []
    def sinh(tin, n): x = hoi_(tin, n); THO.append(x); return x                       # QĐ-110: giữ câu trả lời nguyên văn cho bước điền nốt các ô
    P = cat(y)
    if not P or len(P) > 90: return None
    MAU = []; sua = _sua(nhan_sua, P)                                                          # người soạn đã xem và sửa cách hiểu: theo đúng người soạn, không hỏi lại
    if sua: P, S = sua
    else:
        N = doc_nhan(sinh(hoi_nhan(P, loai, trich_yeu), 6 * len(P) + 30), len(P))
        if sum(n is None for n in N) > max(1, len(P) // 5): return None
        C = doc_can(sinh(hoi_can(P, loai, trich_yeu), 7 * len(P) + 30), len(P)); MAU = [(_gon(p['t']), n or '', c or '') for p, n, c in zip(P, N, C)]; K = can_hoi(P, N, C); P, S = soat(P, N, C, doc_phan(sinh(hoi_phan(P, K), 60 + sum(3 * len(P[k]['t'].split()) + 8 for k in K)), P, K) if K else {}, loai, cq)
    L = [_gon(p.get('goc') or p['t']) for k, (p, n) in enumerate(zip(P, S)) if n in 'DG' or p.get('goc') or _GIAO_SOAN.search(p['t']) or re.search(r'(?<![\wÀ-ỹ])ký(?![\wÀ-ỹ])', p['t'])]
    F = doc_o(sinh(hoi_o(y, loai, trich_yeu), 420), y, loai)
    def gui(L): return {a: b for a, b in doc_o(sinh(hoi_gui(L, loai, trich_yeu), 300), '\n'.join(L), loai).items() if a in ('GUI', 'NHAN', 'KY')}
    L = [x for x in L if not re.match(r'\W*(?:Kính\s+)?[Gg]ửi\s+(?:(?:các\s+)?(?:đồng\s+chí|đ/c|anh\s+em|anh|chị|em)\s+)*(?:Vụ|Phòng)\s', x)] or L      # lời chào đơn vị được giao soạn
    F.update(gui(L) if L else {'GUI': [], 'NHAN': [], 'KY': ''}); F['GUI'] = _bo_noi_bo(F['GUI'], cq)
    if loai != 'Thông báo' and not F['GUI']: F['GUI'] = _bo_noi_bo(gui([_gon(p['t']) for p in P if not _gon(p['t']) in L] or L)['GUI'], cq)      # không câu dặn nào nói gửi ai: có khi nằm trong câu giao việc ("TTg giao 2 Bộ: …")
    if loai != 'Thông báo':
        F['GUI'], F['NHAN'] = _chia_noi(F['GUI'], F['NHAN'], L, y)
        for x in (re.match(r'\W*Đồng\s+kính\s+gửi:?\s+(.{2,80})', _gon(p['t']), re.I) for p in P):
            if x and re.search(r'(?:để\s+)?(?:báo\s+cáo|b/c)\W*$', x[1]): z = _gon(re.sub(r'\s*[,(]?\s*(?:để\s+)?(?:báo\s+cáo|b/c).*$', '', x[1])).strip(' .,;'); F['GUI'] = [q for q in F['GUI'] if _mo(q) != _mo(z)] + [z + ' để báo cáo']
            elif x: F['GUI'] += [z for z in _noi(x[1]) if _mo(z) not in {_mo(q) for q in F['GUI']}]
    if loai != 'Thông báo': F['GUI'] = ro_noi(sinh, F['GUI'], y, F['NHAN'])
    F['KY'] = ky_theo_cau([_gon(p.get('goc') or p['t']) for p, n in zip(P, S) if n in 'DGH' or p.get('goc') or k_dau(p)]) or (F['KY'] if F['KY'] and any(re.search(r'(?<![\wÀ-ỹ])(?:ký|trình)(?![\wÀ-ỹ])', x, re.I) and _chu(F['KY']) in _chu(x) for x in L) else '')
    s, tt = lap(P, S, F, y, loai, cq, danh_ba, trich_yeu); f = lambda t: ten_rieng(t, y, trich_yeu, cq); return f(s), {**tt, 'hieu': [(a, f(b)) for a, b in tt['hieu']], 'tho': THO, 'mau': MAU}
