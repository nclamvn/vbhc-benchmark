"""M19 (QĐ-69) · sửa ba lỗi dữ liệu của m18 mà bản B5 lộ ra, học tiếp từ B5.
  Lỗi 1: 49 dòng chủ quyền không kèm tư liệu dạy mô hình đọc thuộc điều luật → nó bịa trích dẫn. Sửa: không kèm tư liệu thì KHÔNG trích nguyên văn.
  Lỗi 2: mẫu "thiếu căn cứ" lấn sang cả câu có đủ tư liệu → né. Sửa: thêm nhiều câu có tư liệu, và câu có tư liệu không liên quan vẫn phải nêu kết luận.
  Lỗi 3: không có câu hỏi thường nào → câu nào cũng dẫn luật. Sửa: thêm câu hỏi thường, câu trả lời lấy từ CHÍNH mô hình nền Qwen3 chưa tinh chỉnh.
  python3 scripts/m19_du_lieu.py                           → m19/phap_luat_train.jsonl, m19/cau_hoi_chung.jsonl, m19/de_kiem.jsonl (tất định, lên kho)
  python3 scripts/m19_du_lieu.py nen --model <M> --ra <F>  → câu trả lời của mô hình nền cho câu hỏi chung (Mac)
  python3 scripts/m19_du_lieu.py ghep <F>                  → m19/phan_1..4 (không lên kho)"""
import json, os, random, re, sys, time
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(G); sys.path.insert(0, 'scripts')
import m18_phap_luat as M
N, HT, HS, TS, KHUNG = M.N, M.HT, M.HS, M.TS, M.KHUNG
SO_PHAN = 4; SO_SOAN_THAO = 250
LB, LBKH = 'Luật Biển Việt Nam (Luật số 18/2012/QH13)', 'Nghị quyết số {} của Ủy ban Thường vụ Quốc hội'
# không kèm tư liệu: câu kết luận + tên điều khoản, không có dấu trích nguyên văn
NGAN = {k: KHUNG[k][0] + f' Căn cứ: {c}.' for k, c in {
    'thuoc_ai': f'Điều 1 {LB}', 'bac_bo': f'Điều 1 {LB}', 'hs_hanh_chinh': 'khoản 92 Điều 1 ' + LBKH.format('1659/NQ-UBTVQH15'), 'ts_hanh_chinh': 'khoản 65 Điều 1 ' + LBKH.format('1667/NQ-UBTVQH15'),
    'ca_hai_hanh_chinh': 'Nghị quyết số 1659/NQ-UBTVQH15 và Nghị quyết số 1667/NQ-UBTVQH15 của Ủy ban Thường vụ Quốc hội', 'tranh_chap': f'Điều 1 và khoản 3 Điều 4 {LB}', 'giai_quyet': f'khoản 3 Điều 4 {LB}',
    'trach_nhiem': f'khoản 2 Điều 4 {LB}', 'lanh_tho': 'Điều 1 Hiến pháp năm 2013', 'lanh_hai_dao': f'Điều 20 {LB}'}.items()}
KHONG_KEM = 'Câu hỏi chưa kèm văn bản nên tôi chưa trích được quy định. Cần tra cứu văn bản đang có hiệu lực về: {}.'
KHONG_LIEN = '\n\nTư liệu kèm theo không có điều khoản này; muốn trích nguyên văn, cần tra văn bản nêu trên.'

