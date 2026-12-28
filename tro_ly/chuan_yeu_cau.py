"""QĐ-83 · Chuẩn hóa ô "Yêu cầu thêm" trước khi đưa cho mô hình. Bút phê thật có câu dặn nội bộ ("Vụ NC soạn gấp… Trình PCN … ký") và chữ viết tắt; mô hình bám sát yêu cầu thì chép luôn cả hai vào văn bản.
chuan(yêu cầu, loại) → {'y': yêu cầu đã chuẩn, 'dan': câu dặn đã tách, 'ky': {'chuc', 'ten'} hoặc None, 'noi_nhan': [nơi nhận được dặn], 'chua_ro': [chữ viết tắt không chắc nghĩa]}. Tất định; chữ có hai nghĩa thì giữ nguyên và báo người soạn."""
import re
BO = {'YT': 'Y tế', 'TC': 'Tài chính', 'QP': 'Quốc phòng', 'CA': 'Công an', 'XD': 'Xây dựng', 'NG': 'Ngoại giao', 'TP': 'Tư pháp', 'NV': 'Nội vụ', 'GTVT': 'Giao thông vận tải', 'TNMT': 'Tài nguyên và Môi trường', 'TN&MT': 'Tài nguyên và Môi trường', 'KHĐT': 'Kế hoạch và Đầu tư', 'KH&ĐT': 'Kế hoạch và Đầu tư',
      'KHCN': 'Khoa học và Công nghệ', 'KH&CN': 'Khoa học và Công nghệ', 'TTTT': 'Thông tin và Truyền thông', 'TT&TT': 'Thông tin và Truyền thông', 'LĐTBXH': 'Lao động - Thương binh và Xã hội', 'LĐTB&XH': 'Lao động - Thương binh và Xã hội', 'GDĐT': 'Giáo dục và Đào tạo', 'GD&ĐT': 'Giáo dục và Đào tạo',
      'NNPTNT': 'Nông nghiệp và Phát triển nông thôn', 'NN&PTNT': 'Nông nghiệp và Phát triển nông thôn', 'NNMT': 'Nông nghiệp và Môi trường', 'NN&MT': 'Nông nghiệp và Môi trường', 'VHTTDL': 'Văn hóa, Thể thao và Du lịch', 'DTTG': 'Dân tộc và Tôn giáo', 'CT': 'Công Thương'}
