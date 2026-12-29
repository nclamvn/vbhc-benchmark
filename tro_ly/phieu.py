"""QĐ-98 · Phiếu xem trước. Máy đọc lời giao việc xong thì dừng; người soạn xem, sửa phiếu này rồi mới cho soạn.
  tu(yc, …)      bản ghi máy hiểu → phiếu có ô (gửi ai, họp, bối cảnh, câu dẫn, việc giao, người ký, nơi nhận, lời dặn riêng)
  ap(yc, phiếu)  phiếu người soạn đã sửa → bản ghi cho bước soạn. Lấy đúng chữ của người soạn, không đọc lại, không suy đoán thêm.
  soat(y, phiếu) chỗ máy thấy nên xem kỹ: câu giống lời dặn nằm trong nội dung, câu của đề chưa thấy ở đâu, ô còn trống."""
import re
import do_phu
_gon = lambda s: re.sub(r'\s+', ' ', str(s or '')).strip()
_CAU_DAN = re.compile(r'^(?P<ai>[^:]{3,160}?),?\s+(?:có\s+ý\s+kiến(?:\s+chỉ\s+đạo)?(?:\s+như\s+sau)?|yêu\s+cầu|kết\s+luận(?:\s+như\s+sau)?|chỉ\s+đạo(?:\s+như\s+sau)?)\s*:\s*$')
CHUC = {'PCN': 'Phó Chủ nhiệm', 'BTCN': 'Bộ trưởng, Chủ nhiệm', 'PTTg': 'Phó Thủ tướng', 'TTg': 'Thủ tướng', 'PCT': 'Phó Chủ tịch', 'CT': 'Chủ tịch', 'PCVP': 'Phó Chánh Văn phòng', 'CVP': 'Chánh Văn phòng', 'PGĐ': 'Phó Giám đốc', 'GĐ': 'Giám đốc', 'BT': 'Bộ trưởng'}
O_CHU = ('gui', 'hop', 'du', 'cau_dan'); O_DONG = ('boi_canh', 'viec')


def _hoa(s): return s[:1].upper() + s[1:]
def _cham(s): s = _gon(s).rstrip(' ;,'); return s if not s or s[-1] in '.:?!…' else s + '.'


def tu(yc, loai, hieu=(), ghi=()):
    p = {'gui': '', 'hop': '', 'du': '', 'cau_dan': '', 'boi_canh': [], 'viec': []}; L = []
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
    p['bao'] = [_hoa(_gon(x)) for x in ghi]; return p


def sach(p):
    """Phiếu gửi từ trình duyệt: chỉ nhận đúng các ô đã biết, đúng kiểu, có giới hạn độ dài."""
    if not isinstance(p, dict): raise ValueError('phiếu sai kiểu')
    s = lambda x, n=6000: _gon(str(x or ''))[:n]; ra = {k: s(p.get(k)) for k in O_CHU + ('ky_chuc', 'ky_ten')}
    for k in O_DONG: ra[k] = [{'c': 1 if d.get('c') else 0, 't': s(d.get('t'))} for d in (p.get(k) or [])[:200] if isinstance(d, dict) and s(d.get('t'))]
    for k in ('nhan', 'dan'): ra[k] = [s(x, 1500) for x in (p.get(k) or [])[:120] if s(x)]
    return ra


def ban_ghi(p, loai):
    ra = []
    if p['gui'] and loai != 'Thông báo': ra.append('- Kính gửi: ' + _cham(p['gui']))
    if p['hop']: ra.append('- ' + _cham(p['hop']))
    if p['du']: ra.append('- Dự: ' + _cham(p['du']))
    dong = lambda L: [('  + ' if d['c'] and i else '- ') + _hoa(_cham(d['t'])) for i, d in enumerate(L)]
    ra += dong(p['boi_canh'])
    if p['cau_dan']: ra.append('- ' + p['cau_dan'].rstrip(' :.') + ':')
    return '\n'.join(ra + dong(p['viec']))


def ap(yc, p, loai):
    """Bản ghi của máy, thay bằng đúng những gì người soạn đã xem và sửa."""
    p = sach(p); goc = tu(yc, loai); yc = dict(yc, y=ban_ghi(p, loai)); yc['_sua'] = ban_ghi(sach(goc), loai) != yc['y']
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
    p = sach(p); return [('B', d['t']) for d in p['boi_canh']] + [('V', d['t']) for d in p['viec']] + [('H', x) for x in (p['hop'], p['du']) if x] + [('D', x) for x in p['dan']]


