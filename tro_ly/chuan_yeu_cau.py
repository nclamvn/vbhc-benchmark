"""QĐ-83 · Chuẩn hóa ô "Yêu cầu thêm" trước khi đưa cho mô hình. Bút phê thật có câu dặn nội bộ ("Vụ NC soạn gấp… Trình PCN … ký") và chữ viết tắt; mô hình bám sát yêu cầu thì chép luôn cả hai vào văn bản.
chuan(yêu cầu, loại) → {'y': yêu cầu đã chuẩn, 'dan': câu dặn đã tách, 'ky': {'chuc', 'ten'} hoặc None, 'noi_nhan': [nơi nhận được dặn], 'chua_ro': [chữ viết tắt không chắc nghĩa]}. Tất định; chữ có hai nghĩa thì giữ nguyên và báo người soạn."""
import re
import chu_tat, loi_dan
BO = {'YT': 'Y tế', 'TC': 'Tài chính', 'QP': 'Quốc phòng', 'CA': 'Công an', 'XD': 'Xây dựng', 'NG': 'Ngoại giao', 'TP': 'Tư pháp', 'NV': 'Nội vụ', 'GTVT': 'Giao thông vận tải', 'TNMT': 'Tài nguyên và Môi trường', 'TN&MT': 'Tài nguyên và Môi trường', 'KHĐT': 'Kế hoạch và Đầu tư', 'KH&ĐT': 'Kế hoạch và Đầu tư',
      'KHCN': 'Khoa học và Công nghệ', 'KH&CN': 'Khoa học và Công nghệ', 'TTTT': 'Thông tin và Truyền thông', 'TT&TT': 'Thông tin và Truyền thông', 'LĐTBXH': 'Lao động - Thương binh và Xã hội', 'LĐTB&XH': 'Lao động - Thương binh và Xã hội', 'GDĐT': 'Giáo dục và Đào tạo', 'GD&ĐT': 'Giáo dục và Đào tạo',
      'NNPTNT': 'Nông nghiệp và Phát triển nông thôn', 'NN&PTNT': 'Nông nghiệp và Phát triển nông thôn', 'NNMT': 'Nông nghiệp và Môi trường', 'NN&MT': 'Nông nghiệp và Môi trường', 'VHTTDL': 'Văn hóa, Thể thao và Du lịch', 'DTTG': 'Dân tộc và Tôn giáo', 'CT': 'Công Thương'}
_B = '|'.join(sorted(map(re.escape, BO), key=len, reverse=True)); _TB = '|'.join(sorted({re.escape(x) for x in BO.values()}, key=len, reverse=True))
_B1 = '|'.join(sorted((re.escape(x) for x in BO if x != 'CT'), key=len, reverse=True))      # "BCT" có hai nghĩa, xử lý riêng
_RO = [x for x in BO if len(x.replace('&', '')) >= 4]                                         # viết tắt dài, không lẫn với chữ khác: mở cả khi đứng một mình
_t, _s = r'(?<![\wÀ-ỹ/&-])', r'(?![\wÀ-ỹ/&]|-[A-ZĐ])'
_SO = '|'.join(sorted((re.escape(x) for x in BO if x not in ('CA', 'QP', 'NG', 'TP')), key=len, reverse=True)) + '|TP(?=\\s*(?:[:,;.)]|$))'      # tên sở viết tắt
LOAI_VB = {'QĐ': 'Quyết định', 'NQ': 'Nghị quyết', 'NĐ': 'Nghị định', 'TT': 'Thông tư', 'CT': 'Chỉ thị', 'TB': 'Thông báo', 'CĐ': 'Công điện', 'KL': 'Kết luận', 'KH': 'Kế hoạch', 'TTr': 'Tờ trình', 'CV': 'Công văn', 'VB': 'văn bản', 'BC': 'Báo cáo'}
# dùng cả trong thân bài: những chữ không bao giờ được để trong văn bản
_NANG = [(r'Cổng\s+TTĐT', 'Cổng Thông tin điện tử'), (r'ĐH(?=\s+(?:[XVI]+(?![a-zà-ỹ])|Đảng|đảng|lần|Hội|Đoàn|Công đoàn))', 'Đại hội'), (r'Cục KSTTHC', 'Cục Kiểm soát thủ tục hành chính'), (r'(?:BT-CN|BTCN)(?:\s+VPCP)?', 'Bộ trưởng, Chủ nhiệm Văn phòng Chính phủ'), (r'PCN\s+VPCP', 'Phó Chủ nhiệm Văn phòng Chính phủ'), (r'PCN', 'Phó Chủ nhiệm'), (r'PTTg(?:CP)?\s+(?:Thường\s+trực|TT)', 'Phó Thủ tướng Thường trực Chính phủ'), (r'PCT\s+TT', 'Phó Chủ tịch Thường trực'), (r'PTTg(?:CP)?', 'Phó Thủ tướng Chính phủ'), (r'TTg(?:CP)?', 'Thủ tướng Chính phủ'),
         (r'BT(?=\s+(?:Tỉnh|Thành|Huyện|Đảng)\s+ủy)', 'Bí thư'), (r'PCT\s+UBND', 'Phó Chủ tịch Ủy ban nhân dân'), (r'CT\s+UBND', 'Chủ tịch Ủy ban nhân dân'), (r'PCT', 'Phó Chủ tịch'), (r'BCĐ', 'Ban Chỉ đạo'), (r'VPCP', 'Văn phòng Chính phủ'), (r'NHNN', 'Ngân hàng Nhà nước Việt Nam'), (r'UB\s?QLV(?:NN|\s+[Nn]hà\s+nước)?(?:\s+tại\s+(?:DN(?:NN)?|(?:các\s+)?doanh\s+nghiệp))?', 'Ủy ban Quản lý vốn nhà nước tại doanh nghiệp'), (r'BHXH\s+VN', 'Bảo hiểm xã hội Việt Nam'), (r'NHPTVN', 'Ngân hàng Phát triển Việt Nam'), (r'CCT(?=\s+(?:huyện|quận|khu vực|KV|thành phố|TP|thị xã|[A-ZĐ][a-zà-ỹđ]))', 'Chi cục Thuế'), (r'BHXH', 'bảo hiểm xã hội'), (r'BHYT', 'bảo hiểm y tế'),
         (r'TP\.?\s?HCM', 'Thành phố Hồ Chí Minh'), (r'DN(?:NN)?', 'doanh nghiệp'), (r'NĐT', 'nhà đầu tư'), (r'ATTP', 'an toàn thực phẩm'), (r'PCCC', 'phòng cháy, chữa cháy'), (r'CNCH', 'cứu nạn, cứu hộ'), (r'TTHC', 'thủ tục hành chính'), (r'GPMB', 'giải phóng mặt bằng'), (r'CNTT', 'công nghệ thông tin'), (r'CSDL', 'cơ sở dữ liệu'), (r'BVMT', 'bảo vệ môi trường'),
         (r'CCCD', 'căn cước công dân'), (r'KCN', 'khu công nghiệp'), (r'KDC', 'khu dân cư'), (r'NSNN', 'ngân sách nhà nước'), (r'NSTW', 'ngân sách trung ương'), (r'NSĐP', 'ngân sách địa phương'), (r'VBQPPL', 'văn bản quy phạm pháp luật'), (r'ĐBSCL', 'Đồng bằng sông Cửu Long'), (r'GCN', 'giấy chứng nhận'), (r'QLDA', 'quản lý dự án'),
         (r'[Cc]ty(?=\s+(?:TNHH|CP|Cổ phần|[A-ZĐÀÁẢÃẠĂẰẮẲẴẶÂẦẤẨẪẬÈÉẺẼẸÊỀẾỂỄỆÌÍỈĨỊÒÓỎÕỌÔỒỐỔỖỘƠỜỚỞỠỢÙÚỦŨỤƯỪỨỬỮỰỲÝỶỸỴ]))', 'Công ty'), (r'[Cc]ty', 'công ty'), (r'DA', 'dự án'), (r'XHH', 'xã hội hóa'), (r'PTNT', 'Phát triển nông thôn'), (r'QLNN', 'quản lý nhà nước'), (r'TCTD', 'tổ chức tín dụng'), (r'ĐVHC', 'đơn vị hành chính'), (r'(?<!Luật )TCCQĐP', 'tổ chức chính quyền địa phương'), (r'TCCQĐP', 'Tổ chức chính quyền địa phương'), (r'(?<=Luật )TCCP', 'Tổ chức Chính phủ'),
         (r'ĐKDN', 'đăng ký doanh nghiệp'), (r'SDĐ', 'sử dụng đất'), (r'VPĐK(?:\s+[Đđ]ất đai)?', 'Văn phòng Đăng ký đất đai'), (r'HĐQT', 'Hội đồng quản trị'), (r'GPKD', 'giấy phép kinh doanh'), (r'ĐTNN', 'đầu tư nước ngoài'), (r'TTTM', 'trung tâm thương mại'), (r'KSTTHC', 'kiểm soát thủ tục hành chính'), (r'ĐTM', 'đánh giá tác động môi trường'), (r'ANTT', 'an ninh, trật tự'), (r'TTATGT', 'trật tự, an toàn giao thông'), (r'ATGT', 'an toàn giao thông'), (r'TNGT', 'tai nạn giao thông'),
         (r'ATLĐ', 'an toàn lao động'), (r'KTTV', 'khí tượng thủy văn'), (r'PCTT', 'phòng, chống thiên tai'), (r'BKS', 'biển kiểm soát'), (r'NTM', 'nông thôn mới'), (r'LĐLĐ', 'Liên đoàn Lao động'), (r'BĐBP', 'Bộ đội Biên phòng'), (r'BVĐK', 'Bệnh viện Đa khoa'), (r'BVTC', 'bản vẽ thi công'), (r'THCS', 'trung học cơ sở'), (r'THPT', 'trung học phổ thông'), (r'DSVH', 'Di sản văn hóa'), (r'VPTW(?=\s+Đảng)', 'Văn phòng Trung ương'), (r'VPTW', 'Văn phòng Trung ương Đảng'), (r'VPQH', 'Văn phòng Quốc hội'), (r'ĐBQH', 'đại biểu Quốc hội'),
         (r'(?i:PT\s?KT\s?[-–]\s?XH)', 'phát triển kinh tế - xã hội'), (r'CTN', 'Chủ tịch nước'), (r'TBT', 'Tổng Bí thư'), (r'UBTW', 'Ủy ban Trung ương'), (r'TG&DV', 'Tuyên giáo và Dân vận'), (r'NCC', 'Người có công'), (r'QPAN|QP-AN|QP,\s*AN', 'quốc phòng, an ninh'), (r'CMT8', 'Cách mạng Tháng Tám'), (r'THVN', 'Truyền hình Việt Nam'), (r'TNVN', 'Tiếng nói Việt Nam'), (r'TNCS\s+HCM', 'Thanh niên Cộng sản Hồ Chí Minh'), (r'KT-XH', 'kinh tế - xã hội'), (r'CBCCVC', 'cán bộ, công chức, viên chức'), (r'NLĐ', 'người lao động'), (r'TAND', 'Tòa án nhân dân'), (r'VKSND', 'Viện kiểm sát nhân dân'), (r'TCT', 'Tổng công ty'),
         (r'DTLCP', 'dịch tả lợn Châu Phi'), (r'LMLM', 'lở mồm long móng'), (r'VDNC', 'viêm da nổi cục'), (r'MTTQ(?:\s+VN)?', 'Mặt trận Tổ quốc Việt Nam'), (r'ĐSVN', 'Đường sắt Việt Nam'), (r'KTNN', 'Kiểm toán nhà nước'), (r'đ/c', 'đồng chí'), (r'[Aa]pp', 'ứng dụng'), (r'[Ww]eb(?:site)?', 'trang thông tin điện tử'), (r'CSBL', 'cơ sở bán lẻ'), (r'GP(?=\s+(?:lập|kinh|xây|hoạt|hành|khai|môi|trên))', 'giấy phép')]
