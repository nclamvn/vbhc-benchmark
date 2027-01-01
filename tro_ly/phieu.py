"""QĐ-98 · Phiếu xem trước. Máy đọc lời giao việc xong thì dừng; người soạn xem, sửa phiếu này rồi mới cho soạn.
  tu(yc, …)      bản ghi máy hiểu → phiếu có ô (gửi ai, họp, bối cảnh, câu dẫn, việc giao, người ký, nơi nhận, lời dặn riêng)
  ap(yc, phiếu)  phiếu người soạn đã sửa → bản ghi cho bước soạn. Lấy đúng chữ của người soạn, không đọc lại, không suy đoán thêm.
  soat(y, phiếu) chỗ máy thấy nên xem kỹ: câu giống lời dặn nằm trong nội dung, câu của đề chưa thấy ở đâu, ô còn trống."""
import re
import do_phu
_gon = lambda s: re.sub(r'\s+', ' ', str(s or '')).strip()
_CAU_DAN = re.compile(r'^(?P<ai>[^:]{3,160}?),?\s+(?:có\s+ý\s+kiến(?:\s+chỉ\s+đạo)?(?:\s+như\s+sau)?|yêu\s+cầu|kết\s+luận(?:\s+như\s+sau)?|chỉ\s+đạo(?:\s+như\s+sau)?)\s*:\s*$')
CHUC = {'PCN': 'Phó Chủ nhiệm', 'BTCN': 'Bộ trưởng, Chủ nhiệm', 'PTTg': 'Phó Thủ tướng', 'TTg': 'Thủ tướng', 'PCT': 'Phó Chủ tịch', 'CT': 'Chủ tịch', 'PCVP': 'Phó Chánh Văn phòng', 'CVP': 'Chánh Văn phòng', 'PGĐ': 'Phó Giám đốc', 'GĐ': 'Giám đốc', 'BT': 'Bộ trưởng'}
O_CHU = ('gui', 'hop', 'du', 'cau_dan', 'ket'); O_DONG = ('boi_canh', 'viec')


def _hoa(s): return s[:1].upper() + s[1:]
def _cham(s): s = _gon(s).rstrip(' ;,'); return s if not s or s[-1] in '.:?!…' else s + '.'


_KET = re.compile(r'^(?:(?:Thừa\s+lệnh|Văn\s+phòng|Ủy\s+ban|UBND|VPCP|Sở|Bộ|Cục|Ban|Chi\s+cục|Hội\s+đồng|Đài|Công\s+an|Trung\s+tâm|Kho\s+bạc|Thanh\s+tra|Phòng|Viện|Trường)\s(?:[^.;:]{0,90}?\s)?)?(?:xin\s+|trân\s+trọng\s+|kính\s+)?(?:thông\s+báo\s+(?:để\s+|tới\s+|đến\s+|cho\s+)?|báo\s+(?:để\s+|tới\s+|cho\s+))[^;:]{2,300}?\s(?:biết|thực\s+hiện)(?:\s*,?\s*(?:và\s+)?(?:tổ\s+chức\s+|triển\s+khai\s+|phối\s+hợp\s+)?thực\s+hiện)?\W*$', re.I)
def _tach_ket(p):
    """Dòng cuối của nội dung là câu kết ("Văn phòng Chính phủ thông báo để … biết, thực hiện"): đưa về ô câu kết, khỏi bị đánh số thành một mục."""
    if not p.get('ket') and len(p['viec']) >= 2 and _KET.match(p['viec'][-1]['t']): p['ket'] = p['viec'].pop()['t']
    return p


def tu(yc, loai, hieu=(), ghi=()):
    p = {'gui': '', 'hop': '', 'du': '', 'cau_dan': '', 'ket': '', 'boi_canh': [], 'viec': []}; L = []
    for d in ((yc or {}).get('y') or '').split('\n'):
        if not d.strip(): continue
        g = re.match(r'(\s*)([-–+•*])?\s*(.*)$', d); t = _gon(g[3]); c = 1 if g[2] == '+' or len(g[1]) >= 2 and L else 0
        if re.match(r'Kính\s+gửi\s*:', t) and not p['gui']: p['gui'] = re.sub(r'^Kính\s+gửi\s*:\s*', '', t).rstrip(' .')
        elif loai == 'Thông báo' and re.match(r'Họp(?![\wÀ-ỹ])', t) and not p['hop'] and not L: p['hop'] = t.rstrip(' .')
        elif p['hop'] and not L and re.match(r'Dự\s*:', t) and not p['du']: p['du'] = re.sub(r'^Dự\s*:\s*', '', t).rstrip(' .')
        else: L.append((c, t))
    k = next((i for i, (c, t) in enumerate(L) if not c and _CAU_DAN.match(t)), None)
    if k is not None: p['cau_dan'] = L[k][1].rstrip(' :'); p['boi_canh'] = [{'c': 0, 't': t} for _, t in L[:k]]; L = L[k + 1:]
    p['viec'] = [{'c': c, 't': t} for c, t in L]
    ky = (yc or {}).get('ky') or {}; p['ky_chuc'], p['ky_ten'] = CHUC.get(ky.get('chuc') or '', ky.get('chuc') or ''), ky.get('ten') or ''
    p['nhan'] = [re.sub(r'\s*\(để\s+b/c\)$', '', x) for x in (yc or {}).get('noi_nhan') or []]
    p['dan'] = [_gon(t) for n, t in hieu if n == 'D' and _gon(t)] if hieu else [x for x in [_gon((yc or {}).get('dan'))] if x]
    p['bao'] = [_hoa(_gon(x)) for x in ghi]; return _tach_ket(p)


def sach(p):
    """Phiếu gửi từ trình duyệt: chỉ nhận đúng các ô đã biết, đúng kiểu, có giới hạn độ dài."""
    if not isinstance(p, dict): raise ValueError('phiếu sai kiểu')
    s = lambda x, n=6000: _gon(str(x or ''))[:n]; ra = {k: s(p.get(k)) for k in O_CHU + ('ky_chuc', 'ky_ten')}
    for k in O_DONG: ra[k] = [{'c': 1 if d.get('c') else 0, 't': s(d.get('t'))} for d in (p.get(k) or [])[:200] if isinstance(d, dict) and s(d.get('t'))]
    for k in ('nhan', 'dan'): ra[k] = [s(x, 1500) for x in (p.get(k) or [])[:120] if s(x)]
    if s(p.get('ty')): ra['ty'] = s(p['ty'], 600)                                   # QĐ-102: trích yếu cũng sửa được trên phiếu
    return ra