# ---------- chỗ nên xem kỹ
def _cau(t): return [c.strip() for c in re.split(r'(?<=[.;!?])\s+(?=[^\W\d_]|["“(\[])', _gon(t)) if c.strip()]
_HOI_CHUYEN = re.compile(r'(?<![\wÀ-ỹ])(?:nhé|nha|nghen|ạ|hen|hả|giùm|giúp\s+(?:anh|chị|em|mình)|kẻo|khỏi\s+(?:cần|phải)|đừng|chừa|chấm\s+chấm|văn\s+thư\s+điền|bỏ\s+ngỏ|nhắn|gạch\s+đi|bản\s+nháp|trang\s+(?:rưỡi|thôi)|(?:nửa|một|hai|\d)\s+trang|đoạn\s+(?:này|đó|sau|trên)|câu\s+dẫn|ngắt\s+(?:câu|vế)|gộp\s+(?:một|vào|lại)|ý\s+này|lát\s+(?:chị|anh)|\?\s*$)(?![\wÀ-ỹ])|\?\s*$', re.I)
def giong_dan(c):
    """Câu này giống lời nói riêng với người soạn?"""
    import sap_de as S
    c = _gon(c); q = re.sub(r'"[^"]*"|“[^”]*”', ' ', S._KHONG_DAN.sub(' ', c))
    return S.la_dan(c) or bool(_HOI_CHUYEN.search(q)) or bool(re.search(r'(?<![\wÀ-ỹ])(?:em|anh|chị|tôi|mình|(?<!\()(?:e|a|c)(?!\)))(?![\wÀ-ỹ.])', q)) and not re.search(r'(?<![\wÀ-ỹ])(?:trẻ|các|những|đàn|người)\s+(?:em|anh|chị)', c)


def kieu_nghi(c):
    """'' không nghi · 'dan' cả câu là lời dặn, chuyển đi được · 'lan' lời dặn lẫn trong câu có nội dung: chỉ báo, không cho chuyển cả câu kẻo mất nội dung."""
    import doc_de as D, sap_de as S
    if not giong_dan(c): return ''
    q = re.sub(r'\([^)]*\)', ' ', c); nd = bool(S._SH.search(q)) + bool(S.cac_bo(q)) + bool(re.search(r'\d{1,2}/\d{1,2}|\d+\s*(?:%|tỷ|triệu|người|hộ|xã)', q)) + (len(q.split()) >= 16) + bool(D._CO_VIEC.search(q))
    return 'lan' if nd >= 2 else 'dan'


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


def soat(y, p, loai, trich_yeu=''):
    p = sach(p); nghi = lambda L: [[[c, k] for c in _cau(d['t']) for k in [kieu_nghi(c)] if k] for d in L]
    ra = {'boi_canh': nghi(p['boi_canh']), 'viec': nghi(p['viec']), 'dan': [giong_noi_dung(x) or _trich_thieu(x, p) for x in p['dan']], 'chua_thay': chua_thay(y, p, trich_yeu), 'trong': []}
    try: ra['chua_thay'] += [c for c in cum_roi(y, p, trich_yeu) if not any(c in z or z in c for z in ra['chua_thay'])]
    except Exception: pass                                                          # phép dò thêm, hỏng thì thôi, không chặn phiếu
    if loai in ('Công văn', 'Công điện') and not p['gui']: ra['trong'].append('Chưa thấy đề nói gửi ai.')
    if loai == 'Thông báo' and not re.search(r'\d{1,2}/\d{1,2}|ngày\s+\d', p['hop']) and re.search(r'họp|kết\s+luận|làm\s+việc', trich_yeu + ' ' + p['hop'], re.I): ra['trong'].append('Chưa thấy ngày họp.')
    if not p['ky_chuc'] and not p['ky_ten']: ra['trong'].append('Chưa thấy đề nói ai ký.')
    if not p['viec']: ra['trong'].append('Chưa thấy việc nào được giao.')
    if any(re.search(r'(?:trước|chậm\s+nhất|muộn\s+nhất|ngày)\s+(?:ngày\s+)?(?:…|\.{2,})', d['t']) for k in O_DONG for d in p[k]): ra['trong'].append('Có hạn hoặc ngày còn để trống.')
    return ra