_NHE = [(r'(?<=khống )CP|(?<=đội )CP|(?<=giảm )CP(?!\s*[A-ZĐ])|(?<=tiết kiệm )CP', 'chi phí'), (r'TK(?=\s*,\s*(?:DT|dự toán)(?![\wÀ-ỹ]))', 'thiết kế'), (r'(?<=TK, )DT|(?<=thiết kế, )DT|(?<=lập )DT', 'dự toán'), (r'(?<=đội )TMĐT|(?<=giảm )TMĐT|(?<=tăng )TMĐT|(?<=điều chỉnh )TMĐT|TMĐT(?=\s+(?:dự án|DA|công trình))', 'tổng mức đầu tư'), (r'(?<=thức hóa |xử lý |phát hiện |hành vi |xử phạt |sai phạm, )VP', 'vi phạm'), (r'(?<=[Cc]ảng )HK', 'hàng không'), (r'CN(?=\s+phụ\s+trợ)', 'công nghiệp'), (r'(?<=\d )CV', 'công văn'), (r'(?<= và )BT(?=\s+[A-ZĐ][a-zà-ỹđ])', 'Bộ trưởng'), (r'Luật PPP', 'Luật Đầu tư theo phương thức đối tác công tư'), (r'(?<=phương thức )PPP', 'đối tác công tư'), (r'ENT', 'kiểm tra nhu cầu kinh tế'), (r'(?<=vốn |sản |quan |toán |sách )NN', 'nhà nước'), (r'(?<=Đảng, )NN', 'Nhà nước'), (r'(?<=Chỉ đạo )QG|(?<=Triển lãm )QG|(?<=Trung tâm )QG', 'Quốc gia'), (r'QG', 'quốc gia'), (r'(?<=nhà ở |an sinh |kinh tế |kinh tế, )XH', 'xã hội'), (r'(?<=di sản |Di sản |phi vật thể )VH', 'văn hóa'), (r'VB', 'văn bản'), (r'BV(?=\s+[A-ZĐÀÁẢÃẠĂẰẮẲẴẶÂẦẤẨẪẬÈÉẺẼẸÊỀẾỂỄỆÌÍỈĨỊÒÓỎÕỌÔỒỐỔỖỘƠỜỚỞỠỢÙÚỦŨỤƯỪỨỬỮỰỲÝỶỸỴ])', 'Bệnh viện'), (r'BV', 'bệnh viện'),
        (r'HĐ(?=\s+(?:trước\s+hạn|BOT|BT\b|PPP|lao\s+động|thuê|mua))|(?<=chấm dứt )HĐ|(?<=ký )HĐ|(?<=thanh lý )HĐ|(?<=thực hiện )HĐ', 'hợp đồng'), (r'BCĐQG', 'Ban Chỉ đạo Quốc gia'), (r'KL(?=\s+\d+\s+(?:về|của|khóa|khoá|ngày)(?![\wÀ-ỹ]))', 'Kết luận'), (r'ND(?=\s+(?:vượt|nêu|trên|này|khác|cần|còn|chính|sau|gì|của|thuộc|ngoài))|(?<=các |một số |những |từng )ND', 'nội dung'), (r'(?<=cho |với |giúp )ND(?=\s*(?:[,;]|và|DN|biết))', 'người dân'), (r'NH(?=\s+(?:Phát triển|Chính sách|Nhà nước|Hợp tác xã)(?:\s|$))', 'Ngân hàng'),
        (r'QH(?=\s+(?:trước|khóa|khoá|vào|tại\s+[Kk]ỳ|ở\s+[Kk]ỳ)(?![\wÀ-ỹ]))', 'Quốc hội'), (r'(?<=đất đai, )QH|QH(?=,\s+(?:xây dựng|đất đai|kiến trúc))|(?<=đồ án )QH', 'quy hoạch'), (r'(?<=trình |của |gửi |cáo )QH|QH(?=\s+(?:đã\s+)?(?:giao|quyết\s+nghị|yêu\s+cầu|phê\s+chuẩn|ban\s+hành))|(?<=Thư ký )QH|QH(?=\s+(?:thông qua|xem xét|cho ý kiến))', 'Quốc hội'), (r'HĐ(?=\s+(?:BT|BOT|PPP|BTO|lao động|mua|thuê|xây))', 'hợp đồng'), (r'(?<=loại |theo |ký )HĐ', 'hợp đồng'), (r'(?<=của |tịch |viên |trong |lập )HĐ|HĐ(?=\s+(?:dùng|thẩm định|gồm|họp|có|tự))', 'Hội đồng'), (r'(?<=\d )KH|KH(?=\s+[a-zà-ỹđ])', 'kế hoạch'), (r'(?<=\d )BC|BC(?=\s+[a-zà-ỹđ])', 'báo cáo'), (r'KL(?=\s+(?:họp|cuộc|của|chuyến))', 'kết luận'), (r'LĐ(?=\s+(?:UBND|Bộ|Sở|Vụ|tỉnh|VP|Cục|Ủy))', 'Lãnh đạo'),
        (r'TT(?=\s+(?:Tỉnh ủy|Thành ủy|Huyện ủy|HĐND|Đảng ủy))', 'Thường trực'), (r'TT(?=\s+(?:Hội chợ|Hội nghị|Triển lãm))', 'Trung tâm'), (r'BTV', 'Ban Thường vụ'), (r'BCH', 'Ban Chấp hành'), (r'(?<=phối hợp |cùng |chỉ đạo )CA', 'công an'), (r'CT(?=\s+(?:Tổng|HĐQT|Hội|Hội đồng))', 'Chủ tịch'), (r'TK', 'tài khoản'), (r'(?<=cơ sở |hộ |sản xuất |sản xuất, )KD', 'kinh doanh'), (r'(?<=tài chính, |đất đai, |xây dựng, )MT', 'môi trường'), (r'(?<=triển |giao |chức |hồi |thành phần )KT', 'kinh tế'),
        (r'VP(?=\s+(?:Chủ tịch|TBT|Tổng Bí thư|CTN|Trung ương|Quốc hội|QH|UBND|Đoàn))', 'Văn phòng'), (r'(?<=luồng |dạy |cho )HS', 'học sinh'), (r'BT(?=\s*,\s*(?:Thứ trưởng|PTTg|CT))|BT(?=\s+(?:các [Bb]ộ|phụ trách))', 'Bộ trưởng'), (r'QL(?=\s+(?:phân cấp|qua|đi))', 'quốc lộ'), (r'(?<=[Cc]ông ty )CP', 'Cổ phần'),
        (r'(?<=các tỉnh, )TP', 'thành phố'), (r'(?<=tỉnh, )TP', 'thành phố'), (r'TP', 'thành phố'), (r'UBND', 'Ủy ban nhân dân'), (r'HĐND', 'Hội đồng nhân dân'), (r'TW', 'Trung ương'), (r'(?<=[Cc]ông ty )CP', 'Cổ phần'), (r'(?<=[Cc]ụm )CN', 'công nghiệp'), (r'CP', 'Chính phủ'), (r'VN', 'Việt Nam'), (r'ĐH(?=\s+[A-ZĐ])', 'Đại học'), (r'QL(?=\s*\d)', 'Quốc lộ'), (r'KL(?=\s+thanh)', 'kết luận'), (r'QH(?=\s+(?:kỳ|khóa|khoá))', 'Quốc hội'), (r'UB', 'Ủy ban'), (r'NMĐHN', 'nhà máy điện hạt nhân'), (r'QH(?=\s+(?:điện|đất|chung|phân|tỉnh|vùng|sử))', 'quy hoạch'), (r'QĐ', 'quyết định'), (r'NQ(?=\s+\d)', 'Nghị quyết'), (r'NQ', 'nghị quyết'), (r'NĐ(?=\s+\d)', 'Nghị định'), (r'NĐ', 'nghị định'), (r'CVP', 'Chánh Văn phòng'), (r'GĐ(?=\s+(?:Sở|Công an|Công ty|Trung tâm|Bệnh viện|BV|Đài|Ban|BQL|Đại học|Học viện|Viện|Kho bạc|Cục|các [Ss]ở|Nhà hát|Bảo tàng|Bảo hiểm|BHXH|[A-ZĐ][a-zà-ỹđ]+\s+[A-ZĐ]))', 'Giám đốc'), (r'HCC', 'hành chính công'), (r'DVC', 'dịch vụ công'), (r'(?<=Ban )QL', 'Quản lý')]
# QĐ-93: chữ viết tắt hay gặp ở cơ quan hành chính mà hai bảng trên và bộ đoán theo ngữ liệu chưa có. Một nghĩa thì viết đủ luôn; nhiều nghĩa thì chỉ viết đủ khi chữ đứng cạnh nói rõ nghĩa.
_THEM = [(r'PTT(?!g|\s+(?:TT|Tg))', 'Phó Thủ tướng'), (r'(?<=Phó )TP(?=\s+(?:[A-ZĐ]{2}|Hành|Tổ|Kinh|Nội|Tư|Tài|Văn|Tổng|Kế|Quản|phòng))', 'Trưởng phòng'), (r'CT(?=\s*(?:[,;]|và|&)\s*(?:các\s+)?(?:PCT|P\.CT|Phó\s+Chủ\s+tịch))', 'Chủ tịch'),
         # QĐ-110
         (r'BCH(?=\s*-?\s*(?:PCTT|PTDS|phòng,?\s+chống|phòng\s+thủ|[Qq]uân\s+sự|QS))', 'Ban Chỉ huy'), (r'TTTU', 'Thường trực Tỉnh ủy'), (r'BTVTU', 'Ban Thường vụ Tỉnh ủy'), (r'UBMTTQ(?:\s*VN)?', 'Ủy ban Mặt trận Tổ quốc Việt Nam'), (r'LĐVP', 'lãnh đạo Văn phòng'), (r'ĐH(?=\s+(?:Cháu\s+ngoan|[Tt]hi\s+đua|đại\s+biểu|Thể\s+dục|TDTT|cổ\s+đông|Công\s+đoàn))', 'Đại hội'),
         (r'CQ(?=\s+(?:địa\s+phương|cấp|cơ\s+sở|các\s+cấp|(?:hai|2)\s+cấp))|(?<=Đảng bộ, )CQ|(?<=cấp ủy, )CQ|(?<=Đảng, )CQ', 'chính quyền'), (r'(?<=chính quyền, )ND|(?<=chính quyền và )ND', 'nhân dân'), (r'(?<=trường |Trường )MN', 'Mầm non'), (r'NK(?=\s+20\d\d\s*[-–])', 'nhiệm kỳ'),
         (r'(?<=/TW của |/TW ngày |ý kiến của |chủ trương của |Nghị quyết của |nghị quyết của |kết luận của |Kết luận của |trình |báo cáo |, )BCT(?=,?\s+(?:và\s+)?(?:BBT|Ban\s+Bí\s+thư|Ban\s+Chấp\s+hành))|(?<=/TW của )BCT|(?<=/TW, )BCT|BCT(?=\s+(?:khóa|khoá|khóa)\s)', 'Bộ Chính trị'), (r'BBT(?=\s*(?:TW|Trung\s+ương|[,;.]|ra|về|chỉ))', 'Ban Bí thư'), (r'(?<=Tổng )TTCP', 'Thanh tra Chính phủ'), (r'TTCP', 'Thanh tra Chính phủ'), (r'TANDTC|TANDTối cao', 'Tòa án nhân dân tối cao'), (r'VKSNDTC', 'Viện kiểm sát nhân dân tối cao'), (r'BTL', 'Bộ Tư lệnh'),
         (r'CTMTQG|CT\s+MTQG', 'Chương trình mục tiêu quốc gia'), (r'MTQG', 'mục tiêu quốc gia'), (r'ĐVSNCL', 'đơn vị sự nghiệp công lập'), (r'VTVL', 'vị trí việc làm'), (r'đk(?!\s*[:=])', 'điều kiện'), (r'gđ(?=\s*(?:\d|[IVX]+|mở|chuẩn|thi))', 'giai đoạn'), (r'KĐTM', 'khu đô thị mới'), (r'KĐT', 'khu đô thị'), (r'KCN', 'khu công nghiệp'), (r'KKT', 'khu kinh tế'), (r'CCN', 'cụm công nghiệp'), (r'h/?dẫn', 'hướng dẫn'), (r'k/?tra', 'kiểm tra'), (r'p/a', 'phương án'), (r'BCĐ\s?TW', 'Ban Chỉ đạo Trung ương'), (r'UBQG\s+ƯPSCTT\s*&\s*TKCN', 'Ủy ban Quốc gia Ứng phó sự cố, thiên tai và Tìm kiếm cứu nạn'), (r'ƯPSCTT\s*&\s*TKCN', 'Ứng phó sự cố, thiên tai và Tìm kiếm cứu nạn'), (r'UBQG', 'Ủy ban Quốc gia'),
         (r'TB(?=\s+ngày\s+\d)', 'Thông báo'), (r'TPBVSK', 'thực phẩm bảo vệ sức khỏe'), (r'TPCN', 'thực phẩm chức năng'), (r'(?<=cân đối |nguồn |dự phòng |vốn |thu |chi )NS', 'ngân sách'), (r'KHKT', 'khoa học và kỹ thuật'), (r'TW(?=\s?\d+\s+(?:khóa|khoá))', 'Trung ương'), (r'(?<=\()TQ(?=\))|(?<=phía |với |sang |từ |bên )TQ', 'Trung Quốc'), (r'QH(?=\s+-\s+Trưởng)|(?<=Chủ tịch )QH', 'Quốc hội'), (r'UBTVQH', 'Ủy ban Thường vụ Quốc hội'), (r'HTQT', 'hợp tác quốc tế'), (r'(?<=di sản |Di sản )TG', 'thế giới'), (r'VQG', 'Vườn quốc gia'), (r'CĐT(?=\s+(?:và|với|phải|có|cam|bàn|chịu|dự|các))|(?<=lẫn |cho |các |của |chọn |với )CĐT', 'chủ đầu tư'), (r'HS,\s*SV', 'học sinh, sinh viên'), (r'QHQT', 'Quan hệ quốc tế'), (r'SHTT', 'sở hữu trí tuệ'), (r'XHH', 'xã hội hóa'), (r'TTHC', 'thủ tục hành chính'), (r'DVC(?:TT)?(?=\s)', 'dịch vụ công'), (r'(?<=[Tt]hành phố |TP |TP\. |tp |cùng |với |giao |và |tại )HN', 'Hà Nội'), (r'QH(?=\s+(?:chi\s+tiết|phân\s+khu|các\s+cấp|ngành|đô\s+thị|sử\s+dụng|xây\s+dựng|chung|tổng))', 'quy hoạch'), (r'QH(?=\s+(?:hoặc|hay|và)\s+(?:UBTVQH|Ủy))|(?<=ra |lên )QH', 'Quốc hội'),
         (r'SXKD', 'sản xuất, kinh doanh'), (r'CSKD', 'cơ sở kinh doanh'), (r'CSSX', 'cơ sở sản xuất'), (r'(?<=[Vv]ốn )CSH', 'chủ sở hữu'), (r'PCTNTC|PCTN,\s*TC', 'phòng, chống tham nhũng, tiêu cực'), (r'PCTN', 'phòng, chống tham nhũng'), (r'N[ƠO]XH', 'nhà ở xã hội'), (r'GTGT', 'giá trị gia tăng'), (r'TNDN', 'thu nhập doanh nghiệp'), (r'TNCN', 'thu nhập cá nhân'),
         (r'GCN\s?QSDĐ', 'giấy chứng nhận quyền sử dụng đất'), (r'QSDĐ', 'quyền sử dụng đất'), (r'QSH', 'quyền sở hữu'), (r'VSATTP|ATVSTP', 'vệ sinh, an toàn thực phẩm'), (r'ATVSLĐ', 'an toàn, vệ sinh lao động'), (r'PCTT\s*(?:&|-)\s*TKCN', 'phòng, chống thiên tai và tìm kiếm cứu nạn'), (r'TKCN', 'tìm kiếm cứu nạn'), (r'PCD|PCDB', 'phòng, chống dịch'), (r'PCMT', 'phòng, chống ma túy'),
         (r'XDCB', 'xây dựng cơ bản'), (r'ĐTC', 'đầu tư công'), (r'ĐT(?=\s+công(?!\s*(?:an|tác|ty|nhân|chức|trình|cộng|nghiệp|nghệ)))', 'đầu tư'), (r'XNK', 'xuất nhập khẩu'), (r'XK', 'xuất khẩu'), (r'NK', 'nhập khẩu'), (r'KTXH|KT\s?[&,]\s?XH', 'kinh tế - xã hội'), (r'CCHC', 'cải cách hành chính'), (r'(?<=Cục |Tâm |tâm |ngày |Ngày )CĐS', 'Chuyển đổi số'), (r'CĐS', 'chuyển đổi số'), (r'CBCC', 'cán bộ, công chức'), (r'CBNV', 'cán bộ, nhân viên'), (r'CCVC', 'công chức, viên chức'),
         (r'QLTT', 'quản lý thị trường'), (r'ĐMST', 'đổi mới sáng tạo'), (r'KHCN&ĐMST', 'khoa học, công nghệ và đổi mới sáng tạo'), (r'E?HSMT', 'hồ sơ mời thầu'), (r'E?HSDT', 'hồ sơ dự thầu'), (r'KH\s?LCNT', 'kế hoạch lựa chọn nhà thầu'), (r'LCNT', 'lựa chọn nhà thầu'), (r'CSGT', 'cảnh sát giao thông'), (r'CSKV', 'cảnh sát khu vực'), (r'(?<=[Tt]rang )TTĐT', 'thông tin điện tử'), (r'VH(?:&|-)?TT(?=\s+(?:huyện|quận|thị|thành|xã|phường))', 'Văn hóa và Thông tin'),
         (r'BCNCTKT', 'báo cáo nghiên cứu tiền khả thi'), (r'BCNCKT', 'báo cáo nghiên cứu khả thi'), (r'BCKTKT', 'báo cáo kinh tế - kỹ thuật'), (r'CTĐT', 'chủ trương đầu tư'), (r'KTTĐ', 'kinh tế trọng điểm'), (r'NSLĐ', 'năng suất lao động'), (r'TGPL', 'trợ giúp pháp lý'), (r'PBGDPL', 'phổ biến, giáo dục pháp luật'), (r'TCCB', 'Tổ chức cán bộ'), (r'TCHC', 'Tổ chức - Hành chính'), (r'KHTC', 'Kế hoạch - Tài chính'), (r'KNTC', 'khiếu nại, tố cáo'), (r'KN,\s*TC', 'khiếu nại, tố cáo'), (r'ANCT', 'an ninh chính trị'), (r'TTATXH', 'trật tự, an toàn xã hội'),
         (r'CSVC', 'cơ sở vật chất'), (r'CSHT', 'cơ sở hạ tầng'), (r'HTKT', 'hạ tầng kỹ thuật'), (r'VSMT', 'vệ sinh môi trường'), (r'CTR', 'chất thải rắn'), (r'MST(?=\s*(?:[\d:….]|của|doanh))', 'mã số thuế'), (r'(?<=ứng dụng |nông nghiệp )CNC', 'công nghệ cao'), (r'(?<=[Kk]hu )NN(?=\s+ứng)', 'nông nghiệp'), (r'KL(?=\s+\d{1,2}\s*[,:])', 'Kết luận'), (r'KH(?=\s+\d{1,2}\s+(?:năm|tháng))', 'kế hoạch'), (r'KQ(?=\s+bước đầu)', 'Kết quả'), (r'HD(?=\s+(?:số\s+)?\d)', 'Hướng dẫn'), (r'(?<=[Kk]ế hoạch thực hiện )QH', 'quy hoạch'), (r'CGC', 'cúm gia cầm'), (r'(?<=thời gian )XD', 'xây dựng'), (r'(?<=Từ )DT(?=\s+đã)', 'dự thảo'), (r'(?<=, |- )HCM(?=\s*[,:;.)])', 'Thành phố Hồ Chí Minh'), (r'(?<=\], |học hàm |học vị |đều là |trình độ )ThS', 'Thạc sĩ'), (r'(?<=\], |học hàm |học vị |đều là |trình độ )TS', 'Tiến sĩ'), (r'QH(?=,\s+(?:CP|Chính phủ))', 'Quốc hội'), (r'(?<=văn bản )HD|(?<=công văn )HD|HD(?=\s+(?:thực hiện|cụ thể|của|chi tiết|các|địa phương|nghiệp vụ))', 'hướng dẫn'), (r'CTNH', 'chất thải nguy hại'), (r'NQH', 'nợ quá hạn'), (r'NSNN', 'ngân sách nhà nước'), (r'BVR', 'bảo vệ rừng'), (r'PCCCR', 'phòng cháy, chữa cháy rừng'), (r'GDNN', 'giáo dục nghề nghiệp'), (r'HSSV', 'học sinh, sinh viên'), (r'GDPT', 'giáo dục phổ thông'), (r'KCB', 'khám bệnh, chữa bệnh'), (r'TTBYT', 'trang thiết bị y tế'), (r'ĐVSN', 'đơn vị sự nghiệp'), (r'TSC', 'tài sản công'), (r'TCVN(?=\s+[a-zà-ỹđ])', 'tiêu chuẩn Việt Nam'), (r'NVQS', 'nghĩa vụ quân sự'), (r'LLCA', 'lực lượng công an'), (r'ĐBDTTS|ĐB\s?DTTS', 'đồng bào dân tộc thiểu số'), (r'DTTS', 'dân tộc thiểu số'), (r'BTXH', 'bảo trợ xã hội'), (r'ASXH', 'an sinh xã hội'), (r'BHTN', 'bảo hiểm thất nghiệp'), (r'MSMV', 'mã số, mã vạch'), (r'SHTT', 'sở hữu trí tuệ'), (r'VPHC', 'vi phạm hành chính'), (r'XPVPHC', 'xử phạt vi phạm hành chính'),
         (r'TMĐT(?=\s+(?:xuyên|và|trên|của|,))|(?<=sàn |triển |bán lẻ, )TMĐT', 'thương mại điện tử'), (r'(?<=[Kk]iểm soát |[Kk]iềm chế |dư địa |[Tt]ỷ lệ |áp lực |thế giới, |KT, |kinh tế, )LP|LP(?=\s+(?:cơ bản|khoảng|dưới|ở mức|thế giới|cả năm|kỳ vọng|tăng|giảm|mục tiêu|\d))', 'lạm phát'), (r'(?<=thân nhân, |thân nhân và |thăm hỏi |nạn nhân, |cùng 1 |cùng một |hỗ trợ các )GĐ|GĐ(?=\s+(?:nạn nhân|người bị nạn|người đã|người có công|chính sách|bị nạn|có người|các nạn))', 'gia đình'),
         (r'(?<=có |cáo |đạt |những |các |xong )KQ|KQ(?=\s+(?:thực hiện|cụ thể|kiểm tra|giải quyết|xử lý|trước|về|đạt))', 'kết quả'), (r'(?<=trên |vào |vận hành |nâng cấp )HT(?=\s)', 'hệ thống'), (r'TG(?=\s+(?:phức tạp|biến động|bất ổn|và khu vực))|(?<=giá |trường |hình |trên )TG', 'thế giới'), (r'(?<=[Ss]iết |tăng cường |công tác |cơ quan |buông lỏng |thẩm quyền )QL|QL(?=\s+(?:giá|đất|nhà nước|thị trường|chặt|chất lượng|tài sản|dự án|thuế|vốn|rừng|xây dựng|trật tự|vận hành|khai thác|sử dụng))', 'quản lý'),
         (r'CS(?=\s+(?:tiền tệ|tài khóa|thuế|xã hội|hỗ trợ|ưu đãi|đối với|dân tộc|tín dụng))|(?<=cơ chế, |chế độ, )CS', 'chính sách'), (r'KT(?=\s+(?:vĩ mô|số|tập thể|tư nhân|thị trường|biển|xanh))|KT(?=,\s+(?:LP|lạm phát|xã hội))|(?<=tăng trưởng |nền |nguồn lực vào |phát triển )KT', 'kinh tế'), (r'KT(?=\s+(?:kỹ|việc|thực tế|hiện trường|lại|đột xuất|định kỳ))|(?<=thanh tra, |đoàn |tự )KT', 'kiểm tra'), (r'PA(?=\s+(?:giá|ứng|bố trí|bồi|xử|tài|phân|tổ|sắp|kiến|đầu|cụ|khả|phòng|chữa|cấp|cung|giải))|(?<=xây dựng |chuẩn bị |đề xuất |theo |[Hh]ai |\d )PA', 'phương án'),
         (r'(?<=trình |ký |hoàn thiện |gửi |lại |cho |vào |của |[Bb]ản )DT(?=\s*(?:nghị định|thông tư|luật|quyết định|trước|này|theo|để|,|\.|;|đã|trên))', 'dự thảo'), (r'CA(?=\s+(?:địa phương|cấp|xã|phường|cơ sở))', 'công an'), (r'SX(?=\s+(?:nông|công|vụ|lúa|sau|kinh|và|hàng|trong|thuốc|điện|theo|của))|(?<=cơ sở |phục |triển |chỉ đạo )SX', 'sản xuất'), (r'KP(?=\s+(?:từ|thực|cho|bố|do|để|hỗ|hoạt|\d))|(?<=trí |hỗ trợ |nguồn |toán |cấp )KP', 'kinh phí'), (r'CL(?=\s+(?:đào|công|sản|nước|không|dịch|giáo|khám|môi|cuộc))|(?<=quản lý )CL', 'chất lượng'),
         (r'(?<=báo cáo |thống kê )SL|SL(?=\s+(?:khám|người|hồ|cơ|bán|tiêu|về))', 'số liệu'), (r'(?<=tạo |Tạo |đủ |các |có )ĐK(?!\s+(?:kinh doanh|đất|doanh nghiệp|xe))|ĐK(?=\s+(?:thuận|cần|khó|làm))', 'điều kiện'), (r'ĐK(?=\s+(?:đất|doanh nghiệp|xe|khai|biến|quyền|thường|tạm|hộ))|(?<=thủ tục |hồ sơ )ĐK', 'đăng ký'), (r'(?<=[Ôô] nhiễm |[Bb]ảo vệ |[Vv]ệ sinh |tác động )MT', 'môi trường'), (r'(?<=người và |người, |về )TS|TS(?=\s+(?:công|nhà nước|của|bảo đảm|trên đất|gắn))', 'tài sản'), (r'TT(?=\s+Phục vụ)', 'Trung tâm'), (r'TGian|Tgian|tgian|t/gian|T/gian', 'thời gian'),
         (r'(?<=trách nhiệm, |chịu )TN|TN(?=\s+(?:người đứng đầu|của|thi hành|trước))', 'trách nhiệm'), (r'(?<=đúng |theo |vượt |thuộc |trong )TQ', 'thẩm quyền'), (r'(?<=thời gian )XD|(?<=ứng |bảo hiểm |kinh doanh )XD|XD(?=\s+(?:trái|nhà|công trình|cầu|đường|và|kế hoạch|phương án|đề án|cơ sở))', 'xây dựng'), (r'(?<=giao |[Hh]ệ thống |an toàn )GT(?=\s*(?:[,;.]|đường|công|đô|nông))', 'giao thông')]