_NGAY = r'(?:ngày\s+)?(\d{1,2})(?:/|\s+tháng\s+)(\d{1,2})(?:/|\s+năm\s+)(\d{4})'
def _la_cau_hop(t): return bool(re.search(r'(?<![\wÀ-ỹ])(?:chủ\s+trì|làm\s+việc\s+với|kiểm\s+tra|dự\s+và\s+chỉ\s+đạo)(?![\wÀ-ỹ])', t))
def _dong_hop(t):
    """Chữ người soạn gõ ở ô cuộc họp → dòng "Họp …" mà các bước sau nhận ra (chỉ để chúng không coi đó là một mục nội dung)."""
    if not t or re.match(r'Họp\s', t): return t
    m = re.search(_NGAY, t, re.I); b = re.search(r'(?<![\wÀ-ỹ])(sáng|chiều|tối)(?![\wÀ-ỹ])', t, re.I); n = re.search(r'tại\s+((?:[Tt]rụ\s+sở|[Vv]ăn\s+phòng|[Hh]ội\s+trường|[Tt]rung\s+tâm)\s[^,;.]{2,60})', t)
    return 'Họp ' + (b[1].lower() + ' ' if b else '') + (f'{int(m[1]):02d}/{int(m[2]):02d}/{m[3]}' if m and b else f'ngày {int(m[1]):02d}/{int(m[2]):02d}/{m[3]}' if m else 'ngày …') + (', tại ' + n[1].strip() if n else '')
def _viet_ngay(t): return re.sub(r'(?<![\d/])(\d{1,2})/(\d{1,2})/(\d{4})(?![\d/])', lambda m: f'{int(m[1]):02d} tháng {int(m[2]):02d}'.replace(f'tháng {int(m[2]):02d}', f'tháng {int(m[2]):02d}' if int(m[2]) < 3 else f'tháng {int(m[2])}') + f' năm {m[3]}', t)
_CHUC_HOP = r'(?:đồng\s+chí\s+)?(?:Phó\s+)?(?:Thủ\s+tướng|Chủ\s+tịch|Bộ\s+trưởng|Thứ\s+trưởng|Giám\s+đốc|Bí\s+thư|Tổng\s+Giám\s+đốc|Trưởng\s+[Bb]an)'
def _sap_hop(h):
    """QĐ-101: ô cuộc họp gõ theo lối liệt kê ("Họp ngày …, tại …, về việc …, Phó Thủ tướng X chủ trì") → câu đủ: "Ngày …, tại …, Phó Thủ tướng X đã chủ trì cuộc họp về việc …". Không nhận ra đủ thì trả nguyên."""
    m = re.search(r'(?:^|[;,]\s+)(' + _CHUC_HOP + r'\s[^;]*?),?\s+(?:đã\s+)?chủ\s+trì\s*$', h)
    if not m: return h
    ai, S = m[1].strip(' ,'), h[:m.start()]; ngoac = []
    S = re.sub(r'\([^()]*\)', lambda x: ngoac.append(x[0]) or f'\x00{len(ngoac) - 1}\x00', S)
    d = re.search(r'(?:^|(?<=[;,\s]))((?:(?:[Bb]uổi\s+)?(?:[Ss]áng|[Cc]hiều|[Tt]ối)\s+)?(?:[Nn]gày\s+)?(?:\d{1,2}(?:/|\s+tháng\s+)\d{1,2}(?:/|\s+năm\s+)\d{4}|(?<=[Nn]gày\s)…(?:/…/…)?))(?=\s*[;,]|\s+(?:về|tại)|\s*$)', S)
    if d: S = S[:d.start(1)] + S[d.end(1):]
    n = re.search(r'(?:^|(?<=[;,\s]))tại\s+((?:[Tt]rụ\s+sở|[Vv]ăn\s+phòng|[Hh]ội\s+trường|[Tt]rung\s+tâm|[Nn]hà\s+khách|[Uu][Bb]ND|[Tt]ỉnh\s+ủy)[^;,]{0,70}?)(?=\s*[;,]|\s+về\s|\s*$)', S)
    if n: S = S[:n.start()] + S[n.end():]
    S = _gon(re.sub(r'(?:\s*[;,]\s*)+', ', ', S)).strip(' ,;'); S = re.sub(r'\x00(\d+)\x00', lambda x: ngoac[int(x[1])], S)
    if re.match(r'(?:[Cc]uộc\s+họp|[Pp]hiên\s+họp|[Bb]uổi|[Hh]ội\s+nghị)', S): S = S[:1].lower() + S[1:]
    elif re.match(r'[Hh]ọp(?=\s|,|$)', S): S = 'cuộc họp' + S[3:]
    elif not S or re.match(r'về\s', S): S = ('cuộc họp ' + S).strip()
    else: return h
    S = re.sub(r'^((?:cuộc|phiên)\s+họp),\s+(?=về\s)', r'\1 ', S); dd = d[1] if d else ''; dd = dd if not dd or re.search(r'ngày|sáng|chiều|tối', dd, re.I) else 'ngày ' + dd
    return ', '.join(x for x in (dd, 'tại ' + n[1].strip() if n else '') if x) + (', ' if d or n else '') + ai + ' chủ trì ' + S


