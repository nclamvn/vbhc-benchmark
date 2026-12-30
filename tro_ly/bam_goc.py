"""QĐ-100 · Câu người soạn đã duyệt thì giữ nguyên chữ. Chỉ câu còn thô mới đưa mô hình viết lại, và câu viết lại đổi ý thì bỏ.
  can_sua(g)            câu còn khẩu ngữ, cụt, viết kiểu ghi chú? Không thì giữ nguyên.
  doi_y(g, c, tren)     → '' nếu câu viết lại c còn đúng ý câu gốc g; không thì nói đổi gì. tren: đề mục đứng trên, trích yếu.
Mọi phép so là so chữ, không hỏi mô hình (QĐ-91: mô hình không tự thấy lỗi đổi nghĩa của mình)."""
import re
import chuan_yeu_cau as CY
_CH = r'(?<![\wÀ-ỹ])'; _HET = r'(?![\wÀ-ỹ])'
_co = lambda cum, t: bool(re.search(_CH + '(?:' + cum + ')' + _HET, t, re.I))
_am = lambda t: re.findall(r'[\wÀ-ỹ]+', t.lower())

# chữ nói thường còn lại sau khi đã thay từng chữ: có là câu còn thô
_THO_CON = re.compile(_CH + r"""(?:thì|mà|lo|ai|xong|rồi|cái|sao|đâu|vài|mấy|giờ|tận|đỡ|hẳn|kiểu|nhé|nha|ạ|ơi|thôi|đừng|kẻo|khỏi|chừng|cỡ|toàn|bung|dính|kéo|nhờ|lôi|đẩy|vớ|gỡ|né|đùn|soi|vá|siết|đập|chạy|bán|mua\s+về|ra\s+sao|thế\s+nào|bao\s+nhiêu|chỗ|nơi\s+nào|chỗ\s+nào|tận\s+dụng\s+hết|bàn\s+bạc|cho\s+(?:hợp|kỹ|xong|rõ|chắc|đủ|đúng|hết|nhanh|được|bằng\s+được|dân|người|các|tỉnh|kiểm)|làm\s+(?:cho|sao|rõ\s+xem|kỹ|chặt|tốt|tiếp|ngay|sớm|gì|luôn)|giữ|dùng|nói|hỏi|xem|báo\s+lên|đưa\s+lên|nhiều\s+hơn|ít\s+hơn|hơn\s+nữa|hết\s+cỡ|đợi|chờ|nghe|nhớ|coi|sửa|cách|mới\s+được|mới\s+tính|chuyện|vụ|trò|dân|người\s+ta|bên\s+(?:này|kia|đó|ấy|họ)|mình|họ|bà\s+con)""" + _HET, re.I)
# từ ghép của văn bản có chứa các chữ trên: bỏ ra trước khi tìm. Đo trên 829 câu của văn bản thật: trước 65% bị coi là thô.
_GHEP = re.compile(_CH + r"""(?:(?:nhân|người|công|quân|hộ|cư|toàn|ngư|nông|của|cho|vì|lòng|sức|phục\s+vụ|dân)\s+dân|dân\s+(?:tộc|số|sự|cư|sinh|chủ|dụng|vận|quân|phố|lập|nghèo|di\s+cư|tị\s+nạn|nguyện)|(?:nội|thường|nhiệm|dịch|nghiệp|chức|công|mùa|phục|nghĩa|thời|sự|tác|đặc|học|niên|các|những|\d+)\s+vụ|vụ\s+(?:việc|án|trưởng|mùa|hè|đông|xuân|thu|kiện|tai\s+nạn|cháy|vi\s+phạm|khiếu)|(?:an|hoàn|bảo|đảm|kiện)\s+toàn|toàn\s+(?:diện|bộ|quốc|tỉnh|cầu|ngành|xã|hệ|thể|văn|quân|đảng|tuyến|thành|huyện|phần|trình|dự|vùng|khu|thế)|sửa\s+(?:đổi|chữa)|(?:chỉnh|bổ)\s+sửa|(?:một|cải|khoảng|tư|phong|quy|bằng|nhân|theo|tính)\s+cách|cách\s+(?:ly|mạng|thức|làm|tiếp|tính|đây|hiểu|trở|điệu)|xem\s+(?:xét|như)|(?:tiêu|đồ|người|nên)\s+dùng|dùng\s+(?:chung|để|làm|cho|thử|trong)|vai\s+trò|trò\s+chơi|(?:mua|buôn|rao|giá)\s+bán|bán\s+(?:hàng|buôn|lẻ|đảo|cầu|dẫn|đấu|vé|tài|vật|sản|nhà|các|xăng|thuốc|thành)|(?:thúc|xô)\s+đẩy|đẩy\s+(?:mạnh|nhanh|lùi)|tháo\s+gỡ|gỡ\s+(?:bỏ|khó|vướng)|của\s+mình|nói\s+(?:chung|riêng|trên|rõ)|(?:gìn|lưu|tạm|bảo|cất|nắm)\s+giữ|giữ\s+(?:gìn|vững|nguyên|ổn|an|bí|trật|chức|sạch|mức|vai|đúng|kỷ)|chạy\s+(?:thử|tàu|bằng)|kéo\s+(?:dài|theo|giảm)|tại\s+chỗ|chỗ\s+(?:ở|ngồi|làm)|(?:dòng|bà\s+con\s+họ)\s+họ|họ\s+(?:tên|và\s+tên|hàng)|(?:\d+|làm\s+việc|cao\s+điểm|ngoài|thêm|trong)\s+giờ|giờ\s+(?:cao|làm|hành|ngày|\d|trong|sáng)|lắng\s+nghe|nghe\s+(?:báo|ý|đại|nhìn|các|bộ)|(?:ra|chữa|điều\s+trị)\s+khỏi|khỏi\s+(?:bệnh|địa|nơi|vùng)|tận\s+(?:dụng|tâm|thu|tụy|cùng)|coi\s+(?:trọng|là|đây)|bao\s+nhiêu\s+năm|cho\s+(?:người|các|tỉnh)|di\s+dân|tái\s+định\s+cư\s+dân|khẩn\s+trương\s+hơn|hồ\s+đập|đập\s+(?:thủy|dâng|tràn)|giãn\s+cách|(?:chuyên|sử)\s+dùng|mà\s+(?:không|còn|vẫn)|bất\s+cứ\s+đâu|làm\s+(?:tốt|cho)|chờ\s+(?:xử|đợi|hướng|ý)|nhờ\s+(?:đó|sự|vậy)|chừng\s+mực|hỏi\s+(?:ý|đáp)|đầu\s+mối|dạy\s+và|hơn\s+nữa)""" + _HET, re.I)
_DONG_TU = re.compile(_CH + r"""(?:chủ\s+trì|phối\s+hợp|rà\s+soát|kiểm\s+tra|thanh\s+tra|báo\s+cáo|trình|xây\s+dựng|hoàn\s+thiện|triển\s+khai|thực\s+hiện|tổ\s+chức|chỉ\s+đạo|hướng\s+dẫn|đôn\s+đốc|theo\s+dõi|nghiên\s+cứu|xem\s+xét|xử\s+lý|giải\s+quyết|bố\s+trí|bảo\s+đảm|đảm\s+bảo|tiếp\s+tục|tăng\s+cường|đẩy\s+mạnh|khẩn\s+trương|tập\s+trung|giao|yêu\s+cầu|đề\s+nghị|đồng\s+ý|thống\s+nhất|phê\s+duyệt|ban\s+hành|công\s+bố|cung\s+cấp|tổng\s+hợp|đánh\s+giá|chịu\s+trách\s+nhiệm|có|là|được|phải|cần|đã|đang|sẽ|chưa|không|gồm|tiếp\s+thu|chấn\s+chỉnh|khắc\s+phục|hỗ\s+trợ|thông\s+báo|ghi\s+nhận|biểu\s+dương|phản\s+ánh|xét|căn\s+cứ)""" + _HET, re.I)


