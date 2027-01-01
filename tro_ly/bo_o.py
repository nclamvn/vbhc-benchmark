"""QĐ-110 · Điền nốt các ô của phiếu mà bước dựng phiếu bỏ sót dù đề có nói: người ký, cuộc họp, câu dẫn, nơi nhận, nơi gửi.
bo(phiếu, đề, loại, cơ quan, trích yếu, thô) → phiếu. `tho`: các câu trả lời nguyên văn của mô hình về các ô. Chỉ nhận chữ có trong đề; chỗ đề chỉ nói một phần thì ghi "…" để người soạn điền. Tất định."""
import re
import chuan_yeu_cau as C
from chu_tat import HOA
_gon = lambda s: re.sub(r'\s+', ' ', str(s or '')).strip()
_hoa = lambda s: s[:1].upper() + s[1:]
_am = lambda s: re.findall(r'[\wÀ-ỹ]+', str(s or '').lower())
_T = r'[' + HOA + r'][a-zà-ỹđ]+'
_TEN = _T + r'(?:\s+' + _T + r'){1,3}'                                                 # họ tên đủ: từ hai tiếng
_XH = r'(?:(?<![\wÀ-ỹ])(?i:đ/c|đồng\s+chí|anh|chị|ông|bà|a|c)\.?\s*)'
_CHAM = re.compile(r'(?:(?<![\wÀ-ỹ.])(?:[' + HOA + r']|TL|KT|TM|TUQ|TP|TT|Q|H|đ/c|Mr|Ms)|\d)$')
def _cau(t):
    """Tách câu; dấu chấm sau "A.", "P.", "KT.", "TP." không phải hết câu."""
    ra = []
    for d in t.split('\n'):
        i = 0
        for m in re.finditer(r'[.;?!](?=\s+[' + HOA + r'\[(])', d):
            if m[0] == '.' and _CHAM.search(d[:m.start()]): continue
            ra.append(d[i:m.end()]); i = m.end()
        ra.append(d[i:])
    return [x.strip() for x in ra if x.strip()]
_TRUONG = [(r'(?:Bộ\s+trưởng|BT)\s?[,-]?\s*(?:Chủ\s+nhiệm|CN)|BTCN', 'Phó Chủ nhiệm'), (r'(?:Chánh\s+(?:VP|Văn\s+phòng)|CVP)', 'Phó Chánh Văn phòng'), (r'Chủ\s+tịch|CT', 'Phó Chủ tịch'), (r'Tổng\s+[Gg]iám\s+đốc|TGĐ', 'Phó Tổng Giám đốc'), (r'Giám\s+đốc|GĐ', 'Phó Giám đốc'), (r'Trưởng\s+ban', 'Phó Trưởng ban'), (r'Cục\s+trưởng', 'Phó Cục trưởng'), (r'Trưởng\s+phòng', 'Phó Trưởng phòng'), (r'Viện\s+trưởng', 'Phó Viện trưởng'), (r'Hiệu\s+trưởng', 'Phó Hiệu trưởng'), (r'Thủ\s+tướng|TTg', 'Phó Thủ tướng'), (r'Bộ\s+trưởng|BT', 'Thứ trưởng')]
_TR = '|'.join(a for a, _ in _TRUONG)
_KY = re.compile(r'(?<!đăng\s)(?<![\wÀ-ỹ])ký(?![\wÀ-ỹ])(?!\s+(?:kết|duyệt|ban|hợp|văn|biên|hiệp|cam|thỏa|thoả|năm|quyết|nghị|số|họp|xong|tên|nhận))', re.I)
_HO = r'(?:Nguyễn|Trần|Lê|Phạm|Hoàng|Huỳnh|Phan|Vũ|Võ|Đặng|Bùi|Đỗ|Hồ|Ngô|Dương|Lý|Cao|Mai|Đinh|Trịnh|Đào|Hà|Tô|Lương|Tạ|Phùng|Lâm|Đoàn|Kiều|Thái|Châu|Chu|Quách|Vương|Trương|Triệu|Tống|Từ|La|Lại|Lưu|Mạc|Nghiêm|Ninh|Tăng|Tôn|Đậu|Đàm|Hứa|Khúc|Nông|Lò|Ma|Rơ|Siu|Ksor|Y|Thạch|Sơn|Giàng|Vàng|Vi)'


def _pho(t): return next((b for a, b in _TRUONG if re.fullmatch(a, _gon(t), re.I)), '')


