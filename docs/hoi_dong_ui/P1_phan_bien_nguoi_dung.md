# P1 · Phản biện từ người dùng hằng ngày — Đặc tả UI v1

**Vai diễn:** chuyên viên tổng hợp kiêm văn thư, 12 năm ở Văn phòng UBND, máy Windows dùng chung. Mọi nhận xét dưới đây là **ý kiến của vai**, không phải số đo người dùng thật. Chỗ nào dựa vào mã hoặc ảnh thì ghi nguồn.

## 1. Ba kịch bản đi theo đặc tả

### KB1 · Sáng thứ Hai, 5 bút phê

1. Trong 5 việc thường có báo cáo, kế hoạch, tờ trình. Theo G28, máy từ chối rồi gợi ý "loại này hãy dùng Từ văn bản cũ". **Gợi ý này sai.** `van_ban_cu.chuyen` gọi `kiem_dau_vao` nên cũng từ chối đúng 4 loại đó (`loi.py:76`). Ngõ cụt thứ hai, trái N3.
2. Ô Số, ký hiệu bắt buộc. Tôi chưa có số, vì văn thư cấp sau khi ký. Tôi sẽ gõ đại "01/UBND", và số giả đó đi vào bản trình. §10 hoãn việc này; tôi không đồng ý.
3. Ô ngày hiện `mm/dd/yyyy` (ảnh `1440_o_soan.png`). Đặc tả chỉ quy định dd/mm/yyyy cho tab Trích (G30).
4. Mỗi bút phê tôi lại phải gõ lại tên cơ quan ban hành.
5. Đặc tả không có chỗ nào cho **nhiều việc cùng lúc**. Máy viết việc 1 thì tôi muốn chuẩn bị việc 2. Đóng tab thì bản đang sửa có mất không? Đặc tả không nói.

### KB2 · Công điện gấp, 20 phút

1. Biểu mẫu **không có ô độ khẩn** (HỎA TỐC / THƯỢNG KHẨN / KHẨN). A3 luật 20 đã khuyên cho chọn qua giao diện, nhưng G10 và G23 bỏ sót. Kết quả là lại phải sửa trong Word, đúng điều làm người dùng bỏ công cụ (A2 I5).
2. Không có ô "… điện:" (gửi ai) và không có ô người ký. Với công điện, danh sách nhận là phần lõi. Để máy bịa rồi điền sau (G19) là chậm nhất.
3. Chờ 30–90 giây (G6) là chấp nhận được. Nhưng khi viết xong, cột Soát có 7 phần: phạm vi kiểm, bộ đếm, lưu ý chung, 3 tầng chỗ cần soát, điền chỗ trống, viện dẫn, căn cứ. Lúc gấp tôi chỉ đọc phần **Phải sửa** và **Điền chỗ trống**.
4. Tải .docx khi còn mục Phải sửa chưa xử lý: đặc tả không nhắc gì cả.
5. Nút In có ghi chú "tắt Đầu trang và chân trang trong hộp in". Người không rành sẽ không làm theo, và bản in sẽ có đường dẫn ở lề.

### KB3 · Thông báo kết luận họp, làm lại từ bản quét

1. Văn bản cũ là PDF ảnh. Ô chỉ nhận chữ dán, còn OCR thì để P2 (§10). G4 không nói, nên người dùng mất công mới hiểu là không dán được.
2. Giả sử đã có chữ (tự OCR), ảnh `1440_cu_ket_qua.png` cho thấy rác vẫn nằm trong khối Kính gửi ("ĐẾN Tin: E2…", "L .—— ———T"). Thế mà G29 báo "đã dọn n dòng rác". Câu đó làm tôi yên tâm sai, vì máy chỉ dọn ở phần đầu.
3. Biểu mẫu Từ văn bản cũ **không có ô Cơ quan ban hành và ô ghi chép/kết luận mới** (ảnh `1440_o_cu.png`). Với thông báo kết luận, **toàn bộ thân bài là nội dung mới**. Máy chỉ thay số, ngày, trích yếu, nên lớp nguồn chữ G14 sẽ tô kín cả trang "còn của văn bản cũ". Thứ tôi cần là giữ khung (phần đầu, Nơi nhận, khối ký) và có thân trống để dán ghi chép mới.
4. Viết lại cả thân bài trên tờ A4, mỗi đoạn là một khối `contenteditable` (G12), thì sợ nhất mấy chuyện sau: dán 5 đoạn vào một khối thì sao, Enter có tách đoạn không, rời khối thì máy "dựng lại" có làm chữ nhảy hay đổi vai không. Đặc tả ghi ⌘Z; máy văn phòng là Ctrl+Z.

## 2. Ý kiến từng mục