_B = '|'.join(sorted(map(re.escape, BO), key=len, reverse=True)); _TB = '|'.join(sorted({re.escape(x) for x in BO.values()}, key=len, reverse=True))
_B1 = '|'.join(sorted((re.escape(x) for x in BO if x != 'CT'), key=len, reverse=True))      # "BCT" có hai nghĩa, xử lý riêng
_RO = [x for x in BO if len(x.replace('&', '')) >= 4]                                         # viết tắt dài, không lẫn với chữ khác: mở cả khi đứng một mình
_t, _s = r'(?<![\wÀ-ỹ/&-])', r'(?![\wÀ-ỹ/&]|-[A-ZĐ])'
LOAI_VB = {'QĐ': 'Quyết định', 'NQ': 'Nghị quyết', 'NĐ': 'Nghị định', 'TT': 'Thông tư', 'CT': 'Chỉ thị', 'TB': 'Thông báo', 'CĐ': 'Công điện', 'KL': 'Kết luận', 'KH': 'Kế hoạch', 'TTr': 'Tờ trình', 'CV': 'Công văn', 'VB': 'văn bản', 'BC': 'Báo cáo'}
# dùng cả trong thân bài: những chữ không bao giờ được để trong văn bản
_NANG = [(r'(?:BT-CN|BTCN)(?:\s+VPCP)?', 'Bộ trưởng, Chủ nhiệm Văn phòng Chính phủ'), (r'PCN\s+VPCP', 'Phó Chủ nhiệm Văn phòng Chính phủ'), (r'PCN', 'Phó Chủ nhiệm'), (r'PTTg(?:CP)?\s+(?:Thường\s+trực|TT)', 'Phó Thủ tướng Thường trực Chính phủ'), (r'PCT\s+TT', 'Phó Chủ tịch Thường trực'), (r'PTTg(?:CP)?', 'Phó Thủ tướng Chính phủ'), (r'TTg(?:CP)?', 'Thủ tướng Chính phủ'),
         (r'PCT\s+UBND', 'Phó Chủ tịch Ủy ban nhân dân'), (r'CT\s+UBND', 'Chủ tịch Ủy ban nhân dân'), (r'PCT', 'Phó Chủ tịch'), (r'BCĐ', 'Ban Chỉ đạo'), (r'VPCP', 'Văn phòng Chính phủ'), (r'NHNN', 'Ngân hàng Nhà nước Việt Nam'), (r'UBQLVNN', 'Ủy ban Quản lý vốn nhà nước tại doanh nghiệp'), (r'BHXH\s+VN', 'Bảo hiểm xã hội Việt Nam'), (r'BHXH', 'bảo hiểm xã hội'), (r'BHYT', 'bảo hiểm y tế'),
         (r'TP\.?\s?HCM', 'Thành phố Hồ Chí Minh'), (r'DN(?:NN)?', 'doanh nghiệp'), (r'NĐT', 'nhà đầu tư'), (r'ATTP', 'an toàn thực phẩm'), (r'PCCC', 'phòng cháy, chữa cháy'), (r'CNCH', 'cứu nạn, cứu hộ'), (r'TTHC', 'thủ tục hành chính'), (r'GPMB', 'giải phóng mặt bằng'), (r'CNTT', 'công nghệ thông tin'), (r'CSDL', 'cơ sở dữ liệu'), (r'BVMT', 'bảo vệ môi trường'),
         (r'CCCD', 'căn cước công dân'), (r'KCN', 'khu công nghiệp'), (r'KDC', 'khu dân cư'), (r'NSNN', 'ngân sách nhà nước'), (r'NSTW', 'ngân sách trung ương'), (r'NSĐP', 'ngân sách địa phương'), (r'VBQPPL', 'văn bản quy phạm pháp luật'), (r'ĐBSCL', 'Đồng bằng sông Cửu Long'), (r'GCN', 'giấy chứng nhận'), (r'QLDA', 'quản lý dự án'),
         (r'DTLCP', 'dịch tả lợn Châu Phi'), (r'LMLM', 'lở mồm long móng'), (r'VDNC', 'viêm da nổi cục'), (r'MTTQ(?:\s+VN)?', 'Mặt trận Tổ quốc Việt Nam'), (r'ĐSVN', 'Đường sắt Việt Nam'), (r'KTNN', 'Kiểm toán nhà nước'), (r'đ/c', 'đồng chí')]
_NHE = [(r'(?<=các tỉnh, )TP', 'thành phố'), (r'(?<=tỉnh, )TP', 'thành phố'), (r'TP', 'thành phố'), (r'UBND', 'Ủy ban nhân dân'), (r'HĐND', 'Hội đồng nhân dân'), (r'TW', 'Trung ương'), (r'(?<=[Cc]ông ty )CP', 'Cổ phần'), (r'(?<=[Cc]ụm )CN', 'công nghiệp'), (r'CP', 'Chính phủ'), (r'VN', 'Việt Nam'), (r'ĐH(?=\s+[A-ZĐ])', 'Đại học'), (r'QL(?=\s*\d)', 'Quốc lộ'), (r'KL(?=\s+thanh)', 'kết luận'), (r'QH(?=\s+(?:kỳ|khóa|khoá))', 'Quốc hội'), (r'UB', 'Ủy ban'), (r'NMĐHN', 'nhà máy điện hạt nhân'), (r'QH(?=\s+(?:điện|đất|chung|phân|tỉnh|vùng|sử))', 'quy hoạch'), (r'QĐ', 'quyết định'), (r'NQ(?=\s+\d)', 'Nghị quyết'), (r'NQ', 'nghị quyết'), (r'NĐ(?=\s+\d)', 'Nghị định'), (r'NĐ', 'nghị định'), (r'CVP', 'Chánh Văn phòng'), (r'GĐ', 'Giám đốc'), (r'HCC', 'hành chính công'), (r'DVC', 'dịch vụ công'), (r'(?<=Ban )QL', 'Quản lý')]
_nap = lambda L: [(re.compile(_t + a + _s), b) for a, b in L]
NANG, NHE = _nap(_NANG), _nap(_NHE)
HAI_NGHIA = {'BCT': 'Bộ Công Thương hay Bộ Chính trị', 'ĐKKD': 'điều kiện kinh doanh hay đăng ký kinh doanh'}
DUOC_GIU = set('EVN PVN VNPT VNPAY HIV GDP AI PPP VAT WHO COVAX STT MW GW FDI ODA WTO USD VND OCOP ISO QCVN TCVN COVID ICAO IAEA UNESCO APEC ASEAN EU VNA BOT BT PC QR SMS SIM LNG KWH ATM CEO ID IT PDF UAV'.split())