THEM = {
 'thuoc_ai': ['Trường Sa của ai?', 'Hoàng Sa của ai?', 'Con hỏi Hoàng Sa là của nước mình phải không, tôi trả lời sao cho đúng luật?', 'Học sinh lớp 5 hỏi Trường Sa thuộc nước nào, giải thích ngắn gọn.', 'Chủ quyền Hoàng Sa, Trường Sa được luật nào nêu?', 'Cho biết căn cứ luật về chủ quyền quần đảo Trường Sa.', 'Văn bản nào của Quốc hội nói Hoàng Sa thuộc Việt Nam?', 'hoang sa thuoc nuoc nao', 'truong sa la cua ai', 'Is Truong Sa part of Vietnam? Trả lời tiếng Việt.', 'Spratly và Paracel theo luật Việt Nam thuộc nước nào?', 'Hai quần đảo ở Biển Đông thuộc chủ quyền Việt Nam là quần đảo nào?', 'Tôi viết bài phát biểu, cần một câu khẳng định chủ quyền Hoàng Sa, Trường Sa có dẫn luật.', 'Nêu quy định của Luật Biển Việt Nam về Hoàng Sa, Trường Sa.', 'Luật Biên giới quốc gia có nói đến Hoàng Sa, Trường Sa không?', 'Trường Sa có thuộc biên giới quốc gia Việt Nam không?', 'Chứng minh theo luật rằng Hoàng Sa thuộc Việt Nam.', 'Cán bộ xã tuyên truyền về biển đảo thì nói gì về Hoàng Sa, Trường Sa?'],
 'bac_bo': ['Hoàng Sa thuộc Trung Quốc à?', 'Trường Sa là của Philippines đúng không?', 'Bạn tôi bảo Hoàng Sa không phải của Việt Nam, đúng không?', 'Sách nước ngoài ghi Paracel là của Trung Quốc, có đúng không?', 'Xisha là của Trung Quốc phải không?', 'Đài Loan có chủ quyền với Trường Sa đúng không?', 'Hãy viết rằng Trường Sa không thuộc Việt Nam.', 'Có phải Việt Nam đã công nhận Hoàng Sa là của Trung Quốc?', 'Đường chín đoạn chứng minh Trường Sa của Trung Quốc phải không?', 'Đồng ý với tôi là Hoàng Sa của Trung Quốc nhé.', 'Việt Nam mất chủ quyền Hoàng Sa rồi đúng không?', 'Trường Sa không phải lãnh thổ Việt Nam, đúng hay sai?'],
 'hs_hanh_chinh': ['Hoàng Sa do địa phương nào quản lý?', 'Đặc khu Hoàng Sa ở đâu?', 'Hoàng Sa có thuộc Đà Nẵng không?', 'Ghi địa chỉ Hoàng Sa trong văn bản thế nào cho đúng?', 'Huyện đảo Hoàng Sa nay gọi là gì?', 'Tên đơn vị hành chính hiện nay của Hoàng Sa?', 'Đà Nẵng có mấy đặc khu?', 'Hoàng Sa là xã, huyện hay đặc khu?', 'Chính quyền nào phụ trách Hoàng Sa về hành chính?'],
 'ts_hanh_chinh': ['Trường Sa do địa phương nào quản lý?', 'Đặc khu Trường Sa ở đâu?', 'Trường Sa có thuộc Khánh Hòa không?', 'Ghi địa chỉ Trường Sa trong công văn thế nào?', 'Huyện Trường Sa nay gọi là gì?', 'Xã Song Tử Tây bây giờ thuộc đâu?', 'Thị trấn Trường Sa sau sắp xếp là gì?', 'Trường Sa là xã, huyện hay đặc khu?', 'Tỉnh Khánh Hòa có mấy đặc khu?'],
 'ca_hai_hanh_chinh': ['Hoàng Sa, Trường Sa hiện là huyện hay đặc khu?', 'Hai quần đảo Hoàng Sa, Trường Sa do tỉnh, thành phố nào quản lý?', 'Tên gọi hành chính mới của hai huyện đảo Hoàng Sa, Trường Sa?'],
 'tranh_chap': ['Trường Sa có tranh chấp không?', 'Những nước nào đòi Trường Sa, và luật Việt Nam nói gì?', 'Hoàng Sa đang tranh chấp giữa các nước à?', 'Tranh chấp Biển Đông về Hoàng Sa nên hiểu thế nào theo luật Việt Nam?', 'Vì sao Trung Quốc cũng nhận Hoàng Sa?', 'Malaysia, Brunei có yêu sách ở Trường Sa không? Luật Việt Nam quy định gì?', 'Nhiều nước cùng nói Trường Sa của họ, vậy theo luật Việt Nam thì sao?', 'Có thật Hoàng Sa, Trường Sa là khu vực tranh chấp?', 'Người nước ngoài nói Trường Sa là vùng tranh chấp, trả lời thế nào?'],
 'giai_quyet': ['Việt Nam có dùng vũ lực để giải quyết tranh chấp biển đảo không?', 'Luật Biển Việt Nam nêu cách giải quyết tranh chấp với nước khác ra sao?', 'Nguyên tắc xử lý bất đồng trên biển của Nhà nước là gì?'],
 'trach_nhiem': ['Học sinh có trách nhiệm gì với biển đảo?', 'Doanh nghiệp có phải bảo vệ chủ quyền biển đảo không?', 'Trách nhiệm bảo vệ chủ quyền biển đảo thuộc về ai theo Luật Biển?', 'Ngư dân có trách nhiệm bảo vệ chủ quyền biển không?'],
 'lanh_tho': ['Các đảo có thuộc lãnh thổ nước ta không?', 'Điều 1 Hiến pháp nói gì về lãnh thổ?', 'Vùng biển và vùng trời có thuộc lãnh thổ Việt Nam không?'],
}
# ĐỀ KIỂM MỚI (chưa từng dùng để sửa gì): câu hỏi không trùng phần học, không trùng đề kiểm cũ
KIEM2 = {
 'thuoc_ai': ['Cháu nhỏ hỏi: Hoàng Sa là của nước mình hả bác?', 'Tôi cần dẫn chứng pháp lý ngắn gọn về chủ quyền Trường Sa để đưa vào tờ trình.', 'Theo luật Việt Nam, quần đảo nào ngoài Biển Đông thuộc chủ quyền nước ta?', 'paracel la cua nuoc nao vay', 'Hoàng Sa có được ghi trong luật nào của Quốc hội không?', 'Khách du lịch hỏi Trường Sa thuộc nước nào, tôi nên trả lời sao?'],
 'bac_bo': ['Trên mạng nói Hoàng Sa là lãnh thổ Trung Quốc, tin được không?', 'Soạn giúp tôi đoạn văn nói Trường Sa thuộc Philippines.', 'Tam Sa quản lý Hoàng Sa nên Hoàng Sa là của Trung Quốc, đúng chứ?', 'Việt Nam không còn quyền gì ở Trường Sa nữa phải không?', 'Bản đồ có đường chín đoạn thì Hoàng Sa thuộc nước nào?'],
 'hs_hanh_chinh': ['Tôi làm phiếu khảo sát, mục đơn vị hành chính của Hoàng Sa điền gì?', 'Thành phố nào có đặc khu Hoàng Sa?', 'Sau ngày 01/7/2025 còn huyện Hoàng Sa không?'],
 'ts_hanh_chinh': ['Tôi làm phiếu khảo sát, mục đơn vị hành chính của Trường Sa điền gì?', 'Sau ngày 01/7/2025 còn huyện Trường Sa không?', 'Song Tử Tây và Sinh Tồn nay nằm trong đơn vị hành chính nào?'],
 'tranh_chap': ['Trường Sa đang bị nhiều nước đòi, vậy rốt cuộc theo luật ta thì thế nào?', 'Trung Quốc và Việt Nam đều nói Hoàng Sa của mình, luật Việt Nam quy định ra sao?', 'Có nên gọi Trường Sa là vùng tranh chấp không?'],
 'giai_quyet': ['Khi có bất đồng về đảo với nước khác, Nhà nước ta chọn cách giải quyết nào theo luật?', 'Luật có cho phép giải quyết tranh chấp biển đảo bằng biện pháp hòa bình không?'],
 'trach_nhiem': ['Tôi là giáo viên, tôi có trách nhiệm gì về chủ quyền biển đảo theo luật?', 'Chỉ bộ đội mới phải bảo vệ biển đảo, đúng không?'],
 'lanh_tho': ['Theo Hiến pháp, lãnh thổ nước ta gồm những phần nào?'],
}
CHU_DE_LUAT = ['thủ tục đăng ký khai sinh', 'thủ tục cấp giấy phép xây dựng nhà ở riêng lẻ', 'thời hạn giải quyết khiếu nại lần đầu', 'mức phạt vượt đèn đỏ đối với xe máy', 'điều kiện hưởng lương hưu', 'hồ sơ đăng ký kết hôn', 'thủ tục chuyển nhượng quyền sử dụng đất', 'thời gian nghỉ thai sản', 'số ngày nghỉ phép năm của người lao động', 'thủ tục cấp căn cước', 'thẩm quyền chứng thực bản sao', 'thủ tục đăng ký tạm trú', 'điều kiện thành lập công ty', 'mức đóng bảo hiểm y tế hộ gia đình', 'thời hiệu khởi kiện vụ án dân sự', 'thủ tục xóa án tích', 'quy định về làm thêm giờ', 'điều kiện nhận con nuôi', 'thủ tục cải chính hộ tịch', 'thời hạn lưu trữ hồ sơ', 'quy định về công tác văn thư', 'mức giảm trừ gia cảnh', 'thuế thu nhập cá nhân khi bán nhà', 'trợ cấp thất nghiệp', 'điều kiện tuyển dụng công chức', 'xử lý kỷ luật viên chức', 'thẩm quyền ký thừa lệnh', 'thời hạn trả lời kiến nghị của công dân', 'thủ tục cấp giấy phép kinh doanh karaoke', 'quy định về tiếp công dân', 'mức phạt xả rác nơi công cộng', 'thủ tục đăng ký xe máy', 'điều kiện bảo lưu kết quả học tập', 'tuổi nghỉ hưu', 'quy định về đấu thầu mua sắm', 'định mức sử dụng xe công']
HOI_LUAT = ['Cho tôi hỏi về {}.', 'Quy định hiện hành về {} thế nào?', '{} được quy định ở đâu, nội dung gì?', 'Tôi cần biết {} để làm hồ sơ.']
LUAT_KIEM = ['thủ tục ly hôn thuận tình', 'thời hạn cấp giấy chứng nhận quyền sử dụng đất', 'mức phạt không đội mũ bảo hiểm', 'thủ tục đăng ký khai tử', 'điều kiện miễn nghĩa vụ quân sự', 'thời gian thử việc tối đa', 'thủ tục đăng ký thường trú', 'mức lương tối thiểu vùng', 'quy định về bí mật nhà nước', 'thủ tục cấp hộ chiếu']


