"""QĐ-94 · Đọc lời giao việc bằng mô hình thay cho mẫu câu.
Phần mềm cắt lời giao việc thành từng mẩu đánh số (tất định). Mô hình gốc trên máy chỉ làm hai việc nhỏ: xếp loại từng mẩu, và chép ra vài thông tin (gửi ai, ai ký, ai cho ý kiến, họp ngày nào). Phần mềm soát lại rồi lắp thành một bản ghi theo khuôn quen thuộc cho các bước sau (chuan_yeu_cau, viet_lai, dung_than).
Nguyên tắc: không chữ nào do mô hình tự viết được vào bản ghi; mẩu nào không chắc thì coi là nội dung; số hiệu, ngày tháng không được rơi.
Hỏng ở đâu thì trả None, nơi gọi dùng lại cách đọc cũ."""
import hashlib, json, re
HOA = 'A-ZĐÀÁẢÃẠĂẰẮẲẴẶÂẦẤẨẪẬÈÉẺẼẸÊỀẾỂỄỆÌÍỈĨỊÒÓỎÕỌÔỒỐỔỖỘƠỜỚỞỠỢÙÚỦŨỤƯỪỨỬỮỰỲÝỶỸỴ'
_gon = lambda s: re.sub(r'\s+', ' ', s or '').strip()
_DAU = re.compile(r'^(\s*)((?:-{1,2}>|→|>{1,2}|!!|[-–+•*▪●·]{1,3}|\.(?=\s)|\d{1,2}\s*[/.)](?!\d)|(?!v/v)\(?[a-zđ1-9][/)]|[A-HĐ][.)]|[IVX]{1,4}[.)])\s*)?')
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
        elif sau == 0 and not re.search(r'(?:^|[\s(])(?:TS|ThS|PGS|GS|St|v\.v|[A-ZĐ]|\d{1,2})$', t[dau:m.start()]): ra.append(t[dau:m.end()]); dau = m.end()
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
        m = _DAU.match(d); t = d[m.end():].strip(); cap = len(m[1]) // 2 + (1 if m[2] and re.match(r'(?:\+\+|>>?\s*>)', m[2]) else 0); co = bool(m[2])
        if not t: i += 1; continue
        lk = _liet_ke(t)
        if lk:
            for k, x in enumerate(lk):
                for c in (_cau(x) if k == 0 else [x]): ra.append({'t': c, 'dong': i, 'cap': cap + (1 if k else 0), 'dau': co if k == 0 else True, 'lk': k})
        else:
            for c in _cau(t): ra.append({'t': c, 'dong': i, 'cap': cap, 'dau': co, 'kieu': (m[2] or '').strip()[:1]})
        i += 1
    return ra


HE = 'Bạn là chuyên viên văn thư. Bạn đọc bản ghi nhanh của người giao việc soạn văn bản và chỉ xếp loại, không viết lại, không giải thích.'
def hoi_nhan(P, loai, trich_yeu):
    return [{'role': 'system', 'content': HE}, {'role': 'user', 'content': f'''Dưới đây là bản ghi nhanh giao soạn một {loai.lower()} ({_gon(trich_yeu)}), đã cắt thành {len(P)} mẩu đánh số. Xếp mỗi mẩu vào đúng một loại:
D = lời dặn riêng cho người soạn: nhờ soạn, chào hỏi, cách viết ngắn hay dài, nhắc không có hạn, nhắc đừng ghi gì, ai ký, xong trình ai
G = văn bản này gửi cho ai, nơi nhận, sao gửi
H = thông tin cuộc họp hoặc chuyến đi: ngày, địa điểm, ai chủ trì, những ai dự
B = bối cảnh, căn cứ: văn bản nào gửi đến, ai đã báo cáo hay góp ý, sự việc gì đã xảy ra
V = nội dung lãnh đạo muốn nói: nhận xét, kết luận, đồng ý hay không, yêu cầu, giao việc cho cơ quan nào, thời hạn của việc
M = chỉ là tiêu đề của một nhóm, chưa thành ý

Ví dụ:
"Em soạn hộ chị cái công văn nhé" = D
"Đ/c An ký" = D
"Không cần kể dài" = D
"Gửi Sở Y tế và UBND các huyện" = G
"Họp sáng 05/3/2024 ở trụ sở, có Sở Y tế, Sở Tài chính" = H
"Sở Y tế có Tờ trình 12/TTr-SYT ngày 02/3/2024 xin mua thiết bị" = B
"Giám đốc Sở Y tế rà lại danh mục, báo cáo trước 20/3/2024" = V
"Đồng ý với đề nghị của Sở" = V
"Sở Tài chính:" = M
Phân vân giữa D và V thì chọn V.

Các mẩu:
''' + '\n'.join(f"{k}. {p['t']}" for k, p in enumerate(P, 1)) + f'\n\nTrả lời đúng {len(P)} dòng, mỗi dòng dạng "số=loại", ví dụ "1=D".'}]