def ky(y, co=''):
    """→ (chức vụ, họ tên hoặc "… Tên") đọc thẳng từ câu nói về việc ký; ('', '') khi đề không nói rõ. "KT. Trưởng ban", "ký thay Chủ tịch" là cấp phó ký."""
    for d in _cau(y):
        d = re.sub(r'(?<![\wÀ-ỹ])(?:A|C|a|c)\.?\s+(?=' + _T + ')', 'anh ', d)
        m = _KY.search(d)
        if not m: continue
        q = _gon(d); chuc = ten = ''
        g = re.search(r'(?<![\wÀ-ỹ])(?:KT|kt)\.?\s*(' + _TR + r')(?![\wÀ-ỹ])', q, re.I) or re.search(r'ký\s+(?:thay|KT\.?)\s+(?:cho\s+|mặt\s+)?(' + _TR + r')(?![\wÀ-ỹ])', q, re.I)
        if g: chuc = _pho(g[1])
        t0 = re.search(r'(?<![\wÀ-ỹ])(TL|TUQ)\.?\s*(Chủ\s+tịch|Bộ\s+trưởng|Giám\s+đốc|CT|GĐ)(?![\wÀ-ỹ])[^.;\n]{0,40}?(?<![\wÀ-ỹ])(Phó\s+Chánh\s+(?:VP|Văn\s+phòng)|PCVP|Chánh\s+(?:VP|Văn\s+phòng)|CVP)(?![\wÀ-ỹ])', q)
        if not chuc and t0: chuc = f"{t0[1]}. {({'CT': 'Chủ tịch', 'GĐ': 'Giám đốc'}).get(t0[2], _gon(t0[2]))}, " + ('KT. Chánh Văn phòng, Phó Chánh Văn phòng' if t0[3].startswith('P') else 'Chánh Văn phòng')
        if not chuc: continue
        tl = re.search(r'(?<![\wÀ-ỹ])(TL|TUQ)\.\s*(Chủ\s+tịch|Bộ\s+trưởng|Giám\s+đốc|CT|GĐ)(?![\wÀ-ỹ])', q)
        if tl and not chuc.startswith(('TL', 'TUQ')): chuc = f"{tl[1]}. {({'CT': 'Chủ tịch', 'GĐ': 'Giám đốc'}).get(tl[2], _gon(tl[2]))}, KT. {_hoa(re.sub(r'^Phó ', '', chuc))}, {chuc}"
        s = re.sub(r'(?i)(?<![\wÀ-ỹ])(?:' + _TR + r'|Phó|KT|TL|Ký|Trình)(?![\wÀ-ỹ])\.?', ' | ', q)
        t = re.search(r'(?<![\wÀ-ỹ])(' + _HO + r'(?:\s+' + _T + r'){1,3})(?![\wÀ-ỹ])', s)
        if t: ten = _gon(t[1])
        else:
            t = re.search(_XH + r'(' + _T + r')(?![\wÀ-ỹ])', q[:_KY.search(q).end() + 40])
            if t:
                D = {_gon(x) for x in re.findall(r'(?<![\wÀ-ỹ])(' + _HO + r'(?:\s+' + _T + r'){0,2}\s+' + re.escape(t[1]) + r')(?![\wÀ-ỹ])', y)}; ten = D.pop() if len(D) == 1 else '… ' + t[1]
        return chuc, ten
    return '', ''


_DAT = re.compile(r'(?:[Cc]ác\s+)?(?:(?:B|S)[A-ZĐ][A-ZĐ&]{0,7}|UB[A-ZĐ]*|HĐND|TT(?:[A-ZĐ]+|(?=\s))|VP(?:[A-ZĐ]+)?|LĐ[A-ZĐ]*|P?CT|P?TTg|MTTQ|P\.|CV|PCN|NHNN|EVN|PVN|TGĐ|(?i:bộ|sở|ủy|hội|thường|tỉnh|thành|huyện|quận|đảng|đài|báo|cổng|trang|vụ|cục|văn|ban|lãnh|chủ|phó|thủ|thống|thanh|kiểm|tòa|viện|mặt|liên|đoàn|phòng|trường|thôn|xã|phường|ngành|trợ|ngân|công|tổng|tập|trung|trạm|chi|hiệp|kho|quỹ|đại|ubnd|hđnd|bcđ|cơ\s+quan|đơn\s+vị|doanh|địa\s+phương|tổ|khu))(?![a-zà-ỹđA-ZĐ])')
_BAO_NHAN = [r'(?:các\s+)?sở,\s*(?:ban,\s*)?ngành(?:,\s*đoàn\s+thể)?', r'huyện,\s*(?:TP|thành\s+phố|thị\s+xã)', r'xã,\s*(?:phường|thị\s+trấn)(?:,\s*(?:thị\s+trấn|đặc\s+khu))?', r'tỉnh,\s*(?:TP|thành\s+phố)', r'(?:các\s+)?trường\s+[A-ZĐ]{2,6}(?:,\s*[A-ZĐ]{2,6})+', r'bộ,\s*(?:ban,\s*)?ngành', r'Bộ\s+trưởng,\s*Chủ\s+nhiệm', r'Văn\s+hóa,\s*Thể\s+thao', r'phòng,\s*chống', r'sự\s+cố,\s*thiên\s+tai']


