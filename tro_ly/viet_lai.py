"""QĐ-87 · Bút phê viết cộc ("Tiền: BTC chủ trì", "Giữ chắc QP, AN.") mà mô hình soạn thảo thì chép sát đề, nên văn bản ra cũng cộc. Trước khi soạn, nhờ chính mô hình gốc (tắt phần huấn luyện) viết từng ý thành câu văn hành chính đủ chủ ngữ, vị ngữ.
Phần mềm soát từng câu: đủ mọi con số, tên riêng, chữ phủ định của ý gốc và không thêm số, tên nào; không đạt thì giữ nguyên ý gốc. Không gọi mạng, không dùng mô hình ngoài."""
import re
import unicodedata
import chu_tat, do_phu, loi_dan
HOA = 'A-ZĐÀÁẢÃẠĂẰẮẲẴẶÂẦẤẨẪẬÈÉẺẼẸÊỀẾỂỄỆÌÍỈĨỊÒÓỎÕỌÔỒỐỔỖỘƠỜỚỞỠỢÙÚỦŨỤƯỪỨỬỮỰỲÝỶỸỴ'
_GACH = re.compile(r'^\s*(?:[-–+•*▪►●○]\s*|\d{1,2}[.)]\s+|[a-zđ][.)]\s+)?')      # QĐ-89: mọi dòng, không chỉ dòng gạch đầu dòng
_NHAN = re.compile(r'^\s*(?:\[([^\]\n]{1,40})\]|((?:KN|B|M|Ý|Việc|Mục|Phần|Bước|Kiến nghị|Khoản)\s?\d{1,2})(?=[\s,:–>-])|([^:>\n;.–]{2,40}?)(?=\s*[:>]\s|\s+[–-]\s))\s*[:>–,-]?\s*')
_BO_QUA = re.compile(r'^(?:kính\s+gửi|cuộc\s+họp|buổi\s+(?:họp|làm\s+việc)|hội\s+nghị\s+(?:ngày|diễn)|chủ\s+trì\s*:|căn\s+cứ|theo\s+đề\s+nghị\s+tại|phụ\s+lục|hiệu\s+lực|thi\s+hành|họp\b|mục\s+\d|[^\n]*(?:cùng\s+đi|đi\s+cùng|dự(?:\s+họp)?|tham\s+dự|thành\s+phần)\s*:|xét\s+đề\s+nghị\s|(?:quy\s+chế|quy\s+định|điều\s+lệ|đề\s+án|kế\s+hoạch)[^:\n]{4,90}:\s*(?:ban\s+hành\s+)?kèm\s)', re.I)       # đã có phần mềm đặt đúng chỗ, hoặc là danh mục số liệu
HE_THONG = 'Bạn là chuyên viên văn phòng cơ quan nhà nước Việt Nam, viết văn bản hành chính chuẩn mực, ngắn gọn.'
LOI = '''Dưới đây là các ý ghi nhanh của lãnh đạo. Viết lại từng ý thành câu văn hành chính hoàn chỉnh để đưa thẳng vào {loai}{ve}.

Quy tắc bắt buộc:
- Giữ nguyên mọi con số, ngày tháng, số hiệu văn bản, tên cơ quan, tên người, tên dự án. Không đổi, không thêm, không bớt.
- Không thêm việc, thêm căn cứ, thêm nhận xét, thêm lời khen. Không bỏ việc nào. Giữ nguyên các chữ "không", "chưa", "trước", "trên", "khoảng".
- Nhãn đầu dòng như "Tiền:", "Chốt:", "Việc mới:", "[Vì sao]", "KN1,", "Chung –", "B2 – Đơn nói gì:" thì bỏ hẳn, diễn đạt thành câu. Nhãn là tên cơ quan ("Tỉnh:", "Bộ Y tế –") thì cơ quan ấy là chủ ngữ.
- Lời nói thường ("cái", "nhé", "xem rồi", "cứ thế mà làm", "lo", "soi", "vá") thì đổi sang văn hành chính, giữ đúng nghĩa.
- Dòng "(Đề mục: …)" cho biết các ý ngay dưới là việc của ai hoặc thuộc phần nào. Không chép dòng ấy, không đổi việc sang cơ quan khác. Dưới đề mục là tên cơ quan thì ý bắt đầu bằng động từ, không nhắc lại tên cơ quan.
- Ý nào đã là câu hành chính đủ rồi thì chép lại y nguyên.
- Ý nào chỉ là lời dặn người soạn (ai soạn, ai ký, gửi cho ai, cách trình bày, không ấn định hạn) thì viết đúng một chữ: BỎ
- Chữ nói tắt thì viết đủ: "rà" là "rà soát", "đốc" là "đôn đốc", "xử nghiêm" là "xử lý nghiêm", "báo" là "báo cáo", "gỡ" là "tháo gỡ".
- Việc giao cho cơ quan nào thì câu bắt đầu bằng tên cơ quan đó.
- Mỗi ý viết trên đúng một dòng, giữ đúng số thứ tự. Không viết gì ngoài các dòng đó.

Ví dụ:
Ý ghi nhanh:
1. Tiền: Sở Tài chính lo, Sở Y tế phối hợp; thiếu thì báo UBND tỉnh trước 15/3/2024.
2. Sở Xây dựng: rà lại 12 chung cư cũ, chỗ nào nguy hiểm thì di dời ngay, không để dân ở.
3. Đánh giá: làm chậm, còn đùn đẩy.
4. Anh Bình soạn giúp, trong văn bản chỉ cần nói gọn.
Viết lại:
1. Sở Tài chính chủ trì, phối hợp với Sở Y tế bố trí kinh phí thực hiện; trường hợp thiếu kinh phí thì báo cáo Ủy ban nhân dân tỉnh trước ngày 15/3/2024.
2. Sở Xây dựng rà soát lại 12 chung cư cũ; đối với những nơi nguy hiểm, thực hiện di dời ngay, không để người dân tiếp tục ở.
3. Việc triển khai thực hiện còn chậm, còn tình trạng đùn đẩy trách nhiệm.
4. BỎ

Ý ghi nhanh:
{y}
{goi_y}Viết lại:
'''
_SO = re.compile(r'\d+(?:[.,]\d+)*')
_so = lambda t: {re.sub(r'^0+(?=\d)', '', x) for x in _SO.findall(t)}
_CHO_THEM = set('Bộ Các Giao Yêu Đề Việc Trong Đối Trường Đồng Về Khi Nếu Riêng Căn Theo Trước Sau'.split())
_CUM_CHO = re.compile(r'Tổng\s+Liên\s+đoàn\s+Lao\s+động\s+Việt\s+Nam|Ngân\s+hàng\s+Nhà\s+nước\s+Việt\s+Nam|(?:Phó\s+)?Thủ\s+tướng\s+Chính\s+phủ|Ủy\s+ban\s+nhân\s+dân|Văn\s+phòng\s+Chính\s+phủ|Chính\s+phủ|Nhà\s+nước')      # viết đủ tên chung thì không phải thêm cơ quan
def _rieng(t):
    """Chữ viết hoa không đứng đầu câu: tên cơ quan, tên người, tên dự án."""
    return {m[0] for m in re.finditer(r'(?<=[\w,:(“"] )[' + HOA + r'][\wÀ-ỹ&-]*', re.sub(r'(?<=[.;:])\s+(?=[' + HOA + r'])', ' ', t))}
_PHU = re.compile(r'(?<![\wÀ-ỹ])(không|chưa|chẳng|cấm|tuyệt đối|chỉ)(?![\wÀ-ỹ])', re.I)
_CHU_SO = dict(zip('1 2 3 4 5 6 7 8 9 10'.split(), 'một hai ba bốn năm sáu bảy tám chín mười'.split()))
_SH = re.compile(r'\d+[a-z]?/(?:\d{4}/)?[A-ZĐ][\w&Đ-]*(?: ngày \d{1,2}/\d{1,2}/\d{4})?')
_VIEC = [(re.compile(r'(?<![\wÀ-ỹ])(?:' + a + r')(?![\wÀ-ỹ])', re.I), re.compile(r'(?<![\wÀ-ỹ])(?:' + b + r')(?![\wÀ-ỹ])', re.I)) for a, b in [      # việc mới xuất hiện trong câu viết lại → chữ phải có ở ý gốc
    ('đạo đức', 'đạo đức'), ('nâng cấp', 'nâng|cải tạo|mở rộng'), ('chuẩn bị', 'chuẩn|soạn|sẵn'), ('hồ sơ', 'hồ sơ|giấy tờ'), ('theo dõi', 'dõi|bám|nắm|soi|canh|sát|để ý'), ('đôn đốc', 'đốc|thúc|nhắc'), (r'chịu trách nhiệm(?=\s*(?:về|trước|toàn diện|cá nhân|chính|[,.;]|$))', 'trách nhiệm|chịu|lo'), ('báo cáo', 'báo'), ('kiểm tra', 'kiểm|soát|rà|xem|đoàn'),
    ('giám sát', 'giám|soát|sát'), ('tổng hợp', 'tổng hợp|gom|gộp|tập hợp'), ('ban hành', r'ban hành|ra|ký|sửa|(?:có|làm|soạn|gửi)\s+(?:văn\s+bản|VB|công\s+văn|quy\s+định|hướng\s+dẫn)'), ('đề xuất', 'đề xuất|xin|nêu|kiến nghị|trình|đề nghị|tính|cách|phương án|giải pháp|hướng'), ('phê duyệt', 'duyệt|quyết'), ('thẩm định', 'thẩm'),
    ('thanh tra', 'thanh tra|thanh,'), ('dự án', 'dự án|công trình|cao tốc|đường|xây|cầu|đầu tư|đề án'), ('mua sắm', 'mua'), ('xử lý', 'xử|lý|gỡ|giải quyết|phạt'), ('công khai', 'công khai|công bố|minh bạch'), ('tuyên truyền', 'tuyên truyền|truyền thông|phổ biến|dân biết|vận động'), ('khen thưởng', 'khen|thưởng'), ('kỷ luật', 'kỷ luật'),
    ('định kỳ|hằng tháng|hàng tháng|hằng quý|hàng quý|hằng năm|hàng năm', 'định kỳ|tháng|quý|năm|tuần'), ('thường xuyên', 'thường xuyên|liên tục|đều'), ('thời gian thực hiện|tiến độ', 'thời gian|tiến độ|hạn|chậm|kịp|xong|quý|năm|đẩy|nhanh|gấp|giục|thúc|khẩn'), ('tạm dừng|chấm dứt|thu hồi', 'dừng|chấm dứt|thu hồi|thôi|bỏ|ngừng'),
    ('đầu tư công', 'đầu tư công|vốn|giải ngân'), ('kinh phí', 'kinh phí|tiền|vốn|ngân sách|chi|nguồn|kp|phí|quỹ|tài chính|tài trợ|đồng|tỷ|triệu'), ('ngân sách', 'ngân sách|tiền|vốn|kinh phí|chi|nguồn|thu|quỹ|NS|NSTW'), ('quy hoạch', 'quy hoạch'), ('giải ngân', 'giải ngân|vốn|tiêu|chi'), ('dịch bệnh', 'dịch|covid|bệnh|virus'),      # đề tài ý gốc không nói tới (đọc QĐ-94: "sửa danh mục" thành "danh mục các dự án đầu tư công")
    ('đất đai', 'đất'), ('bàn giao', 'bàn giao|giao'), ('giải phóng mặt bằng', 'mặt bằng|giải tỏa|GPMB|đất'), ('đấu thầu', 'thầu|mua'), ('ô nhiễm', 'ô nhiễm|môi trường|rác|xả|bẩn|thải'), ('biến đổi khí hậu', 'khí hậu'), ('nâng cao nhận thức', 'nhận thức|hiểu|biết|tuyên truyền|truyền thông|ý thức|giáo dục|quán triệt|phổ biến'), ('chuyển đổi số', 'số|công nghệ|CNTT|dữ liệu|AI')]]
_GIU_VIEC = [('kiểm tra', 'kiểm tra|thanh tra|soát'), ('hỗ trợ', 'hỗ trợ|giúp'), ('xử lý', 'xử lý|giải quyết|chấn chỉnh'), ('báo cáo', 'báo cáo|trình|báo'), ('thanh tra', 'thanh tra'), ('giám sát', 'giám sát|theo dõi'), ('đôn đốc', 'đôn đốc'), ('công khai', 'công khai'), ('tập huấn', 'tập huấn|đào tạo'),      # việc có ở ý gốc → phải còn trong câu viết lại (đo trên 492 cặp của QĐ-89: báo 2, cả 2 đều mất việc thật)
    ('thẩm định', 'thẩm định'), ('phê duyệt', 'duyệt'), ('nghiệm thu', 'nghiệm thu'), ('bàn giao', 'bàn giao'), ('khắc phục', 'khắc phục'), ('điều tra', 'điều tra|xác minh'), ('thăm hỏi', 'thăm'), ('chia buồn', 'chia buồn'), ('tuyên truyền', 'tuyên truyền|truyền thông|thông tin'), ('đình chỉ', 'đình chỉ'), ('tổng hợp', 'tổng hợp'), ('rà soát', 'rà soát'),
    ('thống kê', 'thống kê'), ('phân loại', 'phân loại'), ('kiểm điểm', 'kiểm điểm'), ('khởi công', 'khởi công'), ('khánh thành', 'khánh thành'), ('hướng dẫn', 'hướng dẫn'), ('thu hồi', 'thu hồi'), ('khen thưởng', 'khen'), ('thông quan', 'thông quan'), ('cập nhật', 'cập nhật'), ('giải ngân', 'giải ngân'), ('đấu thầu', 'thầu'), ('lấy ý kiến', 'ý kiến'), ('công bố', 'công bố'), ('tháo gỡ', 'gỡ')]
_CHUNG = re.compile(r'(?<![\wÀ-ỹ])(?:Hội đồng|Tổ công tác|Ban Chỉ đạo|Dự án|Đề án|Kế hoạch|Chương trình|Quyết định|Thông báo|Công điện|Nghị quyết|Quy chế)(?![\wÀ-ỹ])', re.I)
_NHAN_DAU = re.compile(r'^[^:;.]{2,32}:\s+')
_MA_NHAN = re.compile(r'(?:[^\d%:]{0,24}(?<![\wÀ-ỹ]))?(?:KN|KL|B|M|Ý|ý|Việc|việc|Mục|mục|Phần|Bước|Kiến nghị|Kết luận|Khoản|–|a|b)\s?\d{1,2}', re.I)
_KHONG_PHU = re.compile(r'hàng\s+không|không\s+(?:gian|khí|quân|lưu|vận)|(?:hay|có\s+[^,;.]{3,80}?)\s+không(?=\s*[,;.?]|\s*$)|(?:chưa|không)(?=\s*\?)', re.I)
def _so_ten(moi, goc, nen):
    """Số máy viết thêm nhưng là một phần tên đã có trong yêu cầu ("Ban Chỉ đạo 389", "đường cất hạ cánh thứ 3")."""
    ra = set()
    for m in re.finditer(r'([\wÀ-ỹ]+(?:\s+số)?)\s+(\d+)(?![\w/.,]*\d|/)', moi):
        if m[2] not in _so(goc) and re.search(re.escape(m[1]) + r'\s+' + m[2] + r'(?![\w/])', nen, re.I) and not re.match(r'(?:tháng|ngày|năm|trước|đến|từ|là|khoảng|trên|hơn|số)$', m[1], re.I): ra.add(m[2])
    g_ = lambda s: re.sub(r'\s*[-–]\s*', '-', re.sub(r'\s+', ' ', s)).lower()
    for m in re.finditer(r'giai\s+đoạn\s+(\d{4})\s*[-–]\s*(\d{4})', moi, re.I): ra |= {m[1], m[2]} if g_(m[0]) in g_(nen) else set()      # tên dự án ở trích yếu: "… giai đoạn 2021 - 2025"
    return ra