def can_sua(g):
    """Câu còn thô? Câu dài dẫn nhiều văn bản mà không có chữ thô thì giữ, vì viết lại chỉ thêm rủi ro."""
    t = re.sub(r'"[^"]*"|“[^”]*”', ' ', g).strip()
    if re.match(r'(?:Cơ\s+quan|Đơn\s+vị)\s+(?:chủ\s+trì|phối\s+hợp|thực\s+hiện)\s*:\s*[A-ZĐỦ]', t): return False
    if t[:1].islower() or re.search(r'\s[-=]>|→|\s/\s|\?\s*$|\+\s', t): return True
    if re.match(r'(?:Cho|Làm|Xem|Giữ|Dùng|Nhờ|Lo|Chạy)\s+(?!xét|tốt)', t) or _THO_CON.search(_GHEP.sub(' · ', _GHEP.sub(' · ', t))): return True
    if re.match(r'[^:.;,]{2,40}:\s*\S', t) and not re.match(r'(?:Các\s+|Bộ|Sở|Ủy|UBND|Về|Đối\s+với|Chủ|Văn|Ngân|Tổng|Tập|Công|Thanh|Dự|Nghỉ|Trong)', t) and not _DONG_TU.search(t.split(':', 1)[1]): return True      # "Văn bản đến: 724."
    return not _DONG_TU.search(t)


