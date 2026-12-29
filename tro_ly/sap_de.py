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
1. Giữ chữ của người giao: số, ngày, số hiệu, tên cơ quan, tên người, điều kiện ("nếu có", "chỉ được", "ban đầu"), từ chỉ hậu quả ("chết", "bị thương") phải y như lời giao việc. Được bỏ lời nói chuyện, được nối câu cho trọn ý. Không thêm việc, không thêm cơ quan, không thêm hạn, không giải thích. Lời giao việc gõ không dấu thì viết lại có dấu.
2. Chữ viết tắt để nguyên như người giao viết, không tự mở ra, không đoán nghĩa.
3. BỐI CẢNH: tình hình, sự việc, tin báo, văn bản đến, việc đã làm rồi, lời chia buồn, mục đích, lý do. NHẬN XÉT: lời khen, lời phê bình, đánh giá của lãnh đạo. VIỆC GIAO: điều lãnh đạo yêu cầu, đồng ý, kết luận. Thông báo kết luận họp thì không dùng BỐI CẢNH: cuộc họp bàn gì, ai dự, ai báo cáo ghi ở CUỘC HỌP; tình hình và lý do lãnh đạo nói ghi ở NHẬN XÉT.
4. LỜI DẶN NGƯỜI SOẠN: mọi câu nói với người soạn về cách viết: dài ngắn, thứ tự, chữ tắt, chữ hoa, đừng ghi gì, không có hạn, chừa trống, bao giờ trình, ai xem. Các câu này không được nằm lẫn trong BỐI CẢNH, NHẬN XÉT hay VIỆC GIAO, kể cả khi đi liền sau một việc giao.
5. Nhưng khi lời dặn cho biết một nội dung phải có trong văn bản ("mở ngoặc nói rõ hai thứ: A, B"; "câu cuối báo để Bộ X thực hiện"; "mục 1 đến 3 đều có vế phối hợp với Bộ Y"; "bản mềm gửi vào địa chỉ này"; "gửi kèm phụ lục") thì đưa nội dung ấy vào đúng chỗ của nó, đúng những mục được nói đến.
6. Người giao dặn thứ tự (ghi ngược, tách theo cơ quan, cái gì để trước) thì sắp theo lời dặn ấy.
7. Mỗi cơ quan một số; một cơ quan có nhiều việc thì tách a), b), c). Việc không nói rõ ai làm thì chỉ ghi việc, không đoán.
8. Không bỏ sót ý nào. Mục nào lời giao việc không nói thì ghi "không": không nói ai ký thì NGƯỜI KÝ ghi "không", không nói nơi nhận thì NƠI NHẬN ghi "không".'''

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
Chữ tắt viết ra hết.''',
'''[GỬI] không
[NƠI NHẬN] không
[NGƯỜI KÝ] không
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


def _hop(L):
    """Các dòng của mục CUỘC HỌP → {'NGAY', 'NOI', 'DU', 'BAO'}. Dòng lạ đứng sau "Dự:" là người dự."""
    h, nay = {}, ''; KH = (('NGAY', r'Ngày|Thời\s+gian'), ('NOI', r'Nơi|Địa\s+điểm'), ('DU', r'(?:Thành\s+phần\s+)?Dự(?:\s+họp)?|Thành\s+phần'), ('BAO', r'(?:Bên\s+|Cơ\s+quan\s+)?[Bb]áo\s+cáo'), ('', r'Hình\s+thức|Chủ\s+trì|Nội\s+dung|Bàn(?:\s+về)?|Tên'))
    for x in (z for d in L for z in re.split(r'\s+\|\s+', d)):
        x = _gon(x).strip(' ;'); m = next(((a, g) for a, b in KH if (g := re.match(r'(?:' + b + r')\s*:\s*(.*)$', x))), None)
        if m: nay, v = m[0], m[1][1]
        else: nay, v = 'DU', re.sub(r'^([^:]{2,60}?)\s*:\s*(?=\S)', lambda g: (g[1] if re.match(r'(?:Bộ|BT|TT|PTTg|BTCN|PCN|CT|Các\s+P|Phó)', g[1]) else g[1][:1].lower() + g[1][1:]) + ' ', re.sub(r'^Đại\s+diện\s+đầu\s+cầu[^:]{0,40}:\s*', '', x))
        if nay and v and not re.search(r'^\W*(?:không|chưa)(?:\s+(?:có|rõ|nêu|nói))?\W*$|không\s+nêu|chưa\s+rõ', v, re.I): h[nay] = h[nay] + '; ' + v.strip(' .;') if h.get(nay) else v.strip(' .;')
    return h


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
    K['HOP'] = _hop(K['HOP']); return K


_SH = re.compile(r'(?<![\w/])\d+[a-z]?/(?:\d{4}/)?[A-ZĐ][\w&Đ-]*|(?<![\w/])\d+-[A-ZĐ]+/[A-ZĐ]+')
def so(t):
    """Số liệu, ngày, số hiệu trong một câu, đã bỏ số 0 đứng đầu."""
    t = str(t); ra = {kd(x) for x in _SH.findall(t)}; t = _SH.sub(' ', t); t = re.sub(r'(?<=\d)[.](?=\d{3}(?!\d))', '', t)
    for x in re.findall(r'\d+(?:[.,]\d+)?', t): ra.add(x.lstrip('0').replace('.', ',') or '0')
    return ra
def tieng(t): return {kd(x) for x in do_phu._tieng(CY.mo_viet_tat(_gon(t))) if not x.isdigit() and len(x) > 1}


# ---------- đối chiếu bản sắp với đề
_mo = lambda s: CY.mo_viet_tat(_gon(s))
_BO = re.compile(r'(?<![\wÀ-ỹ])Bộ\s+(' + CY._TB + r')(?![\wÀ-ỹ])')
_TAT = re.compile(r'(?<![\wÀ-ỹ&/-])[A-ZĐ]{2,}(?:&[A-ZĐ]{2,})?(?![\wÀ-ỹ&/-])')
def cac_bo(s): return {kd(m) for m in _BO.findall(_mo(s))}
def _ve(t):
    """Một mẩu của đề → các vế đủ dài để đối chiếu (câu dài thì chẻ theo dấu phẩy, chấm phẩy)."""
    if len(t.split()) <= 28: return [t]
    ra, nay = [], ''
    for x in re.split(r'(?<=[;,:])\s+', t):
        nay = (nay + ' ' + x).strip()
        if len(nay.split()) >= 9: ra.append(nay); nay = ''
    if nay: ra = ra[:-1] + [ra[-1] + ' ' + nay] if ra and len(nay.split()) < 6 else ra + [nay]
    return ra
_HANH_VI = [re.compile(r'(?<![\wÀ-ỹ])(?:' + x + r')(?![\wÀ-ỹ])', re.I) for x in (r'chia\s+buồn', r'khen|biểu\s+dương|hoan\s+nghênh|ghi\s+nhận|đánh\s+giá\s+cao', r'phê\s+bình|nhắc\s+nhở|rút\s+kinh\s+nghiệm|kiểm\s+điểm', r'đồng\s+ý|chấp\s+thuận|nhất\s+trí|thống\s+nhất')]
def _phu(w, D): return max((len(w & x) for x in D), default=0) / max(1, len(w))


def doi_chieu(K, y, trich_yeu=''):
    """→ {'them_so': [(mục, dòng, số lạ)], 'them_chu': [(mục, dòng, tỉ lệ lạ)], 'them_bo': [(mục, dòng, bộ lạ)], 'thieu': [phần của đề chưa thấy ở dòng nào], 'thieu_so': [...]}"""
    import doc_de as D
    goc = y + ' ' + trich_yeu; ra = {'them_so': [], 'them_chu': [], 'them_bo': [], 'thieu': [], 'thieu_so': []}
    W = tieng(goc) | {kd(x) for x in re.findall(r'[\wÀ-ỹ]+', goc)}; S, B = so(goc), cac_bo(goc) | {kd(m) for m in re.findall(CY._TB, _mo(goc))}
    chu_so = {'hai': '2', 'ba': '3', 'bốn': '4', 'năm': '5', 'sáu': '6', 'bảy': '7', 'tám': '8', 'chín': '9', 'mười': '10', 'một': '1', 'rưỡi': '30'}; S |= {v for k, v in chu_so.items() if re.search(r'(?<![\wÀ-ỹ])' + k + r'(?![\wÀ-ỹ])', goc, re.I)}
    dong = [('B', x) for x in K['B']] + [('X', x) for x in K['X']] + [('V', x) for _, x in K['V']]
    for m, x in dong:
        la = {s for s in so(x) - S if not (s.isdigit() and any(s in z for z in S))}
        if la: ra['them_so'].append((m, x, sorted(la)))
        w = tieng(x); l = {z for z in w if z not in W}
        if len(w) >= 4 and len(l) > .34 * len(w): ra['them_chu'].append((m, x, round(len(l) / len(w), 2)))
        if b := cac_bo(x) - B: ra['them_bo'].append((m, x, sorted(b)))
    dau = ' '.join([*K['GUI'], *K['NHAN'], K['KY'], K['YKIEN'], *K['HOP'].values(), trich_yeu]); V = [x for _, x in K['V']]
    khoi = [x for _, x in dong] + [dau, *K['HOP'].values(), *K['D']] + [V[i] + ' ' + V[i + 1] for i in range(len(V) - 1)] + [K['B'][i] + ' ' + K['B'][i + 1] for i in range(len(K['B']) - 1)] + [' '.join(K['D'])]      # gộp hai dòng liền nhau: đề mục và việc dưới đề mục
    KW = [tieng(x) | {kd(z) for z in re.findall(r'[\wÀ-ỹ]+', x)} for x in khoi]; S2 = so(' '.join(khoi)) | so(trich_yeu)
    CA = set().union(*KW) if KW else set(); VE = [(p, _ve(p['t'])) for p in D.cat(y)]; dem = {}
    for _, vv in VE:
        for v in vv:
            for z in tieng(v): dem[z] = dem.get(z, 0) + 1
    def sot(v):                                                                      # phần lớn chữ chưa thấy ở dòng nào, hoặc chữ chỉ có riêng ở vế này ("chia buồn") mất gần hết
        w = tieng(v); rieng = {z for z in w if dem[z] == 1}; return len(w) >= 4 and (_phu(w, KW) < .55 or len(rieng) >= 3 and len(rieng - CA) >= .6 * len(rieng))
    for p, vv in VE:
        L = [v for v in vv if sot(v)]; gop = []
        for v in L: gop = gop[:-1] + [gop[-1] + ' ' + v] if gop and gop[-1] + ' ' + v in _gon(p['t']) else gop + [v]
        ra['thieu'] += gop
        for h in _HANH_VI:                                                           # lời chia buồn, khen, phê bình, đồng ý: có trong đề mà không dòng nào có thì là sót, dù các chữ khác đều đã thấy
            if h.search(p['t']) and not any(h.search(x) for _, x in dong) and not any(h.search(x) for x in ra['thieu'] if not la_dan(x) and not D._GIAO_SOAN.search(x)): ra['thieu'].append(next(v for v in re.split(r'\s*[,;]\s+(?!(?:với|tới|đến|cùng)\s)', _gon(p['t'])) if h.search(v)) if len(p['t'].split()) > 40 else _gon(p['t']))
        if not gop and (mat := {s for s in so(re.sub(r'^\W*(?:\(?\d{1,2}[.)/]|\[\d+h\d+\])\s*', '', p['t'])) - S2 if len(s) > 1 or '/' in s}) and not (D._CAU_DAN.search(p['t']) or D._GIAO_SOAN.search(p['t'])): ra['thieu_so'].append((p['t'], sorted(mat)))
    return ra


def hoi_thieu(L, loai):
    return [{'role': 'system', 'content': HE}, {'role': 'user', 'content': f'Các câu dưới đây nằm trong lời giao việc soạn một {loai.lower()} nhưng chưa được đưa vào bản ghi. Mỗi câu thuộc loại nào?\nB = tình hình, sự việc, lời chia buồn, nhận xét, việc đã làm, phải có trong văn bản.\nV = việc lãnh đạo giao, kết luận, phải có trong văn bản.\nD = lời nói với người soạn (cách viết, độ dài, ai xem, lời chào, lời nhắc), không đưa vào văn bản.\n\n' + '\n'.join(f'{i}. {x}' for i, x in enumerate(L, 1)) + f'\n\nTrả lời đúng {len(L)} dòng, mỗi dòng dạng "số=chữ cái".'}]


# ---------- gọt lời dặn còn lẫn trong nội dung
# Dấu hiệu để HỎI, không phải để cắt: câu có một trong các chữ này thì đưa mô hình đọc lại.
_NGHI = re.compile(r'(?<![\wÀ-ỹ])(?:em|anh|chị|tôi|mình|nhé|nha|ạ|đừng|nhớ|kẻo|chữ|câu|vế|đoạn|cụm|chừa|trống|điền|viết|ghi|nêu|tóm|in\s+đậm|ngoặc|gõ|mục\s+\d|mở\s+(?:đầu|bằng)|kết\s+bằng|tiếp\s+(?:đến|theo)|rồi\s+(?:là|đến|chuyển)|cần\s+nói|phải\s+nói|nói\s+rõ|chiều\s+thứ|bản\s+gốc|không\s+(?:đoán|phải|có\s+hạn|ấn\s+định))(?![\wÀ-ỹ])', re.I)
_VE_BAN = re.compile(r'(?<![\wÀ-ỹ])(?:(?:một|hai|nửa|\d)\s+(?:trang|tờ)(?:\s+(?:rưỡi|thôi|là))?|đánh\s+số|gạch\s+đầu\s+dòng|xuống\s+dòng|mở\s+ngoặc|trong\s+ngoặc|in\s+đậm|viết\s+hoa|chữ\s+tắt|viết\s+tắt|chừa\s+(?:chỗ\s+)?trống|để\s+trống|câu\s+(?:đầu|cuối|này|dẫn)|đoạn\s+(?:đầu|cuối|này|mở|dẫn)|cả\s+bản|viết\s+(?:là|thành|rõ|gọn|ngắn|dài|đủ|chặt|sao|cho)|ghi\s+(?:là|rõ|đủ|ngắn|gọn|y|nguyên|thêm)|đừng\s+(?:viết|ghi|thêm|nêu|kể|bê|đặt|dùng|tự|vẽ|để|gắn|đoán)|không\s+(?:viết|ghi)\s+thành|trình\s+ký|(?:không|k|ko)\s+(?:có\s+)?(?:hạn|mốc)(?!\s+(?:chế|mức))|(?:có|đúng|thành|chia)\s+(?:\d|hai|ba|bốn|năm|sáu|bảy)\s+(?:mục|đoạn|phần)|để\s+ở\s+(?:trên|dưới|cuối|đầu)|(?:cho|đưa|để)\s+(?:anh|chị|tôi|mình)\s+(?:xem|duyệt|đọc)|em|anh|chị|tôi|mình|nhé|ạ)(?![\wÀ-ỹ])', re.I)
_KHONG_DAN = re.compile(r'(?<![\wÀ-ỹ])(?:trẻ|anh|chị|các|đàn|cho|những)\s+em(?![\wÀ-ỹ])|(?<![\wÀ-ỹ])em\s+(?:nào|học|bé)', re.I)
def la_dan(x):
    """Dòng này nói với người soạn chứ không phải nội dung?"""
    import doc_de as D
    x = _KHONG_DAN.sub(' ', _gon(x)); n = len({m[0].lower() for m in _VE_BAN.finditer(re.sub(r'"[^"]*"|“[^”]*”', ' ', x))}); return n >= 2 or n == 1 and (bool(D._CAU_DAN.search(x)) or len(x.split()) <= 12)


GOT = '''Các dòng dưới đây sẽ đưa vào văn bản hành chính nhưng có thể còn lẫn lời người giao nói riêng với người soạn: cách viết, chỗ để trống, lời nhắc, lời giải thích vì sao phải viết như thế. Với từng dòng: bỏ phần nói riêng với người soạn, giữ nguyên từng chữ phần còn lại. Dòng chỉ có lời nói riêng thì ghi "(bỏ)". Dòng không lẫn gì thì chép lại nguyên dòng. Không thêm ý, không viết lại.