_VIEC_NAO = re.compile(r'(?<![\wÀ-ỹ])(?:rà|soát|làm|lập|xây|sửa|gỡ|tháo|siết|kiểm|xử|lý|giải|quyết|báo|trình|gửi|cấp|giao|nhận|đưa|chuyển|di|dời|chọn|tìm|hướng|dẫn|chỉ|đạo|tổ|chức|triển|khai|thực|hiện|tuyên|truyền|hỗ|trợ|bảo|đảm|bố|trí|theo|dõi|đôn|đốc|phối|hợp|chủ|trì|nghiên|cứu|đề|xuất|hoàn|thiện|thành|ban|hành|tăng|giảm|cắt|đẩy|mở|đóng|dừng|cấm|chống|(?<!quốc )phòng|thu|chi|tính|đánh|giá|công|khai|bố|quản|vận|động|đào|tạo|huy|cung|ứng|khắc|phục|chịu|giữ|ưu|tiên|khuyến|khích|kích|cầu|xúc|tiến)(?![\wÀ-ỹ])', re.I)
def chi_danh_tu(goc):
    """"BQP: đất quốc phòng." – có ai, có chuyện gì, không có động từ: câu viết lại phải thêm một động từ chung thì mới thành câu."""
    for c in re.split(r'(?<=[\wÀ-ỹ)])\.\s+', goc):
        g = re.match(r'[^:;]{3,120}:\s*([^;]+?)\W*$', c)
        if g and len(g[1].split()) <= 6 and not _VIEC_NAO.search(g[1]): return True
    return False
_NGUOI_CHUNG = re.compile(r'^(?:Các\s+bộ,\s+ngành(?:(?:,|\s+và|,\s+và)\s+(?:các\s+)?(?:địa\s+phương|cơ\s+quan|đơn\s+vị))*(?:\s+liên\s+quan)?|Các\s+(?:cơ\s+quan|đơn\s+vị|địa\s+phương)(?:(?:,|\s+và|,\s+và)\s+(?:các\s+)?(?:địa\s+phương|cơ\s+quan|đơn\s+vị|bộ|ngành))*(?:\s+(?:liên\s+quan|chức\s+năng))?|Chính\s+phủ|Cơ\s+quan(?:\s+(?:chủ\s+trì|chức\s+năng|có\s+thẩm\s+quyền|liên\s+quan))?|Bộ,\s+ngành(?:,\s+địa\s+phương)?)\s+(?:cần\s+|phải\s+|có\s+trách\s+nhiệm\s+)?(?=[a-zà-ỹđ])')
def bo_nguoi_la(goc, c):
    """Ý gốc không nói ai làm mà máy tự viết "Các bộ, ngành, địa phương …", "Chính phủ …" ở đầu câu: bỏ, để câu đứng dưới đề mục của nó. (Đọc QĐ-94: việc của doanh nghiệp nước ngoài thành việc của các bộ.)"""
    m = _NGUOI_CHUNG.match(c)
    if not m: return c
    G = goc.lower(); tu = m[0].lower()
    if tu.startswith('chính phủ'): co = re.search(r'(?<!thủ tướng )chính\s+phủ|(?<![\wÀ-ỹ])cp(?![\wÀ-ỹ])', G)
    else: co = re.search(r'(?<![\wÀ-ỹ])(?:bộ|ngành|cơ\s+quan|cq|nơi|các\s+bên|địa\s+phương|đơn\s+vị|ai|mọi|tỉnh|cấp)(?![\wÀ-ỹ])', G)
    if co: return c
    s = c[m.end():]; return s[:1].upper() + s[1:]


def can_hang(goc, A):
    """Mô hình viết thừa hoặc thiếu một dòng thì mọi dòng sau lệch số. So nội dung, xếp lại câu trả lời về đúng ý của nó (giữ thứ tự), chỉ khi cách xếp mới khớp rõ hơn. goc: {k: ý}; A: {k: câu}."""
    w = lambda t: {x for x in re.findall(r'[\wÀ-ỹ]+', t.lower()) if len(x) > 1 or x.isdigit()}
    K, J = sorted(goc), sorted(A); S, W = [w(goc[k]) for k in K], [w(A[j]) for j in J]
    if len(K) < 2 or not J: return A
    d = [[len(s & a) / max(1, len(s)) * .5 + len(s & a) / max(1, len(a)) * .5 for a in W] for s in S]
    cu = sum(d[i][J.index(k)] for i, k in enumerate(K) if k in A); n, m = len(K), len(J); T = [[0.0] * (m + 1) for _ in range(n + 1)]
    for i in range(n):
        for j in range(m): T[i + 1][j + 1] = max(T[i][j + 1], T[i + 1][j], T[i][j] + (d[i][j] if d[i][j] >= .3 else 0))
    if T[n][m] < cu + .6: return A
    i, j, ra = n, m, {}
    while i and j:
        if T[i][j] == T[i - 1][j]: i -= 1
        elif T[i][j] == T[i][j - 1]: j -= 1
        else: ra[K[i - 1]] = A[J[j - 1]]; i -= 1; j -= 1
    return ra


def con_noi(moi):
    """Câu viết lại dùng được nhưng còn lời nói thường: nhờ viết lại lần nữa, vẫn vậy thì chấp nhận."""
    import giong
    return ', '.join(dict.fromkeys(m[0] for m in giong.NOI.finditer(moi)))[:60]
_CHU_NOI = set('các và của cho với để là thì mà ở tại về trong theo được bị phải cần một những này đó ấy bộ ủy ban nhân dân tỉnh thành phố thủ tướng chính phủ'.split())
def ve_mat(goc, moi):
    """Vế của ý gốc (cách nhau bằng dấu chấm phẩy, dấu chấm) hầu như không còn chữ nào trong câu viết lại → vế ấy."""
    tu = lambda s: re.findall(r'[a-zà-ỹđ0-9]+', s.lower()); M = tu(moi); S = set(M); B = set(zip(M, M[1:]))
    for c in re.split(r';\s*|(?<=[\wÀ-ỹ)”"%])\.\s+', goc):
        T = tu(c); C = [t for t in T if t not in _CHU_NOI]
        if len(C) < 6: continue
        BB = [(a, b) for a, b in zip(T, T[1:]) if a not in _CHU_NOI or b not in _CHU_NOI]
        if sum(t in S for t in C) < .62 * len(C) and sum(x in B for x in BB) < .2 * len(BB): return c
    return ''


_DEM_DAU = re.compile(r'(?:đặc\s+biệt\s+(?:là|tại|ở)|nhất\s+là|lồng\s+ghép|đảm\s+bảo|bảo\s+đảm|nhằm|góp\s+phần|từ\s+đó|qua\s+đó|dễ\s+xảy|hướng\s+tới|tạo\s+điều\s+kiện|phù\s+hợp|đáp\s+ứng)(?![\wÀ-ỹ])', re.I)
_DEM_CHUNG = set('các những của cho và với để theo việc công tác thực hiện quy định pháp luật có liên quan nhà nước đơn vị cơ quan bảo đảm nhằm trong tại là được'.split())
def bo_dem(goc, moi):
    """Bỏ vế mô hình tự thêm ở cuối câu ("…, lồng ghép vào các hoạt động ngoại khóa, sinh hoạt tập thể"): mở đầu bằng chữ nối và không có tiếng nào của ý gốc."""
    if re.match(r'\W*(?:Yêu\s+cầu\s+)?(?:là\s+)?vừa\s', goc, re.I): moi = re.sub(r'^(?:(?:Phó\s+)?Thủ\s+tướng\s+Chính\s+phủ\s+)?(?:yêu\s+cầu\s+)?(?:(?:việc|các\s+cơ\s+quan)\s+)?(?:thực\s+hiện\s+|triển\s+khai\s+)?(?:phải\s+)?(?:bảo\s+đảm\s+)?vừa\s', 'Bảo đảm vừa ', moi, flags=re.I)      # "vừa tuân thủ …, vừa không cản trở …"
    tu = lambda s: {w for w in re.findall(r'[\wÀ-ỹ]+', s.lower()) if w not in _DEM_CHUNG and len(w) > 1}; V, d, sau = [], 0, 0
    for i, c in enumerate(moi):
        if c in '([“': sau += 1
        elif c in ')]”': sau -= 1
        elif c in ',;' and sau <= 0 and moi[i + 1:i + 2] == ' ': V.append(moi[d:i]); d = i
    V.append(moi[d:]); G = tu(goc); ra, bo = V[:1], False
    for v in V[1:]:
        x = v.strip(' ,;.'); w = tu(x)
        if w and not w & G and (len(w) >= 2 and _DEM_DAU.match(x) and not (re.match(r'(?:đảm\s+bảo|bảo\s+đảm)', x, re.I) and re.search(r'(?<![\wÀ-ỹ])(?:bảo\s+đảm|đảm\s+bảo|giữ|sớm|đủ|chắc)(?![\wÀ-ỹ])', goc, re.I)) or bo and v[0] == ',' and not re.search(r'\d', x)): bo = True; continue
        bo = False; ra.append(v)
    s = ''.join(ra); return s if s == moi else s.rstrip(' .;,') + ('.' if moi.rstrip().endswith('.') else '')
_LUAT_DUOI = (('Luật Căn cước', 'công dân'), ('Luật Đầu tư', 'công'), ('Luật Đầu tư', 'theo phương thức đối tác công tư'), ('Luật Thi hành án', 'dân sự'), ('Luật Thi hành án', 'hình sự'), ('Bộ luật Tố tụng', 'dân sự'), ('Bộ luật Tố tụng', 'hình sự'), ('Luật Kiểm toán', 'nhà nước'), ('Luật Kiểm toán', 'độc lập'), ('Luật Bảo vệ', 'môi trường'), ('Luật Ngân sách', 'nhà nước'))
def sua_luat(goc, moi):
    """Tên luật chép đúng như đề: "Luật Căn cước" (2023) và "Luật Căn cước công dân" (2014) là hai luật khác nhau, mô hình hay viết thêm hoặc bớt đuôi."""
    for a, e in _LUAT_DUOI:
        du, tran = re.search(re.escape(a) + r'\s+' + e + r'(?![\wÀ-ỹ])', goc), re.search(re.escape(a) + r'(?!\s+' + e + r'(?![\wÀ-ỹ]))(?![\wÀ-ỹ])', goc)
        if tran and not du and a in ('Luật Căn cước', 'Luật Đầu tư'): moi = re.sub(re.escape(a) + r'\s+' + e + r'(?![\wÀ-ỹ])(?!\s+(?:khai|bằng|bố|tác|trình))', a, moi)
        elif du and not tran and not re.search(re.escape(a) + r'\s+' + e, moi): moi = re.sub(re.escape(a) + r'(?![\wÀ-ỹ])', a + ' ' + e, moi)
    return moi