ma_loi = lambda tin: hashlib.sha256(json.dumps(tin, ensure_ascii=False).encode('utf-8')).hexdigest()[:16]      # để tính lại từ nhật ký mà không cần mô hình
def doc_nhan(ra, n):
    N = {int(a): b for a, b in re.findall(r'(?m)^\W*(\d{1,3})\s*[=:.)]\s*\W?([DGHBVM])\b', ra)}
    return [N.get(k) for k in range(1, n + 1)]


O = [('GUI', 'văn bản gửi tới những nơi nào (phần Kính gửi)'), ('NHAN', 'nơi nhận thêm, sao gửi'), ('KY', 'người ký: chức vụ và tên'), ('YKIEN', 'lãnh đạo nào cho ý kiến hoặc kết luận: chức vụ và tên'), ('NGAY', 'cuộc họp diễn ra ngày nào'), ('NOI', 'cuộc họp ở đâu'), ('DU', 'những ai dự họp hoặc cùng đi')]
def hoi_o(y, loai, trich_yeu):
    ds = O if loai == 'Thông báo' else O[:4]
    return [{'role': 'system', 'content': 'Bạn là chuyên viên văn thư. Bạn chép lại thông tin có sẵn trong bản ghi, đúng từng chữ, không thêm, không viết đủ chữ tắt, không đoán.'}, {'role': 'user', 'content': f'Bản ghi nhanh giao soạn một {loai.lower()} ({_gon(trich_yeu)}):\n\n{y.strip()}\n\nChép ra các mục sau, mỗi mục một dòng, đúng chữ trong bản ghi, nhiều nơi thì cách nhau bằng dấu chấm phẩy. Bản ghi không nói thì viết KHÔNG.\n' + '\n'.join(f'{a}: {b}' for a, b in ds)}]


_chu = lambda s: re.sub(r'[^\wÀ-ỹ&/+]+', ' ', s.lower()).strip()
def doc_o(ra, y, loai):
    """Chỉ nhận chữ có thật trong bản ghi."""
    Y = ' ' + _chu(y) + ' '; F = {}
    for a, _ in O:
        m = re.search(r'(?m)^\W*' + a + r'\W*:\s*(.+)$', ra); v = _gon(m[1]).strip(' "“”') if m else ''
        if not v or re.match(r'KH[ÔO]NG\b', v, re.I): F[a] = [] if a in ('GUI', 'NHAN') else ''; continue
        if a in ('GUI', 'NHAN'): F[a] = [x for x in (_gon(z).strip(' .;,"') for z in re.split(r'\s*;\s*', v)) if x and ' ' + _chu(x) + ' ' in Y]
        elif a == 'DU': X = [_gon(z).strip(' .;,"') for z in re.split(r'\s*;\s*', v)]; X = [x for x in X if x and ' ' + _chu(x) + ' ' in Y]; F[a] = '; '.join(X)
        else: F[a] = v.strip(' .;,') if ' ' + _chu(v) + ' ' in Y else ''
    return F


