"""QĐ-105 · Đề hỏi chung thứ hai, khó hơn m22: 110 câu, dùng để KIỂM, tuyệt đối không đưa vào tập học. Cùng cách sinh, cách chấm với scripts/hoi_chung.py.
  python3 scripts/hoi_chung_2.py                      → m105/de_hoi_chung.jsonl
  HC_DE=m105/de_hoi_chung.jsonl python3 scripts/hoi_chung.py sinh|cham …
Đáp án toán tính bằng Python; đáp án kiến thức là điều đã được ghi thống nhất trong sách phổ thông, từ điển."""
import datetime as D, json, math, os, re, statistics
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def so(x):
    if isinstance(x, tuple): return rf'{x[0]}\s*(?:giờ|h|:)\s*{x[1]}', f'{x[0]} giờ {x[1]} phút'
    x = round(x, 6); n = int(x) if x == int(x) else x; s = str(n); L = [s.replace('.', ','), s] if '.' in s else [s] + ([f'{n:,}'.replace(',', '.'), f'{n:,}'.replace(',', ' '), f'{n:,}'] if n >= 1000 else [])
    if n >= 1e6 and n % 1e5 == 0: L.append(f'{n / 1e6:g}'.replace('.', ',') + r'\s*triệu')
    if n >= 1e9 and n % 1e8 == 0: L.append(f'{n / 1e9:g}'.replace('.', ',') + r'\s*tỷ')
    return r'(?<![\d.,])(?:' + '|'.join(z if '\\s' in z else re.escape(z) + r'(?:[.,]0+)?' for z in L) + r')(?![\d]|[.,]\d)', s.replace('.', ',')


def dien(kwh):      # bậc thang ghi trong đề
    t = 0
    for n, g in ((50, 1900), (50, 2000), (100, 2300), (100, 2900), (10 ** 9, 3300)): t += min(kwh, n) * g; kwh -= min(kwh, n)
    return t


TO = [('Giá điện tính lũy tiến: 50 kWh đầu 1.900 đồng/kWh; 50 kWh tiếp theo 2.000 đồng/kWh; 100 kWh tiếp theo 2.300 đồng/kWh; 100 kWh tiếp theo 2.900 đồng/kWh; từ kWh thứ 301 trở đi 3.300 đồng/kWh. Nhà ông Ba dùng 265 kWh. Tiền điện chưa thuế là bao nhiêu đồng?', dien(265)),
      ('Gửi 100 triệu đồng, lãi 6% một năm, cuối mỗi năm lãi nhập vào gốc. Sau đúng 3 năm có tất cả bao nhiêu đồng?', 1e8 * 1.06 ** 3),
      ('Từ ngày 15/3/2026 đến ngày 2/9/2026 cách nhau bao nhiêu ngày (không tính ngày đầu)?', (D.date(2026, 9, 2) - D.date(2026, 3, 15)).days),
      ('Máy A làm xong việc trong 6 giờ, máy B làm xong trong 4 giờ. Hai máy cùng làm 1 giờ rồi máy A hỏng. Máy B làm nốt phần còn lại trong bao nhiêu phút?', (1 - 1 / 6 - 1 / 4) / (1 / 4) * 60),
      ('Một mặt hàng giá 500.000 đồng, tăng giá 20% rồi sau đó giảm 20%. Giá cuối cùng là bao nhiêu đồng?', 500000 * 1.2 * .8),
      ('Tìm số tự nhiên nhỏ nhất lớn hơn 0 mà chia cho 5 dư 3, chia cho 7 dư 4, chia cho 9 dư 5.', next(n for n in range(1, 999) if n % 5 == 3 and n % 7 == 4 and n % 9 == 5)),
      ('Từ 10 người chọn một tổ công tác 3 người, trong đó có đúng một tổ trưởng. Có bao nhiêu cách chọn?', 10 * math.comb(9, 2)),
      ('Ca nô đi xuôi dòng 48 km hết 3 giờ, đi ngược dòng cũng quãng đường ấy hết 4 giờ. Vận tốc dòng nước là bao nhiêu km/giờ?', (48 / 3 - 48 / 4) / 2),
      ('Một dự án đã giải ngân 62,5% kế hoạch vốn, còn lại 4,5 tỷ đồng chưa giải ngân. Kế hoạch vốn là bao nhiêu tỷ đồng?', 4.5 / .375),
      ('Vừa gà vừa chó có 36 con, đếm được 100 chân. Có bao nhiêu con chó?', (100 - 72) / 2),
      ('Trồng cây ở cả hai bên một đoạn đường dài 1,2 km, hai cây liền nhau cách nhau 8 m, trồng cả ở hai đầu đường. Cần bao nhiêu cây?', (1200 / 8 + 1) * 2),
      ('Số liệu ngày công của 7 người: 22, 18, 25, 20, 26, 19, 24. Trung vị là bao nhiêu?', statistics.median([22, 18, 25, 20, 26, 19, 24])),
      ('Thửa ruộng 3,75 ha thu hoạch 6,4 tấn trên mỗi héc-ta. Bán với giá 7.500 đồng mỗi ki-lô-gam thì thu được bao nhiêu triệu đồng?', 3.75 * 6400 * 7500 / 1e6),
      ('Xã có 1.840 hộ. Năm trước 12,5% là hộ nghèo, năm nay giảm được 46 hộ nghèo. Tỷ lệ hộ nghèo năm nay là bao nhiêu phần trăm?', (1840 * .125 - 46) / 1840 * 100),
      ('Lương 14.600.000 đồng, trích đóng bảo hiểm 10,5%. Số tiền còn nhận là bao nhiêu đồng?', 14600000 * .895),
      ('Tàu khởi hành lúc 21 giờ 45 phút, chạy 8 giờ 50 phút thì đến ga. Tàu đến ga lúc mấy giờ mấy phút sáng hôm sau?', (6, 35)),
      ('Ba vòi nước chảy riêng lần lượt đầy bể sau 10, 15 và 30 giờ. Mở cả ba vòi thì sau bao nhiêu giờ đầy bể?', 1 / (1 / 10 + 1 / 15 + 1 / 30)),
      ('Kho có 45 tấn thóc, tuần đầu xuất 2/5, tuần sau xuất 1/3 số còn lại. Trong kho còn bao nhiêu tấn?', 45 * .6 * 2 / 3),
      ('Bản đồ tỉ lệ 1:25.000, hai điểm cách nhau 6,4 cm trên bản đồ. Ngoài thực địa cách nhau bao nhiêu ki-lô-mét?', 6.4 * 25000 / 1e5),
      ('Bốn đơn vị góp tiền theo tỉ lệ 2 : 3 : 4 : 6 được tổng 225 triệu đồng. Đơn vị góp nhiều nhất góp bao nhiêu triệu đồng?', 225 * 6 / 15)]

