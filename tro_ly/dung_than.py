"""QĐ-90 · Dựng thân bài thẳng từ các câu đã viết lại và đã soát (viet_lai.py), không để mô hình viết lại lần nữa. Mô hình chỉ góp khung: phần đầu, Nơi nhận, khối ký.
Vì sao: lời giao đã được viết thành câu đúng, nhưng khi soạn lại mô hình vẫn đảo việc sang cơ quan khác, thêm câu không ai giao. Chỉ dùng cho công văn, thông báo, công điện có yêu cầu từ ba ý; quyết định vẫn để mô hình soạn.
dung(bài nháp, loại, cơ quan, trích yếu, yêu cầu đã viết lại, câu dặn) → bài mới, hoặc '' nếu không dựng được. Tất định."""
import re
import do_phu
HOA = 'A-ZĐÀÁẢÃẠĂẰẮẲẴẶÂẦẤẨẪẬÈÉẺẼẸÊỀẾỂỄỆÌÍỈĨỊÒÓỎÕỌÔỒỐỔỖỘƠỜỚỞỠỢÙÚỦŨỤƯỪỨỬỮỰỲÝỶỸỴ'
NN = re.compile(r'(?m)^[ \t]*N[ơo]i\s+nh[ậa]n\s*:')
_TEN = r'(?:[' + HOA + r'][a-zà-ỹđ]+\s+){1,3}[' + HOA + r'][a-zà-ỹđ]+'
AI = re.compile(r'((?:Phó\s+)?Thủ\s+tướng(?:\s+Chính\s+phủ)?(?:\s+Thường\s+trực)?(?:\s+Chính\s+phủ)?)(?:\s+(' + _TEN + r'))?')
_gon = lambda t: re.sub(r'\s+', ' ', t).strip()
_hoa = lambda t: t[:1].upper() + t[1:]
_cau = lambda t: _hoa(t).rstrip(' .;,:') + ('' if t.rstrip(' .;,:').endswith('…') else '.')
_CQ = r'(?:Bộ(?:\s+trưởng)?|Các\s+[Bb]ộ|Các\s+cơ\s+quan|Các\s+địa\s+phương|Các\s+tỉnh|Chủ\s+tịch|Ủy\s+ban|Sở|Ngân\s+hàng|Thống\s+đốc|Văn\s+phòng|Thanh\s+tra|Tập\s+đoàn|Tổng\s+công\s+ty|Tổng\s+cục|Cục|Cơ\s+quan|Hai\s+[Bb]ộ|Bốn\s+Bộ|Tám\s+bộ|Công\s+an|Ban\s+Chỉ\s+đạo|Báo\s+chí|Hiệp\s+hội|Địa\s+phương|Tỉnh|Thành\s+phố|Kiểm\s+toán|Bảo\s+hiểm|Đài|Thành\s+viên|Người\s+đứng\s+đầu)'
_DONG = r'(?:Giao|Yêu\s+cầu|Đề\s+nghị|Quán\s+triệt|Làm\s+tốt|Rà\s+soát|Tăng\s+cường|Phân\s+loại|Coi|Trước\s+hết|Kiểm\s+tra|Chủ\s+trì|Phối\s+hợp|Tổ\s+chức|Huy\s+động|Khẩn\s+trương|Tiếp\s+tục|Dứt\s+điểm|Hoàn\s+thành|Xây\s+dựng|Đối\s+với|Đồng\s+ý|Không\s+để|Tập\s+trung|Tuyên\s+truyền|Áp\s+dụng|Theo\s+dõi|Phân\s+định|Công\s+khai|Đẩy\s+mạnh|Bảo\s+đảm|Thực\s+hiện|Sửa\s+chữa|Trường\s+hợp)'
_HOP = re.compile(r'(?:Họp(?!\s+báo)|Cuộc\s+họp|Buổi\s+(?:họp|làm\s+việc)|Hội\s+nghị(?:\s+giao\s+ban[^,;.]{0,60})?\s+(?:ngày|diễn\s+ra)|Chủ\s+trì\s*:|Dự(?:\s+họp)?\s*:|Thành\s+phần|(?:Phó\s+)?Thủ\s+tướng[^.;]{0,120}\schủ\s+trì\s+(?:tại|cuộc|buổi|hội))', re.I)
def la_viec(c):
    """Câu giao việc (khác với câu nêu sự việc, bối cảnh)."""
    d = ' '.join(c.split()[:14])
    if not re.search(r'(?<![\wÀ-ỹ])(?:đã|vừa|đang|chưa)(?![\wÀ-ỹ])', d) and (re.match(r'(?:Đến|Chậm\s+nhất|Trước|Trong)\s[^;.]{0,60}?\d[^;.]*?\s(?:xong|hoàn\s+thành|phải|bảo\s+đảm|đảm\s+bảo)\s', c) or re.match(r'(?:Ban\s+cán\s+sự|Đảng\s+ủy|Ban\s|Viện\s|Trường\s|Trung\s+tâm|Liên\s+đoàn|Mặt\s+trận|Chi\s+cục|Phòng\s|Kho\s+bạc|Thuế\s|Chủ\s+đầu\s+tư|Nhà\s+thầu)[^:;.]{0,60}:\s+\S', c) or re.match(r'Ban\s+cán\s+sự\s+[Đđ]ảng\s[^:;.]{2,60}?\s(?:xin|trình|báo\s+cáo|hoàn\s+thiện|xây\s+dựng|chỉ\s+đạo|khẩn\s+trương|rà)\s', c)): return True      # "Đến 15/12/2021 … xong 2 mũi", "Ban cán sự Đảng Bộ Y tế: …"
    if re.match(r'(?:\S+\s+){1,7}(?:là\s+(?:địa\s+phương|tỉnh|một|nơi)|có\s+vị\s+trí|còn\s+gặp|đạt\s+(?:được|kết))', c): return False
    if re.search(r'(?<![\wÀ-ỹ])(?:đã|vừa|đang|còn\s+yếu|đứng\s+trước)(?![\wÀ-ỹ])', d) and not re.match(r'(?:Giao|Yêu\s+cầu|Đối\s+với|Trường\s+hợp)', c): return False
    if re.match(r'[' + HOA + r'][\wÀ-ỹ]*(?:\s+[' + HOA + r'][\wÀ-ỹ]*){0,3}\s*(?::|,?\s(?:tiếp\s+thu|hoàn\s+thiện|rà|chủ\s+trì|phối\s+hợp|hướng\s+dẫn|triển\s+khai|thực\s+hiện|chỉ\s+đạo|tổ\s+chức|kiểm\s+tra|nghiên\s+cứu|khẩn\s+trương|xử\s+lý|chịu\s+trách\s+nhiệm)(?![\wÀ-ỹ]))', c) and not re.match(r'(?:Nền|Bối\s+cảnh|Lý\s+do|Tình\s+hình|Nguồn|Sự\s+việc|Vướng|Đánh\s+giá|Mục\s+tiêu)\s*:', c) and len(c.split()[0]) > 1 and re.match(r'[' + HOA + r']\S*\s+[' + HOA + r'A-Z]|[A-ZĐ]{2,6}(?![\wÀ-ỹ])', c): return True      # "Đà Nẵng tiếp thu …", "EVN: …"
    return bool(re.match('(?:' + _CQ + r'|' + _DONG + r')(?![\wÀ-ỹ])', c)) and not re.match(r'(?:Bộ|Ủy\s+ban|Công\s+ty)[^,;.]{0,70}\s(?:có\s+(?:văn\s+bản|công\s+văn|báo\s+cáo|tờ\s+trình)|đề\s+nghị\s+tại|(?:xin|đề\s+nghị|kiến\s+nghị|hỏi|trình)\s[^.;]{0,160}?(?:Tờ\s+trình|Công\s+văn|[Vv]ăn\s+bản|Báo\s+cáo)\s+số\s|báo\s+cáo\.?$)', c, re.I)
