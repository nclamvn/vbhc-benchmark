"""QĐ-96 · Đọc lời giao việc bằng cách để mô hình SẮP LẠI thành bản ghi có mục, phần mềm đối chiếu.

QĐ-94 cắt đề thành mẩu rồi hỏi từng mẩu là lời dặn hay việc giao. Cách ấy chỉ đúng khi mỗi mẩu tự nó đủ nghĩa. Người thật còn viết hỏi đáp,
ghi ngược từ dưới lên, dặn cách viết ngay trong nội dung ("chỗ ngang giá mở ngoặc nói rõ hai thứ: …"). Muốn sắp đúng phải đọc cả bài.
Ở đây mô hình gốc 14B đọc cả bài một lần, sắp vào các mục; phần mềm so bản sắp với lời giao việc: số, ngày, số hiệu, tên cơ quan không được thêm;
ý nào của đề chưa thấy ở mục nào thì hỏi lại riêng ý ấy; hỏng thì quay về cách đọc QĐ-94."""
import re, unicodedata
import chuan_yeu_cau as CY, do_phu

HOA = 'A-ZĐÀ-ỸƯƠ'
_gon = lambda t: re.sub(r'\s+', ' ', str(t or '')).strip()
kd = lambda s: ''.join(c for c in unicodedata.normalize('NFD', str(s).lower().replace('đ', 'd')) if not unicodedata.combining(c))
MUC = [('GUI', 'GỬI'), ('NHAN', 'NƠI NHẬN'), ('KY', 'NGƯỜI KÝ'), ('YKIEN', 'NGƯỜI CHO Ý KIẾN'), ('HOP', 'CUỘC HỌP'), ('B', 'BỐI CẢNH'), ('X', 'NHẬN XÉT'), ('V', 'VIỆC GIAO'), ('D', 'LỜI DẶN NGƯỜI SOẠN')]

HE = 'Bạn là thư ký văn phòng của một cơ quan nhà nước Việt Nam. Bạn đọc lời giao việc ghi vội và sắp lại thành bản ghi có mục cho chuyên viên soạn văn bản. Bạn chỉ sắp lại những gì người giao đã nói, không thêm, không bớt.'

LUAT = '''Quy tắc:
1. Giữ chữ của người giao: số, ngày, số hiệu, tên cơ quan, tên người, điều kiện ("nếu có", "chỉ được", "ban đầu") phải y như lời giao việc. Được bỏ lời nói chuyện, được nối câu cho trọn ý. Không thêm việc, không thêm cơ quan, không thêm hạn, không giải thích. Lời giao việc gõ không dấu thì viết lại có dấu.
2. BỐI CẢNH: tình hình, sự việc, tin báo, văn bản đến, việc đã làm rồi, lời chia buồn. VIỆC GIAO: điều lãnh đạo yêu cầu, đồng ý, kết luận.
3. LỜI DẶN NGƯỜI SOẠN: mọi câu nói với người soạn về cách viết: dài ngắn, thứ tự, chữ tắt, chữ hoa, đừng ghi gì, không có hạn, chừa trống, bao giờ trình, ai xem. Các câu này không được nằm ở BỐI CẢNH hay VIỆC GIAO.
4. Nhưng khi lời dặn cho biết một nội dung phải có trong văn bản ("mở ngoặc nói rõ hai thứ: A, B"; "câu cuối báo để Bộ X thực hiện") thì đưa nội dung ấy vào đúng chỗ của nó trong BỐI CẢNH hoặc VIỆC GIAO.
5. Người giao dặn thứ tự (ghi ngược, tách theo cơ quan, cái gì để trước) thì sắp theo lời dặn ấy.
6. Mỗi cơ quan một số; một cơ quan có nhiều việc thì tách a), b), c). Việc không nói rõ ai làm thì chỉ ghi việc, không đoán.
7. Không bỏ sót ý nào. Mục nào không có thì ghi "không".'''