def _muc(s):
    """"TTTU, TT HĐND tỉnh, CT và các PCT, sở, ban, ngành" → từng nơi. Dấu phẩy nằm trong tên thì không tách."""
    s = re.sub(r'\([^()]*\)', ' ', s); s = C._bo(s) if re.search(r'(?<![\wÀ-ỹ])B[A-ZĐ&]{2,}', s) else s; giu = []
    def cat(m): giu.append(m[0]); return f'\x00{len(giu) - 1}\x00'
    s = re.sub('|'.join(_BAO_NHAN + [re.escape(x) for x in sorted(C.BO.values(), key=len, reverse=True) if ' và ' in x or ', ' in x]), cat, s, flags=re.I); ra = []
    for x in re.split(r'\s*[;,]\s*|\s+(?:và|vs|với|cùng)\s+cả\s+|\s+(?:và|vs|với|cùng)\s+(?=(?:các\s+)?(?:[' + HOA + r'\x00]|cổng|báo|đài|sở|ubnd|vụ|bộ|phòng))', s):
        x = _gon(re.sub(r'\x00(\d+)\x00', lambda m: giu[int(m[1])], x)); x = re.sub(r'\s*\((?:để\s+)?(?:b/c|báo\s+cáo)\)|\s+(?:để\s+)(?:b/c|báo\s+cáo|biết|theo\s+dõi|đăng|phối).*$', '', x, flags=re.I).strip(' .:;,-–')
        x = re.sub(r'^(?:(?:thì|là|có|cả|thêm|gồm|nhớ|cho|gửi|và|với|sao)\s+)+|\s+(?:nữa|nhé|nha|ạ|thôi)$', '', x, flags=re.I)
        if x and len(x.split()) <= 14 and _DAT.match(x): ra.append(x)
    return ra


_DAU_NHAN = re.compile(r'(?<![\wÀ-ỹ])(?:(nơi\s+nhận)(\s*:)|(?:à\s+)?nơi\s+nhận(?!\s*:)[^\n:.;?]{0,40}?(?<![\wÀ-ỹ])(?:thêm|gồm|có|là)(?:\s+(?:cả|có|cho))?(?![\wÀ-ỹ])\s*:?|(?:gửi|sao\s+gửi|nhận)\s+thêm\s*:|trong\s+(?:nhà|VP|Văn\s+phòng)\s+thì(?:\s+(?:gửi|có))?)\s*', re.I)
def noi_nhan(y):
    """→ (danh sách, đủ hay không). Đủ: đề ghi "Nơi nhận: …". Còn lại là phần dặn thêm."""
    ra, du = [], False
    for m in _DAU_NHAN.finditer(y):
        s = (_cau(y[m.end():].split('\n')[0].replace(';', ',')) or [''])[0].rstrip('.'); L = _muc(s)
        if m[2] and len(L) >= 2: du = True
        ra += L
    m = re.search(r'nơi\s+nhận\s+(?:khác|thêm)\s*(?:ạ|à|chị|anh)?\s*\?\s*\n+\s*(?:\[[^\]]{1,20}\]|[-–])?\s*([^\n]+)', y, re.I)      # ghi kiểu hỏi đáp
    if m: ra = _muc((_cau(m[1].replace(';', ',')) or [''])[0].rstrip('.')) + ra; du = True
    da, kq = set(), []
    for x in ra:
        k = ' '.join(_am(C.mo_viet_tat(x)))
        if k not in da: da.add(k); kq.append(x)
    return kq, du


def _tho(tho):
    R = {}
    for s in tho or ():
        for m in re.finditer(r'(?m)^\W*(GUI|NHAN|KY|YKIEN|NGAY|NOI|DU)\W*:[ \t]*(.*)$', s or ''):
            v = _gon(m[2]).strip(' .;')
            if v and not re.match(r'kh[ôo]ng(?![\wÀ-ỹ])', v, re.I): R.setdefault(m[1], v)
    return R


_CHUC_LD = r'(?:[Pp]hó\s+)?(?:Thủ\s+tướng(?:\s+Thường\s+trực)?(?:\s+Chính\s+phủ)?|Chủ\s+tịch(?:\s+Thường\s+trực)?(?:\s+(?:UBND|Ủy\s+ban\s+nhân\s+dân)(?:\s+(?:tỉnh|xã|phường|thành\s+phố|huyện)(?:\s+' + _T + r'){0,3})?)?|Giám\s+đốc(?:\s+Sở)?|Bộ\s+trưởng|Trưởng\s+[Bb]an)'
def nguoi_ket_luan(trich_yeu):
    m = re.search(r'(?i:kết\s+luận\s+của)\s+(?:đồng\s+chí\s+)?(' + _CHUC_LD + r'(?:\s+' + _TEN + r')?)(?=,?\s+(?:tại|về|trong|sau|ở)\s|\s*[,.]|\s*$)', _gon(trich_yeu)); return _gon(m[1]) if m else ''