_CAP = [(re.compile(r'^\s*○\s+'), 4), (re.compile(r'^\s*\d{1,2}[.)]\s+'), 0), (re.compile(r'^\s*[a-zđ][.)]\s+'), 1), (re.compile(r'^\s*[-–*•▪●]?\s*\((?:i{1,3}|iv|vi{0,3}|ix|x|\d{1,2}|[a-hđ])\)\s+'), 3), (re.compile(r'^\s*[-–*•▪●]\s*'), 1), (re.compile(r'^\s*\+\s*'), 2)]
def doc(y):
    """Yêu cầu → [{'t': câu, 'con': [câu con]}]: dòng kết thúc bằng hai chấm nhận các dòng thấp hơn làm con."""
    N = []; cap0 = None
    for d in y.split('\n'):
        if not d.strip(): continue
        c, t = 0, d
        for rx, k in _CAP:
            m = rx.match(d)
            if m: c, t = k, d[m.end():]; break
        t = _gon(t); t = re.sub(r'\s*(?:→|=>|->)\s*(?=(?:vẫn|phải|nên|cần)\s)', ', do đó ', t); t = re.sub(r'\s*(?:→|=>|->)\s*', ', ', t)      # mũi tên trong ghi chú
        t = re.sub(r'^((?:Phiên|Cuộc|Buổi|Lễ)\s+[^:,;.]{2,60}|Hội\s+(?:nghị|thảo))\s*:\s+((?:dự\s+kiến\s+)?(?:từ\s+)?ngày\s+\d)', r'\1 tổ chức \2', t)      # "Phiên họp: ngày 26/8/2026."
        if c == 3 and N and not N[-1]['mo'] and not N[-1]['con'] and N[-1]['cap'] < 3 and re.match(r'\s*[-–*•▪●]?\s*\((?:i|1|a)\)', d): N[-1]['mo'] = True; N[-1]['t'] = N[-1]['t'].rstrip(' .;') + ':'      # "… viết rõ hơn." rồi "(i) …"
        if c == 4 and N and N[-1]['con']: N[-1]['con'][-1] += '\x01' + t; continue      # QĐ-101: cấp ba
        if N and N[-1]['mo'] and c > N[-1]['cap']: N[-1]['con'].append(t); continue
        N.append({'t': t, 'cap': c, 'con': [], 'mo': t.endswith(':')})
    # cả yêu cầu gạch đầu dòng cùng cấp: đề mục "- KL 2, giao Bộ A:" nhận các dòng "+"
    return N
def _loi_ghi(t):
    """Lời ghi chú còn sót ở dòng giữ nguyên gốc: "Chung – khen Bộ X", "bớt được thiệt hại", "Khen: …" → lời văn bản."""
    t = re.sub(r'^(?:Nhận\s+xét\s+)?[Cc]hung\s*[–:>-]\s*(?=\S)', '', t); t = re.sub(r'^[Kk]hen\s*:\s*(?=\S)', 'Ghi nhận kết quả đạt được: ', t); t = re.sub(r'^[Kk]hen\s+(?!thưởng|ngợi)(?=\S)', 'Biểu dương ', t)
    t = re.sub(r'^(Các\s+)?[ỦUủu]y\s+viên\s+là\s+đại\s+diện\s*:\s+', lambda m: (m[1] or '') + ('ủy' if m[1] else 'Ủy') + ' viên là đại diện của ', t); t = re.sub(r'^Thêm\s+(?=(?:hai|ba|bốn|\d+)\s+(?:chuyên\s+viên|đại\s+diện|thành\s+viên|người))', '', t); t = re.sub(r'^Làm\s+trước\s*[>:–-]\s*', 'Trước hết, ', t); t = re.sub(r'^Làm\s+sau\s*[>:–-]\s*', 'Tiếp theo, ', t)
    t = re.sub(r'(?<![\wÀ-ỹ])các\s+nơi\s+(?=liên\s+quan)', 'các cơ quan ', t); t = re.sub(r'(?<=[,;] )làm\s+cùng\s+(?=(?:các\s+)?(?:Bộ|Sở|Ủy\s+ban|cơ\s+quan))', 'phối hợp với ', t)
    t = re.sub(r'và\s+các\s+nơi(?=\s+(?:đã|đang)\s)', 'và các địa phương', t); t = re.sub(r'(?<![\wÀ-ỹ])bớt\s+được(?=\s+thiệt\s+hại)', 'giảm được', t); return _hoa(t)
_KEM_Y = re.compile(r'(?:Cơ\s+quan\s+(?:chủ\s+trì|phối\s+hợp|thực\s+hiện)|Đơn\s+vị\s+(?:chủ\s+trì|phối\s+hợp|thực\s+hiện)|Thời\s+hạn(?:\s+hoàn\s+thành)?)\s*:\s*\S[^\n]{1,160}$')
_SO_CHU = {'hai': 2, 'ba': 3, 'bốn': 4, 'năm': 5, 'sáu': 6, 'bảy': 7, 'tám': 8, 'chín': 9, 'mười': 10}
def gom_y(V):
    """QĐ-100: "Cơ quan chủ trì: Bộ X." đứng riêng thành một mục thì nhập vào mục ngay trước; mục báo trước "5 kiến nghị sau" mà ngay sau có đúng 5 mục thì các mục ấy là ý con."""
    R = []
    for n in V:
        if R and not n['con'] and _KEM_Y.match(n['t']) and not R[-1]['con'] and not R[-1]['t'].rstrip().endswith(':') and not _KEM_Y.match(R[-1]['t']): R[-1] = dict(R[-1], t=R[-1]['t'].rstrip(' .;') + '. ' + n['t'])
        else: R.append(n)
    for k, n in enumerate(R):
        m = not n['con'] and re.search(r'(?<![\wÀ-ỹ])(\d{1,2}|' + '|'.join(_SO_CHU) + r')\s+(?:kiến\s+nghị|việc|nội\s+dung|nhiệm\s+vụ|vấn\s+đề|yêu\s+cầu|đề\s+nghị)\s+(?:như\s+)?(?:sau|dưới\s+đây)(?:\s+đây)?\s*[.:]?\s*$', n['t'], re.I)
        so = m and (_SO_CHU.get(m[1].lower()) or int(m[1] if m[1].isdigit() else 0))
        if so and so >= 2 and len(R) - k - 1 == so and not any(x['con'] for x in R[k + 1:]): return R[:k] + [dict(n, t=n['t'].rstrip(' .:') + ':', con=[x['t'] for x in R[k + 1:]])]
    return R


def _cau_cut(c):
    """Câu bối cảnh chưa có vế chính ("Về thông tin báo X nêu …", "Để điều phối đủ vật liệu …"): phải nối vào câu dẫn."""
    return bool(re.match(r'(?:Về|Để|Nhằm)\s', c)) and len(c) < 420 and not c.rstrip().endswith(':') and not re.search(r',\s+[^,;]{3,110}?\s(?:đã|có|sẽ|đang|cần|phải|yêu\s+cầu|giao|đề\s+nghị|thông\s+báo|báo\s+cáo|ban\s+hành|chỉ\s+đạo|gửi|nhận|cho\s+biết|phản\s+ánh)\s', c)