VI_DU = [('Công văn', 'V/v bổ sung máy xét nghiệm cho tỉnh Kon Tum', '''Em làm giúp anh cái công văn gửi Bộ Y tế với tỉnh Kon Tum, chị Trần Thị Lan (PCN) ký thay. Chuyện là tỉnh có văn bản 215/UBND-KGVX ngày 03/02/2023 xin thêm máy xét nghiệm vì mùa mưa sốt xuất huyết tăng, câu đầu em ghi là xét đề nghị của tỉnh. PTTg Nguyễn Văn An đồng ý về chủ trương. Bộ Y tế cân đối máy, cấp cho tỉnh trước 20/3/2023, phần này nhớ mở ngoặc ghi rõ loại máy: máy ELISA, máy đếm tế bào. Tỉnh lo chỗ đặt máy, người vận hành, vượt khả năng thì báo Bộ, cái này không có hạn em đừng tự thêm. Nơi nhận thêm Bộ Tài chính. Một trang thôi, xong đưa anh xem.''',
'''[GỬI] Bộ Y tế; UBND tỉnh Kon Tum
[NƠI NHẬN] Bộ Tài chính
[NGƯỜI KÝ] PCN Trần Thị Lan
[NGƯỜI CHO Ý KIẾN] PTTg Nguyễn Văn An
[CUỘC HỌP] không
[BỐI CẢNH]
- Xét đề nghị của UBND tỉnh Kon Tum tại văn bản 215/UBND-KGVX ngày 03/02/2023 xin thêm máy xét nghiệm vì mùa mưa sốt xuất huyết tăng.
[NHẬN XÉT] không
[VIỆC GIAO]
1. Đồng ý về chủ trương.
2. Bộ Y tế: cân đối máy (máy ELISA, máy đếm tế bào), cấp cho tỉnh trước 20/3/2023.
3. UBND tỉnh Kon Tum: lo chỗ đặt máy, người vận hành; vượt khả năng thì báo Bộ.
[LỜI DẶN NGƯỜI SOẠN]
- Việc của tỉnh không có hạn, đừng tự thêm.
- Một trang, xong đưa anh xem.'''),
('Thông báo', 'Kết luận của Phó Thủ tướng Trần Văn Bình tại cuộc họp về nhà ở xã hội', '''Chép từ sổ, thứ tự lộn xộn, em xếp lại nhận xét trước, giao việc sau.
- BXD + BTC: rà định mức, trình TTg trong quý II/2024. Cuộc họp chưa chốt con số, không viết thành đã quyết.
- UBND các tỉnh có hai việc: báo cáo quỹ đất; công khai danh mục dự án, vướng gì báo BXD.
- Khen các bộ làm nhanh, tuy nhiên giải ngân còn chậm.
- Họp chiều 12/3/2024, trụ sở CP, PTTg Trần Văn Bình chủ trì. Có lãnh đạo BXD, BTC, đại diện UBND TP Hà Nội. BXD báo cáo.
PCN ký thay BTCN. Chữ tắt viết ra hết.''',
'''[GỬI] không
[NƠI NHẬN] không
[NGƯỜI KÝ] PCN
[NGƯỜI CHO Ý KIẾN] PTTg Trần Văn Bình
[CUỘC HỌP] Ngày: chiều 12/3/2024 | Nơi: trụ sở CP | Dự: lãnh đạo BXD, BTC; đại diện UBND TP Hà Nội | Báo cáo: BXD
[BỐI CẢNH] không
[NHẬN XÉT]
- Khen các bộ làm nhanh, tuy nhiên giải ngân còn chậm.
[VIỆC GIAO]
1. BXD, BTC: rà định mức, trình TTg trong quý II/2024.
2. UBND các tỉnh:
a) báo cáo quỹ đất;
b) công khai danh mục dự án, vướng gì báo BXD.
[LỜI DẶN NGƯỜI SOẠN]
- Xếp nhận xét trước, giao việc sau.
- Cuộc họp chưa chốt con số, không viết thành đã quyết.
- Chữ tắt viết ra hết.''')]


def hoi_sap(y, loai, trich_yeu, cq=''):
    vd = '\n\n'.join(f'### Ví dụ {i}\nLoại văn bản: {l}\nTrích yếu: {t}\nLời giao việc:\n"""\n{d}\n"""\n\nBản ghi:\n{r}' for i, (l, t, d, r) in enumerate(VI_DU, 1))
    return [{'role': 'system', 'content': HE}, {'role': 'user', 'content': f'{LUAT}\n\n{vd}\n\n### Bài cần làm\nLoại văn bản: {loai}{" của " + cq if cq else ""}\nTrích yếu: {_gon(trich_yeu)}\nLời giao việc:\n"""\n{y.strip()}\n"""\n\nBản ghi (đủ các mục theo đúng thứ tự như ví dụ, không viết gì ngoài bản ghi):'}]