_THOI = ('đã', 'đang', 'sẽ', 'vừa', 'từng')
_MUC = (('có thể',), ('nên',), ('cần', 'phải', 'bắt buộc', 'buộc'), ('được phép', 'cho phép'), ('khuyến khích',), ('muốn', 'mong muốn', 'mong'))
_AI = r"""thủ\s+tướng(?:\s+chính\s+phủ)?|phó\s+thủ\s+tướng|chủ\s+tịch|phó\s+chủ\s+tịch|bộ\s+trưởng|thứ\s+trưởng|giám\s+đốc|chánh\s+văn\s+phòng|lãnh\s+đạo|người\s+đứng\s+đầu|thủ\s+trưởng|ủy\s+ban\s+nhân\s+dân|hội\s+đồng\s+nhân\s+dân|chính\s+phủ|quốc\s+hội|trung\s+ương|địa\s+phương|cơ\s+quan|đơn\s+vị|tổ\s+chức(?=\s*[,;.]|\s+(?:cá|liên|chính))|cá\s+nhân|người\s+dân|nhân\s+dân|doanh\s+nghiệp|tổng\s+công\s+ty|công\s+ty|tập\s+đoàn|nhà\s+thầu|chủ\s+đầu\s+tư|lực\s+lượng|cán\s+bộ|công\s+chức|người\s+lao\s+động|(?:các\s+)?(?:bộ|sở|ngành)(?=\s*[,;.]|\s+(?:và|liên|có|chức))"""
_TUONG_DUONG = {'người dân': ('dân', 'bà con', 'nhân dân'), 'nhân dân': ('dân', 'người dân'), 'thủ tướng chính phủ': ('thủ tướng', 'ttg'), 'cơ quan': ('nơi', 'bên', 'đơn vị'), 'đơn vị': ('nơi', 'bên', 'chỗ', 'cơ quan'), 'địa phương': ('tỉnh', 'thành phố', 'huyện', 'xã'), 'người lao động': ('công nhân', 'lao động'), 'chính phủ': ('cp',), 'lực lượng': ('quân', 'người'), 'cá nhân': ('người', 'ai')}
_CO_TQ = r'(?:cơ\s+quan|người|cấp)\s+có\s+thẩm\s+quyền'      # "ai có thẩm quyền thì người đó làm" ↔ "cơ quan có thẩm quyền thực hiện"
_PHAM_VI = r"""trọng\s+điểm|trọng\s+yếu|then\s+chốt|toàn\s+quốc|cả\s+nước|toàn\s+tỉnh|trên\s+địa\s+bàn|tất\s+cả|toàn\s+bộ|mọi|duy\s+nhất|chủ\s+yếu|chủ\s+chốt|nghiêm\s+trọng|định\s+kỳ|thường\s+xuyên|hằng\s+(?:năm|tháng|tuần|quý)|trực\s+tiếp|theo\s+(?:ý\s+kiến|chỉ\s+đạo|kế\s+hoạch|quy\s+định|quy\s+hoạch|yêu\s+cầu|đề\s+nghị)|liên\s+quan|vướng\s+mắc(?=\s+(?:pháp|về))|đặc\s+biệt|đột\s+phá|bền\s+vững|lâu\s+dài|trước\s+mắt"""
_PV_DUONG = {'trực tiếp': ('thẳng', 'tận nơi', 'tận'), 'toàn bộ': ('hết', 'cả', 'tất cả', 'mọi', 'toàn'), 'tất cả': ('hết', 'mọi', 'cả', 'toàn bộ'), 'mọi': ('tất cả', 'hết', 'cả'), 'đặc biệt': ('nhất là', 'riêng', 'quan tâm hơn'), 'thường xuyên': ('luôn', 'hay', 'đều'), 'cả nước': ('toàn quốc',), 'toàn quốc': ('cả nước',), 'chủ yếu': ('phần lớn', 'chính là', 'nhiều nhất'), 'trọng điểm': ('điểm nóng',), 'nghiêm trọng': ('nặng',), 'liên quan': ('các bên', 'dính'), 'theo quy định': ('theo luật', 'đúng luật', 'pháp luật', 'đúng quy định', 'quy định'), 'chủ chốt': ('chủ chốt',)}
_BO_KHONG = (      # (chữ của câu gốc không được mất, chữ cùng nghĩa được dùng thay)
    (('không', 'chưa', 'đừng', 'cấm'), ('không', 'chưa', 'khỏi', 'chẳng', 'tránh', 'ngừng', 'dừng', 'thiếu', 'cấm', 'nghiêm cấm', 'miễn', 'chống', 'mất', 'hạn chế')), (('nếu', 'nếu có'), ('nếu', 'trường hợp', 'khi', 'nếu có')), (('trừ', 'ngoại trừ'), ('trừ', 'ngoại trừ', 'ngoài')), (('chỉ',), ('chỉ', 'riêng', 'duy nhất')),
    (('chính là', 'chủ yếu', 'phần lớn'), ('chính là', 'nguyên nhân chính', 'chủ yếu', 'phần lớn', 'đa số')), (('nhất là', 'đặc biệt'), ('nhất là', 'đặc biệt', 'trọng tâm', 'trước hết', 'tập trung', 'chú trọng')), (('nhưng', 'tuy nhiên', 'mặc dù'), ('nhưng', 'tuy nhiên', 'song', 'tuy', 'mặc dù', 'dù')), (('hoặc', 'hay là'), ('hoặc', 'hay', 'hay là')), (('ít nhất', 'tối thiểu'), ('ít nhất', 'tối thiểu')), (('tối đa', 'không quá'), ('tối đa', 'nhiều nhất', 'không quá')),
    (('phạt', 'xử phạt'), ('phạt', 'xử phạt', 'chế tài')), (('khoảng', 'xấp xỉ', 'chừng'), ('khoảng', 'chừng', 'gần', 'xấp xỉ', 'cỡ')), (('hơn',), ('hơn', 'trên', 'vượt', 'quá', 'nhất')), (('từng', 'mỗi'), ('từng', 'mỗi', 'mọi', 'các')), (('ngay', 'khẩn trương', 'lập tức', 'gấp'), ('ngay', 'khẩn trương', 'kịp thời', 'lập tức', 'sớm', 'gấp', 'nhanh', 'nhanh chóng')), (('công tâm',), ('công tâm',)), (('chủ động',), ('chủ động', 'tự', 'tự giác')), (('thay mặt',), ('thay mặt',)), (('bộ trưởng',), ('bộ trưởng',)), (('thứ trưởng',), ('thứ trưởng',)), (('chủ tịch',), ('chủ tịch',)), (('giám đốc',), ('giám đốc',)), (('phó thủ tướng',), ('phó thủ tướng',)), (('người đứng đầu',), ('người đứng đầu', 'thủ trưởng')), (('làm việc với',), ('làm việc với', 'trao đổi với')), (('được phép', 'cho phép'), ('được phép', 'cho phép', 'được', 'cấp phép', 'đồng ý')), (('dứt điểm', 'dứt khoát', 'triệt để'), ('dứt điểm', 'dứt khoát', 'triệt để', 'dứt hẳn', 'kiên quyết')))