def dat(goc, moi, nen='', muc=''):
    """→ '' nếu câu viết lại dùng được, ngược lại là lý do giữ câu gốc."""
    if not moi: return 'thiếu dòng'
    muc_ = (muc or '').lower()
    if re.fullmatch(r'BỎ[ .]*', moi): return '' if loi_dan.la_dan(goc) else 'máy định bỏ cả ý'
    n = _NHAN.match(goc); goc0 = goc
    if n and _MA_NHAN.fullmatch((n[1] or n[2] or n[3] or '').strip()): goc = goc[n.end():] or goc      # "KN1, …", "Tỉnh, việc 2: …", "KL 3: …"
    if '(1)' in goc: goc, moi, goc0 = (re.sub(r'\((\d)\)\s*', '', x) for x in (goc, moi, goc0))      # thứ tự liệt kê, không phải số liệu
    a, b = len(goc.split()), len(moi.split())
    if b > 2.3 * a + 12: return 'dài quá'
    if b < 0.6 * a: return 'ngắn quá'
    m1 = _SH.sub(lambda m: ' ' if m[0].split(' ngày')[0] in nen and m[0].split(' ngày')[0] not in goc and re.search(r'nghị định|thông tư|quyết định|nghị quyết|công văn|văn bản|tờ trình', goc, re.I) else m[0], moi)      # "nghị định này" viết rõ thành số hiệu đề có cho
    m1 = re.sub(r'(?<![\w/])(\d+)/(?:\d{4}/)?[A-ZĐ][\w&Đ-]*', lambda m: m[1] if m[0] in nen and m[0] not in goc and re.search(r'(?<!\d)' + m[1] + r'(?![\d/])', goc) else m[0], m1)      # "Kế hoạch 119" viết đủ thành "119/KH-BCĐ389"
    m1 = re.sub(r'(\d+[a-z]?/(?:\d{4}/)?[A-ZĐ][\w&Đ-]*)( ngày \d{1,2}/\d{1,2}/\d{4})', lambda m: m[1] if m[0] in nen and m[0] not in goc else m[0], m1)
    nam = re.findall(r'(?<!\d)20\d\d(?!\d)', nen); nam = max(set(nam), key=nam.count) if nam else ''
    if nam and not re.search(r'20\d\d', goc) and re.search(r'(?<![\wÀ-ỹ])năm(?![\wÀ-ỹ])', goc): m1 = m1.replace('năm ' + nam, 'năm')
    m1 = re.sub(r'(?i)covid[\s-]*19', 'covid', m1); moi = re.sub(r'(?i)covid[\s-]*19', 'Covid', moi) if re.search(r'covid(?![\s-]*19)', goc, re.I) else moi
    lech = {x for x in _so(goc) - _so(moi) if not (x in _CHU_SO and re.search(r'(?<![\wÀ-ỹ])' + _CHU_SO[x] + r'(?![\wÀ-ỹ])', moi, re.I))} | (_so(m1) - _so(goc0 + ' ' + muc) - _so_ten(moi, goc, nen))
    if lech: return 'khác con số: ' + ', '.join(sorted(lech))[:60]
    cap = lambda t: {(re.sub(r'\s', '', m[1]), tuple(int(x) for x in re.split(r'/', m[2]))) for m in re.finditer(r'(?<![\w/])(\d+[a-z]?/(?:\d{4}/)?[A-ZĐ][\w&Đ-]*)\s*[,(]?\s*(?:ngày\s+)?(\d{1,2}/\d{1,2}/\d{4})', t)}
    sai = [a for a, b in cap(moi) - cap(goc0) - cap(nen) if any(a == a2 for a2, _ in cap(goc0) | cap(nen))]
    if sai: return 'ghép sai số và ngày: ' + ', '.join(sai)[:60]      # đề: "công điện ngày 09/9/2024, Công điện 96/CĐ-TTg ngày 16/9/2024"; máy gắn số 96 cho cả hai
    if goc.count(';') >= 2:
        v_ = ve_mat(goc, moi)
        if v_: return 'mất vế: ' + v_[:60]
    d_g, d_m = (re.split(r';\s|(?<=[\wÀ-ỹ)”"%])\.\s+', x)[0] for x in (goc, moi)); ph_ = r'(?<![\wÀ-ỹ])(?:cùng|phối\s+hợp|với|kết\s+hợp|chung)(?![\wÀ-ỹ])'
    if ';' in goc and re.search(r'phối\s+hợp\s+với', d_m, re.I) and not re.search(ph_, d_g, re.I) and re.search(ph_, goc[len(d_g):], re.I): return 'đưa việc phối hợp lên trước, ý gốc nói ở vế sau'
    so_ = lambda s: re.findall(r'(?<![\w/])\d{1,5}(?:/\d{4})?[/-][A-ZĐ][\w&Đ-]*', s); cau_ = re.split(r'(?<=[\wÀ-ỹ)”"%])\.\s+', goc); o_ = {}
    for i_, c_ in enumerate(cau_):
        for x_ in so_(c_): o_.setdefault(x_, set()).add(i_)
    if len(cau_) >= 2:                                                               # "Dứt điểm dự án theo NQ 265. Dự án đủ điều kiện áp dụng NQ 170: báo cáo …" không được thành "đủ điều kiện áp dụng NQ 265 và NQ 170 phải báo cáo"
        for m_ in re.finditer(r'(?<![\w/])(\d{1,5}(?:/\d{4})?[/-][A-ZĐ][\w&Đ-]*)(?:\s+ngày\s+[\d/]+)?\s*(?:,|và)\s+(?:(?:Nghị|Chỉ|Công|Quyết|Thông|Kế|Kết|văn)\s+\S+\s+)?(?:số\s+)?(\d{1,5}(?:/\d{4})?[/-][A-ZĐ][\w&Đ-]*)', moi):
            if m_[1] in o_ and m_[2] in o_ and not (o_[m_[1]] & o_[m_[2]]): return f'gộp {m_[1]} với {m_[2]}, ý gốc nói ở hai câu khác nhau'
    la = [x for x in re.findall(r'\d+[a-z]?/(?:\d{4}/)?[A-ZĐ][\w&Đ-]*', moi) if re.sub(r'\s', '', x) not in re.sub(r'\s', '', goc0 + ' ' + nen)]
    if la: return 'số hiệu lạ: ' + ', '.join(la)[:60]
    dem = lambda t: {m[1].lower() for m in re.finditer(r'(?<![\wÀ-ỹ])(hai|ba|bốn|năm|sáu|bảy|tám|chín|mười)\s+(?=(?:vụ|người|cơ sở|doanh nghiệp|địa phương|bộ|tỉnh|xã|dự án|công trình|trường hợp|gia đình|nạn nhân|đơn vị|cơ quan)(?![\wÀ-ỹ]))', t, re.I)}; vs = {v: k for k, v in _CHU_SO.items()}
    sd = [x for x in dem(moi) if not re.search(r'(?<![\wÀ-ỹ])' + x + r'(?![\wÀ-ỹ])', goc, re.I) and vs[x] not in _so(goc)]
    if sd: return 'thêm con số: ' + ', '.join(sd)
    G, M = goc.lower(), moi.lower(); goc_t = re.sub(r'^(?:Phó\s+)?Thủ\s+tướng(?:\s+Chính\s+phủ)?(?=\s+(?:nói|dặn|nêu|yêu\s+cầu|nhấn|cho\s+rằng|nhắc))', ' ', goc); mat = [x for x in _rieng(goc_t) if x.lower() not in M and not chu_tat.da_mo(x, moi)]
    if mat: return 'mất tên: ' + ', '.join(mat)[:60]
    nen = nen.lower(); m2 = _CHUNG.sub(lambda m: ' ' if m[0].lower() in nen else m[0], moi)      # "Hội đồng", "Dự án" mà cả bản giao việc đang nói tới thì không phải thêm tên
    co_tat = {w for w in chu_tat.TAT.findall(goc)}; duoc = lambda x: x.lower() in G or x in _CHO_THEM or bool(re.search(r'(?<![\wÀ-ỹ])' + re.escape(x.lower()) + r'(?![\wÀ-ỹ])', muc_)) or (re.search(r'(?<![\wÀ-ỹ])(?:Tỉnh|tỉnh|Trường|trường|Bộ|Công ty|Dự án|dự án|Đề án|Quy chế|Luật|Kế hoạch|Thành phố|địa phương|này|nói trên|(?:Phó )?Thủ tướng|Chủ tịch|Ủy ban|Hội đồng)(?![\wÀ-ỹ])', goc0) and x.lower() in nen.lower()) or (x == 'Nguyên' and 'tết' in G) or any(chu_tat._dau(x.lower()) in w for w in co_tat)
    cum_nen = {w.lower() for m in re.finditer(r'(?:[' + HOA + r'][\wÀ-ỹ]*\s+(?:[a-zà-ỹđ]+\s+)?){1,6}[' + HOA + r'\d][\wÀ-ỹ]*|[' + HOA + r'][\wÀ-ỹ]*\s+[a-zà-ỹđ]+', moi) if re.sub(r'\s+', ' ', m[0]).lower() in re.sub(r'\s+', ' ', nen) and re.sub(r'\s+', ' ', m[0]).split()[0].lower() in G + ' ' + nen for w in m[0].split()} if nen else set(); duoc0 = duoc; duoc = lambda x: duoc0(x) or x.lower() in cum_nen      # "Hội chợ Mùa Thu 2025" lấy ở trích yếu
    kd = lambda s: ''.join(c for c in unicodedata.normalize('NFD', s.lower().replace('đ', 'd')) if not unicodedata.combining(c)); trang = [kd(x) for x in re.findall(r'[\w-]+(?=\.(?:vn|com|net))', G)]      # "tuoitre.vn" viết thành báo "Tuổi Trẻ"
    them = [x for x in _rieng(_CUM_CHO.sub(' ', m2)) if not duoc(x) and not any(kd(x) in w for w in trang)]
    dau = re.match(r'[' + HOA + r'][\wÀ-ỹ]*(?:\s+[' + HOA + r'][\wÀ-ỹ]*)+', moi); them += [x for x in (dau[0].split() if dau and not _CUM_CHO.match(moi) else []) if not duoc(x)]
    if them: return 'thêm tên: ' + ', '.join(them)[:60]
    g0 = _NHAN_DAU.sub('', goc) if re.match(r'(?:chưa|không)\s+(?:được|đạt|tốt|ổn)\b', goc, re.I) else goc      # nhãn "Chưa được:" bỏ đi thì chữ "chưa" đi theo
    goc_p, g0, moi_p = _KHONG_PHU.sub(' ', goc), _KHONG_PHU.sub(' ', g0), _KHONG_PHU.sub(' ', moi)
    moi_n = re.sub(r'không\s+(?:còn\s+)?cần\s+thiết', 'dư thừa', moi_p) if re.search(r'(?<![\wÀ-ỹ])(?:thừa|rườm\s+rà)(?![\wÀ-ỹ])', goc_p) else moi_p      # "bỏ thủ tục thừa" → "bỏ các thủ tục không cần thiết"
    if {x.lower() for x in _PHU.findall(g0)} - {'chỉ', 'tuyệt đối'} != {x.lower() for x in _PHU.findall(moi_n)} - {'chỉ', 'tuyệt đối'} and not (g0 != goc_p and {x.lower() for x in _PHU.findall(goc_p)} - {'chỉ', 'tuyệt đối'} >= {x.lower() for x in _PHU.findall(moi_n)} - {'chỉ', 'tuyệt đối'} >= {x.lower() for x in _PHU.findall(g0)} - {'chỉ', 'tuyệt đối'}): return 'khác chữ phủ định'
    if any(re.search(x, goc) and not re.search(z, moi) for x, z in do_phu._KQ): return 'mất kết luận'
    mat_y = [a for a, b in ((r'khó(?!\s+(?:lường|đoán|dự\s+báo))', 'khó|thách thức|trở ngại'), ('chậm', 'chậm|trễ|trì trệ|kéo dài'), ('yếu', 'yếu|hạn chế|kém'), ('kém', 'kém|yếu|hạn chế'), ('thiếu', 'thiếu|không đủ|chưa đủ'), ('giảm', 'giảm|hạ|cắt|bớt'), ('tăng', 'tăng|nâng'), ('vượt', 'vượt|quá')) if re.search(r'(?<![\wÀ-ỹ])' + a + r'(?![\wÀ-ỹ])', G) and not re.search(r'(?<![\wÀ-ỹ])(?:' + b + r')(?![\wÀ-ỹ])', M)]
    if mat_y: return 'mất ý: ' + ', '.join(re.sub(r'\(.*', '', x) for x in mat_y)      # "tăng trưởng 2 con số khó" không được thành "đặt mục tiêu 2 con số"
    g_ = re.match(r'(?:[Cc]ùng|[Pp]hối\s+hợp\s+với|[Vv]ới)\s+(?:Bộ\s+|Sở\s+|Ủy ban nhân dân\s+)?([' + HOA + r'][\wÀ-ỹ]*(?:\s+[' + HOA + r'][\wÀ-ỹ]*)*)', goc)
    if g_ and re.match(r'(?:Bộ\s+|Sở\s+|Ủy ban nhân dân\s+(?:tỉnh\s+|thành phố\s+)?)?' + re.escape(g_[1]) + r'(?![\wÀ-ỹ])', moi): return 'đổi người làm: ' + g_[1] + ' chỉ phối hợp'      # "cùng Công Thương chặn hàng giả" dưới đề mục Bộ Y tế không phải việc của Bộ Công Thương
    w = {x for x in do_phu._tieng(goc) if not x.isdigit()}
    if w and len(w & do_phu._tieng(moi)) < 0.55 * len(w): return 'đổi chữ nhiều quá'
    for c in re.split(r'(?<=[^\d.][^\d.])\.\s+|;\s+', goc):                              # từng vế: bỏ rơi hẳn một vế ("Thuế tỉnh: tính, thu tiền …") cũng là bỏ việc
        wc = {x for x in do_phu._tieng(c) if not x.isdigit()}
        if len(wc) >= 4 and len(wc & do_phu._tieng(moi)) < 0.34 * len(wc): return 'mất ý: ' + c.strip()[:60]
    muc = lambda t: {x.lower() for x in re.findall(r'(?<![\wÀ-ỹ])(?<!cái )(trên|hơn|khoảng|gần|dưới|tối đa|tối thiểu|ít nhất|không quá|trước|sau|chậm nhất)\s+(?=(?:ngày\s+)?\d)', t, re.I)}
    moc = lambda t: {(re.sub(r'\s+', ' ', m[1].lower()), re.sub(r'(?<!\d)0', '', m[2])) for m in re.finditer(r'(?<![\wÀ-ỹ])(trong|trước|sau|từ|đến|vào)\s+(?:hết\s+|đầu\s+|cuối\s+)?(?:ngày\s+|tháng\s+|quý\s+|năm\s+)?(?:mùng\s+)?([\dIVX][\d/IVX]*)', t, re.I)}; A, B = moc(goc), moc(moi); doi = [f'{x} {s}' for x, s in A if (x, s) not in B and any(s2 == s and x2 != x for x2, s2 in B)]
    if re.search(r'(?<![\wÀ-ỹ])(?:trong|theo|đúng)\s+thẩm\s+quyền', G) and re.search(r'thuộc\s+thẩm\s+quyền\s+của', M) and 'thuộc thẩm quyền' not in G: return 'đổi ý: đề bảo làm trong thẩm quyền, không phải nói việc thuộc thẩm quyền của ai'
    for v in re.findall(r'(?<![\wÀ-ỹ])(?:phải|cần)\s+([a-zà-ỹđ]+\s+[a-zà-ỹđ]+)', G):          # "phải tiếp thu" không được thành "đã tiếp thu"
        if re.search(r'(?<![\wÀ-ỹ])đã\s+' + re.escape(v) + r'(?![\wÀ-ỹ])', M) and not re.search(r'(?<![\wÀ-ỹ])đã\s+' + re.escape(v), G): return 'đổi ý: đề ghi phải ' + v + ', chưa phải đã làm'
    if re.search(r'(?<![\wÀ-ỹ])ngay(?!\s+(?:cả|từ|tại|trong|sau|khi|trên|ở|đầu|bên|thẳng|gần|dưới))(?![\wÀ-ỹ])', G) and not re.search(r'(?<![\wÀ-ỹ])(?:ngay|khẩn|lập\s+tức|sớm|kịp\s+thời|nhanh|gấp)(?![\wÀ-ỹ])', M): return 'mất chữ "ngay"'
    if re.match(r'\W*thống\s+nhất\s', G) and not re.search(r'thống\s+nhất|quyết\s+định|đồng\s+ý', M): return 'mất chữ "thống nhất": đây là điều đã chốt, không phải tình hình'
    da_ = [v for v in ('tiếp thu', 'giải trình', 'hoàn thiện', 'hoàn thành', 'thống nhất', 'đồng ý', 'phê duyệt', 'ban hành', 'thực hiện', 'xử lý', 'giải quyết', 'khắc phục') if re.search(r'(?<![\wÀ-ỹ])đã\s+(?:cơ\s+bản\s+|được\s+)?' + v, M) and v not in G and not re.search({'hoàn thành': r'xong|đủ|đạt|rồi', 'thực hiện': r'(?<![\wÀ-ỹ])(?:làm|chạy|triển|áp|dùng|đang|đi|thi\s+hành)(?![\wÀ-ỹ])', 'xử lý': r'(?<![\wÀ-ỹ])(?:xử|làm|gỡ|giải)(?![\wÀ-ỹ])', 'giải quyết': r'(?<![\wÀ-ỹ])(?:xử|gỡ|giải)(?![\wÀ-ỹ])', 'khắc phục': r'(?<![\wÀ-ỹ])(?:sửa|gỡ|xử)(?![\wÀ-ỹ])', 'đồng ý': r'(?<![\wÀ-ỹ])(?:cho|duyệt|nhất\s+trí|thuận|chịu)(?![\wÀ-ỹ])', 'phê duyệt': r'duyệt', 'ban hành': r'(?<![\wÀ-ỹ])(?:ra|có|ký)(?![\wÀ-ỹ])', 'thống nhất': r'đồng\s+ý|nhất\s+trí|chung', 'hoàn thiện': r'xong|sửa'}.get(v, r'$^'), G)]
    if re.search(r'(?<![\wÀ-ỹ])(?:đã|xong|rồi)(?![\wÀ-ỹ])', G): da_ = [v for v in da_ if v != 'thực hiện']
    if da_: return 'thêm việc đã làm: ' + ', '.join(da_)      # "Đã có góp ý của Bộ A" không phải "đã tiếp thu góp ý của Bộ A"
    g_ = re.search(r'(?<![\wÀ-ỹ])gửi\s+(?:về\s+)?((?:Bộ|Sở|Cục|Văn phòng|Ủy ban nhân dân)\s+[^,.;\d]{2,24}?)(?=\s+(?:trước|để|tổng|trong|chậm)|[,.;]|$)', goc, re.I)
    if g_ and re.search(r'(?<![\wÀ-ỹ])trình\s+' + re.escape(g_[1].lower()), M) and 'trình ' + g_[1].lower() not in G: return 'đổi ý: đề ghi gửi, không phải trình ' + g_[1]
    lb_ = re.match(r'\s*((?:Thuế|Chi cục|Cục|Phòng|Sở|Công an|Kho bạc|Thanh tra|Trung tâm|Ban|Văn phòng|Công ty|Chủ đầu tư|Nhà thầu|Bảo hiểm|Đài|Báo|Hội(?!\s+(?:nghị|thảo|chợ|đàm))|Tòa án|Viện)(?:\s+[\wÀ-ỹ]+){0,4})\s*(?::|–)\s', goc)
    if lb_ and not all(x in M for x in lb_[1].lower().split()[:2]): return 'mất cơ quan: ' + lb_[1]      # "Thuế tỉnh: tính, thu …" không được thành "Ủy ban nhân dân tỉnh thực hiện …"
    if re.search(r'hộ\s+(?:dân\s+)?tái\s+định\s+cư', G) and re.search(r'(?:đã|được)\s+(?:được\s+)?(?:bố\s+trí\s+)?tái\s+định\s+cư', M) and not re.search(r'(?:đã|được|xong)\s+[^;.]{0,20}tái\s+định\s+cư', G): return 'thêm việc đã làm: tái định cư'      # hộ phải tái định cư, chưa phải đã được tái định cư
    if doi: return 'đổi mốc: đề ghi ' + ', '.join(doi)[:50]      # "trong tháng 6" không được thành "trước tháng 6"
    if muc(goc) - muc(moi): return 'mất chữ: ' + ', '.join(muc(goc) - muc(moi))
    nhe = [a for a, b in (('cố', 'cố|phấn đấu'), ('phấn đấu', 'phấn đấu|cố gắng'), (r'nên(?!\s+(?:phó|thủ|bộ|các|ubnd|ủy|tỉnh|theo|đã|phải|cần|chính|chưa|không|người|dân|doanh|địa|việc|nhiều|mới|đang|còn)(?![\wà-ỹ]))', 'nên|cần|do đó|vì vậy|vì thế'), ('có thể', 'có thể'), ('dự kiến', 'dự kiến'), ('khuyến khích', 'khuyến khích'), ('đề nghị', 'đề nghị')) if re.search(r'(?<![\wÀ-ỹ])' + a + r'(?![\wÀ-ỹ])', G) and not re.search(r'(?<![\wÀ-ỹ])(?:' + b + r')(?![\wÀ-ỹ])', M) and not (a == 'cố' and re.search(r'sự cố|củng cố|cố tình|cố ý|cố vấn', G)) and not (a == 'nên' and re.search(r'nên\s+(?:phải|cần)|trở nên|,\s+nên', G))]
    if nhe: return 'mất mức độ: ' + ', '.join(nhe)      # "cố có ít nhất 02 dự án" không được thành "phải có"
    def trong_ten(m):                                                                 # "Hệ thống đo đạc, báo cáo và thẩm định" là tên lấy ở trích yếu, không phải thêm việc báo cáo
        tr, sa = re.findall(r'[\wÀ-ỹ]+[\s,]*$', moi[:m.start()]), re.findall(r'^[\s,]*[\wÀ-ỹ]+', moi[m.end():]); c = re.sub(r'\s+', ' ', ((tr or [''])[0] + m[0] + (sa or [''])[0]).lower()).strip(); return len(c.split()) >= len(m[0].split()) + 2 and c in re.sub(r'\s+', ' ', nen)
    import chuan_yeu_cau as CY
    goc_v, moi_v = (re.sub(r'(?:Bộ|Sở|Các Bộ:?)\s+(?:' + CY._TB + r')|(?<=, )(?:' + CY._TB + ')', ' ', x) for x in (goc, moi))      # "Bộ Kế hoạch và Đầu tư" không phải là nói chuyện đầu tư
    viec = [m[0] for a, b in _VIEC if (m := a.search(moi_v)) and not b.search(goc_v) and not (m[0].lower() in ('dự án', 'quy hoạch', 'dịch bệnh', 'đầu tư công', 'ngân sách', 'kinh phí', 'giải ngân', 'đất đai', 'chuyển đổi số') and m[0].lower() in nen) and not trong_ten(m)]
    if viec and all(re.match(r'(?:xử\s+lý|giải\s+quyết|thực\s+hiện|triển\s+khai|tổ\s+chức|quản\s+lý|bảo\s+đảm|đảm\s+bảo)$', x, re.I) for x in viec) and chi_danh_tu(goc): viec = []
    ai = [m[0] for m in re.finditer(r'(?<![\wÀ-ỹ])(?:lãnh đạo (?:tỉnh|bộ|thành phố|cơ quan|đơn vị|Chính phủ)|đoàn công tác|đoàn kiểm tra|chủ đầu tư|nhà thầu|cấp ủy)(?![\wÀ-ỹ])', moi, re.I) if m[0].lower() not in G and not (m[0].lower() in muc_ or re.search(r'chủ đầu tư|nhà thầu', m[0], re.I) and m[0].lower() in nen)]
    if re.search(r'(?:ngoài|vượt|quá|không\s+thuộc)\s+(?:quá\s+)?thẩm\s+quyền', G) and not re.search(r'(?:ngoài|vượt|quá|không\s+thuộc)\s+(?:quá\s+)?(?:phạm\s+vi\s+)?thẩm\s+quyền', M): return 'đổi ý: đề ghi việc ngoài thẩm quyền'
    if re.search(r'vượt(?:\s+quá)?\s+thẩm\s+quyền', M) and not re.search(r'vượt|(?:ngoài|quá)\s+thẩm', G): return 'thêm "vượt thẩm quyền", ý gốc không nói'
    if re.search(r'thiếu\s+(?:kinh\s+phí|nguồn|tiền|vốn|ngân\s+sách)', M) and not re.search(r'kinh\s+phí|nguồn|tiền|vốn|ngân\s+sách|(?<![\wÀ-ỹ])kp(?![\wÀ-ỹ])', G): return 'thêm "thiếu kinh phí", ý gốc chỉ nói thiếu'
    if ai: return 'tự thêm người làm: ' + ', '.join(ai) + ' (ý gốc không nói ai thì là người chủ trì)'      # "Trước họp: dự lễ khởi công" không được thành "lãnh đạo tỉnh dự"
    if 'phối hợp với' in M and not re.search(r'phối\s+hợp\s+(?:Kiểm|Ngân|Tập|Tổng|Ủy|Văn|Thanh|Viện|Hội|Hiệp|Liên|Mặt|Đài|Ban|Trung|Đại|Trường|[A-ZĐ]{2,})', goc) and not re.search(r'(?<![\wÀ-ỹ])(?:cùng|chủ trì|đứng đầu|đứng ra|đầu mối|thường trực|phối hợp(?=\s*(?:[.,;]|$|với|các|bộ|sở|công an|gia đình|địa phương|chính quyền|lực lượng|cơ quan|văn|y |tư|tài|quốc))|(?<!đối )(?<!so )(?<!kịp )(?<!phù hợp )với)(?![\wÀ-ỹ])', G): return 'tự thêm việc phối hợp với cơ quan khác, ý gốc không có'
    gn = [m[0] for m in re.finditer(r'(?<![\wÀ-ỹ])(?:tương đối|phần nào|hầu hết|khá(?= (?:tốt|chủ động|nhiều|đầy đủ|kịp)))(?![\wÀ-ỹ])', M) if m[0] not in G]
    if gn: return 'thêm chữ giảm nhẹ: ' + ', '.join(gn)
    if re.search(r'(?<![\wÀ-ỹ])(?:khen(?! thưởng)|biểu dương|hoan nghênh|đánh giá cao|ghi nhận)(?![\wÀ-ỹ])', G) and not re.search(r'khen|biểu dương|hoan nghênh|đánh giá cao|ghi nhận|cảm ơn', M): return 'mất lời khen: phải viết "biểu dương" hoặc "ghi nhận"'
    if re.search(r'(?<![\wÀ-ỹ])(?:phê bình|nhắc nhở|kiểm điểm)(?![\wÀ-ỹ])', G) and not re.search(r'phê bình|nhắc nhở|kiểm điểm|chấn chỉnh', M): return 'mất lời phê bình, nhắc nhở'
    if 'bằng được' in G and not re.search(r'bằng được|bằng mọi|mọi biện pháp|mọi cách|dứt khoát', M): return 'mất mức độ: "bằng được" phải thành "bằng mọi biện pháp"'
    mv = [a for a, b in _GIU_VIEC if re.search(r'(?<![\wÀ-ỹ])' + a + r'(?![\wÀ-ỹ])', G) and not re.search(b, M)]
    if mv: return 'mất việc: ' + ', '.join(mv) + ' (đề có ghi, phải giữ)'
    if re.search(r'(?<![\wÀ-ỹ])làm\s+cơ\s+quan\s+(?:chủ\s+quản|chủ\s+trì|thường\s+trực|đầu\s+mối)', G) and re.search(r'xác\s+định\s+cơ\s+quan', M): return 'đổi ý: đề ghi làm cơ quan ấy, không phải xác định cơ quan nào'
    if 'trực tiếp chỉ đạo của' in M and 'trực tiếp chỉ đạo của' not in G: return 'đổi ý: đề ghi người trực tiếp chỉ đạo là ai thì viết đúng như thế'
    if viec: return 'thêm việc: ' + ', '.join(viec)[:60]
    import dung_than as DT
    if 'ủy ban nhân dân' in M and 'ủy ban nhân dân' not in G and not any(x in goc for x in DT._TINH) and not re.search(r'(?<!thuế )(?<!công an )(?<!sở )(?<!thanh tra )(?<!cấp )(?:tỉnh|địa phương|thành phố|huyện|xã|phường|ubnd)', G): return 'thêm cơ quan: Ủy ban nhân dân'
    cqn = re.match(r'\[?((?:Hiệp hội|Tập đoàn|Tổng công ty|Tỉnh|Thành phố|Bộ|Sở|Ngân hàng|Ủy ban|Văn phòng|Xã|Báo chí)(?:\s+[' + HOA + r'][\wÀ-ỹ]*)*)(?=[\s,]*[\w ]{0,12}\]?\s*[:–-]\s)', goc0)
    if cqn and cqn[1].lower() not in M and not chu_tat.da_mo(cqn[1], moi): return 'mất cơ quan: ' + cqn[1]      # "Hiệp hội – nắm khó khăn …": bỏ nhãn nhưng không được bỏ mất ai làm
    if cqn and (p_ := M.find(cqn[1].lower())) > 8 and re.search(r'(?<![\wÀ-ỹ])(?:của|theo|với|cùng|từ)\s+$', M[:p_]) and not re.match(r'(?:giao|yêu\s+cầu|đề\s+nghị)\s', M): return 'đổi người làm: việc của ' + cqn[1]      # "Bộ Tài chính: khuyến khích cơ quan nhà nước dùng xe xanh" không được thành "Chỉ đạo các cơ quan … theo khuyến khích của Bộ Tài chính"
    ngay_ = lambda s: {tuple(int(x) for x in m) for m in re.findall(r'(?<![\d/])(\d{1,2})/(\d{1,2})/(\d{4})(?!\d)', s)}; co_ = ngay_(goc0) | ngay_(nen); la_ = [x for x in ngay_(moi) if x not in co_ and not re.search(r'(?<![\d/])0?%d\s*/\s*0?%d(?!\d|/)|ngày\s+0?%d\s+tháng\s+0?%d' % (x[0], x[1], x[0], x[1]), goc0)]
    if la_: return 'ngày lạ: ' + ', '.join('/'.join(map(str, x)) for x in la_)      # "xong tháng 01/2025" không được thành "trước ngày 31/1/2025"
    if goc != goc0 and re.search(r'(?:kiến nghị|kết luận|mục|ý|việc)\s+(?:số\s+)?\d{1,2}(?![\d/%])', M) and not re.search(r'(?:kiến nghị|kết luận|mục|ý|việc)\s+(?:số\s+)?\d{1,2}(?![\d/%])', G): return 'chép lại nhãn'
    if re.search(r'[\u3400-\u9fff]|```|\*\*', moi): return 'ký tự lạ'
    return ''