def _bo(t, bao=None):
    """Tên bộ và chức danh đứng trước tên bộ."""
    t = re.sub(_t + '(?:(?:' + _B + r'),\s*){2,}(?:' + _B + ')' + _s, lambda m: ('các Bộ: ' if re.search(r'(?:lãnh đạo|đại diện)\s+$', t[:m.start()]) else '') + re.sub(_B, lambda k: BO[k[0]], m[0]), t)      # danh sách bộ: "YT, GDĐT, CT, TC"
    t = re.sub(r'(?<=đại diện )CA(?=[,;.\s])', 'Bộ Công an', t); t = re.sub(_t + r'CA(?=\s+(?:TP|tỉnh|các|xã|phường|huyện|thành phố|[A-ZĐ][a-zà-ỹđ]))', 'Công an', t); t = re.sub(_t + r'(P?)CT(?=\s+(?:UB|Ủy ban|HĐ|Hội đồng))', lambda m: 'Phó Chủ tịch' if m[1] else 'Chủ tịch', t)
    t = re.sub(_t + r'BT(?=\s+(?:Bộ\s|B[A-ZĐ&]{1,9}\b|(?:' + _B + r')' + _s + '|(?:' + _TB + ')))', 'Bộ trưởng', t); t = re.sub(_t + r'TT(?=\s+(?:Bộ\s|B(?:' + _B + r')' + _s + '|(?:' + _B + ')' + _s + '))', 'Thứ trưởng', t)
    t = re.sub(r'((?:Bộ|Thứ) trưởng) (?=(?:' + _B + ')' + _s + '|(?:' + _TB + r')(?![\wÀ-ỹ]))', r'\1 Bộ ', t)
    def bct(m):
        if re.search(r'(?:ý kiến|trình|báo cáo|kết luận|KL|chỉ đạo của)\s*(?:của\s*)?$', t[max(0, m.start() - 14):m.start()]):
            if bao is not None and 'BCT' not in bao: bao.append('BCT')
            return m[0]
        return 'Bộ Công Thương'
    t = re.sub(_t + 'BCT' + _s, bct, t); t = re.sub(_t + r'B(' + _B1 + ')' + _s, lambda m: 'Bộ ' + BO[m[1]], t)
    t = re.sub(r'\b(Bộ|Sở)(\s+)(' + _B + ')' + _s, lambda m: m[1] + m[2] + BO[m[3]], t)
    return re.sub(_t + '(' + '|'.join(sorted(map(re.escape, _RO), key=len, reverse=True)) + ')' + _s, lambda m: BO[m[1]], t)


def _dkkd(t, m):
    """ĐKKD hai nghĩa: đi với cắt giảm, đơn giản hóa, thủ tục hành chính là "điều kiện kinh doanh"; đi với giấy, cơ quan, phòng, cấp là "đăng ký kinh doanh"; không rõ thì giữ nguyên và hỏi lại."""
    tr, sa = t[max(0, m.start() - 90):m.start()].split('\n')[-1].lower(), t[m.end():m.end() + 40].split('\n')[0].lower()
    if re.search(r'(?:giấy|phòng|cơ quan|cấp|hồ sơ|mã số|thủ tục|chứng nhận)\s*(?:chứng nhận\s*)?$', tr): return 'đăng ký kinh doanh'
    return 'điều kiện kinh doanh' if re.search(r'cắt|giảm|bãi bỏ|đơn giản|phân cấp|thủ tục hành chính|tthc|rào cản', tr + ' ' + sa) else m[0]