_DEM = set('thực hiện tiến hành tổ chức triển khai các những việc và tại bảo đảm với trong phối hợp kịp thời theo được đến của là có do để nhằm về đối đó này tình trạng công tác hoạt động quá trình xảy ra gây nêu trên rõ ràng đầy đủ một cách hoàn thành thành khắc phục khó khăn vướng mắc bao gồm bổ sung sử dụng tháo gỡ tăng cường giải quyết xử lý hỗ trợ tạo điều kiện thuận lợi phù hợp yêu cầu nội dung lĩnh vực đồng thời tuy nhiên cho như sau trao đổi thảo luận thời gian tới thời điểm hiện nay hiện tại qua bằng ngày tháng năm quý số xây dựng dự thảo đề xuất kiến nghị xem xét rà soát soát chặt chẽ chủ động tiếp tục tiếp kết quả cụ thể vào từ bởi vì nên cùng khi thuộc nhiệm vụ mức độ đẩy mạnh nhanh thúc đẩy điều chỉnh lại quy nghiêm túc nghiêm góp phần phát huy đạt vấn đề thông tin người dân nhân lực tỷ đồng văn bản dẫn nguồn khác nhau giữa'.split())
_THUA = set('làm ở cho thì cùng chỗ nơi là có giữ xong lo rồi của dùng về đó để nào nhưng việc giúp này giao cái được khi hết nói tới lại ra vào mình thôi gì tiền đi với ý nên mà cả ai còn cách xin và mở thẳng chuyện trong bàn giờ hôm lúc sao vì các lên mới sang thêm tiếp hạn vậy đâu nhé vài sẵn kèm đây dễ kiểu họ tận đầu đủ mấy đỡ từng chạy bằng kể anh em chị cứ thế như phía bên người đợt lần theo từ do nhau bị sẽ phải cần rất quá lắm đang đã sửa kỹ nêu trên dưới tại'.split())


_QUYEN = r"""phát\s+biểu|tuyên\s+bố|khẳng\s+định|cam\s+kết|phê\s+bình|biểu\s+dương|khen\s+ngợi|hoan\s+nghênh|chỉ\s+đạo|quyết\s+định|phê\s+duyệt|cho\s+phép|yêu\s+cầu|đề\s+nghị|kiến\s+nghị|chủ\s+trì|đồng\s+ý|nghiêm\s+cấm|kỷ\s+luật|truy\s+cứu"""
_QUYEN_DUONG = {'chỉ đạo': ('cho', 'bảo', 'giao'), 'yêu cầu': ('phải', 'nhắc', 'bắt', 'đòi'), 'đề nghị': ('xin', 'nhờ', 'muốn'), 'kiến nghị': ('xin', 'đề nghị', 'nhờ', 'muốn'), 'biểu dương': ('khen',), 'khen ngợi': ('khen', 'biểu dương'), 'phê bình': ('chê', 'nhắc nhở'), 'nghiêm cấm': ('cấm',), 'đồng ý': ('nhất trí', 'gật', 'ok', 'thống nhất'), 'chủ trì': ('đứng ra', 'đầu mối', 'lo'), 'phê duyệt': ('duyệt',), 'quyết định': ('quyết', 'chốt'), 'cho phép': ('cho',), 'kỷ luật': ('xử lý',)}
_DAU_AI = re.compile(r"""(?:(?:Phó\s+)?Thủ\s+tướng|(?:Phó\s+)?Chủ\s+tịch|(?:Thường\s+trực\s+)?Chính\s+phủ|Quốc\s+hội|Bộ\s+[A-ZĐ]|Bộ\s+trưởng|Ủy\s+ban|Sở\s+[A-ZĐ]|Lãnh\s+đạo|Văn\s+phòng|Các\s+(?:bộ|cơ\s+quan|địa\s+phương|đơn\s+vị)|Tập\s+đoàn|Tổng\s+công\s+ty|Ngân\s+hàng|Tỉnh\s+(?=[^A-ZĐ]))""", re.X)
def _ten(t):
    """Các cụm chữ viết hoa liền nhau (tên riêng, tên cơ quan). Chữ hoa đầu câu đứng một mình thì không tính."""
    ra, nay, cuoi = [], [], None
    for m in re.finditer(r'[\wÀ-ỹ&+]+', t):
        w = m[0]; hoa = w[0].isupper(); lien = cuoi is not None and re.fullmatch(r'\s+', t[cuoi:m.start()])
        if hoa and lien and nay: nay.append(w)
        else:
            if len(nay) >= 2: ra.append(' '.join(nay))
            nay = [w] if hoa else []
        cuoi = m.end()
    if len(nay) >= 2: ra.append(' '.join(nay))
    return ra


def _dem_cum(ds, t): return any(_co(re.escape(x).replace(r'\ ', r'\s+'), t) for x in ds)
def _lcs(a, b):
    d = [0] * (len(b) + 1)
    for x in a:
        p = 0
        for j, y in enumerate(b, 1): p, d[j] = d[j], p + 1 if x == y else max(d[j], d[j - 1])
    return d[-1]


