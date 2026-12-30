"""QĐ-94 · Soát cuối: so từng ý của lời giao việc (đã gắn nhãn khi đọc đề) với bài đã dựng xong. Không hỏi mô hình.

Các bước trước sửa theo từng mẫu câu đã gặp; bước này không cần biết mẫu câu, chỉ xét vài điều luôn phải đúng:
ai ký, gửi ai, việc của ai, hạn nằm cạnh đúng việc, việc giao không nằm ở bối cảnh, bài có câu dẫn, không có câu cụt.
Chỉ báo để người soạn xem lại, không tự sửa bài."""
import re
import chuan_yeu_cau as CY, do_phu, phan_ket

HOA = 'A-ZĐÀ-ỸƯƠ'
_gon = lambda t: re.sub(r'\s+', ' ', str(t or '')).strip()
_CQ = r'(?:Bộ(?:\s+trưởng)?|Thống\s+đốc|Chủ\s+tịch|Ủy\s+ban|Ngân\s+hàng|Thanh\s+tra|Kiểm\s+toán|Bảo\s+hiểm|Văn\s+phòng|Tập\s+đoàn|Tổng\s+công\s+ty|Công\s+ty|Sở|Đài|Ban|Hội|Hiệp\s+hội|Mặt\s+trận|Công\s+an)'
_THOI = re.compile(r'(?<![\d/.])(\d{1,2})/(\d{1,2})(?:/(\d{4}))?(?![\d/])|(?:tháng|Tháng)\s+(\d{1,2})(?:/(\d{4}))?(?![\d/])|(?<![\d/])(\d{1,2})/(20\d\d)(?!\d)|[Qq]uý\s+([IVX]+|\d)(?:/(\d{4}))?')
_CAU_DAN = re.compile(r'(?:ý\s+kiến(?:\s+(?:chỉ\s+đạo|kết\s+luận))?|kết\s+luận|yêu\s+cầu|chỉ\s+đạo|đề\s+nghị|thông\s+báo|quyết\s+định)[^.\n]{0,90}?(?:như\s+sau)?\s*:', re.I)


def _moc(t):
    """Các mốc thời gian trong một câu: ('n', ngày, tháng), ('t', tháng), ('q', quý). Số hiệu văn bản không tính."""
    t = re.sub(r'(?<![\w/])\d+[a-z]?/(?:\d{4}/)?[A-ZĐ][\w&Đ-]*', ' ', t); t = re.sub(r'ngày\s+(\d{1,2})\s+tháng\s+(\d{1,2})', r'\1/\2', t); ra = set()
    for m in _THOI.finditer(t):
        if m[1] and m[2] and int(m[2]) <= 12 and int(m[1]) <= 31: ra.add(('n', int(m[1]), int(m[2])))
        elif m[4] or m[6]: ra.add(('t', int(m[4] or m[6])))
        elif m[8]: ra.add(('q', {'I': 1, 'II': 2, 'III': 3, 'IV': 4}.get(m[8], m[8])))
    return ra


def doan(bai):
    """Thân bài → [{'t': chữ, 'dau': đề mục đứng trên, 'viec': nằm sau câu dẫn}]."""
    v = list(phan_ket.NOI_NHAN.finditer(bai)); than = bai[:v[-1].start()] if v else bai; ra = []; dau = ''; viec = False
    k = re.search(r'(?m)^[ \t]*(?:Kính\s+gửi|[^\n]{0,170}\sđiện\s*:)[^\n]*(?:\n[ \t]*-[^\n]*)*', than) or re.search(r'(?m)^[ \t]*THÔNG\s+BÁO[^\n]*\n[^\n]*\n', than); than = than[k.end():] if k else than
    for d in re.split(r'\n+', than):
        d = _gon(d)
        if not d or re.match(r'Văn\s+phòng\s+Chính\s+phủ\s+(?:xin\s+)?(?:thông\s+báo|trân)', d): continue
        so = re.match(r'(\d{1,2})\.\s', d); con = re.match(r'(?:[a-zđ]\)|[-–+•])\s', d)
        if so: dau = ''
        ra.append({'t': d, 'dau': dau if con else '', 'viec': viec, 'so': bool(so)})
        if d.endswith(':') and (so or not con): dau = d
        if re.search(r'(?:như\s+sau|yêu\s+cầu|chỉ\s+đạo)\s*:$', d) and not so: viec = True; dau = ''
    return ra