def mo_viet_tat(t, bao=None, than_bai=False):
    if not than_bai: t = re.sub(_t + '(' + '|'.join(sorted(LOAI_VB, key=len, reverse=True)) + r')\s+(?:số\s+)?(?=\d+[a-z]?\s*(?:/|-[A-ZĐ]+/))', lambda m: LOAI_VB[m[1]] + ' số ', t); t = re.sub(r'\b(văn bản|công văn|tờ trình|quyết định|nghị quyết|kế hoạch|báo cáo)\s+(?=\d+[a-z]?/(?:\d{4}/)?[A-ZĐ])', r'\1 số ', t, flags=re.I)
    t = _bo(t, bao)
    for rx, moi in NANG + ([] if than_bai else NHE): t = rx.sub(moi, t)
    t = re.sub(r'(Thủ tướng Chính phủ)\s+Chính phủ', r'\1', t)
    t = re.sub(_t + 'ĐKKD' + _s, lambda m: _dkkd(t, m), t)
    if than_bai: return t
    t = re.sub(r'\bLuật (bảo|căn)\b', lambda m: 'Luật ' + m[1].capitalize(), t)
    return re.sub(r'(?m)^(\s*[-–+•*]\s*)([a-zà-ỹđ])', lambda m: m[1] + m[2].upper(), t)


DAN = re.compile(r'^(?!\s*[-–+•*])(?=.*\b(?:soạn|dự\s+thảo|hoàn\s+thiện|tham\s+mưu)\b).*$|^(?!\s*[-–+•*])\s*(?:Đề\s+nghị\s+)?(?:trình|để)\s+.{2,70}\bký\b.*$', re.I | re.M)
_CHUC = r'(PTTg\s+Thường\s+trực|PTTg|TTg|PCN|BT-CN|BTCN|PCT\s+Thường\s+trực|PCT|CT|TT|BT|PGĐ|GĐ|Chủ tịch|Phó Chủ tịch|Thủ tướng|Phó Thủ tướng|Phó Chủ nhiệm|Giám đốc|Phó Giám đốc|đ/c)'
KY = re.compile(r'(?:[Tt]rình|[Đđ]ể|\.|;|^)\s*' + _CHUC + r'(?:\s+((?:[A-ZĐÀÁẢÃẠĂẰẮẲẴẶÂẦẤẨẪẬÈÉẺẼẸÊỀẾỂỄỆÌÍỈĨỊÒÓỎÕỌÔỒỐỔỖỘƠỜỚỞỠỢÙÚỦŨỤƯỪỨỬỮỰỲÝỶỸỴ][a-zà-ỹđ]+\s*){2,5}))?\s*ký', re.M)
TU_NHAC = re.compile(r'\s*\(([^()\n]*(?:số đọc từ|đọc từ bản chụp|đối chiếu lại|kiểm tra lại|xem lại|chưa chắc|cần xác minh|hỏi lại|kèm bản chụp|kèm bản sao|xem kèm|có kèm)[^()\n]*)\)')
def chuan(y, loai=''):
    y = (y or '').strip(); dan, ky, bao, con = [], None, [], []
    for i, d in enumerate(y.split('\n')):
        if (i == 0 or dan and len(con) == 0) and DAN.match(d): dan.append(d.strip())
        else: con.append(d)
    for d in dan:
        m = KY.search(d)
        if m: ky = {'chuc': re.sub(r'\s+', ' ', m[1]), 'ten': (m[2] or '').strip()}
    ra = '\n'.join(con).strip()
    if dan and loai in ('Công văn', 'Công điện'):                       # nơi gửi trong câu dặn là nội dung thật của "Kính gửi"
        m = re.search(r'(?:gửi|tới)\s+((?:(?!\.\s|\bvề\s+(?!việc)|\btrình\b|$).)+)', ' '.join(dan), re.I)
        if m and len(m[1]) > 3: ra = '- Kính gửi: ' + m[1].strip(' .;,') + '.\n' + ra
    def rieng(m):                                                                  # "Người ký: …", "… phụ trách: …" là dặn nội bộ
        nonlocal ky
        g = re.match(r'người\s+ký:\s*(?:đ/c|đồng\s+chí)?\s*((?:[A-ZĐÀÁẢÃẠĂẰẮẲẴẶÂẦẤẨẪẬÈÉẺẼẸÊỀẾỂỄỆÌÍỈĨỊÒÓỎÕỌÔỒỐỔỖỘƠỜỚỞỠỢÙÚỦŨỤƯỪỨỬỮỰỲÝỶỸỴ][a-zà-ỹđ]+\s*){2,5})(?:,\s*(.+?))?\.?$', m[1], re.I)
        if g and not (ky and ky['ten']): ky = {'chuc': (ky or {}).get('chuc') or '', 'ten': g[1].strip()}
        dan.append(m[1].strip()); return ''
    kiem_lai = []                                                                  # "(số đọc từ bản chụp, đối chiếu …)": lời tự nhắc, không phải nội dung
    ra = TU_NHAC.sub(lambda m: kiem_lai.append(m[1].strip()) or '', ra)
    ra = re.sub(r'(?im)^\s*[-–+•*]\s*((?:người\s+ký|(?:PCN|PCT|PGĐ|phó\s+\S+(?:\s+\S+)?)\s+phụ\s+trách)\s*:[^\n]*)\n?', rieng, ra)
    ra, nn = tach_noi_nhan(doi_nhan(mo_viet_tat(ra, bao)))
    for w in re.findall(_t + r'([A-ZĐ]{2,}[A-ZĐ&]*)' + _s, ra):
        if w not in DUOC_GIU and w not in bao and not re.fullmatch(r'[IVXLC]+', w) and not re.search(r'[A-ZĐ]{2,}\s+' + re.escape(w) + r'|' + re.escape(w) + r'\s+[A-ZĐ]{3,}', ra): bao.append(w)
    return {'y': ra, 'dan': ' '.join(dan), 'ky': ky, 'noi_nhan': nn, 'kiem_lai': kiem_lai, 'chua_ro': bao}