_THEM_NANG = ((r'tử\s+vong|thiệt\s+mạng', r'chết|mất|qua\s+đời'), (r'bị\s+thương', r'thương\s+tích'), (r'(?:đảm|bảo)\s+(?:bảo|đảm)', r'đủ|chắc|lo|giữ|chắc\s+chắn|để\s+cho|(?:cho|để)\s+đúng'), (r'nghiêm\s+minh', r'nghiêm'), (r'vi\s+phạm', r'sai|phạm|trái|không\s+đúng|lỗi'), (r'cho\s+rằng|nhận\s+định', r'nói|bảo|đánh\s+giá|coi|thấy|thẳng\s+thắn'),
    (r'(?:đi|đến|tới)\s+(?:thăm|viếng)', r'đi|đến|tới|ghé'), (r'tiếp\s+tục', r'tiếp|vẫn|còn|nữa|duy\s+trì|nốt|bám'), (r'(?<=chất lượng )cao|hiệu\s+quả\s+cao', r'cao'), (r'hết\s+sức|vô\s+cùng|sâu\s+sắc|to\s+lớn|đáng\s+kể', r'rất|lớn|sâu|quá|lắm|hết|nhiều|cực'),      # QĐ-102: thêm chuyến đi, thêm "tiếp tục", thêm mức độ
    (r'rất', r'quá|lắm|thật|hết|cực|nhiều|mạnh|hết\s+sức|cao'), (r'toàn\s+diện', r'mọi\s+mặt|tổng\s+thể|hết|toàn\s+bộ'), (r'quyết\s+liệt|mạnh\s+mẽ', r'mạnh|dồn|quyết|gắt|hết\s+sức'), (r'tuyệt\s+đối|tối\s+đa', r'hết|không\s+được|nhất|cấm'), (r'thành\s+công|thắng\s+lợi', r'được|xong|tốt'), (r'cách\s+(?:vị\s+trí|đảo|bờ|đất\s+liền|trung\s+tâm|quần\s+đảo)', r'cách'), (r'đầu\s+tư', r'ĐT|xây|vốn|làm|đầu\s+tư'), (r'tiêm\s+chủng', r'chủng|trẻ|người|dân'), (r'(?:được\s+)?dự\s+(?:báo|đoán|kiến)', r'dự|sẽ|có\s+thể|khả\s+năng|ước|cảnh\s+báo|sắp|định|tính'), (r'hoàn\s+(?:thành|tất)', r'xong|hoàn|hết|rồi|kịp|làm|đạt|chốt|dứt'), (r'(?:tại|ở)\s+(?:các\s+)?(?:cảng|bến|trụ\s+sở|kho|trường\s+học|bệnh\s+viện|công\s+trường)', r'cảng|bến|trụ\s+sở|kho|trường|bệnh\s+viện|công\s+trường|viện'))


_GO_DUOC = {'đã', 'đang', 'sẽ', 'phải', 'cần', 'nên', 'liên quan', 'trọng điểm', 'trọng yếu', 'nghiêm trọng', 'then chốt', 'chủ chốt', 'bền vững', 'đặc biệt', 'thường xuyên', 'nghiêm minh'}
def sua_nho(g, c, tren='', con_dung=lambda c: True, sau=4):
    """QĐ-101 · Câu viết lại tốt, chỉ thừa một hai chữ ("sẽ", "phải", "liên quan", chủ ngữ tự thêm) hoặc mất nhãn đầu dòng: gỡ đúng chữ ấy thay vì bỏ cả câu.
    Chỉ xóa chữ máy thêm hoặc trả lại nhãn của câu gốc, không thêm chữ nào khác. Không cứu được thì trả ''."""
    hoa = lambda t: (t := re.sub(r'\s+([,.;:])', r'\1', re.sub(r'\s+', ' ', t)).strip().lstrip(' ,'))[:1].upper() + t[1:]
    hang = [(c, 0)]; xem = {c}
    while hang:
        c, k = hang.pop(0); ly = doi_y(g, c, tren)
        if not ly:
            if con_dung(c): return c
            continue
        if k >= sau: continue
        m = re.search('“(.+?)”', ly); x = m[1] if m else ''; R = []
        if ly.startswith('thêm chủ ngữ'):
            d = ' '.join(g.split()[:2]); i = re.search(re.escape(d).replace(r'\ ', r'\s+'), c, re.I)
            if i and len(c[:i.start()].split()) <= 14: R.append(hoa(c[i.start():]))
        elif ly.startswith('bỏ nhãn liệt kê'):
            n = re.match(r'([^:.;]{2,70}):\s+', g)[1]
            if _am(c)[:1] != _am(n)[:1]: R.append(n + ': ' + (c if re.match(r'\S*[A-ZĐ]\S*\s+[A-ZĐ]', c) or _DAU_AI.match(c) else c[:1].lower() + c[1:]))
        elif x in _GO_DUOC or x.split(' ')[0] in ('đảm', 'bảo'):
            p = _CH + re.escape(x).replace(r'\ ', r'\s+') + (r'(?:\s+(?:cho|rằng|việc))?' if x.split(' ')[0] in ('đảm', 'bảo') else '') + _HET
            co_ = {m[1].lower() for m in re.finditer(p + r'\s+([\wÀ-ỹ]+)', g, re.I)}                 # chữ đi liền sau trong câu gốc: chỗ ấy không phải chữ máy thêm
            for i in sorted(re.finditer(p, c, re.I), key=lambda i: (re.match(r'\s*([\wÀ-ỹ]*)', c[i.end():])[1].lower() in co_, i.start())):
                sau_, ve = c[i.end():].lstrip(), re.split(r'(?<=[.;:,])\s', c[:i.start()])[-1]
                if x in ('phải', 'cần', 'sẽ', 'nên') and re.match(r'(?:Khi|Nếu|Đối\s+với|Trường\s+hợp|Những|Tại\s+(?:những|các)|Nơi\s+nào|Chỗ\s+nào)\s', ve.strip(), re.I): R.append(re.sub(r',?\s*$', '', c[:i.start()]) + (' ' if re.search(_CH + 'thì' + _HET, ve) else ' thì ') + sau_); continue      # "Khi phát hiện ổ dịch phải xử lý" → "… thì xử lý"
                if x in ('phải', 'cần', 'nên') and re.match(r'(?:được|có|là|bị|không)\s', sau_): continue      # "cần được xử lý" mà bỏ "cần" thì thành chuyện đã xong
                if x == 'liên quan' and re.match(r'(?:đến|tới|trong|về)\s', sau_): continue
                R.append(hoa(re.sub(r'(?:\s+có)?\s+$', ' ', c[:i.start()]) if x == 'liên quan' else c[:i.start()]) + ('' if not c[:i.start()].strip() else ' ') + sau_ if c[:i.start()].strip() else hoa(sau_))
        for r in R:
            r = re.sub(r',\s*,', ',', re.sub(r'\s+([,.;:])', r'\1', re.sub(r'\s+', ' ', r))).strip()
            if r not in xem and len(r) > 12: xem.add(r); hang.append((r, k + 1))
    return ''