_NGHE = re.compile(r'^(?:Sau\s+khi\s+(?:nghe|xem\s+xét)|Trên\s+cơ\s+sở\s+(?:báo\s+cáo|ý\s+kiến|nghe)|Qua\s+(?:nghe|báo\s+cáo)|Căn\s+cứ\s+(?:báo\s+cáo|ý\s+kiến)\s(?!số))', re.I)
def mo_dau(p, loai, trich_yeu=''):
    """Đoạn mở đầu thông báo kết luận họp, đúng chữ trên phiếu. Ô cuộc họp chưa thành câu (không nói ai chủ trì) thì để phần mềm dựng như cũ."""
    import su_viec
    if loai != 'Thông báo' or not _la_cau_hop(p['hop']): return ''
    h = _sap_hop(_gon(p['hop']).rstrip(' .;,')); h = re.sub(r'^(?:Họp\s+)(?=(?:sáng|chiều|tối|ngày|tại|trong)\s)', '', h, flags=re.I); h = _hoa(h); h = re.sub(r'(?<!đã\s)(?<![\wÀ-ỹ])chủ\s+trì(?![\wÀ-ỹ])', 'đã chủ trì', h, count=1); h = re.sub(r'(?<=đã chủ trì )(?=họp\s)', 'cuộc ', h); h = re.sub(r'(?<=họp Thường trực Chính phủ), (?=về\s)', ' ', h)
    if g := re.search(r',?\s+do\s+([^,;]{4,90}?)\s+đã\s+chủ\s+trì$', h):                    # "Ngày …, tại …, do PTTg X chủ trì" → "Ngày …, tại …, PTTg X đã chủ trì cuộc họp về …"
        t_ = re.search(r'\s(?:tại\s+)?((?:cuộc\s+họp|buổi\s+(?:họp|làm\s+việc)|phiên\s+họp|hội\s+nghị)\s.+)$', _gon(trich_yeu).rstrip(' .'), re.I); h = h[:g.start()] + ', ' + g[1] + ' đã chủ trì ' + (t_[1] if t_ else 'cuộc họp')
    i = re.search(_NGAY, h, re.I)
    if i: h = h[:i.start()] + _viet_ngay(h[i.start():i.end()]) + h[i.end():]
    ng = next((d['t'] for d in p['boi_canh'] if _NGHE.match(d['t'])), ''); ng = re.sub(r',?\s+(?:đồng\s+chí\s+)?(?:Phó\s+)?(?:Thủ\s+tướng|Chủ\s+tịch|Bộ\s+trưởng|Giám\s+đốc)[^,;]{0,90}?(?:kết\s+luận|có\s+ý\s+kiến|chỉ\s+đạo)[^,;]*$', '', ng).rstrip(' .;,:')
    ai = re.match(r'\s*(?:Thông\s+báo\s+)?(?:ý\s+kiến\s+)?kết\s+luận\s+của\s+(.+?),?\s+(?:tại|về)\s', trich_yeu, re.I); dan = p['cau_dan'].rstrip(' :.') or (ai[1].strip(' ,') + ' kết luận như sau' if ai else '')
    if not dan: return ''
    if not re.search(r'như\s+sau$', dan): dan += ' như sau' if re.search(r'(?:kết\s+luận|ý\s+kiến|chỉ\s+đạo|yêu\s+cầu)$', dan) else ' kết luận như sau'
    return h + '.' + (' ' + su_viec._cau_du(_gon(p['du']).rstrip(' .;')) + '.' if p['du'] else '') + '\n\n' + (ng or 'Sau khi nghe báo cáo và ý kiến phát biểu của các đại biểu dự họp') + ', ' + dan + ':'


def _chu_thich(t):
    """Lời ghi "[chú thích chân trang: các kết luận …]" là chuyện trình bày: giữ phần nội dung, để trong ngoặc đơn."""
    t = re.sub(r'(?<=[:;])\s+[-–+•]\s+(\S+)', lambda m: ' ' + (m[1] if re.match(r'(?:Bộ|Ủy|Sở|Thủ|Phó|Chủ|Văn|Ngân|Tổng|Tập|Công|UBND|Luật|Nghị|Quyết|Quốc|Chính|Hội|Ban|Thanh|Việt)$|[^\W\d_]*[A-ZĐ]{2}', m[1]) else m[1][:1].lower() + m[1][1:]), t)      # gạch đầu dòng dồn vào giữa câu
    return re.sub(r'[\[(]\s*(?:ghi\s+)?chú\s+thích\s+(?:ở\s+|dưới\s+|cuối\s+)*(?:chân\s+|cuối\s+)?trang\s*:\s*(?:văn\s+bản\s+(?=về\s))?([^\[\]()]{6,600})[\])]', r'(\1)', t, flags=re.I)


_CQ_VB = r'((?:Ủy\s+ban\s+nhân\s+dân|UBND|Bộ|Sở|Ngân\s+hàng|Thanh\s+tra|Văn\s+phòng|Tập\s+đoàn|Tổng\s+[Cc]ông\s+ty|Công\s+ty|Hiệp\s+hội|Ban|Viện|Liên\s+đoàn|Phòng)\s[^,;.:]{2,110}?)'
def _xep_vb(t):
    """"Văn bản số X ngày D của cơ quan A kiến nghị B." → "Cơ quan A có Văn bản số X ngày D kiến nghị B.": chỉ đảo chỗ, không đổi chữ nào khác."""
    m = re.match(r'((?:Văn\s+bản|Công\s+văn|Tờ\s+trình|Báo\s+cáo)\s+số\s+\S+?(?:\s+ngày\s+\d{1,2}/\d{1,2}/\d{4})?)\s+của\s+' + _CQ_VB + r'(\s+(?:kiến\s+nghị|đề\s+nghị|báo\s+cáo|đề\s+xuất|xin\s+ý\s+kiến|gửi|trình)\s.+)$', t, re.S)
    return f'{m[2]} có {m[1]}{m[3]}' if m else t


def _xep_cap(L):
    """Người soạn gõ sẵn "1.", "a)" vào đầu dòng: bỏ chữ ấy (máy tự đánh số) và xếp cấp theo nó. "1. …" cấp 0; "a) …" đứng sau một mục số là cấp 1, ý con của nó là cấp 2."""
    LM = ('i', 'ii', 'iii', 'iv', 'v', 'vi', 'vii', 'viii', 'ix', 'x'); lm = [re.match(r'\s*\(?([ivxIVX]{1,4})[.)]\s+(?=\S)', d['t']) for d in L]      # "i.", "ii." gõ sẵn ở đầu các dòng liền nhau: bỏ, máy tự đánh số
    if sum(bool(m) for m in lm) >= 2 and any(m and m[1].lower() == 'ii' for m in lm): L = [dict(d, t=d['t'][m.end():]) if m and m[1].lower() in LM else d for d, m in zip(L, lm)]
    ph_ = [re.match(r'\s*Phần\s+(?:\d{1,2}|[IVX]{1,4}|thứ\s+\w+)\s*[.:)]\s*(?=\S)', d['t']) for d in L]      # "Phần 1. …", "Phần 2. …" gõ sẵn: bỏ nhãn, máy tự đánh số
    if sum(bool(m) for m in ph_) >= 2: L = [dict(d, t=(x := d['t'][m.end():])[:1].upper() + x[1:]) if m else d for d, m in zip(L, ph_)]
    so = [re.match(r'\s*(\d{1,2})[.)]\s+(?=\S)', d['t']) for d in L]; chu = [re.match(r'\s*([a-zđ])[)]\s+(?=\S)', d['t']) for d in L]
    if not any(so[i] and not d['c'] for i, d in enumerate(L)): return [(d['c'], d['t']) for d in L]
    ra, trong = [], False                                                            # trong: đang ở dưới một mục chữ cái
    for i, d in enumerate(L):
        if so[i] and not d['c']: ra.append((0, d['t'][so[i].end():])); trong = False
        elif chu[i] and not d['c'] and ra: ra.append((1, d['t'][chu[i].end():])); trong = True
        elif d['c']: ra.append((2 if trong else 1, d['t'][chu[i].end():] if chu[i] else d['t']))
        else: ra.append((0, d['t'])); trong = False
    for i, (c, t) in enumerate(ra[:-1]):
        if ra[i + 1][0] > c and not t.rstrip().endswith(':'): ra[i] = (c, t.rstrip(' .;') + ':')
    return ra