# ---------- nhãn ghi chú → câu; dặn về nơi nhận → đúng phần Nơi nhận
_NHAN = [(r'Văn bản đến:\s*(?=(?:văn bản|công văn|tờ trình|báo cáo)\b)', 'Xét '), (r'Văn bản đến:\s*', 'Xét '), (r'Tờ trình số', 'Theo đề nghị tại Tờ trình số'), (r'Nguồn:\s*', 'Theo '), (r'(?:Bối cảnh|Nội dung|Ý chung|Kết quả|Tình hình):\s*', ''), (r'(?:Nội dung bài|Bài viết|Bài báo):\s*', 'Bài báo nêu: '), (r'(?:Việc cần làm|Cần làm|Đề nghị|Yêu cầu(?: chung)?):\s*', 'Yêu cầu '),
         (r'Căn cứ(?: chung| của Bộ)?:\s*', 'Căn cứ '), (r'Hạn báo cáo ([^:]{2,50}?)(?:\s+kết quả)?:\s*(?:trước\s+)?(?:ngày\s+)?(?=\d)', r'Báo cáo \1 kết quả thực hiện trước ngày '), (r'Hạn(?: chót| hoàn thành)?:\s*(?:trước\s+)?(?:ngày\s+)?(?=\d)', 'Hoàn thành trước ngày ')]
_NHAN = [(re.compile(r'(?m)^(\s*[-–+•*]\s*)' + a, re.I), b) for a, b in _NHAN]
def doi_nhan(t):
    t = re.sub(r'(?m)^(\s*[-–+•*]\s*)Văn bản đến:\s*([^,;\n]{3,80}?),\s*((?:văn bản|công văn|tờ trình)\s+số\s+\S+(?:\s+ngày\s+[\d/]+)?)', r'\1Xét \3 của \2', t)
    t = re.sub(r'(?m)^(\s*[-–+•*]\s*)Văn bản đến:\s*([^,;\n]{3,60}?)\s+(báo cáo|đề nghị|kiến nghị)\s+tại\s+(?=(?:văn bản|công văn|tờ trình))', r'\1Xét \3 của \2 tại ', t)
    for rx, b in _NHAN: t = rx.sub(lambda m, b=b, rx=rx: m[1] + (b.replace(r'\1', m[2]) if r'\1' in b else b), t)
    t = re.sub(r'(?m)^(\s*[-–+•*]\s*Thi hành):\s*([^\n]+?)\.?$', lambda m: m[1].replace('Thi hành', '') + m[2] + ' chịu trách nhiệm thi hành.', t)
    t = re.sub(r'(?m)^(\s*[-–+•*]\s*(?:Xét |Theo |Căn cứ |Yêu cầu ))([A-ZĐÀÁẢÃẠĂẰẮẲẴẶÂẦẤẨẪẬÈÉẺẼẸÊỀẾỂỄỆÌÍỈĨỊÒÓỎÕỌÔỒỐỔỖỘƠỜỚỞỠỢÙÚỦŨỤƯỪỨỬỮỰỲÝỶỸỴ])(?=[a-zà-ỹđ]+\s)', lambda m: m[1] + (m[2].lower() if re.match(r'(?:Rà|Làm|Khẩn|Đề|Bảo|Vừa|Tăng|Bài|Ý|Tổ chức|Chỉ đạo|Xử|Kiểm|Phối|Tập trung|Tinh|Thực|Các|Hồ sơ)\s', t[m.start(2):]) else m[2]), t)
    return re.sub(r'(?m)^(\s*[-–+•*]\s*)([a-zà-ỹđ])', lambda m: m[1] + m[2].upper(), t)