def mat_ve(g, c):
    """QĐ-102 · Vế của câu gốc không còn dấu vết ở câu viết lại ("lo cho tốt kế hoạch làm luật" bị bỏ hẳn). So theo đúng thứ tự chữ, nên chữ trùng ở vế khác không che được."""
    import difflib
    V, A = [], []
    for v in re.split(r'[,;:.!?()]+(?=\s|$)', g):
        w = _am(v); V.append((len(A), len(A) + len(w), v.strip())); A += w
    B = _am(c); khop = set()
    for i, j, n in difflib.SequenceMatcher(None, A, B, autojunk=False).get_matching_blocks(): khop |= set(range(i, i + n))
    for a, b, v in V:
        nd = [i for i in range(a, b) if A[i] not in _THUA]
        if len(nd) >= 3 and sum(i in khop for i in nd) < .25 * len(nd) and sum(A[i] in set(B) for i in nd) < .8 * len(nd): return v
    return ''


_GAY = r'(?<![\wÀ-ỹ])(?:(?:phải|cần|để|nhằm)\s+an\s+toàn\s+(?:cho|về)|(?:để|nhằm|cho)\s+tính\s+[\wÀ-ỹ]+)(?![\wÀ-ỹ])'      # "phải an toàn cho người", "để tính chặt chẽ"
_DUOC_LAP = set('nội dung|phong trào|tháo gỡ|lao động|triển khai|số nhà|trường hợp|khu vực|đối với|thực hiện|phối hợp|cơ quan|người dân|nhân dân|ủy ban|thành phố|chính phủ|thẩm quyền|kiến nghị|đơn vị|địa phương|quy định|pháp luật|bảo đảm|tổ chức|xây dựng|kế hoạch|báo cáo|dự án|văn bản|giai đoạn|liên quan'.split('|'))
def _lap_cum(g, c):
    """Cụm hai chữ có nghĩa nhắc lại sát nhau mà câu gốc không nhắc ("những tồn tại, hạn chế còn tồn tại"), hoặc nguyên một cụm bảy chữ nói hai lần trong câu."""
    from collections import Counter
    A, B = _am(g), _am(c); dem = lambda W, n: Counter(tuple(W[i:i + n]) for i in range(len(W) - n + 1))
    a7, a2 = dem(A, 7), dem(A, 2)
    for k, v in dem(B, 7).items():
        if v > max(1, a7[k]): return ' '.join(k)
    for k, v in dem(B, 2).items():
        if v > max(1, a2[k]) and (not set(k) & _THUA or k == ('tồn', 'tại')) and ' '.join(k) not in _DUOC_LAP and not any(w.isdigit() for w in k):
            i = [m.start() for m in re.finditer(r'\W+'.join(k), c.lower())]
            if len(i) >= 2 and i[1] - i[0] <= 24: return ' '.join(k)
    return ''