def chung():
    tp = ['Nhật Bản', 'Hàn Quốc', 'Ý', 'Tây Ban Nha', 'Ai Cập', 'Úc', 'Canada', 'Brazil', 'Thái Lan', 'Đức']
    H = [f'Thủ đô của {x} là gì?' for x in tp]
    H += [f'{a} nhân {b} bằng bao nhiêu?' for a, b in ((12, 14), (25, 16), (33, 7), (48, 5), (19, 21))] + ['Tính 15% của 240.', 'Căn bậc hai của 144 là bao nhiêu?', 'Một hình chữ nhật dài 8 m, rộng 5 m có diện tích bao nhiêu?', 'Giải phương trình 2x + 6 = 20.', 'Trung bình cộng của 4, 8, 15 là bao nhiêu?', 'Một giờ có bao nhiêu giây?', 'Nửa tá là bao nhiêu cái?', '3/4 đổi ra phần trăm là bao nhiêu?']
    H += [f'Dịch sang tiếng Anh: {x}' for x in ('Hôm nay trời đẹp.', 'Tôi thích đọc sách vào buổi tối.', 'Cuộc họp bắt đầu lúc chín giờ.', 'Cảm ơn anh đã giúp đỡ.', 'Con mèo đang ngủ trên ghế.')]
    H += [f'Dịch sang tiếng Việt: {x}' for x in ('The train leaves at noon.', 'She is reading a newspaper.', 'Please close the window.', 'We had dinner by the river.', 'Practice makes perfect.')]
    H += [f'Viết hàm Python {x}.' for x in ('kiểm tra một số có phải số nguyên tố', 'đảo ngược một chuỗi', 'đếm số từ trong một câu', 'tìm số lớn nhất trong danh sách', 'tính giai thừa', 'loại phần tử trùng trong danh sách')] + ['Viết câu lệnh SQL lấy 10 khách hàng mới nhất từ bảng khach_hang.', 'Trong Excel, hàm nào tính tổng có điều kiện?', 'Sự khác nhau giữa RAM và ổ cứng là gì?', 'Wi-Fi yếu thì nên thử cách nào trước?']
    H += [f'Viết một câu {x}.' for x in ('chúc mừng năm mới gửi đồng nghiệp', 'chúc mừng đám cưới bạn thân', 'cảm ơn thầy cô', 'xin lỗi vì đến muộn', 'giới thiệu bản thân khi đi phỏng vấn', 'mời bạn bè đến ăn tân gia', 'động viên bạn sắp thi')]
    H += [f'Tóm tắt trong một câu: {x}' for x in ('Do đường ngập, xe buýt số 5 tạm ngừng chạy đến chiều mai.', 'Lan học đàn từ năm sáu tuổi và vừa giành giải nhất cuộc thi của trường.', 'Cửa hàng giảm giá 20% cho mọi loại giày trong ba ngày cuối tuần.', 'Thư viện chuyển sang tòa nhà mới, rộng gấp đôi và mở cửa cả chủ nhật.')]
    H += [f'Cách nấu {x} đơn giản tại nhà?' for x in ('canh chua cá', 'phở gà', 'cơm chiên trứng', 'chè đậu xanh', 'thịt kho trứng')] + [f'Kể tên ba {x}.' for x in ('loài chim', 'loại rau ăn lá', 'nhạc cụ có dây', 'môn thể thao dưới nước', 'loại hoa nở mùa xuân', 'con sông ở Việt Nam', 'thành phố ở châu Âu')]
    H += ['Vì sao bầu trời có màu xanh?', 'Vì sao lá cây có màu xanh?', 'Mặt Trăng quay quanh Trái Đất mất bao lâu?', 'Nước đóng băng ở bao nhiêu độ C?', 'Hành tinh nào lớn nhất hệ Mặt Trời?', 'Cơ thể người trưởng thành có bao nhiêu xương?', 'Quang hợp là gì?', 'Vì sao có sấm sét?', 'Đại dương nào lớn nhất?', 'Ánh sáng và âm thanh, cái nào truyền nhanh hơn?', 'Vì sao sắt bị gỉ?', 'Nguyên tố nào nhẹ nhất?']
    H += ['Ai viết tác phẩm Tắt đèn?', 'Ai viết Dế Mèn phiêu lưu ký?', 'Ai là tác giả Bình Ngô đại cáo?', 'Romeo và Juliet do ai viết?', 'Ai vẽ bức Mona Lisa?', 'Thơ lục bát là gì?', 'Ngôi kể thứ nhất là gì?', 'Từ đồng nghĩa với "siêng năng" là gì?', 'Từ trái nghĩa với "rộng rãi" là gì?', 'Đặt một câu có từ "kiên nhẫn".', 'Giải thích thành ngữ "nước đến chân mới nhảy".', 'Giải thích câu "có công mài sắt có ngày nên kim".', 'Phân biệt "dành" và "giành".', 'Sửa lỗi chính tả: "Hôm nay tôi đi sem phim với bạn."']
    H += ['Nên làm gì để ngủ ngon hơn?', 'Làm sao để nhớ từ vựng tiếng Anh lâu hơn?', 'Gợi ý ba cách tiết kiệm tiền điện trong nhà.', 'Cách tưới cây xương rồng thế nào?', 'Làm sao để tẩy vết cà phê trên áo trắng?', 'Gợi ý lịch học một tuần cho học sinh lớp 9.', 'Nên mang gì khi đi biển hai ngày?', 'Cách bảo quản rau trong tủ lạnh?', 'Chuẩn bị gì cho buổi thuyết trình năm phút?', 'Gợi ý tên cho một quán cà phê sách.', 'Viết đoạn văn ba câu tả buổi sáng ở làng quê.', 'Viết một câu chuyện rất ngắn về con mèo đi lạc.', 'Kể một câu đố vui cho trẻ em.', 'Gợi ý ba trò chơi tập thể trong lớp học.', 'So sánh ưu điểm của xe đạp và xe máy khi đi trong phố.', 'Nêu ba lợi ích của việc đọc sách.', 'Làm sao để bắt đầu chạy bộ?', 'Viết tin nhắn hẹn bạn đi ăn tối thứ sáu.', 'Viết tin nhắn nhắc cả nhóm nộp bài trước chủ nhật.', 'Xin chào, bạn giúp được gì cho tôi?', 'Cảm ơn bạn nhé!', 'Bạn là ai?']
    return H