_NN = re.compile(r'^\s*[-–+•*]\s*(?=(?:Báo cáo (?:Thủ tướng|Phó Thủ tướng|Chủ tịch|Bộ trưởng)|Đồng gửi|Gửi (?!kèm)))(?!.*(?:\d{1,2}/\d|trước|kết quả|:))(.+)$', re.I)
def tach_noi_nhan(t):
    """Dòng chỉ dặn gửi ai ("Báo cáo TTg, PTTg …; đồng gửi Vụ …") không phải việc phải làm: đưa về phần Nơi nhận."""
    con, nn = [], []
    for d in t.split('\n'):
        m = _NN.match(d)
        if not m: con.append(d); continue
        for c in re.split(r';\s*', m[1].strip(' .')):
            c = c.strip(); bc = re.match(r'báo cáo\s+(.+)', c, re.I); g = re.match(r'(?:đồng\s+)?gửi\s+(?:thêm\s+)?(.+)', c, re.I)
            if bc: nn.append(bc[1].strip() + ' (để b/c)')
            elif g and not re.match(r'một số', g[1].strip()): nn.append(g[1].strip()[:1].upper() + g[1].strip()[1:])
    return '\n'.join(con), nn


def them_noi_nhan(bai, nn):
    """Thêm các nơi nhận người soạn dặn vào sau dòng đầu của mục Nơi nhận, nếu bài chưa có. Trả (bài, [dòng đã thêm])."""
    v = list(re.finditer(r'^\s*N[ơo]i\s+nh[ậa]n\s*:[^\n]*\n+', bai, re.M))
    if not v or not nn: return bai, []
    kg = re.search(r'(?ms)^\s*Kính\s+gửi\s*:(.*?)\n\s*\n', bai[:v[-1].start()])
    a = v[-1].end(); duoi = bai[a:]; them = []; chu = lambda x: set(re.findall(r'[a-zà-ỹđ]+', re.sub(r'\(.*?\)', '', mo_viet_tat(x)).lower())) - {'và', 'các', 'chính', 'phủ', 'bộ', 'vụ', 'ban'}
    dong = [d for d in duoi.split('\n') if d.strip().startswith('-')]
    for x in nn:
        w = chu(x)
        if w and any(len(w & chu(d)) >= 0.8 * len(w) for d in dong): continue
        if w and kg and w <= chu(kg[1]) and '(để b/c)' not in x and re.match(r'\s*-\s*Như\s+trên', duoi): continue        # đã là nơi nhận chính: "Như trên" đủ rồi
        if '(để b/c)' in x:                                                     # đã có dòng gửi Thủ tướng, Phó Thủ tướng thì thay dòng đó cho đúng tên
            i = next((k for k, d in enumerate(dong) if re.search(r'\b(?:Thủ tướng|TTg)', d)), None)
            if i is not None and duoi.count(dong[i]) == 1: duoi = duoi.replace(dong[i], f'- {x};', 1); them.append(x); dong[i] = f'- {x};'; continue
        them.append(x); m = re.match(r'(?:\s*-\s*Như (?:trên|Điều)[^\n]*\n+)?', duoi); duoi = duoi[:m.end()] + f'- {x};\n' + duoi[m.end():]
    return bai[:a] + duoi, them