def _du_ten(ai, y, R):
    """Trích yếu chỉ ghi chức vụ: lấy họ tên ở câu trả lời của mô hình hoặc ở "A. Rơ Châm Hiếu (PCT) chủ trì", khi tên ấy có trong đề."""
    if not ai or re.search(_TEN + '$', re.sub(r'^.*(?:tỉnh|xã|phường|huyện|thành\s+phố|Chính\s+phủ|Chủ\s+tịch|Giám\s+đốc|Bộ\s+trưởng|Trưởng\s+[Bb]an)', '', ai).strip() or 'x'): return ai
    if 'Thủ tướng' in ai: return ai
    for t in (*re.findall(r'(' + _TEN + r')\s*\((?:PCT|CT|PGĐ|GĐ|Phó|Chủ)[^)]*\)[^.\n]{0,20}chủ\s+trì', y), *([m[1]] if (m := re.match(re.escape(ai.split()[0]) + r'\s[^;]*?\s(' + _HO + r'(?:\s+' + _T + r'){1,3})$', R.get('YKIEN', '').split(';')[0].strip())) else [])):
        if t in _gon(y): return ai + ' ' + t
    return ai


def _ngay(s, y):
    """Ngày trong câu trả lời của mô hình, chỉ nhận khi đề có đúng ngày và tháng ấy. → 'dd/mm/yyyy' hoặc 'dd/mm'"""
    for m in re.finditer(r'(\d{1,2})\s*(?:/|\s+tháng\s+)(\d{1,2})(?:\s*(?:/|\s+năm\s+)(\d{4}|\d{2}(?!\d)))?', s):
        d, t, n = int(m[1]), int(m[2]), m[3] or ''
        for g in re.finditer(r'(?<!\d)0?' + str(d) + r'\s*(?:/|\s+tháng\s+)\s*0?' + str(t) + r'(?:\s*(?:/|\s+năm\s+)(\d{4}|\d{2}(?!\d)))?(?!\d)', y):
            n_ = g[1] or n; n_ = '20' + n_ if len(n_) == 2 else n_; return f'{d:02d}/{t:02d}' + (f'/{n_}' if n_ else ''), g
    return '', None


def _dong_du(p):
    """Dòng "Dự: …", "Chủ trì: …" còn nằm ở bối cảnh hay nội dung: về đúng ô."""
    for o in ('boi_canh', 'viec'):
        ra = []
        for x in p[o]:
            g = re.match(r'\W*(?:Dự(?:\s+họp)?|Thành\s+phần(?:\s+dự(?:\s+họp)?)?|Cùng\s+dự)\s*:\s*(\S.*)$', x['t'], re.S)
            if g and not p['du']: p['du'] = g[1].rstrip(' .'); continue
            if re.match(r'\W*Chủ\s+trì\s*:', x['t']) and len(x['t'].split()) <= 13 and re.search(r'chủ\s+trì', p['hop']): continue
            ra.append(x)
        p[o] = ra