_vd = lambda p: re.sub(r'\(\?<=([^()]*\|[^()]*)\)', lambda m: '(?:' + '|'.join(f'(?<={x})' for x in m[1].split('|')) + ')', p)      # Python đòi mỗi nhánh nhìn lại một độ dài
_nap = lambda L: [(re.compile(_t + '(?:' + _vd(a) + ')' + _s), b) for a, b in L]
NANG, NHE, THEM = _nap(_NANG), _nap(_NHE), _nap(_THEM)
HAI_NGHIA = {'BCT': 'Bộ Công Thương hay Bộ Chính trị', 'ĐKKD': 'điều kiện kinh doanh hay đăng ký kinh doanh'}
DUOC_GIU = set('CPI AIDS PGS TS EVN PVN VNPT VNPAY HIV GDP AI PPP VAT WHO COVAX STT MW GW FDI ODA WTO USD VND OCOP ISO QCVN TCVN COVID ICAO IAEA UNESCO APEC TNHH BOT BTO VCCI TTXVN VTV VOV IUU ASEAN EU VNA BOT BT PC QR SMS SIM LNG KWH ATM CEO ID IT PDF UAV'.split())


def _bo(t, bao=None):
    """Tên bộ và chức danh đứng trước tên bộ."""
    dau = r'(?m)^(\s*[-–+•*]\s*)'; _bd = '|'.join(sorted((re.escape(x) for x in BO if x not in ('TP', 'CT', 'CA', 'NG')), key=len, reverse=True))
    t = re.sub(dau + '((?:(?:' + _B + r')\s*[,+]\s*){1,}(?:' + _B + r'))(?=\s*(?::|chủ\s|cùng\s|phối\s|báo\s|\+|,\s|và\s|[–-]\s))', lambda m: m[1] + ', '.join('Bộ ' + BO[x] for x in re.split(r'\s*[,+]\s*', m[2])), t)      # QĐ-94: "TC, KHCN, CT: …" mở đầu dòng việc
    t = re.sub(dau + '(' + _bd + r')(?=\s*(?::|,\s+(?:B[A-ZĐ]|chủ|các\s)|chủ\s+trì|cùng\s|phối\s+hợp|báo\s+cáo|rà\s|[+]\s|[–-]\s|-{1,2}>|→))', lambda m: m[1] + 'Bộ ' + BO[m[2]], t)
    t = re.sub(_t + '(?:(?:' + _B + r'),\s*){2,}(?:' + _B + ')' + _s, lambda m: ('các Bộ: ' if re.search(r'(?:lãnh đạo|đại diện)\s+$', t[:m.start()]) else '') + re.sub(_B, lambda k: ('Bộ ' if re.search(r'(?:phối hợp với|cùng|với|giao|:|chung:|;|–|-|\()\s+$', t[:m.start()]) and not re.search(r'[Bb]ộ[^.;\n]{0,12}[:\s]\s*$|[Nn]ơi nhận[^.;\n]{0,8}:\s*$', t[:m.start()]) else '') + BO[k[0]], m[0]), t)      # danh sách bộ: "YT, GDĐT, CT, TC"
    t = re.sub(r'((?:nhất là|các bộ|các Bộ|hai bộ|2 bộ)[^.;\n]{0,12}?\s(?:là\s)?)(' + _B + r'), (' + _B + ')' + _s, lambda m: m[1] + BO[m[2]] + ', ' + BO[m[3]], t)
    t = re.sub(r'(?<=phối hợp với )(' + _B + r'), (' + _B + ')' + _s, lambda m: 'Bộ ' + BO[m[1]] + ', Bộ ' + BO[m[2]], t); t = re.sub(r'((?:phối hợp với|cùng) )(' + _bd + ')' + _s, lambda m: m[1] + 'Bộ ' + BO[m[2]], t)
    t = re.sub(r'(?<=đại diện )CA(?=[,;.\s])', 'Bộ Công an', t); t = re.sub(_t + r'CA(?=\s+(?:TP|tỉnh|các|xã|phường|huyện|thành phố|[A-ZĐ][a-zà-ỹđ]))', 'Công an', t); t = re.sub(_t + r'(P?)CT(?=\s+(?:UB|Ủy ban|HĐ|Hội đồng))', lambda m: 'Phó Chủ tịch' if m[1] else 'Chủ tịch', t)
    t = re.sub(_t + r'BT(?=\s+(?:Bộ\s|B[A-ZĐ&]{1,9}\b|(?:' + _B + r')' + _s + '|(?:' + _TB + ')))', 'Bộ trưởng', t); t = re.sub(_t + r'TT(?=\s+(?:Bộ\s|B(?:' + _B + r')' + _s + '|(?:' + _B + ')' + _s + '))', 'Thứ trưởng', t)
    t = re.sub(r'((?:Bộ|Thứ) trưởng) (?=(?:' + _B + ')' + _s + '|(?:' + _TB + r')(?![\wÀ-ỹ]))', r'\1 Bộ ', t)
    def bct(m):
        if re.search(r'(?:-(?:NQ|KL|CT|QĐ|TB|QC|HD)/TW|/TW)(?:\s+(?:ngày\s+[\d/]+\s+)?(?:của\s+)?|,\s*)$', t[:m.start()]) or re.match(r'BCT(?:\s+(?:khóa|khoá)\s|,?\s+(?:và\s+)?(?:BBT|Ban\s+Bí\s+thư|BCH(?:\s+)?TW|Ban\s+Chấp\s+hành\s+T))', t[m.start():]) or re.search(r'(?:BBT|Ban\s+Bí\s+thư|Tổng\s+Bí\s+thư)(?:\s+và|,)\s+$', t[:m.start()]): return 'Bộ Chính trị'      # QĐ-94
        if re.search(r'(?:xin|có)\s+ý\s+kiến\s+(?:của\s+)?$', t[max(0, m.start() - 20):m.start()]) and re.search(r'(?:Ban\s+cán\s+sự|BCS|Đảng\s+ủy)', t[:m.start()].split('\n')[-1]): return 'Bộ Chính trị'      # "Ban cán sự Đảng BYT: … xin ý kiến BCT"
        if re.search(r'(?:ý kiến|trình|báo cáo|kết luận|KL|chỉ đạo của)\s*(?:của\s*)?$', t[max(0, m.start() - 14):m.start()]):
            if bao is not None and 'BCT' not in bao: bao.append('BCT')
            return m[0]
        return 'Bộ Công Thương'
    t = re.sub(_t + 'BCT' + _s, bct, t); t = re.sub(_t + r'B(' + _B1 + ')' + _s, lambda m: 'Bộ ' + BO[m[1]], t)
    t = re.sub(r'\b(Bộ|Sở)(\s+)(' + _B + ')' + _s, lambda m: m[1] + m[2] + BO[m[3]], t)
    t = re.sub(_t + '(' + '|'.join(sorted(map(re.escape, _RO), key=len, reverse=True)) + ')' + _s, lambda m: BO[m[1]], t)
    t = re.sub(r'((?:' + _TB + r')(?:, | và ))(' + _B + r')(?=[\s,.;):])', lambda m: m[1] + BO[m[2]], t)      # "… Du lịch, YT"
    for _ in range(12):                                                             # "Bộ Công an, Thông tin và Truyền thông": thêm chữ Bộ cho đều; không đụng "các Bộ: A, B" và "Công an Hà Nội"
        u = re.sub(r'(?<![\wÀ-ỹ])(Bộ (?:' + _TB + r'))(, | và )(?=(?:' + _TB + r')(?:[,.;)]|\s+và\s|\s*$|:|\s+(?:chủ|phối|báo|để|theo|cùng|làm)))(?!Công an (?:tỉnh|thành|các|địa|[A-ZĐ]))', r'\1\2Bộ ', t, flags=re.M)
        if u == t: break
        t = u
    return t