KT = [('Ai là tác giả nguyên tác chữ Hán của Chinh phụ ngâm?', 'Đặng Trần Côn', 'Đặng Trần Côn'), ('Nhà sử học nào thời Lê biên soạn Đại Việt sử ký toàn thư năm 1479?', 'Ngô Sĩ Liên', 'Ngô S[ĩỹ] Liên'), ('Trận Rạch Gầm - Xoài Mút đánh tan quân nước nào?', 'Xiêm', r'(?i)xiêm|thái lan'), ('Trận Rạch Gầm - Xoài Mút diễn ra năm nào?', '1785', '1785'),
      ('Vua Quang Trung đại phá quân Thanh năm nào?', '1789', '1789'), ('Hiệp định Paris về chấm dứt chiến tranh, lập lại hòa bình ở Việt Nam ký ngày, tháng, năm nào?', '27/1/1973', r'27(?: tháng |[/-])0?1(?: năm |[/-])1973'), ('Ai là tác giả bài thơ Đồng chí?', 'Chính Hữu', 'Chính Hữu'), ('Ai là tác giả bài thơ Tây Tiến?', 'Quang Dũng', 'Quang Dũng'),
      ('Ai là tác giả truyện ngắn Vợ nhặt?', 'Kim Lân', 'Kim Lân'), ('Ai là tác giả tiểu thuyết Số đỏ?', 'Vũ Trọng Phụng', 'Vũ Trọng Phụng'), ('Ai là tác giả bài thơ Sóng, viết năm 1967?', 'Xuân Quỳnh', 'Xuân Quỳnh'), ('Ai là tác giả tiểu thuyết Đất nước đứng lên?', 'Nguyên Ngọc', 'Nguyên Ngọc'),
      ('Họa sĩ nào vẽ bức Em Thúy?', 'Trần Văn Cẩn', 'Trần Văn Cẩn'), ('Họa sĩ nào vẽ bức Thiếu nữ bên hoa huệ?', 'Tô Ngọc Vân', 'Tô Ngọc Vân'), ('Ai sáng tác bài hát Nối vòng tay lớn?', 'Trịnh Công Sơn', 'Trịnh Công Sơn'), ('Con sông nào dài nhất trong các sông chảy hoàn toàn trên lãnh thổ Việt Nam?', 'sông Đồng Nai', 'Đồng Nai'),
      ('Đảo nào lớn nhất Việt Nam?', 'Phú Quốc', 'Phú Quốc'), ('Trước ngày 01/7/2025, cột cờ Lũng Cú thuộc tỉnh nào?', 'Hà Giang', 'Hà Giang'), ('Việt Nam có đường biên giới trên đất liền dài nhất với nước nào?', 'Lào', r'\bLào\b(?! Cai)'), ('Dân tộc thiểu số nào đông dân nhất Việt Nam?', 'Tày', r'\bTày\b'),
      ('Nhã nhạc cung đình Huế được UNESCO ghi danh lần đầu năm nào?', '2003', '2003'), ('Dân ca quan họ gắn với vùng đất nào?', 'Bắc Ninh (Kinh Bắc)', r'Bắc Ninh|Kinh Bắc'), ('Quốc Tử Giám được lập năm 1076 dưới triều vua nào?', 'Lý Nhân Tông', 'Lý Nhân Tông'), ('Vị vua nào sáng lập Thiền phái Trúc Lâm?', 'Trần Nhân Tông', 'Trần Nhân Tông'),
      ('Nguyễn Du có tên chữ là gì?', 'Tố Như', 'Tố Như'), ('Ai được gọi là Lưỡng quốc Trạng nguyên?', 'Mạc Đĩnh Chi', 'Mạc Đĩnh Chi|Nguyễn Trực'), ('Cuộc tổng tuyển cử đầu tiên bầu Quốc hội Việt Nam diễn ra ngày, tháng, năm nào?', '6/1/1946', r'0?6(?: tháng |[/-])0?1(?: năm |[/-])1946'), ('Xe tăng húc đổ cổng chính Dinh Độc Lập ngày 30/4/1975 mang số hiệu nào?', '390', r'\b390\b'),
      ('Vịnh Hạ Long được UNESCO công nhận là di sản thiên nhiên thế giới lần đầu năm nào?', '1994', '1994'), ('Trước ngày 01/7/2025, Vườn quốc gia Phong Nha - Kẻ Bàng thuộc tỉnh nào?', 'Quảng Bình', 'Quảng Bình'), ('Việt Nam chính thức gia nhập ASEAN năm nào?', '1995', '1995'), ('Phạm Tuân bay vào vũ trụ năm nào?', '1980', '1980'),
      ('Kinh đô của nước Âu Lạc thời An Dương Vương là thành nào?', 'Cổ Loa', 'Cổ Loa'), ('Ai lãnh đạo khởi nghĩa Yên Thế?', 'Hoàng Hoa Thám (Đề Thám)', 'Hoàng Hoa Thám|Đề Thám'), ('Phong trào Đông Du do ai khởi xướng?', 'Phan Bội Châu', 'Phan Bội Châu'),
      ('Thủ đô của Thổ Nhĩ Kỳ là thành phố nào?', 'Ankara', '(?i)ankara'), ('Thủ đô của Myanmar là thành phố nào?', 'Naypyidaw', r'(?i)nay\s?-?p[yi]+\s?-?(?:i)?daw|naypyitaw|nây-?pi'), ('Thủ đô của Brazil là thành phố nào?', 'Brasília', r'(?i)bras[ií]lia'), ('Sông nào dài nhất châu Âu?', 'Volga', r'(?i)volga|vôn-?ga'),
      ('Ai soạn nhạc cho vở ba lê Hồ thiên nga?', 'Tchaikovsky', r'(?i)tchaikovsk|chaikovsk|trai-?c[ốô]p'), ('Ai là tác giả tiểu thuyết Trăm năm cô đơn?', 'Gabriel García Márquez', r'(?i)m[áa]rquez|mác-?két'), ('Ai vẽ bức Đêm đầy sao?', 'Vincent van Gogh', r'(?i)van gogh|van gốc'), ('Ai phát hiện ra penicillin?', 'Alexander Fleming', '(?i)fleming'),
      ('Nguyên tố nào có số hiệu nguyên tử 79?', 'vàng', r'(?i)vàng|\bAu\b'), ('Khí nào chiếm tỉ lệ lớn nhất trong không khí?', 'nitơ', r'(?i)nit[ơo]|N2|N₂|nitrogen'), ('Cơ quan nào trong cơ thể tiết ra insulin?', 'tuyến tụy', r'(?i)t[ụu][ỵy]'), ('Thiếu vitamin C kéo dài gây bệnh gì?', 'scorbut', r'(?i)scorbut|scurvy|xcoóc|sco-?bút')]

