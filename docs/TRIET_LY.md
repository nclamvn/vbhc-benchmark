# Triết lý của dự án

Đọc tệp này trước khi đổi dữ liệu, mô hình, bộ lọc hoặc ngưỡng đo. Đầu mối (Nguyễn Cảnh Lâm) đặt mục tiêu ngày 23/12/2026; các quyết định chi tiết ở `DECISIONS.md` (QĐ-67).

## Mục tiêu

Một trợ lý chạy được trong nội bộ cơ quan, phục vụ trước hết hệ thống pháp luật và tiếng Việt: soạn, rà soát văn bản hành chính, trả lời về pháp luật và thủ tục hành chính. Câu hỏi thông thường khác vẫn trả lời được, dựa trên năng lực sẵn có của mô hình nền.

## Hai mục tiêu song song (đầu mối đặt ngày 24/12/2026, QĐ-73)

1. **Có mô hình tốt nhất có thể để dùng.** Tiếp tục huấn luyện bản 14 tỷ tham số tới mức tốt nhất; bản nào qua cổng thì vào sản phẩm, không phân biệt cỡ.
2. **Chứng minh mô hình nhiều tham số vẫn huấn luyện được trên máy hạn chế,** từng bước, theo phương pháp khoa học, tới kết quả cuối ổn định. Phương pháp và kết quả từng bậc: `docs/phuong_phap_moe_32gb.md`.

Hai mục tiêu dùng chung dữ liệu, đề kiểm và ngưỡng, để kết quả của nhánh này kiểm được nhánh kia.

## Nguyên tắc nền

1. **Văn bản Việt Nam đang có hiệu lực là nguồn sự thật về quy định.** Nguồn này nằm trong kho có phiên bản: số hiệu, ngày hiệu lực, ngày hết hiệu lực, quan hệ sửa đổi và thay thế, đường dẫn nguồn chính thức, ngày lấy, mã băm.
2. **Văn bản đã trả lời thì phải trả lời theo văn bản và dẫn căn cứ, không có ngoại lệ theo chủ đề.** Câu trả lời về chủ quyền Hoàng Sa, Trường Sa là hệ quả của văn bản Việt Nam đã ban hành, không phải một khẳng định dạy riêng. Viết theo dạng "theo văn bản…"; khi được hỏi, nêu đúng thực tế là có bên khác yêu sách.
3. **Mô hình giữ kỹ năng, kho giữ nội dung.** Không quy định nào chỉ nằm trong trọng số.
4. **Không đủ căn cứ thì nói rõ là thiếu gì.** Không bịa, không né, không nói "ngoài phạm vi" với nội dung đã có trong kho. Dữ kiện của vụ việc do cán bộ cung cấp; thiếu thì để trống (luật 13).
5. **Dữ liệu mật và dữ liệu nội bộ không đưa vào huấn luyện.** Nội dung đã vào trọng số thì không phân quyền và không thu hồi được. Dữ liệu này chỉ được tra cứu tại chỗ, theo quyền của người dùng.
6. **Tinh chỉnh không được làm hỏng năng lực chung.** Mỗi bản mới phải đo cả câu hỏi thông thường, so với chính mô hình nền của nó.
7. **Đo trên sản phẩm hoàn chỉnh,** gồm cả bộ lọc và phần tra cứu, không chỉ trên mô hình. Ngưỡng ghi trước khi đo.

## Mức đầu tư theo loại việc

| Loại việc | Cách làm |
|---|---|
| Hỏi đáp chung, viết, tóm tắt | Dùng năng lực mô hình nền; chỉ kiểm để không bị giảm |
| Văn phong, thể thức, cách dẫn căn cứ, cách nói "chưa đủ căn cứ" | Tinh chỉnh |
| Nội dung luật, thủ tục hành chính | Kho tra cứu; mô hình chỉ học cách dùng kho |
| Tài liệu nội bộ của cơ quan | Tra cứu tại chỗ theo quyền; không huấn luyện |