def _dkkd(t, m):
    """ĐKKD hai nghĩa: đi với cắt giảm, đơn giản hóa, thủ tục hành chính là "điều kiện kinh doanh"; đi với giấy, cơ quan, phòng, cấp là "đăng ký kinh doanh"; không rõ thì giữ nguyên và hỏi lại."""
    tr, sa = t[max(0, m.start() - 90):m.start()].split('\n')[-1].lower(), t[m.end():m.end() + 40].split('\n')[0].lower()
    if re.search(r'(?:giấy|phòng|cơ quan|cấp|hồ sơ|mã số|thủ tục|chứng nhận)\s*(?:chứng nhận\s*)?$', tr): return 'đăng ký kinh doanh'
    return 'điều kiện kinh doanh' if re.search(r'cắt|giảm|bãi bỏ|đơn giản|phân cấp|thủ tục hành chính|tthc|rào cản', tr + ' ' + sa) else m[0]


def mo_viet_tat(t, bao=None, than_bai=False):
    t = re.sub(_t + r'BTC(?=\s+(?:cuộc\s+thi|hội\s+thi|giải(?!\s+(?:ngân|quyết|trình|pháp))|lễ\s))', 'Ban Tổ chức', t)      # không phải Bộ Tài chính
    if not than_bai: t = re.sub(_t + '(' + '|'.join(sorted(LOAI_VB, key=len, reverse=True)) + r')\s+(?:số\s+)?(?=\d+[a-z]?\s*(?:/|-[A-ZĐ]+/))', lambda m: LOAI_VB[m[1]] + ' số ', t); t = re.sub(r'\b(văn bản|công văn|tờ trình|quyết định|nghị quyết|kế hoạch|báo cáo)\s+(?=\d+[a-z]?/(?:\d{4}/)?[A-ZĐ])', r'\1 số ', t, flags=re.I)
    t = re.sub(_t + 'S(' + _SO + ')' + _s, lambda m: 'Sở ' + BO[m[1]], t)            # QĐ-110: "SCT", "STNMT"
    t = _bo(re.sub(_t + r'CT(?=\s+(?:UB[A-ZĐ]*|HĐND|Ủy\s|HĐQT|HĐTV|Hội\s|nước(?![\wÀ-ỹ])))', 'Chủ tịch', t), bao)      # "các Bộ YT, GD&ĐT, CT UBND các tỉnh": không phải Công Thương
    if not than_bai: t = re.sub(r'(?<![\wÀ-ỹ])Đ\.\s?(?=\d)', 'Điều ', t); t = re.sub(r'(?<![\wÀ-ỹ])QL\.?\s?(?=\d+[A-Z]?(?!\w))', 'quốc lộ ', t); t = re.sub(r'(?<![\wÀ-ỹ])TW(?=\d+\s+khóa)', 'Trung ương ', t)
    if not than_bai:                                                               # đã giải nghĩa trong ngoặc "trợ giúp pháp lý (TGPL)" thì để nguyên cách gọi của người giao
        co = set(re.findall(r'[a-zà-ỹ]\s\(([A-ZĐƠ]{2,8})\)', t)) | set(re.findall(r'[a-zà-ỹ]\s\((?:sau đây\s+)?(?:viết tắt|gọi tắt)\s+là\s+([A-ZĐƠ]{2,8})\)', t))
        for rx, moi in THEM: t = rx.sub(lambda m: m[0] if m[0] in co else moi[0].upper() + moi[1:] if re.search(r'[^\d.][.!]\s+$', t[:m.start()]) else moi, t)
    for rx, moi in NANG + ([] if than_bai else NHE): t = rx.sub(moi, t)
    t = re.sub(r'(?<=Bộ )Lao động,?\s+Thương binh,?\s+(?:và\s+)?Xã hội', 'Lao động - Thương binh và Xã hội', t)
    if not than_bai: t = re.sub(r'(?<=\d)\s?tr\s?đ(?![\wÀ-ỹ/])', ' triệu đồng', t); t = re.sub(r'((?:tỷ|triệu|nghìn)\s+)đ(?![\wÀ-ỹ/])', r'\1đồng', t)
    t = re.sub(r'(Thủ tướng Chính phủ)\s+Chính phủ', r'\1', t)
    t = re.sub(_t + 'ĐKKD' + _s, lambda m: _dkkd(t, m), t)
    if than_bai: return t
    t = re.sub(r'\bLuật (bảo|căn)\b', lambda m: 'Luật ' + m[1].capitalize(), t)
    return re.sub(r'(?m)^(\s*[-–+•*]\s*)([a-zà-ỹđ])', lambda m: m[1] + m[2].upper(), t)


DAN = re.compile(r'^(?!\s*[-–+•*])\s*(?:Vụ|Phòng|Cục|Chi\s+cục|Tổ|VP|Văn\s+phòng|Bộ\s+phận|Trung\s+tâm|Chuyên\s+viên|CV|Anh|Chị|Đ/c)\s[^\n]{0,60}?\b(?:làm|viết|thảo|lên|ra|chuẩn\s+bị|chuyển|trả\s+lời|tham\s+mưu|hoàn\s+chỉnh|soạn)\b.*$|^(?!\s*[-–+•*]).*\b[Tt]rình\s+[^.;\n]{2,80}\bký\b.*$|^(?!\s*[-–+•*])(?=.*\b(?:soạn|dự\s+thảo|hoàn\s+thiện|tham\s+mưu)\b).*$|^(?!\s*[-–+•*])\s*(?:Đề\s+nghị\s+)?(?:trình|để)\s+.{2,70}\bký\b.*$', re.I | re.M)
_CHUC = r'(PTTg\s+(?:Thường\s+trực|TT)|PTTg|TTg|PCN|BT-CN|BTCN|PCT\s+(?:Thường\s+trực|TT)|PCT|CT|TT|BT|PCVP|CVP|PGĐ|GĐ|Chủ tịch|Phó Chủ tịch|Thủ tướng|Phó Thủ tướng|Phó Chủ nhiệm|Giám đốc|Phó Giám đốc|đ/c)'
KY = re.compile(r'(?:[Tt]rình|[Đđ]ể|\.|;|^)\s*' + _CHUC + r'(?:\s+((?:[A-ZĐÀÁẢÃẠĂẰẮẲẴẶÂẦẤẨẪẬÈÉẺẼẸÊỀẾỂỄỆÌÍỈĨỊÒÓỎÕỌÔỒỐỔỖỘƠỜỚỞỠỢÙÚỦŨỤƯỪỨỬỮỰỲÝỶỸỴ][a-zà-ỹđ]+\s*){2,5}))?\s*ký', re.M)
TU_NHAC = re.compile(r'\s*\(([^()\n]*(?:số đọc từ|đọc từ bản chụp|đối chiếu lại|kiểm tra lại|xem lại|chưa chắc|cần xác minh|hỏi lại|kèm bản chụp|kèm bản sao|xem kèm|có kèm)[^()\n]*)\)')
_DUNG_GUI = re.compile(r'\s*[;]\s+(?!(?:các\s|Các\s|Chủ\s+tịch|Ủy|UBND|CT\s|Thống|Bộ|Ngân|Công\s+ty|Tổng|Tập|Hiệp|Ban\s|Sở|Cục)).*$|\s*[,;]?\s+(?:(?:để\s+)?(?:báo|nêu|truyền\s+đạt|thông\s+báo|chuyển|trả\s+lời|đôn\s+đốc|yêu\s+cầu)\b|theo\s+(?:ý|đề|chỉ)|về\s+(?:việc|vụ|ý)|để\s|ra\s+trong|kèm\s|gấp\b|trong\s+ngày).*$', re.I | re.S)
_DUNG_DIEN = re.compile(r'\s*[,;]?\s+(?:về\s+(?:việc|vụ)|để\s|(?:Thủ tướng|Phó Thủ tướng|LĐCP)[^,;]{0,40}\s+ký).*$', re.S)
def gui_ai(dan):
    """"… gửi đích danh Bộ trưởng Bộ GTVT, báo ý kiến PTTg …" → "Bộ trưởng Bộ GTVT". Không nói gửi ai mà nói chuyển cho ai xử lý, trả lời ai thì lấy chỗ ấy."""
    dien = re.search(r'(?:^|[.;]\s+)(?:Điện\s+(?:gửi\s+|tới\s+)?|điện\s+(?:gửi|tới)\s+)((?:(?!\.\s|:\s|\btrình\b).)+)', dan)      # "Điện BT, Thủ trưởng CQ ngang bộ; CT UBND …"
    if dien and re.match(r'(?:BT|Bộ|Thủ trưởng|Chủ tịch|CT|Ban|Các|các|Ủy|UBND|Thống đốc)', dien[1]): return _DUNG_DIEN.sub('', dien[1]).strip(' .;,')
    mt = re.search(r'(?:→|->)\s*((?:(?!\.\s).)+)', dan)      # "CĐ của TTg về vụ cháy → BT Bộ CA, CT UBND …"
    if mt and re.match(r'(?:BT|Bộ|Thủ trưởng|Chủ tịch|CT|Ban|Các|các|Ủy|UBND|Thống đốc|B[A-Z]{1,5}\b)', mt[1]): return _DUNG_DIEN.sub('', mt[1]).strip(' .;,')
    m = re.search(r'(?:gửi|tới)\s+((?:(?!\.\s|\bvề\s+(?!việc)|\btrình\b|$).)+)', dan, re.I) or re.search(r'\bcho\s+((?:(?!\.\s).){3,120}?)\s+(?:xử\s+lý|giải\s+quyết|nghiên\s+cứu|xem\s+xét|tham\s+mưu)', dan) or re.search(r'trả\s+lời\s+((?:(?!\.\s).){3,80}?)\s+(?:theo|về|tại)\b', dan)
    if not m: return ''
    x = _DUNG_DIEN.sub('', _DUNG_GUI.sub('', m[1])).strip(' .;,'); x = re.sub(r'^(?:đích\s+danh|riêng|trực\s+tiếp|gấp|ngay)\s+', '', x, flags=re.I); x = re.sub(r'^\d+\s+(?:bộ|Bộ)\s*:\s*', 'các Bộ: ', x)
    return re.sub(r'^(?:BT|Bộ trưởng)\s+các\s+[Bb]ộ\s*:?\s+(?=[A-ZĐÀÁẢÃẠĂẰẮẲẴẶÂẦẤẨẪẬÈÉẺẼẸÊỀẾỂỄỆÌÍỈĨỊÒÓỎÕỌÔỒỐỔỖỘƠỜỚỞỠỢÙÚỦŨỤƯỪỨỬỮỰỲÝỶỸỴ])', 'Bộ trưởng các Bộ: ', x)


_TEN = '[' + 'A-ZĐÀÁẢÃẠĂẰẮẲẴẶÂẦẤẨẪẬÈÉẺẼẸÊỀẾỂỄỆÌÍỈĨỊÒÓỎÕỌÔỒỐỔỖỘƠỜỚỞỠỢÙÚỦŨỤƯỪỨỬỮỰỲÝỶỸỴ' + r'][\wÀ-ỹ]*'
def truoc_bo(t):
    L = re.findall(r'Bộ\s+(?:' + _TB + r')', t); return L[-1] if L else 'Bộ'


def tach_ho_so(t):
    """Quyết định: "Quyết định số X ngày … là quyết định về Y" nằm lẫn trong dòng dự án → dòng căn cứ; "Sở A trình: N/TTr-… ngày …" → dòng theo đề nghị."""
    t = re.sub(r'(?m)(?:(?<=[^\s])[.;][ \t]+|(?<=^)\s*[-–+•*]\s*)(Quyết định số \d+/QĐ-[\w&Đ-]+ ngày \d{1,2}/\d{1,2}/\d{4}) là quyết định (về [^.;\n]+)[.;]?', r'.\n- Căn cứ \1 \2.', t)
    t = re.sub(r'(?m)(?:(?<=[^\s])[.;]?[ \t]+|^\s*[-–+•*]\s*)(Sở [A-ZĐ][^.:;\n]{2,50}?) trình:?\s+(?:Tờ trình số\s+)?(\d+/TTr[\w&Đ-]*)( ngày \d{1,2}/\d{1,2}/\d{4})?[.;]?', r'\n- Theo đề nghị tại Tờ trình số \2\3 của \1.', t)
    return re.sub(r'(?m)^\.\n|^\s*\n', '', t)


def du_chu_the(t):
    """"Bộ cũng chỉ đạo …" → tên bộ ở dòng trên; "2 phường" mà yêu cầu có đúng một danh sách hai phường → gọi tên."""
    D = t.split('\n'); truoc = ''
    for i, d in enumerate(D):
        m = re.match(r'(\s*[-–+•*]\s*)(Bộ(?:\s+(?:' + _TB + r'))?)(?=[\s:,])', d)
        if m and m[2] != 'Bộ': truoc = m[2]
        elif m and truoc and re.match(r'\s+(?!(?:tiêu\s+chí|luật|thủ\s+tục|câu\s+hỏi|hồ\s+sơ|phận|đội|chỉ\s+số|dữ\s+liệu|tài\s+liệu|máy|quy|nào|trưởng|ngành))[a-zà-ỹđ]', d[m.end():]): D[i] = m[1] + truoc + re.sub(r'^\s+này', '', d[m.end():])
        elif not m and re.match(r'\s*[-–+•*]\s*(?:Sở|Ủy ban|Văn phòng|Ngân hàng|Đề nghị|Các)\s', d): truoc = ''
    t = '\n'.join(D); kg = re.search(r'(?m)^\s*-\s*Kính gửi:\s*(?:Bộ trưởng\s+)?(Bộ\s+(?:' + _TB + r'))\.?\s*$', t)      # công văn gửi đúng một bộ: "Bộ" đứng một mình là bộ ấy
    t = re.sub(r'(?<=[.;:] )Bộ(?=\s+(?!tiêu\s+chí|luật|thủ\s+tục|câu\s+hỏi|hồ\s+sơ|phận|đội|chỉ\s+số|dữ\s+liệu|tài\s+liệu|máy|quy|nào|trưởng|ngành)[a-zà-ỹđ])', lambda m: kg[1] if kg else truoc_bo(t[:m.start()]), t)
    t = re.sub(r'(?m)^(\s*[-–+•*]\s*)Ý(?:\s+kiến)?(?:\s+của)?\s+(?:Phó\s+)?Thủ\s+tướng(?:\s+Chính\s+phủ)?(?:\s+' + _TEN + r'){0,4}\s*:\s*(?:Bộ(?=\s+[a-zà-ỹđ]))?', lambda m: m[1] + (truoc_bo(t[:m.start()]) if m[0].endswith('Bộ') else ''), t)      # "Ý PTTg: Bộ làm khẩn trương": lời dẫn đã có ở câu mở đầu
    for loai in ('phường', 'xã', 'tỉnh', 'huyện'):
        L = {tuple(re.split(r',\s*|\s+và\s+', m[1])) for m in re.finditer(loai + r'\s+(' + _TEN + r'(?:\s' + _TEN + r')*(?:(?:,\s*|\s+và\s+)' + _TEN + r'(?:\s' + _TEN + r')*)+)(?=[\s.;:,])', t)}
        if len(L) == 1:
            x = next(iter(L)); ten = f"các {loai} {', '.join(x)}"
            t = re.sub(r'(?<![\wÀ-ỹ])0?' + str(len(x)) + r'\s+' + loai + r'(?=\s*(?::|còn|phối|chủ|báo|có|phải|làm|,|\.|$))', 'Ủy ban nhân dân ' + ten, t, flags=re.M)
    return t