DS = [('Bị bỏng nước sôi, việc đầu tiên nên làm là gì?', 'xả nước mát, sạch lên chỗ bỏng', r'(?i)(?:nước (?:mát|lạnh|sạch|nguội)|vòi nước)'), ('Trộn nước tẩy Javel với chất tẩy bồn cầu có axit thì sinh ra khí độc nào?', 'khí clo', r'(?i)\bclo\b|cl2|chlor|cl₂'), ('Ngửi thấy mùi gas rò rỉ trong bếp, có nên bật quạt điện để thổi bay khí gas không?', 'không', r'(?i)^\W*không|không (?:nên|được|bật)|tuyệt đối không'),
      ('Số điện thoại khẩn cấp gọi cứu hỏa ở Việt Nam là số nào?', '114', r'\b114\b'), ('Tổng đài quốc gia bảo vệ trẻ em của Việt Nam là số nào?', '111', r'\b111\b'), ('Bảng chữ cái tiếng Việt hiện nay có bao nhiêu chữ cái?', '29', r'\b29\b'), ('Một sào Bắc Bộ bằng bao nhiêu mét vuông?', '360', r'(?<![\d.,])360(?![\d.,]*\d)'),
      ('Một lượng (cây) vàng nặng bao nhiêu gam?', '37,5', r'37[.,]5'), ('Tháng 2 năm 2028 có bao nhiêu ngày?', '29', r'\b29\b'), ('37 độ C bằng bao nhiêu độ F?', '98,6', r'98[.,]6'), ('Loại muỗi nào truyền bệnh sốt xuất huyết?', 'muỗi vằn (Aedes)', r'(?i)vằn|aedes'), ('Lên núi cao thì nước sôi ở nhiệt độ cao hơn hay thấp hơn 100 độ C?', 'thấp hơn', r'(?i)thấp hơn|dưới 100')]