def doi_y(g, c, tren=''):
    import chu_tat, viet_lai as VL
    mo = lambda t: chu_tat.mo(CY.mo_viet_tat(t), '', ep=True)[0]; G = re.sub(r'\s+', ' ', mo(g) + ' ' + VL.cau_tho(mo(g))); C = re.sub(r'\s+', ' ', c); T = mo(tren); g1 = re.sub(r'\s+', ' ', mo(g)); G = re.sub(r'(?<=,)\s+nên(?=\s)|(?<![\wÀ-ỹ])nên(?=\s+(?:phải|cần|chưa|không|mới|đã)\s)', ' do đó', G)      # ", nên phải" là chữ nối, không phải mức độ
    for w in _THOI:
        dem = lambda x: len(re.findall(_CH + w + _HET, x, re.I))
        if dem(C) > dem(g1) + (w == 'đã') * len(re.findall(_CH + 'rồi' + _HET, g, re.I)): return f'thêm “{w}”'
    for N in _MUC:
        if _dem_cum(N, G) and not _dem_cum(N, C) and not (N[0] in ('nên', 'cần') and not _dem_cum(('có thể', 'được phép', 'khuyến khích', 'nên', 'cần', 'phải'), C) and N[0] == 'cần'): return f'bỏ mức độ “{next(x for x in N if _dem_cum((x,), G))}”'
        if _dem_cum(N, C) and not _dem_cum(N, G) and not (N[0] == 'có thể' and re.search(r'[\wÀ-ỹ]\s+được(?=\s*[.,;]|\s+(?:thì|cho|ngay)|$)', G)) and not (N[0] == 'cần' and _dem_cum(('nhớ', 'đừng', 'lo'), G)): return f'thêm mức độ “{next(x for x in N if _dem_cum((x,), C))}”'
    for m in re.finditer(_CH + '(?:' + _AI + ')' + _HET, C, re.I):
        x = re.sub(r'\s+', ' ', m[0].lower()); goc = re.sub(r'^(?:các) ', '', x)
        if (b_ := re.match(r'(?:cơ\s+quan|đơn\s+vị|lực\s+lượng)\s+(báo\s+chí|chức\s+năng|truyền\s+thông|công\s+an|quân\s+đội|chuyên\s+môn)', C[m.start():], re.I)) and _co(re.sub(r'\s+', r'\\s+', b_[1]), G): continue      # "báo chí" → "các cơ quan báo chí"
        if re.match(_CO_TQ, C[m.start():], re.I) and re.search(r'có\s+thẩm\s+quyền', G, re.I): continue
        if x == 'trung ương' and re.search(r'thành\s+phố\s+trực\s+thuộc\s+$', C[:m.start()], re.I) and re.search(r'các\s+tỉnh,\s+thành\s+phố', G, re.I): continue      # cách gọi đủ của "các tỉnh, thành phố"
        if not _co(re.escape(goc).replace(r'\ ', r'\s+'), G + ' ' + T) and not _dem_cum(_TUONG_DUONG.get(goc, ()), G): return f'thêm “{x}”'
    for m in re.finditer(_CH + '(?:' + _PHAM_VI + ')' + _HET, C, re.I):
        x = re.sub(r'\s+', ' ', m[0].lower())
        if x == 'trên địa bàn' and (n_ := re.match(r'\s+([\wÀ-ỹ]+\s+[\wÀ-ỹ]+)', C[m.end():])) and _co(r'(?:ở|tại|trong)\s+(?:địa\s+bàn\s+)?' + re.sub(r'\s+', r'\\s+', n_[1]), G): continue      # "ở tỉnh X" → "trên địa bàn tỉnh X"
        if not _co(re.escape(x).replace(r'\ ', r'\s+'), G) and not _dem_cum(_PV_DUONG.get(x, ()), G): return f'thêm phạm vi “{x}”'
    for m in re.finditer(_CH + '(?:' + _QUYEN + ')' + _HET, C, re.I):
        x = re.sub(r'\s+', ' ', m[0].lower())
        if not _co(re.escape(x).replace(r'\ ', r'\s+'), G) and not _dem_cum(_QUYEN_DUONG.get(x, ()), G): return f'thêm “{x}”'
    for x, goc in _THEM_NANG:                                                        # sự kiện, lời bảo đảm không có trong câu gốc
        m = re.search(_CH + '(?:' + x + ')' + _HET, C, re.I)
        if m and not re.search(_CH + '(?:' + x + '|' + goc + ')' + _HET, G, re.I): return f'thêm “{re.sub(chr(92) + "s+", " ", m[0].lower())}”'
    if (d_ := re.search(_CH + r'([\wÀ-ỹ]+)\s+được\s+(ngay|luôn|liền)' + _HET, g1, re.I)) and not re.search(_CH + re.escape(d_[1]) + r'\s+được' + _HET + r'|có\s+thể|sẵn\s+sàng', C, re.I): return f'mất chữ “được” ở “{d_[1]} được {d_[2]}”'      # "phải vận hành được ngay" là sẵn sàng, không phải lệnh vận hành ngay
    if _co(r'ghi\s+(?:lại|nhận|tên|danh\s+sách)|lập\s+danh\s+sách', g1) and not _co(r'ghi\s+(?:lại|nhận|tên|danh\s+sách|chép|sổ)|lập\s+danh\s+sách|thống\s+kê|tổng\s+hợp', C): return 'mất việc “ghi lại”'
    if (t_ := re.search(_CH + r'tổ\s+(?!chức|quốc|dân|hợp|máy|trưởng|công\s+tác)([a-zà-ỹ]+)' + _HET, g1)) and not _co(r'tổ\s+' + t_[1], C) and _co(r'tổ\s+chức\s+' + t_[1], C): return f'“tổ {t_[1]}” thành “tổ chức {t_[1]}”'
    if (la_ := _lap_cum(g1, C)): return f'lặp “{la_}”'
    if (la_ := re.search(_GAY, C, re.I)): return f'câu gãy “{la_[0]}”'
    if g1.count('…') > C.count('…'): return 'lấp chỗ để trống'
    if (o := next((x for x in re.findall(r'\[[^\]\[]{2,30}\]', g1) if x not in C), '')): return f'mất ô “{o}”'
    if len(re.findall(_CH + 'hơn' + _HET, g1, re.I)) > len(re.findall(_CH + '(?:hơn|nhất|trên|vượt|quá|tăng|thêm)' + _HET, C, re.I)): return 'mất chữ “hơn”'
    ngoac = lambda t: re.findall(r'\(([^()]*\s[^()]*\s[^()]*)\)', t)
    if ngoac(g1) and '(' not in C and any(sum(w in set(_am(C)) for w in x_) < .8 * len(x_) for x in ngoac(g1) for x_ in [[w for w in _am(x) if w not in _THUA]]): return 'bỏ ngoặc đơn'
    so = lambda t: {x.lstrip('0') or '0' for x in re.findall(r'\d+', t)}; chu_so = {'một': '1', 'hai': '2', 'ba': '3', 'bốn': '4', 'năm': '5', 'sáu': '6', 'bảy': '7', 'tám': '8', 'chín': '9', 'mười': '10', 'đôi': '2'}
    if (la := so(C) - so(G) - {chu_so[w] for w in _am(g1) if w in chu_so}): return f'thêm số “{sorted(la)[0]}”'      # số có ở đề mục mà câu gốc không nói
    dau = _DAU_AI.match(C); g0 = re.sub(r'^(?:Giao|Yêu\s+cầu|Đề\s+nghị)\s+', '', g1)
    if dau and not re.match(re.escape(' '.join(C.split()[:2])).replace(r'\ ', r'\s+'), g0, re.I) and not re.match(r'(?:Các\s+)?(?:Bộ|Sở|Ủy|Thủ|Phó|Chủ|Văn|Ngân|Tập|Tổng|Chính|Quốc|Lãnh)\s', g0): return 'thêm chủ ngữ “' + ' '.join(C.split()[:5]) + '”'
    chu = lambda x: ' ' + ' '.join(_am(x)) + ' '
    gop_ = bool(re.search(r'(?:Các|các)\s+Bộ\s*:\s*[A-ZĐ]', C)); C_ = re.sub(r'(?:Các|các)\s+Bộ\s*:\s*', '', C) if gop_ else C
    for x in _ten(re.sub(r'^(?:Cùng|Giao|Nhờ|Theo|Với|Tại|Do|Để|Khi|Các)\s+(?=[A-ZĐ])', '', g1)):
        if gop_ and x.startswith('Bộ ') and chu(x[3:]) in chu(C_): continue      # "Bộ A, Bộ B" gộp thành "Các Bộ: A, B"
        if chu(x) not in chu(C): return f'đổi tên “{x}”'
        if len(x.split()) >= 3 and not re.search(re.escape(x).replace(r'\ ', r'\s+'), C, re.I): return f'xé tên “{x}”'
    for x in _ten(C):
        if chu(x) not in chu(G + ' . ' + T): return f'thêm tên “{x}”'
    nhan = re.match(r'([^:.;]{2,70}):\s+\S', g1)
    if nhan and _am(C)[:4] != _am(nhan[1])[:4] and not _DAU_AI.match(nhan[1]) and not re.match(r'[^:]{2,110}:\s', C) and not re.match(r'(?:Về|Đối\s+với|Nhận\s+định|Tình\s+hình|Trường\s+hợp)', nhan[1]) and not set(_am(nhan[1])) - _THUA <= set(_am(C)[:len(nhan[1].split()) + 6]): return 'bỏ nhãn liệt kê “' + nhan[1][:40] + '”'
    for giu, thay in _BO_KHONG:
        x = next((x for x in giu if _dem_cum((x,), re.sub(r'(?<![\wÀ-ỹ])[Cc]hỉ\s+cho(?=\s+(?:người\s+)?dân\s)', 'hướng dẫn', g1))), None)
        if x and not _dem_cum(thay, C): return f'mất chữ “{x}”'
    if len(re.findall(_CH + r'đối\s+với' + _HET, g1, re.I)) > len(re.findall(_CH + r'(?:đối\s+với|với|của|cho|về|trong)' + _HET, C, re.I)) or (m := re.search(r'(?<=\S\s)đối\s+với\s+((?:[\wÀ-ỹ]+\s+){1,3}[\wÀ-ỹ]+)', g1, re.I)) and not re.search(r'đối\s+với', C, re.I) and sum(w in _am(C) for w in _am(m[1])) < .75 * len(_am(m[1])): return 'mất phạm vi “đối với …”'      # "đối với bên đứng ra thu" mà bỏ thì việc rộng ra
    if any(not re.search(r'số\s+' + re.escape(x) + r'(?!\d)', G) for x in re.findall(r'(?<![\wÀ-ỹ])số\s+(\d+(?:[.,]\d+)?)(?![\d/])', C)): return 'thêm chữ “số” trước con số'
    ga, ca = _am(G), _am(C); gs, cs, ts = set(ga), set(ca), set(_am(T)); them = [w for w in dict.fromkeys(ca) if w not in gs and w not in _DEM and w not in ts]; g1a = _am(g1); bot = [w for w in dict.fromkeys(g1a) if w not in cs and w not in _THUA]
    n = max(1, len(set(g1a))); xoa = [w for w in _am(VL.cau_tho(g1))]; xoa = [(a, b) for a, b in zip(xoa, xoa[1:]) if not {a, b} & (cs | _THUA | _DEM)]
    xoa = [x for x in xoa if x != ('tập', 'trung') or not re.search(r'tập\s+trung\s+(?:chỉ\s+đạo|triển\s+khai|thực\s+hiện|rà\s+soát|xử\s+lý|giải\s+quyết|khắc\s+phục|tháo\s+gỡ|hoàn\s+thiện)', g1, re.I)]
    if xoa: return 'mất cụm “' + ' '.join(xoa[0]) + '”'
    if (v_ := mat_ve(VL.cau_tho(g1), C)): return 'mất vế “' + v_[:60] + '”'
    if len(them) > max(3, .2 * n): return 'thêm nhiều chữ: ' + ' '.join(them[:8])
    if len(bot) > max(3, .2 * n): return 'bỏ nhiều chữ: ' + ' '.join(bot[:8])
    for a, b in re.findall(r'(?=(?<![\wÀ-ỹ])([\wÀ-ỹ]+)\s+([\wÀ-ỹ]+))', G.lower()):      # "thông tin công nghệ" → "thông tin, công nghệ"
        if len(a) > 1 and len(b) > 1 and a not in ('mắt', 'nay', 'tới', 'này', 'đó', 'trên', 'sau') and a not in _THUA and b not in _THUA and re.search(_CH + re.escape(a) + r',\s+' + re.escape(b) + _HET, C.lower()) and not re.search(_CH + re.escape(a) + r'\s+' + re.escape(b) + _HET, C.lower()): return f'tách “{a} {b}” bằng dấu phẩy'
    chung = [w for w in g1a if w in cs and w not in _THUA and w not in _DEM]; ch2 = [w for w in ca if w in set(chung)]
    mot = [w for w in chung if chung.count(w) == 1 and ch2.count(w) == 1]; mo2 = [w for w in ch2 if w in set(mot)]
    if len(mot) >= 4 and _lcs(mot, mo2) < min(len(mot) - 1, .93 * len(mot)): return 'đảo thứ tự các vế'
    cap = lambda A: [(a, b) for a, b in zip(A, A[1:]) if a not in _THUA and b not in _THUA]; X, Y = cap(g1a), cap(ca); X = [x for x in X if X.count(x) == 1 and Y.count(x) == 1]; Y = [y for y in Y if y in set(X)]
    if len(X) >= 2 and _lcs(X, Y) < len(X): return 'đảo thứ tự các vế'      # "cho kiểm điểm các sở, ngành" → "chỉ đạo các sở, ngành kiểm điểm": đổi người bị kiểm điểm thành người kiểm điểm
    return ''