Ví dụ:
1. Sở X hỗ trợ giống lúa cho dân, vế này đừng quên nhé. Số tấn chưa có, em để trống.
2. Phải ghi luôn là tiến độ còn chậm, nhất là khâu đấu thầu.
3. Khen các xã làm tốt. Khen mà bỏ chỗ kia là hỏng.
4. Tiếp theo nêu vì sao phải gấp: mùa mưa đã tới, đê chưa xong.
5. Ghi "12,50", không viết gọn.
6. Nông trường Y báo cáo trước 15/9/2023 (hạn này viết đủ ngày tháng).
7. Mục 2: Sở Z mở lớp tập huấn, chỉ được mở sau khi có giáo trình.
Trả lời:
1. Sở X hỗ trợ giống lúa cho dân.
2. Tiến độ còn chậm, nhất là khâu đấu thầu.
3. Khen các xã làm tốt.
4. Mùa mưa đã tới, đê chưa xong.
5. (bỏ)
6. Nông trường Y báo cáo trước 15/9/2023.
7. Sở Z mở lớp tập huấn, chỉ được mở sau khi có giáo trình.'''
def hoi_got(L): return [{'role': 'system', 'content': HE}, {'role': 'user', 'content': GOT + '\n\nBài cần làm:\n' + '\n'.join(f'{i}. {x}' for i, x in enumerate(L, 1)) + f'\nTrả lời ({len(L)} dòng):'}]
_DAN_RO = lambda t: la_dan(t) or bool(_CD_().search(t)) or bool(_NGHI.search(t)) and not re.match(r'\W*(?:Bộ|UBND|Ủy|Sở|B[A-ZĐ]|Chủ\s+tịch)', t)
def _CD_():
    import doc_de as D
    return D._CAU_DAN
def _dat_got(x, m):
    """Bản gọt chỉ được bớt, và chỗ bớt phải có dấu hiệu lời dặn."""
    a, b = [kd(z) for z in re.findall(r'[\wÀ-ỹ]+', x)], [kd(z) for z in re.findall(r'[\wÀ-ỹ]+', m)]; i, le = 0, 0
    for z in b:                                                                      # đúng thứ tự chữ của dòng cũ
        j = next((j for j in range(i, len(a)) if a[j] == z), None)
        if j is None: le += 1
        else: i = j + 1
    if le > 1 or not b: return False
    con = {kd(z) for z in re.findall(r'[\wÀ-ỹ]+', m)}
    for c in re.split(r'(?<=[.;!?])\s+', x):
        w = [kd(z) for z in re.findall(r'[\wÀ-ỹ]+', c)]
        if _NGHI.search(c) and sum(z not in con for z in w) >= .5 * len(w): continue         # cả câu là lời dặn: bỏ cả câu
        for v in re.split(r'(?<=:)\s+|,\s+(?![^(]*\))|\s*[()]\s*', c):
            w = [kd(z) for z in re.findall(r'[\wÀ-ỹ]+', v)]; mat = [z for z in w if z not in con]
            if len(mat) >= 2 and len(mat) > .4 * len(w) and not _NGHI.search(v): return False
    return True
def got(sinh, K):
    """Hỏi lại các dòng nghi còn lẫn lời dặn, thay bằng bản gọt nếu bản gọt chỉ bớt đi. → [(cũ, mới)]"""
    L = [('B', i, x) for i, x in enumerate(K['B'])] + [('X', i, x) for i, x in enumerate(K['X'])] + [('V', i, x) for i, (_, x) in enumerate(K['V'])]
    L = [z for z in L if _NGHI.search(_KHONG_DAN.sub(' ', z[2])) or la_dan(z[2])][:16]; doi, bo = [], []
    if L:
        tr = sinh(hoi_got([x for _, _, x in L]), 40 + int(1.3 * sum(len(x.split()) for _, _, x in L) * 1.8)); M = {int(a): _gon(b) for a, b in re.findall(r'(?m)^\W*(\d{1,2})[.)]\s+(.+)$', tr)}
        for i, (k, j, x) in enumerate(L, 1):
            m = M.get(i, ''); trong_ = bool(re.fullmatch(r'\W*(?:bỏ|không\s+có)\W*', m, re.I))
            if trong_ and (la_dan(x) or len(x.split()) <= 25 and not re.match(r'\W*(?:Bộ|UBND|Ủy|Sở|B[A-ZĐ])', x)): bo.append((k, j)); doi.append((x, '')); K['D'].append(x)
            elif m and not trong_ and m != x and _dat_got(x, m):
                K[k][j] = (K['V'][j][0], m) if k == 'V' else m; doi.append((x, m))
            elif not m and la_dan(x): bo.append((k, j)); doi.append((x, '')); K['D'].append(x)
    for k in ('B', 'X', 'V'): K[k] = [z for j, z in enumerate(K[k]) if (k, j) not in bo]
    return doi


# ---------- sắp lại theo lời dặn về thứ tự
_THU_TU_DAN = re.compile(r'(?<![\wÀ-ỹ])(?:ghi\s+ngược|từ\s+dưới\s+lên|(?:xếp|sắp|lắp|chia|tách)\s+(?:lại|ra)|đảo\s+(?:lại|thứ\s+tự)|theo\s+(?:từng\s+)?cơ\s+quan|thứ\s+tự\s+(?:lộn|sau|như|là|mục)|(?:để|đưa|cho)\s+[^.;]{2,60}?(?:lên\s+(?:đầu|trước)|(?:ở|vào)\s+(?:mục\s+)?(?:đầu|cuối|sau\s+cùng)))(?![\wÀ-ỹ])', re.I)
def hoi_thu_tu(dan, L): return [{'role': 'system', 'content': HE}, {'role': 'user', 'content': 'Người giao việc dặn về thứ tự hoặc cách chia mục:\n' + '\n'.join('- ' + x for x in dan) + '\n\nCác mục đang có:\n' + L + '\n\nSắp lại các mục cho đúng lời dặn. Mỗi mục một số; việc nhỏ trong mục thì a), b), c). Sắp theo cơ quan thì mỗi cơ quan một mục, gom mọi việc của cơ quan ấy vào mục của nó, ghi dạng "1. Tên cơ quan:". Giữ nguyên chữ của từng việc, không thêm, không bỏ việc nào. Đã đúng rồi thì chép lại như cũ. Chỉ viết các mục.'}]
def xep_lai(sinh, K, y, loai):
    import doc_de as D
    dan = [_gon(p['t']) for p in D.cat(y) if _THU_TU_DAN.search(p['t']) and (D._CAU_DAN.search(p['t']) or re.search(r'(?<![\wÀ-ỹ])(?:em|mình|anh|chị|thứ\s+tự|(?:khi|lúc)\s+viết|cho\s+đúng|ghi\s+ngược|mục\s+(?:đầu|cuối))(?![\wÀ-ỹ])', p['t'], re.I))][:3]
    if not dan or len(K['V']) + len(K['X']) < 2: return False
    dau = [(0, x) for x in K['X']] if loai == 'Thông báo' else []; cu = dau + K['V']; i, j, L = 0, 0, []
    for c, x in cu:
        if c == 0: i += 1; j = 0; L.append(f'{i}. {x}')
        elif c == 1: j += 1; L.append(f'{chr(96 + min(j, 26))}) {x}')
        else: L.append('- ' + x)
    r = doc_sap('[VIỆC GIAO]\n' + sinh(hoi_thu_tu(dan, '\n'.join(L)), 120 + int(2.4 * sum(len(x.split()) for _, x in cu))))
    if not r or not r['V']: return False
    moi = r['V']; a, b = ' '.join(x for _, x in cu), ' '.join(x for _, x in moi); ta, tb = tieng(a), tieng(b)
    if so(a) != so(b) or len(ta - tb) > .04 * len(ta) or len(tb - ta) > .04 * len(tb) or cac_bo(a) != cac_bo(b) or not .85 <= len(b.split()) / max(1, len(a.split())) <= 1.35: return False
    NX = [tieng(x) for x in K['X']] if dau else []; K['V'] = moi; K['X_'] = [x for _, x in moi if NX and _phu(tieng(x), NX) >= .8]; K['X'] = [] if dau else K['X']
    return True


def thanh_mau(K, loai):
    """K → (mẩu, nhãn, ô) đúng dạng doc_de.lap nhận."""
    P, N, dong = [], [], 0
    def them(n, t, cap=0, kieu='1'):
        nonlocal dong; P.append({'t': t, 'dong': dong, 'cap': cap, 'dau': True, 'kieu': kieu}); N.append(n); dong += 1
    if loai == 'Thông báo' and K['HOP'].get('BAO'): them('H', re.sub(r'\s*,\s*', ', ', K['HOP']['BAO']) + ' báo cáo')
    if loai == 'Thông báo' and K['HOP'].get('DU'): them('H', 'Dự: ' + K['HOP']['DU'])
    for x in K['D']: them('D', x)
    for x in K['B']:                                                                 # thông báo: "Cuộc họp bàn hai đề án …" là lời dẫn, không phải kết luận
        them('D' if loai == 'Thông báo' and re.match(r'(?:Kết\s+luận\s+(?:của\s+)?)?(?:Cuộc\s+)?[Hh]ọp(?![\wÀ-ỹ])|(?:Thường\s+trực|TT)\s+C[PH]\S*(?:\s+phủ)?\s+họp', x) and not re.search(r'(?<![\wÀ-ỹ])(?:phải|chưa|yêu\s+cầu|còn)(?![\wÀ-ỹ])', x) else 'B', x)
    for x in K['X']: them('B' if loai == 'Thông báo' else 'V', x)
    V = []
    for c, x in K['V']:                                                              # "b) … phải làm rõ:" rồi (i), (ii): khuôn sau chỉ có hai cấp nên nối vào dòng trên
        if c == 2 and V and V[-1][0] >= 1: n = V[-1][2] + 1; V[-1] = (V[-1][0], V[-1][1].rstrip(' ;.') + (' ' if n == 1 else '; ') + ['', '(i)', '(ii)', '(iii)', '(iv)', '(v)', '(vi)', '(vii)', '(viii)', '(ix)', '(x)'][min(n, 10)] + ' ' + x.rstrip(' ;.'), n)
        else: V.append((min(c, 1), x, 0))
    nx = K.get('X_') or []
    for i, (c, x, _) in enumerate(V):
        con = i + 1 < len(V) and V[i + 1][0] > c
        them('M' if con and x.endswith(':') and c == 0 else 'B' if x in nx else 'V', x, c, '1' if c == 0 else 'a')
    F = {'GUI': list(K['GUI']), 'NHAN': list(K['NHAN']), 'KY': K['KY'], 'YKIEN': K['YKIEN'], **{a: K['HOP'].get(a, '') for a in ('NGAY', 'NOI', 'DU')}}
    return P, N, F


def _co_o_de(x, y):
    """Tên người, chức danh, cơ quan do mô hình điền có thật trong đề không."""
    import doc_de as D
    return bool(_gon(x)) and (D._co_that(x, y) or tieng(x) <= tieng(y) | {kd(z) for z in re.findall(r'[\wÀ-ỹ]+', y)})


def _nguoi_ky(K, y):
    import doc_de as D
    L = [_gon(p['t']) for p in D.cat(y) if re.search(r'(?<![\wÀ-ỹ])ký(?![\wÀ-ỹ])', p['t']) and not re.search(r'(?<![\wÀ-ỹ])ký\s+(?:ban\s+hành|kết|hợp\s+đồng)', p['t'])]
    if not re.search(r'[ăâđêôơư]|[\u1ea0-\u1ef9]', y.lower()):                         # gõ không dấu
        x = re.sub(r'\s*\(.*$', '', K['KY']); return x if x and re.search(r'(?<!\w)ky(?!\w)', y) and kd(x) in kd(y) else ''
    ky = re.sub(r'\s*,?\s+ký(?:\s+thay.*)?$|,\s+ký\s+thay.*$', '', D.ky_theo_cau(L))
    if not ky and L and K['KY'] and _co_o_de(re.sub(r'\s*\(.*$', '', K['KY']), ' '.join(L)): ky = re.sub(r'\s*\(.*$', '', K['KY'])
    return ky


def _them_gan(K, muc, t, P):
    """Đặt ý bị sót cạnh ý đứng ngay trước nó trong đề."""
    tr = _gon(' '.join(P)); vt = tr.find(_gon(t)[:40]); truoc = tr[max(0, vt - 160):vt] if vt > 0 else ''; w = tieng(truoc); L = [x for _, x in K['V']] if muc == 'V' else K[muc]
    i = max(range(len(L)), key=lambda i: len(tieng(L[i]) & w) / max(1, len(tieng(L[i]))), default=-1) if w else -1; i = i if i >= 0 and len(tieng(L[i]) & w) >= .3 * min(len(w), len(tieng(L[i]))) else len(L) - 1
    if vt <= 0: i = len(L) - 1
    if muc == 'V':
        c = K['V'][i][0] if i >= 0 else 0; K['V'].insert(i + 1, (c, t))
    else: K[muc].insert(i + 1, t)


def sap(sinh, y, loai, trich_yeu, cq=''):
    """→ (K, đối chiếu) hoặc None. Bản sắp của mô hình sau khi phần mềm đối chiếu, hỏi lại chỗ sót, gọt lời dặn còn lẫn, sắp lại theo lời dặn thứ tự."""
    import doc_de as D
    K = doc_sap(sinh(hoi_sap(y, loai, trich_yeu, cq), min(2400, 400 + int(len(y) * .9))))
    if not K: return None
    P = [p['t'] for p in D.cat(y)]; goc = _gon(y + ' ' + trich_yeu); bo = []
    d0 = doi_chieu(K, y, trich_yeu); la = sorted({b for _, _, L in d0['them_bo'] for b in L})
    if la and len(la) == 1:                                                          # "BN" (Bắc Ninh) bị mở nhầm thành tên một bộ: trả lại chữ viết tắt của đề
        tat = ' '.join([*K['GUI'], *K['NHAN'], *K['HOP'].values(), *K['B'], *K['X'], *(x for _, x in K['V'])]); dau_ = ('b' + ''.join(z[0] for z in la[0].split())).upper(); mat = [w for w in dict.fromkeys(_TAT.findall(y)) if w not in _TAT.findall(tat) and dau_.startswith(kd(w).upper())]
        if len(mat) == 1:
            f = lambda x: _BO.sub(lambda m: mat[0] if kd(m[1]) == la[0] else m[0], x) if kd(la[0]) in kd(x) else x
            for k in ('GUI', 'NHAN', 'B', 'X', 'D'): K[k] = [f(x) for x in K[k]]
            K['V'] = [(c, f(x)) for c, x in K['V']]; bo.append(('*', la[0], mat[0]))
    def gan(x):
        w = tieng(x); V = [v for p in P for v in [p] + (_ve(p) if len(_ve(p)) > 1 else [])]; t = max(V, key=lambda p: (len(w & tieng(p)) / max(1, len(w | tieng(p)))), default=''); return t if t and len(w & tieng(t)) >= .5 * len(w) else ''
    def thay(m, x, t):
        bo.append((m, x, t))
        if m == 'V': K['V'] = [(c, t if z == x else z) for c, z in K['V'] if z != x or t]
        else: K[m] = [t if z == x else z for z in K[m] if z != x or t]
    W = tieng(goc) | {kd(x) for x in re.findall(r'[\wÀ-ỹ]+', goc)}
    for m, x in [(m, x) for m in ('B', 'X') for x in list(K[m])] + [('V', x) for _, x in list(K['V'])]:      # "gây thiệt hại 4 người" cho "chết 4 người": vế có số mà quá nửa là chữ lạ thì lấy lại vế của đề có cùng số
        moi = x
        for v in re.split(r'(?<=[,;.])\s+', x):
            w = [kd(z) for z in re.findall(r'[^\W\d]+', v)]; s = so(v)
            if s and 2 <= len(w) <= 9 and sum(z not in W for z in w) >= .5 * len(w):
                G = [g for p in P for g in re.split(r'\s*[,;.]\s+|[.;,]$', p) if g and s <= so(g) and len(g.split()) <= 14 and set(w) & {kd(z) for z in re.findall(r'[^\W\d]+', g)}]
                if len(G) == 1: moi = moi.replace(v, G[0].strip(' ,;.') + (v[-1] if v[-1] in ',;.' else ''))
        if moi != x: thay(m, x, moi)
    d = doi_chieu(K, y, trich_yeu)
    for m, x, _ in d['them_so'] + d['them_bo'] + [z for z in d['them_chu'] if z[2] > .5]: thay(m, x, gan(x))
    d = doi_chieu(K, y, trich_yeu) if bo else d
    L = [t for t in d['thieu'] + [t for t, _ in d['thieu_so']] if not la_dan(t) and not D._GIAO_SOAN.search(t)][:14]; d['hoi_lai'] = []
    if sum(len(t.split()) for t in L) > max(60, .45 * len(y.split())): return None                                     # bản sắp bỏ quá nhiều: không tin
    if L:
        N = {int(a): b.upper() for a, b in re.findall(r'(?m)^\W*(\d{1,2})\s*[=:.)]\s*\W?([BVDbvd])(?![\wÀ-ỹ])', sinh(hoi_thieu(L, loai), 6 * len(L) + 20))}
        for i, t in enumerate(L, 1):
            n = N.get(i, 'D' if _DAN_RO(t) else 'V' if D._CO_VIEC.search(t) else 'B'); d['hoi_lai'].append((n, t)); t = re.sub(r'^\W*(?:\d+h\d+\]\s*)?', '', t).rstrip(' ,;:')
            if n == 'V': _them_gan(K, 'V', t, P)
            elif n == 'B': _them_gan(K, 'X' if loai == 'Thông báo' else 'B', t, P)
            else: K['D'].append(t)
    d['got'] = got(sinh, K); d['xep_lai'] = xep_lai(sinh, K, y, loai)
    f = lambda x: _gon(re.sub(r'^(?:Mục|Ý|Phần)\s+(?:\d{1,2}|[a-zđ])\s*[:.,]\s*(?=\S)', '', re.sub(r'\s*\((?:mục|ý|phần)\s+\d{1,2}\)', '', x)))
    K['B'], K['X'] = [f(x) for x in K['B'] if f(x)], [f(x) for x in K['X'] if f(x)]; K['V'] = [(c, f(x)) for c, x in K['V'] if f(x)]
    if K['V'] and K['V'][0][0] > 0: K['V'][0] = (0, K['V'][0][1])
    if not K['V'] and not K['X']: return None
    K['KY'] = _nguoi_ky(K, y); K['YKIEN'] = K['YKIEN'] if _co_o_de(K['YKIEN'], goc) else ''
    if K['HOP'].get('BAO') and not (re.search(r'báo\s+cáo|b/c', y, re.I) and _co_o_de(K['HOP']['BAO'], ' '.join(p for p in P if re.search(r'báo\s+cáo|b/c', p, re.I)))): K['HOP'].pop('BAO')
    if K['HOP'].get('DU') and not K['HOP'].get('BAO'):
        g = re.search(r'(?:^|;\s*)([^;]{3,80}?)\s+(?:là\s+)?(?:(?:hai|ba)\s+bên\s+)?báo\s+cáo\s*$', K['HOP']['DU'])
        if g: K['HOP']['BAO'] = g[1]; K['HOP']['DU'] = K['HOP']['DU'][:g.start()].strip(' ;')
    G = []
    for x in K['GUI']:                                                               # "Bộ trưởng 5 bộ (Tư pháp, Nội vụ)" → từng bộ
        g = re.fullmatch(r'((?:các\s+)?(?:Bộ\s+trưởng|BT)\s+)?(?:các\s+)?(?:\d+|hai|ba|bốn|năm|sáu|bảy)\s+[Bb]ộ\s*[(:]\s*(.+?)\)?', x, re.I); G += [(('Bộ trưởng ' if g[1] else '') + ('' if re.match(r'(?:Bộ|B[A-ZĐ]{2})', z) else 'Bộ ') + z) for z in re.split(r'\s*[,;]\s*(?!Thể\s+thao|Bản)', g[2]) if z] if g else [x]
    K['GUI'] = G; K['NHAN'] = [z for x in K['NHAN'] for z in (re.split(r'\s*,\s*(?=(?:[Đđ]ài|TTXVN|[Tt]hông\s+tấn|[Bb]áo|Bộ\s|UBND))', x))]
    if g := re.search(r'[Đđ]ồng\s+kính\s+gửi:?\s+([^.;(\n]{2,80}?)\s*[,(]?\s*(?:để\s+)?(?:báo\s+cáo|b/c)', y): z = _gon(g[1]); K['GUI'] = [q for q in K['GUI'] if kd(z) not in kd(q)] + [z + ' để báo cáo']; K['NHAN'] = [q for q in K['NHAN'] if kd(z) not in kd(q)]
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