def hop(p, y, trich_yeu, R):
    """Ô cuộc họp thiếu ngày hoặc thiếu người chủ trì mà đề có nói."""
    h = re.sub(r'(?:ngày\s+)?(?<!\d)(\d{1,2})\s+tháng\s+(\d{1,2})\s+năm\s+(\d{4})', lambda m: f'ngày {int(m[1]):02d}/{int(m[2]):02d}/{m[3]}', p['hop']) if 'hai ngày' not in p['hop'] else p['hop']; h = re.sub(r'tại\s+(?=trực\s+tuyến)', 'theo hình thức ', h); ai = _du_ten(nguoi_ket_luan(trich_yeu), y, R); co_ngay = re.search(r'\d{1,2}/\d{1,2}|ngày\s+\d', h)
    if not co_ngay:
        L = [x for x in re.split(r'\s*;\s*', R.get('NGAY', '')) if x]; d, g = '', None
        cand = [(a, b) for x in L for a, b in [_ngay(x, y)] if a]
        if not L:                                                                    # mô hình không chép ngày họp: chỉ lấy khi dòng nói về cuộc họp có đúng một ngày
            for l in y.split('\n'):
                if re.search(r'(?<![\wÀ-ỹ])(?:họp|làm\s+việc)(?![\wÀ-ỹ])', l, re.I) and not re.search(r'trước|hạn|chậm\s+nhất|QĐ|CV|/[A-ZĐ]', l.split('họp')[0]):
                    D = re.findall(r'(?<![\d/])\d{1,2}/\d{1,2}(?:/\d{2,4})?(?![\d/])', re.split(r'Chủ\s+trì', l)[0])
                    if len(D) == 1: a, b = _ngay(D[0], y); cand = [(a, b)] if a else []; break
        if len(cand) == 1: d, g = cand[0]
        if d:
            b = re.search(r'(sáng|chiều|tối)\s+(?:ngày\s+)?$', y[max(0, g.start() - 14):g.start()], re.I); noi = re.search(r'tại\s+[^,;]+', h); nm = R.get('NOI', '').split(';')[0].strip()
            nt = noi[0] if noi else 'tại ' + nm if nm and len(nm.split()) <= 12 and set(_am(C.mo_viet_tat(nm))) <= set(_am(C.mo_viet_tat(y) + ' ' + trich_yeu)) and re.search(r'(?<![\wÀ-ỹ])(?:tại|ở)\s+(?:\S+\s+){0,3}?' + re.escape(nm.split()[0]), y, re.I) else ''
            tt = ', theo hình thức trực tuyến' if re.search(r'họp[^\n]{0,60}trực\s+tuyến', y, re.I) and not nt else ''
            h = 'Họp ' + (b[1].lower() + ' ' if b else '') + 'ngày ' + d + (', ' + nt if nt else '') + tt
        elif len(cand) == 0 and (g := re.search(r'(sáng|chiều|tối)\s+(?:ngày\s+)?(\d{1,2})(?!\d|/)[^\n.]{0,20}?(?:họp|chủ\s+trì)', y, re.I)) and (t := re.findall(r'(?<!\d)' + g[2] + r'\s+tháng\s+(\d{1,2})\s+năm\s+(\d{4})', y)): h = f"Họp {g[1].lower()} ngày {int(g[2]):02d}/{int(t[0][0]):02d}/{t[0][1]}" + (', ' + x[0] if (x := re.search(r'tại\s+[^,;]+', h)) else '')
        elif len(cand) > 1 and (g := re.search(r'(sáng|chiều|tối)\s+(?:ngày\s+)?(\d{1,2})(?!\d|/)[^\n.]{0,20}?(?:họp|chủ\s+trì)', y, re.I)):
            c = [a for a, _ in cand if int(a[:2]) == int(g[2])]
            if len(c) == 1: h = f'Họp {g[1].lower()} ngày {c[0]}' + (', ' + x[0] if (x := re.search(r'tại\s+[^,;]+', h)) else '')
    if h and ai and not re.search(r'chủ\s+trì', h):
        ten = ai.split()[-1]; kv = [y[max(y.rfind('\n', 0, m.start()) + 1, m.start() - 320):m.end() + 60] for m in re.finditer(r'chủ\s+trì', y, re.I)]
        if any(re.search(r'(?<![\wÀ-ỹ])' + re.escape(ten) + r'(?![\wÀ-ỹ])', k) or re.search(r'(?<![\wÀ-ỹ])(?:P?TTg|(?:Phó\s+)?Thủ\s+tướng)(?![\wÀ-ỹ])', k) and 'Thủ tướng' in ai for k in kv[:4]): h += f', do {ai} chủ trì'
    p['hop'] = h


def _bot_trung(s):
    """"MTTQ xã; …; MTTQ": nơi đã nằm trọn trong một nơi khác thì bỏ."""
    L = [_gon(re.sub(r'^thêm\s+|^[^:]{0,40}(?:ghi|thứ\s+tự)[^:]{0,30}:\s*', '', x)) for x in re.split(r'\s*;\s*', s) if x.strip()]; bo = lambda x: [w for w in _am(re.sub(r'(?<![\wÀ-ỹ])VP(?![\wÀ-ỹ])', 'văn phòng', x)) if w not in ('các', 'của', 'và', 'lãnh', 'đạo', 'đại', 'diện')]; ra = []
    for i, x in enumerate(L):
        a = set(bo(x)); K = [(j, set(bo(v))) for j, z in enumerate(L) if j != i for v in ([z] if len(bo(z)) <= 10 or set(bo(z)) == a else re.split(r'\s*,\s*', z))]      # so với từng phần của mục dài, kẻo tên người ghép từ tiếng nằm rải rác
        if a and any(a < k or a == k and j < i for j, k in K): continue
        ra.append(x)
    return '; '.join(ra)


