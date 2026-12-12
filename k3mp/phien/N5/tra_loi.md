# Trả lời cuối đợt · N5 (mô phỏng (AI))

Em là viên chức mới ở Văn phòng, làm được 8 tháng, kiêm văn thư. Em dùng thử cho 6 việc: 2 công văn, 2 thông báo, 2 công điện.

## Sáu câu hỏi

**1. Trước đây soạn một văn bản loại này từ đầu mất bao lâu?**
Công văn ngắn một ý thì khoảng 30–40 phút, vì em hay phải mở văn bản cũ ra xem thể thức và lục lại tên cơ quan cho đúng. Thông báo kết luận hay công điện dài thì 45–60 phút cho bản đầu, chưa tính lúc bị anh chị trả về sửa.

**2. Với bản nháp của máy, từ lúc bấm đến lúc có bản dùng được mất bao lâu?**
Máy chạy nhanh, nhưng bản dùng được thì vẫn mất 25 phút (công văn ngắn M12-0026) đến 50–60 phút (M12-0061, M12-0127, M12-0081). Có 4/6 việc em phải bỏ bản soạn của máy, lấy văn bản cũ làm khung rồi viết lại gần hết thân bài. Tổng cộng em ước tiết kiệm được khoảng 45 phút trên 6 việc, chủ yếu là ở công văn ngắn và thông báo kết luận.

**3. Loại nào bản nháp giúp nhiều nhất, loại nào không giúp?**
- Giúp nhiều nhất: công văn ngắn một ý (M12-0026). Khung, trích yếu, câu "có ý kiến như sau", nơi nhận gần đúng.
- Thông báo kết luận: phần đầu, tiêu đề "THÔNG BÁO / Kết luận của…" đúng mẫu, còn nội dung thì máy bịa (ngày họp sai, thành phần dự họp sai, danh sách tỉnh sai hẳn ở M12-0127).
- Không giúp: công điện và công văn năm 2025–2026 (M12-0061, M12-0081, M12-0087). Bản soạn bị cắt giữa chừng, không có nơi nhận và chữ ký, nội dung lạc đề (M12-0087 không hề nói đến tặng quà, M12-0061 viết về Bộ NN&MT). Với mấy việc này em dùng ô **Từ văn bản cũ**, ô đó thay số, ngày, trích yếu khá ổn khi văn bản cũ sạch.

**4. Có lần nào máy báo sạch mà anh chị thấy sai không? Sai gì?**
Có, 3 lần máy báo "Máy không thấy lỗi" (0 cờ):
- M12-0026: còn nguyên "[Họ và tên]" ở chỗ Phó Thủ tướng và chữ ký, "Tờ trình số …/TTr-BTNMT ngày … tháng … năm …" (thực ra là Công văn 7339), nơi nhận có "Các Bộ: KHĐT, TC" không liên quan.
- M12-0111: ngày họp sai (máy ghi 30/11, đúng là 12/11/2020), thành phần dự họp bịa, có "Thông báo số …/TB-VPCP" để trống, mục 1 nói "đoàn kết toàn dân tộc" chẳng liên quan.
- M12-0127: danh sách 21 tỉnh sai (đúng là 12 tỉnh), ngày họp sai (24/10 thay vì 13/10), một loạt "Nghị quyết số …/2017/NQ-CP…" để trống.
Ngoài ra máy đánh dấu xanh "viện dẫn đã đối chiếu đúng" cho 17/2026/NQ-CP ở M12-0061 trong khi cả đoạn đó sai việc, và cho 1/NQ-CP (năm 2023) ở M12-0081 trong khi đó là nghị quyết của năm cũ. Nhìn dấu xanh em suýt tin.
Em cũng tự nhận: ở M12-0111 em giữ nguyên khối chữ ký máy đưa "KT. BỘ TRƯỞNG, CHỦ NHIỆM / PHÓ CHỦ NHIỆM", chỉ thay tên là Mai Tiến Dũng. Máy không cờ, em cũng không chắc, cần anh chị xem lại.

**5. Thiếu thứ gì thì sẽ không dùng tiếp?**
- Máy phải cờ những chỗ còn "[Họ và tên]", "…" và địa danh bị thay bằng "[Họ và tên]" (M12-0081, M12-0087: "[Họ và tên], ngày …"). Không được hiện "Máy không thấy lỗi" khi còn chỗ trống.
- Bản soạn không được bị cắt cụt. Bản nào chưa xong thì phải báo rõ là chưa xong.
- Tệp .docx của thông báo và công điện phải đúng thể thức. Hiện giờ cả thân bài bị căn giữa và in đậm. Nếu phải sửa lại trong Word thì em thà tự gõ.

**6. Được thêm một ô gõ trước khi máy viết thì muốn gõ gì?**
Em muốn dán thẳng phần "thông tin đang có" và bút phê của lãnh đạo vào: văn bản đến (số, ngày), ai ký, gửi ai, các ý chỉ đạo gạch đầu dòng, các mốc hạn. Máy chỉ cần viết lại cho đúng văn phong và thể thức, không tự nghĩ thêm nội dung. Nếu thêm được ô "người ký / chức vụ" để máy tự đặt đúng KT. hay không KT. thì càng tốt.