def doc_sap(ra):
    """Chữ mô hình trả về → {'GUI': [...], …, 'B': [dòng], 'X': [dòng], 'V': [(cấp, dòng)], 'D': [dòng]} hoặc None."""
    ten = {kd(t): k for k, t in MUC}; K = {k: [] for k, _ in MUC}; nay = None
    for d in str(ra or '').split('\n'):
        m = re.match(r'\s*\W{0,3}\[\s*([^\]]{2,30})\]\W{0,3}\s*:?\s*(.*)$', d)
        if m and kd(_gon(m[1])) in ten:
            nay = ten[kd(_gon(m[1]))]; d = m[2]
        if nay is None or not d.strip() or re.fullmatch(r'\W*(?:không|không có|chưa rõ|khong)\W*', d.strip(), re.I): continue
        if nay == 'V':
            g = re.match(r'\s*(?:(\d{1,2})[.)]\s+|([a-zđ])\)\s+|(\((?:i{1,3}|iv|v|vi{0,3}|\d)\))\s+|([-–+•*])\s+)?(.*)$', d); cap = 0 if g[1] else 1 if g[2] or g[3] or g[4] and K['V'] and (re.match(r'\s{2,}', d) or K['V'][-1][1].rstrip().endswith(':')) else (K['V'][-1][0] if K['V'] and K['V'][-1][0] == 1 and g[4] else 0)
            K['V'].append((2 if g[3] and K['V'] and K['V'][-1][0] >= 1 and any(c == 1 for c, _ in K['V'][-3:]) and not g[2] else cap, _gon(g[5])))
        else: K[nay].append(_gon(re.sub(r'^\s*(?:[-–+•*]|\d{1,2}[.)])\s+', '', d)))
    if not K['V'] and not K['X']: return None
    for k in ('GUI', 'NHAN'): K[k] = [x for d in K[k] for x in map(lambda z: z.strip(' .'), re.split(r'\s*;\s*', d)) if x]
    for k in ('KY', 'YKIEN'): K[k] = K[k][0].strip(' .') if K[k] else ''
    h = ' | '.join(K['HOP']); K['HOP'] = {a: _gon(m[1]).strip(' .;') for a, b in (('NGAY', 'Ngày'), ('NOI', 'Nơi'), ('DU', 'Dự'), ('BAO', 'Báo cáo')) if (m := re.search(b + r'\s*:\s*([^|]+)', h, re.I)) and not re.fullmatch(r'\W*không\W*', m[1].strip(), re.I)}
    return K


_SH = re.compile(r'(?<![\w/])\d+[a-z]?/(?:\d{4}/)?[A-ZĐ][\w&Đ-]*|(?<![\w/])\d+-[A-ZĐ]+/[A-ZĐ]+')
def so(t):
    """Số liệu, ngày, số hiệu trong một câu, đã bỏ số 0 đứng đầu."""
    t = str(t); ra = {kd(x) for x in _SH.findall(t)}; t = _SH.sub(' ', t); t = re.sub(r'(?<=\d)[.](?=\d{3}(?!\d))', '', t)
    for x in re.findall(r'\d+(?:[.,]\d+)?', t): ra.add(x.lstrip('0').replace('.', ',') or '0')
    return ra
def tieng(t): return {kd(x) for x in do_phu._tieng(CY.mo_viet_tat(_gon(t))) if not x.isdigit() and len(x) > 1}


def doi_chieu(K, y, trich_yeu=''):
    """So bản sắp với lời giao việc. → {'them_so': [(mục, dòng, số lạ)], 'them_chu': [(mục, dòng, tỉ lệ lạ)], 'thieu': [mẩu của đề chưa thấy ở mục nào], 'thieu_so': [...]}"""
    import doc_de as D
    goc = y + ' ' + trich_yeu; S, W = so(goc), tieng(goc) | {kd(x) for x in re.findall(r'[\wÀ-ỹ]+', goc)}; ra = {'them_so': [], 'them_chu': [], 'thieu': [], 'thieu_so': []}
    dong = [('B', x) for x in K['B']] + [('X', x) for x in K['X']] + [('V', x) for _, x in K['V']]
    chu_so = {'hai': '2', 'ba': '3', 'bốn': '4', 'năm': '5', 'sáu': '6', 'bảy': '7', 'tám': '8', 'chín': '9', 'mười': '10', 'một': '1'}; S |= {v for k, v in chu_so.items() if re.search(r'(?<![\wÀ-ỹ])' + k + r'(?![\wÀ-ỹ])', goc, re.I)}
    for m, x in dong:
        la = {s for s in so(x) - S if not (s.isdigit() and any(s in z for z in S))}
        if la: ra['them_so'].append((m, x, sorted(la)))
        w = tieng(x); l = {z for z in w if z not in W}
        if len(w) >= 4 and len(l) > .34 * len(w): ra['them_chu'].append((m, x, round(len(l) / len(w), 2)))
    tat = ' '.join([*K['GUI'], *K['NHAN'], K['KY'], K['YKIEN'], *K['HOP'].values(), *(x for _, x in dong), *K['D'], trich_yeu]); co, S2 = tieng(tat) | {kd(x) for x in re.findall(r'[\wÀ-ỹ]+', tat)}, so(tat)
    for p in D.cat(y):
        w = tieng(p['t'])
        if len(w) >= 4 and len(w & co) < .55 * len(w): ra['thieu'].append(p['t'])
        elif (mat := {s for s in so(re.sub(r'^\W*(?:\(?\d{1,2}[.)/]|\[\d+h\d+\])\s*', '', p['t'])) - S2 if len(s) > 1 or '/' in s}) and not (D._CAU_DAN.search(p['t']) or D._GIAO_SOAN.search(p['t'])): ra['thieu_so'].append((p['t'], sorted(mat)))
    return ra