_CO_QUAN = re.compile(r'(?:Chủ tịch|Bộ|Các [Bb]ộ|Các cơ quan|Sở|Ủy ban|Cục|Vụ|Ban|Ngân hàng|Văn phòng|Thanh tra|Công an|Tập đoàn|Tổng công ty|Địa phương|Các tỉnh)')
def _so_lieu(d):
    "Dòng danh mục số liệu (số hóa đơn, mã, ngày): không viết lại."
    w = d.split(); return sum(bool(re.search(r'\d', x)) for x in w) >= 0.3 * len(w) or bool(re.search(r':\s*(?:[\w/.-]*\d[\w/.-]*(?:,\s*|\.?\s*$)){2,}$', d))
def can_viet(d):
    "Dòng cần viết lại: có nội dung, không phải đề mục (kết thúc bằng dấu hai chấm), không phải dòng phần mềm đã đặt đúng chỗ hay danh mục số liệu."
    g = _GACH.sub('', d).strip(); return bool(g) and not (g.endswith(':') and len(g.split()) <= (30 if re.match(r'(?:Đề\s+nghị|Yêu\s+cầu|Giao)\s', g) else 16) and not (len(g.split()) >= 6 and re.search(r'(?<![\wÀ-ỹ])(?:phải|cần|nhớ|lo|ràng|làm\s+(?:cho|sao)|tiếp\s+thu)(?![\wÀ-ỹ])', g))) and not re.match(r'[^:(]{4,60}\(\d{1,2}\)\s*:', g) and len(g.split()) >= 4 and not _BO_QUA.match(_NHAN.sub('', g) if g[:1] == '[' else g) and not _so_lieu(d) and not re.match(r'(?:Ông|Bà|Đồng chí|Đại diện)\s+(?:\[|[' + HOA + r'])[^:]{2,120}:\s', g)
def giai_tat(sinh, y, tat, nen='', ve=''):
    """Hỏi mô hình gốc MỘT lần cho cả yêu cầu: mỗi chữ viết tắt chưa chắc là gì. Chỉ nhận khi chữ cái đầu ghép lại đúng. tat: {chữ tắt: [nghĩa có thể]} → (yêu cầu đã viết đủ, [(chữ tắt, hiểu là)])"""
    if not tat: return y, []
    hoi = 'Đọc bản ghi nhanh' + (f' về việc: {ve.strip()}' if ve.strip() else '') + ' dưới đây.\n\n' + y + '\n\nCho biết mỗi chữ viết tắt sau là viết tắt của cụm từ tiếng Việt nào trong bản ghi này. Mỗi dòng một chữ, đúng dạng "CHỮ = cụm từ đầy đủ". Chữ cái đầu của các tiếng phải ghép lại đúng thành chữ viết tắt. Không chắc thì ghi "CHỮ = ?". Không viết gì thêm.\n' + '\n'.join(f'{w}' + ((lambda c: f', trong câu “{c}”' if c else '')(next((re.sub(r'\s+', ' ', x).strip(' -+')[:130] for x in re.split(r'\n|(?<=[^\d.\s][^\d.\s])[.;]\s', y) if re.search(r'(?<![\wÀ-ỹ])' + w + r'(?![\wÀ-ỹ])', x)), ''))) + (f' (thường gặp: {", ".join(L[:4])})' if L else '') for w, L in tat.items())
    ra = sinh([{'role': 'system', 'content': HE_THONG}, {'role': 'user', 'content': hoi}], 24 * len(tat) + 40); da = []
    for m in re.finditer(r'(?m)^\W*([A-ZĐ]{2,7})(?:,\s*trong\s+câu\s*“[^”\n]*”)?\s*(?:\([^)\n]*\))?\s*(?:=|:|là)\s*[“"]?([^\n“”"?(]{4,60})', ra):
        w, g = m[1], re.sub(r'\s+', ' ', m[2]).strip(' .;,')
        if w not in tat or w in dict(da) or ''.join(chu_tat._dau(x.lower()) for x in g.split()) != w: continue
        da.append((w, g if len(re.findall(r'(?:^|\s)[A-ZĐÀ-Ỹ]', g)) >= 2 and g.lower() not in tat[w] else g.lower()))
    import chuan_yeu_cau as CY
    ten = {('bộ ' + x).lower(): 'Bộ ' + x for x in [*CY.BO.values(), 'Chính trị']}; da = [(w, ten.get(g.lower(), g)) for w, g in da]      # "BCT" hiểu là "bộ công thương": viết hoa đúng tên
    for w, g in da:
        def f(m, g=g):
            d = y2[:m.start()].split('\n')[-1]; return g[0].upper() + g[1:] if not d.strip(' -–+•*') or re.search(r'[.!?:]\s*$', d) else g
        y2 = y; y = re.sub(r'(?<![\wÀ-ỹ/&.-])' + w + r'(?![\wÀ-ỹ/&]|-[A-ZĐ])', f, y2)
    return y, da
def _hai_ca(L):
    """Mỗi luật viết bằng chữ thường, tự sinh thêm bản viết hoa đầu câu."""
    ra = []
    def hoa(a):                                                                      # mẫu mở đầu bằng một nhóm "(x|y)" hoặc "(?:x )?z" thì viết hoa từng khả năng
        if a[0] != '(': return a if a.startswith('(?') else a[:1].upper() + a[1:]
        if re.match(r'\(\?[<!=]', a): i = a.index(')') + 1; return a[:i] + hoa(a[i:])
        s = i = 0
        for i, x in enumerate(a):
            s += (x == '(') - (x == ')')
            if not s: break
        dau = '(?:' if a.startswith('(?:') else '('; trong, sau, V, s, nay = a[len(dau):i], a[i + 1:], [], 0, ''
        for x in trong:
            s += (x == '(') - (x == ')')
            if x == '|' and not s: V.append(nay); nay = ''
            else: nay += x
        nhom = dau + '|'.join(hoa(v) if v else v for v in V + [nay]) + ')'
        return f'(?:{nhom}{sau[1:]}|{hoa(sau[1:])})' if sau.startswith('?') else nhom + sau
    for a, b in L: ra += [(r'(?<![\wÀ-ỹ])' + a, b), (r'(?<![\wÀ-ỹ])' + hoa(a), b[:1].upper() + b[1:])]
    return ra