# ---------- QĐ-89: đọc yêu cầu viết kiểu khác
_CHUC_DU = r'(?:Phó\s+(?:Thủ\s+tướng|Chủ\s+nhiệm|Chủ\s+tịch|Giám\s+đốc|Cục\s+trưởng|Chi\s+cục\s+trưởng|Tổng\s+cục\s+trưởng|Trưởng\s+ban|Chánh\s+Văn\s+phòng)|Thứ\s+trưởng|Bộ\s+trưởng|Chủ\s+nhiệm|Chủ\s+tịch|Giám\s+đốc|Cục\s+trưởng|Chánh\s+Văn\s+phòng|Thủ\s+tướng|PTTg|PCN|PCT|PGĐ|BTCN)'
_TEN_NG = r'((?:[A-ZĐÀÁẢÃẠĂẰẮẲẴẶÂẦẤẨẪẬÈÉẺẼẸÊỀẾỂỄỆÌÍỈĨỊÒÓỎÕỌÔỒỐỔỖỘƠỜỚỞỠỢÙÚỦŨỤƯỪỨỬỮỰỲÝỶỸỴ][a-zà-ỹđ]+)(?:\s+[A-ZĐÀÁẢÃẠĂẰẮẲẴẶÂẦẤẨẪẬÈÉẺẼẸÊỀẾỂỄỆÌÍỈĨỊÒÓỎÕỌÔỒỐỔỖỘƠỜỚỞỠỢÙÚỦŨỤƯỪỨỬỮỰỲÝỶỸỴ][a-zà-ỹđ]+){1,4})'
def nguoi_ky(dan):
    """Người ký ở câu dặn, dù viết "Phó Chủ nhiệm Nguyễn A sẽ ký thay …", "Đồng chí Nguyễn A, Phó Chủ nhiệm, ký thay …", "trình anh Nguyễn A (Phó Chủ nhiệm) ký", "cấp phó ký thay"."""
    m = re.search(r'(?:cấp\s+phó(?:\s+phụ\s+trách)?\s+(?:sẽ\s+)?ký|cấp\s+ký\s+là\s+(?:Phó\s+[^\n,.;]{4,20}|PCN|PCT))\s*,?\s+thay\s+(Bộ\s+trưởng,\s+Chủ\s+nhiệm|BTCN|BT-CN|Bộ\s+trưởng|Thủ\s+tướng|TTg|Chủ\s+tịch|CT|Giám\s+đốc|GĐ|(?:Tổng\s+c|Chi\s+c|C)ục\s+trưởng)', dan)      # "cấp phó ký thay Bộ trưởng, Chủ nhiệm": người khác được nhắc trong câu không phải người ký
    if m: g = re.sub(r'\s+', ' ', m[1]); return {'chuc': {'BTCN': 'Phó Chủ nhiệm', 'BT-CN': 'Phó Chủ nhiệm', 'Bộ trưởng, Chủ nhiệm': 'Phó Chủ nhiệm', 'Bộ trưởng': 'Thứ trưởng', 'TTg': 'Phó Thủ tướng', 'CT': 'Phó Chủ tịch', 'GĐ': 'Phó Giám đốc'}.get(g, 'Phó ' + g), 'ten': ''}
    for c in re.split(r'(?<=[^\d.\s][^\d.\s])[.;]\s+|\n', dan):
        k = re.search(r'\bký\b(?!\s+(?:hiệu|kết|số))', c)
        if not k: continue
        tr = c[:k.start()]; X = [(m.start(), m[1], m[2]) for m in re.finditer('(' + _CHUC_DU + r')(?:\s+(?:Thường\s+trực|phụ\s+trách))?\s+' + _TEN_NG, tr)] + [(m.start(), m[2], m[1]) for m in re.finditer(_TEN_NG + r'\s*(?:,|\()\s*(' + _CHUC_DU + r')\b', tr)]
        X = [(a, b, re.sub(r'^(?:Anh|Chị|Ông|Bà)\s+(?=\S+\s+\S)', '', n)) for a, b, n in X]; X = [x for x in X if not re.match(_CHUC_DU + r'|(?:Bộ|Sở|Văn|Ủy|Cục|Ban|Hội|Tỉnh|Thành)\b', x[2])]; cuoi = max((m.start() for m in re.finditer(_CHUC_DU, tr)), default=-1)
        if X and re.search(r'Bộ\s+trưởng,\s+$', tr[:max(X)[0]]): X = [(a, 'BTCN' if b == 'Chủ nhiệm' else b, n) for a, b, n in X]
        if X and cuoi - max(X)[0] < 45: _, ch, ten = max(X); return {'chuc': re.sub(r'\s+', ' ', ch), 'ten': re.sub(r'\s+', ' ', ten).strip()}
        m = re.search('(' + _CHUC_DU + r')[^,;.]{0,12}$', tr) or re.search('(' + _CHUC_DU + r')\s+(?:sẽ\s+)?$', tr)
        if m: return {'chuc': re.sub(r'\s+', ' ', m[1]), 'ten': ''}
    return None
_NN_TU_DO = re.compile(r'^\s*(?:[-–+•*]\s*)?(?:(?:\[[^\]\n]{1,20}\]|[A-ZĐ]{1,2}\d{1,2})\s*[,:–>-]\s*)?(?:(?:[Pp]hần\s+)?[Nn]ơi\s+nhận\b|(?:Công\s+văn|Công\s+điện|Thông\s+báo|Quyết\s+định|Văn\s+bản)\s+đồng\s+gửi\b|[Đđ]ồng\s+gửi\b)')
def noi_nhan_tu_do(t):
    """ "nơi nhận nhớ có TTg và PTTg A để báo cáo, thêm Vụ X", "nơi nhận ngoài năm tỉnh thì thêm …", "Công văn đồng gửi …" → "- Nơi nhận: …"."""
    ra = []
    for d in t.split('\n'):
        m = _NN_TU_DO.match(d)
        if not m or re.match(r'\s*[-–+•*]\s*(?:Nơi\s+nhận|Đồng\s+gửi)[^:\n]{0,8}:', d): ra.append(d); continue
        s = d[m.end():]; s = re.sub(r'^\s*(?:(?:thêm|khác|nhớ|có|gồm|thì|là|ghi|như)\s*|[:>–-]\s*)*\s*(?:ngoài\s+[^,;]{2,60}?\s+(?:thì\s+|nhớ\s+|còn\s+)*(?:thêm|có|gửi|nhớ)\s+)?(?:(?:thêm|nhớ|có|gồm|cho|tới|thì|là)\s+)*[:>–-]?\s*', '', s)
        s = re.sub(r'\s*\bđể\s+(?:báo\s+cáo|biết|b/c)\b', '', s); s = re.sub(r',?\s+(?:rồi|với|thêm)\s+(?=(?:các\s+)?[A-ZĐ])', ', ', s); s = re.sub(r'\s+và\s+(?=(?:các\s+)?(?:Bộ|Vụ|Ủy|Phó\s+Thủ|Cổng|Đài))', ', ', s); s = re.sub(r',\s*,', ',', s).strip(' .,;')
        if s: ra.append('- Nơi nhận: ' + s[0].upper() + s[1:] + '.')
    return '\n'.join(ra)
def de_muc(t):
    """Dòng tên cơ quan viết hoa cả dòng → "Bộ Xây dựng:"; dòng "Phần kính gửi: …" đã có ở câu dặn thì bỏ; "Chủ trì, có A phối hợp" → "Chủ trì, phối hợp với A"; "cùng A …" ở đầu việc → "phối hợp với A"."""
    t = re.sub(r'(?m)^(\s*(?:[-–+•*]\s*)?(?:Bộ|Ủy ban|Ngân hàng|Văn phòng|Các|Tập đoàn|Sở|Cục|Ban|Hiệp hội|Chủ tịch|Tỉnh)[^–:;.\n]{0,70}?)\s+[–-]\s*$', r'\1:', t); ra = []; co_kg = bool(re.search(r'(?m)^\s*-\s*Kính gửi:', t))
    for d in t.split('\n'):
        g = re.sub(r'^\s*(?:[-–+•*]\s*|\d{1,2}[.)]\s*)?', '', d).strip(); chu = re.sub(r'Ủy ban nhân dân|Hội đồng nhân dân|thành phố', '', g)
        if 1 < len(g.split()) <= 14 and re.search('[A-ZĐ]{2}', chu) and chu == chu.upper() and re.match(r'(?:CHỦ TỊCH|BỘ|SỞ|CỤC|VỤ|BAN|CÁC|NGÂN HÀNG|Ủy ban|ỦY BAN|THANH TRA|CÔNG AN|VĂN PHÒNG|PHÓ)', g):
            m = re.search(re.escape(g.rstrip(' :.')), t.replace(d, ' ', 1), re.I); s = m[0] if m else None
            if not s:
                s = re.sub(r'[A-ZĐÀ-Ỹ]{2,}', lambda x: x[0].lower(), g.rstrip(' :.')); b = next((x for x in BO.values() if x.lower() in s), ''); s = s.replace(b.lower(), b) if b else s; s = re.sub(r'(tỉnh|thành phố|huyện|xã)\s+(.+)$', lambda x: x[1] + ' ' + x[2].title(), s)
            ra.append(s[0].upper() + s[1:] + ':'); continue
        g = re.match(r'\s*(?:[-–+•*]\s*)?(?:(?:\[[^\]\n]{1,20}\]|[A-ZĐ]{1,2}\d{1,2})\s*[,:–>-]\s*)?[Pp]hần\s+kính\s+gửi\s*[:–>-]?\s*(.+)$', d)
        if co_kg and g:                                                              # "Phần kính gửi: …" ghi rõ hơn câu dặn thì lấy nó
            ra = ['- Kính gửi: ' + re.sub(r'\s*\([^()]*\)', '', g[1]).strip(' .') + '.' if re.match(r'\s*-\s*Kính gửi:', x) else x for x in ra]; continue
        d = re.sub(r'^(\s*(?:[-–+•*]\s*)?)(?:Mở\s+đầu|Phần\s+đầu|Đầu\s+bài)\s+(?:nhắc|nêu|nói|ghi|viết)\s+(?:lại\s+|rõ\s+|là\s+)*', r'\1', d)
        d = re.sub(r'^\s*(?:[-–+•*]\s*)?(?:Người\s+(?:chỉ\s+đạo|cho\s+ý\s+kiến|kết\s+luận))\s*[:>–-]\s*((?:Phó\s+)?(?:Thủ\s+tướng|Chủ\s+tịch|Bộ\s+trưởng)[^.;:\n]{3,60})[.;]?\s*$', r'\1 có ý kiến như sau:', d)      # nhãn "Người chỉ đạo > …"
        d = re.sub(r'(?<![\wÀ-ỹ])([Cc]hủ trì),\s+có\s+([^;.\n]+?)\s+(?:cùng\s+)?phối hợp(?=[;.,]|$)', r'\1, phối hợp với \2', d); d = re.sub(r'(?<![\wÀ-ỹ])([Cc]hủ trì),\s+(?:cùng|làm cùng|đi cùng)\s+(?=(?:các\s+)?[A-ZĐ])', r'\1, phối hợp với ', d)
        d = re.sub(r'^(\s*(?:[-–+•*]|\d{1,2}[.)]|[a-zđ][.)])\s*)Cùng\s+(?=(?:các\s+)?(?:Bộ|Sở|Ủy|Văn phòng|Ban|Ngân hàng)\s)', r'\1Phối hợp với ', d); ra.append(d)
    return '\n'.join(ra)