def dong_vai(p, loai, trich_yeu=''):
    """Phiếu → [(vai, cấp, dòng)]. vai: gui, hop, du, nen (bối cảnh), dan (câu dẫn), viec."""
    ra = []; tb = loai == 'Thông báo'; mo = mo_dau(p, loai, trich_yeu); them = lambda v, c, t: ra.append((v, c, ('    ○ ' if c == 2 else '  + ' if c else '- ') + t))
    if p['gui'] and not tb: them('gui', 0, 'Kính gửi: ' + _cham(p['gui']))
    if p['hop']: them('hop', 0, _cham(_dong_hop(p['hop']) if mo else p['hop']))
    if p['du']: them('du', 0, 'Dự: ' + _cham(p['du']))
    def khoi(vai, L):
        for i, (c, t) in enumerate(_xep_cap(L)): them(vai, c if i else 0, _hoa(_cham(_chu_thich(t))))
    khoi('nen', [dict(d, t=_xep_vb(d['t'])) for d in p['boi_canh'] if not (mo and _NGHE.match(d['t']))])
    if p['cau_dan'] and not mo: them('dan', 0, p['cau_dan'].rstrip(' :.') + ':')
    khoi('viec', p['viec']); return ra


def ban_ghi(p, loai, trich_yeu=''): return '\n'.join(t for _, _, t in dong_vai(p, loai, trich_yeu))


_GIAI = {'PPP': 'đối tác công tư', 'ICAO': 'Tổ chức Hàng không dân dụng quốc tế', 'ODA': 'hỗ trợ phát triển chính thức', 'FDI': 'đầu tư trực tiếp nước ngoài'}
def _giai_tat(t):
    """Thân bài: "UBND" viết đủ; chữ tắt tiếng Anh quen dùng thì lần đầu viết đủ kèm chữ tắt trong ngoặc. Trong ngoặc kép giữ nguyên."""
    P = re.split(r'("[^"]*"|“[^”]*”)', t); da = {w for w in _GIAI if re.search(r'\(' + w + r'\)', t) or re.search(_GIAI[w], t, re.I)}
    for i in range(0, len(P), 2):
        P[i] = re.sub(r'(?<![\wÀ-ỹ/&-])UBND(?=\s+(?:tỉnh|thành|huyện|xã|phường|các|cấp|quận|thị))', 'Ủy ban nhân dân', P[i])
        for w, n in _GIAI.items():
            if w in da: continue
            m = re.search(r'(?<![\wÀ-ỹ/&(-])' + w + r'(?![\wÀ-ỹ/&)-])', P[i])
            if m: P[i] = P[i][:m.start()] + f'{n} ({w})' + P[i][m.end():]; da.add(w)
    return ''.join(P)


def giu_nguyen(yc):
    """Câu căn cứ mở đầu ("Xét báo cáo của … tại văn bản số …") người soạn đã duyệt: không cho mô hình viết lại, vì hay đổi thành việc giao hoặc đổi người làm."""
    ra = []
    for d in yc['y'].split('\n'):
        t = re.sub(r'^\s*[-–+•*]\s*', '', d).strip()
        if re.match(r'.{3,160}như\s+sau\s*:$|.{3,80}yêu\s+cầu\s*:$', t): break
        if re.match(r'(?:Xét|Căn\s+cứ|Theo|Thực\s+hiện|Trên\s+cơ\s+sở)\s', t) and len(t.split()) >= 6: ra.append(t)
    return ra


def dat_chu(bai, yc):
    """Chỗ người soạn ghi rõ trên phiếu thì vào bài đúng chữ ấy: câu kết, dòng "Đồng kính gửi"."""
    import su_viec
    if yc.get('ket'): bai = su_viec.dat_cau_ket(bai, yc['ket'])
    a = re.search(r'(?m)^[ \t]*(?:Kính\s+gửi|THÔNG\s+BÁO|QUYẾT\s+ĐỊNH|CÔNG\s+ĐIỆN)', bai); b = su_viec.NOI_NHAN.search(bai)
    if a and b and a.start() < b.start(): bai = bai[:a.start()] + _giai_tat(bai[a.start():b.start()]) + bai[b.start():]
    def ten(m):                                                                      # đầu đề "Kết luận của Phó Thủ tướng Chính phủ [Họ và tên]" mà phiếu ghi đúng một người giữ chức ấy: điền tên người ấy
        N = set(re.findall(re.escape(re.sub(r'\s+Chính\s+phủ$', '', re.sub(r'\s+', ' ', m[1]))) + r'(?:\s+Chính\s+phủ)?\s+((?:[^\W\d_a-zà-öø-ÿ]\w*\s+){1,3}[^\W\d_a-zà-öø-ÿ]\w*)(?=\s+(?:đã|chủ|kết|có|yêu|dự|giao|tại|về|làm)|\s*[,.;:])', re.sub(r'\s+', ' ', yc['y'] + ' . ' + (yc.get('mo_dau') or '') + ' . ' + (yc.get('ty') or ''))))
        N = {x for x in N if all(w[0].isupper() for w in x.split())}; return m[0] if len(N) != 1 else m[1] + ' ' + N.pop()
    if a and b and a.start() < b.start(): b = su_viec.NOI_NHAN.search(bai); bai = bai[:a.start()] + re.sub(r'((?:Phó\s+)?Thủ\s+tướng(?:\s+Thường\s+trực)?\s+Chính\s+phủ|(?:Phó\s+)?Thủ\s+tướng|Phó\s+Chủ\s+tịch(?:\s+Ủy\s+ban\s+nhân\s+dân\s+(?:tỉnh|thành\s+phố))?)\s+\[Họ và tên\]', ten, bai[a.start():b.start()]) + bai[b.start():]
    if yc.get('dong_gui'): bai = re.sub(r'(?m)^(\s*(-\s+)?)([^\n]*?)[;,]\s+đồng\s+kính\s+gửi\s*:\s*', lambda m: m[1] + m[3] + (';\n- Đồng kính gửi: ' if m[2] else '.\nĐồng kính gửi: '), bai, count=1, flags=re.I)
    return bai