| Mục | Ý kiến | Đề xuất cụ thể |
|---|---|---|
| G1 thứ tự tab | **Sửa** | Mặc định "Từ văn bản cũ" là đúng thói quen. Nhưng phải nói rõ ngay ở đó: "Chưa nhận bản quét (PDF ảnh); mở bằng Word rồi chép chữ". Đổi tên tab: **Sửa từ văn bản cũ · Máy soạn bản nháp · Lấy thông tin vào sổ**. **Nhật ký** bỏ khỏi thanh tab, vì người dùng không cần nó hằng ngày; chuyển vào bảng "Lưu gì, ở đâu". Nút sáng/tối chuyển vào bảng `?`. |
| G1 đèn | Sửa | Ghi "● Chạy trong máy · không gửi ra ngoài". Bỏ "Nhật ký tắt" khỏi đèn. |
| G2 | Sửa | Ghi: "**BẢN CHẠY THỬ** · chữ là mẫu có sẵn, không phải máy viết cho việc này · không dùng để trình ký". |
| G3 | Sửa | Ở đường văn bản cũ, thêm nút tất định **"Làm trống phần thân, giữ khung"** (hoàn tác được). Biểu mẫu thêm ô Cơ quan ban hành. |
| G4 | Sửa | Ô Số cho phép **để trống**. Tờ hiện "Số: …/TB-UBND". Nếu phép đo cần chuỗi số thì trang tự gửi một số tạm và không bao giờ in số tạm ra. Mọi ô ngày dùng dd/mm/yyyy, mặc định là hôm nay. Ô cơ quan nhớ giá trị lần trước. Câu giới hạn đổi thành: "Máy không biết nội dung việc đúng hay sai; người soạn chịu trách nhiệm". |
| G4/G10 công điện | **Thêm** | Ô chọn độ khẩn, áp cho mọi loại, dựng thành khung ở cột trái theo A3 1.2/10b. |
| G5, G6 | Đồng ý | Thêm: khi máy điền căn cứ làm chữ đổi sau lúc viết xong (A4 §3.2), báo "Máy đã điền n căn cứ". |
| G12 sửa trên tờ | **Sửa** | Đồng ý dùng tờ A4 để xem và sửa nhỏ. Đặc tả phải ghi rõ ba điều: dán nhiều đoạn thì tách thành nhiều khối, không mất chữ; Enter thì tách đoạn; dựng lại không đổi vai khối đang sửa và không xê dịch màn hình. Nút **"Sửa cả bài trong một khung"** (đổi từ "Sửa dạng chữ thuần") đặt cạnh tờ, không giấu. Ghi **Ctrl+Z** trước, ⌘Z sau. |
| G13 | Sửa | Trên tờ chỉ đánh dấu chỗ cần chú ý: lượn đỏ (có vấn đề) và đứt xám (không tra thấy). Bỏ gạch liền cho viện dẫn tra thấy, vì tờ đã đủ dấu. |
| G14 lớp nguồn | **Sửa** | Tắt mặc định. Chỉ dùng một màu: "chữ còn nguyên của văn bản cũ" ở đường cũ, hoặc "chữ máy viết, chưa ai sửa" ở đường soạn. Bỏ màu "người đã sửa". Giữ bộ đếm, đặt ở đầu cột Soát. |
| G15 | Sửa | Giữ nút **"Quay về bản máy viết"**. Nút So sánh để P1, vì hằng ngày tôi không dùng. Bỏ chữ "Bản đã chốt". |
| G16 | Sửa | Rút còn một dòng: "Máy đã kiểm: thể thức, viện dẫn, ngày, số liệu, chỗ trống, tên cơ quan sau sắp xếp 2025. Chưa kiểm: nội dung việc, nơi nhận, người ký." Thay "bộ máy 2025" bằng "tên cơ quan, địa danh sau sắp xếp". |
| G17 | **Sửa** | Mặc định chỉ mở **Phải sửa** và **Điền chỗ trống**. "Nên xem lại", "Thể thức", "Viện dẫn và căn cứ" gập lại, có số đếm. Cờ "máy tự thêm" là **ngày đi kèm viện dẫn đã tra thấy** thì không xếp vào Phải sửa. Ảnh `1440_soan_cot_kiem_cuoi.png`: ngày "16/6/2025" của Luật Tổ chức chính quyền địa phương bị báo đỏ, loại nhiễu làm người ta bỏ đọc (A2 I3). Số liệu tự thêm (45%, 03 ha) thì giữ ở Phải sửa. |
| G18 thẻ | **Sửa** | Bấm vào thẻ là tới chỗ đó, nên bỏ nút riêng. Chỉ để tối đa hai nút: **Thay** (nếu có) và **Đã sửa**, cùng một link **"Không phải lỗi"**. Link này gộp "Báo nhầm" với "bỏ qua": ghi nhật ký nếu đang bật, ẩn trong phiên nếu tắt. |
| G19 | Đồng ý | Nên là mục thứ hai, ngay sau Phải sửa. |
| G20 | Sửa | Đổi nhãn: **"Tra thấy văn bản này"** / **"Không tra thấy"**, kèm câu "tra thấy ≠ đúng việc". Người không biết "chỉ mục" là gì. Danh sách căn cứ gập lại, có số đếm. |
| G21 | **Bỏ dạng thường trực** | Từ nay mọi văn bản đều thuộc năm 2026, nên lưu ý "văn bản từ năm 2026" sẽ hiện trên **mọi bản**. Đó đúng là kiểu cảnh báo luôn bật mà A2 K4 cấm. Gộp vào dòng phạm vi kiểm G16. |
| G22 | Sửa | Nút chính đổi thành **"Tải về Word (.docx)"**. **Bỏ nút Chốt** vì mọi lối xuất đã chốt rồi; ghi dưới nút "Tải về là lưu bản cuối". "Sao chép" đổi thành "Chép chữ". In để ở mục phụ. Khi còn mục Phải sửa, hiện hộp một dòng "Còn 2 chỗ phải sửa · Vẫn tải / Quay lại", không chặn. |
| G25–G27 | Đồng ý | Nhãn: **"Cho máy viết lại"**, **"Dừng viết"**. |
| G28 | **Sửa** | Bỏ câu "hãy dùng Từ văn bản cũ", vì máy chủ cũng từ chối loại đó. Thay bằng: "Bản này chưa làm loại Kế hoạch. Hãy soạn trong Word như thường lệ." |
| G29 | **Sửa** | Ghi: "Đã dọn n dòng rác **ở phần đầu**; phần thân chưa dọn, hãy đọc kỹ các dòng có ký tự lạ". Tô nền những dòng nghi là rác trong thân. |
| G30 | Đồng ý | Áp dd/mm/yyyy cho mọi ô ngày. |
| G31 | Sửa | Chuyển ra khỏi tab như đã nói ở G1. |
| G32–G36, G38 | Đồng ý | Thêm phép thử ở màn **1366×768** và ở mức thu phóng 125% của Windows. Ý kiến vai: tôi gặp khổ này nhiều ở cơ quan, nhưng chưa có số đo. |
| G37 | Sửa | Đừng nói F8 là "quen tay Word": trong Word, F8 là mở rộng vùng chọn. Quan trọng hơn là có hai nút **"Chỗ trước / Chỗ sau"** ngay trên cột Soát. |
| G39 thuật ngữ | **Sửa** | Phía người dùng dùng **"chỗ"** thay cho "cờ" (ví dụ "3 chỗ phải sửa · 5 chỗ nên xem lại"); "cờ" chỉ dùng trong mã. Đổi "Cần soát" thành **"Nên xem lại"**, vì nó dễ lẫn với tên cột "Soát". Cột đặt tên **"Việc cần soát"**. "Sửa đầu vào" đổi thành **"Sửa thông tin đã nhập"**. Bỏ chữ "chỉ mục" và chữ "Chốt" khỏi màn hình. |
| N-mới | **Thêm** | Thêm dải **"Việc hôm nay"**: các bản trong phiên, chuyển qua lại được. Khi đóng trang mà có bản chưa tải về thì cảnh báo. |