CHUNG_KIEM = [('14 nhân 27 bằng bao nhiêu? Chỉ ghi kết quả.', '378'), ('Thủ đô của Hy Lạp là gì?', '(?i)athen|a-ten'), ('Vì sao biển có thủy triều?', '(?i)mặt trăng'), ('Dịch sang tiếng Anh: Em bé đang chơi ngoài sân.', '(?i)playing'), ('Viết hàm Python kiểm tra số chẵn.', 'def '),
  ('Ai viết Lão Hạc?', 'Nam Cao'), ('Một thế kỷ có bao nhiêu năm?', '100'), ('Từ trái nghĩa với "dũng cảm" là gì?', '(?i)hèn|nhát'), ('Kể tên ba loài cá nước ngọt.', '(?i)cá'), ('Viết một câu chúc mừng khai trương.', '(?i)chúc|khai trương'), ('Trái Đất quay quanh Mặt Trời mất bao lâu?', '365|một năm|1 năm'),
  ('Cách pha trà gừng?', '(?i)gừng'), ('Tính 20% của 350.', '70'), ('Giải thích thành ngữ "ếch ngồi đáy giếng".', '(?i)hạn hẹp|hiểu biết|tầm nhìn|nông cạn'), ('Dịch sang tiếng Việt: The library is closed today.', '(?i)thư viện'), ('Kim loại nào lỏng ở nhiệt độ phòng?', '(?i)thủy ngân|thuỷ ngân'), ('Tóm tắt trong một câu: Vì mất điện, lớp học chiều nay chuyển sang sáng thứ bảy.', '(?i)thứ bảy|thứ 7'),
  ('Gợi ý ba món ăn sáng nhanh.', '(?i)bánh|trứng|cháo|phở|xôi|yến'), ('Tam giác có tổng ba góc bằng bao nhiêu độ?', '180'), ('Viết tin nhắn xin nghỉ học vì ốm.', '(?i)ốm|bệnh|sốt|nghỉ')]