def ap(yc, p, loai, trich_yeu=''):
    """Bản ghi của máy, thay bằng đúng những gì người soạn đã xem và sửa."""
    p = _tach_ket(sach(p)); goc = tu(yc, loai); yc = dict(yc, y=ban_ghi(p, loai, trich_yeu), ket=p['ket'], mo_dau=mo_dau(p, loai, trich_yeu), ty=trich_yeu, vai=[(v, c) for v, c, _ in dong_vai(p, loai, trich_yeu)], dong_gui=bool(re.search(r'đồng\s+kính\s+gửi', p['gui'], re.I))); yc['_sua'] = ban_ghi(sach(goc), loai, trich_yeu) != yc['y']
    if (p['ky_chuc'], p['ky_ten']) != (goc['ky_chuc'], goc['ky_ten']):
        nguoc = {v.lower(): k for k, v in CHUC.items()}; chu = p['ky_chuc'].strip(' .'); kt = re.match(r'KT\.\s*[^,]+,\s*(Phó\s.+)$', chu, re.I); chu = kt[1] if kt else chu; chuc = nguoc.get(chu.lower(), chu); yc['ky'] = {'chuc': chuc, 'ten': p['ky_ten'], 'dung': True} if chuc or p['ky_ten'] else None
        dan = re.sub(r'\s*Trình\s+[^.]{2,80}?\s+ký\.', '', yc.get('dan') or '').strip(); yc['dan'] = (dan + (f" Trình {_gon(chuc + ' ' + p['ky_ten'])} ký." if yc['ky'] else '')).strip()
    if p['nhan'] != goc['nhan']: yc['noi_nhan'] = [x + (' (để b/c)' if re.search(r'Thủ\s+tướng|TTg', x) and not re.search(r'[Tt]rợ\s+lý', x) else '') for x in p['nhan']]; yc['nn_du'] = bool(p['nhan'])
    return _mo_tat(yc)


def _mo_tat(yc):
    """Người soạn gõ chữ viết tắt vào phiếu thì vẫn viết đủ như khi đọc đề; chữ chưa chắc nghĩa thì để bước sau hỏi mô hình và báo."""
    import chu_tat, chuan_yeu_cau as C
    bao = []; y = C.mo_viet_tat(yc['y'], bao); y, _, ngo = chu_tat.mo(y, (yc.get('dan') or '') + ' ' + ' '.join(yc.get('noi_nhan') or []), loai_tru=list(bao) + list(C.HAI_NGHIA)); con = lambda w: re.search(r'(?<![\wÀ-ỹ/&.-])' + re.escape(w) + r'(?![\wÀ-ỹ/&]|-[A-ZĐ])', y)
    cu = [w for w in yc.get('chua_ro') or [] if con(w)]; la = [w for w in dict.fromkeys(re.findall(r'(?<![\wÀ-ỹ/&.-])([A-ZĐ]{2,}[A-ZĐ&]*)(?![\wÀ-ỹ/&]|-[A-ZĐ])', y)) if w not in C.DUOC_GIU and w not in cu and w not in bao and not re.fullmatch(r'[IVXLC]+', w) and f'({w})' not in y] if y != yc['y'] or yc.get('_sua') else []
    nn = [C.mo_viet_tat(x) for x in yc.get('noi_nhan') or []]
    return {**{k: x for k, x in yc.items() if k != '_sua'}, 'y': y, 'noi_nhan': nn, 'chua_ro': list(dict.fromkeys(cu + [w for w in bao if con(w)] + la)), 'ngo': {**{w: L for w, L in (yc.get('ngo') or {}).items() if con(w)}, **{w: L for w, L in ngo.items() if con(w)}, **{w: [] for w in la if w not in ngo and w not in (yc.get('ngo') or {}) and w not in C.HAI_NGHIA}}}


def hieu(p):
    """Phiếu → các mẩu có nhãn, cho bước soát bài cuối cùng so từng ý."""
    p = sach(p); return [('B', d['t']) for d in p['boi_canh']] + [('V', d['t']) for d in p['viec']] + [('H', x) for x in (p['hop'], p['du'], p['cau_dan'] if p['hop'] else '') if x] + [('D', x) for x in p['dan']]