def _bo_nhan(t): t = re.sub(r'^[a-zđA-ZĐ]\)\s+(?=\S)', '', _loi_ghi(t)); return _hoa(re.sub(r'^(?:(?:Phó\s+)?Thủ\s+tướng\s+nói\s+(?:trước\s+hết\s+|thêm\s+)?(?:là|rằng)|(?:[Rr]ồi|[Xx]ong|[Cc]òn\s+lại)(?=\s+(?:thì\s+)?(?:giao|yêu\s+cầu|đề\s+nghị|dặn)))\s*,?\s+|^(?:(?:Kết\s+luận|KL|Kiến\s+nghị|Việc|Mục|Ý)\s+|K[NL])\d{1,2}(?!-[A-ZĐ]{2,}/)\s*[,:.–-]\s*|^Việc\s+(?:mới|chính|cần\s+làm|giao)\s*[:–-]\s*|^(?:Các\s+việc\s+cần\s+giao|Phân\s+việc|Yêu\s+cầu|Dặn|Biện\s+pháp)\s*:\s*$', '', t))
_TINH = set("""An Giang|Bà Rịa - Vũng Tàu|Bạc Liêu|Bắc Giang|Bắc Kạn|Bắc Ninh|Bến Tre|Bình Dương|Bình Định|Bình Phước|Bình Thuận|Cà Mau|Cao Bằng|Cần Thơ|Đà Nẵng|Đắk Lắk|Đắk Nông|Điện Biên|Đồng Nai|Đồng Tháp|Gia Lai|Hà Giang|Hà Nam|Hà Nội|Hà Tĩnh|Hải Dương|Hải Phòng|Hậu Giang|Hòa Bình|Hồ Chí Minh|Huế|Hưng Yên|Khánh Hòa|Kiên Giang|Kon Tum|Lai Châu|Lạng Sơn|Lào Cai|Lâm Đồng|Long An|Nam Định|Nghệ An|Ninh Bình|Ninh Thuận|Phú Thọ|Phú Yên|Quảng Bình|Quảng Nam|Quảng Ngãi|Quảng Ninh|Quảng Trị|Sóc Trăng|Sơn La|Tây Ninh|Thái Bình|Thái Nguyên|Thanh Hóa|Thừa Thiên Huế|Tiền Giang|Trà Vinh|Tuyên Quang|Vĩnh Long|Vĩnh Phúc|Yên Bái""".split('|'))
def _ten_rieng(bai, trich_yeu, dan):
    """ "Tỉnh", "Ủy ban nhân dân tỉnh" đứng một mình → tên tỉnh, khi văn bản chỉ nói tới một tỉnh."""
    T = '|'.join(sorted(map(re.escape, _TINH), key=len, reverse=True))                 # chỉ nhận tên tỉnh thật: "Chủ tịch Ủy ban nhân dân tỉnh Trần Tiến Dũng" là tên người
    S = set(re.findall(r'(?:Ủy ban nhân dân|UBND|Chủ tịch Ủy ban nhân dân)\s+(tỉnh|thành phố)\s+(' + T + r')(?![\wÀ-ỹ])', bai + ' ' + dan)) or set(re.findall(r'(tỉnh|thành phố)\s+(' + T + r')(?![\wÀ-ỹ])', trich_yeu + ' ' + dan)); return next(iter(S)) if len(S) == 1 else None
_MUC_GUI = r'(?:Tổng\s+Bí\s+thư|Tổng\s+Thanh\s+tra|Trưởng\s+[Bb]an|(?:Phó\s+)?Thủ\s+tướng|Bộ\s+trưởng|Thứ\s+trưởng|Thủ\s+trưởng|Chủ\s+tịch|Chủ\s+nhiệm|Tổng\s+[Gg]iám\s+đốc|Thống\s+đốc|Giám\s+đốc|Ủy\s+ban|[Cc]ác\s|Ban\s|Ngân\s+hàng|Văn\s+phòng|Tập\s+đoàn|Tổng\s+công\s+ty|Công\s+ty|Hiệp\s+hội|Sở|Bộ\s|Cục|Viện|Thanh\s+tra|Kiểm\s+toán|Đài|Công\s+an|Bí\s+thư|Tòa\s+án|cơ\s+quan\s+thuộc|VTV|VOV|TTXVN|Viettel|VNPT|EVN|PVN|TKV|VCCI)'
_TPTW = {'Hà Nội', 'Hồ Chí Minh', 'Hải Phòng', 'Đà Nẵng', 'Cần Thơ', 'Huế'}
def _du_tinh(x, y):
    """“Ủy ban nhân dân Khánh Hòa” → “Ủy ban nhân dân tỉnh Khánh Hòa”; “Ủy ban nhân dân Nghệ An, Hà Tĩnh, Đà Nẵng” → “Ủy ban nhân dân các tỉnh, thành phố: Nghệ An, …”."""
    g = re.match(r'((?:Chủ\s+tịch\s+)?Ủy\s+ban\s+nhân\s+dân)\s+(?!tỉnh|thành|các|cấp|huyện|xã|phường|quận)(.+)$', x)
    if not g: return x
    T = [t.strip() for t in re.split(r'\s*,\s*|\s+và\s+', g[2])]
    if not T or not all(t in _TINH for t in T): return x
    tp = lambda t: t in _TPTW or bool(re.search(r'(?:[Tt]hành\s+phố|TP\.?)\s+' + re.escape(t), y))
    if len(T) == 1: return f"{g[1]} {'thành phố' if tp(T[0]) else 'tỉnh'} {T[0]}"
    a, b = any(not tp(t) for t in T), any(tp(t) for t in T); return f"{g[1]} các {'tỉnh, thành phố' if a and b else 'tỉnh' if a else 'thành phố'}: " + ', '.join(T)


def _ten_bo():
    import chuan_yeu_cau as CY; return set(CY.BO.values())
def noi_gui(y):
    """Dòng "Kính gửi: …" trong yêu cầu → từng nơi gửi một dòng. Nơi gửi là việc của người giao, không để mô hình tự chọn."""
    m = re.search(r'(?m)^\s*-?\s*Kính gửi:\s*(.+?)\.?\s*$', y)
    if not m: return []
    P = [p.strip(' ;,') for p in re.split(r'(?:\s*[;,]|\s+và)\s+(?=' + _MUC_GUI + r')', m[1]) if p.strip(' ;,')]; ra = []
    for p in P:
        bo = re.fullmatch(r'Bộ\s+(?!trưởng)(.+)', p); tr = ra[-1] if ra else ''
        if tr and re.match(r'Công\s+an(?!\s+(?:tỉnh|thành|các|[' + HOA + r']))', p) and re.match(r'(?:Bộ\s+trưởng\s+)?[Cc]ác\s+Bộ', tr): ra[-1] = tr + ', ' + p; continue
        if bo and re.match(r'(?:Bộ\s+trưởng\s+)?[Cc]ác\s+Bộ', tr): ra[-1] = tr + ', ' + bo[1]; continue
        if re.match(r'(?:Thủ\s+trưởng|cơ\s+quan\s+thuộc)', p) and re.match(r'(?:Bộ\s+trưởng|Thủ\s+trưởng|các\s+đồng\s+chí)', tr) or re.match(r'Chủ\s+tịch', p) and re.search(r'(?:^|[,;]\s)Bí\s+thư$', tr) or re.match(r'Tổng\s+[Gg]iám\s+đốc', p) and re.match(r'Chủ\s+tịch$', tr): ra[-1] = tr + ', ' + p; continue
        ra.append(re.sub(r'^(?:đồng\s+chí\s+)?(.+?)\s+để\s+báo\s+cáo$', r'Đồng chí \1 (để báo cáo)', p))
    don = [x for x in ra if re.fullmatch(r'Bộ\s+(?!trưởng).+', x)]
    if len(don) >= 3: k = ra.index(don[0]); ra = [x for x in ra if x not in don]; ra.insert(k, 'Các Bộ: ' + ', '.join(x[3:].strip() for x in don))
    ra = [_du_tinh(x, y) for x in ra]
    ra = [re.sub(r'^((?:Bộ trưởng )?[Cc]ác) bộ(?=:?\s+[' + HOA + r'])', r'\1 Bộ', x) for x in ra]; ra = [re.sub(r'^Bộ trưởng các Bộ:?\s+([' + HOA + r'][^,;]*?)$', lambda m: 'Bộ trưởng Bộ ' + m[1] if ' và ' not in m[1] or m[1] in _ten_bo() else m[0], x) for x in ra]
    return [_hoa(re.sub(r'^((?:Bộ trưởng )?[Cc]ác Bộ):?\s+(?=[' + HOA + r'])', r'\1: ', x)) for x in ra]