def _vet_nhan(p, y, loai, R):
    """Nơi nhận: đề liệt kê hẳn thì theo đề; đề dặn thêm thì bổ sung; bỏ mục không phải nơi nhận."""
    kh = lambda x: ' '.join(w for w in _am(C.mo_viet_tat(x)) if w not in ('các', 'của')); cu = [x for x in p['nhan'] if not re.fullmatch(r'\W*(?:ạ|à|nhé|ấp|loa|nhà\s+văn\s+hóa|như\s+trên)\W*', x, re.I)]
    cu = [_hoa(re.sub(r'^sao\s+(?:gửi\s+)?(?=(?:TT|Trung\s+tâm|Sở|Bộ|UBND|Ủy|Văn\s+phòng|VP|Đài|Báo\s|Cổng|Cục|Vụ)(?![\wÀ-ỹ]))', '', x, flags=re.I)) for x in cu]; kem = [x for x in cu if re.match(r'(?:bản\s+)?(?:sao|chụp|photo)\s', x, re.I)]
    if kem: cu = [x for x in cu if x not in kem]; p['dan'] = p['dan'] + ['Gửi kèm ' + x[:1].lower() + x[1:] for x in kem]
    ct = re.search(r'(?<![\wÀ-ỹ])CT\s*(?:[,;]|và|&)\s*(?:các\s+)?PCT(?![\wÀ-ỹ])', y); L, du = noi_nhan(y); m = lambda x: 'Chủ tịch' if x == 'CT' and ct else _hoa(C.mo_viet_tat(x))
    if ct and not re.search(r'(?<![\wÀ-ỹ])(?:Bộ\s+CT|BCT|Bộ\s+Công\s+[Tt]hương)(?![\wÀ-ỹ/-])', y[max(0, y.rfind('\n', 0, ct.start())):ct.start()]): cu = ['Chủ tịch' if x == 'Bộ Công Thương' else x for x in cu]
    tron = lambda x, K: set(kh(x).split()) <= set(' '.join(kh(z) for z in K).split())
    cu = [z for x in cu for z in [re.sub(r',?\s+(?:nhờ|để)\s+(?:đăng|biết|b/c|báo\s+cáo).*$', '', x)] if z and not re.match(r'\W*(?:xem|nhớ|ghi|viết)\s', z, re.I)]
    if du and len(L) >= 2 and all(tron(x, L) for x in cu): ra = L                      # đề liệt kê hẳn: theo thứ tự của đề
    else:
        ra = [x for x in cu if not any(kh(z).startswith(kh(x) + ' ') for z in L)]; ra += [x for x in L if not tron(x, ra)]
        if ct and 'Chủ tịch' not in ra and any(x == 'CT' for x in L): k = next((i for i, x in enumerate(ra) if re.match(r'Các\s+(?:Phó\s+Chủ\s+tịch|PCT)', x)), len(ra)); ra.insert(k, 'CT')
    gui = {kh(x) for x in re.split(r'\s*[;,]\s*', p['gui'])}; san = {m(x) for x in cu}; ra = [m(x) for x in ra]; K, da = [], set()
    for x in ra:
        k = kh(x)
        if k and k not in da and not (k in gui and x not in san): da.add(k); K.append(x)      # nơi đã có ở Kính gửi thì không thêm; mục máy đọc ra từ trước thì giữ
    p['nhan'] = K


def _vet_dan(p, y, loai, co_quan, trich_yeu, R):
    """Câu dẫn: "II/ chỉ đạo" là đề mục chứ không phải người; "Phó Chủ tịch" không được thành "Chủ tịch"; công văn của Thủ tướng mà Phó Thủ tướng chỉ ký thay thì ý kiến là của Thủ tướng."""
    d = p['cau_dan']; g = re.match(r'(.+?),?\s+((?:có\s+ý\s+kiến|yêu\s+cầu|kết\s+luận|chỉ\s+đạo).*)$', d); ai, duoi = (g[1], g[2]) if g else ('', '')
    if d and re.match(r'\W*(?:[IVX]{1,4}|\d{1,2}|[a-zđ])\s*[/.)]', d):
        k = next((i for i, x in enumerate(p['boi_canh']) if re.match(r'\W*(?:[IVX]{1,4}|\d{1,2})\s*[/.)]', x['t'])), len(p['boi_canh'])); p['boi_canh'], p['viec'], d = p['boi_canh'][:k], [*p['boi_canh'][k:], {'c': 0, 't': _hoa(re.sub(r'^\W*(?:[IVX]{1,4}|\d{1,2})\s*[/.)]\s*', '', d)) + ':'}, *p['viec']], ''
    if loai == 'Thông báo':
        if not d and (a := _du_ten(nguoi_ket_luan(trich_yeu), y, R)): d = a + ' kết luận như sau'
        p['cau_dan'] = d; return
    if ai:
        ai2 = re.sub(r',\s*(?:đồng\s+ý|nhất\s+trí|giao|yêu\s+cầu|chỉ\s+đạo)\s.*$', '', ai); yk = R.get('YKIEN', '').split(';')[0]
        if re.match(r'Phó\s', yk) and not re.match(r'Phó\s', ai2) and re.match(re.escape(ai2.split()[0]), yk[4:]):
            t = re.search(_XH + r'(' + _T + r')\s*$', yk, re.I); ten = re.search(r'(' + _HO + r'(?:\s+' + _T + r'){1,3})$', yk); ai2 = 'Phó ' + ai2 + (' ' + ten[1] if ten and ten[1] not in ai2 else ' … ' + t[1] if t else '')
        k = re.search(r'(?:ghi|nêu|viết)\s+(?:thêm|cả|đủ|kèm)\s+(?:chức\s+(?:danh\s+|vụ\s+)?)?((?:Chủ\s+tịch|Trưởng\s+[Bb]an|Phó\s+Chủ\s+tịch)\s+[^.;,\n]{3,80})', y)
        if k and ' '.join(_am(C.mo_viet_tat(k[1]))) not in ' '.join(_am(ai2)): ai2 = ai2.rstrip(' ,') + ', ' + C.mo_viet_tat(k[1]).strip() + ','
        if 'Thủ tướng Chính phủ' in co_quan and re.match(r'Phó\s+Thủ\s+tướng', ai2) and (t := re.search(r'(' + _TEN + r')$', ai2)) and re.search(re.escape(t[1]) + r'\s+ký\s+thay', _gon(y)) and not re.search(re.escape(t[1]) + r'\s+(?:đã\s+)?(?:yêu\s+cầu|giao|chỉ\s+đạo|có\s+ý\s+kiến|cho\s+ý\s+kiến|kết\s+luận)', _gon(y)): ai2 = 'Thủ tướng Chính phủ'
        q = {_gon(m[0]) for m in re.finditer(r'(?:PTTg|Phó\s+Thủ\s+tướng|TTg|Thủ\s+tướng)(?:\s+Chính\s+phủ)?\s+' + _TEN + r'(?=\s+(?:đã\s+)?(?:yêu\s+cầu|giao|chỉ\s+đạo|có\s+ý\s+kiến|cho\s+ý\s+kiến)\s+(?:các|những|mấy|một|\d|như|rồi|sau))', y)}
        if len(q) == 1 and (x := C.mo_viet_tat(q.pop())).split()[-1] not in ai2.split(): ai2 = x
        d = ai2 + ' ' + duoi
    p['cau_dan'] = d