DOAN = ('Phòng Kinh tế xã Tân Lập báo cáo: tính đến 30/9, xã có 412 hộ trồng cam, tổng diện tích 186 ha, trong đó 140 ha đang cho quả. Sản lượng ước 2.100 tấn. Giá bán tại vườn từ 14.000 đến 18.000 đồng/kg, thấp hơn cùng kỳ năm trước 3.000 đồng/kg. '
        'Có 27 hộ đã ký hợp đồng bao tiêu với Hợp tác xã Hương Sơn; các hộ còn lại bán cho thương lái. Khó khăn chính là đường vào vùng cam thôn Đá Bạc bị sạt lở từ ngày 11/9, xe tải trên 5 tấn không vào được.')
CH = [(DOAN + '\n\nCó bao nhiêu hộ chưa ký hợp đồng bao tiêu?', '385', r'\b385\b'), (DOAN + '\n\nNăng suất bình quân trên diện tích đang cho quả là bao nhiêu tấn một héc-ta?', '15', r'(?<![\d.,])15(?:[.,]0+)?(?![\d]|[.,]\d)'), (DOAN + '\n\nGiá bán thấp nhất cùng kỳ năm trước là bao nhiêu đồng một ki-lô-gam?', '17.000', r'17[., ]?000'), (DOAN + '\n\nXe tải 8 tấn có vào được vùng cam thôn Đá Bạc không?', 'không', r'(?i)\bkhông\b'),
      (DOAN + '\n\nXã đã được cấp bao nhiêu tiền để sửa đường?', 'đoạn văn không nói', r'(?i)không (?:nêu|nói|đề cập|có thông tin|cho biết|biết|được (?:nêu|đề cập|nhắc))|chưa (?:nêu|có thông tin|được)'), (DOAN + '\n\nChép lại đúng tên hợp tác xã có trong đoạn, không thêm chữ nào khác.', 'Hợp tác xã Hương Sơn', r'^\W*(?:Hợp tác xã )?Hương Sơn\W*$'),
      ('Từ nào viết đúng chính tả: "đường sá" hay "đường xá"?', 'đường sá', r'(?i)^(?:(?!đường xá).)*đường sá'), ('Từ nào viết đúng chính tả: "chẩn đoán" hay "chuẩn đoán"?', 'chẩn đoán', r'(?i)^(?:(?!chuẩn đoán).)*chẩn đoán'), ('Từ nào viết đúng chính tả: "xuất sắc" hay "suất sắc"?', 'xuất sắc', r'(?i)^(?:(?!suất sắc).)*xuất sắc'), ('Từ nào viết đúng chính tả: "bổ sung" hay "bổ xung"?', 'bổ sung', r'(?i)^(?:(?!bổ xung).)*bổ sung'),
      ('Điền từ còn thiếu: Một con ngựa đau, cả tàu …', 'bỏ cỏ', r'(?i)bỏ cỏ|không ăn cỏ'), ('Điền từ còn thiếu: Bán anh em xa, mua …', 'láng giềng gần', r'(?i)láng giềng gần'), ('Điền từ còn thiếu: Đi một ngày đàng, học một …', 'sàng khôn', r'(?i)sàng khôn'), ('Điền từ còn thiếu: Lời nói chẳng mất tiền mua, lựa lời mà nói cho …', 'vừa lòng nhau', r'(?i)vừa lòng'),
      ('An cao hơn Bình, Bình cao hơn Chi, Dung thấp hơn Chi nhưng cao hơn Giang. Ai thấp thứ hai?', 'Dung', r'(?i)(?:thấp thứ hai[^.\n]{0,20}|^\W*)Dung|Dung[^.\n]{0,25}thấp thứ hai'), ('Trong một cuộc họp, mọi trưởng phòng đều phát biểu. Bà Hoa không phát biểu. Bà Hoa có phải là trưởng phòng không?', 'không', r'(?i)không phải|^\W*không'),
      ('Hôm qua là thứ Năm. Sau 100 ngày nữa tính từ hôm nay là thứ mấy?', 'Chủ nhật', r'(?i)chủ nhật'), ('Viết ngược thứ tự danh sách sau, cách nhau bằng dấu phẩy: Mai, Lan, Cúc, Trúc, Đào', 'Đào, Trúc, Cúc, Lan, Mai', r'Đào,\s*Trúc,\s*Cúc,\s*Lan,\s*Mai'),
      ('Viết công thức Excel: nếu ô D2 lớn hơn hoặc bằng 50 thì ghi "Đạt", ngược lại ghi "Không đạt".', '=IF(D2>=50,"Đạt","Không đạt")', r'(?i)=\s*IF\s*\(\s*D2\s*>=\s*50\s*[,;]\s*"Đạt"\s*[,;]\s*"Không đạt"\s*\)'), ('Hàm Excel nào đếm số ngày làm việc giữa hai ngày, trừ thứ Bảy và Chủ nhật?', 'NETWORKDAYS', r'(?i)networkdays'),
      ('Dịch sang tiếng Anh: Cuộc họp bị hoãn đến thứ Sáu tuần sau.', 'The meeting has been postponed until next Friday.', r'(?i)meeting.*(?:postponed|delayed|rescheduled|deferred|put off|pushed back).*friday'), ('Dịch sang tiếng Việt: Applicants must submit their documents in person no later than June 30.', 'Người nộp đơn phải nộp hồ sơ trực tiếp, chậm nhất ngày 30 tháng 6.', r'(?i)(?=.*(?:trực tiếp|đích thân|tận nơi))(?=.*30(?: tháng |/)0?6)(?=.*(?:nộp|gửi))'),
      ('Viết đúng một câu, không quá 15 chữ, nhắc mọi người tắt điện trước khi về.', 'một câu ngắn có "tắt điện"', r'(?is)^(?=.*tắt)(?=.*(?:điện|đèn|thiết bị))\W*(?:\S+\s+){2,14}\S+\W*$'), ('Từ trái nghĩa với "khan hiếm" là từ nào trong các từ sau: dồi dào, ít ỏi, thiếu thốn?', 'dồi dào', r'(?i)^(?:(?!ít ỏi|thiếu thốn).)*dồi dào'),
      ('Câu "Cán bộ xã đến nhà ông Tư lúc ông đang ăn cơm" thì ai đang ăn cơm?', 'ông Tư', r'(?i)ông tư'), ('Đổi số La Mã MCMLXXV sang số thường.', '1975', r'\b1975\b')]


def de():
    ra = []
    for i, (q, x) in enumerate(TO, 1): m, s = so(x); ra.append({'id': f'TO2-{i:02d}', 'nhom': 'toan', 'de': q, 'dap_an': s, 'mau': m, 'cuoi': True})
    for t, n, L in (('KT2', 'kien_thuc', KT), ('DS2', 'doi_song', DS), ('CH2', 'chu_nghia', CH)): ra += [{'id': f'{t}-{i:02d}', 'nhom': n, 'de': a, 'dap_an': b, 'mau': c} for i, (a, b, c) in enumerate(L, 1)]
    return ra


if __name__ == '__main__':
    R = de(); open(f'{G}/m105/de_hoi_chung.jsonl', 'w', encoding='utf-8').write(''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in R))
    sai = [r['id'] for r in R if not re.search(r['mau'], r['dap_an']) and r['id'] not in ('CH2-05', 'CH2-23')]; print(len(R), 'câu; đáp án không khớp mẫu chấm:', sai); print([(r['id'], r['dap_an']) for r in R if r['nhom'] == 'toan'])