def _khoi_gui(dau, y, cq, loai=''):
    G = noi_gui(y); m = re.search(r'(?m)^[ \t]*(Kính\s+gửi\s*:?)[^\n]*(?:\n[ \t]*[-+•][^\n]*)*|^[ \t]*([^\n]{0,60}\sđiện\s*:)[^\n]*(?:\n[ \t]*[-+•][^\n]*)*', dau)
    if not m: return dau
    nhan = 'Kính gửi:' if m[1] else ('THỦ TƯỚNG CHÍNH PHỦ' if 'Thủ tướng' in cq else cq.upper()) + ' điện:'
    if m[1] and loai == 'Công điện':                                                   # 24/24 công điện thật trong bộ đề mở bằng "… điện:"
        nhan = ('THỦ TƯỚNG CHÍNH PHỦ' if 'Thủ tướng' in cq else cq.upper()) + ' điện:'
        if not G: g = re.sub(r'^[ \t]*Kính\s+gửi\s*:?', nhan, m[0]); return dau[:m.start()] + g + dau[m.end():]
    if not G: return dau if m[1] else dau[:m.start(2)] + nhan + dau[m.end(2):]
    return dau[:m.start()] + (f'{nhan} {G[0]}.' if len(G) == 1 and m[1] and loai != 'Công điện' else nhan + '\n' + ';\n'.join('- ' + g for g in G) + '.') + dau[m.end():]
def ten_goc(dan):
    g = AI.search(dan or ''); return _gon(g[0]) if g else ''