_T102 = _hai_ca((      # QĐ-102: chữ nói thường còn sót ở bộ G, H. Chỉ thay chữ cùng nghĩa, không thêm ý. Chữ cái đầu của mẫu phải là chữ thường.
    (r'làm\s+xong\s*,', 'sau khi hoàn thành,'), (r'làm\s+(?:việc\s+)?gấp\s+với(?=\s)', 'khẩn trương làm việc với'), (r'chịu\s+nghe(?=\s)', 'lắng nghe'), (r'xoay\s+hẳn\s+về(?=\s)', 'chuyển hẳn về'),
    (r'(viết|nêu|làm|chỉ)\s+rõ\s+(hơn\s+nữa\s+|hơn\s+)?([^,;.:]{3,40}?)\s+được\s+gì,\s+vướng\s+gì', r'\1 rõ \2kết quả đạt được, vướng mắc của \3'), (r'(khoa\s+học(?:\s+và)?\s+công\s+nghệ|công\s+nghệ|chuyển\s+đổi\s+số)\s+đi\s+((?:rất|quá)\s+)?(nhanh|mạnh)', r'\1 phát triển \2\3'),
    (r'lo\s+(?=phần\s)', 'phụ trách '), (r'lo\s+(?=(?:cứu\s+chữa|chữa\s+trị|cấp\s+cứu|hậu\s+sự))', 'tổ chức '), (r'lo\s+(?=(?:chỗ\s+ở|nơi\s+ở))', 'bố trí '), (r'lo\s+(?=(?:môi\s+trường|thể\s+chế|hạ\s+tầng|nguồn|kinh\s+phí|nhân\s+lực|thuốc|vật\s+tư|an\s+toàn|đời\s+sống))', 'bảo đảm '),
    (r'sửa\s+tiếp(?=\s)', 'tiếp tục chỉnh sửa'), (r'làm\s+(?=(?:chương\s+trình|kế\s+hoạch|đề\s+án|quy\s+hoạch|dự\s+thảo)\s)', 'xây dựng '), (r'làm\s+(?=(?:báo\s+cáo|hồ\s+sơ|tờ\s+trình)(?:\s|[,.;]))', 'lập '), (r'lên\s+(?=(?:kế\s+hoạch|phương\s+án)(?:\s|[,.;]))', 'xây dựng '),
    (r'tháo\s+gỡ\s+cho\s+xong(?=\s|[,.;])', 'tháo gỡ dứt điểm'), (r'(?<!áo )gỡ\s+cho\s+xong(?=\s|[,.;])', 'tháo gỡ dứt điểm'), (r'(xử\s+lý|giải\s+quyết|khắc\s+phục)\s+cho\s+xong', r'\1 dứt điểm'), (r'chủ\s+động\s+tự\s+đứng\s+ra(?=\s)', 'chủ động'), (r'những\s+(?:điều|cái)\s+(?=[^,;.:]{2,60}?\s(?:đề\s+xuất|kiến\s+nghị|đề\s+nghị))', 'các nội dung '),
    (r'do\s+chính\s+([^,;.:]{3,70}?)\s+có\s+quyền\s+quyết(?:\s+định)?(?=\s*[,.;]|$)', r'thuộc thẩm quyền quyết định của chính \1'), (r'khớp\s+(?:với\s+)?(?=(?:quy\s+hoạch|kế\s+hoạch|quy\s+định|thực\s+tế|các\s+luật|luật))', 'phù hợp với '), (r'nối\s+(?=đồng\s+bộ)', 'kết nối '), (r'nối\s+(?=đầu\s+ra)', 'kết nối '),
    (r'(?:gộp|gom|làm)\s+số\s+liệu(?=\s|[,.;])', 'tổng hợp số liệu'), (r'gặp\s+khó(?!\s+khăn)(?![\wÀ-ỹ])', 'gặp khó khăn'), (r'hàng\s+đến\s+vụ(?=\s+(?:bị|ùn|không|khó))', 'hàng đến vụ thu hoạch'), (r'đứng\s+đầu\s+mối', 'làm đầu mối'), (r'đi\s+đúng\s+đích(?=\s)', 'đúng mục tiêu'),
    (r'luật\s+ra\s+rồi(?=\s)', 'luật sau khi ban hành'), (r'dùng\s+được\s+lâu(?!\s+dài)', 'áp dụng được lâu dài'), (r'nhấn\s+vào(?=\s)', 'chú trọng'), (r'tìm\s+cho\s+(?:hết|đủ)(?=\s)', 'xác định đầy đủ'), (r'(bổ\s+sung|kê\s+khai|kê|rà\s+soát|nêu|ghi|báo\s+cáo|chuẩn\s+bị|thực\s+hiện)\s+cho\s+(?:hết|đủ)(?=\s|[,.;])', r'\1 đầy đủ'),
    (r'(?<!đề )(?<!Đề )(?<!vào )(?<!phát )ra\s+gấp\s+(?=(?:nghị\s+quyết|quyết\s+định|văn\s+bản|thông\s+tư|nghị\s+định|chỉ\s+thị|công\s+điện|Nghị|Quyết|Thông|Chỉ)\s)', 'khẩn trương ban hành '), (r'(?<=vừa )ra\s+(?=(?:Nghị\s+quyết|Quyết\s+định|Thông\s+tư|Nghị\s+định|Chỉ\s+thị|Công\s+điện|văn\s+bản)\s)', 'ban hành '),
    (r'kịp\s+chỉnh(?=\s)', 'kịp thời chỉnh'), (r'chỉnh\s+(?=dự\s+thảo)', 'chỉnh lý '), (r'phần\s+đông\s+(?=ý\s+kiến)', 'đa số '), (r'cho\s+khớp(?:\s+với)?(?=\s)', 'cho phù hợp với'), (r'đọc\s+kỹ(?=\s)', 'nghiên cứu kỹ'), (r'tập\s+trung\s+làm(?=\s*[,.;])', 'tập trung thực hiện'), (r'nói\s+trên(?=\s*[,.;]|\s|$)', 'nêu trên'), (r'phần\s+(?=quản\s+lý\s+nhà\s+nước\s+của\s+mình)', 'phạm vi '),
    (r'vì\s+(?:đợi|chờ)\s+(?=hướng\s+dẫn)', 'do chờ '), (r'lộ\s+ra\s+(?=(?:một\s+số|nhiều|những|các)\s)', 'bộc lộ '), (r'làm\s+(?=(?:cai\s+nghiện|tiêm\s+chủng|xét\s+nghiệm)\s)', 'tổ chức '), (r'làm\s+(?=dịch\s+vụ\s)', 'cung cấp '), (r'làm\s+đủ\s+(?=(?:những|các|mọi)\s)', 'thực hiện đầy đủ '), (r'tử\s+tế(?=\s*[,.;])', 'chu đáo'), (r'cả\s+(?:về\s+)?vật\s+chất\s+lẫn\s+tinh\s+thần', 'cả về vật chất và tinh thần'),
    (r'sớm\s+yên\s+(?:ổn\s+)?cuộc\s+sống', 'sớm ổn định cuộc sống'), (r'chỉ\s+cho\s+(?:người\s+)?dân\s+(?=cách\s)', 'hướng dẫn người dân '), (r'vì\s+sắp\s+(?:vào\s+)?(?:mùa\s+)?nắng\s+nóng', 'do sắp vào thời kỳ nắng nóng'), (r'làm\s+tiếp,\s+làm\s+mạnh(?=\s*,|\s)', 'tiếp tục thực hiện, thực hiện mạnh mẽ'), (r'làm\s+mạnh(?=\s*[,.;]|\s+(?:việc|các|hơn))', 'thực hiện mạnh mẽ'), (r'kết\s+quả\s+thật(?=\s|[,.;])', 'kết quả thực chất'),
    (r'quyết\s+(?=(?:ngay|sớm)\s+(?:việc|các|những))', 'quyết định '), (r'tới\s+tay\s+(?:người\s+)?dân', 'đến tay người dân'), (r'lệnh\s+cho(?=\s+(?:các|đơn|lực|Bộ|Quân|Công))', 'chỉ đạo'), (r'trực\s+xe,\s+trực\s+người(?=\s)', 'bố trí phương tiện, nhân lực trực'), (r'chở(?=\s*,|\s+(?:hàng|và\s+giao|đến|tới)|\s*[.;])', 'vận chuyển'), (r'đưa\s+quân,\s+(?:đưa\s+)?phương\s+tiện\s+(?:vào\s+)?(?=(?:chở|vận\s+chuyển))', 'huy động lực lượng, phương tiện '),
    (r'của\s+dân(?=\s+(?:bị|và|ở|tại|vùng|trong)(?:\s)|\s*[,.;]|$)', 'của người dân'), (r'dân\s+vùng(?=\s)', 'người dân vùng'), (r'đúng\s+mục\s+đích,\s+đúng\s+người(?=\s*[,.;])', 'đúng mục đích, đúng đối tượng'), (r'(?<!sử )(?<!Sử )(?<!tiêu )(?<!người )dùng\s+(?=(?:có\s+hiệu\s+quả|hiệu\s+quả|hàng|ngân\s+sách|kinh\s+phí|tiền|nguồn|đất|vốn)(?:\s|[,.;]))', 'sử dụng '),
    (r'nhìn\s+(?=chiến\s+lược)', 'tầm nhìn '), (r'nghĩ\s+mới\s+và\s+làm\s+mới', 'đổi mới suy nghĩ và cách làm'), (r'bắt\s+tay\s+ngay\s+vào\s+(?:việc\s+)?(?:thực\s+hiện|làm)', 'triển khai thực hiện ngay'), (r'bắt\s+tay\s+ngay\s+vào(?=\s)', 'triển khai ngay việc'), (r'thay\s+đổi\s+ra\s+sao', 'thay đổi như thế nào'), (r'bùng\s+dịch', 'bùng phát dịch'), (r'mà\s+bùng\s+là\s+lây\s+nhanh', 'khi bùng phát thì lây lan nhanh'), (r'có\s+ca\s+chỉ\s+điểm\s+là(?=\s)', 'khi có ca chỉ điểm thì'), (r'nhanh\s+hết\s+mức', 'nhanh nhất có thể'),
    (r'mỗi\s+nơi\s+hiểu\s+một\s+(?:kiểu|cách)', 'cách hiểu chưa thống nhất giữa các nơi'), (r'vướng\s+mắc\s+thì\s+nhiều', 'có nhiều vướng mắc'), (r'đã\s+cho\s+làm(?=\s)', 'đã cho phép thực hiện'), (r'làm\s+cả\s+ngày\s+cả\s+đêm', 'hoạt động cả ngày lẫn đêm'), (r'hút\s+xong\s+thì(?=\s)', 'sau khi hút thì'), (r'(\d+)\s+tiếng(?=\s+(?:về|đồng|để)|\s*[,.;])', r'\1 giờ'), (r'xác\s+minh\s+thực\s+hư\s+(?:của\s+)?', 'xác minh tính xác thực của '),
    (r'làm\s+nhanh\s+việc(?=\s)', 'khẩn trương thực hiện việc'), (r'(?:tới|đến)\s+lúc(?=\s)', 'đến khi'), (r'dịch\s+dịu\s+xuống', 'dịch lắng xuống'), (r'(?:làm\s+)?theo\s+hết\s+(?=(?:các\s+)?quy\s+định)', 'tuân thủ đầy đủ '), (r'tự\s+trả\s+(?=(?:chi\s+phí|tiền|kinh\s+phí))', 'tự chi trả '), (r'góp\s+vào(?=\s+(?:chuyển|phát|xây|thực|việc))', 'góp phần vào'), (r'truy\s+vấn\s+ra\s+hết(?=\s)', 'truy vấn toàn bộ'),
    (r'đang\s+vướng(?!\s+mắc)(?![\wÀ-ỹ])', 'đang vướng mắc'), (r'chốt\s+(?:chung\s+)?(?=(?:phần|phương\s+án|nội\s+dung|số\s+liệu|danh\s+sách)\s)', 'thống nhất '), (r'xong\s+mới\s+sửa(?=\s)', 'sau đó mới chỉnh sửa'), (r'để\s+xong\s+việc(?![\wÀ-ỹ])', 'để hoàn thành công việc'), (r'để\s+xong\s+(?=(?:hồ\s+sơ|thủ\s+tục|các))', 'để hoàn thành '),
    (r'đúng\s+luật(?=\s*[,.;]|$)', 'đúng quy định của pháp luật'), (r'theo\s+luật(?=\s+(?:cả|và|đối\s+với)\s)', 'theo quy định của pháp luật'), (r'chiếu\s+theo\s+luật(?=\s*,|\s)', 'theo quy định của pháp luật'), (r'(điều\s+tra|làm)\s+(ngay\s+|rõ\s+)?vì\s+sao\s+(?:lại\s+)?(?=(?:cháy|sập|xảy|chậm))', r'\1 \2nguyên nhân '), (r'tổ\s+chức\s+nào,\s+cá\s+nhân\s+nào\s+phải(?=\s+chịu\s+trách\s+nhiệm)', 'tổ chức, cá nhân phải'),
    (r'phải\s+hợp\s+(?:với\s+)?(?=(?:bối\s+cảnh|thực\s+tế|tình\s+hình|điều\s+kiện|xu\s+thế))', 'phải phù hợp với '), (r'bám\s+(?=(?:văn\s+kiện|[Nn]ghị\s+quyết|quy\s+hoạch|kế\s+hoạch|mục\s+tiêu|quy\s+định)(?:\s|[,.;]))', 'bám sát '), (r'làm\s+cho\s+hoàn\s+chỉnh(?=\s)', 'hoàn chỉnh'), (r'phải\s+có\s+luôn(?=\s)', 'phải có cả'),
    (r'tiến\s+độ\s+(?:tới|đến)\s+đâu(?=\s*[,.;])', 'tiến độ thực hiện'), (r'nghiên\s+cứu\s+(?:ra|được)\s+(?:kết\s+quả\s+)?gì(?=\s*[,.;])', 'kết quả nghiên cứu'), (r'chuẩn\s+bị\s+đầu\s+tư\s+(?:thế\s+nào|ra\s+sao|(?:tới|đến)\s+đâu)', 'tình hình chuẩn bị đầu tư'), (r'giúp\s+(?=gia\s+đình\s+(?:nạn\s+nhân|người|các))', 'giúp đỡ '), (r'để\s+cả\s+(?=tuyến\s)', 'để toàn '), (r'làm\s+khẩn(?:\s+trương)?(?=\s*[,.;])', 'thực hiện khẩn trương'), (r'hoàn\s+thành\s+luôn(?=\s)', 'hoàn thành ngay'), (r'xin\s+(?=(?:điều\s+chỉnh|gia\s+hạn|bổ\s+sung|chuyển|cấp|giao|phê\s+duyệt|miễn|giảm|hỗ\s+trợ)\s)', 'đề nghị '), (r'phải\s+giữ\s+được\s*:', 'phải bảo đảm:'), (r'khâu\s+thực\s+hiện\s+chặt\s+hơn', 'khâu thực hiện chặt chẽ hơn'),
)) + [(r'(?<![\wÀ-ỹ])([Cc]ông\s+bố|[Rr]à\s+soát|[Bb]an\s+hành|[Xx]ây\s+dựng|[Tt]riển\s+khai|[Tt]hực\s+hiện|[Bb]áo\s+cáo|[Xx]ử\s+lý|[Kk]iểm\s+tra)\s+gấp(?=\s|[,.;])', lambda m: ('Khẩn trương ' if m[1][0].isupper() else 'khẩn trương ') + m[1][0].lower() + m[1][1:]), (r'(?<=Nông nghiệp và Phát triển )Nông\s+thôn', 'nông thôn'), (r'^Khen(?:\s+ngợi)?\s+(?!thưởng)', 'Biểu dương '), (r'(?<=ghi nhận và )khen\s+(?!thưởng)', 'biểu dương '), (r'^Làm\s+(?=(?:trong\s+thẩm|đúng\s|theo\s)(?!hết))', 'Thực hiện '), (r'^Làm\s+(?=nghĩa\s+vụ\s)', 'Thực hiện '), (r'^Chọn\s+([^,;.:]{2,24}?)\s+là\s+(?=hệ\s+thống\s)', r'Khi chọn \1, ')]
_THO = [(re.compile(a), b) for a, b in (*_T102,
    (r'(?<![\wÀ-ỹ])([Cc])hỗ\s+nào(?=\s)', lambda m: 'Nơi nào' if m[1] == 'C' else 'nơi nào'), (r'(?<![\wÀ-ỹ])có\s+cách(?=\s+(?:chấn|khắc|xử|giải|tháo|làm|phòng))', 'có biện pháp'), (r'(?<=chấn chỉnh, )sửa(?=\s*[.;,]|$)', 'khắc phục'),
    # QĐ-101: thêm các chữ hai người đọc ở QĐ-100 chê là giọng nói
    (r'(?<![\wÀ-ỹ])((?:[Pp]hối\s+hợp|[Gg]iám\s+sát|[Kk]iểm\s+soát|[Qq]uản\s+lý|[Tt]heo\s+dõi))\s+chặt(?!\s+chẽ)(?![\wÀ-ỹ])', r'\1 chặt chẽ'),
    (r'(?<![\wÀ-ỹ])((?:[Vv]ận\s+động|[Hh]ướng\s+dẫn|[Gg]iúp|[Đđ]ể|[Cc]ho|[Vv]ới|[Tt]ới|[Tt]uyên\s+truyền|[Pp]hục\s+vụ))\s+dân(?!\s+(?:tộc|số|sự|cư|sinh|chủ|dụng|vận|quân|phố|lập|nghèo|di\s+cư|tị|nguyện|làng|tình|trí|ca|gian|phòng))(?![\wÀ-ỹ])', r'\1 người dân'),
    (r'(?<![\wÀ-ỹ])theo\s+luật(?=\s*[.,;]|$)', 'theo quy định của pháp luật'),
    (r'(?<![\wÀ-ỹ])(?<!thành )(?<!Thành )(?<!độc )(?<!xác )(?<!thiết )([Ll])ập\s+(?=(?:[Tt]ổ|[Bb]an|[Đđ]oàn|[Hh]ội\s+đồng)\s)', lambda m: 'Thành lập ' if m[1] == 'L' else 'thành lập '),
    (r'(?<![\wÀ-ỹ])kéo\s+((?:số\s+)?(?:ca\s+)?(?:tử\s+vong|ca\s+mắc|tai\s+nạn|chi\s+phí)[^,;.]{0,30}?)\s+xuống\s+(?:mức\s+)?thấp\s+nhất', r'giảm \1 xuống mức thấp nhất'), (r'(?<=không )bó\s+trong(?=\s)', 'bó hẹp trong'),
    (r'(?<![\wÀ-ỹ])cho\s+hợp\s+(?:với\s+)?(?=(?:thực\s+tế|thực\s+tiễn|điều\s+kiện|tình\s+hình|quy\s+định))', 'cho phù hợp với '), (r'(?<=thực tế )(?=(?:cơ\s+quan|đơn\s+vị|địa\s+phương)\s+mình)', 'của '), (r'(?<![\wÀ-ỹ])([Tt])ừ\s+lúc(?=\s)', r'\1ừ khi'),
    (r'(?<![\wÀ-ỹ])([Xx])ây\s+(?=(?:môi\s+trường|nông\s+thôn|đời\s+sống|lực\s+lượng|phương\s+án|kế\s+hoạch|dự\s+thảo|chính\s+sách)\s)', r'\1ây dựng '), (r'(?<![\wÀ-ỹ])([Dd])ồn\s+sức(?=\s)', lambda m: 'Tập trung' if m[1] == 'D' else 'tập trung'),
    (r'(?<![\wÀ-ỹ])([Ll])àm\s+gấp(?=\s)', lambda m: 'Khẩn trương thực hiện' if m[1] == 'L' else 'khẩn trương thực hiện'), (r'(?<![\wÀ-ỹ])([Hh])oàn\s+thiện\s+gấp(?=\s)', lambda m: ('K' if m[1] == 'H' else 'k') + 'hẩn trương hoàn thiện'), (r'(?<![\wÀ-ỹ])làm\s+(?=kiên\s+trì)', 'thực hiện '), (r'(?<![\wÀ-ỹ])nảy\s+ra(?=\s+(?:nhiều|những|các|thêm))', 'nảy sinh'),
    (r'(?<![\wÀ-ỹ])(?:khi\s+)?thấy\s+(ổ\s+dịch|vi\s+phạm|sai\s+phạm|dấu\s+hiệu\s+[^,;.]{3,30}?)\s+là\s+(?=[a-zà-ỹ])', r'khi phát hiện \1 thì '), (r'(?<=và )có\s+(dấu\s+hiệu\s+[^,;.]{2,20}?)\s+là\s+(?=đến|báo|đi)', r'khi có \1 thì '),
    (r'(?<=: )đủ\s+(?=(?:kinh\s+phí|nguồn|thuốc|vật\s+tư|phương\s+tiện|nhân\s+lực))', 'bảo đảm đủ '), (r'(?<=[Cc]hủ động )đủ\s+(?=(?:kinh\s+phí|nguồn|thuốc|vật\s+tư|phương\s+tiện|nhân\s+lực))', 'bảo đảm đủ '), (r'(?<![\wÀ-ỹ])ai\s+vi\s+phạm\s+thì(?=\s)', 'trường hợp vi phạm thì'), (r'(?<=[;,] )cùng\s+(?=cơ\s+quan\s)', 'phối hợp với '),
    # QĐ-100: giữ nguyên câu người soạn thì phải tự thay được nhiều chữ nói thường hơn. Chỉ thay chữ cùng nghĩa, không thêm ý.
    (r'(?<=\s)ở\s+(?=(?:Nghị\s+quyết|Quyết\s+định|Chỉ\s+thị|Kế\s+hoạch|Luật|Thông\s+tư|Nghị\s+định)\s)', 'tại '), (r'(?<![\wÀ-ỹ])(?<!nhà )(?<!đất )(?<!khu )(?<!nơi )(?<!chỗ )(?<!Nhà )(?<!Đất )(?<!Khu )(?<!đang )(?<!vẫn )(?<!còn )(?<!sống )(?<!tạm )ở\s+(?=(?:tỉnh|thành\s+phố|quận|huyện|xã(?!\s+hội)|phường|đặc\s+khu|một\s+số\s+(?:tỉnh|địa\s+phương|nơi)|các\s+(?:tỉnh|địa\s+phương|huyện|xã))(?![\wÀ-ỹ]))', 'tại '),
    (r'(?<![\wÀ-ỹ])(?:chỗ|điểm)\s+vướng(?!\s+mắc)(?![\wÀ-ỹ])', 'vướng mắc'), (r'(?<![\wÀ-ỹ])tìm\s+ra\s+(?=(?:chỗ|điểm|cái)?\s*vướng)', 'xác định '), (r'(?<![\wÀ-ỹ])([Vv])ướng\s+ở\s+cấp\s+nào\s+thì\s+đề\s+xuất\s+cấp\s+đó\s+(?:tháo\s+)?gỡ', r'\1ướng mắc ở cấp nào thì đề xuất cấp đó tháo gỡ'), (r'(?<![\wÀ-ỹ])(?<!tháo )(?<!Tháo )gỡ(?=\s*[.,;]|$)', 'tháo gỡ'),
    (r'(?<![\wÀ-ỹ])([Bb])ám\s+(?=(?:thực\s+tiễn|thực\s+tế|địa\s+bàn|cơ\s+sở|tiến\s+độ|chỉ\s+đạo))', r'\1ám sát '), (r'(?<![\wÀ-ỹ])(điều\s+phối|cung\s+cấp|cung\s+ứng|xử\s+lý|giải\s+quyết|báo\s+cáo|đáp\s+ứng)\s+kịp(?=\s*,)', r'\1 kịp thời'),
    (r'(?<=[\wÀ-ỹ])(?<!\d)(?<!bao)(?<!mấy)\s+giờ\s+(?=(?:mạnh|yếu|đã|vẫn|còn)\s)', ' hiện nay '), (r'(?<![\wÀ-ỹ])2\s+(?=(?:khối|bên|nhóm|nước)\s)', 'hai '), (r'(?<![\wÀ-ỹ])dính\s+(?:vào\s+)?(?:chuyện|việc)(?=\s)', 'liên quan đến việc'), (r'(?<![\wÀ-ỹ])dính\s+(?:vào\s+)?(?=(?:tình\s+trạng|hành\s+vi)\s)', 'liên quan đến '), (r'(?<=[Cc]hủ trì)\s+(?:và\s+)?(?=phối\s+hợp\s+(?:với|cùng)\s)', ', '), (r'(?<=gỡ )khó(?!\s+khăn)(?![\wÀ-ỹ])', 'khó khăn'), (r'(?<![\wÀ-ỹ])xông\s+vào(?=\s+(?:nghiên|làm|sản|chuyển))', 'tích cực tham gia'), (r'(?:(?<=^)|(?<=[;,:.] ))([Xx])ong(?=\s+trước\s+(?:ngày|tháng|quý))', lambda m: 'Hoàn thành' if m[1] == 'X' else 'hoàn thành'), (r'(?<![\wÀ-ỹ])cho\s+dân\s+tiện\s+đi(?:\s+lại)?', 'để người dân đi lại thuận tiện'), (r'(?<=nêu )vụ(?=\s+(?:ùn\s+tắc|quá\s+tải|thiếu|chậm))', 'tình trạng'),
    (r'(?<![\wÀ-ỹ])chăm\s+người\s+nhà', 'chăm sóc người thân'), (r'(?<=đang )lo\s+(?=khắc\s+phục)', 'tập trung '), (r'(?<![\wÀ-ỹ])([Ll])àm\s+cho\s+xong(?=\s)', lambda m: 'Hoàn thành' if m[1] == 'L' else 'hoàn thành'), (r',?\s+xin\s+(?=được\s+(?:làm|giao|phép)\s)', ' đề nghị '), (r'(?<=để )câu\s+tương\s+tác,\s+(?:câu\s+)?lượt\s+xem', 'thu hút tương tác, lượt xem'),
    (r'(?<![\wÀ-ỹ])([Dd])ứt\s+hẳn(?=\s)', lambda m: 'Chấm dứt' if m[1] == 'D' else 'chấm dứt'), (r'(?:(?<=^)|(?<=[.;:] ))([Cc])ho\s+(?=kiểm\s+điểm\s)', lambda m: 'Tổ chức ' if m[1] == 'C' else 'tổ chức '), (r'(?<![\wÀ-ỹ])đang\s+tính\s+(?=(?:hợp\s+tác|đầu\s+tư|sửa|mở|xây|bỏ|làm)\s)', 'đang xem xét '),
    (r'(?<=[\wÀ-ỹ] )mảng\s+này(?![\wÀ-ỹ])', 'lĩnh vực này'), (r'(?<=quản lý )chặt\s+hơn(?![\wÀ-ỹ])', 'chặt chẽ hơn'), (r'(?<![\wÀ-ỹ])([Hh])út\s+(?=(?:vốn|đầu\s+tư|khách|nhân\s+lực|doanh\s+nghiệp)\s)', lambda m: 'Thu hút ' if m[1] == 'H' else 'thu hút '), (r'(?<=[Tt]hu )thu\s+hút', 'hút'),
    (r'(?<![\wÀ-ỹ])([Pp])hối\s+hợp\s+(?=(?:chính\s+quyền|địa\s+phương|các\s+(?:bộ|cơ\s+quan|đơn\s+vị|địa\s+phương|tỉnh|sở|ngành|lực\s+lượng))(?![\wÀ-ỹ]))', r'\1hối hợp với '), (r'(?<![\wÀ-ỹ])xuống\s+tận\s+(?=(?:công\s+trình|công\s+trường|cơ\s+sở|hiện\s+trường|địa\s+phương|nơi))', 'trực tiếp đến '), (r'(?<=;\s)nguyên\s+nhân\s+thì\s+nhiều', 'có nhiều nguyên nhân'),
    (r'(?<![\wÀ-ỹ])làm\s+các\s+việc\s+(?=(?:Chính\s+phủ|Thủ\s+tướng|Phó\s+Thủ\s+tướng|được)\s)', 'thực hiện các việc '), (r'(?<![\wÀ-ỹ])([Ll])àm\s+tốt\s+(?=nhiệm\s+vụ)', lambda m: 'Thực hiện tốt ' if m[1] == 'L' else 'thực hiện tốt '), (r'(?<=[Kk]hẩn trương )lắp\s+(?=camera|biển|đèn)', 'lắp đặt '),
    (r',?\s*((?:địa\s+phương|tỉnh|xã|huyện|dân|cơ\s+sở)(?:\s+nào)?)\s+(?:đề\s+nghị|yêu\s+cầu|gọi|cần)\s+là\s+(?:đi|có|làm|đến)(?:\s+ngay)?(?=\s*(?:[.;,]|$))', r', sẵn sàng tham gia ngay khi \1 đề nghị'),
    (r'(?<![\wÀ-ỹ])([Ll])àm\s+xong(?![\wÀ-ỹ])', lambda m: 'Hoàn thành' if m[1] == 'L' else 'hoàn thành'),
    (r'(?<![\wÀ-ỹ])([Tt])ăng\s+(?=(?:tuyên\s+truyền|truyền\s+thông|kiểm\s+tra|thanh\s+tra|giám\s+sát|kiểm\s+soát|quản\s+lý|phối\s+hợp|đôn\s+đốc|hướng\s+dẫn|tuần\s+tra|theo\s+dõi|xét\s+nghiệm|chỉ\s+đạo)(?![\wÀ-ỹ]))', r'\1ăng cường '), (r'(?<![\wÀ-ỹ])([Pp])hối\s+hợp\s+(?=(?:Bộ|Ủy\s+ban|Ngân\s+hàng|Tập\s+đoàn|Tổng\s+công\s+ty|Sở|Công\s+an|Thanh\s+tra|Văn\s+phòng)\s)', r'\1hối hợp với '),
    (r'(?<![\wÀ-ỹ])(?<!rà )(?<!Rà )(?<!kiểm )(?<!Kiểm )(?<!sơ )(?<!giám )(?<!tra )(?<!Tra )([Ss])oát(?=\s)', lambda m: ('R' if m[1] == 'S' else 'r') + 'à soát'), (r'(?<![\wÀ-ỹ])([Rr])à(?!\s+soát)(?=\s|,)', r'\1à soát'),
    (r'(?<![\wÀ-ỹ])(?<!xét )(?<!Xét )(?<!cư )(?<!ứng )(?<!đối )(?<!phán )(?<!thử )([Xx])ử(?=\s+(?!lý|phạt|sự|trí|tử|án|thế))', r'\1ử lý'), (r'(?<![\wÀ-ỹ])(?:([Tt])háo\s+)?([Gg])ỡ\s+(?:cái\s+)?vướng(?!\s+mắc)(?![\wÀ-ỹ])', lambda m: ('Tháo' if 'T' == m[1] or m[2] == 'G' else 'tháo') + ' gỡ vướng mắc'), (r'(?<![\wÀ-ỹ])(?<!tháo )(?<!Tháo )([Gg])ỡ(?=\s)', lambda m: 'Tháo gỡ' if m[1] == 'G' else 'tháo gỡ'),
    (r'(?:(?<=^)|(?<=[;,:.] ))([Xx])ong(?=\s+(?:nhà|thủ\s+tục|hồ\s+sơ|khảo\s+sát|việc|dự\s+thảo|khối\s+lượng|các|nghị\s+định|đề\s+án))', lambda m: 'Hoàn thành' if m[1] == 'X' else 'hoàn thành'),
    (r'(?<![\wÀ-ỹ])tự\s+xếp(?=\s|,)', 'tự sắp xếp'), (r'(?<![\wÀ-ỹ])([Bb])àn\s+với(?=\s)', lambda m: 'Trao đổi với' if m[1] == 'B' else 'trao đổi với'), (r',\s*thiếu\s+thì\s+báo(?:\s+cáo)?(?=\s)', ', nếu thiếu thì báo cáo'), (r'(?<=thì )báo(?=\s+(?:Bộ|Ủy|Thủ|Chính|Văn|Sở|cho\s))', 'báo cáo'),
    (r'(?<=văn hóa )mình|(?<=hàng )mình|(?<=nước )mình', 'Việt Nam'), (r'rất\s+cần(?=\s*[,.;])', 'rất cần thiết'),
    (r'(?<![\wÀ-ỹ])làm\s+tiếp(?=\s)', 'tiếp tục thực hiện'), (r'(?<![\wÀ-ỹ])cứ\s+(?=(?:theo|đúng)\s)', 'thực hiện '), (r'\s+mà\s+làm(?:\s+tiếp)?(?=\s*[.;,]|$)', ''), (r'(?<![\wÀ-ỹ])([Gg])om(?=\s)', lambda m: 'Tổng hợp' if m[1] == 'G' else 'tổng hợp'),
    (r'(?<![\wÀ-ỹ])([Ss])iết(?!\s+chặt)(?=\s)', r'\1iết chặt'), (r'(?<![\wÀ-ỹ])mấy(?=\s+(?:ngành|bộ|tỉnh|việc|nơi|chỗ|địa))', 'các'), (r'(?<![\wÀ-ỹ])chuyện(?=\s)', 'việc'), (r',?\s+rồi\s+(?=(?:trình|báo\s+cáo|gửi|đôn\s+đốc|chuyển|tổng\s+hợp)\s)', ', sau đó '), (r'(?<![\wÀ-ỹ])kẻo(?=\s)', 'để tránh'),
    (r'(?<![\wÀ-ỹ])([Ll])úc(?=\s+(?:triển|thực|vừa|cần|làm|xây))', lambda m: 'Khi' if m[1] == 'L' else 'khi'), (r'(?<![\wÀ-ỹ])lo\s+(?=đủ\s)', 'bảo đảm '), (r'(?<![\wÀ-ỹ])(?<!hợp )([Cc])ùng\s+(?=(?:Bộ|Ủy|Văn|Ngân|các\s+(?:bộ|cơ))\s)', lambda m: 'Phối hợp với ' if m[1] == 'C' else 'phối hợp với '), (r'(?<![\wÀ-ỹ])với\s+lại(?=\s)', 'đồng thời'), (r'(?<![\wÀ-ỹ])kêu\s+(?=(?:khó|vướng))', 'phản ánh '),
    (r'(?:(?<=^)|(?<=[.;:] )|(?<=- ))Chạy\s+(?:được\s+)?((?:gần|hơn)\s+)?((?:một|hai|ba|nửa|\d+)\s+(?:năm|tháng))(?=\s*,)', lambda m: 'Sau ' + (m[1] or '') + m[2] + ' thực hiện'), (r'(?<![\wÀ-ỹ])có\s+chỗ\s+(?=(?:phải|cần|chưa|còn)\s)', 'có nội dung '), (r'để\s+(?:các\s+)?(?:nơi|địa\s+phương|bộ)\s+hiểu\s+(?:giống\s+nhau|cho\s+giống|như\s+nhau)', 'để các cơ quan, địa phương hiểu và thực hiện thống nhất'),
    (r'([Đđ])ồng\s+ý\s+hết(?:\s+(?:các|với))?(?=\s+(?:kiến|đề|nội|ý))', r'\1ồng ý với toàn bộ'), (r'(?<=\s)ở\s+(?=(?:[Vv]ăn\s+bản|[Cc]ông\s+văn|[Tt]ờ\s+trình|[Bb]áo\s+cáo|[Tt]hông\s+báo|[Cc]ông\s+điện)\s+số\s)', 'tại '), (r'(số\s+\d[\d/]*[A-ZĐ][\w&Đ.-]*)\s*,\s+(?=\d{1,2}/\d{1,2}/\d{4}(?!\d))', r'\1 ngày '),
    (r'(?<![\wÀ-ỹ])(?<!xây )(?<!Xây )([Dd])ựng(?=\s+(?:[Kk]ế\s+hoạch|[Dd]ự\s+thảo|[Đđ]ề\s+án|phương\s+án|bộ\s+tiêu\s+chí))', lambda m: 'Xây dựng' if m[1] == 'D' else 'xây dựng'), (r'(?<![\wÀ-ỹ])([Ll])àm\s+nốt(?=\s)', lambda m: 'Hoàn thành' if m[1] == 'L' else 'hoàn thành'),
    (r'(?<![\wÀ-ỹ])(?<!đôn )(?<!Đôn )(?<!giám )(?<!Giám )(?<!thống )(?<!Thống )(?<!đô )([Đđ])ốc(?=\s+(?:nhà|các|tỉnh|bộ|địa|đơn|tiến|cơ|việc|hơn))', lambda m: 'Đôn đốc' if m[1] == 'Đ' else 'đôn đốc'), (r'(?<![\wÀ-ỹ])([Đđ])ẩy(?=\s+(?:mua|tiến\s+độ|giải|nghiệm|đấu|thi\s+công|xây))', r'\1ẩy nhanh'), (r'(?<![\wÀ-ỹ])([Tt])húc(?=\s+(?:thủ\s+tục|tiến\s+độ|thi\s+công))', lambda m: 'Đẩy nhanh' if m[1] == 'T' else 'đẩy nhanh'),
    (r'(?<![\wÀ-ỹ])([Ll])o\s+sẵn(?=\s)', lambda m: 'Chuẩn bị sẵn' if m[1] == 'L' else 'chuẩn bị sẵn'), (r'(?<![\wÀ-ỹ])([Dd])ốc\s+(?:hết\s+)?sức(?=\s)', lambda m: ('T' if m[1] == 'D' else 't') + 'ập trung mọi nguồn lực'), (r'(?<![\wÀ-ỹ])né\s+việc(?=\s*[,.;]|\s)', 'né tránh công việc'), (r'(?<=[,;] )vướng\s+thì\s+(?=báo\s+cáo)', 'có vướng mắc thì '))]