KHONG_NEU = re.compile(r'(?:(?<=^)|(?<=[.;]\s)|(?<=[-–+•*]\s))((?:(?:Ý\s+)?(?:PTTg|TTg|Phó Thủ tướng|Thủ tướng)[^.;,\n]{0,40}\s)?[Kk]hông\s+(?:kèm|nêu|ấn\s+định|ghi|có|đặt)\s+(?:thêm\s+)?(?:hạn|mốc|thời\s+hạn)[^.;\n]*)[.;]?[ \t]*', re.M)
def chuan(y, loai=''):
    y = (y or '').strip(); dan, ky, bao, con = [], None, [], []
    for g in list(re.finditer(r'\s*\(((?:[A-ZĐ]{2,6}(?:&[A-ZĐ]+)?\s+(?:là|=)\s+[^,;()\n]{4,50}[,;]?\s*)+)\)', y)):      # "(CCT là Chi cục Thuế, KV là khu vực)": lời giải chữ tắt cho người soạn, dùng để viết đủ rồi bỏ
        y = y.replace(g[0], ''); 
        for w, n in re.findall(r'([A-ZĐ]{2,6}(?:&[A-ZĐ]+)?)\s+(?:là|=)\s+([^,;()\n]+)', g[1]): y = re.sub(r'(?<![\wÀ-ỹ/&-])' + re.escape(w) + r'(?![\wÀ-ỹ/&-])', n.strip(), y)
    y = re.sub(r'(?m)(^\s*(?:[-–+•*]\s*)?|(?<=[.;])\s+)[Mm]ỗi\s+(?:dòng|mục|đơn\s+vị|người)\s+(?:chỉ\s+)?ghi\s[^.\n]*\.?', lambda m: dan.append(m[0].strip()) or m[1].rstrip(' ') if m[1].strip() == '' and len(m[1]) and m.start() and y[m.start() - 1] != '\n' else dan.append(m[0].strip()) or '', y)      # cách trình bày bảng: "Mỗi dòng ghi người trúng, cơ quan …"
    y = re.sub(r'(?m)^[^\n]*(?:chú\s+thích|ghi\s+chú)\s+(?:ở\s+)?(?:cuối|chân)\s+trang[^\n]*\n?', lambda m: dan.append(m[0].strip()) or '', y)
    y = re.sub(r'(?m)(^\s*(?:[-–+•*]\s*)?|(?<=[.;])[ \t]+)Người\s+(?:chỉ\s+đạo|cho\s+ý\s+kiến|kết\s+luận)\s*:\s*([^.;\n]{6,70})[.;]?', lambda m: dan.append('Truyền đạt ý kiến của ' + m[2].strip()) or m[1].rstrip(' '), y)      # siêu dữ liệu của người giao việc, không phải câu trong bài
    y = re.sub(r'(?<![\wÀ-ỹ])ngày\s+ngày(?=\s+\d)', 'ngày', y); dan0, dan = dan, []
    for i, d in enumerate(y.split('\n')):
        if (i == 0 or dan and len(con) == 0) and DAN.match(d) and (i == 0 or loi_dan.la_dan(d) in ('giao soạn', 'người ký', 'nơi nhận') or len(d.split()) <= 14): dan.append(d.strip())      # dòng thứ hai trở đi phải đúng là lời dặn: "… không dám tham mưu, không dám quyết …" là nội dung
        else: con.append(d)
    con2, bo = loi_dan.tach(re.sub(r'(?m)^(\s*(?:[-–+•*]\s*)?)(?:\[[^\]\n]{1,20}\]|[A-Z]{1,2}\d{1,2})\s*[–:-]\s*(?=(?:Nơi\s+nhận|Đồng\s+gửi)[^\n]*)', r'\1', '\n'.join(con)), 0 if dan else 2); con = con2.split('\n'); dan += bo      # QĐ-89: lời dặn viết kiểu khác, hoặc lẫn giữa câu
    con = '\n'.join(con); con = re.sub(r'(?m)^\s*(?:[-–+•*]\s*)?Kết\s*[:–>-]\s*(?:VPCP|Văn\s+phòng\s+Chính\s+phủ|UBND|Ủy\s+ban)[^\n]{0,60}?\s(?:thông\s+)?báo\s[^\n]*(?:biết|làm|thực\s+hiện)[^\n]*\n?', lambda m: dan.append(m[0].strip()) or '', con).split('\n')      # "Kết: VPCP báo … biết, làm": câu kết đã có khuôn, để lại thì bài kết hai lần
    dan += dan0
    for d in dan:
        m = KY.search(d)
        if m: ky = {'chuc': re.sub(r'\s+', ' ', m[1]), 'ten': (m[2] or '').strip()}
    kp = nguoi_ky(' . '.join(dan)) if re.search(r'cấp\s+(?:phó|ký)', ' '.join(dan)) else None
    if kp and not kp['ten']: ky = kp
    elif not (ky and ky['ten']):
        k2 = nguoi_ky(' . '.join(dan)); ky = k2 if k2 and (k2['ten'] or not ky) else ky
    if ky and not ky.get('ten') and re.match(r'(?:P|Phó)', ky['chuc']):                    # "Trình PCN ký thay" + dòng "PCN phụ trách: đ/c Nguyễn Văn A"
        g = re.search(r'(?:PCN|PCT|PCVP|PGĐ|Phó\s+(?:Chủ\s+nhiệm|Chủ\s+tịch|Chánh\s+Văn\s+phòng|Giám\s+đốc))\s+phụ\s+trách\s*(?::|là|-|–)?\s*(?:đ/c|đồng\s+chí|Đ/c|Đồng\s+chí|ông|bà)?\s*' + _TEN_NG, y)
        if g: ky = dict(ky, ten=re.sub(r'\s+', ' ', g[1]).strip())
    if ky and ky['ten']: ky['ten'] = re.sub(r'^(?:Sở|Cục|Ban|Viện|Bộ|Tỉnh|Huyện)\s+(?=\S+\s+\S+)', '', ky['ten'])      # "Giám đốc Sở Đặng Văn Huy ký"
    ra = '\n'.join(con).strip()
    if dan and loai in ('Công văn', 'Công điện'):                       # nơi gửi trong câu dặn là nội dung thật của "Kính gửi"
        g = gui_ai(' '.join(dan))
        g = re.sub(r'\s+và\s+(?:đồng\s+)?gửi\s+(?:luôn\s+)?(?:cho\s+)?', ', ', g)
        g = re.sub(r'^BT(?=\s*,|\s+(?:và|các)\s)', 'Bộ trưởng', g); g = re.sub(r'\s+(?:với|\+|&)\s+(?=(?:Bộ|Ủy|UBND|Sở|B[A-Z]|Ngân|Công|Tập|Tổng|tỉnh|thành))', ', ', g)
        if len(g) > 2: ra = '- Kính gửi: ' + g + '.\n' + ra
    def rieng(m):                                                                  # "Người ký: …", "… phụ trách: …" là dặn nội bộ
        nonlocal ky
        g = re.match(r'người\s+ký:\s*(?:đ/c|đồng\s+chí)?\s*((?:[A-ZĐÀÁẢÃẠĂẰẮẲẴẶÂẦẤẨẪẬÈÉẺẼẸÊỀẾỂỄỆÌÍỈĨỊÒÓỎÕỌÔỒỐỔỖỘƠỜỚỞỠỢÙÚỦŨỤƯỪỨỬỮỰỲÝỶỸỴ][a-zà-ỹđ]+\s*){2,5})(?:,\s*(.+?))?\.?$', m[1], re.I)
        if g and not (ky and ky['ten']): ky = {'chuc': (ky or {}).get('chuc') or '', 'ten': g[1].strip()}
        dan.append(m[1].strip()); return ''
    ra = re.sub(r'(?m)^\s*[-–+•*]\s*$\n?', '', KHONG_NEU.sub(lambda m: dan.append(m[1].strip()) or '', ra))
    tach = lambda t: re.sub(r'(?m)^(\s*[-–+•*]\s*[^\n]*?[^\s.])\.[ \t]+(?=(?:Bộ|Sở|Ủy ban|UBND|Thuế|Công an|Công ty|Thanh tra|Văn phòng|Ngân hàng|Chủ tịch|Kho bạc|Cục|Chi cục|Tập đoàn|Trung tâm|EVN|PVN)(?:\s+[^:.;,\n]{1,60})?:\s)', r'\1.\n- ', t)      # "Sở A: …. Thuế tỉnh: …": mỗi cơ quan một dòng
    kiem_lai = []                                                                  # "(số đọc từ bản chụp, đối chiếu …)": lời tự nhắc, không phải nội dung
    ra = TU_NHAC.sub(lambda m: kiem_lai.append(m[1].strip()) or '', ra)
    ra = re.sub(r'(?im)^\s*[-–+•*]\s*((?:người\s+ký|(?:PCN|PCT|PGĐ|phó\s+\S+(?:\s+\S+)?)\s+phụ\s+trách)\s*:[^\n]*)\n?', rieng, ra)
    ra = re.sub(r'(?m)^(\s*[-–+•*]\s*Thi\s+hành\s*:[^\n]*?)\.\s+((?:Đồng\s+gửi|Gửi)\s+[^\n]+)$', r'\1.\n- \2', ra)      # "Thi hành: …. Gửi Bộ …": phần sau là nơi nhận
    ra = mo_viet_tat(ra, bao)
    for _ in range(3): ra = tach(ra)
    ra = so_hieu_gon(ra); ra = tach_ho_so(ra) if loai.startswith('Quyết định') else ra; ra = re.sub(r'(?<=tính, )báo(?=, thu\b)', 'thông báo', ra)
    ra, nn = tach_noi_nhan(du_chu_the(doi_nhan(de_muc(noi_nhan_tu_do(ra)))))
    du = bool(re.search(r'(?mi)^\s*[-–+•*]\s*Nơi\s+nhận\s*:', y))
    if not nn and re.search(r'gửi\s+(?:các\s+)?[^.;\n]{0,30}?(?:cơ quan|đơn vị|thành phần)\s+dự\s+họp', ' '.join(dan), re.I):      # "gửi các bộ, cơ quan dự họp": lấy đúng danh sách dự họp
        d = re.search(r'(?:^|[.;]\s+|[-–+•*]\s*)(?:Dự(?:\s+họp)?|Thành\s+phần)\s*:\s*([^\n]+?)(?:\.\s|\.?$)', ra, re.M)
        if d:
            X = [re.sub(r'^(?:lãnh đạo|đại diện)\s+(?:các\s+)?', '', re.sub(r'\s*\([^)]*\)', '', x)).strip(' .') for x in re.split(r'[,;]\s+(?!Thể thao)', d[1])]; X = [x for x in dict.fromkeys(X) if x and x != 'Văn phòng Chính phủ']
            if len(X) >= 2: nn, du = [x[0].upper() + x[1:] for x in X], True
    ra, _da, ngo = chu_tat.mo(ra, ' '.join(dan) + ' ' + ' '.join(nn), loai_tru=list(bao) + list(HAI_NGHIA))      # QĐ-89: chữ viết tắt chưa có trong bảng: chắc thì viết đủ, chưa chắc thì đưa các nghĩa có thể cho bước viết lại chọn
    if re.search(_t + r'BCT\s+\d+/BCT-', ra): ra = re.sub(_t + r'BCT(?=\s+\d+/BCT-)', 'Bộ Công Thương', ra); bao = [x for x in bao if x != 'BCT' or re.search(_t + 'BCT' + _s, ra)]
    ra = re.sub(r'(?<![\wÀ-ỹ])([Xx])em\s+([^,.;:]{4,60}?)\s+(?:nhận|chứa|tiếp\s+nhận)\s+được\s+(?:bao\s+nhiêu|đến\s+đâu|mấy)(?:\s+(?:người|em|ca))?', lambda m: ('R' if m[1] == 'X' else 'r') + 'à soát khả năng tiếp nhận của ' + m[2], ra)
    ra = re.sub(r'(?<=[.;] )Công\s+(?:là\s+)?của\s+(?=(?:các\s+)?(?:bộ|ngành|địa\s+phương|lực\s+lượng))', 'Đây là công sức của ', ra); ra = re.sub(_t + r'PT\s?-?\s?TH(?=\s+(?:tỉnh\s+)?[A-ZĐ])', 'Phát thanh - Truyền hình', ra)
    ra = re.sub(r'(?<![\wÀ-ỹ])(Nghị\s+định|Nghị\s+quyết|Thông\s+tư|Chỉ\s+thị|Quyết\s+định|Công\s+điện|Thông\s+báo|Kế\s+hoạch|Công\s+văn|Tờ\s+trình|Báo\s+cáo|Kết\s+luận)\s+(?=\d{1,5}(?:/\d{4})?[/-][A-ZĐ])', r'\1 số ', ra)      # "Chỉ thị 33/CT-TTg" → "Chỉ thị số 33/CT-TTg"
    ra = bo_trong(ra)
    ra = re.sub(_t + r'KT(?=\s+(?:tuần\s+hoàn|xanh|số|chia\s+sẻ|biển|tư\s+nhân|nhà\s+nước|vĩ\s+mô|tập\s+thể|đêm))', 'kinh tế', ra); ra = loai_cua_so(ra); ra, nn = mo_doanh_nghiep(ra, nn); ra = bo_dau_dong(ra, nn); ra = re.sub(r'(?<![\wÀ-ỹ])TV(?=\s+(?:Ban|Tổ|Ủy\s+ban|Hội\s+đồng)(?![\wÀ-ỹ]))', 'thành viên', ra); nn = [re.sub(r'^TV(?=\s+(?:Ban|Tổ|Ủy\s+ban|Hội\s+đồng|BCĐ))', 'Thành viên', x) for x in nn]
    for w in re.findall(_t + r'([A-ZĐ]{2,}[A-ZĐ&]*)' + _s, ra):
        if w not in DUOC_GIU and w not in bao and not re.fullmatch(r'[IVXLC]+', w) and not re.search(r'[A-ZĐ]{2,}\s+' + re.escape(w) + r'|' + re.escape(w) + r'\s+[A-ZĐ]{3,}', ra) and not re.search(r'(?:[Cc]ông\s+ty|[Tt]ập\s+đoàn|[Tt]ổng\s+công\s+ty|[Hh]ãng)\s[^,;.()\n]{0,70}?(?<![\wÀ-ỹ])' + re.escape(w) + r'(?![\wÀ-ỹ])|[a-zà-ỹ]\s\(' + re.escape(w) + r'\)', ra): bao.append(w)      # tên riêng của doanh nghiệp, chữ đã giải nghĩa trong ngoặc: không phải chữ chưa rõ
    return {'y': ra, 'dan': ' '.join(dan), 'ky': ky, 'noi_nhan': nn, 'nn_du': du, 'kiem_lai': kiem_lai, 'chua_ro': bao, 'ngo': {**ngo, **{w: [] for w in bao if w not in ngo and w not in HAI_NGHIA and re.search(r'(?<![\wÀ-ỹ/&.-])' + w + r'(?![\wÀ-ỹ/&]|-[A-ZĐ])', ra) and not re.search(r'(?:là|nghĩa\s+là)\s[^;,)\n]{4,30}', ra[ra.find(w) + len(w):ra.find(w) + len(w) + 8])}}}


_LOAI_SH = r'(?:BC|TTr|TB|QĐ|KH|NQ|NĐ|CT|CĐ|TT|KL|HD|PA|ĐA|GM|GP|BB|TTLT|VBHN|L|PL|QC|CTr|TTg|CP|HĐ|HĐND|QH)'
def loai_cua_so(t):
    """Số hiệu trần kiểu công văn: "Căn cứ 492/BCA-C04 ngày …" → "Căn cứ Công văn số 492/BCA-C04 …"; "ý kiến Bộ Y tế 1140/BYT-MT" → "ý kiến của Bộ Y tế tại Công văn số 1140/BYT-MT"."""
    s = r'(\d{1,5}/(?!' + _LOAI_SH + r'(?![A-ZĐa-z]))[A-ZĐ&]{2,}[\w&]*-(?!TTg|CP|UBND(?!\w)|QH)[A-ZĐ][\w&Đ]*)'
    t = re.sub(r'(?<![\wÀ-ỹ])(Căn cứ|[Xx]ét|[Tt]heo)\s+' + s, r'\1 Công văn số \2', t)
    t = re.sub(r'(?<![\wÀ-ỹ])(ý kiến\s+)?(của\s+)?(Bộ\s+(?:' + _TB + r'))\s+' + s, lambda m: (m[1] or '') + ('của ' if m[1] or m[2] else '') + m[3] + ' tại Công văn số ' + m[4], t)
    return t


DN = {'ACV': 'Tổng công ty Cảng hàng không Việt Nam', 'VNA': 'Tổng công ty Hàng không Việt Nam', 'VEC': 'Tổng công ty Đầu tư phát triển đường cao tốc Việt Nam', 'VNR': 'Tổng công ty Đường sắt Việt Nam', 'EVN': 'Tập đoàn Điện lực Việt Nam', 'TKV': 'Tập đoàn Công nghiệp Than - Khoáng sản Việt Nam', 'VNPT': 'Tập đoàn Bưu chính Viễn thông Việt Nam'}
def mo_doanh_nghiep(t, nn=()):
    """Tên tắt doanh nghiệp nhà nước: ở Kính gửi, Nơi nhận và tiêu đề nhóm thì viết đủ; trong câu thì lần đầu viết "Tên đủ (ACV)", các lần sau giữ tên tắt."""
    DN_ = {w: d for w, d in DN.items() if not (w == 'VEC' and re.search(r'[Hh]ội\s+chợ|[Tt]riển\s+lãm', t) and 'cao tốc' not in t)}      # ở hội chợ, VEC là trung tâm triển lãm, không phải công ty đường cao tốc: để nguyên chữ tắt
    nn = [DN_.get(x.strip(), x) for x in nn or []]; ra, da = [], {w for w, d in DN_.items() if d in t}
    for d in t.split('\n'):
        kg = bool(re.match(r'\s*-\s*Kính gửi', d)) or bool(re.match(r'\s*[-+]\s+[^:]{2,80}:\s*$', d))
        for w, du in DN_.items():
            x = re.compile(r'(?<![\wÀ-ỹ/&(-])' + w + r'(?![\wÀ-ỹ/&]|-[A-ZĐ])')
            if not x.search(d): continue
            if kg: d = x.sub(du, d)
            elif w not in da: d = x.sub(du + ' (' + w + ')', d, count=1); da.add(w)
        ra.append(d)
    return '\n'.join(ra), nn


def bo_dau_dong(t, nn=()):
    """"Quốc phòng, Công an – sẵn người" → "Bộ Quốc phòng, Bộ Công an: sẵn người", chỉ khi đề có nhắc đúng các bộ ấy ở nơi gửi hay nơi nhận."""
    gui = ' '.join([x for x in t.split('\n') if re.match(r'\s*-\s*Kính gửi', x)] + list(nn or [])); ra = []
    for d in t.split('\n'):
        m = re.match(r'(\s*[-+]\s+)((?:Bộ\s+)?(?:' + _TB + r')(?:\s*(?:,|và)\s*(?:Bộ\s+)?(?:' + _TB + r'))*)\s*(?::|–)\s+(?=\S)', d)
        if m:
            T = re.findall(_TB, m[2])
            if all(x in gui for x in T): d = m[1] + ', '.join('Bộ ' + x for x in T) + ': ' + d[m.end():]
        ra.append(d)
    return '\n'.join(ra)


