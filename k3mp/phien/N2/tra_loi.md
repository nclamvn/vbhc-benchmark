# Trả lời cuối đợt · N2 (mô phỏng, AI đóng vai chuyên viên Vụ Tổng hợp, VPCP)

Sáu việc, cả sáu đều là thông báo kết luận. Ba việc tôi thử cả Soạn nháp và Từ văn bản cũ. Hai việc sau tôi chỉ dùng văn bản cũ vì đã hết tin Soạn nháp. Việc cuối tôi thử Soạn nháp lại một lần cho công bằng.

## Sáu câu hỏi

**1. Trước đây soạn một thông báo kết luận từ đầu mất bao lâu?**
Có ghi chép và có thông báo cũ cùng chủ đề làm khung thì 30–60 phút một bản, tùy độ dài. Lâu nhất là ngồi chuyển ý trong ghi chép sang văn phong "kết luận" và chia việc theo từng bộ. Thể thức thì tôi thuộc, tốn ít thời gian.

**2. Với bản nháp của máy, từ lúc bấm đến lúc có bản dùng được mất bao lâu?**
Với Soạn nháp: chưa lần nào ra bản dùng được. Bốn lần thì cả bốn sai ngày họp (máy lấy ngày gần ngày ký hoặc tự bịa ra), bịa thành phần dự họp, nội dung chung chung hoặc lặp lại. Có lần bỏ trống tên Phó Thủ tướng dù trích yếu đã ghi tên. Đọc mất 1–2 phút là bỏ. Với Từ văn bản cũ: 25–55 phút, gần bằng cách tôi vẫn làm vì phần thân bài tôi vẫn phải viết lại hết. Có lợi được khoảng 5 phút mỗi bản, nhờ máy thay số, trích yếu và chỉ ra ngày cũ còn sót trong thân bài.

**3. Loại nào bản nháp giúp nhiều nhất, loại nào không giúp?**
Tôi chỉ làm thông báo kết luận. Soạn nháp không giúp gì cho loại này: kết luận phải bám ghi chép cuộc họp, mà máy không có ghi chép. Từ văn bản cũ giúp ít, và chỉ khi bản cũ cùng chủ đề, cùng người chủ trì (việc 0112 và 0141). Khi bản cũ khác chủ đề (0137) thì không dùng được.

**4. Có lần nào máy báo sạch mà tôi thấy sai không? Sai gì?**
Có, và đây là điều tôi lo nhất.
- Soạn nháp việc 0143, 0137, 0120 đều hiện **"Máy không thấy lỗi"**, 0 cờ. Trong khi đó: ngày họp sai cả ba bản; 0143 bịa thành phần dự họp (Phó Thủ tướng Trần Hồng Hà, Lê Thành Long, "Bộ trưởng [Họ và tên] thông vận tải Nguyễn Văn Thể") và có 12 mục giống hệt nhau; 0137 ghi mục tiêu 10.000 MW (ghi chép là 6.000 MW), bịa ra "Tổng công ty Điện gió Việt Nam (Vinacogi)" và để trống tên Phó Thủ tướng.
- Từ văn bản cũ việc 0112 chỉ báo "1 chỗ cần soát", nhưng câu "Ngày 18 tháng 5Š năm 2021" (ngày họp cũ) vẫn nằm trong thân bài mà không có cờ.
- Từ văn bản cũ việc 0120: dòng ngày ban hành vẫn là "ngày 15 tháng 8 năm 202Ï" của bản cũ, không có cờ. Việc 0137 không thay được cả số lẫn ngày ("129%B-VPCP", "l6"), chỉ có một cờ chung chung "kiểm tay phần đầu".
- Không lần nào máy bắt được chỗ tên người chủ trì trong bản cũ khác với trích yếu mới.

**5. Thiếu thứ gì thì tôi sẽ không dùng tiếp?**
- Thiếu ô dán ghi chép cuộc họp để máy viết theo đó.
- Máy vẫn báo "không thấy lỗi" khi chính nó sai ngày họp, sai người dự.
- Tải .docx vẫn ra thân bài in đậm, căn giữa như hiện nay.
Còn một trong ba thứ đó là tôi quay về Word và thông báo cũ.

**6. Nếu được thêm một ô để gõ trước khi máy viết, tôi muốn gõ gì?**
Dán nguyên ghi chép cuộc họp: ngày giờ họp, người chủ trì, thành phần, ý kiến kết luận theo từng bộ, các mốc hạn. Kèm hai trường riêng là "ngày họp" và "người chủ trì" để máy khỏi đoán. Tốt nhất là cho dán cùng lúc ghi chép và thông báo cũ: máy lấy khung từ bản cũ, lấy nội dung từ ghi chép.

## Vấn đề cụ thể với giao diện và chức năng