def hoi_thieu(L, loai):
    return [{'role': 'system', 'content': HE}, {'role': 'user', 'content': f'Các câu dưới đây nằm trong lời giao việc soạn một {loai.lower()} nhưng chưa được đưa vào bản ghi. Mỗi câu thuộc loại nào?\nB = tình hình, sự việc, việc đã làm, phải có trong văn bản.\nV = việc lãnh đạo giao, kết luận, phải có trong văn bản.\nD = lời nói với người soạn (cách viết, độ dài, ai xem, lời chào, lời nhắc), không đưa vào văn bản.\n\n' + '\n'.join(f'{i}. {x}' for i, x in enumerate(L, 1)) + f'\n\nTrả lời đúng {len(L)} dòng, mỗi dòng dạng "số=chữ cái".'}]


# Lời nói về chính văn bản đang soạn: không bao giờ là nội dung của văn bản hành chính.
_VE_BAN = re.compile(r'(?<![\wÀ-ỹ])(?:(?:một|hai|nửa|\d)\s+(?:trang|tờ)(?:\s+(?:rưỡi|thôi|là))?|đánh\s+số|gạch\s+đầu\s+dòng|xuống\s+dòng|mở\s+ngoặc|trong\s+ngoặc|in\s+đậm|viết\s+hoa|chữ\s+tắt|viết\s+tắt|chừa\s+(?:chỗ\s+)?trống|để\s+trống|câu\s+(?:đầu|cuối|này|dẫn)|đoạn\s+(?:đầu|cuối|này|mở|dẫn)|cả\s+bản|viết\s+(?:là|thành|rõ|gọn|ngắn|dài|đủ|chặt|sao|cho)|ghi\s+(?:là|rõ|đủ|ngắn|gọn|y|nguyên|thêm)|đừng\s+(?:viết|ghi|thêm|nêu|kể|bê|đặt|dùng|tự|vẽ|để)|không\s+(?:viết|ghi)\s+thành|trình\s+ký|(?:cho|đưa|để)\s+(?:anh|chị|tôi|mình)\s+(?:xem|duyệt|đọc)|em|anh|chị|tôi|mình|nhé|ạ)(?![\wÀ-ỹ])', re.I)
def la_dan(x):
    """Dòng này nói với người soạn chứ không phải nội dung?"""
    import doc_de as D
    x = re.sub(r'(?<![\wÀ-ỹ])(?:trẻ|anh|chị|các|đàn|cho|những)\s+em(?![\wÀ-ỹ])|(?<![\wÀ-ỹ])em\s+(?:nào|học|bé)', ' ', _gon(x), flags=re.I); n = len({m[0].lower() for m in _VE_BAN.finditer(re.sub(r'"[^"]*"|“[^”]*”', ' ', x))}); return n >= 2 or n == 1 and (bool(D._CAU_DAN.search(x)) or len(x.split()) <= 12)