_HOA = 'A-ZĐÀÁẢÃẠĂẰẮẲẴẶÂẦẤẨẪẬÈÉẺẼẸÊỀẾỂỄỆÌÍỈĨỊÒÓỎÕỌÔỒỐỔỖỘƠỜỚỞỠỢÙÚỦŨỤƯỪỨỬỮỰỲÝỶỸỴ'
_NGN = r'(\d{1,2}/\d{1,2}/\d{4})'
def so_hieu_gon(t):
    """Căn cứ ghi gọn → ghi đủ: "Nghị định số 102/2024 (30/7/2024), 151/2025 (12/6/2025)" → "…/NĐ-CP ngày …"; "Luật Đất đai 18/01/2024" → "Luật Đất đai ngày …"; "Quyết định của tỉnh: 1300 (28/4/2021)" → "Quyết định số 1300/QĐ-UBND ngày …". Ngày trong ngoặc sau số hiệu đủ cũng thành "ngày …"."""
    t = re.sub(r'((?:\d+\s*\(\d{1,2}/\d{1,2}\)(?:,\s*|\s+và\s+)?)+?),?\s*(?:đều|cùng)\s+(/[A-ZĐ][\w&Đ-]*)\s+năm\s+(\d{4})', lambda m: re.sub(r'(\d+)\s*\((\d{1,2}/\d{1,2})\)', lambda k: f'{k[1]}{m[2]} ngày {k[2]}/{m[3]}', m[1]).rstrip(' ,'), t)      # "8871 (28/8), 9083 (07/9), đều /VPCP-CN năm 2026"
    ra = []
    for d in t.split('\n'):
        if re.search(r'Nghị định', d):
            d = re.sub(r'(?<![\w/.])(\d{1,3}/\d{4})\s+(và|,)\s*(\d{1,3}/\d{4})\s*\(\s*' + _NGN + r'\s*\)', lambda m: f'{m[1]} ({m[4]}){"," if m[2] == "," else " và"} {m[3]} ({m[4]})', d)      # "102/2024 và 103/2024 (30/7/2024)": hai số chung một ngày
            i = d.index('Nghị định'); dau, sau = d[:i], d[i:]
            sau = re.sub(r'(?:(?:các\s+)?(?:Nghị định|nghị định)\s+(?:số\s+)?)?(?<![\w/.])(\d{1,3}/\d{4})(?:/NĐ-CP)?\s*\(\s*' + _NGN + r'\s*([,)])', lambda m: f'Nghị định số {m[1]}/NĐ-CP ngày {m[2]}' + (' (' if m[3] == ',' else ''), sau); sau = re.sub(r'\( +', '(', sau); sau = re.sub(r'(?<![\w/.])(\d{1,3}/20\d\d) và (?=Nghị định số)', r'Nghị định số \1/NĐ-CP và ', sau); sau = re.sub(r'(Nghị định số )Nghị định số ', r'\1', sau)
            sau = re.sub(r'(Nghị định số )(\d{1,3}/\d{4})(?=[\s,;.]|$)(?!/)', r'\1\2/NĐ-CP', sau); d = dau + sau
        d = re.sub(r'(?<![\w])(Luật (?:sửa đổi(?:, bổ sung)?(?: Luật)?|[%s][^,;.()\d]{2,70}?))\s+(?:\(\s*)?' % _HOA + _NGN + r'\)?', r'\1 ngày \2', d)
        if re.match(r'\s*[-–+•*]\s*(?:Quyết định|QĐ)\s+(?:của tỉnh|gốc|của UBND(?: tỉnh)?)\s*:', d): d = re.sub(r'(?<![\w/.,-])(\d{1,5})\s*\(\s*' + _NGN + r'\s*\)', r'Quyết định số \1/QĐ-UBND ngày \2', d)
        d = re.sub(r'(\d+[a-z]?/(?:\d{4}/)?[A-ZĐ][\w&Đ-]*)\s*\(\s*' + _NGN + r'\s*\)', r'\1 ngày \2', d)
        if re.match(r'\s*[-–+•*]\s*Luật\s*:', d): d = re.sub(r'(?<=[:;]\s)(?!Luật|Nghị|Quyết|Thông|Bộ luật)([^;:\d]{3,60}?)\s+(?:ngày\s+)?' + _NGN, lambda m: 'Luật ' + m[1][:1].upper() + m[1][1:] + ' ngày ' + m[2], d); d = re.sub(r'Luật\s*:\s*(?=Luật)', 'Căn cứ ', d, count=1)
        d = re.sub(r'\b([A-ZĐ]?[a-zà-ỹđ]+(?: [a-zà-ỹđ]+){1,6}) \((\1)\)', r'\1', d, flags=re.I); ra.append(d)
    return so_hieu_ngan('\n'.join(ra))


_DUOI = {'Nghị định': r'NĐ-CP', 'Thông tư': r'TT-[A-ZĐ]\w*', 'Quyết định': r'QĐ-[A-ZĐ]\w*', 'Nghị quyết': r'NQ-[A-ZĐ]\w*|QH\d+|UBTVQH\d+'}
def so_hieu_ngan(t):
    """"khoản 1 Điều 8 Nghị định 342" mà đề có đúng một "342/2026/NĐ-CP" → "Nghị định số 342/2026/NĐ-CP": kẻo máy tự đoán năm."""
    def f(m):
        D = {re.sub(r'\s', '', x) for x in re.findall(r'(?<![\w/])' + m[2] + r'/(?:\d{4}/)?(?:' + _DUOI[m[1][:1].upper() + m[1][1:]] + r')(?![\w-])', t)}
        return f'{m[1][:1].upper() + m[1][1:]} số {next(iter(D))}' if len(D) == 1 else m[0]
    t = re.sub(r'(Nghị định|Thông tư|Quyết định|Nghị quyết|(?<= )(?:nghị định|thông tư|quyết định|nghị quyết))(?:\s+số)?\s+(\d+[a-z]?)(?![\w/.,]*\d|/|\w)', f, t)
    def g(m):                                                                        # "CV 522", "Công văn 522" mà đề có đúng một văn bản số 522/…
        D = {re.sub(r'\s', '', x) for x in re.findall(r'(?<![\w/])' + m[2] + r'/(?!QĐ|NĐ|TT-|NQ)[A-ZĐ][\w&Đ-]*', t)}
        return f"{ {'CV': 'Công văn', 'TTr': 'Tờ trình', 'BC': 'Báo cáo', 'VB': 'văn bản'}.get(m[1], m[1]) } số {next(iter(D))}" if len(D) == 1 else m[0]
    t = re.sub(r'(?<![\wÀ-ỹ])(CV|TTr|VB|[Cc]ông văn|[Tt]ờ trình|[Vv]ăn bản|[Bb]áo cáo)(?:\s+số)?\s+(\d+[a-z]?)(?![\w/.,]*\d|/|\w|\s+(?:tháng|vụ|bộ|tỉnh|trang|%|ngày|lần|năm))', g, t)
    t = re.sub(r'(?<![\wÀ-ỹ])(?:xin|đề\s+nghị)\s*:\s*(?=(?:Tờ\s+trình|Công\s+văn|văn\s+bản|Báo\s+cáo)\s+số)', 'đề nghị tại ', t); t = re.sub(r'(có\s+ý\s+kiến|trả\s+lời|báo\s+cáo)\s*:\s*(?=(?:Tờ\s+trình|Công\s+văn|văn\s+bản|Báo\s+cáo)\s+số)', r'\1 tại ', t)
    t = re.sub(r'(?<=[:;,] )dự (?=(?:khởi\s+công|khánh\s+thành|động\s+thổ))', 'dự lễ ', t); t = re.sub(r'(?m),?\s*(?:việc\s+tới\s+là|các\s+việc\s+là|việc\s+cần\s+làm\s+là)\s*$', '.', t)
    if re.search(r'(?mi)^\s*một,\s', t) and re.search(r'(?mi)^\s*hai,\s', t): t = re.sub(r'(?mi)^\s*(một|hai|ba|bốn|năm|sáu|bảy|tám|chín|mười),\s+(\S)', lambda m: str('một hai ba bốn năm sáu bảy tám chín mười'.split().index(m[1].lower()) + 1) + '. ' + m[2].upper(), t)
    t = re.sub(r'(Quyết định số (\d+)(/QĐ-[A-ZĐ]+) và )(\d+)(?![\w/])', lambda m: m[1] + 'Quyết định số ' + m[4] + m[3] if re.search(r'(?<!\d)' + m[4] + re.escape(m[3]), t) else m[0], t)      # "Quyết định 3001 và 1630"
    t = re.sub(r',\s*ghi\s+là\s+([^(),;\n]{4,40})\)', r', \1)', t)
    def dan_chieu(m):                                                                # "Dẫn chiếu Nghị định số …: Điều 10 (trách nhiệm …), Điều 11 (Chủ tịch)" → câu nói thực hiện theo điều nào
        X = re.findall(r'((?:khoản\s+\d+\s+)?Điều\s+\d+[a-z]?)\s*\(([^()]+)\)', m[3])
        if len(X) < 2 or re.sub(r'(?:khoản\s+\d+\s+)?Điều\s+\d+[a-z]?\s*\([^()]+\)|[\s,;.]|và', '', m[3]): return m[1] + 'Thực hiện theo ' + m[2] + ': ' + m[3]
        return m[1] + 'Thực hiện theo quy định tại ' + m[2] + ', gồm ' + '; '.join(f"{a} đối với {'Chủ tịch' if b.strip() == 'CT' else b.strip()}" for a, b in X) + '.'
    return re.sub(r'(?m)^(\s*[-–+•*]\s*)Dẫn\s+chiếu\s*:?\s+((?:Nghị định|Thông tư|Quyết định|Nghị quyết|Luật)[^:\n]*?)\s*:\s*([^\n]+)$', dan_chieu, t)


# ---------- nhãn ghi chú → câu; dặn về nơi nhận → đúng phần Nơi nhận
_NHAN = [(r'Văn bản đến:\s*(?=(?:văn bản|công văn|tờ trình|báo cáo)\b)', 'Xét '), (r'Văn bản đến:\s*', 'Xét '), (r'Tờ trình số', 'Theo đề nghị tại Tờ trình số'), (r'Nguồn:\s*', 'Theo '), (r'(?:Bối cảnh|Nội dung|Ý chung|Kết quả|Tình hình):\s*', ''), (r'(?:Nội dung bài|Bài viết|Bài báo):\s*', 'Bài báo nêu: '), (r'(?:Việc cần làm|Cần làm|Đề nghị|Yêu cầu(?: chung)?):\s*', 'Yêu cầu '),
         (r'Căn cứ(?: chung| của Bộ)?:\s*', 'Căn cứ '), (r'Hạn báo cáo ([^:]{2,50}?)(?:\s+kết quả)?:\s*(?:trước\s+)?(?:ngày\s+)?(?=\d)', r'Báo cáo \1 kết quả thực hiện trước ngày '), (r'Hạn(?: chót| hoàn thành)?:\s*(?:trước\s+)?(?:ngày\s+)?(?=\d)', 'Hoàn thành trước ngày ')]
_NHAN = [(re.compile(r'(?m)^(\s*[-–+•*]\s*)' + a, re.I), b) for a, b in _NHAN]
def doi_nhan(t):
    t = re.sub(r'(?m)^(\s*[-–+•*]\s*)Văn bản đến:\s*([^,;\n]{3,80}?),\s*((?:văn bản|công văn|tờ trình)\s+số\s+\S+(?:\s+ngày\s+[\d/]+)?)', r'\1Xét \3 của \2', t)
    t = re.sub(r'(?m)^(\s*[-–+•*]\s*)Văn bản đến:\s*([^,;\n]{3,60}?)\s+(báo cáo|đề nghị|kiến nghị)\s+tại\s+(?=(?:văn bản|công văn|tờ trình))', r'\1Xét \3 của \2 tại ', t)
    t = re.sub(r'(?<![\wÀ-ỹ])(l|L)àm\s+((?:ngay|gấp|xong)\s+)?(?=(?:kế\s+hoạch|đề\s+án|quy\s+hoạch|phương\s+án|dự\s+thảo)(?![\wÀ-ỹ]))', lambda m: ('x' if m[1] == 'l' else 'X') + 'ây dựng ' + (m[2] or ''), t)
    t = re.sub(r'(?m)^(\s*[-–+•*]\s*)Đề\s+nghị\s+của\s+([^:;\n]{4,80}):\s*((?:[Vv]ăn bản|[Cc]ông văn|[Tt]ờ trình)\s+số\s+\S+(?:\s+ngày\s+[\d/]+)?),?\s*', lambda m: f'{m[1]}Xét đề nghị của {m[2]} tại {m[3][0].lower() + m[3][1:]} ', t)
    t = re.sub(r'(?<![\wÀ-ỹ])cố\s+(?=(?:có|xong|hoàn\s+thành|đạt|làm)\s)', 'phấn đấu ', t); t = re.sub(r'(?m)^(\s*[-–+•*]\s*)(?:Ghi\s+rõ\s*:\s*)?[Tt]hay\s+thế\s+(?=(?:Thông báo|Công điện|Công văn|Quyết định)\s+số)', r'\1Văn bản này thay thế ', t)
    t = re.sub(r'\.\s+Xin\s+([^,;.\d]{4,40}?)\s+ngày\s+(?=\d{1,2}/\d{1,2}/\d{4})', r'; có văn bản đề nghị \1 ngày ', t)
    t = re.sub(r'(?<=[.;,] )[Ss]ao\s+gửi\s+kèm(?:\s+theo)?(?=\s*[.;\n]|$)', 'Bản sao gửi kèm theo', t)
    t = re.sub(r'(?m)^(\s*[-–+•*]\s*)Mốc\s+(?:cho|của)\s+([^:\n]{4,120}?)\s*:\s*((?:trước|chậm\s+nhất|trong)\s+(?:ngày\s+)?[\d/]+)\s*[,;]\s*đầu\s+mối\s+là\s+([^.\n]+)', lambda m: f'{m[1]}{m[2][:1].upper()}{m[2][1:]} thực hiện {m[3]}; {m[4]} là cơ quan đầu mối', t)
    for rx, b in _NHAN: t = rx.sub(lambda m, b=b, rx=rx: m[1] + (b.replace(r'\1', m[2]) if r'\1' in b else b), t)
    t = re.sub(r'(?m)^(\s*[-–+•*]\s*Thi hành):\s*([^\n]+?)\.?$', lambda m: m[1].replace('Thi hành', '') + m[2] + ' chịu trách nhiệm thi hành.', t)
    t = re.sub(r'(?m)^(\s*[-–+•*]\s*(?:Xét |Theo |Căn cứ |Yêu cầu ))([A-ZĐÀÁẢÃẠĂẰẮẲẴẶÂẦẤẨẪẬÈÉẺẼẸÊỀẾỂỄỆÌÍỈĨỊÒÓỎÕỌÔỒỐỔỖỘƠỜỚỞỠỢÙÚỦŨỤƯỪỨỬỮỰỲÝỶỸỴ])(?=[a-zà-ỹđ]+\s)', lambda m: m[1] + (m[2].lower() if re.match(r'(?:Rà|Làm|Khẩn|Đề|Bảo|Vừa|Tăng|Bài|Ý|Tổ chức|Chỉ đạo|Xử|Kiểm|Phối|Tập trung|Tinh|Thực|Các|Hồ sơ)\s', t[m.start(2):]) else m[2]), t)
    return re.sub(r'(?m)^(\s*[-–+•*]\s*)([a-zà-ỹđ])', lambda m: m[1] + m[2].upper(), t)