def cau_tho(g):
    """Câu không viết lại được: thay từng chữ nói thường bằng chữ văn bản cùng nghĩa. Phần trong ngoặc kép giữ nguyên."""
    P = re.split(r'("[^"]*"|“[^”]*”)', g)
    for i in range(0, len(P), 2):
        for a, b in _THO: P[i] = a.sub(b, P[i])
    return ''.join(P)


def viet_lai(sinh, y, loai, toi_da=2900, nen='', ve='', ngo=None, giu=(), bam=False):
    """sinh(tin nhắn, số mã tối đa) → chữ. nen: trích yếu, câu dặn (tên có ở đó thì câu viết lại được dùng). ngo: chữ viết tắt chưa chắc và các nghĩa có thể. Trả (yêu cầu đã viết lại, [{'goc','moi','giu'}])."""
    D = y.split('\n'); dm = False; G_ = {re.sub(r'\W+', ' ', x).strip().lower() for x in giu}
    import bam_goc
    def xet(k, L):                                                                      # → '' nếu dùng được. QĐ-101: chỉ thừa một hai chữ thì gỡ đúng chữ ấy, ghi câu đã gỡ vào L
        c = L.get(k, ''); g = goc[k - 1]; m = muc.get(chon[k - 1], ''); c = L[k] = re.sub(r'(?<![\wÀ-ỹ])(thành|và|của|các|để|về|là|được|trong|cho|với|tại|có|đã|sau|theo)\s+\1(?![\wÀ-ỹ])', r'\1', cau_tho(c), flags=re.I) if bam and c else c; ly = dat(g, c, nen_, m)
        if not bam or re.fullmatch(r'BỎ[ .]*', c or ''): return ly
        ly = ly or bam_goc.doi_y(g, c, m + ' ' + ve)
        if ly and c and (r := bam_goc.sua_nho(g, c, m + ' ' + ve, lambda x: not dat(g, x, nen_, m))): L[k] = r; return ''
        return ly
    if bam: G_ |= {re.sub(r'\W+', ' ', x).strip().lower() for d in D for x in [_GACH.sub('', d).strip()] if x and not bam_goc.can_sua(cau_tho(x))}      # đã là câu văn bản: giữ nguyên chữ
    if G_: D = [re.match(r'\s*', d)[0] + '⁣' + d.lstrip() if re.sub(r'\W+', ' ', d).strip().lower() in G_ else d for d in D]      # QĐ-98: câu căn cứ người soạn đã duyệt trên phiếu
    for i, d in enumerate(D):                                                        # "Bộ Tài chính hướng dẫn hai nội dung:" rồi "+ quy định của nghị định mà …": danh mục là danh từ, viết lại thành câu thì đổi nghĩa
        g = _GACH.sub('', d).strip()
        if g.endswith(':'): dm = bool(re.search(r'(?<![\wÀ-ỹ])(?:\d{1,2}|hai|ba|bốn|năm|các|mấy)\s+(?:việc|nội\s+dung|điểm|vấn\s+đề|quy\s+định|nghị\s+định|quyết\s+định|thông\s+tư|văn\s+bản|hồ\s+sơ|dự\s+án|đề\s+án)(?:\s+(?:sau|này))?\s*:$', g)); continue
        if not re.match(r'\s+[-+•*]', d): dm = False
        if dm and re.match(r'(?:Quy\s+định|Khoản|Điều|Điểm|Mục|Nguồn|Mức|Thời\s+điểm|Phạm\s+vi|Cơ\s+chế|Trường\s+hợp|Nghị\s+định|Quyết\s+định|Thông\s+tư|Hồ\s+sơ|Dự\s+án|Đề\s+án)\s', g): D[i] = d[:len(d) - len(d.lstrip())] + '⁣' + d.lstrip()
    chon = [i for i, d in enumerate(D) if '⁣' not in d and can_viet(d)]; D = [_GACH.match(e)[0] + cau_tho(_GACH.sub('', e)) if '⁣' in d and (e := d.replace('⁣', '')) else d for d in D]; y = '\n'.join(D)
    if not chon: return y, []
    goc = [_GACH.sub('', D[i]).strip() for i in chon]; muc = {}; hien = ''                                       # đề mục đang đứng trên ("Bộ Xây dựng:"): cho mô hình biết việc của ai
    for i, d in enumerate(D):
        g = _GACH.sub('', d).strip()
        if g.endswith(':') and len(g.split()) <= 16: hien = g
        elif not _GACH.match(d)[0].strip() and not re.match(r'\s', d): hien = '' if i in chon and hien and not re.match(r'\s*[a-zà-ỹđ]', d) and any(_GACH.match(D[j])[0].strip() for j in chon if muc.get(j) == hien) else hien
        muc[i] = hien
    def ghep(K):
        ra, cu = [], ''
        for k in K:
            m = muc.get(chon[k - 1], '')
            if m != cu and m: ra.append(f'(Đề mục: {m})')
            cu = m; ra.append(f'{k}. {goc[k - 1]}')
        return '\n'.join(ra)
    de = ghep(range(1, len(goc) + 1))
    goi = ''.join(f'(Chữ viết tắt "{w}" ở đây có thể là: {", ".join(L)}. Chọn nghĩa hợp với cả câu, viết đủ chữ.)\n' for w, L in (ngo or {}).items() if re.search(r'(?<![\wÀ-ỹ])' + w + r'(?![\wÀ-ỹ])', de)); ve_ = (' ' + ve.strip().rstrip('.')) if ve.strip() else ''; nen_ = y + ' ' + nen
    hoi = lambda de, them='': [{'role': 'system', 'content': HE_THONG}, {'role': 'user', 'content': LOI.format(loai=loai.lower().split(' (')[0], y=de, ve=ve_, goi_y=goi) + them}]
    import chuan_yeu_cau as CY_
    def bot(g, c):                                                                       # "Bộ Xây dựng: dứt điểm bản vẽ" không được thành "Bộ Xây dựng chủ trì, dứt điểm": đề không giao vai chủ trì
        n = _NHAN.match(g)
        lb = (n[1] or n[2] or n[3] or '').strip() if n else ''
        if lb and len(lb.split()) <= 6 and not lb.startswith('Về ') and not re.match(r'(?:\d+|hai|ba|bốn|năm|sáu|bảy|tám|chín|mười|các|mấy)\s+(?:bộ|tỉnh|sở|cơ\s+quan|đơn\s+vị|địa\s+phương|thành\s+phố|ngành)(?![\wÀ-ỹ])', lb, re.I) and (_MA_NHAN.fullmatch(lb) or not _CO_QUAN.match(lb)): c = re.sub(r'^' + re.escape(lb) + r'\s*(?::|–(?=\s)|-(?=\s)(?!\s+[A-ZĐ]))\s*', '', c, flags=re.I); c = re.sub(r'^(?:Kiến nghị|Kết luận|Ý|Việc|Mục)\s+\d{1,2}\s*[:.–-]\s*', '', c) if _MA_NHAN.fullmatch(lb) else c; c = c[:1].upper() + c[1:]
        ve_n = re.match(r'Về\s+[^:]{3,170}:(?=\s)', g)
        if ve_n and c and not re.match(r'(?:Về|Đối\s+với|Liên\s+quan)\s', c): c = ve_n[0] + ' ' + (c if re.match(r'(?:Bộ|Ủy|Ngân|Văn|Tập|Tổng|Thanh|Hiệp|Chính|Thủ|Phó)\s', c) else c[:1].lower() + c[1:])      # mất phần "Về bệnh án điện tử:" thì không còn biết việc gì
        if not re.search(r'quy\s+định|luật|kế\s+hoạch|quy\s+chế', g, re.I): c = re.sub(r',?\s+(?:theo\s+(?:đúng\s+)?quy\s+định|theo\s+kế\s+hoạch)(?=\s*[.;]|\s*$)', '', c)
        c = re.sub(r'^((?:Bộ|Ủy ban|Ngân hàng|Văn phòng|Các|Tập đoàn|Tổng công ty|Sở|Cục|Ban|Hiệp hội|Phó Thủ tướng|Chủ tịch|Thanh tra|Công an)[^–:;.]{2,70}?)\s+–\s+([A-ZĐa-zà-ỹđÀ-Ỹ])(?=[a-zà-ỹđ])', lambda m: m[1] + ' ' + m[2].lower(), c)      # "Bộ Y tế – sửa …": bỏ gạch của người ghi
        if not re.search(r'thực\s+hiện\s+việc', g, re.I):                                   # "Bộ Tư pháp thực hiện việc nhận đầy đủ …": chữ thừa máy thêm
            c = re.sub(r'^((?:Bộ|Sở|Ủy ban|Ngân hàng|Văn phòng|Các|Cục|Ban|Công an|Hai|Ba|Bốn|Năm|Sáu|Bảy|Tám|Chín)\s[^,;.:]{2,70}?)\s+thực\s+hiện\s+việc\s+(?=((?:Bộ trưởng|Chủ tịch|Giám đốc|Thủ trưởng|Chánh)\s)?)', lambda m: m[1] + (': ' if m[2] else ' '), c); c = re.sub(r'^Thực\s+hiện\s+việc\s+([a-zà-ỹđ])', lambda m: m[1].upper(), c)
        if not re.search(r'(?<![\wÀ-ỹ])(?:thuộc|của)(?![\wÀ-ỹ])', g): c = re.sub(r'((?:cơ\s+quan|đơn\s+vị|phòng)\s+chuyên\s+môn)\s+thuộc\s+(?:Sở|Bộ|Ủy\s+ban\s+nhân\s+dân\s+tỉnh)(?=\s*(?:[,;.]|và\s|$))', r'\1', c)      # "thủ trưởng cơ quan chuyên môn": đề không nói thuộc đâu
        if not re.search(r'trình\s+bày|xem\s+xét', g, re.I): c = re.sub(r'(?<=đề nghị)\s+(?:xem\s+xét\s*,?\s*)?(?:và\s+)?trình\s+bày\s+(?:theo|tại|trong)\s+(?=(?:[Tt]ờ\s+trình|[Cc]ông\s+văn|[Vv]ăn\s+bản|[Bb]áo\s+cáo)\s+số)', ' tại ', c)      # "BNV đề nghị ở Tờ trình …"
        c = re.sub(r'(?<![\wÀ-ỹ])([Bb])áo\s+cáo\s+(?:(?:cho|tới|đến)\s+)?(?=(?:các\s+)?(?:người\s+(?:dân|có\s+đơn|gửi\s+đơn|khiếu\s+nại|tố\s+cáo)|công\s+dân|nhân\s+dân|dân|doanh\s+nghiệp|tổ\s+chức,\s+hiệp\s+hội|hiệp\s+hội)(?:\s+(?:biết|để|được|rõ|và)|[,.;:]|$))', lambda m: 'T' * (m[1] == 'B') + 't' * (m[1] == 'b') + 'hông báo cho ', c)      # "báo cho người có đơn biết" không phải báo cáo
        c = re.sub(r'^Khen(?:\s+ngợi)?\s+(?!thưởng)', 'Biểu dương ', c)
        c = re.sub(r'^((?:Bộ trưởng\s+)?Bộ\s+(?:' + CY_._TB + r')|Chủ tịch\s[^,;.]{3,50}?|Ủy ban nhân dân\s[^,;.]{3,40}?)\s+yêu\s+cầu\s+(?=(?:xem|rà|thực|tổ|triển|hoàn|xây|chỉ|kiểm|tăng)[a-zà-ỹđ]*\s)', r'\1 ', c) if not re.search(r'yêu\s+cầu', g, re.I) else c      # "Bộ trưởng Bộ Y tế yêu cầu xem xét": người được giao, không phải người yêu cầu
        if re.search(r'huy\s+động\s+người(?!\s+dân)', g, re.I): c = re.sub(r'(?<=uy động )người\s+dân(?=\s)', 'nhân lực', c)      # "huy động người sửa nhà cho dân": không phải huy động người dân
        if re.search(r'rõ\s+chính\s+kiến', g, re.I) and 'chính kiến' not in c: c = re.sub(r'rõ\s+ràng(?:,\s+chính\s+xác)?', 'rõ chính kiến', c, count=1)
        c = re.sub(r'(?:như\s+)?kiểu\s+(?:này|ấy|đó)(?=\s*[.;,]|$)', 'tương tự', c)
        c = re.sub(r'(?<![\wÀ-ỹ])([a-zà-ỹđ]+\s+[a-zà-ỹđ]+),\s+\1(?=\s+(?:mới|khác))', r'\1', c)      # "các phát sinh, phát sinh mới"
        c = re.sub(r'^Nối\s+(?=(?:dữ\s+liệu|hệ\s+thống|cơ\s+sở\s+dữ))', 'Kết nối ', c)
        c = re.sub(r'^Thông\s+thoáng\s+(?=(?:các\s+)?(?:tuyến\s+)?đường)', 'Khơi thông ', c)
        if re.search(r'(?<![\wÀ-ỹ])muốn(?![\wÀ-ỹ])', g) and not re.search(r'yêu\s+cầu', g, re.I): c = re.sub(r'(?<![\wÀ-ỹ])yêu\s+cầu(?=\s+(?:người|các|nhân|mọi|dân))', 'mong muốn', c, count=1)      # "CP muốn dân đón Tết vui"
        c = bo_nguoi_la(g, c); la_ = lambda m, tat, cum: tat if ''.join(x[0] for x in cum.split()) == tat and cum.isascii() and cum not in g else m[0]
        c = re.sub(r'((?:[A-Z][a-z]+\s+){1,5}[A-Z][a-z]+)\s+\(([A-Z]{2,6})\)', lambda m: la_(m, m[2], m[1]), c); c = re.sub(r'([A-Z]{2,6})\s+\(((?:[A-Z][a-z]+\s+){1,5}[A-Z][a-z]+)\)', lambda m: la_(m, m[1], m[2]), c)      # "PCR" không cần viết thành tên tiếng Anh
        c = re.sub(r'(\d+|hai|ba|bốn|năm|sáu|các)\s+(việc|nội\s+dung|nhiệm\s+vụ|yêu\s+cầu|vấn\s+đề|điểm)\s+(?:đã\s+)?nêu\s+trên\s*:$', r'\1 \2 sau:', c)      # đề mục đứng trước các ý
        if not re.search(r'gửi', g): c = re.sub(r'(?<=báo cáo )(?:được\s+)?gửi\s+(?=(?:Bộ|Sở|Ủy ban|Cục)\s)', 'của ', c)      # "nhất trí báo cáo Bộ Tư pháp": báo cáo của Bộ, không phải gửi Bộ
        if g.rstrip().endswith(':') and not c.rstrip().endswith(':'): c = c.rstrip(' .;,') + ':'
        c = re.sub(r'(?<![\wÀ-ỹ])ngày\s+(?=(?:0?[1-9]|1[0-2])/20\d\d(?![\d/]))', 'tháng ', c); c = re.sub(r'(?<=chịu trách nhiệm )trước\s+(?=(?:kết\s+quả|chất\s+lượng|tiến\s+độ|việc|nội\s+dung)\s)', 'về ', c)      # "trước ngày 6/2022"
        for m_ in re.finditer(r';\s+đề\s+nghị\s+([\wÀ-ỹ]+\s+[\wÀ-ỹ]+)', g): c = re.sub(r',\s+(?:đồng\s+thời\s+)?đề\s+nghị\s+(?=(?:các\s+)?' + re.escape(m_[1]) + ')', '; đề nghị ', c)      # vế đề nghị là của người ký, không phải của cơ quan ở vế trước
        for m_ in re.finditer(r'(?<![\wÀ-ỹ])(?:trình|xong|báo\s+cáo|hoàn\s+thành|ban\s+hành|gửi|làm)\s+((?:tháng|quý|Quý)\s+[\dIVX]+(?:/\d{4})?)(?![\d/])', g): c = re.sub(r'(?<![\wÀ-ỹ])trước\s+(?:cuối\s+)?(?=' + re.escape(m_[1]) + r'(?![\d/]))', 'trong ', c, flags=re.I)      # "trình tháng 02/2025" là trong tháng, không phải trước tháng
        if re.search(r'(?<![\wÀ-ỹ])trình\s+(?:trước|trong|tháng|quý|ngày|chậm)\s', g, re.I) and not re.search(r'(?:trình|báo\s+cáo)\s+(?:TTg|Thủ\s+tướng|Chính\s+phủ|CP|cấp)', g, re.I): c = re.sub(r'(?<![\wÀ-ỹ])trình\s+(?:Thủ\s+tướng\s+Chính\s+phủ|Chính\s+phủ|cấp\s+có\s+thẩm\s+quyền)(?:\s+(?:xem\s+xét|phê\s+duyệt|ban\s+hành))*,?\s+(?=trước|trong|chậm|ngày|tháng|quý)', 'trình ', c)      # đề không nói trình ai
        if not re.search(r'yêu\s+cầu', g, re.I): c = re.sub(r'^((?:Bộ|Ủy\s+ban|Ngân\s+hàng|Văn\s+phòng|Sở)\s[^,;.:]{3,60}?)\s+yêu\s+cầu\s+(?=(?:đảm|bảo)\s+(?:bảo|đảm)\s)', r'\1 ', c)      # "Bộ Công Thương: nhiên liệu đúng quy chuẩn": việc của Bộ
        if re.search(r'chủ\s+trì|đứng\s+ra|đứng\s+đầu|đầu\s+mối|thường\s+trực|(?<![\wÀ-ỹ])lo(?![\wÀ-ỹ])[^.;]*phối\s+hợp', g, re.I): return c
        if not re.search(r'(?<![\wÀ-ỹ])(?:cùng|phối\s+hợp|với)(?![\wÀ-ỹ])', re.split(r';', g)[0], re.I): c = re.sub(r'^([^,;.]{3,70}?)\s+chủ\s+trì,\s+phối\s+hợp\s+(?:(?:chặt\s+chẽ\s+)?với\s+)?(?:các\s+)?(?:cơ\s+quan|đơn\s+vị|bộ|ngành|địa\s+phương)(?:(?:,\s+|\s+và\s+|\s+)(?:cơ\s+quan|đơn\s+vị|bộ|ngành|địa\s+phương|có|chức\s+năng|liên\s+quan|truyền\s+thông(?=[,\s]+(?!đại))|thông\s+tấn|báo\s+chí))*,?\s+(?=[a-zà-ỹđ])', r'\1 ', c)
        if re.search(r'(?<![\wÀ-ỹ])(?:cùng|phối\s+hợp|với)(?![\wÀ-ỹ])', g, re.I): c = re.sub(r'chủ\s+trì,\s+(?=phối\s+hợp\s+với)', '', c); c = re.sub(r'^Chủ\s+trì,\s+phối\s+hợp\s+với', 'Phối hợp với', c)      # "A cùng B đôn đốc", "Phối hợp với B lập …": đề không nói ai chủ trì
        c = re.sub(r'chủ\s+trì,\s+phối\s+hợp\s+(?!với|cùng|các\s|cơ\s+quan|đơn\s+vị|bộ\s|ngành\s|địa\s+phương)(?=[a-zà-ỹđ])', '', c)
        c = re.sub(r'(?<=[\wÀ-ỹ])\s+chủ\s+trì,\s+(?!phối\s+hợp)(?=[a-zà-ỹđ])', ' ', c)      # "Giá điện: Bộ A, Bộ B chủ trì, chuẩn bị phương án"
        return re.sub(r'^([^,;.]{3,70}?)\s+chủ\s+trì(?:,\s+|\s+)(?!phối\s+hợp)(?=[a-zà-ỹđ])', r'\1 ', c)
    gon = lambda c: gon0(re.sub(r'^\(?\s*(?:Đề\s+mục|Ý\s+ghi\s+nhanh)\s*:[^)\n]{0,160}?:?\s*\)\s*', '', gon1(c)))
    gon1 = lambda c: (re.sub(r'(?<![\w*])\*([^*\n]{2,60})\*(?![\w*])', r'\1', c))
    gon0 = lambda c: re.sub(r'^(?:Nhận định|Nhìn nhận|Đánh giá)\s+chung\s+là\s+(?=[^,;.]{3,40}?\slà\s)([a-zà-ỹđ])', lambda m: m[1].upper(), re.sub(r'\s+', ' ', c).strip())
    doc = lambda ra: {int(m[1]): gon(m[2]) for m in re.finditer(r'^\s*(\d+)\s*[.)]\s*(.+)$', ra, re.M)}; doc0 = doc
    def bo_chu(k, c):                                                                    # dưới đề mục "Bộ Xây dựng:" thì không nhắc lại tên ở từng ý
        m = re.sub(r'\s*(?:\([^)]*\))?\s*:$', '', muc.get(chon[k - 1], '')).strip(); m = re.sub(r'^(?:Yêu\s+cầu|Giao|Đề\s+nghị)(?:\s+với)?\s+(?=(?:các\s|Bộ|UBND|Ủy|Sở|Chủ))', '', m); m = m[:1].upper() + m[1:]; m = re.sub(r'\s+(?:còn\s+)?(?:phải|cần|có\s+trách\s+nhiệm)$', '', m)
        if m and len(m.split()) >= 3 and not _CO_QUAN.match(m) and m.lower() not in goc[k - 1].lower() and (x := re.match(r'(?:Trong\s+|Về\s+)?' + re.escape(m) + r'\s*[,:]\s*(?=\S)', c, re.I)): c = c[x.end():]; return c[:1].upper() + c[1:]      # đề mục "Suốt quá trình rà soát:" chép lại ở đầu ý
        if not m or not _CO_QUAN.match(m) or m.lower() in goc[k - 1].lower(): return c
        import chuan_yeu_cau as CY
        m_ = '(?:' + '|'.join(map(re.escape, [m] + [w for w, d in CY.DN.items() if d == m])) + ')'; m_ = m_.replace(',\\ ', r'(?:,|\s+và|,\s+và)\s+'); c2 = re.sub('^' + m_ + r'\s+(?:cần\s+|phải\s+|(?:còn\s+)?có\s+trách\s+nhiệm\s+)?(?=[a-zà-ỹđ])', '', c, flags=re.I); c2 = c2 if re.search(r'chủ\s+trì|cùng|phối\s+hợp', goc[k - 1], re.I) else re.sub(r'^chủ\s+trì(?:,\s+|\s+)(?!phối\s+hợp)(?=[a-zà-ỹđ])', '', c2, flags=re.I); c2 = re.sub(r'^thực\s+hiện\s+việc\s+(?=[a-zà-ỹđ])', '', c2, flags=re.I) if not re.search(r'thực\s+hiện\s+việc', goc[k - 1], re.I) else c2
        if (x := re.match(r'(Bộ\s+(?:' + CY._TB + r')|Ngân\s+hàng\s+Nhà\s+nước(?:\s+Việt\s+Nam)?|Thanh\s+tra\s+Chính\s+phủ|Văn\s+phòng\s+Chính\s+phủ)\s+(?:cần\s+|phải\s+)?(?=[a-zà-ỹđ])', c2)) and x[1].lower() not in m.lower() and not re.match(r'(?:Các\s+)?(?:' + re.escape(x[1]) + r'|Bộ|Ngân|Thanh|Văn|VPCP|NHNN|TTCP|B[A-ZĐ])(?![a-zà-ỹđ])', goc[k - 1]): c2 = c2[x.end():]      # đề mục "Ngân hàng Nhà nước:", ý "cùng KHĐT, TP, CA, TTTT thanh tra …" mà viết thành "Bộ TTTT phối hợp với …": sai người làm
        return c2[:1].upper() + c2[1:]
    doc = lambda ra: {k: bo_dem(goc[k - 1], sua_luat(goc[k - 1], bo_chu(k, bot(goc[k - 1], c)))) for k, c in doc0(ra).items() if 0 < k <= len(goc)}
    doc1 = doc0; doc0 = lambda ra, K=None: can_hang({k: goc[k - 1] for k in (K or range(1, len(goc) + 1))}, {k: c for k, c in doc1(ra).items() if 0 < k <= len(goc)})
    doc = lambda ra, K=None: {k: bo_dem(goc[k - 1], sua_luat(goc[k - 1], bo_chu(k, bot(goc[k - 1], c)))) for k, c in doc0(ra, K).items() if 0 < k <= len(goc)}
    L = doc(sinh(hoi(de), int(len(de) * 0.9) + 300)); LY = {k: xet(k, L) for k in range(1, len(goc) + 1)}; hong = [k for k in LY if LY[k] or con_noi(L.get(k, ''))]
    if hong:                                                                             # câu bị giữ gốc: nhờ viết lại riêng những câu ấy một lần nữa, nói rõ sai gì
        de2 = ghep(hong); ly = '; '.join(f'ý {k} lần trước ' + (LY[k] or 'còn lời nói thường “' + con_noi(L[k]) + '”') for k in hong)
        L2 = doc(sinh(hoi(de2, f'(Lưu ý, lần viết trước bị trả lại: {ly}. Bám sát từng chữ của ý gốc hơn, chỉ sửa cho thành câu.)\nViết lại:\n'), int(len(de2) * 0.9) + 300), hong)
        for k in hong:
            l2 = xet(k, L2)
            if not l2 and (LY[k] or not con_noi(L2[k])): L[k], LY[k] = L2[k], ''
        for k in [k for k in hong if LY[k]][:16 if bam else 6]:                                          # lần cuối: từng câu một, không để câu khác làm nhiễu
            L3 = doc(sinh(hoi(ghep([k])), int(len(goc[k - 1]) * 0.9) + 120)); l3 = xet(k, L3)
            if not l3: L[k], LY[k] = L3[k], ''
    lan_cap = any(re.match(r'\s*[-–+•*▪●]\s', d) and not re.match(r'\s*-\s*(?:Kính gửi|Nơi nhận)', d) for d in D)      # yêu cầu có cả dòng thường lẫn dòng gạch đầu dòng: giữ thứ bậc
    nk = []
    for k, i in enumerate(chon, 1):
        nk.append({'goc': goc[k - 1], 'moi': L.get(k, ''), 'giu': LY[k]})
        dau = _GACH.match(D[i])[0] if _GACH.match(D[i])[0].strip() else '' if lan_cap else '- '
        if not LY[k]: D[i] = '' if re.fullmatch(r'BỎ[ .]*', L[k]) else dau + L[k]
        else:
            if goc[k - 1] in D[i] and not _GACH.match(D[i])[0].strip() and not lan_cap: D[i] = '- ' + D[i].strip()
            D[i] = D[i].replace(goc[k - 1], cau_tho(goc[k - 1]))                          # giữ câu gốc nhưng thay lời nói thường bằng chữ văn bản, từng chữ một, không thêm bớt ý
    while len('\n'.join(D)) > toi_da:                                                    # đường soạn nhận tối đa 3.000 ký tự: trả câu dài thêm nhiều nhất về nguyên gốc
        X = [(len(D[i]) - len(g) - 2, k) for k, (i, g) in enumerate(zip(chon, goc)) if not nk[k]['giu']]
        if not X or max(X)[0] <= 0: break
        k = max(X)[1]; D[chon[k]] = (_GACH.match(D[chon[k]])[0] or '- ') + goc[k]; nk[k]['giu'] = 'quá độ dài'
    return re.sub(r'\n{2,}', '\n', '\n'.join(D)).strip(), nk


def ap(y, nk, bam=False):
    """Áp lại nhật ký viết lại đã có lên yêu cầu (tính lại không cần mô hình)."""
    T = {x['goc']: x['moi'] for x in nk if x['goc'] and not x['giu']}; T.update({chu_tat.mo(g)[0]: m for g, m in list(T.items())})
    lan_cap = any(re.match(r'\s*[-–+•*▪●]\s', d) and not re.match(r'\s*-\s*(?:Kính gửi|Nơi nhận)', d) for d in y.split('\n'))
    ra = [((_GACH.match(d)[0] if _GACH.match(d)[0].strip() else '' if lan_cap else '- ') + T[g] if not re.fullmatch(r'BỎ[ .]*', T[g]) else '') if (g := _GACH.sub('', d).strip()) in T else cau_tho(d) if bam else d for d in y.split('\n')]
    return '\n'.join(d for d in ra if d.strip())