def thanh_mau(K, loai):
    """K → (mẩu, nhãn, ô) đúng dạng doc_de.lap nhận."""
    P, N, dong = [], [], 0
    def them(n, t, cap=0, kieu='1'):
        nonlocal dong; P.append({'t': t, 'dong': dong, 'cap': cap, 'dau': True, 'kieu': kieu}); N.append(n); dong += 1
    if loai == 'Thông báo' and K['HOP'].get('BAO'): them('H', re.sub(r'\s*,\s*', ', ', K['HOP']['BAO']) + ' báo cáo')
    if loai == 'Thông báo' and K['HOP'].get('DU'): them('H', 'Dự: ' + K['HOP']['DU'])
    for x in K['D']: them('D', x)
    for x in K['B']: them('B', x)
    for x in K['X']: them('B' if loai == 'Thông báo' else 'V', x)
    for i, (c, x) in enumerate(K['V']):
        con = i + 1 < len(K['V']) and K['V'][i + 1][0] > c
        them('M' if con and x.endswith(':') and c == 0 else 'V', x, c, '1' if c == 0 else 'a' if c == 1 else 'i')
    F = {'GUI': list(K['GUI']), 'NHAN': list(K['NHAN']), 'KY': K['KY'], 'YKIEN': K['YKIEN'], **{a: K['HOP'].get(a, '') for a in ('NGAY', 'NOI', 'DU')}}
    return P, N, F


def sap(sinh, y, loai, trich_yeu, cq=''):
    """→ (K, đối chiếu) hoặc None. K đã sửa: dòng có số lạ thay bằng câu gốc gần nhất hoặc bỏ; ý thiếu đã hỏi lại và xếp vào mục."""
    import doc_de as D
    K = doc_sap(sinh(hoi_sap(y, loai, trich_yeu, cq), min(2400, 400 + int(len(y) * .9))))
    if not K: return None
    d = doi_chieu(K, y, trich_yeu); P = [p['t'] for p in D.cat(y)]; bo = []
    def gan(x):
        w = tieng(x); t = max(P, key=lambda p: len(w & tieng(p)) / max(1, len(w)), default=''); return t if t and len(w & tieng(t)) >= .5 * len(w) else ''
    for m, x, _ in d['them_so'] + [z for z in d['them_chu'] if z[2] > .5]:
        t = gan(x); bo.append((m, x, t))
        if m == 'V': K['V'] = [(c, t if z == x else z) for c, z in K['V'] if z != x or t]
        else: K[m] = [t if z == x else z for z in K[m] if z != x or t]
    for m in ('B', 'X'): K['D'] += [x for x in K[m] if la_dan(x)]; K[m] = [x for x in K[m] if not la_dan(x)]
    K['D'] += [x for _, x in K['V'] if la_dan(x)]; K['V'] = [(c, x) for c, x in K['V'] if not la_dan(x)]
    L = [t for t in d['thieu'] + [t for t, _ in d['thieu_so']] if not la_dan(t) and not D._GIAO_SOAN.search(t)][:14]; d['hoi_lai'] = []
    if len(L) > max(4, .4 * len(P)): return None                                     # bản sắp bỏ quá nhiều: không tin
    if L:
        N = {int(a): b.upper() for a, b in re.findall(r'(?m)^\W*(\d{1,2})\s*[=:.)]\s*\W?([BVDbvd])(?![\wÀ-ỹ])', sinh(hoi_thieu(L, loai), 6 * len(L) + 20))}
        for i, t in enumerate(L, 1):
            n = N.get(i, 'D' if la_dan(t) else 'V' if D._CO_VIEC.search(t) else 'B'); d['hoi_lai'].append((n, t))
            if n == 'V': K['V'].append((0, t))
            elif n == 'B': (K['X'] if loai == 'Thông báo' else K['B']).append(t)
            else: K['D'].append(t)
    if not K['V'] and not K['X']: return None
    d['thay'] = bo; return K, d


def doc(sinh, y, loai, trich_yeu, cq='', danh_ba=None, nhan_sua=''):
    """Cùng dạng với doc_de.doc: (bản ghi theo khuôn, thông tin) hoặc None để bên gọi quay về cách QĐ-94."""
    import json, doc_de as D
    if loai not in ('Công văn', 'Thông báo', 'Công điện') or not (y or '').strip(): return None
    r = sap(sinh, y, loai, trich_yeu, cq)
    if not r: return None
    K, so_ = r; P, N, F = thanh_mau(K, loai)
    try: L = json.loads(nhan_sua or '')
    except ValueError: L = None
    if isinstance(L, list) and len(L) == len(P) and all(isinstance(x, list) and len(x) == 2 and x[0] in D.NHAN and isinstance(x[1], str) for x in L): P = [dict(p, t=x[1].strip() or p['t']) for p, x in zip(P, L)]; N = [x[0] for x in L]      # người soạn đã sửa cách hiểu
    if loai != 'Thông báo': F['GUI'] = D.ro_noi(sinh, D._bo_noi_bo(F['GUI'], cq), y, F['NHAN'])
    s, tt = D.lap(P, N, F, y, loai, cq, danh_ba, trich_yeu); tt['sap'] = so_; return s, tt