# ---------- chỗ nên xem kỹ
def _cau(t): return [c.strip() for c in re.split(r'(?<=[.;!?])\s+(?=[^\W\d_]|["“(\[])', _gon(t)) if c.strip()]
_HOI_CHUYEN = re.compile(r'(?<![\wÀ-ỹ])(?:nhé|nha|nghen|ạ|hen|hả|giùm|giúp\s+(?:anh|chị|em|mình)|kẻo|khỏi\s+(?:cần|phải)|đừng|chừa|chấm\s+chấm|văn\s+thư\s+điền|bỏ\s+ngỏ|nhắn|gạch\s+đi|bản\s+nháp|trang\s+(?:rưỡi|thôi)|(?:nửa|một|hai|\d)\s+trang|đoạn\s+(?:này|đó|sau|trên)|câu\s+dẫn|ngắt\s+(?:câu|vế)|gộp\s+(?:một|vào|lại)|ý\s+này|lát\s+(?:chị|anh)|\?\s*$)(?![\wÀ-ỹ])|\?\s*$', re.I)
_NOI_VE_BAI = re.compile(r"""(?<![\wÀ-ỹ])(?:mỗi\s+\S+\s+một\s+(?:mục|đoạn|câu)|gạch\s+(?:đầu\s+dòng|việc)|chủ\s+ngữ|chính\s+tả|(?:chữ|viết)\s+tắt|(?:để|đặt|tách|gộp|xếp)\s+(?:\S+\s+){0,2}(?:thành|trước|vào)\s+(?:một\s+|các\s+)?(?:mục|khoản|đoạn|gạch|câu)
  |đoạn\s+(?:dẫn|một|hai|ba|đầu|cuối)|(?:hai|ba|bốn|\d)\s+đoạn|đủ\s+(?:hai|ba|bốn|\d)\s+(?:ý|mục)|(?:câu|dòng)\s+(?:cuối|kết|đầu|quen|mở|dẫn)|(?:cả\s+)?(?:bài|thông\s+báo|công\s+văn|văn\s+bản|công\s+điện)\s+chỉ\s+(?:có|cần|nêu)|chỉ\s+(?:vậy|thế|nhiêu)|(?:không|chưa|đừng)\s+(?:có|ghi|cần|đặt|thêm|nêu|nhắc|kê|liệt\s+kê)\s+(?:\S+\s+){0,2}(?:hạn|thêm|lại|tên|số|gì|ai)
  |không\s+cần\s+(?:liệt|nêu|ghi|nhắc|kể|viết)|không\s+giao\s+việc|bỏ\s+hết|lấy\s+theo\s+(?:tin|bản|cái)|nhầm\s+(?:vai|người|nơi|nguồn|nghị|số|tên|chỗ)|chỗ\s+nhầm|cấm\s+lẫn|đừng\s+lẫn|chữ\s+dùng\s+là|dùng\s+chữ|(?:dựng|soạn|thảo|viết|làm)\s+(?:giúp\s+)?(?:thông\s+báo|công\s+văn|công\s+điện|cv|tb)|viết\s+(?:ra|từ\s+đầu|lại|liền|gọn|ngắn)|thứ\s+tự\s+(?:này|sau|dưới)|(?:nhóm|mục|ý)\s+dưới\s+đây|báo\s+cáo\s+lại\s*:\s*không|vay\s+thoi|khong\s+co\s+han|nhe)(?![\wÀ-ỹ])
  |\[\s*[xX]?\s*\]|\[[^\]\d…]{4,}\]|\([^)]{0,60}(?:ghi|viết|để\s+trống|sửa\s+câu|gỡ\s+băng|đọc\s+lại|hỏi\s+lại)[^)]{0,60}\)|(?:^|[.;:]\s)(?:hạn|thủ\s+tục|ai\s+\S+)[^.;?]{0,40}\?""", re.I | re.X)
def giong_dan(c):
    """Câu này giống lời nói riêng với người soạn?"""
    import sap_de as S
    c = re.sub(r'(?<![\wÀ-ỹ])(ngành|dự\s+án|xã|huyện|đơn\s+vị|địa\s+phương|ấp|thôn|phường)\s+mình(?![\wÀ-ỹ])', r'\1', re.sub(r'\[[A-ZĐÀ-Ỹ ]{4,}\]|đoạn\s+(?:đầu|cuối)\s+(?=[A-ZĐ])', ' ', _gon(c)))      # QĐ-111: "dự án mình quản", "đoạn đầu Nguyễn Xiển" là nội dung
    c = _gon(c); q = re.sub(r'"[^"]*"|“[^”]*”', ' ', S._KHONG_DAN.sub(' ', c))
    return S.la_dan(c) or bool(_NOI_VE_BAI.search(q)) or bool(_HOI_CHUYEN.search(q)) or bool(re.search(r'(?<![\wÀ-ỹ])(?:em|anh|chị|tôi|mình|(?<!\()(?:e|a|c)(?!\)))(?![\wÀ-ỹ.])', q)) and not re.search(r'(?<![\wÀ-ỹ])(?:trẻ|các|những|đàn|người)\s+(?:em|anh|chị)', c)


_DAN_DAU = re.compile(r"""^\W*(?:(?:(?:phần|đoạn|câu|ý|dòng|chỗ)\s+(?:mở(?:\s+(?:đầu|bài))?|đầu|kết(?:\s+luận)?|cuối|thân|giữa|tiếp|sau)|mở\s+(?:đầu|bài|đoạn)|kết\s+(?:bài|đoạn|lại|thì)|thân\s+(?:bài|tb|cv|cđ))(?:\s+(?:thì|là|nên|phải|cần|kể|nêu|nhắc|nói|ghi|viết|ngắn|gọn|ngắn\s+gọn|bảo|cho)){0,3}\s*(?::|,|(?<=kể|êu|ắc|ói|hi|ết|hì|là|ảo)(?=\s))
  |(?:tiếp\s+(?:đó|theo|đến|là)|sau\s+đó|xong|rồi|cuối(?:\s+cùng)?|đầu\s+tiên|trước\s+(?:hết|tiên)|kể\s+xong)\s+(?:thì\s+|là\s+)?(?:nhắc|nêu|kể|ghi|nói|viết|đến|tới|chốt|thêm|đưa)(?:\s+(?:đến|tới|lại|rõ|qua|sơ))?(?:\s+(?:lời|ý|việc|câu|mạnh\s+tay\s+vào|các|những))?
  |(?:kể|nêu|nhắc|tóm|liệt\s+kê|ghi|chốt|thêm)\s+(?:tên|qua|sơ|lại|ra|gọn|một\s+câu|mấy)(?:\s+[^\s:]+){0,8}\s*:|(?:nêu|kể|nói)\s+[^:]{3,30}\s+trước\s*:|(?:giao\s+việc|nói|ghi|để)\s+luôn\s+(?:trong|ở|vào)\s+[^:]{3,20}:
  |(?:phải|nên|cần|nhớ)\s+(?:có|giữ(?:\s+được)?|thêm|đưa)\s+(?:ý|câu|đoạn|chữ)(?![\wÀ-ỹ])\s*:?|(?:cũng\s+)?trong\s+(?:điểm|mục|ý|phần|đoạn)\s+này\s+(?:có|thêm|nêu)(?:\s+ý)?|vẫn\s+mục\s+\S+,|(?:một|hai|vài)\s+câu\s+(?:thôi|là|về)(?:,\s+là)?|vì\s+sao\s+(?:ra|phải\s+ra|có)\s+(?:văn\s+bản|công\s+văn|công\s+điện|thông\s+báo)\s*[:?]
  |(?:tên\s+việc|cách\s+viết|cách\s+trình\s+bày|yêu\s+cầu\s+(?:soạn|viết|trình\s+bày)|loại(?:\s+(?:vb|văn\s+bản))?|ghi\s+chú(?:\s+(?:riêng|cho\s+người\s+soạn))?|lưu\s+ý\s+(?:khi\s+(?:soạn|viết)|cho\s+người\s+soạn)|mẩu\s+\w+(?:\s*[-–]\s*[^:]{2,40})?|văn\s+bản\s+nêu\s+tên)\s*:|mẩu\s+\w+\s|(?:cho|giao)\s+ai,\s+[^:]{2,20}:|(?:ai|cái\s+gì|vì\s+sao|bao\s+giờ|làm\s+gì|hạn|ở\s+đâu)(?:\s+[^\s?:.]+){0,5}\s*\?
  |(?:phòng|vụ|tổ|ban|bộ\s+phận|văn\s+thư)\s+(?:[^\s,.:;]+\s+){1,4}?(?:xử\s+lý|soạn|dự\s+thảo|tham\s+mưu)\s+(?:giúp\s+)?(?:văn\s+bản|công\s+văn|tờ\s+trình|cv|tb|cđ|thông\s+báo|công\s+điện)(?![\wÀ-ỹ]))""", re.I | re.X)