def _vet_gui(p, y, loai):
    if loai == 'Thông báo': return
    g = p['gui']
    if re.fullmatch(r'Bộ\s+trưởng', g) and (m := re.search(r'(?:trả\s+lời|gửi|phúc\s+đáp)\s+(?:cho\s+)?(Bộ\s+(?:' + C._TB + r'))(?![\wÀ-ỹ])', C.mo_viet_tat(y))): g = 'Bộ trưởng ' + m[1]
    L = [x for x in re.split(r'\s*[;,]\s*', g) if x]; N = {' '.join(_am(C.mo_viet_tat(x))) for x in noi_nhan(y)[0]}
    if len(L) >= 3 and N and sum(' '.join(_am(C.mo_viet_tat(x))) in N for x in L) >= .8 * len(L):      # mô hình chép nơi nhận thêm vào chỗ kính gửi
        D = [_gon(m[1]) for m in re.finditer(r'(?<![\wÀ-ỹ])(?:gửi|trả\s+lời|trình|phúc\s+đáp)\s+(?:cho\s+|lên\s+)?((?:Sở|S[A-ZĐ&]{2,}|Bộ|B[A-ZĐ&]{2,}|UBND|Ủy\s+ban)(?:\s+(?!sửa|để|về|xin|thì|là|rồi|nhé|trước)[^\s,.;:]+){0,8})', y)]
        D = list(dict.fromkeys(C.mo_viet_tat(x) for x in D))
        if len(D) == 1: g = D[0]
    p['gui'] = g