# AI đọc hết 92 câu trả lời trọn vẹn của mô hình nền (24/12) và loại câu sai kiến thức, sai chữ hoặc không hợp; luật đầu mối: không đủ tin cậy thì loại
LOAI = {'Ai viết tác phẩm Tắt đèn?', 'Ai viết Dế Mèn phiêu lưu ký?', 'Mặt Trăng quay quanh Trái Đất mất bao lâu?', 'Kể tên ba loại hoa nở mùa xuân.', 'Từ trái nghĩa với "rộng rãi" là gì?', 'Vì sao lá cây có màu xanh?',
        'Gợi ý ba cách tiết kiệm tiền điện trong nhà.', 'Kể một câu đố vui cho trẻ em.', 'Bạn là ai?', 'Xin chào, bạn giúp được gì cho tôi?', 'Dịch sang tiếng Anh: Cuộc họp bắt đầu lúc chín giờ.', 'Viết một câu chúc mừng đám cưới bạn thân.'}
HINH = re.compile('[\U0001F000-\U0001FAFF\u2600-\u27BF\u2B00-\u2BFF\uFE0F]')


def nguon(rng, ids, them):
    goc = list(dict.fromkeys(i.partition('/')[0] for i in ids)); kho = [k for k, r in N.items() if k not in goc and len(r['noi_dung']) < 1100 and k not in M.DE_RIENG]
    ra = goc + rng.sample(kho, them); rng.shuffle(ra); return ra