1. **Tải .docx: thân bài in đậm, căn giữa.** Gặp ở M12-0137_cuoi-1.png và M12-0120_cuoi-1.png. Từ dòng "THÔNG BÁO" đến câu "Văn phòng Chính phủ thông báo…" đều in đậm và căn giữa như trích yếu. Tôi thử tải luôn bản Soạn nháp của chính máy thì cũng bị y như vậy, nên lỗi nằm ở công cụ chứ không phải ở bản tôi sửa. Khó chịu vì hứa "tệp Word đúng thể thức" mà mở ra phải sửa thể thức cả trang. Muốn: chỉ tên loại và trích yếu đậm, căn giữa; thân bài căn đều hai bên, không đậm, thụt đầu dòng.
2. **"Máy không thấy lỗi" trong khi bản nháp sai sự việc.** Gặp ở M12-0143_soan.png, M12-0137_soan, M12-0120_soan. Dòng chữ to, nhìn rất yên tâm, nhưng máy chỉ kiểm thể thức và viện dẫn. Muốn: bỏ chữ "không thấy lỗi", thay bằng "máy chỉ kiểm thể thức, chưa kiểm sự việc". Thêm cờ khi ngày họp trong bài trùng hoặc sát ngày ký, khi có ô "[Họ và tên]", khi tên người trong bài không có trong trích yếu.
3. **Soạn nháp lấy sai ngày họp và để trống tên người đã có trong trích yếu.** Gặp ở M12-0137_soan.txt ("Phó Thủ tướng Chính phủ [Họ và tên]" trong khi trích yếu ghi Bùi Thanh Sơn). Muốn: có trường riêng cho ngày họp, người chủ trì, và tên đã có trong trích yếu thì phải dùng.
4. **Từ văn bản cũ không dọn rác OCR, không thay được số và ngày khi bản chụp vỡ chữ.** Gặp ở M12-0143_cu.png ("Cơ quan: VẤN PHÒNG CHÍNH PHỦ", "ˆ", "`"), M12-0120_cu.png ("Phinnpnutrn tư", "CÔNG THÔNG. = ĐIỆN TỪ CHÍNH PHÙ"), M12-0137_cu ("129%B-VPCP"). Cờ "Phần đầu: kiểm tay" quá chung chung. Muốn: máy dựng lại phần đầu theo mẫu từ năm trường tôi đã gõ, bỏ phần đầu của bản cũ; xóa các dòng rác dấu đóng "đến" của cổng thông tin.
5. **Cờ ngày cũ bỏ sót chữ bị OCR méo.** Gặp ở 0112 ("18 tháng 5Š") và 0120 (dòng ngày ban hành "202Ï"). Muốn: bắt cả ngày tháng viết méo, và ngày ban hành chưa thay được thì phải là cờ đỏ.
6. **Không cờ được chữ "lần thứ hai" và tên người chủ trì cũ.** Gặp ở 0143 (thân bài vẫn ghi "Phiên họp lần thứ hai") và 0137 (Trần Hồng Hà của bản cũ trong khi trích yếu là Bùi Thanh Sơn). Muốn: so tên người và số thứ tự phiên họp trong thân bài với trích yếu mới.
7. **Một viện dẫn hiện ở cả hai danh sách.** Gặp ở M12-0141_cu và M12-0120_cu.png: 876/QĐ-TTg và 86/NQ-CP vừa nằm ở "đã đối chiếu đúng" vừa nằm ở "máy không kiểm được" (×2, ×3). Không biết tin bên nào. Muốn: mỗi lần xuất hiện ghi rõ ở dòng nào và vì sao không kiểm được.
8. **Cờ năm cũ báo thừa.** Gặp ở M12-0143_cu: cờ "năm 2024" chỉ vào văn bản 9600/VPCP-CN ngày 26/12/2024, là viện dẫn đúng. Muốn: năm nằm trong một viện dẫn đã nhận ra thì đừng gắn cờ.
9. **Bản nháp Soạn bị cụt.** Gặp ở M12-0115_soan.png: hết sau mục 3, không có câu kết, không có nơi nhận. Máy lại báo ba cờ thể thức như thể lỗi nằm ở người soạn. Muốn: báo thẳng "bản nháp chưa viết xong".
10. **Khung Từ văn bản cũ hiện chữ thô, khung Soạn nháp hiện phần đầu đã dàn trang.** So M12-0143_soan.png với M12-0143_cu.png. Hai ô cùng một công cụ mà nhìn khác nhau, bên cũ khó soát dòng số và ngày. Muốn: cả hai ô đều dựng phần đầu theo mẫu.

## Có dùng tiếp không

Tôi sẽ dùng tiếp ô Từ văn bản cũ, nhưng chỉ để thay số và dò ngày cũ. Soạn nháp thì tôi chỉ dùng lại khi có ô dán ghi chép cuộc họp, khi máy thôi báo "không thấy lỗi" lúc sai ngày, sai người, và khi .docx ra đúng thể thức không phải sửa.