def soat(hieu, y, bai, loai, cq=''):
    """hieu: [(nhãn, chữ)] từ bước đọc đề. → [(mã, lời báo)]"""
    import doc_de as D
    ra = []; mo = lambda t: CY.mo_viet_tat(_gon(t)); P = doan(bai); v = list(phan_ket.NOI_NHAN.finditer(bai)); cuoi = bai[v[-1].start():] if v else ''
    # 1. người ký
    ky = D.ky_theo_cau([t for n, t in hieu if n in 'DG'])
    if ky:
        chuc, ten, _ = D.ten_ky(ky, y, cq, loai); khoi = CY._THEO.get(chuc, '')
        ten = ten if 2 <= len(ten.split()) <= 4 and ten.lower() in _gon(y).lower() else ''
        if ten and ten.lower() not in _gon(cuoi[-160:]).lower(): ra.append(('nguoi_ky', f'yêu cầu ghi {ten} ký, khối ký của bài không có tên này'))
        elif khoi and _gon(khoi.split('\n')[0]) not in _gon(cuoi): ra.append(('nguoi_ky', f'chức danh ký phải là “{_gon(khoi)}”'))
    # 2. Kính gửi
    kg = re.search(r'(?m)^[ \t]*Kính\s+gửi[^\n]*(?:\n[ \t]*-[^\n]*)*', bai); kg = _gon(kg[0]) if kg else ''
    if loai == 'Công văn' and re.search(r'Thủ\s+tướng', kg) and re.search(r'(?<![\wÀ-ỹ])báo\s+cáo\s+(?:các\s+)?(?:TTg|PTTg|Thủ|Phó)', y, re.I) and not re.search(r'gửi\s+(?:các\s+)?(?:TTg|PTTg|Thủ\s+tướng)', y, re.I): ra.append(('kinh_gui', 'Thủ tướng, Phó Thủ tướng nằm ở Kính gửi trong khi yêu cầu chỉ dặn báo cáo'))
    if re.search(r'(?:Bộ\s+)?(?:' + CY._TB + r')\s+(?:Ủy\s+ban|Bộ\s|Văn\s+phòng|Ngân\s+hàng)', re.sub(r'\s-\s', ' ; ', kg or _gon(bai[:900]))): ra.append(('kinh_gui', 'hai nơi gửi dính vào nhau'))
    # 3. từng ý
    T = [do_phu._tieng(p['dau'] + ' ' + p['t']) for p in P]; nhan_vao = {}
    for i, (n, t) in enumerate(hieu):
        if n not in 'BVH': continue
        m = mo(t); w = {x for x in do_phu._tieng(m) if not x.isdigit()}
        if len(w) < 4 or not P: continue
        diem = [len(w & a) / len(w) for a in T]; tot = max(diem)
        if tot < .4: continue                                                         # thiếu hẳn ý: đã có thước riêng (do_phu.thieu)
        k = diem.index(tot); gan = [j for j, d in enumerate(diem) if d >= .6 * tot]; nhan_vao.setdefault(k, []).append(i)
        moc = _moc(m)
        if n == 'V' and moc:
            co = set().union(*(_moc(P[j]['dau'] + ' ' + P[j]['t']) for j in gan)); nhom = [j for j in range(len(P)) if P[j]['dau'] and P[j]['dau'] == P[k]['dau']]; co |= set().union(*(_moc(P[j]['t']) for j in nhom)) if nhom else set()
            mat = [x for x in moc if x not in co and not (x[0] == 't' and any(c[0] == 'n' and c[2] == x[1] for c in co))]
            if mat: ra.append(('han_sai_cho', f'mốc thời gian của ý “{_gon(t)[:90]}” không nằm cạnh việc ấy trong bài'))
        g = re.match(r'\W*((?:' + _CQ + r')\s[^:;.,]{1,70}?)\s*(?::|(?=\s(?:chủ\s+trì|phối\s+hợp|rà|hoàn|xây|báo|khẩn|chỉ\s+đạo|hướng|tổ\s+chức|triển|cùng)))', m) if n == 'V' else None
        if g and re.search(r'\s[' + HOA + r']', g[1]):
            bo = lambda s: re.sub(r'(?<![\wà-ỹ])(?:các|tỉnh|thành phố|tp|bộ trưởng|chủ tịch|thống đốc)(?:,|:)?\s+(?=\S)', '', _gon(s).lower()); ten = bo(g[1]); ca = [bo(P[j]['dau'] + ' ' + P[j]['t']) for j in gan]; co_ = [c for c in ca if ten in c]
            if not co_: ra.append(('nguoi_lam', f'việc của {_gon(g[1])} (“{_gon(t)[:80]}”) không thấy ghi {_gon(g[1])} làm'))
            elif all(q.start() > 40 and re.search(r'(?:của|theo|cho)\s+$', c[:q.start()]) for c in co_ for q in re.finditer(re.escape(ten), c)): ra.append(('nguoi_lam', f'việc của {_gon(g[1])} trong bài lại do nơi khác làm: “{co_[0][:90]}”'))
        if loai in ('Công văn', 'Công điện') and any(p['viec'] for p in P):
            if n == 'V' and not P[k]['viec'] and not any(P[j]['viec'] for j in gan) and D._CO_VIEC.search(t) and not re.match(r'\W*(?:Báo\s+cáo|Đồng\s+gửi|Gửi)\s', t) and not re.search(r'ý\s+kiến|đồng\s+ý|(?<![\wÀ-ỹ])(?:đã|vừa|đang)(?![\wÀ-ỹ])', t): ra.append(('sai_phan', f'việc giao “{_gon(t)[:90]}” nằm ở phần bối cảnh'))
            if n == 'B' and len(w) >= 7 and P[k]['viec'] and not any(not P[j]['viec'] for j in gan) and not D._CO_VIEC.search(t) and not re.search(r'trực\s+tiếp|đôn\s+đốc|đồng\s+ý|thống\s+nhất', t): ra.append(('sai_phan', f'bối cảnh “{_gon(t)[:90]}” nằm trong phần giao việc'))
    for k, L in nhan_vao.items():
        V = [i for i in L if hieu[i][0] == 'V']
        rieng = sum(bool(_moc(mo(hieu[i][1])) or re.match(r'\W*(?:B[A-ZĐ&]{1,8}|Bộ\s+[' + HOA + r']|UBND|Ủy|Sở\s|VPCP|Ban\s|NHNN|Tập|Tổng)[^.;]{0,60}?(?::|\s(?:chủ|phối|rà|xây))', hieu[i][1])) for i in V)
        if len(V) >= 3 and rieng >= 2 and not P[k]['dau']: ra.append(('don_muc', f'{len(V)} việc dồn vào một đoạn: “{P[k]["t"][:80]}”'))
    # 4. câu cụt, câu hỏng
    for p in P:
        s = re.sub(r'^(?:\d{1,2}\.|[a-zđ]\)|[-–+•])\s+', '', p['t'])
        if len(s.split()) <= 7 and _moc(s) and re.match(r'(?:Thời\s+)?[Hh]ạn|(?:Trước|Trong)\s', s): ra.append(('cau_cut', f'“{s}” đứng riêng, không rõ là hạn của việc nào'))
        if re.match(r'(?:Bộ|Ủy\s+ban|Ngân\s+hàng|Sở|Văn\s+phòng)\s[^,;:.]{3,50}?\s(?:các|những)\s+(?:cơ\s+quan|đơn\s+vị|bộ,)', s) and not re.search(r'\s(?:và|với|cùng|chỉ\s+đạo|yêu\s+cầu|đề\s+nghị|hướng\s+dẫn|đôn\s+đốc|giao|gửi|mời|của|cho|tới|đến|trong|tại|kiểm\s+tra|phân\s+công|thông\s+báo|để|hỗ\s+trợ|báo\s+cáo|ban\s+hành|triển\s+khai|tổ\s+chức|có)\s+(?:các|những)\s', s[:90]): ra.append(('cau_hong', f'câu thiếu động từ: “{s[:90]}”'))
        for c in re.split(r'(?<=[\wÀ-ỹ)])\.\s+', s):
            if re.match(r'(?:Căn\s+cứ|Xét|Thực\s+hiện|Trên\s+cơ\s+sở)\s', c) and ',' not in c and ':' not in c and not p['viec'] and len(c.split()) >= 4 and (re.match(r'(?:Căn|Xét|Trên)', c) or len(c.split()) <= 9): ra.append(('cau_cut', f'câu cụt ở phần mở đầu: “{c[:90]}”'))
    # 5. câu dẫn
    if loai in ('Công văn', 'Công điện') and sum(n == 'V' for n, _ in hieu) >= 2 and not any(p['viec'] for p in P) and not _CAU_DAN.search(' '.join(p['t'] for p in P)): ra.append(('thieu_cau_dan', 'không có câu dẫn trước các việc giao'))
    return list(dict.fromkeys(ra))