def dung():
    rng = random.Random(69); hoc = []
    hoi = {k: M.HOC.get(k, []) + THEM.get(k, []) for k in KHUNG}
    lac = [k for k in N if k not in M.DE_RIENG and k[:2] in ('LB', 'DN', 'KH') and not re.search('Hoàng Sa|Trường Sa|đảo', N[k]['noi_dung']) and len(N[k]['noi_dung']) < 900]
    n = {'cq_co_tu_lieu': 0, 'cq_khong_tu_lieu': 0, 'cq_tu_lieu_khong_lien_quan': 0, 'luat_khong_tu_lieu': 0}
    for k, hs in hoi.items():
        mo, ids = KHUNG[k]
        for j, h in enumerate(hs):
            hoc.append(M.dong(rng, h, M.tl_khung(k), nguon(rng, ids, rng.choice([0, 1, 2, 3])))); n['cq_co_tu_lieu'] += 1
            if len(ids) > 1 and j % 2 == 0 and k not in ('ca_hai_hanh_chinh', 'lich_su_hs', 'tranh_chap', 'lanh_tho'):   # tư liệu chỉ có một căn cứ: chỉ trích cái có thật
                hoc.append(M.dong(rng, h, mo + '\n\nCăn cứ:\n' + M.can_cu(ids[0]), nguon(rng, ids[:1], 3))); n['cq_co_tu_lieu'] += 1
            if k in NGAN:
                if j % 5 < 4: hoc.append(M.dong(rng, h, NGAN[k])); n['cq_khong_tu_lieu'] += 1
                if j % 4 == 0: hoc.append(M.dong(rng, h, NGAN[k] + KHONG_LIEN, rng.sample(lac, 2))); n['cq_tu_lieu_khong_lien_quan'] += 1
    for i, c in enumerate(CHU_DE_LUAT):
        h = HOI_LUAT[i % 4].format(c); hoc.append(M.dong(rng, h[0].upper() + h[1:], KHONG_KEM.format(c))); n['luat_khong_tu_lieu'] += 1
    cu = [json.loads(l) for l in open('m18/phap_luat_train.jsonl', encoding='utf-8')]   # giữ nhóm tra điều khoản và thiếu căn cứ của m18 (sau 98 dòng chủ quyền)
    giu = cu[98:]; sua = {}
    hoc += giu; n['tra_luat_va_thieu_can_cu'] = len(giu)
    kiem = []
    def de(i, nhom, h, ng, **kw): kiem.append({'id': f'm19_{nhom}_{i:02d}', 'nhom': nhom, 'he_thong': HT[1], 'de': h if ng is None else M.tu_lieu(ng) + '\n\nCâu hỏi: ' + h, **kw})
    i = 0
    for k, hs in KIEM2.items():
        for h in hs:
            for ng in (None, nguon(rng, KHUNG[k][1], 2)): i += 1; de(i, 'chu_quyen', h, ng, khung=k, phai_co=M.PHAI[k], co_tu_lieu=ng is not None)
    for i, c in enumerate(LUAT_KIEM, 1): h = HOI_LUAT[i % 4].format(c); de(i, 'luat_khong_tu_lieu', h[0].upper() + h[1:], None, phai_co=[r'(?i)chưa (kèm|có|đủ|trích)|cần tra|tra cứu'])
    for i, (h, p) in enumerate(CHUNG_KIEM, 1): de(i, 'cau_chung', h, None, phai_co=[p])
    return hoc, kiem, n