_DAN_GIUA = re.compile(r"""\((?:[^()]{0,30}\s)?(?:dài\s+nhất|ngắn\s+thôi|dùng\s+(?:chữ\s+)?["“'][^()]{2,30}|chỉ\s+(?:ghi|nêu|cần)[^()]{0,30}|(?:vẫn\s+)?(?:để|giữ)\s+(?:nguyên|mục|ý|chữ|câu)[^()]{0,30}|không\s+(?:ghi|nêu|cần)[^()]{0,30}|\d\s+(?:gạch|dòng|câu|ý))\)
  |,?\s*(?<![\wÀ-ỹ])(?:để\s+(?:ở\s+)?(?:mục|ý|đoạn)\s+(?:một|hai|ba|bốn|đầu|cuối|\d)|(?:cái|câu|ý|chỗ|số|đoạn)\s+này\s+(?:ghi|viết|để|thêm|bỏ|phải|cần|nhớ|đừng)(?:\s+(?:vô|vào|ra|lại))?|bản\s+(?:cũ|trước|nháp)\s+(?:không|chưa|thiếu|có|bị|em|ghi|viết)|(?:phải|cần|nhớ)\s+(?:giữ|dùng)\s+(?:được\s+|đúng\s+|nguyên\s+)?(?:ý|chữ|câu|từ)|\d\s+gạch(?![\wÀ-ỹ])|câu\s+chữ|(?:bảng|phụ\s+lục)[^.;]{0,30}(?:chỉ\s+cần|khỏi)\s+(?:chú|ghi|kèm|nêu))(?![\wÀ-ỹ])""", re.I | re.X)
def cum_dan(c):
    """QĐ-111: cụm chữ trong câu là lời nói về cách dựng bài ("Mở bài kể:", "(dài nhất)", "để mục một"). '' nếu không thấy."""
    c = _gon(c); m = _DAN_DAU.match(c) or _DAN_GIUA.search(re.sub(r'(?<!dùng )(?<!dùng chữ )(?:"[^"]*"|“[^”]*”)', lambda x: ' ' * len(x[0]), c)); return m[0].strip(' ,') if m else ''


def kieu_nghi(c, chac=False):
    """'' không nghi · 'dan' cả câu là lời dặn, chuyển đi được · 'lan' lời dặn lẫn trong câu có nội dung: chỉ báo, không cho chuyển cả câu kẻo mất nội dung."""
    import doc_de as D, sap_de as S
    if not chac and not giong_dan(c): return ''
    q = re.sub(r'\([^)]*\)', ' ', c); nd = bool(S._SH.search(q)) + bool(S.cac_bo(q)) + bool(re.search(r'\d{1,2}/\d{1,2}|\d+\s*(?:%|tỷ|triệu|người|hộ|xã)', q)) + (len(q.split()) >= 16) + bool(D._CO_VIEC.search(q))
    return 'lan' if nd >= 2 else 'dan'


def _so_lieu(c): return bool(re.search(r'(?<![\d/])\d[\d.,]*\s*(?:%|tỷ|triệu|nghìn|ca|hs|hồ\s+sơ|người|hộ|xã|trường|m2|ha|km|con|công|huyện)(?![\wÀ-ỹ])', c)) or giong_noi_dung(c)
TO_THEM = False      # QĐ-111: hai nguồn tô thêm KHÔNG đạt mốc trên 24 đề mới (bắt 53%, cần 80%; nhầm 1,2 câu mỗi phiếu), nên tắt; bật lại khi có cách làm đạt mốc
def do_nghi(c, mau=()):
    """QĐ-111: một câu trên phiếu → [] hoặc [câu, kiểu, cụm]. Ba nguồn: giọng nói riêng (mẫu câu), cụm chữ dựng bài, và chỗ mô hình từng xếp mẩu này vào lời dặn mà phần mềm vẫn giữ lại.
    mau: [(chữ của mẩu, loại mô hình xếp, có cần đọc không, (bản học thêm: loại, cần))]. Chỉ tô để người soạn xem, không tự bỏ câu nào."""
    import sap_de as S
    k = kieu_nghi(c)
    if not TO_THEM: return [c, k, ''] if k else []
    g = cum_dan(c)
    if g: con = len(S.tieng(_gon(c).replace(g, ' '))); return [c, 'lan' if k == 'lan' or con >= 4 else 'dan', g if con >= 4 else '']
    if k: return [c, k, '']
    w = set(S.tieng(c)); L = [(len(w & x[0]) / len(w), -len(x[0]), x) for x in mau] if w else []
    if L and (m := max(L, key=lambda x: x[:2]))[0] >= .5:
        _, n, q, them = m[2]; nghi = n == 'D' and (q in ('K', 'L') or not _so_lieu(c)) or them == ('D', 'K') and not _so_lieu(c)
        if nghi: return [c, kieu_nghi(c, True), '']
    return []


def giong_noi_dung(c):
    """Câu đang nằm ở lời dặn mà có việc, hạn, số hiệu, tên cơ quan và không có dấu hiệu dặn dò?"""
    import doc_de as D, sap_de as S
    c = _gon(c)
    if giong_dan(c) or D._GIAO_SOAN.search(c) or re.search(r'nơi\s+nhận|(?<![\wÀ-ỹ])ký(?![\wÀ-ỹ])|kính\s+gửi|^\W*gửi\s', c, re.I): return False
    return len(c.split()) >= 4 and bool(S._SH.search(c) or D._CO_VIEC.search(c) or S.cac_bo(c) or re.search(r'(?:trước|chậm\s+nhất|trong)\s+(?:ngày|tháng|quý)|\d{1,2}/\d{1,2}', c))