_NN = re.compile(r'^\s*[-–+•*]\s*(?=(?:Báo cáo (?:Thủ tướng|Phó Thủ tướng|Chủ tịch|Bộ trưởng)|Đồng gửi|Gửi (?!kèm)))(?!.*(?:\d{1,2}/\d|trước|kết quả|:))(.+)$', re.I)
_NN2 = re.compile(r'^\s*[-–+•*]\s*(?:Nơi\s+nhận(?:\s+(?:có\s+)?thêm)?|Đồng\s+gửi|Gửi\s+thêm)\s*:?\s+(.+)$', re.I)      # "Nơi nhận: …", "Đồng gửi: …": cả dòng là nơi nhận
_LANH_DAO = re.compile(r'(?:các\s+)?(?:Phó\s+)?Thủ\s+tướng(?:\s+Thường\s+trực)?(?:\s+Chính\s+phủ)?(?:\s+(?:[A-ZĐÀ-Ỹ][a-zà-ỹ]+\s?){2,4})?')
_DAU_CQ = r'(?:Bộ|Ban|Văn phòng|Cục|Ủy ban|Hội đồng|Tổng|Hội|Đài|TTXVN|VTV|VOV|VCCI|Công ty|Viettel|VNPT|EVN|PVN|Tập đoàn|Thành viên|thành viên|Tỉnh ủy|Thành ủy|Ngân hàng|Kiểm toán|Mặt trận|Liên đoàn|Sở|Thanh tra|Bảo hiểm|các )'
def _tach_mot(c):
    """Một mục nơi nhận ("TTg, PTTg A; các bộ …") → các dòng riêng; lãnh đạo gộp một dòng "(để b/c)"."""
    c = re.sub(r'\s*(?:để\s+(?:biết|báo\s+cáo|b/c)|\(để\s+b/c\))\s*$', '', c.strip(' .')); c = re.sub(r'^(?:báo\s+cáo|đồng\s+gửi|gửi(?:\s+thêm)?)\s*:?\s+', '', c, flags=re.I); ra = []
    ld = [re.sub(r'\s+', ' ', m[0]).strip() for m in _LANH_DAO.finditer(c)]
    if ld:
        ra.append(', '.join(ld) + ' (để b/c)'); c = _LANH_DAO.sub('\x00', c); c = re.sub(r'(?:\s*(?:,|và)?\s*\x00\s*)+(?:,|và)?\s*', ' | ', c).strip(' |,')
    for d in [x.strip(' ,') for x in c.split('|') if x.strip(' ,')]:
        P = re.split(r',\s+(?=' + _DAU_CQ + r')|\s+và\s+(?=Công ty)', d) if not re.match(r'(?:(?:các|\d+)\s+(?:[Bb]ộ|tỉnh|cơ quan)|(?:các\s+)?(?:Tỉnh|Thành)\s+ủy,\s)', d) else [d]
        ra += [x.strip()[:1].upper() + x.strip()[1:] for x in P if x.strip()]
    ra = ['Các Bộ: ' + x if re.fullmatch(r'(?:' + _TB + r')(?:, (?:' + _TB + r'))+', x) else x for x in ra]
    ra = [x[4:] if re.fullmatch(r'Các Bộ (?:' + _TB + ')', x) else x for x in ra]
    return [re.sub(r'^Ủy ban nhân dân (?=[A-ZĐ][^,]{2,20}, [A-ZĐ])', 'Ủy ban nhân dân các tỉnh, thành phố: ', re.sub(r'^Các bộ (?=[A-ZĐ])', 'Các Bộ: ', x)) for x in ra]
def bo_trong(t):
    """"cùng Tài chính, Tư pháp hoàn thiện", "góp ý của Kế hoạch và Đầu tư, Xây dựng": đủ chữ "Bộ" trước từng tên."""
    ten = r'(?:(?:Bộ\s+)?(?:' + _TB + r')(?![\wÀ-ỹ])(?!\s+(?:tỉnh|thành\s+phố|các|địa\s+phương|huyện|xã|phường|Hà|cấp)))'
    def thay(m):
        X = re.findall(r'(?:Bộ\s+)?(?:' + _TB + r')(?![\wÀ-ỹ])', m[2])
        if len(X) == 1 and len(X[0].split()) < 4 or not any(not x.startswith('Bộ') for x in X): return m[0]
        return m[1] + re.sub(r'(?<!Bộ )(?<![\wÀ-ỹ])(' + _TB + r')(?![\wÀ-ỹ])', r'Bộ \1', m[2])
    return re.sub(r'((?<![\wÀ-ỹ])(?:với|cùng|của|do|gửi|phối\s+hợp|nhất\s+là|lãnh\s+đạo|đại\s+diện(?:\s+lãnh\s+đạo)?|có)\s+)(' + ten + r'(?:(?:,\s+|\s+và\s+)' + ten + r')*)', thay, t)
def tach_noi_nhan(t):
    """Dòng chỉ dặn gửi ai ("Báo cáo TTg, PTTg …; đồng gửi Vụ …") không phải việc phải làm: đưa về phần Nơi nhận."""
    con, nn = [], []
    for d in t.split('\n'):
        m = _NN.match(d) or _NN2.match(d)
        if not m: con.append(d); continue
        for c in re.split(r';\s*', m[1].strip(' .')):
            if re.match(r'(?:(?:đồng\s+)?gửi\s+)?(?:thêm\s+)?một số', c.strip(), re.I) or not c.strip(): continue
            nn += [x for x in _tach_mot(c) if x not in nn]
    ld = [x for x in nn if x.endswith('(để b/c)')]
    if len(ld) > 1:
        T_ = list(dict.fromkeys(y.strip() for x in ld for y in x[:-9].split(', '))); T_ = [y for j, y in enumerate(T_) if not (y in ('Thủ tướng', 'Thủ tướng Chính phủ') and any(z in ('Thủ tướng', 'Thủ tướng Chính phủ') for z in T_[:j]))]; nn = [', '.join(T_) + ' (để b/c)'] + [x for x in nn if x not in ld]
    return '\n'.join(con), nn


_NB = re.compile(r'^\s*-\s*(?:Như\b|VPCP|VP\b|Văn\s+phòng\s+(?:UBND|HĐND|Sở)|Lãnh\s+đạo\s+VP|Lưu|Trung\s+tâm)', re.I)
def them_noi_nhan(bai, nn, du=False):
    """Đặt các nơi nhận người soạn dặn vào sau dòng đầu của mục Nơi nhận, theo đúng thứ tự, nếu bài chưa có. du: người soạn ghi trọn danh sách "Nơi nhận: …" thì bỏ các cơ quan mô hình tự thêm. Trả (bài, [dòng đã thêm])."""
    v = list(re.finditer(r'^\s*N[ơo]i\s+nh[ậa]n\s*:[^\n]*\n+', bai, re.M))
    if not v or not nn: return bai, []
    kg = re.search(r'(?ms)^\s*Kính\s+gửi\s*:(.*?)\n\s*\n', bai[:v[-1].start()])
    a = v[-1].end(); duoi = bai[a:]; them = []; bo = {'và', 'các', 'chính', 'phủ', 'bộ', 'vụ', 'ban', 'dân', 'nhân', 'ủy', 'tỉnh', 'thành', 'phố'}
    chu = lambda x: set(re.findall(r'[a-zà-ỹđ]+', re.sub(r'\(.*?\)', '', re.sub(_t + '(' + _B + ')' + _s, lambda m: BO[m[1]], mo_viet_tat(x))).lower())) - bo
    h = re.match(r'(?:[ \t]*-[^\n]*\n(?:[ \t]*(?!-|[A-ZĐ]{2,}[A-ZĐ .]*\n|\[|\n)[^\n]*\n)*)*', duoi); khoi, sau = duoi[:h.end()], duoi[h.end():]
    dong = [x for x in re.split(r'\n(?=[ \t]*-)', khoi.rstrip('\n')) if x.strip()]
    if not dong: return bai, []
    if du and nn: dong = [d for d in dong if _NB.match(d) or re.search(r'\b(?:Thủ tướng|TTg)', d) and not d.strip().startswith('- VPCP') or any(chu(x) and len(chu(x) & chu(d)) >= 0.8 * len(chu(x)) and len(chu(d)) <= 1.7 * len(chu(x)) + 1 for x in nn)]
    moi = []
    for x in nn:
        w = chu(x)
        if '(để b/c)' in x:                                                         # đã có dòng gửi Thủ tướng, Phó Thủ tướng thì thay dòng đó cho đúng tên
            I = [k for k, d in enumerate(dong) if re.search(r'^\s*-\s*(?:Các\s+)?(?:Phó\s+)?(?:Thủ tướng|TTg|PTTg)', d)]
            if I and re.sub(r'\W', '', dong[I[0]]).lower() == re.sub(r'\W', '', x).lower() and len(I) == 1: continue
            for k in reversed(I): dong.pop(k)
            moi.insert(0, x); them.append(x); continue
        loai_ = lambda z: next((k for k, p in enumerate((r'Thành\s+ủy|Tỉnh\s+ủy', r'HĐND|Hội\s+đồng\s+nhân\s+dân')) if re.search(p, z)), None)      # "Thành ủy Cần Thơ" không phải "UBND thành phố Cần Thơ"
        bo_x = re.fullmatch(r'Bộ\s+(' + _TB + r')', x.strip())                          # "Bộ Tài chính" không phải "Bộ Tài nguyên và Môi trường": so đúng tên, không so chữ
        if bo_x:
            co_ = lambda d: bool(re.search(r'(?<![\wÀ-ỹ])' + re.escape(bo_x[1]) + r'(?![\wÀ-ỹ])', re.sub(_t + '(' + _B + ')' + _s, lambda m: BO[m[1]], d)))
            if any(co_(d) for d in dong + ['- ' + z for z in moi if z.startswith(('Bộ', 'Các Bộ'))]) or kg and co_(kg[1]) and re.match(r'\s*-\s*Như\s+trên', dong[0] if dong else ''): continue
            moi.append(x); them.append(x); continue
        if w and any(len(w & chu(d)) >= 0.8 * len(w) and (loai_(x) is None or re.search((r'Thành\s+ủy|Tỉnh\s+ủy', r'HĐND|Hội\s+đồng\s+nhân\s+dân')[loai_(x)], d)) for d in dong + ['- ' + z for z in moi]): continue
        if w and kg and w <= chu(kg[1]) and (loai_(x) is None or re.search((r'Thành\s+ủy|Tỉnh\s+ủy', r'HĐND|Hội\s+đồng\s+nhân\s+dân')[loai_(x)], kg[1])) and re.match(r'\s*-\s*Như\s+trên', dong[0] if dong else ''): continue        # đã là nơi nhận chính: "Như trên" đủ rồi
        moi.append(x); them.append(x)
    i = 1 if dong and re.match(r'\s*-\s*Như\b', dong[0]) else 0
    return bai[:a] + '\n'.join(dong[:i] + [f'- {x};' for x in moi] + dong[i:]) + '\n' + sau, them


# ---------- khối ký
_KT = {'THỦ TƯỚNG': 'PHÓ THỦ TƯỚNG', 'BỘ TRƯỞNG, CHỦ NHIỆM': 'PHÓ CHỦ NHIỆM', 'CHỦ TỊCH': 'PHÓ CHỦ TỊCH', 'BỘ TRƯỞNG': 'THỨ TRƯỞNG', 'GIÁM ĐỐC': 'PHÓ GIÁM ĐỐC', 'CỤC TRƯỞNG': 'PHÓ CỤC TRƯỞNG'}
_THEO = {'TTg': 'THỦ TƯỚNG', 'PTTg': 'KT. THỦ TƯỚNG\nPHÓ THỦ TƯỚNG', 'PTTg Thường trực': 'KT. THỦ TƯỚNG\nPHÓ THỦ TƯỚNG THƯỜNG TRỰC', 'PCN': 'KT. BỘ TRƯỞNG, CHỦ NHIỆM\nPHÓ CHỦ NHIỆM', 'BTCN': 'BỘ TRƯỞNG, CHỦ NHIỆM', 'BT-CN': 'BỘ TRƯỞNG, CHỦ NHIỆM', 'PCT': 'KT. CHỦ TỊCH\nPHÓ CHỦ TỊCH', 'PCT Thường trực': 'KT. CHỦ TỊCH\nPHÓ CHỦ TỊCH THƯỜNG TRỰC', 'CT': 'CHỦ TỊCH', 'GĐ': 'GIÁM ĐỐC', 'PGĐ': 'KT. GIÁM ĐỐC\nPHÓ GIÁM ĐỐC'}
_THEO.update({'PCVP': 'TL. CHỦ TỊCH\nKT. CHÁNH VĂN PHÒNG\nPHÓ CHÁNH VĂN PHÒNG', 'CVP': 'TL. CHỦ TỊCH\nCHÁNH VĂN PHÒNG', 'PTTg TT': _THEO['PTTg Thường trực'], 'PCT TT': _THEO['PCT Thường trực'], 'Phó Chủ nhiệm': _THEO['PCN'], 'Phó Thủ tướng': _THEO['PTTg'], 'Thủ tướng': _THEO['TTg'], 'Chủ tịch': _THEO['CT'], 'Phó Chủ tịch': _THEO['PCT'], 'Giám đốc': _THEO['GĐ'], 'Phó Giám đốc': _THEO['PGĐ']})
def _theo(ch):
    """Chức danh ở câu dặn → các dòng chức danh của khối ký."""
    if ch in _THEO: return _THEO[ch]
    c = re.sub(r'\s+', ' ', ch or '').strip()
    if re.fullmatch(r'Phó (?:Tổng cục trưởng|Cục trưởng|Chi cục trưởng|Trưởng ban|Viện trưởng|Tổng Giám đốc|Hiệu trưởng)', c): return f'KT. {c[4:].upper()}\n{c.upper()}'
    if c == 'Thứ trưởng': return 'KT. BỘ TRƯỞNG\nTHỨ TRƯỞNG'
    return c.upper() if re.fullmatch(r'Bộ trưởng|Tổng cục trưởng|Cục trưởng|Chi cục trưởng|Viện trưởng|Tổng Giám đốc|Hiệu trưởng', c) else ''
_CHU_KY = re.compile(r'(?:^[ \t]*(?:TM\.|TL\.|TUQ\.|Q\.)[^\n]*\n)?(?:^[ \t]*KT\.[^\n]*\n)?(?:^[ \t]*(?:PHÓ\s+|THỨ\s+)?(?:THỦ TƯỚNG|CHỦ TỊCH|CHỦ NHIỆM|BỘ TRƯỞNG|TRƯỞNG|GIÁM ĐỐC|CỤC TRƯỞNG|CHÁNH VĂN PHÒNG)[^\n]*\n)?\s*^[ \t]*\[Họ và tên\][ \t]*$', re.M)
def khoi_ky(bai, ky=None):
    """Chỉ sửa khối ký đứng riêng dòng ở cuối bài: đúng người, đúng chức danh nếu câu dặn có; không có thì chỉ sửa cặp chức danh vô lý ("KT. THỦ TƯỚNG" rồi "PHÓ CHỦ NHIỆM"). Trả (bài, đã sửa gì)."""
    v = list(re.finditer(r'^\s*N[ơo]i\s+nh[ậa]n\s*:', bai, re.M))
    if not v: return bai, ''
    a = v[-1].end(); M = [m for m in _CHU_KY.finditer(bai, a)]
    if not M: return bai, ''
    m = M[-1]; cu = m[0]; d = [x.strip() for x in cu.split('\n') if x.strip()]
    if ky and ky.get('dung') and ky['chuc'] and not _theo(ky['chuc']):                # QĐ-98: chức vụ người soạn tự ghi trên phiếu, không có trong bảng: lấy đúng chữ ấy
        c = re.sub(r'\s+', ' ', ky['chuc']).strip(' .'); g = re.match(r'phó\s+(.+)$', c, re.I); g2 = re.match(r'((?:KT|TL|TM|TUQ|Q)\.\s*[^,]+),\s*(.+)$', c, re.I)
        dong = [g2[1], g2[2]] if g2 else ['KT. ' + g[1], c] if g else [c]; moi = '\n'.join([x.upper() for x in dong] + ['', ky['ten'] or '[Họ và tên]']); dau = re.match(r'\s*', cu)[0]; ra = bai[:m.start()] + dau + moi + bai[m.end():]
        return (ra, ' / '.join(x for x in moi.split('\n') if x)) if ra != bai else (bai, '')
    if ky and _theo(ky['chuc']) and any(re.match(r'(?:KT\.|TM\.|PHÓ|THỨ|THỦ|CHỦ|BỘ|TRƯỞNG|GIÁM)', x) for x in d[:-1]):
        tm = [x for x in d[:-1] if x.startswith('TM.') and not _theo(ky['chuc']).startswith('TL.')]; moi = '\n'.join(tm + [_theo(ky['chuc']), '', ky['ten'] or '[Họ và tên]'])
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