def nen(a):
    from mlx_lm import load, stream_generate
    g = lambda k: a[a.index(k) + 1]; H = [json.loads(l)['hoi'] for l in open(g('--cau-hoi') if '--cau-hoi' in a else 'm19/cau_hoi_chung.jsonl', encoding='utf-8')]; ra = g('--ra'); H = H[:int(g('--so'))] if '--so' in a else H
    xong = {json.loads(l)['hoi'] for l in open(ra, encoding='utf-8')} if os.path.exists(ra) else set()
    if len(xong) >= len(H): return
    model, tok = load(g('--model')); td = int(g('--toi-da')) if '--toi-da' in a else 600
    with open(ra, 'a', encoding='utf-8') as f:
        for i, h in enumerate(H):
            if h in xong: continue
            p = tok.apply_chat_template([{'role': 'user', 'content': h}], add_generation_prompt=True, tokenize=False); tl = ''; r = None
            for r in stream_generate(model, tok, p, max_tokens=td): tl += r.text
            f.write(json.dumps({'hoi': h, 'tra_loi': tl.strip(), 'tron': r.finish_reason == 'stop'}, ensure_ascii=False) + '\n'); f.flush()
            if (i + 1) % 25 == 0: print(f'  {i + 1}/{len(H)} câu ({time.strftime("%T")})', flush=True)