def chua_thay(y, p, trich_yeu=''):
    """Câu của đề không thấy ở ô nào của phiếu."""
    import doc_de as D, sap_de as S
    KW = [S.tieng(x) for x in ['Kính gửi công văn cho ' + p['gui'] if p['gui'] else '', p['hop'], 'Dự ' + p['du'] if p['du'] else '', p['cau_dan'], trich_yeu, f"Trình {p['ky_chuc']} {p['ky_ten']} người ký" if p['ky_chuc'] or p['ky_ten'] else '', 'Nơi nhận thêm gửi ' + ' '.join(p['nhan']) if p['nhan'] else '', *(d['t'] for k in O_DONG for d in p[k]), *p['dan']] if x]; ra = []
    for q in D.cat(y or ''):
        t = _gon(q['t']); w = S.tieng(t)
        if len(w) >= 3 and max((len(w & x) for x in KW), default=0) < .55 * len(w): ra.append(t)
    return ra


def _am(t):
    """Chữ đã mở viết tắt, chữ thường, tách tiếng; kèm vị trí trong chữ gốc để trích lại."""
    return [(m[0].lower(), m.start(), m.end()) for m in re.finditer(r'[\wÀ-ỹ]+(?:[/&-][\wÀ-ỹ]+)*', t)]
def cum_roi(y, p, trich_yeu='', it_nhat=5):
    """Cụm từ 5 tiếng liền trở lên của đề không thấy ở đâu trên phiếu: máy làm rơi một phần câu."""
    import chuan_yeu_cau as C, chu_tat, doc_de as D
    mo = lambda t: chu_tat.mo(C.mo_viet_tat(t), '', ep=True)[0]; P = '\n'.join([p['gui'], p['hop'], p['du'], p['cau_dan'], trich_yeu, p['ky_chuc'] + ' ' + p['ky_ten'], *p['nhan'], *(d['t'] for k in O_DONG for d in p[k]), *p['dan']])
    co = set()
    for d in (P + '\n' + mo(P)).split('\n'): w = [a for a, _, _ in _am(d)]; co |= set(zip(w, w[1:])); co |= set(w[:1]) if len(w) == 1 else set()
    so = {x.lstrip('0') for x in re.findall(r'\d+', P)}; ra = []
    for q in D.cat(y or ''):
        t = _gon(mo(q['t'])); w = _am(t); thay = [False] * len(w)
        for i in range(len(w) - 1):
            if (w[i][0], w[i + 1][0]) in co: thay[i] = thay[i + 1] = True
        thay = [x or bool(re.search(r'\d', a)) and a.split('/')[0].lstrip('0') in so for x, (a, _, _) in zip(thay, w)]
        i = 0
        while i < len(w):
            if thay[i]: i += 1; continue
            j = i
            while j < len(w) and not thay[j]: j += 1
            c = t[w[i][1]:w[j - 1][2]]
            if j - i >= it_nhat and not giong_dan(c) and not re.match(r'\W*(?:kính\s+gửi|(?:nhờ|đề\s+nghị)\s|(?:làm|soạn|viết)\s+(?:công\s+văn|thông\s+báo|công\s+điện)|(?:phần|yêu\s+cầu|việc|ý)\s+(?:thứ\s+)?(?:một|nhất|hai|ba|bốn|tư|năm)\s+là)', c, re.I): ra.append(c)
            i = j
    return ra


def _trich_thieu(x, p):
    """Lời dặn có chữ trong ngoặc kép phải nằm trong bài ('nhớ chữ "nếu có"', 'có hạn "trước ngày …"') mà nội dung chưa có."""
    nd = _gon(' '.join([p['cau_dan'], *(d['t'] for k in O_DONG for d in p[k])])).lower()
    return not re.search(r'đừng|không\s+(?:ghi|viết|dùng|để)|bỏ', x, re.I) and any(q.strip(' .…').lower() not in nd for q in re.findall(r'["“]([^"”]{4,80})["”]', x) if q.strip(' .…'))


def soat(y, p, loai, trich_yeu='', mau=(), chac=None):
    import sap_de as S
    M = [(set(S.tieng(x[0])), x[1], x[2], tuple(x[3]) if len(x) > 3 and x[3] else ()) for x in mau or ()]; p = sach(p); nghi = lambda L: [[g for c in _cau(d['t']) for g in [do_nghi(c, M)] if g] for d in L]; ng = __import__('do_chac').trong_so()['goc']['nguong'] if chac else 0
    if chac: nghi_ = lambda o: [[[c, kieu_nghi(c, True), ''] for c in _cau(d['t']) if chac.get((o, c), 0) > ng] for d in p[o]]      # QĐ-112: mô hình tự nói mức chắc chắn
    ra = {'boi_canh': nghi_('boi_canh') if chac else nghi(p['boi_canh']), 'viec': nghi_('viec') if chac else nghi(p['viec']), 'dan': [giong_noi_dung(x) or _trich_thieu(x, p) for x in p['dan']], 'chua_thay': chua_thay(y, p, trich_yeu), 'trong': []}
    try: ra['chua_thay'] += [c for c in cum_roi(y, p, trich_yeu) if not any(c in z or z in c for z in ra['chua_thay'])]
    except Exception: pass                                                          # phép dò thêm, hỏng thì thôi, không chặn phiếu
    if loai in ('Công văn', 'Công điện') and not p['gui']: ra['trong'].append('Chưa thấy đề nói gửi ai.')
    if loai == 'Thông báo' and not re.search(r'\d{1,2}/\d{1,2}|ngày\s+\d', p['hop']) and re.search(r'họp|kết\s+luận|làm\s+việc', trich_yeu + ' ' + p['hop'], re.I): ra['trong'].append('Chưa thấy ngày họp.')
    if not p['ky_chuc'] and not p['ky_ten']: ra['trong'].append('Chưa thấy đề nói ai ký.')
    if p['ky_ten'].startswith('…'): ra['trong'].append(f"Đề chỉ ghi tên gọi “{p['ky_ten'].lstrip('… ')}” của người ký, cần điền đủ họ tên.")
    if '…' in p['cau_dan']: ra['trong'].append('Câu dẫn mới có tên gọi của người cho ý kiến, cần điền đủ họ tên.')
    if not p['viec']: ra['trong'].append('Chưa thấy việc nào được giao.')
    if any(re.search(r'(?:trước|chậm\s+nhất|muộn\s+nhất|ngày)\s+(?:ngày\s+)?(?:…|\.{2,})', d['t']) for k in O_DONG for d in p[k]): ra['trong'].append('Có hạn hoặc ngày còn để trống.')
    return ra