# ---------- khối ký
_KT = {'THỦ TƯỚNG': 'PHÓ THỦ TƯỚNG', 'BỘ TRƯỞNG, CHỦ NHIỆM': 'PHÓ CHỦ NHIỆM', 'CHỦ TỊCH': 'PHÓ CHỦ TỊCH', 'BỘ TRƯỞNG': 'THỨ TRƯỞNG', 'GIÁM ĐỐC': 'PHÓ GIÁM ĐỐC', 'CỤC TRƯỞNG': 'PHÓ CỤC TRƯỞNG'}
_THEO = {'TTg': 'THỦ TƯỚNG', 'PTTg': 'KT. THỦ TƯỚNG\nPHÓ THỦ TƯỚNG', 'PTTg Thường trực': 'KT. THỦ TƯỚNG\nPHÓ THỦ TƯỚNG THƯỜNG TRỰC', 'PCN': 'KT. BỘ TRƯỞNG, CHỦ NHIỆM\nPHÓ CHỦ NHIỆM', 'BTCN': 'BỘ TRƯỞNG, CHỦ NHIỆM', 'BT-CN': 'BỘ TRƯỞNG, CHỦ NHIỆM', 'PCT': 'KT. CHỦ TỊCH\nPHÓ CHỦ TỊCH', 'PCT Thường trực': 'KT. CHỦ TỊCH\nPHÓ CHỦ TỊCH THƯỜNG TRỰC', 'CT': 'CHỦ TỊCH'}
_CHU_KY = re.compile(r'(?:^[ \t]*(?:TM\.|TL\.|TUQ\.|Q\.)[^\n]*\n)?(?:^[ \t]*KT\.[^\n]*\n)?(?:^[ \t]*(?:PHÓ\s+|THỨ\s+)?(?:THỦ TƯỚNG|CHỦ TỊCH|CHỦ NHIỆM|BỘ TRƯỞNG|TRƯỞNG|GIÁM ĐỐC|CỤC TRƯỞNG|CHÁNH VĂN PHÒNG)[^\n]*\n)?\s*^[ \t]*\[Họ và tên\][ \t]*$', re.M)
def khoi_ky(bai, ky=None):
    """Chỉ sửa khối ký đứng riêng dòng ở cuối bài: đúng người, đúng chức danh nếu câu dặn có; không có thì chỉ sửa cặp chức danh vô lý ("KT. THỦ TƯỚNG" rồi "PHÓ CHỦ NHIỆM"). Trả (bài, đã sửa gì)."""
    v = list(re.finditer(r'^\s*N[ơo]i\s+nh[ậa]n\s*:', bai, re.M))
    if not v: return bai, ''
    a = v[-1].end(); M = [m for m in _CHU_KY.finditer(bai, a)]
    if not M: return bai, ''
    m = M[-1]; cu = m[0]; d = [x.strip() for x in cu.split('\n') if x.strip()]
    if ky and _THEO.get(ky['chuc']) and any(re.match(r'(?:KT\.|TM\.|PHÓ|THỨ|THỦ|CHỦ|BỘ|TRƯỞNG|GIÁM)', x) for x in d[:-1]):
        tm = [x for x in d[:-1] if x.startswith('TM.')]; moi = '\n'.join(tm + [_THEO[ky['chuc']], '', ky['ten'] or '[Họ và tên]'])
    elif ky and ky['ten']: moi = '\n'.join(d[:-1] + ([''] if d[:-1] else []) + [ky['ten']])
    else:
        moi = None
        for i, x in enumerate(d[:-1]):
            g = _KT.get(re.sub(r'^KT\.\s*', '', x)) if x.startswith('KT.') else None
            if g and i + 1 < len(d) - 1 and not d[i + 1].startswith(g): moi = '\n'.join(d[:i + 1] + [g] + d[i + 2:-1] + ['', d[-1]])
            elif g and i + 1 == len(d) - 1: moi = '\n'.join(d[:i + 1] + [g, '', d[-1]])
        if moi is None: return bai, ''
    dau = re.match(r'\s*', cu)[0]; ra = bai[:m.start()] + dau + moi + bai[m.end():]
    return (ra, ' / '.join(x for x in moi.split('\n') if x)) if ra != bai else (bai, '')