_CAU_DAN = re.compile(r'(?:(?<![\wÀ-ỹ])(?:em|anh|chị|nhé|giúp|nhờ|hộ|mình)(?![\wÀ-ỹ])|(?:soạn|làm|viết|thảo|lập|dự\s+thảo|ra)\s+(?:\S+\s+){0,3}?(?:công\s+văn|CV|thông\s+báo|TB|công\s+điện|CĐ|văn\s+bản|VB)|(?<![\wÀ-ỹ])ký\b|đừng|không\s+(?:cần|phải|đặt|ấn\s+định|nêu|kèm|có\s+hạn)|viết\s+(?:gọn|ngắn|đủ|rõ)|ghi\s+(?:đủ|rõ|thêm|nhé)|ngắn\s+thôi|[Cc]hào|[Cc]ảm\s+ơn|[Tt]rân\s+trọng|[Nn]hớ\s|PHIẾU|[Nn]gười\s+soạn|\bko\s+(?:kể|ghi|cần))', re.I)
_CO_VIEC = re.compile(r'(?:chủ\s+trì|phối\s+hợp|báo\s+cáo|rà\s+soát|trình\s+(?:TTg|Thủ\s+tướng|CP|cấp)|trước\s+(?:ngày\s+)?\d|đồng\s+ý|giao\s|yêu\s+cầu|chịu\s+trách\s+nhiệm)', re.I)
def hoi_can(P, loai, trich_yeu):
    """Hỏi lại theo cách khác: người nhận văn bản có cần đọc câu này không. Hai câu hỏi cùng ý mà trả lời khác nhau thì là chỗ không chắc."""
    return [{'role': 'system', 'content': HE}, {'role': 'user', 'content': f'''Người giao việc nói với người soạn các câu dưới đây để soạn một {loai.lower()} ({_gon(trich_yeu)}). Có câu nói nội dung phải đưa vào văn bản, có câu chỉ để người soạn biết cách làm.
Với từng câu, hỏi: người nhận văn bản có cần đọc được ý của câu này trong văn bản không?
CÓ: sự việc, căn cứ, ý kiến của lãnh đạo, việc giao cho cơ quan, thời hạn của việc.
KHÔNG: nhờ soạn, dặn viết ngắn hay dài, dặn đừng ghi điều gì, dặn dùng chữ nào, nhắc rằng không có hạn, ai ký, gửi ai.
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
def can_hoi(P, N, C):
    """Các mẩu phải hỏi tách phần: hai lần trả lời không khớp nhau, hoặc có dấu hiệu lẫn lời dặn."""
    return [k for k, p in enumerate(P) if N[k] not in ('G',) and ((N[k] == 'D') != (C[k] == 'K') or C[k] == 'L' or N[k] is None or C[k] is None or (N[k] != 'D' and _CAU_DAN.search(p['t'])) or (N[k] == 'D' and (_CO_VIEC.search(p['t']) or _co_ma(p['t']))))]


def soat(P, N, C=None, F_=None, loai=''):
    """Gộp các lần hỏi. Hai lần cùng nói là lời dặn thì là lời dặn. Không khớp thì theo phần chép; không có phần chép dùng được thì giữ làm nội dung, trừ câu có dấu hiệu rõ là lời dặn. → (mẩu, nhãn) đã soát"""
    C = C or [None] * len(P); F_ = F_ or {}; N = list(N); P = [dict(p) for p in P]
    for k, p in enumerate(P):
        t = p['t']; dan = bool(_CAU_DAN.search(t)) and not _CO_VIEC.search(t); nd = 'H' if loai == 'Thông báo' and re.search(r'(?<![\wÀ-ỹ])họp(?![\wÀ-ỹ])', t, re.I) and re.search(r'\d{1,2}/\d{1,2}', t) else 'V' if _CO_VIEC.search(t) else 'B'
        if N[k] is None: N[k] = 'D' if C[k] == 'K' else nd
        if N[k] == 'G': continue
        if k in F_:
            e = F_[k]
            if N[k] == 'D' and C[k] == 'K': N[k] = 'D' if not e or not (_CO_VIEC.search(e) or _co_ma(e)) else nd
            elif e == '': N[k] = 'D' if N[k] == 'D' or C[k] in ('K', 'L') or dan else N[k]
            elif N[k] == 'D': N[k] = 'D' if dan and len(e) > 0.9 * len(t) else nd
            if N[k] in 'BVH' and e and len(e) < len(t): p['goc'] = t; p['t'] = e
        elif N[k] == 'D' and C[k] != 'K' and not _CAU_DAN.search(t) and (_CO_VIEC.search(t) or _so(t) or len(t.split()) > 14): N[k] = nd
        if N[k] == 'M' and (len(t.split()) > 16 or _so(t)): N[k] = 'V'
        if N[k] == 'M' and not (k + 1 < len(P) and (P[k + 1]['dong'] > p['dong'] or P[k + 1].get('lk'))): N[k] = 'V'
    if not any(n == 'V' for n in N): N = [n if n in 'GH' or (n == 'D' and (C[k] == 'K' or _CAU_DAN.search(P[k]['t']))) else 'V' for k, n in enumerate(N)]
    giu = _co_ma(' '.join(P[k]['t'] for k in range(len(P)) if N[k] in 'BVH'))
    for k, p in enumerate(P):                                                        # số hiệu chỉ có trong câu bị coi là lời dặn: câu ấy là bối cảnh
        if N[k] == 'D' and _co_ma(p['t']) - giu: N[k] = 'B'
    return P, N


_MUC_BO = re.compile(r'^(?:chung|chuyện\s+chung|phần\s+chung|mở(?:\s+đầu)?|nội\s+dung(?:\s+giao)?|yêu\s+cầu|việc(?:\s+(?:xếp\s+theo\s+hạn|phải\s+làm|cần\s+làm))?|đánh\s+giá|kết\s+luận|ý\s+kiến(?:\s+chỉ\s+đạo)?|sắp\s+tới|đã\s+qua|còn\s+lại|khác)\s*:?$', re.I)
_THU_TU = re.compile(r'^(?:(?:Thứ\s+(?:nhất|hai|ba|tư|năm|sáu|bảy)|(?:Một|Hai|Ba|Bốn|Năm|Sáu|Bảy)\s+là|(?:Đầu\s+tiên|Trước\s+hết|Cuối\s+cùng|Còn\s+nữa|À\s+còn\s+nữa|Ngoài\s+ra|Rồi|Vậy\s+thôi))\s*[,:]?\s+)', re.I)
_hoa = lambda s: s[:1].upper() + s[1:]


def ten_ky(ky, y, cq, loai, danh_ba=None):
    """"Đ/c Nguyễn Sỹ Hiệp ký", "a Sỹ Hiệp", "anh Lục" → (chức, họ tên, ghi chú). Chỉ có tên gọi thì tìm họ tên đủ trong chính bản ghi, rồi trong danh bạ; tìm bằng danh bạ thì phải báo."""
    ky = _gon(re.sub(r'\b(?:ký(?:\s+thay)?(?:\s+\S+)?|trình|để|xong|gửi|nhé|em)\b', ' ', ky, flags=re.I)).strip(' .,;:()')
    if not ky: return '', '', ''
    c = re.search(r'(?:Phó\s+(?:Thủ\s+tướng(?:\s+Thường\s+trực)?|Chủ\s+nhiệm|Chủ\s+tịch(?:\s+Thường\s+trực)?|Giám\s+đốc|Cục\s+trưởng|Chánh\s+Văn\s+phòng)|Bộ\s+trưởng(?:,\s*Chủ\s+nhiệm)?|Chủ\s+nhiệm|Chủ\s+tịch|Giám\s+đốc|Cục\s+trưởng|Chánh\s+Văn\s+phòng|Thủ\s+tướng|PTTg(?:\s+(?:TT|Thường\s+trực))?|TTg|PCN|BTCN|BT|PCT|CT|PGĐ|GĐ|PCVP|CVP|Lãnh\s+đạo\s+Chính\s+phủ|LĐCP)', ky); chuc = c[0] if c else ''
    ten = _gon((ky[:c.start()] + ' ' + ky[c.end():]) if c else ky); ten = _gon(re.sub(r'(?<![\wÀ-ỹ])(?:đ/c|đồng\s+chí|anh|chị|a|c|ông|bà|các)(?![\wÀ-ỹ])', ' ', ten, flags=re.I)).strip(' .,;:()'); ten = ' '.join(re.findall(r'[' + HOA + r'][a-zà-ỹđ]*', ten)); ghi = ''
    if ten and len(ten.split()) < 3:
        D = {_gon(x) for x in re.findall(r'(?:[' + HOA + r'][a-zà-ỹđ]+\s+){1,3}' + re.escape(ten) + r'(?![\wÀ-ỹ])', y)}; D = {x for x in D if not re.match(r'(?:Bộ|Phó|Chủ|Thủ|Trình|Đồng|Anh|Chị|Cục|Vụ)\s', x)}
        if len(D) == 1: ten = D.pop()
        else:
            K = [x for x in (danh_ba or {}).get(cq, []) if x.endswith(' ' + ten)]
            if len(K) == 1: ghi = f'yêu cầu chỉ ghi “{ten}”, máy điền {K[0]} theo danh bạ, kiểm lại'; ten = K[0]
            elif len(ten.split()) < 2: ghi = f'yêu cầu chỉ ghi “{ten}”, điền họ tên đủ'; ten = ''
    if not chuc and re.search(r'Văn\s+phòng\s+Chính\s+phủ', cq): chuc = 'PCN'
    if chuc in ('BT', 'Bộ trưởng', 'Chủ nhiệm') and re.search(r'Văn\s+phòng\s+Chính\s+phủ', cq): chuc = 'BTCN'
    return chuc, ten, ghi


_CD = r'(?:PTTg|TTg|Phó\s+Thủ\s+tướng|Thủ\s+tướng|Phó\s+TTg)'
def ten_day(x, y):
    """"PTTg Hà" mà bản ghi có đúng một "PTTg Trần Hồng Hà" thì dùng họ tên đủ."""
    m = re.match(r'^(' + _CD + r'(?:\s+(?:TT|Thường\s+trực))?(?:\s+(?:CP|Chính\s+phủ))?)\s+([' + HOA + r'][a-zà-ỹđ]+(?:\s+[' + HOA + r'][a-zà-ỹđ]+)?)$', _gon(x))
    if not m: return x
    D = {_gon(k) for k in re.findall(_CD + r'(?:\s+(?:TT|Thường\s+trực))?(?:\s+(?:CP|Chính\s+phủ))?\s+((?:[' + HOA + r'][a-zà-ỹđ]+\s+){1,3}' + re.escape(m[2]) + r')(?![\wÀ-ỹ])', y)}
    return m[1] + ' ' + D.pop() if len(D) == 1 else x


_BO_HOP = set('họp cuộc hội nghị thông báo tb kl kết luận chủ trì dự có tại ở ngày sáng chiều tối của các và với cùng thành phần tham do là về v/v việc trụ sở mời đi làm chuyến buổi'.split())
def hop_thieu(P, N, F, trich_yeu):
    """Thông tin họp nằm trong mẩu H mà các ô chép ra chưa có: đưa nguyên mẩu ấy vào, không để rơi."""
    co = set(_chu(' '.join([F.get('NGAY') or '', F.get('NOI') or '', F.get('DU') or '', F.get('YKIEN') or '', trich_yeu or ''])).split()) | _BO_HOP; ra = []
    for p, n in zip(P, N):
        if n == 'H' and len([w for w in _chu(p['t']).split() if w not in co and not (w.isdigit() and len(w) < 2)]) >= (2 if len(p['t'].split()) < 8 else 4): ra.append(_gon(p['t']))
    return ra


def lap(P, N, F, y, loai, cq='', danh_ba=None, trich_yeu=''):
    """→ (bản ghi theo khuôn, {'ghi': [...], 'hieu': [(nhãn, chữ)]})"""
    ghi, ra = [], []; vb = {'Công văn': 'công văn', 'Thông báo': 'thông báo kết luận', 'Công điện': 'công điện'}[loai]
    chuc, ten, g = ten_ky(F.get('KY') or '', y, cq, loai, danh_ba); ghi += [g] if g else []
    F = {**F, **{a: [ten_day(x, y) for x in F.get(a) or []] for a in ('GUI', 'NHAN')}, 'YKIEN': ten_day(F.get('YKIEN') or '', y)}
    dau = f'Vụ soạn {vb}' + (f" của {F['YKIEN']}" if loai == 'Thông báo' and F['YKIEN'] else '')
    if loai != 'Thông báo' and F.get('GUI'): dau += ' gửi ' + ', '.join(F['GUI'])
    if F.get('YKIEN') and loai == 'Công văn': dau += ', nêu ý kiến ' + F['YKIEN']
    dau += '.' + (f' Trình {chuc}{" " + ten if ten else ""} ký.' if chuc else ''); ra.append(dau)
    if not chuc and ten: ra.append('- Người ký: ' + ten)
    if loai == 'Thông báo':
        h = [x for x in (f"ngày {F['NGAY']}" if F.get('NGAY') and not re.search(r'ngày', F['NGAY']) else F.get('NGAY') or '', f"tại {F['NOI']}" if F.get('NOI') and not re.match(r'(?:tại|ở)\s', F['NOI']) else F.get('NOI') or '') if x]
        if h: ra.append('- Họp ' + ', '.join(h) + '.')
        if F.get('DU'): ra.append('- Dự: ' + re.sub(r'\s*;\s*', '; ', F['DU']).rstrip(' .') + '.')
        ra += ['- ' + re.sub(r'^(?:Mời|Có|TP|Thành\s+phần)\s*:', 'Dự:', x).rstrip(' ;,.') + '.' for x in hop_thieu(P, N, F, trich_yeu)]
    khoi = []                                                                        # gộp các câu liền nhau của một dòng
    dem = {}
    for k, p in enumerate(P): dem[p['dong']] = dem.get(p['dong'], 0) + (N[k] == 'V')
    for k, p in enumerate(P):
        n, t = N[k], _gon(p['t'])
        if n in 'DGH': continue
        if khoi and n == khoi[-1]['n'] and n in 'BV' and p['dong'] == khoi[-1]['dong'] and not p.get('lk') and (n == 'B' or dem[p['dong']] <= 4) and not _THU_TU.match(t): khoi[-1]['t'] += ' ' + t; continue
        khoi.append({'n': n, 't': _hoa(_THU_TU.sub('', t)) if n == 'V' else t, 'dong': p['dong'], 'cap': p['cap'], 'lk': p.get('lk'), 'kieu': p.get('kieu')})
    B = [x for x in khoi if x['n'] == 'B'] if loai != 'Thông báo' else []; C = [x for x in khoi if x not in B]
    for x in B: ra.append('- ' + x['t'].rstrip(' ;,') + ('' if x['t'].rstrip()[-1:] in '.:' else '.'))
    muc = None
    for j, x in enumerate(C):
        t = x['t'].rstrip(' ;,')
        if x['n'] == 'M':
            t = re.sub(r'\s*:$', '', t); muc = None
            if _MUC_BO.match(t): continue
            ra.append('- ' + t + ':'); muc = x; continue
        con = muc is not None and (x['cap'] > muc['cap'] or x['kieu'] != muc['kieu'] or x['lk'])
        if muc is not None and not con: muc = None
        ra.append(('  + ' if con else '- ') + t + ('' if t[-1:] in '.:?!' else '.'))
    if F.get('NHAN') or (loai == 'Thông báo' and F.get('GUI')): ra.append('- Nơi nhận thêm: ' + ', '.join(dict.fromkeys((F.get('GUI') or [] if loai == 'Thông báo' else []) + (F.get('NHAN') or []))) + '.')
    s = '\n'.join(ra); thieu = {x for x in _so(' '.join(p['t'] for p in P)) if re.search(r'[A-ZĐ]', x)} - _so(s)
    for p in P:                                                                      # chốt cuối: số hiệu nào còn rơi thì đưa nguyên mẩu ấy vào
        if thieu & _so(p['t']): ra.insert(1, '- ' + _gon(p['t']).rstrip(' ;,.') + '.'); thieu -= _so(p['t'])
    return '\n'.join(ra), {'ghi': ghi, 'hieu': [(n, _gon(p['t'])) for p, n in zip(P, N)], 'o': F}


def _sua(nhan_sua, P):
    """'[["V", "chữ"], …]' đúng số mẩu, chữ phải nằm trong mẩu gốc → (mẩu, nhãn)"""
    try: L = json.loads(nhan_sua or '')
    except ValueError: return None
    if not isinstance(L, list) or len(L) != len(P) or not all(isinstance(x, list) and len(x) == 2 and x[0] in NHAN and isinstance(x[1], str) for x in L): return None
    return [dict(p, t=x[1]) if x[1].strip() and x[1] in _gon(p['t']) else p for p, x in zip(P, L)], [x[0] for x in L]


def doc(sinh, y, loai, trich_yeu, cq='', danh_ba=None, nhan_sua=''):
    """sinh(tin nhắn, số mã tối đa) → chữ. → (bản ghi theo khuôn, thông tin) hoặc None nếu không dùng được."""
    if loai not in ('Công văn', 'Thông báo', 'Công điện') or not (y or '').strip(): return None
    P = cat(y)
    if not P or len(P) > 90: return None
    sua = _sua(nhan_sua, P)                                                          # người soạn đã xem và sửa cách hiểu: theo đúng người soạn, không hỏi lại
    if sua: P, S = sua
    else:
        N = doc_nhan(sinh(hoi_nhan(P, loai, trich_yeu), 6 * len(P) + 30), len(P))
        if sum(n is None for n in N) > max(1, len(P) // 5): return None
        C = doc_can(sinh(hoi_can(P, loai, trich_yeu), 7 * len(P) + 30), len(P)); K = can_hoi(P, N, C); P, S = soat(P, N, C, doc_phan(sinh(hoi_phan(P, K), 60 + sum(3 * len(P[k]['t'].split()) + 8 for k in K)), P, K) if K else {}, loai)
    F = doc_o(sinh(hoi_o(y, loai, trich_yeu), 420), y, loai); s, tt = lap(P, S, F, y, loai, cq, danh_ba, trich_yeu); return s, tt