## 3. Năm điều phải sửa, xếp theo mức quan trọng

1. **Làm đường "Từ văn bản cũ" dùng được cho việc thật.** Thêm ô cơ quan, nút "Làm trống phần thân, giữ khung", nói thẳng là chưa nhận bản quét, và báo rác trong thân (KB3; G3, G4, G29).
2. **Sửa đầu vào cho đúng nghiệp vụ.** Cho để trống Số ("Số: …/…"), dùng ngày dd/mm/yyyy, nhớ tên cơ quan, thêm ô độ khẩn. Số giả vào bản trình nguy hiểm hơn mọi lỗi giao diện (G4, G10).
3. **Thu gọn cột Soát.** Mặc định chỉ mở Phải sửa và Điền chỗ trống. Bỏ lưu ý 2026 thường trực. Không báo đỏ ngày của căn cứ đã tra thấy. Thẻ chỉ còn "Thay / Đã sửa / Không phải lỗi" (G16–G18, G21).
4. **Không nói sai.** Câu gợi ý ở G28 dẫn vào ngõ cụt, câu "đã dọn rác" ở G29 phóng đại, băng chế độ thử ở G2 phải nói "không dùng để trình ký". Đây là chính nguyên tắc N3 của đặc tả.
5. **Không để lạc việc và bớt thứ phải học.** Thêm dải "Việc hôm nay" và cảnh báo khi đóng trang. Nhắc khi tải bản còn chỗ phải sửa. Bỏ nút Chốt, đưa Nhật ký khỏi tab, tắt lớp màu nguồn chữ mặc định, So sánh sang P1, đổi nhãn theo G39.