## Vấn đề cụ thể với giao diện và chức năng

1. **"Máy không thấy lỗi" trong khi bản nháp còn chỗ trống và sai sự việc.**
   Thấy ở M12-0026_soan.png, M12-0111_soan (.co.txt), M12-0127_soan (.co.txt). Chữ "Máy không thấy lỗi" to, đặt ngay đầu cột trái. Người mới như em đọc xong là yên tâm, dòng nhỏ "vẫn cần người đọc lại" thì không ai để ý. Em muốn: còn "[…]" hay "…" thì phải có cờ đếm số chỗ trống, và tiêu đề đổi thành kiểu "Máy chỉ kiểm thể thức, chưa kiểm nội dung".

2. **Tệp .docx của Thông báo và Công điện hỏng định dạng.**
   Thấy ở M12-0111_cuoi-1.png và M12-0081_cuoi-1.png: từ tiêu đề trở xuống cả bài căn giữa, in đậm, không thụt đầu dòng, không cách đoạn; ở trang 1 không thấy nơi nhận đâu. Công văn thì ổn (M12-0026_cuoi-1.png). Em mà nộp tệp này lên là bị trả ngay. Muốn: thân bài căn đều hai bên, thụt dòng như công văn.

3. **Bản soạn bị cắt giữa chừng, không có nơi nhận và chữ ký.**
   Thấy ở M12-0061_soan.png, M12-0081_soan, M12-0087_soan. Máy chỉ báo 3 cờ thể thức (thiếu Nơi nhận, thiếu Lưu: VT, thiếu "./."), mà không nói thẳng là bản nháp chưa viết xong. Câu "CHƯA XÁC MINH: không tìm thấy trong Phụ lục I; có thể chỉ là mẫu trình bày" em đọc không hiểu. Muốn: báo "Bản nháp bị dừng giữa chừng, bấm viết tiếp".

4. **Dấu xanh "Viện dẫn đã đối chiếu đúng" dễ hiểu nhầm.**
   Thấy ở M12-0061_soan.png (17/2026/NQ-CP), M12-0081_cu.png (1/NQ-CP), M12-0127_cu (71/TB-VPCP). Máy chỉ kiểm là có văn bản số đó, không kiểm nó có hợp với việc này không, nhưng chấm xanh trông như "đúng rồi". Muốn: ghi rõ "có tồn tại", và cảnh báo nếu văn bản đó cũ hơn nhiều so với ngày ký.

5. **Ô Từ văn bản cũ không xử lý được văn bản cũ có rác OCR.**
   Thấy ở M12-0061_cu.png và M12-0087_cu: dòng "IV ĐẾY 7 Cơ quan…", "GỠNG THÔNG TIN BIỆN TỦ", số "4@†" vẫn còn nguyên, máy báo "không nhận ra phần đầu" rồi bỏ đó cho em tự sửa. Còn coi "42/CĐ-TTG" (số văn bản cũ bị lỗi chữ) là một viện dẫn cần tự tra. Muốn: có nút xoá dòng rác và dựng lại phần đầu từ năm trường đã điền.

6. **Cờ "ngày cũ" lúc thừa lúc thiếu.**
   M12-0061_cu cờ "ngày 2 tháng 4 năm 2026", là ngày đúng phải giữ. M12-0127_cu chỉ cờ 15/4/2022, bỏ qua 16/4, 19/4, 14/3/2022 trong thân bài. M12-0081_cu chỉ cờ "năm 2023" mà bỏ qua "28 tháng 5 năm 2023", "Bộ Kế hoạch và Đầu tư", "Tổng cục Thuế". Muốn: liệt kê hết các ngày trong thân bài, đánh dấu ngày nào cũ hơn văn bản cũ.

7. **Ở chế độ Từ văn bản cũ, tiêu đề trang vẫn ghi "Soạn nháp" và menu trái vẫn sáng "Soạn nháp".**
   Thấy ở M12-0061_cu.png, M12-0081_cu.png. Em không biết mình đang ở ô nào, chỉ nhìn được dòng nhỏ "Từ văn bản cũ · …" ở ô đầu vào.

8. **Chỗ địa danh bị thay bằng "[Họ và tên]".**
   M12-0081_soan, M12-0087_soan có "Số: …/CĐ-TTg [Họ và tên], ngày …". Lỗi này mà lọt qua thì rất xấu, và máy không cờ.

9. **Máy tự thêm nội dung và tên cơ quan không có trong đầu vào** (Bộ Nội vụ, Luật Văn hóa ở M12-0087; Luật số 69/2014/QH13 ở M12-0081; mục "BTNMT chịu trách nhiệm toàn diện" ở M12-0026), mà không có cờ "viện dẫn máy không kiểm được". Em bị trả bản vì sai tên cơ quan nhiều lần rồi, nên rất sợ chỗ này.

## Có dùng tiếp không

Em sẽ dùng tiếp ô **Từ văn bản cũ** và soạn nháp cho công văn ngắn, với điều kiện máy thôi báo "không thấy lỗi" khi còn chỗ trống hoặc sai sự việc, và tệp .docx của thông báo, công điện ra đúng thể thức. Chưa sửa được hai điều đó thì em không dám dùng cho công điện và thông báo.