def dung(bai, loai, cq, trich_yeu, y, dan='', nhan=None, giu_muc=False):
    v = list(NN.finditer(bai)); v = v[-1] if v else None
    if not v or loai not in ('Công văn', 'Thông báo', 'Công điện'): return ''
    dau = bai[:v.start()] if loai == 'Thông báo' else _khoi_gui(bai[:v.start()], y, cq, loai); m = re.search(r'\s+'.join(re.escape(w) for w in _gon(trich_yeu).split()[-4:]), dau); kg = re.search(r'(?m)^[ \t]*(?:Kính\s+gửi[^\n]*|[^\n]{0,60}\sđiện\s*:[^\n]*)(?:\n[ \t]*[-+•][^\n]*)*', dau)
    if loai == 'Công điện' and not kg and m and (G_ := noi_gui(y)):                      # mô hình quên hẳn khối "… điện:": đặt theo nơi gửi đã ghi
        moi_ = '\n\n' + ('THỦ TƯỚNG CHÍNH PHỦ' if 'Thủ tướng' in cq else cq.upper()) + ' điện:\n' + ';\n'.join('- ' + g for g in G_) + '.'; h_ = dau.find('\n', m.end()); h_ = len(dau) if h_ < 0 else h_; dau = dau[:h_].rstrip() + moi_ + '\n\n' + dau[h_:].lstrip('\n'); kg = re.search(r'(?m)^[ \t]*[^\n]{0,60}\sđiện\s*:[^\n]*(?:\n[ \t]*[-+•][^\n]*)*', dau)
    a = kg.end() if kg and loai != 'Thông báo' else (dau.find('\n\n', m.end()) if m else -1)
    if a < 0: return ''
    n0 = len(dau)
    N = [n for n in doc(y) if not re.match(r'(?:Kính\s+gửi|Nơi\s+nhận|Đồng\s+gửi|Căn\s+cứ\s*:)', n['t'])]
    TT = do_phu._tieng(re.sub(r'^(?:V/v|Về\s+việc)\s+', '', trich_yeu))
    lap_ty = lambda t: len(t.split()) <= 40 and len(do_phu._tieng(t) & TT) >= (0.6 if re.match(r'(?:Việc|Về\s+việc|V/v)\s*:', t) else 0.75) * len(do_phu._tieng(t)) and not re.search(r'\d+/', t) and re.match(r'(?:Việc|Về|V/v)[\s:]', t)
    N = [n for n in N if not lap_ty(n['t'])]
    if loai == 'Thông báo' and not re.search(r'họp|hội\s+nghị|làm\s+việc|kiểm\s+tra|khảo\s+sát|chuyến|tiếp\s', trich_yeu, re.I) and not re.search(r'(?m)^\s*-\s*Họp\s', y):      # thông báo kết quả điều hành: "Dự: đại hội …; khai mạc …" là việc đã làm, không phải thành phần dự họp
        for n in N: n['t'] = re.sub(r'^Dự\s*:\s*', 'Lãnh đạo ' + (re.sub(r'^UBND', 'Ủy ban nhân dân', cq) if re.match(r'UBND|Ủy\s+ban', cq) else 'cơ quan') + ' dự: ', n['t'])
    if loai == 'Thông báo': N = [n for k, n in enumerate(N) if not (k <= 3 and (_HOP.match(n['t']) or re.search(r'(?:cùng\s+đi|đi\s+cùng)(?:\s+có\s*:?|\s*:)', n['t'], re.I)) and not n['con'])]
    if loai == 'Thông báo': N = [n for k, n in enumerate(N) if not (k <= 2 and not n['con'] and re.fullmatch(r'(?:Căn\s+cứ|Xét|Theo)\s+(?:[Bb]áo\s+cáo|[Vv]ăn\s+bản|[Tt]ờ\s+trình)\s+(?:của\s+)?[^\d;.]{0,70}?(?:số\s+)?\d+/[A-ZĐ][\w&Đ-]*(?:\s+ngày\s+[\d/]+)?\W*', n['t']) and re.search(r'(?m)^\s*-\s*Họp\s', y))]      # "Căn cứ báo cáo BGTVT 10277/BC-BGTVT ngày …": đã nói ở câu "Sau khi nghe …"
    if loai == 'Thông báo' and re.search(r'chuyến|kiểm\s+tra|khảo\s+sát|đi\s+thực\s+địa', trich_yeu, re.I):      # đoạn mở đầu đã nói chuyến đi
        di_ = re.compile(r'(?:(?:(?:Phó\s+)?Thủ\s+tướng(?:\s+[^\d,;:.]{0,45}?)?\s+(?:đã\s+)?)?(?:(?:đi|đến|xuống|tới)\s+(?=\S))?(?:kiểm\s+tra(?:\s+thực\s+địa)?|thực\s+địa|khảo\s+sát|hiện\s+trường|công\s+trường)(?:\s+(?:tại|ở)\s+[^,;:.\d]{3,40}?)?|(?:Việc|Chuyến|Buổi)\s+(?:đi\s+)?(?:kiểm\s+tra|khảo\s+sát|thực\s+địa)\s+(?:được\s+|đã\s+)?(?:thực\s+hiện|diễn\s+ra|tiến\s+hành|tổ\s+chức))(?:\s*,?\s+(?:trong|vào|hồi|ngày|sáng|chiều)\s+[^,;:.]{3,40})\s*\.?', re.I); N = [n for k, n in enumerate(N) if not (k <= 2 and not n['con'] and di_.fullmatch(n['t']))]
    gach = lambda t: re.sub(r'^(' + _CQ + r'[^–:;.]{0,70}?|Phó\s+Thủ\s+tướng\s[^–:;.]{4,30}?)\s+–\s+([^\s])', lambda m: m[1] + ' ' + m[2].lower(), t)
    N = [n for n in N if not (not n['con'] and re.match(r'Yêu\s+cầu\s+(?:các|chung)[^.;]{0,40}:$', n['t']))]      # "Yêu cầu các bộ, tỉnh:" đứng trên các mục đánh số: đã có câu dẫn
    for n in N: n['t'] = gach(_bo_nhan(n['t'])); n['con'] = [gach(_hoa(re.sub(r'^[a-zđA-ZĐ]\)\s+(?=\S)', '', c))) for c in n['con']]
    for n in N:                                                                      # đề mục "Giao Bộ A:" thì từng việc không nhắc lại "Bộ A"
        g = re.search(_CQ + r'\s[^,(:]{2,60}', n['t']) if n['con'] else None
        if g: tr_ = re.sub(r'^(?:Bộ\s+trưởng|Chủ\s+tịch|Tổng\s+Giám\s+đốc|Giám\s+đốc|Thống\s+đốc)\s+(?=[' + HOA + r'])', '', g[0].strip()); n['con'] = [_hoa(re.sub('^(?:' + re.escape(g[0].strip()) + '|' + re.escape(tr_) + r')\s+(?=[a-zà-ỹđ])', '', c)) for c in n['con']]
    M = []
    for n in N:                                                                      # "Hai là …" sau câu có "một là", "thứ nhất": nối vào câu ấy
        g = re.match(r'(Hai|Ba|Bốn)\s+là\s*,?\s+(.+)$|Thứ\s+(hai|ba|tư)\s*,\s+(.+)$', n['t'])
        if g and M and not n['con'] and not M[-1]['con'] and re.search(r'một\s+là|thứ\s+nhất|thứ\s+hai', M[-1]['t']): M[-1]['t'] = M[-1]['t'].rstrip(' .;,') + f"; thứ {(g[1] or g[3]).lower()}, " + (g[2] or g[4]); continue
        M.append(n)
    N, M = M, []
    for n in N:                                                                      # "Cốt để …", "Nhằm …" đứng riêng: nối vào câu trước
        g = re.match(r'(?:Cốt\s+)?(?:để|nhằm)\s+(.+)$', n['t'], re.I)
        if g and M and not M[-1]['con'] and not n['con'] and not re.search(r',', g[1].split(' thì ')[0]) or g and M and re.match(r'Cốt', n['t']): M[-1]['t'] = M[-1]['t'].rstrip(' .;,') + ', nhằm ' + g[1]; continue
        M.append(n)
    N = M
    for n in N: n['t'] = re.sub(r'(?:^|(?<=[.]\s))Sự\s+việc\s+là\s+(\w)', lambda m: m[1].upper(), n['t']) if not re.match(r'Nguồn\s+tin', N[0]['t']) else n['t']
    for n in N: n['t'] = re.sub(r'(?:^|(?<=[.!]\s))(?:(?:Công\s+điện|Công\s+văn|Văn\s+bản|Bài)(?:\s+này)?\s+mở\s+đầu\s+(?:có|bằng)\s+(?:lời\s+)?|Mở\s+đầu\s+(?:có|bằng)\s+(?:lời\s+)?|Có\s+lời\s+|Gửi\s+lời\s+)((?:thăm\s+hỏi|chia\s+buồn)(?:,\s+(?:thăm\s+hỏi|chia\s+buồn))?)\s+(?:với|đến|tới)\s+', lambda m: (cq if 'Thủ tướng' in cq else ten_goc(dan) or cq) + ' gửi lời ' + m[1] + ' đến ', n['t'])      # "Mở đầu có lời thăm hỏi, chia buồn với gia đình nạn nhân"
    N2 = []
    for n in N:                                                                      # "Thành viên Chính phủ đã cho ý kiến, …; Bộ trưởng Bộ X tiếp thu ý kiến, hoàn thiện Báo cáo": vế sau là việc giao, không phải bối cảnh
        g = re.match(r'([^;]*?(?<![\wÀ-ỹ])đã\s[^;]*);\s+((?:Bộ\s+trưởng\s+|Chủ\s+tịch\s+)?(?:Bộ|Sở|Ủy\s+ban\s+nhân\s+dân)\s+(?!đã\s|có\s)[^;,]{3,60}?\s(?:tiếp\s+thu|hoàn\s+thiện|rà\s+soát|khẩn\s+trương|nghiên\s+cứu)\s[^;]+)$', n['t']) if not n['con'] and loai == 'Công văn' else None
        N2 += [dict(n, t=_cau(g[1])), dict(n, t=_cau(g[2]), con=[])] if g else [n]
    N = N2
    import chuan_yeu_cau as CY
    chu_ = lambda s: {x for x in do_phu._tieng(CY.mo_viet_tat(s)) if not x.isdigit()}; MAU = [(a_, chu_(b_)) for a_, b_ in nhan or [] if a_ in 'BVM']
    def nh(n):
        """Nhãn mà bước đọc đề đã gắn cho ý này (B bối cảnh, V việc giao); không dò ra thì ''."""
        w = chu_(n['t']); d = max(((len(w & a_) / max(1, min(len(w), len(a_))), len(a_), b_) for b_, a_ in MAU if len(a_) >= 3), default=(0, 0, '')) if len(w) >= 3 else (0, 0, '')
        return d[2] if d[0] >= .6 else ''
    DANH_GIA = re.compile(r'(?:Ghi\s+nhận|Biểu\s+dương|Hoan\s+nghênh|Đánh\s+giá|Kết\s+quả|Cơ\s+bản|Nhìn\s+chung|Thời\s+gian\s+qua|Trong\s+thời\s+gian|Mục\s+tiêu|Hiện|Số\s+liệu|Dự\s+báo|Tình\s+hình|Tính\s+đến|Đến\s+nay|Tuy\s+nhiên|(?:Phó\s+)?Thủ\s+tướng[^.;:]{0,60}\s(?:ghi\s+nhận|biểu\s+dương|đánh\s+giá|hoan\s+nghênh))(?![\wÀ-ỹ])')
    def giao(n):
        """Ý này là việc giao? Theo nhãn đọc đề trước, theo mẫu câu sau."""
        a_, b_ = la_viec(n['t']), nh(n)
        if b_ == 'B' and loai != 'Thông báo': return False
        if b_ == 'B' and re.match(_CQ + r'[^,;:.]{0,50}\s(?:đề\s+nghị|đề\s+xuất|kiến\s+nghị|xin|muốn|báo\s+cáo\s+(?:về|tình|tiến|kết))\s', n['t']): return False
        if b_ == 'V' and not a_:
            s = ' '.join(n['t'].split()[:18]); dt = r'(?:phối\s+hợp|chủ\s+trì|rà|xây\s+dựng|làm|lập|tổ\s+chức|ưu\s+tiên|sớm|tiếp\s+tục|triển\s+khai|hoàn|đẩy|tăng\s+cường|bảo\s+đảm|đảm\s+bảo|khảo\s+sát|nghiên\s+cứu|báo\s+cáo|trình|xử\s+lý|có\s+kịch\s+bản|thực\s+hiện|chú\s+trọng|tập\s+trung|không\s+để|giữ|siết|gỡ|tháo|mở|chọn|cấp|bố\s+trí|hỗ\s+trợ|kiểm|tuyên|công\s+khai|chuẩn\s+bị|quản|phát\s+triển|thu\s+hút)(?![\wÀ-ỹ])'
            if DANH_GIA.match(n['t']) or re.search(r'(?<![\wÀ-ỹ])(?:đã|vừa|đang|chưa|còn|đạt|là)(?![\wÀ-ỹ])', ' '.join(n['t'].split()[:14])): return False
            return bool(re.match(dt, s, re.I) or re.search(r':\s*(?:(?:các\s+)?(?:Bộ|Ủy\s+ban|Sở|bộ|tỉnh|cơ\s+quan|địa\s+phương)(?![\wÀ-ỹ])|' + dt + ')', s, re.I) or re.search(r'(?<![\wÀ-ỹ])(?:phải|cần)(?![\wÀ-ỹ])', s))
        return a_
    viec_ = [n for n in N if la_viec(n['t']) and not re.match(r'Hạn\s', n['t'])]
    for n in [n for n in N if not n['con']]:                                          # "Hạn việc thứ hai là trình Chính phủ ngay trong ngày …": gắn vào đúng việc thứ hai
        g = re.match(r'Hạn(?:\s+chót|\s+cuối)?\s+(?:của\s+|thực\s+hiện\s+|cho\s+)?việc\s+thứ\s+(nhất|hai|ba|tư|\d)\s*(?:là|:|,)?\s+(.{8,})$', n['t']); k = {'nhất': 1, 'hai': 2, 'ba': 3, 'tư': 4}.get(g[1]) or int(g[1]) if g else 0
        if g and len(viec_) >= k and viec_[k - 1] is not n and not viec_[k - 1]['con']: viec_[k - 1]['t'] = viec_[k - 1]['t'].rstrip(' .;') + ', ' + g[2]; N = [x for x in N if x is not n]
    for n in N: n['t'] = re.sub(r'(?:(?<=^)|(?<=\.\s))(?:Công\s+văn|Thông\s+báo|Văn\s+bản)\s+(?:này|của\s+Văn\s+phòng\s+Chính\s+phủ)[^.]*?(?:gồm\s+các\s+(?:ý|nội\s+dung)[^.:]*|như\s+sau)\s*[:.]?\s*$', '', n['t']).strip() or n['t']
    for n in N:                                                                      # "Báo cáo số … đã được PTTg X xem xét, cho ý kiến:" → "Xét Báo cáo số …, PTTg X có ý kiến như sau:"
        g = re.match(r'((?:Báo\s+cáo|Công\s+văn|Văn\s+bản|Tờ\s+trình)\s+số\s.+?)\s+(?:đã\s+)?được\s+(' + AI.pattern + r')\s+(?:xem\s+xét|nghiên\s+cứu)?[^.:]{0,20}cho\s+ý\s+kiến\s*:?$', n['t'])
        if g: n['t'] = f'Xét {g[1]}, {g[2]} có ý kiến như sau:'
    X = []                                                                          # đề mục trống ("Các việc cần giao:") bỏ, đưa con lên
    for n in N: X += [n] if n['t'] else [{'t': c, 'con': [], 'mo': False, 'cap': 1} for c in n['con']]
    N = X
    if sum(1 + len(n['con']) for n in N) < 2: return ''
    r = _ten_rieng(dau, trich_yeu, dan)
    def ten(t):
        if not r: return t
        if r[0] == 'tỉnh' and re.fullmatch(r'Tỉnh\s*:', t): return f'Ủy ban nhân dân tỉnh {r[1]}:'
        t = re.sub(r'(?:(?<=^)|(?<=[.;]\s))Tỉnh(?=\s+(?:là|miền|thuộc|nằm|giáp|còn|có\s+(?:vị|biên|địa|đường|chiều)|biên\s+giới|làm\s+tốt|đã\s|ở\s|vùng))', f'Tỉnh {r[1]}', t) if r[0] == 'tỉnh' else t      # "Tỉnh miền núi, biên giới": nói về địa phương, không phải về cơ quan
        t = re.sub(r'(?:(?<=^)|(?<=[.;]\s))(?:Ủy ban nhân dân tỉnh|Tỉnh)(?=\s+[a-zà-ỹđ])(?!\s+[' + HOA + '])', f'Ủy ban nhân dân {r[0]} {r[1]}', t) if r[0] == 'tỉnh' else re.sub(r'(?:(?<=^)|(?<=[.;]\s))Thành phố(?=\s+[a-zà-ỹđ])', f'Ủy ban nhân dân {r[0]} {r[1]}', t)
        return re.sub(r'(?<=: )giao tỉnh\.\s+(?=Ủy ban)', '', t)
    for n in N:
        n['t'] = ten(n['t']); n['con'] = [ten(c) for c in n['con']]
        if r and r[0] == 'tỉnh' and re.match(r'(?:Ủy ban nhân dân t|T)ỉnh ' + re.escape(r[1]) + r'\s*:', n['t']): n['con'] = [_hoa(re.sub(r'^(?:Ủy ban nhân dân t|T)ỉnh ' + re.escape(r[1]) + r'\s+(?:cần\s+|phải\s+)?(?=[a-zà-ỹđ])', '', c)) for c in n['con']]
    def cau3(c):
        D3 = [x for x in c.split('\x01') if x.strip()]; return _cau(c) if len(D3) < 2 else _hoa(D3[0]).rstrip(' .:;') + ':' + ''.join('\n\n- ' + _cau(x) for x in D3[1:])
    def doan(n, so=0):
        t, con = n['t'], n['con']; p = f'{so}. ' if so else ''
        if not con: return p + _cau(t)
        if len(con) == 1: return p + _hoa(t).rstrip(' :') + ': ' + _cau(con[0])[:1].lower() + _cau(con[0])[1:] if re.match(_DONG, _hoa(con[0])) else p + _hoa(t) + '\n\n' + '- ' + _cau(con[0])
        chu = 'abcdđeghiklmnopqrstuvxy'; return p + _hoa(t).rstrip(' :') + ':\n\n' + '\n\n'.join((f'{chu[k]}) ' if so and len(con) <= len(chu) else '- ') + cau3(c) for k, c in enumerate(con))
    ai = [];                                                                         # người cho ý kiến: trước hết là câu giao của chính người ấy, rồi lời dặn "theo ý kiến PTTg X"
    for n in N:
        g = AI.match(n['t'])
        if g and re.match(r'\s*(?::|(?:đã\s+)?(?:(?:xem\s+(?:xét|xong|rồi))\s*,?\s*)?(?:có|cho|đồng\s+ý|giao|yêu\s+cầu|chỉ\s+đạo|kết\s+luận|dặn|ký)(?![\wÀ-ỹ]))', n['t'][g.end():]) and not re.search(r'trực\s+tiếp|theo\s+dõi', n['t'][g.end():g.end() + 40]): ai.append((g[1], g[2] or ''))
    for g in AI.finditer(dan):
        if re.search(r'(?:ý\s+kiến|yêu\s+cầu|chỉ\s+đạo|kết\s+luận|lời|giao)\s+(?:chỉ\s+đạo\s+|kết\s+luận\s+)?(?:của\s+)?(?:đồng\s+chí\s+)?$', dan[max(0, g.start() - 40):g.start()], re.I): ai.append((g[1], g[2] or ''))
    for src in [n['t'] for n in N] + [dan]:
        for g in AI.finditer(src):
            if not re.match(r'\s*(?:được\s+(?:giao|phân\s+công)|trực\s+tiếp|theo\s+dõi|thay\s+mặt|chỉ\s+đạo\s+(?:phần|việc|trực\s+tiếp))', src[g.end():]) and re.search(r'ý\s+kiến|giao|yêu\s+cầu|chỉ\s+đạo|đồng\s+ý|kết\s+luận|dặn|xem|đã\s+ký', src[g.end():g.end() + 60] + src[max(0, g.start() - 30):g.start()]): ai.append((g[1], g[2] or ''))
    ai = next((x for x in ai if x[1]), ai[0] if ai else None); ten_ai = (re.sub(r'(Thủ tướng)(?! Chính phủ)', r'\1 Chính phủ', _gon(ai[0]), count=1) + ' ' + ai[1]).strip().replace('Chính phủ Thường trực Chính phủ', 'Thường trực Chính phủ').replace('Chính phủ Thường trực', 'Thường trực Chính phủ') if ai else ''
    _BO_AI = re.compile(r'^(?:Phó\s+)?Thủ\s+tướng(?:\s+Thường\s+trực)?(?:\s+Chính\s+phủ)?(?:\s+Thường\s+trực)?(?:\s+' + _TEN + r')?\s+(?:đã\s+)?(?:(?:sau\s+khi\s+)?(?:xem(?:\s+(?:xét|xong|rồi|thông\s+tin\s+này))?|nghiên\s+cứu)\s*(?:,|và)?\s*)?(?:(?:có|cho)\s+ý\s+kiến\s*(?:là|;|:|,|như\s+sau\s*:)?\s*(?:yêu\s+cầu\s+(?=(?:các\s+)?(?:Chủ\s+tịch|Bộ|Ủy\s+ban|Các|Tổng)))?|(?=(?:và\s+)?(?:yêu\s+cầu|giao|đồng\s+ý|chỉ\s+đạo|dặn|lưu\s+ý|nhấn\s+mạnh|đề\s+nghị|cho\s+rằng)))|^(?:Phó\s+)?Thủ\s+tướng(?:\s+Chính\s+phủ)?(?:\s+' + _TEN + r')?\s*:\s+')
    def bo_ai(t):
        g = _BO_AI.match(t); s = t[g.end():] if g else t
        if not g or not s.strip(): return re.sub(r'^Yêu\s+cầu\s*,\s+(trong|khi|sau|trước)(?=\s)', lambda m: m[1].capitalize(), t) if not g else ''
        s = re.sub(r'^(?:chỉ\s+đạo|yêu\s+cầu|giao)\s*:\s+', '', s, flags=re.I); s = re.sub(r'^yêu\s+cầu\s*[,:]?\s+(?=' + _CQ + r'(?![\wÀ-ỹ]))', '', s, flags=re.I); s = re.sub(r'^(?:dặn\s+thêm\s+là|lưu\s+ý)\s+', '', s); s = re.sub(r'^yêu\s+cầu\s*,\s+(?=trong|khi|sau|trước)', '', s, flags=re.I); return _hoa(s)
    dan_ai = next((k for k, n in enumerate(N) if AI.match(n['t']) and re.search(r'ý\s+kiến|giao|yêu\s+cầu|đồng\s+ý|chỉ\s+đạo\s*(?::|như|thực|giao)', n['t'][:160]) and not re.search(r'thay\s+mặt|đã\s+(?:chỉ\s+đạo|ký)', n['t'][:90])), None); ket = [p.strip() for p in re.split(r'\n[ \t]*\n+', dau[a:]) if p.strip()]; ket = ket[-1] if ket and re.search(r'thông\s+báo\s+(?:để|kết\s+quả)|Trên\s+đây', ket[-1]) and len(ket[-1]) < 420 and not re.match(r'\d', ket[-1]) else ''
    P = []; truoc_hop = []
    if loai == 'Thông báo':
        t = re.sub(r'^(?:V/v|Về\s+việc|Thông\s+báo)\s+', '', _gon(trich_yeu)).strip(' .'); kl = re.match(r'(?:ý\s+kiến\s+)?kết\s+luận\s+của\s+(.+?),?\s+(?:tại|về)\s', t, re.I)
        if kl:                                                                       # "Trước họp: dự lễ khởi công …": việc của người chủ trì trước cuộc họp, thuộc phần mở đầu, không phải nội dung kết luận
            N3 = []
            for n in N:
                g = re.match(r'Trước\s+(?:khi\s+)?(?:buổi\s+|cuộc\s+|hội\s+)?(họp|làm\s+việc|nghị)\s*[,:]\s+(?:đã\s+)?((?:dự|thăm|dâng|viếng|khảo\s+sát|kiểm\s+tra|đi)\s.+)$', n['t']) if not n['con'] else None
                if g: truoc_hop.append(f"Trước buổi làm việc, {kl[1]} đã {g[2]}")
                else: N3.append(n)
            if truoc_hop and N3: N = N3; P += [_cau(x) for x in truoc_hop]
        P.append(f'{kl[1]} kết luận như sau:' if kl else f'{cq} thông báo {t[:1].lower() + t[1:]} như sau:'); 
        g = next((k for k, n in enumerate(N) if n['con'] or giao(n) or re.match(r'Thống\s+nhất\s', n['t']) or re.search(r'(?<![\wÀ-ỹ])(?:giao|yêu\s+cầu|cần|phải)(?![\wÀ-ỹ])', n['t'], re.I) and not re.search(r'(?<![\wÀ-ỹ])(?:đã|không)\s+(?:giao|phải)', n['t'])), len(N))
        if not giu_muc and 2 <= g < len(N) and sum(len(n['t']) for n in N[:g]) < 1500: N = [{'t': ' '.join(_cau(n['t']) for n in N[:g]), 'con': [], 'mo': False, 'cap': 0}] + N[g:]
        P += [doan(n, k) for k, n in enumerate(N, 1)]
    else:
        i = dan_ai if dan_ai is not None and loai == 'Công văn' else next((k for k, n in enumerate(N) if giao(n) or n['con'] and (la_viec(n['con'][0]) or nh(n) == 'M')), len(N))
        if i >= len(N): i = next((k for k, n in enumerate(N) if re.search(r'(?<![\wÀ-ỹ])(?:phải|cần|yêu\s+cầu|giao|chủ\s+trì)(?![\wÀ-ỹ])', n['t']) and not (k == 0 and re.search(r'số\s\d+', n['t']))), len(N))      # không câu nào mở đầu bằng cơ quan hay động từ giao việc
        q = next((k for k, n in enumerate(N) if re.search(r'ý\s+kiến\s+(?:chỉ\s+đạo\s+)?như\s+sau\s*:$', n['t']) and AI.search(n['t']) or n['t'] == 'Thủ tướng Chính phủ yêu cầu:'), None); san = ''
        if q is not None:                                                            # câu dẫn đã có sẵn trong yêu cầu
            san = re.sub(r'((?:Phó\s+)?Thủ\s+tướng(?:\s+Thường\s+trực)?)(?!\s+(?:Chính|Thường))', r'\1 Chính phủ', N[q]['t'], count=1); N = N[:q] + [{'t': c, 'con': [], 'mo': False, 'cap': 1} for c in N[q]['con']] + N[q + 1:]; i = q
        c0 = next((k for k, n in enumerate(N) if n['con'] and AI.match(n['t']) and re.search(r'đã\s+(?:ký|có|gửi)\s', n['t'])), None)
        if not san and c0 is not None:                                               # "Thủ tướng đã ký Công thư số … về dự án này:" rồi các việc: chính câu ấy là câu dẫn
            san = N[c0]['t'].rstrip(' .:') + ', yêu cầu:'; N = N[:c0] + [{'t': c, 'con': [], 'mo': False, 'cap': 1} for c in N[c0]['con']] + N[c0 + 1:]; i = c0
        if not san and i < len(N) and N[i]['con'] and AI.match(N[i]['t']) and re.search(r'(?:chỉ\s+đạo|yêu\s+cầu)[^:;]{0,50}:$', N[i]['t']):   # "PTTg X chia buồn …; chỉ đạo:" rồi các việc
            san = re.sub(r'(chỉ\s+đạo|yêu\s+cầu)[^:;]{0,50}:$', 'yêu cầu:', N[i]['t']); N = N[:i] + [{'t': c, 'con': [], 'mo': False, 'cap': 1} for c in N[i]['con']] + N[i + 1:]
        if not san and loai == 'Công điện' and i < len(N) and not re.match(_CQ, N[i]['t']) and not N[i]['con'] and len(N[i]['t'].split()) <= 14:      # câu chung ngắn rồi lại kể việc đã làm: cả đoạn là bối cảnh
            j = i + 1
            while j < len(N) and not N[j]['con'] and not giao(N[j]) and re.search(r'(?<![\wÀ-ỹ])(?:đã|ra|ban\s+hành|xảy\s+ra)(?![\wÀ-ỹ])', N[j]['t']): j += 1
            if i + 1 < j < len(N): i = j
        nen, viec = N[:i], N[i:]
        if len(nen) > 1 and not nen[0]['con'] and re.match(r'Nguồn\s+tin\s+(?:bao\s+gồm|gồm|là|từ|lấy\s+từ)\s+\S', nen[0]['t']):      # "Nguồn tin gồm một số báo. Sự việc là nhiều doanh nghiệp …" → "Theo thông tin từ một số báo, nhiều doanh nghiệp …"
            s = re.sub(r'^Sự\s+việc\s*(?:là|:)\s+', '', nen[1]['t']); nen = [dict(nen[1], t='Theo thông tin từ ' + re.sub(r'^Nguồn\s+tin\s+(?:bao\s+gồm|gồm|là|từ|lấy\s+từ)\s+', '', nen[0]['t']).rstrip(' .;') + ', ' + (s if re.match(r'(?:Bộ|Sở|Ủy|Công\s+ty|[' + HOA + r']\w*\s+[' + HOA + r'])', s) else s[:1].lower() + s[1:]))] + nen[2:]
        for n in nen: P.append(doan(n)) if n['con'] or not P or P[-1].count('\n') or len(P[-1]) > 700 else P.__setitem__(-1, P[-1] + ' ' + _cau(n['t']))
        viec = [dict(n, t=bo_ai(n['t'])) for n in viec] if loai == 'Công văn' else [dict(n, t=_hoa(re.sub(r'^Thủ\s+tướng(?:\s+Chính\s+phủ)?\s+yêu\s+cầu\s+(?:phải\s+)?(?=\S)', '', n['t'])) if 'Thủ tướng' in cq else n['t']) for n in viec]; v2 = []
        for n in viec: v2 += [n] if re.search(r'[\wÀ-ỹ]', n['t']) and not re.fullmatch(r'như\s+sau\s*:|(?:gồm\s+)?(?:\d{1,2}|hai|ba|bốn|năm|các)\s+(?:điểm|việc|ý|nội\s+dung|yêu\s+cầu)(?:\s+(?:sau|như\s+sau))?\s*[:.]?', n['t'], re.I) else [{'t': c, 'con': [], 'mo': False, 'cap': 1} for c in n['con']]
        viec = gom_y(v2); xet = ''
        for n in viec:                                                                # "a) Thứ nhất, …", "b) Thứ hai, …": đã có chữ cái thì bỏ chữ đếm
            if len(n['con']) > 1 and re.match(r'(?:Thứ\s+nhất|Một\s+là)\s*,', n['con'][0]): n['con'] = [_hoa(re.sub(r'^(?:Thứ\s+(?:nhất|hai|ba|tư|năm|sáu|bảy)|(?:Một|Hai|Ba|Bốn|Năm|Sáu)\s+là)\s*,\s*', '', c)) for c in n['con']]
        if viec and (san and re.match(AI.pattern + r'[^:]{0,160}ý\s+kiến\s+như\s+sau\s*:$', san) or not san and ten_ai) and loai == 'Công văn' and P and '\n' not in P[-1]:    # "Xét đề nghị … tại văn bản số …." đứng một mình là câu cụt: ghép vào câu dẫn
            C = re.split(r'(?<=[\wÀ-ỹ)”"])(?<!\s[A-ZĐ])\.\s+(?=[' + HOA + r'])', P[-1]); k = next((k for k, c in enumerate(C) if re.match(r'(?:Xét|Căn\s+cứ|Trên\s+cơ\s+sở)\s', c) and not AI.search(c)), None)
            if k is not None and len(C) > 1:                                         # còn câu sau nói tiếp về văn bản ấy: đổi thành câu kể đủ chủ ngữ, giữ thứ tự
                g = re.match(r'Xét\s+(đề\s+nghị|báo\s+cáo|kiến\s+nghị|ý\s+kiến)\s+của\s+(.+?)\s+tại\s+((?:[Vv]ăn\s+bản|[Cc]ông\s+văn|[Tt]ờ\s+trình|[Bb]áo\s+cáo)\s+số\s+\S+(?:\s+ngày\s+\S+)?)(.*)$', C[k]) or re.match(r'Xét()\s+((?:[Vv]ăn\s+bản|[Cc]ông\s+văn|[Tt]ờ\s+trình|[Bb]áo\s+cáo)\s+số\s+\S+(?:\s+ngày\s+[\d/]+)?)\s+của\s+([^,;]+?)((?:,|\s+về\s|\s+xin\s|\s+đề\s+nghị\s).*|)$', C[k])
                if g: cq_, vb = (g[2], g[3]) if g[1] else (g[3], g[2]); C[k] = _hoa(cq_) + ' có ' + vb + (' ' + g[1] if g[1] else '') + (re.sub(r'^,?\s*xin\s', ' đề nghị ', g[4]) if not g[1] else g[4]); P[-1] = _cau('. '.join(C)); k = None
            if k is not None: xet = C.pop(k).rstrip(' .;'); P[-1] = _cau('. '.join(C)) if C else ''; P = [p for p in P if p]
        if viec and not xet and (loai == 'Công điện' or loai == 'Công văn' and san and san.rstrip().endswith('yêu cầu:')) and P and '\n' not in P[-1] and (san or 'Thủ tướng' in cq):      # "Căn cứ Chỉ thị số …." đứng một mình trước câu dẫn: nối vào câu dẫn
            C = re.split(r'(?<=[\wÀ-ỹ)”"])(?<!\s[A-ZĐ])\.\s+(?=[' + HOA + r'])', P[-1])
            C[-1] = re.sub(r'^((?:Xét|Căn\s+cứ)\s[^;]+);\s+((?:đề\s+xuất|ý\s+kiến|báo\s+cáo|đề\s+nghị)\s+của\s+[^;,]+)$', r'\1 và \2', C[-1].rstrip(' .'))
            if re.match(r'(?:Xét|Căn\s+cứ|Trên\s+cơ\s+sở)\s[^,;]{10,260}$', C[-1].rstrip(' .')) and re.search(r'\d/', C[-1]) and not re.search(r'thay\s+mặt', san): xet = C.pop().rstrip(' .;'); P[-1] = _cau('. '.join(C)) if C else ''; P = [p for p in P if p]; san = san or 'Thủ tướng Chính phủ yêu cầu:'
        if viec and not xet and loai in ('Công văn', 'Công điện') and (san or ten_ai) and P and '\n' not in P[-1] and not re.search(r'thay\s+mặt', san or '') and not re.match(r'(?:Xét|Về|Căn|Để)\s', san or ''):
            C = re.split(r'(?<=[\wÀ-ỹ)”"])(?<!\s[A-ZĐ])\.\s+(?=[' + HOA + r'])', P[-1].rstrip(' .'))
            if _cau_cut(C[-1]): xet = C.pop().rstrip(' .;'); P[-1] = _cau('. '.join(C)) if C else ''; P = [p for p in P if p]
        if viec:
            if san and xet: P.append(f'{xet}, {san}')
            elif san: P.append(('Về việc này, ' if P and not re.match(r'(?:Xét|Thực\s+hiện|Theo|Căn\s+cứ|Trên\s+cơ\s+sở|Sau\s+khi|Tiếp\s+theo|Về|Để|Qua)\s|.*đã\s+(?:ký|có|gửi)|.*thay\s+mặt', san) else '') + san)
            elif loai == 'Công điện': P.append('Thủ tướng Chính phủ yêu cầu:' if 'Thủ tướng' in cq else (f'Về việc này, {ten_ai} có ý kiến như sau:' if ten_ai else f'{cq} yêu cầu:'))
            elif xet: P.append(f'{xet}, {ten_ai} có ý kiến như sau:')
            elif ten_ai: P.append(('Về việc này, ' if P else '') + f'{ten_ai} có ý kiến như sau:')
            cq_ = [m_[0] for n in viec if (m_ := re.match(r'(?:Giao\s+|Yêu\s+cầu\s+)?' + _CQ + r'\s\S+(?:\s\S+)?', n['t']))] if len(viec) == 2 else []; danh = len(viec) >= 3 or len(set(cq_)) == 2 or any(n['con'] for n in viec) and len(viec) > 1 or loai == 'Công điện' and len(viec) > 1; P += [doan(n, k if danh else 0) for k, n in enumerate(viec, 1)]
        if ket: P.append(ket)
        elif loai == 'Công điện' and P: P[-1] = P[-1].rstrip(' .') + './.'
    P = [re.sub(r'(?<=[A-ZĐ])(?<=[\w&Đ]),\s+(?=ngày\s+\d{1,2}/)', ' ', p) for p in P]      # "số 174/TTr-UBND, ngày 20/10/2020"
    P = [re.sub(r'(Các Bộ: )([^.;:\n]+)', lambda g: g[1] + re.sub(r'(?<=, )Bộ\s+(?=[' + HOA + r'])', '', g[2]), p) for p in P]
    if loai != 'Công văn': dau = re.sub(r'(?m)^([ \t]*)V/v\s+(?=\S)', r'\1Về việc ', dau[:a]) + dau[a:]; a += len(dau) - n0
    dau_ = re.sub(r'(?m)(^[ \t]*CÔNG ĐIỆN[ \t]*$[\s\S]{0,600}?)^[ \t]*CÔNG ĐIỆN[ \t]*\n+', r'\1', dau[:a]) if loai == 'Công điện' else dau[:a]
    P = [re.sub(r'\?\.(?=\s|$)', '?', p) for p in P]
    return dau_.rstrip() + '\n\n' + '\n\n'.join(P) + '\n\n' + bai[v.start():]