_CHUC_TAT = [(r'(?:TL|[Tt]hừa\s+lệnh)\.?\s*(?:của\s+)?(?:CT|Chủ\s+tịch)', 'TL. Chủ tịch, Chánh Văn phòng'), (r'PCN|Phó\s+Chủ\s+nhiệm', 'Phó Chủ nhiệm'), (r'PCVP|Phó\s+Chánh\s+(?:VP|Văn\s+phòng)', 'Phó Chánh Văn phòng'), (r'PCT|Phó\s+Chủ\s+tịch', 'Phó Chủ tịch'), (r'PGĐ|Phó\s+Giám\s+đốc', 'Phó Giám đốc'), (r'Phó\s+Trưởng\s+ban', 'Phó Trưởng ban')]
def tin_tho(p, y, loai, co_quan, R):
    """QĐ-111: mô hình đã chép đúng người ký, người cho ý kiến mà câu trong đề không khớp mẫu nào thì vẫn nhận, miễn chữ ấy có thật trong đề."""
    v, Y = R.get('KY', ''), _gon(y); co = lambda x: re.search(r'(?<![\wÀ-ỹ])' + re.escape(x) + r'(?![\wÀ-ỹ])', Y)
    if re.search(r'Thủ\s+tướng|(?<![\wÀ-ỹ])P?TTg?(?![\wÀ-ỹ])', v) and 'Thủ tướng' not in co_quan: v = ''      # lấy nhầm người cho ý kiến làm người ký
    t = re.search(r'(?<![\wÀ-ỹ])(' + _HO + r'(?:\s+' + _T + r'){1,3})(?![\wÀ-ỹ])', v); t = t[1] if t and co(t[1]) else ''
    if t and t in R.get('YKIEN', '') and not re.search(re.escape(t) + r'[^.;\n]{0,40}(?<![\wÀ-ỹ])ký(?![\wÀ-ỹ])|(?<![\wÀ-ỹ])ký(?![\wÀ-ỹ])[^.;\n]{0,40}' + re.escape(t), Y): t = v = ''
    if t and (not p['ky_ten'] or p['ky_ten'] != t and p['ky_ten'].endswith(' ' + t) or p['ky_ten'].startswith('…')): p['ky_ten'] = t
    elif not t and not p['ky_ten'] and (g := re.search(_XH + r'(' + _T + r')(?![\wÀ-ỹ])', v)) and co(g[1]) and not re.search(r'(?<![\wÀ-ỹ])' + re.escape(g[1]) + r'\s+' + _T, v): p['ky_ten'] = '… ' + g[1]
    if v and not p['ky_chuc']:
        c = next((b for a, b in _CHUC_TAT if re.search(r'(?<![\wÀ-ỹ])(?:' + a + r')(?![\wÀ-ỹ])', v) and re.search(r'(?<![\wÀ-ỹ])(?:' + a + r')(?![\wÀ-ỹ])', Y, re.I)), '')
        if c.startswith('TL') and not re.search(r'(?:Chánh\s+(?:VP|Văn\s+phòng)|CVP)', v): c = ''
        if not c and re.search(r'(?<!Phó )Chánh\s+(?:VP|Văn\s+phòng)|(?<!P)CVP', v) and re.search(r'(?:TL\.?|thừa\s+lệnh)\s*(?:CT|Chủ\s+tịch)', Y, re.I): c = 'TL. Chủ tịch, Chánh Văn phòng'
        p['ky_chuc'] = c
    dan = p['cau_dan']; cp = 'Văn phòng Chính phủ' in co_quan
    if loai == 'Công văn' and dan and not cp:                                         # người ký không phải là người "có ý kiến như sau"
        ten = p['ky_ten'].lstrip('… '); chuc = p['ky_chuc']
        goi = '|'.join(re.escape(x) for x in (ten.split()[-1] if ten else '', re.sub(r'^.*,\s*', '', chuc)) if x); noi = goi and re.search(r'(?:' + goi + r')(?![\wÀ-ỹ])[^.;\n]{0,40}(?<![\wÀ-ỹ])(?:yêu\s+cầu|chỉ\s+đạo|(?:có|cho)\s+ý\s+kiến|kết\s+luận)|ý\s+kiến\s+(?:của\s+)?[^.;\n]{0,20}(?:' + goi + r')(?![\wÀ-ỹ])', y, re.I)
        if noi and not re.search(r'ký\s+(?:thay|thừa)', dan): pass
        elif re.search(r'ký\s+(?:thay|thừa)', dan) or ten and re.search(r'(?<![\wÀ-ỹ])' + re.escape(ten.split()[-1]) + r'(?![\wÀ-ỹ])', dan) or chuc and re.fullmatch(re.escape(chuc) + r'\s+có\s+ý\s+kiến(?:\s+như\s+sau)?\W*', dan): p['cau_dan'] = ''
    if loai == 'Công văn' and cp and not dan and (m := re.match(r'((?:Phó\s+)?Thủ\s+tướng)(?:\s+(?:CP|Chính\s+phủ))?\s+(' + _HO + r'(?:\s+' + _T + r'){1,3})(?![\wÀ-ỹ])', R.get('YKIEN', ''))) and co(m[2]): p['cau_dan'] = f'{_gon(m[1])} Chính phủ {m[2]} có ý kiến như sau'
    p['nhan'] = [x for x in p['nhan'] if not re.fullmatch(r'\W*(?:(?:để\s+)?(?:b/c|báo\s+cáo|biết)|có|không|và|thêm|ạ)?\W*', x, re.I)]


def bo(p, y, loai, co_quan='', trich_yeu='', tho=()):
    p = {**p, 'nhan': list(p['nhan']), 'dan': list(p['dan']), 'viec': list(p['viec']), 'boi_canh': list(p['boi_canh'])}; R = _tho(tho); y = y or ''
    c, t = ky(y)
    if c and (not p['ky_chuc'] or not re.match(r'(?:Phó|Thứ|KT|TL)', p['ky_chuc'])): p['ky_chuc'] = c
    if t and not p['ky_ten']: p['ky_ten'] = t
    if loai == 'Thông báo' and not re.search(r'kết\s+quả\s+(?:chỉ\s+đạo|điều\s+hành|công\s+tác|thực\s+hiện)', trich_yeu, re.I) and re.search(r'kết\s+luận|cuộc\s+họp|buổi\s+làm\s+việc|hội\s+nghị', trich_yeu, re.I): hop(p, y, trich_yeu, R); _dong_du(p)
    if p['du']: p['du'] = _bot_trung(p['du'])
    _vet_dan(p, y, loai, co_quan, trich_yeu, R); _vet_gui(p, y, loai); _vet_nhan(p, y, loai, R); tin_tho(p, y, loai, co_quan, R); return p