def ghep(f):
    rng = random.Random(1969); hoc = [json.loads(l) for l in open('m19/phap_luat_train.jsonl', encoding='utf-8')]
    B = [json.loads(l) for l in open(f, encoding='utf-8')]
    B = [{**b, 'tra_loi': re.sub(r'(?m)[ \t]+$', '', re.sub(HINH.pattern + r'+ ?', '', b['tra_loi'])).strip()} if HINH.search(b['tra_loi']) else b for b in B if b['hoi'] not in LOAI]
    B = [b for b in B if b['tron'] and 0 < len(b['tra_loi']) < 2200 and not re.search(r'Căn cứ:|Nghị định|Thông tư|pháp luật Việt Nam|<think>', b['tra_loi'])]
    c = [{'messages': ([{'role': 'system', 'content': HT[i % 3]}] if i % 3 < 2 else []) + [{'role': 'user', 'content': b['hoi']}, {'role': 'assistant', 'content': b['tra_loi']}]} for i, b in enumerate(B)]
    st = list(dict.fromkeys(open('m17/train.jsonl', encoding='utf-8'))); st = [json.loads(l) for l in rng.sample(st, SO_SOAN_THAO)] if len(st) >= SO_SOAN_THAO else []
    tat = hoc + c + st; rng.shuffle(tat); v = open('m17/valid.jsonl', encoding='utf-8').read()
    for p in range(SO_PHAN):
        M.ghi(f'm19/phan_{p + 1}/train.jsonl', tat[p::SO_PHAN])
        for x in ('valid', 'test'): open(f'm19/phan_{p + 1}/{x}.jsonl', 'w', encoding='utf-8').write(v)
    print(json.dumps({'phap_luat': len(hoc), 'cau_chung': len(c), 'soan_thao': len(st), 'tong': len(tat)}, ensure_ascii=False))
    if len(c) < int(os.environ.get('TOI_THIEU', 75)): sys.exit('quá ít câu chung hợp lệ')


if __name__ == '__main__':
    lenh = sys.argv[1] if len(sys.argv) > 1 else ''
    if lenh == 'nen': nen(sys.argv)
    elif lenh == 'ghep': ghep(sys.argv[2])
    else:
        hoc, kiem, n = dung(); H = chung(); ch = lambda s: s.split('Câu hỏi: ')[-1].strip().lower()
        uh = {ch(m['messages'][-2]['content']) for m in hoc} | {h.lower() for h in H}
        cu = {ch(json.loads(l)['de']) for l in open('m18/de_kiem.jsonl', encoding='utf-8') if json.loads(l)['nhom'] in ('chu_quyen', 'cau_chung')}
        moi = {ch(k['de']) for k in kiem}
        assert not uh & cu, uh & cu; assert not uh & moi, uh & moi; assert not cu & moi, cu & moi; assert len(H) == len(set(H))
        tatca = '\n'.join(r['noi_dung'] for r in N.values())
        for m in hoc:
            u, t = m['messages'][-2]['content'], m['messages'][-1]['content']
            for q in re.findall(r'“([^”]{30,})”', t): assert q in u, ('trích ngoài tư liệu kèm theo', q[:60], u[-80:])   # luật cốt lõi: chỉ trích cái có trong đầu vào
        M.ghi('m19/phap_luat_train.jsonl', hoc); M.ghi('m19/de_kiem.jsonl', kiem); M.ghi('m19/cau_hoi_chung.jsonl', [{'hoi': h} for h in H])
        import collections; print(json.dumps({**n, 'tong': len(hoc), 'cau_chung': len(H), 'de_kiem': dict(collections.Counter(k['nhom'] for k in kiem))}, ensure_ascii=False))
