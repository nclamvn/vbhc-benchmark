# Nhật ký quyết định

Mỗi quyết định ghi ngày, người quyết, nội dung, lý do và điều kiện để xem lại. Quyết định mới không xoá quyết định cũ; nếu đổi, ghi một mục mới tham chiếu mục cũ.

---

## QĐ-01 · Sửa điều kiện số nguồn của cổng M0

- **Ngày:** 21/11/2026
- **Người quyết:** Claude, theo ủy quyền của Nguyễn Cảnh Lâm ("tất cả đều uỷ thác")
- **Cũ:** ít nhất 10 nguồn hợp lệ.
- **Mới:** ít nhất 4 nguồn hợp lệ, trong đó ít nhất 2 cổng cấp tỉnh có toàn văn.
- **Lý do:** Điều kiện 10 nguồn nhằm bảo đảm khối lượng và độ đa dạng. Khối lượng đã vượt (6.282 văn bản so với mục tiêu 5.000). Phần lớn cổng tỉnh còn lại hoặc chặn truy cập tự động, hoặc tải nội dung bằng JavaScript, hoặc cấm thư mục tệp trong robots.txt. Cố đạt 10 sẽ tốn nhiều công mà không thêm loại văn bản mới.
- **Trạng thái:** Đạt (Cổng TTĐT Chính phủ, Thái Nguyên, Hưng Yên có toàn văn; Quảng Trị chỉ có chỉ mục).
- **Xem lại khi:** bản 2 của bộ dữ liệu, hoặc khi cần văn bản cấp xã.

## QĐ-02 · Chốt 5 loại văn bản cho bản đầu

- **Ngày:** 21/11/2026 · **Người quyết:** Claude, theo ủy quyền
- **Đề xuất cũ:** công văn, tờ trình, báo cáo, quyết định cá biệt, thông báo.
- **Chốt:** công văn, thông báo, quyết định cá biệt, công điện, chỉ thị.
- **Lý do:** Chọn theo dữ liệu thật. Toàn văn đang có: công văn 2.490, thông báo 1.352, quyết định cá biệt 1.054, công điện 529, chỉ thị 262. Tờ trình có 0 và báo cáo có 42, không đủ để dựng 60 tình huống chuẩn vàng mỗi loại. Cả 5 loại đã chốt đều có trong 29 loại văn bản hành chính của Nghị định 30/2020.
- **Hệ quả:** Bộ chuẩn vàng M3 chia 300 tình huống thành 5 loại × 60. Tờ trình và báo cáo chuyển sang bản 2, kèm việc tìm nguồn riêng cho hai loại này.
- **Xem lại khi:** có nguồn tờ trình, báo cáo đủ 300 văn bản mỗi loại.

## QĐ-03 · Giữ họ tên người ký, che họ tên người dân

- **Ngày:** 21/11/2026 · **Người quyết:** Claude, theo ủy quyền
- **Chốt:**
  - Giữ họ tên cán bộ khi gắn với chức vụ công: người ký, người được giao nhiệm vụ, cán bộ được bổ nhiệm.
  - Che họ tên, địa chỉ, số định danh, ngày sinh, email và số điện thoại của người dân.
  - Loại hẳn văn bản mà trích yếu nêu một người dân cụ thể.
- **Lý do:**
  - Họ tên và chức vụ người ký là một thành phần thể thức bắt buộc theo Nghị định 30. Thay bằng chỗ giữ chỗ thì bộ đánh giá không kiểm được thành phần này.
  - Đây là thông tin công vụ do chính cơ quan nhà nước công bố.
  - Thông tin của người dân thì không có lý do công vụ nào để công bố lại, nên phải che theo Luật Bảo vệ dữ liệu cá nhân 2025.
- **Rủi ro còn lại:** bộ phát hiện tên dựa trên mẫu "ông/bà/anh/chị + họ tên", nên có thể sót tên người dân viết không kèm danh xưng. Đã kiểm 100 mẫu bằng hai bộ dò độc lập, không thấy sót; người kiểm tay vẫn cần xác nhận.
- **Xem lại khi:** có phản hồi từ cơ quan ban hành hoặc người được nêu tên.

## QĐ-04 · Giấy phép

- **Ngày:** 21/11/2026 · **Người quyết:** Claude, theo ủy quyền
- **Chốt:** mã nguồn theo Apache License 2.0 (`LICENSE`); dữ liệu do dự án tạo ra (chỉ mục, nhãn, kết quả đối chiếu, bộ chuẩn vàng) theo CC BY 4.0 (`LICENSE-DATA.md`).
- **Lý do:** Văn bản gốc không thuộc đối tượng bảo hộ quyền tác giả (khoản 2 Điều 15 Luật Sở hữu trí tuệ), nhưng quy chế các cổng yêu cầu ghi nguồn. CC BY 4.0 buộc người dùng lại ghi công, khớp yêu cầu đó. Apache 2.0 cho phép dùng thương mại, có điều khoản về bằng sáng chế.

## QĐ-05 · Dời điều kiện "hai người chấm nhận lời" sang cổng vào M3

- **Ngày:** 21/11/2026 · **Người quyết:** Claude, theo ủy quyền
- **Chốt:** M0 đóng có điều kiện. Việc có hai người chấm trở thành điều kiện bắt buộc trước khi bắt đầu M3 (hạn: hết tuần 6).
- **Lý do:** M1 (luật máy kiểm thể thức) và M2 (dữ liệu) không cần người chấm. Giữ điều kiện này ở M0 sẽ chặn hai mốc làm được ngay.
- **Không giả lập:** không ghi nhận người chấm nào khi chưa có người thật nhận lời. Bộ hồ sơ mời (`docs/thu_moi_nguoi_cham.md`, `docs/mo_ta_cong_viec_nguoi_cham.md`, `docs/huong_dan_cham_v0.md`) đã sẵn sàng để gửi.

## QĐ-06 · Vai trò: đầu mối và nhóm cộng sự

- **Ngày:** 21/11/2026 · **Người quyết:** Nguyễn Cảnh Lâm
- **Chốt:**
  - Nguyễn Cảnh Lâm là đầu mối: duyệt ở các cổng, chuyển việc giữa nhóm và Claude, ký nghiệm thu.
  - Các việc cần người (chấm chuẩn vàng, kiểm tay thông tin cá nhân, xác nhận luật thể thức, chạy lại độc lập) do cộng sự của đầu mối đảm nhận.
- **Thay cho:** bản QĐ-06 trước đó ghi nhầm Nguyễn Cảnh Lâm là người chấm 1.
- **Nguyên tắc độc lập:**
  1. Hai người chấm là hai cộng sự khác nhau, làm riêng.
  2. Người chấm không tham gia viết luật thể thức hay dựng đáp án.
  3. Chấm mù: bài không ghi nguồn sinh ra.
  4. Đầu mối không chấm.
- **Trạng thái cổng vào M3:** 0/2 người chấm được chỉ định đích danh.

## QĐ-07 · Ba luật sửa sau lượt kiểm đầu tiên (bản v3)

- **Ngày:** 21/11/2026 · **Đề xuất:** người kiểm (tệp `meta/Ket-qua-kiem-VBHC-v2.xlsx`, 17 nhận định; chưa ghi tên) · **Áp dụng:** Claude, theo ủy thác · **Trạng thái:** chờ đầu mối duyệt
- **Chốt:**
  1. Khử gần trùng chỉ loại khi hai văn bản vừa gần trùng nội dung vừa cùng số ký hiệu và cùng ngày. Văn bản định kỳ chung mẫu được giữ.
  2. Văn bản có nhiều tệp đính kèm: lấy PDF có số trong tên trùng số ký hiệu; không có thì lấy PDF đầu tiên.
  3. Thêm trường `so_ky_hieu_chuan`; trường `so_ky_hieu` giữ nguyên văn trang nguồn.
- **Kết quả:** 6.294 văn bản giữ lại (v2: 6.282), 150 loại (v2: 162), 1 ô tranh chấp (v2: 2). Build digest `30c98055d74a2ebe`.
- **Còn mở:** tn-84190 và tn-84111 chờ xác minh bản chính thức; số của 218224 ghi theo xác nhận của người kiểm; lượt kiểm tay 100 mẫu thông tin cá nhân (cổng M2) chưa làm.

## QĐ-08 · Chuyên gia mô phỏng cho giai đoạn pilot

- **Ngày:** 21/11/2026 · **Người quyết:** Nguyễn Cảnh Lâm (yêu cầu tăng tốc pilot vì việc cần người đang là điểm nghẽn)
- **Chốt:** trong pilot, Claude làm thay các việc cần người (kiểm thông tin cá nhân, xác nhận luật thể thức, chấm). Mọi kết quả ghi nhãn "chuyên gia mô phỏng (AI)", không ghi dưới tên người.
- **Giới hạn phải ghi kèm khi công bố:**
  1. Số liệu chấm mô phỏng không phải chuẩn vàng do người chấm; độ đồng thuận giữa hai lượt AI không thay được độ đồng thuận giữa hai người.
  2. AI vừa dựng luật vừa chấm nên thiếu độc lập; lượt chấm chạy tách phiên, chấm mù.
  3. Các cổng M2, M3 ghi "đạt ở mức pilot (mô phỏng)". Đạt chính thức cần người kiểm lại một phần mẫu.
- **Liên quan:** nới QĐ-05 cho riêng pilot; QĐ-06 vẫn áp cho bản chính thức.

## QĐ-09 · Bộ che và loại giấy phép (áp cho bản v4)

- **Ngày:** 21/11/2026 · **Người quyết:** Nguyễn Cảnh Lâm, theo đề xuất từ lượt kiểm mô phỏng
- **Chốt:**
  1. Không che tên cán bộ khi ngay sau tên là chức vụ hoặc văn bản là quyết định nhân sự (đúng QĐ-03).
  2. Giữ văn bản vinh danh liệt sĩ (1636/QĐ-TTg).
  3. Vá luật che: bắt cả mẫu "ông/bà" bị dấu phẩy, ngoặc kép chen trước tên.
  4. Tên tắt người soạn thảo ở dòng "Lưu:" để nguyên.
  5. Giấy phép (ký hiệu GP, GPMT...) là văn bản công khai, giữ trong bộ dữ liệu, tách thành loại "Giấy phép" theo chữ viết tắt trong ký hiệu. Loại này nằm ngoài năm loại của QĐ-02 nên không vào bộ đánh giá.

## QĐ-10 · Mô hình cơ sở và cách chạy (M4–M5)

- **Ngày:** 21/11/2026 · **Người quyết:** Nguyễn Cảnh Lâm giao Claude quyết ở vai tổng công trình sư
- **Máy:** MacBook Pro 16 inch, M1 Max, 32 GB. Chạy bằng MLX, mô hình lượng tử hóa 4-bit.
- **Chốt:**
  1. Ba mốc so sánh không tinh chỉnh: một mô hình mở đa ngữ cỡ 8 tỉ tham số (dự kiến Qwen3-8B), một mô hình cùng cỡ của hãng khác (dự kiến Gemma), một mô hình chuyên Đông Nam Á (dự kiến SeaLLMs). Tên bản cụ thể chốt lúc tải, theo bản mới nhất có sẵn cho MLX.
  2. Một mô hình tinh chỉnh: QLoRA trên mô hình ở mục 1 có điểm tốt nhất, dùng tập huấn luyện của dự án.
  3. Chia tập theo cụm mẫu: các văn bản gần trùng mẫu (trường gan_trung_mau_voi) phải nằm cùng một phía, để mô hình không được chấm trên mẫu đã học.
  4. Ba nhiệm vụ: soạn văn bản từ yêu cầu; tìm lỗi thể thức; trích số, ngày, cơ quan, trích yếu.
- **Điều kiện xin lùi:** nếu một lượt tinh chỉnh trên máy này quá 12 giờ, hoặc mô hình tinh chỉnh không hơn mốc không tinh chỉnh, báo đầu mối trước 28/11.

## QĐ-11 · Chạy M4–M5 không chờ người, hai máy song song

- **Ngày:** 24/11/2026 · **Người quyết:** Nguyễn Cảnh Lâm (phép thử: AI tự đi hết quy trình huấn luyện, đầu mối chỉ là người duyệt cuối; cho phép toàn quyền dùng máy Mac)
- **Chốt:**
  1. Lượt nhỏ trên máy của Claude (2 nhân CPU, 7 GB, không GPU): Qwen2.5-0.5B-Instruct, chấm gốc, tinh chỉnh LoRA, chấm lại.
  2. Lượt lớn trên máy Mac M1 Max 32 GB bằng MLX, chạy bằng một lệnh duy nhất (`scripts/chay_tat_ca_mac.sh`). Đầu mối chỉ dán lệnh; kết quả ghi vào `~/Documents/vbhc-ketqua`, Claude tự đọc.
  3. Chấm nội dung T1 do chuyên gia mô phỏng (AI) làm theo `docs/huong_dan_cham_T1.md`, chấm mù (QĐ-08).
- **Sai lệch so với QĐ-10, ghi lại:**
  1. SeaLLMs không có bản MLX công khai: thay bằng Gemma-3-12B.
  2. Gemma-3-12B không chạy được vì ổ cứng Mac đầy (còn 2 GB trống trên 461 GB). Bảng điểm chỉ có hai mô hình 8B chưa tinh chỉnh.
  3. Kịch bản chọn mô hình để tinh chỉnh bằng bộ chấm 1.0, ra Llama-3.1-8B (56,4 so với Qwen3-8B 56,0). Chấm lại bằng bộ chấm 1.1 thì Qwen3-8B cao hơn (60,5 so với 59,0). Chênh 1,5 điểm, nằm trong mức nhiễu của bộ 285 mục; giữ lượt tinh chỉnh Llama, không chạy lại.
  4. Lượt nhỏ cắt văn bản dài ở giữa để vừa 1.024 token khi huấn luyện, và chỉ giữ 94/269 ví dụ T1 vừa trọn khung. Lúc chấm không cắt.
- **Bộ chấm 1.1 (24/11/2026):** chỉ số `dung_ngay` của T1 chỉ kiểm giá trị ngày, không phân biệt hoa thường. Bản 1.0 bắt buộc chữ "ngày" viết thường, nên cho 0 điểm với bài viết đúng ngày nhưng mở đầu bằng "Ngày". Cách trình bày ngày vẫn do luật L05, L15 chấm. Mọi hệ được chấm lại bằng bản 1.1.

## QĐ-12 · M6: ưu tiên chất lượng mô hình

- **Ngày:** 24/11/2026 · **Người quyết:** Nguyễn Cảnh Lâm giao Claude quyết ở vai tổng công trình sư ("chất lượng mô hình là ưu tiên cao nhất")
- **Căn cứ:** M5 cho thấy tinh chỉnh dạy được khuôn văn bản nhưng không giảm bịa. Qwen3-8B gốc đứng đầu về nội dung (4,69/8 khi chấm mù mô phỏng).
- **Chốt:**
  1. **Đo bịa bằng máy** (`scripts/kiem_trung_thuc.py`, phần bổ sung của bộ chấm 1.2; không đổi `tong_hop`). Có bốn nhóm lỗi:
     - viện dẫn văn bản trung ương 2020–2026 sai so với chỉ mục 24.874 văn bản;
     - người ký sai vai;
     - tên bộ đã hợp nhất hoặc cấp huyện xuất hiện sau mốc;
     - lặp.

     Kết quả thử trên chính 41 văn bản thật: 97,6% bài sạch, 98,6% viện dẫn kiểm được là đúng. Đó là mức báo nhầm của bộ kiểm.
  2. **Tập huấn luyện v2** (`scripts/m6_du_lieu_v2.py`, thư mục `m6/`). Bộ kiểm tra giữ nguyên.
     - **Lọc T1:** dùng độ nhiễu chữ (≤ 2%) thay cho độ tin OCR. Bỏ các dòng do dấu chữ ký số và con dấu sinh ra. Cho phép vi phạm L11 và L12 (L11 báo nhầm khi người đứng đầu tự ký; L12 chưa có căn cứ). Kết quả: T1 tăng từ 269 lên 804 ví dụ.
     - **Che chi tiết không suy ra được từ lời yêu cầu bằng "…":** gồm số, ngày văn bản viện dẫn không phải quy phạm trung ương, và họ tên người ký. Mục đích là dạy mô hình để trống thay vì bịa.
     - **Cân lại các nhiệm vụ:** T3 600 (đã bão hòa), T2 600, T1 804.
  3. **Mô hình:** Qwen3-8B 4-bit, QLoRA rank 16 trên 16 lớp, LR 2e-5 cosine có khởi động 100 vòng, khoảng 1 lượt dữ liệu (2.000 vòng).
     - Chấm toàn bộ tập thẩm định mỗi 250 vòng. **Chọn checkpoint có val loss thấp nhất**, không lấy checkpoint cuối.
     - Bài học từ M5: val loss của Llama thấp nhất ở vòng 300/600.
  4. **Điều kiện nhận:** mô hình v2 phải không thua Qwen3-8B gốc ở cả hai chỉ số:
     - `tong_hop` máy;
     - tỷ lệ bài sạch theo bộ kiểm trung thực.

     Sau đó mới chấm mù nội dung. Nếu thua, báo đầu mối kèm phân tích và không công bố là mô hình cơ sở.
- **Rủi ro đã biết:**
  - Che tên người ký làm giảm độ giống văn bản thật. Điểm thể thức T1 có thể giảm nhẹ.
  - Bộ kiểm trung thực chỉ thấy lỗi viện dẫn có số hiệu. Nó không thấy nội dung bịa không có số hiệu.
- **Sự cố lượt 1 (24/11, 19:45 đến 22:20):**
  - **Hiện tượng:** ở vòng 500, cả train loss lẫn val loss thành `nan`.
  - **Nguyên nhân:** hai ví dụ T3 có lời yêu cầu dài 3.383 và 3.447 token, vượt max-seq-length 3.072. Khi bị cắt, chúng mất cả phần trả lời nên không còn token nào để tính loss. Bộ dựng có giới hạn theo số ký tự, nhưng không bắt được hai ví dụ này vì văn bản OCR nhiễu tách ra nhiều token hơn.
  - **Sửa:**
    - Bộ dựng lọc bằng tokenizer, bỏ mọi ví dụ quá 3.000 token.
    - Lượt 2 tiếp từ checkpoint vòng 250 của lượt 1 (val loss 1,022 trên toàn tập thẩm định), chạy thêm 1.750 vòng, LR cosine từ 2e-5.
    - Val loss lượt 2 đo trên 60 ví dụ đầu của tập thẩm định để rút thời gian, nên không so trực tiếp được với con số 1,022.
- **Sự cố lượt 2 (24/11, 22:26 đến 25/11, 03:00):**
  - **Hiện tượng:** `nan` lại xuất hiện ở đúng vị trí dữ liệu như lượt 1.
  - **Nguyên nhân:** kịch bản chỉ giải nén `train.jsonl.xz` khi chưa có `train.jsonl`. Máy Mac còn tệp cũ chưa lọc từ lượt 1 nên dùng lại tệp đó. Nhật ký xác nhận: số token tích lũy trùng từng dòng với lượt 1, và vẫn có cảnh báo câu dài 3.570 token.
  - **Hệ quả:** checkpoint tốt nhất hiện có là vòng 250 của lượt 2. Nó đã qua 500 vòng nhưng chỉ học 250 ví dụ đầu, mỗi ví dụ hai lần. Val loss là 0,872 trên 60 ví dụ.
  - **Sửa:**
    - Kịch bản luôn giải nén lại.
    - Lượt 3 tiếp từ checkpoint trên với LR cosine 1,5e-5, chạy 1.500 vòng.
    - Val ở vòng 1 của lượt 3 chính là của checkpoint xuất phát. Vì vậy, nếu huấn luyện thêm không giúp gì, việc chọn checkpoint sẽ giữ lại checkpoint xuất phát.
  - **Kết quả chấm của checkpoint lượt 2** được giữ làm bản v2, để đo xem lượt 3 có thêm giá trị không.
- **Kết quả bản v2 (checkpoint vòng 250 lượt 2, 25/11 04:05):**
  - **Điểm máy:** tổng hợp 66,7 (Qwen3 gốc 60,5). T1 máy 93,7, thể thức 78,9. T3 98,9. T2 7,4, thấp hơn bản gốc 9,6: bản v2 luôn trả `ngay_thieu_so_0`.
  - **Bộ kiểm trung thực:** 41,5% bài sạch (gốc 31,7%), nên đạt hai điều kiện nhận của QĐ-12.
  - **Hai điểm yếu:**
    - **Bài bị lặp:** 36,6%, bản gốc chỉ 4,9%.
    - **Viện dẫn NĐ 30/2020:** vẫn bịa ngày. Phần lớn 147 lỗi sai ngày là NĐ 30/2020 bị lặp trong các bài lặp.
  - **Lỗi dữ liệu phát hiện thêm:** ký hiệu có chữ thường ("…/TTr-") chỉ bị che số, ngày vẫn lộ (246 chỗ). Mô hình học theo nên vẫn bịa ngày tờ trình. Đã sửa trước lượt 3: còn 41 chỗ lộ, đều do ký hiệu OCR lỗi.
- **Kết quả bản v3 (vòng 1.000 lượt 3, 25/11 14:50):**
  - **Điểm máy:** tổng hợp 71,3, cao nhất từ trước đến nay. 48,8% bài sạch.
  - **Chấm mù nội dung:** 3,85/8, thua Qwen3 gốc (4,69).
  - **Kết luận:** v3 chưa phải mô hình cơ sở cho phần soạn văn bản. Bảng công bố ghi cả hai hệ. Báo cáo ở `docs/m6_bao_cao.md`.

## QĐ-13 · M6b: sửa ba lỗi còn lại của bản v3

- **Ngày:** 25/11/2026 · **Người quyết:** Nguyễn Cảnh Lâm ("triển khai trọn vẹn"), Claude đề xuất ở vai tổng công trình sư.
- **Chốt:**
  1. **Giao thức chấm 1.2 cho phần soạn văn bản (T1):** giải mã có phạt lặp (`repetition_penalty` 1,1, cửa sổ 64 token).
     - Chạy lại cho mọi hệ 8B: Qwen3 gốc, Llama gốc, Llama tinh chỉnh M5, Qwen3 v3, Qwen3 v4.
     - Giao thức 1.1 (tham lam) vẫn giữ làm bảng chính. Hai bảng công bố song song, không trộn.
     - Mô hình 0,5B không chạy lại vì đó là hệ chạy trên CPU, ghi rõ là thiếu.
  2. **Tập huấn luyện v4** (`scripts/m6_du_lieu_v4.py`, thư mục `m6b/`):
     - **T1:** bỏ dòng "Cơ quan: …" của dấu chữ ký số. Dòng này có ở 261/804 mục tiêu, và bản v3 chép nó vào bài.
     - **T2 đối chứng:** 60 văn bản, mỗi văn bản sinh đủ các phiên bản lỗi cài, tổng cộng 600 ví dụ. Bản v3 trả `thieu_ket_thuc` cho 71/94 câu.
     - **T4 phụ, mốc thời gian bộ máy (420 ví dụ):** ngày lấy từ văn bản thật trong tập huấn luyện, đáp án suy tất định từ ba mốc:
       - Nghị quyết 176/2025/QH15: cơ cấu Chính phủ mới từ 01/3/2025.
       - Bỏ cấp huyện từ 01/7/2025.
       - Nhiệm kỳ Thủ tướng: Nguyễn Xuân Phúc đến 05/4/2021, Phạm Minh Chính từ 05/4/2021. Chỉ dùng ngày trước 2026, vì sau mốc hiểu biết của Claude không chắc.
     - **T3:** 300 ví dụ.
  3. **Mô hình v4:** tiếp từ bản v3, chạy 2.100 vòng, LR khởi động 50 vòng rồi cosine 1e-5. Chọn checkpoint theo val loss trên 60 ví dụ. Vòng 1 là bản v3, để luôn có điểm so.
  4. **Điều kiện nhận v4:** như QĐ-12, cộng thêm một điều kiện: chấm mù nội dung T1 phải không thua Qwen3 gốc. Khi đó v4 mới được gọi là mô hình cơ sở cho T1.
- **Rủi ro đã biết:**
  - Chưa rõ T4 có chuyển sang phần soạn văn bản hay không. Đây chính là điều lượt này cần đo.
  - Phạt lặp có thể làm câu chữ kém tự nhiên, vì tiếng Việt lặp âm tiết nhiều. Vì vậy bảng 1.1 vẫn được giữ.
- **Kết quả M6b (25/11 23:07):**
  - **Giao thức 1.2** làm giảm lặp ở mọi hệ đã tinh chỉnh: v3 từ 29% xuống 2%, Llama tinh chỉnh từ 41% xuống 7%.
  - **v4 (vòng 900):** tổng hợp 71,8. Chấm mù nội dung theo 1.2 trong cùng phiên được 4,92/8, so với 3,92 của Qwen3 gốc, thắng 8/13 đề (chưa có ý nghĩa thống kê).
  - **Không cải thiện:** T2 đối chứng không sửa được thiên lệch (81/94 câu `thieu_ket_thuc`). T4 chỉ làm giảm nhẹ lỗi thời điểm.
  - **Quyết định:** v4 + giao thức 1.2 là **mô hình cơ sở của pilot**. Bảng công bố ghi đủ ba điểm yếu: bịa, tên bộ theo thời điểm, và T2. Báo cáo ở `docs/m6b_bao_cao.md`.
- **Đóng gói (25/11 23:30):**
  - **Bộ kiểm trung thực không chấm viện dẫn luật, nghị quyết Quốc hội nữa (QH14/QH15).** Lý do: chỉ mục thiếu một số luật (ví dụ 254/2025/QH15), và văn bản thật hay dẫn ngày Quốc hội thông qua thay vì ngày ký công bố. Bỏ phần này thì tỷ lệ báo nhầm trên văn bản thật vẫn là 97,6% bài sạch. Trong bảng xếp hạng chỉ đổi một ô: tỷ lệ bài sạch của Llama gốc theo giao thức 1.2, từ 70,7% lên 73,2%.
  - **Bảng xếp hạng** `BANG_XEP_HANG.md` được tính lại từ tệp trả lời bằng `scripts/bang_xep_hang.py`.
  - **Kiểm tái lập** `scripts/kiem_tai_lap.sh` chạy từ bản clone sạch, và khớp từng byte ở mọi bước: bảng xếp hạng, bộ M3, tập v2, tập v4.

## QĐ-14 · Đính chính bộ kiểm lặp, giao thức 1.3, hướng nâng chất lượng

- **Ngày:** 26/11/2026 · **Người quyết:** Nguyễn Cảnh Lâm ("triển khai ngay theo đề xuất"). Căn cứ là lượt chạy thử 6 bài do đầu mối gõ trên Mac.
- **Đính chính bảng đo:** bộ kiểm lặp được bổ sung phần bắt lặp nguyên khối. Bộ kiểm thời điểm được bổ sung 29 tỉnh đã sáp nhập (Nghị quyết 202/2025/QH15, từ 01/7/2025) và Thừa Thiên Huế (từ 01/01/2025). Mức báo nhầm trên văn bản thật không đổi (97,6% bài sạch). Bảng xếp hạng đã tính lại.
  - **v4 theo giao thức 1.1:** bài sạch giảm từ 39,0% xuống 22,0%, thua Qwen3 gốc (31,7%).
  - **v4 theo giao thức 1.2:** bài sạch giảm từ 63,4% xuống 51,2%, vẫn hơn Qwen3 gốc (41,5%).
  - **Quyết định:** v4 chỉ là mô hình cơ sở khi dùng kèm giải mã chống lặp.
- **Giao thức 1.3:** phạt lặp 1,1 cộng với dừng khi một đoạn từ 60 ký tự lặp lại (`scripts/chan_lap.py`). Đã áp vào kịch bản chạy thử `thu_v4.py` và vào `chay_mlx.py --chan-lap-khoi`. Bảng 1.3 cho 5 hệ 8B chờ chạy `scripts/chay_p13_mac.sh`.
- **Hướng nâng chất lượng (đề xuất, chưa triển khai):** cào thêm có mục tiêu; tra cứu căn cứ khi soạn (giao thức 2.0, bảng riêng); làm sạch nơi nhận và khối ký; huấn luyện ưu tiên chống bịa. Chi tiết ở phần trả lời ngày 26/11 và `docs/de_xuat_nang_chat_luong.md`.

## QĐ-15 · M7 nâng chất lượng: tra cứu trước, dò quy mô song song

- **Ngày:** 26/11/2026 · **Người quyết:** Nguyễn Cảnh Lâm ("hãy thiết kế milestone nâng chất lượng mô hình sau đó triển khai"). Phương án B được chọn: tra cứu căn cứ khi soạn, trước khi nâng cỡ mô hình.
- **Căn cứ:** v4 bịa viện dẫn vì phải nhớ số hiệu và ngày. Tăng cỡ mô hình giảm bịa chậm và tốn kém. Đưa danh sách văn bản có thật vào lời yêu cầu thì mô hình chỉ cần chọn và chép.
- **Nội dung:** kế hoạch `docs/m7_ke_hoach.md`, các bước 7.0 đến 7.7.
  - Giao thức 2.0 là bảng riêng, không thay bảng 1.x, vì đề bài khác (có thêm tư liệu).
  - Bộ tra cứu chỉ dùng chỉ mục công khai và tập huấn luyện. Độ phủ công bố cùng kết quả: 65,9% ở k=8.
  - Dò quy mô (14B, 30B-A3B gốc) chạy cùng đợt, để quyết định có nâng cỡ ở M8 hay không.
- **Điều kiện nhận v5:**
  1. Bài sạch T1 theo 2.0 cao hơn cả Qwen3 gốc có tra cứu và v4 có tra cứu.
  2. Viện dẫn sai mỗi bài không quá một nửa của v4 theo giao thức 1.3.
  3. Thể thức T1 không thấp hơn v4 theo 1.3 quá 3 điểm.
  4. Chấm mù nội dung không thua Qwen3 gốc có tra cứu.
- **Rủi ro đã biết:** khoảng một phần ba căn cứ đúng không có trong tư liệu. Mô hình có thể học chép thừa căn cứ không liên quan từ danh sách. Bộ kiểm trung thực không bắt được lỗi này, nên chấm mù nội dung là bắt buộc.

## QĐ-16 · M7b: dạy chép số từ tư liệu (v6)

- **Ngày:** 26/11/2026 · **Người quyết:** Nguyễn Cảnh Lâm ("đồng ý"), theo đề xuất sau khi chấm v5.
- **Căn cứ:** v5 qua ba điều kiện của QĐ-15 (bài sạch 90,2%, viện dẫn sai 0, thể thức 90,9) nhưng gần như không dẫn số hiệu (phủ căn cứ thật 1,8%). Đây là học quá tay việc "để …", do lỗi dựng dữ liệu v5. Chưa nhận v5.
- **Nội dung:**
  - Tập v6 (`scripts/m7b_du_lieu_v6.py` → `m7b/`): 70% bài T1 có tư liệu luôn chứa các căn cứ bài thật dẫn (trộn văn bản nhiễu, xếp ngẫu nhiên); 30% giữ điều kiện tra cứu thật. Chỉ che căn cứ không có trong tư liệu. Ôn T2 150, T3 150, T4 100. Bộ kiểm tra không đổi.
  - Huấn luyện v6 từ v5, 800 vòng (`scripts/chay_m7b_mac.sh`).
  - Giao thức 2.1 (2.0 cộng bước điền căn cứ tất định) báo cáo thành cột riêng, ghi rõ là có bước hậu xử lý không dùng mô hình.
- **Điều kiện nhận v6:** ba điều kiện của QĐ-15 theo 2.0, cộng thêm: độ chính xác căn cứ (so với văn bản thật) không thấp hơn v4 có tra cứu (20,7%), và phủ căn cứ thật không thấp hơn v4 có tra cứu (49%). Chấm mù nội dung vẫn bắt buộc.

## QĐ-17 · Chốt mô hình cơ sở pilot: v6 + giao thức 2.1

- **Ngày:** 27/11/2026 · **Người quyết:** Nguyễn Cảnh Lâm ("Triển khai"), theo đề xuất sau khi chấm v6.
- **Kết quả v6 (giao thức 2.0/2.1):** bài sạch 87,8%/85,4%, viện dẫn sai 0,02/0,05 mỗi bài, thể thức 88,9, căn cứ đúng chỗ 57,1%/50,0%, phủ căn cứ thật 7,0%/17,5%. Chấm mù nội dung phiên M7: v6 + 2.1 được 4,38/8, v4 + 2.0 được 3,92, Qwen3 gốc + 2.0 được 3,77.
- **Quyết định:**
  - v6 + 2.1 là mô hình cơ sở của pilot. Đạt 4/5 điều kiện QĐ-16 và điều kiện nội dung; **trượt điều kiện phủ căn cứ**, ghi rõ trong bảng công bố.
  - v6 chỉ dùng kèm tra cứu và giải mã chống lặp (không tra cứu, giải mã tham lam: lặp 48,8%).
  - Không huấn luyện thêm trước 01/12.
- **Lỗi đã biết, sửa ở M8:** che họ tên che nhầm "Hà Nội" và "Bộ Tài"; bộ chặn lặp không bắt lặp trong đoạn dài; thói quen để "…" từ v3–v5.
- **Báo cáo:** `docs/m7_bao_cao.md`.

## QĐ-18 · Bộ tiêu chuẩn M8, sổ SOT bộ máy, các đợt cào lọc có tiêu chuẩn

- **Ngày:** 27/11/2026 · **Người quyết:** Nguyễn Cảnh Lâm ("bắt đầu nâng cấp dataset… tạo các milestone từng vòng để làm giàu dữ liệu bằng cào lọc có tiêu chuẩn").
- **Phương pháp:** con người ở ba chỗ (mục tiêu, tiêu chuẩn, nghiệm thu), cùng AI bàn ở cả ba. Mỗi tiêu chuẩn chạy thử trên dữ liệu thật trước khi dùng và có ngưỡng dừng.
- **Bộ tiêu chuẩn A–F và năm lớp cho mỗi đợt cào:** `docs/m8_ke_hoach.md`.
- **Sổ SOT bộ máy v1** (`sot/bo_may.json`, `scripts/sot_bo_may.py`): 99 bản ghi (bộ, cơ quan ngang bộ, Thủ tướng, Phó Thủ tướng 2026–2031, cấp chính quyền, tỉnh), mỗi dòng có mức xác minh và căn cứ. Cổng kiểm sổ qua 4 phép tiêm lỗi. Bộ chấm, bộ tra cứu và dữ liệu T4 đọc chung sổ; giao thức tra cứu cũ giữ chế độ `v0` để tái lập v5, v6. Kiểm tái lập vẫn khớp từng byte, bảng xếp hạng không đổi.
  - Bổ sung từ nguồn web: Thủ tướng Lê Minh Hưng từ 07/4/2026 (Nghị quyết 10/2026/QH16); 6 Phó Thủ tướng nhiệm kỳ 2026–2031 từ 08/4/2026.
  - Còn mức thấp: nhiệm kỳ Thủ tướng Nguyễn Xuân Phúc chưa đính nguồn; Thừa Thiên Huế cần đối chiếu nội dung căn cứ.
- **Che tên M8** (`scripts/m8_lam_sach.py`): sửa lỗi che nhầm "Hà Nội" sau "…-TTg" và "Bộ Tài"; qua 12 phép thử. Trên 804 mục tiêu T1: còn 1 "[Họ và tên], ngày" (trước 295), 0 "Bộ trưởng [Họ và tên] nguyên".
- **Hiệu chỉnh ngưỡng:** nhiễu chữ ≤ 3% thay cho 2% (2% loại 24% kho v4).
- **Mốc kho v4:** lớp 3 đạt 87,9%; lớp 4 trượt ở công văn (40,3% > 35%), chỉ thị (4,9%), tờ trình/báo cáo/kế hoạch (≈0%), văn bản từ 03/2025 (29% < 40%).
- **M8.1 (27/11):** kho v5 bù trang cho 415 văn bản từ PDF có sẵn; tập v7 hai bản (khung 3.000 và 6.000 token). Khung 6.000: 1.484 bài soạn văn bản, công văn 35%, chỉ thị 4,7% (trượt nhẹ ngưỡng 5%), 0 lỗi che tên, tên người ngoài đề tối đa 1,2%. Chờ đầu mối chọn khung độ dài. Chi tiết: `docs/m8_ke_hoach.md` mục 4.
- **M8.2 (27/11):** đợt cào B nhận 872 văn bản từ 03/2025; tập v7b 2.136 bài soạn văn bản, 48,2% từ 03/2025, không loại nào quá 35%, độ phủ tra cứu 68,3%. Đầu mối chưa chọn khung độ dài; AI chạy theo đề xuất khung 6.000 token và bù chỉ thị qua đợt B (đợt B không có chỉ thị mới nên chỉ thị giảm còn 3,3%). Chờ kiểm tay 100 mẫu thông tin cá nhân.
- **M8.3 → M8.4 (27/11), đầu mối "đồng ý":** hạ ngưỡng loại hiếm trong M8: kế hoạch ≥ 5%, chỉ thị ≥ 5%, báo cáo ≥ 2%; bỏ tờ trình khỏi phạm vi M8 (để M9, từ tệp đính kèm dự thảo); đợt cào C lấy Quảng Ninh, Lai Châu, Đà Nẵng, ưu tiên kế hoạch, chỉ thị, báo cáo. Bộ dựng tập thêm "Kế hoạch" và "Báo cáo" vào các loại dùng để soạn khi có văn bản đợt C.
- **M8.4 (27/11):** đợt cào C nhận 710 văn bản từ Quảng Ninh và Lai Châu; tập v7c 2.623 bài soạn văn bản, kế hoạch 10,0% ✓, chỉ thị 5,4% ✓, báo cáo 1,7% ✗, loại lớn nhất 31,3% ✓, từ 03/2025 46,7% ✓, độ phủ tra cứu 68,3% ✗ (không nhích, theo điều kiện dừng không cào thêm cho chỉ số này, chuyển sang M8.5). AI tự quyết trong phạm vi "đồng ý" đã có: bỏ tệp quét trên 6 MB (kiểm trên 310 tệp, không tệp nào lọt khung), lấy tên cơ quan từ phần đầu văn bản, loại văn bản Đảng, sửa lỗi che tên "[Họ và tên] Hòa Bình" ở bản m8.4. Đà Nẵng chưa cào. Chờ kiểm tay 100 mẫu đợt C.
- **M8.4 nghiệm thu (27/11), chuyên gia mô phỏng (AI) quyết thay theo giao của đầu mối:** kiểm tay 200 mẫu (đợt B và C) không còn thông tin người dân; 1 văn bản đợt C còn số di động cán bộ, đã thêm che số di động (bản m8.4) và dựng lại v7c. Nhận báo cáo 1,7% (ngưỡng 2%) làm ngoại lệ có ghi, không cào Đà Nẵng; chuyển sang M8.5 vì độ phủ tra cứu là chỉ số đang kẹt và gắn với lỗi viện dẫn. Quay lại bù báo cáo nếu bộ đề M8.6 cho thấy loại này kém rõ.
- **M9 (28/11):** huấn luyện v7 từ v6 trên v7c, 1.500 vòng ở khung 6.144 token sau khi thử bộ nhớ (cổng dưới 28 GB). Đo hai điều kiện (khối bộ máy cũ để so thẳng bảng xếp hạng, khối v1.1 để so công bằng với v6 chạy lại). Thêm bộ 20 văn bản mới nhất chưa từng huấn luyện, chỉ ghi số. Ưu tiên M9 trước M8.5 vì chưa có mô hình nào kiểm đầu ra của ba bản dữ liệu mới và hạn pilot 01/12.
- **M8.5a (28/11):** dừng theo điều kiện dừng. Ngưỡng phủ 75% ở k = 8 không với tới (trần ở k = 50 là 75,6%), ngưỡng đặt ở M8.0 chưa thử trên dữ liệu thật. Thay bằng cổng đo trên tập dò 400 văn bản (tăng ≥ 3 điểm, đúng chỗ không giảm); bốn hướng gộp đạt +3,3, để dành cho giao thức 2.2 ở M8.6, không đổi 2.0 trong M9.
- **M9 (28/11):** thử bộ nhớ trên Mac: đỉnh 9,8 GB ở khung 6.144 token (cổng dưới 28 GB đạt). Bỏ luật dừng theo swap: máy đã dùng sẵn 9,1 GB swap trước khi chạy, phần tăng đến từ ứng dụng khác; giữ làm cảnh báo.
- **M9 (28/11):** Mac hết pin ở khoảng vòng 870 (val loss 1,068 → 1,002 → 0,937 ở vòng 0, 300, 600). Sửa gói: tiếp từ checkpoint mới nhất trong các phần đã chạy (trước đây chỉ tìm trong thư mục gộp, chạy lại sẽ bắt đầu từ đầu), lịch LR phần còn lại tiếp đúng đường cosine, lưu checkpoint mỗi 150 vòng, caffeinate chặn cả ngủ màn hình và ngủ hệ thống.
- **M9 (28/11):** lần chạy tiếp bị macOS ngắt GPU ("Impacting Interactivity", đỉnh 11 GB, không phải thiếu bộ nhớ). Sửa: chia lệnh Metal nhỏ (MLX_MAX_OPS_PER_BUFFER=2, MLX_MAX_MB_PER_BUFFER=256), để màn hình được tắt, tự thử lại 6 lần từ checkpoint gần nhất. Đọc mã mlx_lm 0.32.2 thấy val trong lúc huấn luyện bốc ngẫu nhiên 60/120 ví dụ mỗi lần, nên 1,068/1,002/0,937 không so được với nhau; chọn checkpoint bằng một bước đo riêng trên cùng 60 ví dụ (seed 0).
- **M9 (28/11, 23:40):** phát hiện khi đọc mã mlx_lm: mỗi lần chạy tiếp, thứ tự dữ liệu sinh lại từ seed 0 nên phần sau lặp lại đúng các ví dụ đầu của phần trước (phần 0 học 850 ví dụ đầu, phần 600 học lại 619 ví dụ đầu đó). Sửa: seed = vòng bắt đầu của phần. Số ví dụ khác nhau đã học sẽ ghi trong báo cáo M9; v7 học trên khoảng một phần ba v7c chứ không phải 0,44 lượt như kế hoạch.
- **M9 (29/11, 00:25):** phần cuối (vòng 1.200 → 1.500, seed 1200) lỗi GPU 4 lần liền ngay sau đo val đầu phần (3 lần Impacting Interactivity, 1 lần GPU Hang), không lưu thêm được checkpoint. Theo điều kiện dừng mới (3 lần lỗi liền ở cùng checkpoint), dừng huấn luyện ở vòng 1.200 và sang bước chọn checkpoint (v6, 300, 600, 900, 1.200) rồi chấm. 300 vòng bỏ lại có LR thấp (2,2e-6 → 1e-6). v7 học khoảng 850 ví dụ khác nhau của v7c (25%), phần lớn hai lượt; ghi vào báo cáo M9.
- **M9 kết quả (29/11):** v7 (vòng 600) không qua cổng. So cùng khối bộ máy v1.1: bài sạch bằng v6 (82,9%), viện dẫn sai 0,02 so với 0,00, căn cứ đúng chỗ 38,9% so với 56,2%. Pilot 01/12 giữ v6 với giao thức 2.1. Theo điều kiện dừng, không cào thêm. Chẩn đoán: v7 dẫn nhiều hơn nhưng chọn kém (tra cứu lúc dùng chỉ đúng 8,5%), chỉ học 25% dữ liệu. Hướng M10 ghi trong docs/m9_bao_cao.md.
- **M10.0 (29/11):** đo suy luận v6 trên Mac, tách pha nạp prompt và pha sinh, so chạy đơn với mlx_lm.batch_generate lô 4 và lô 8 trên 41 đề T1 (không dừng sớm theo đoạn lặp ở cả hai để so từng token). Cổng: trùng từng token, nhanh hơn ≥ 2 lần, đỉnh < 28 GB. Không đạt thì giữ chạy đơn. Gợi ý từ việc lọc bài llm.asm: mức tăng nằm ở đường suy luận, không ở hệ điều hành.
- **M10.0 kết quả (29/11):** chạy theo lô không qua cổng (lô 4: 1,25 lần, 3/41 đề trùng token; lô 8: 1,30 lần, 2/41). Giữ chạy đơn. Nạp prompt chỉ chiếm 6,9% thời gian, nút thắt là pha sinh 24,5 tok/s. Giả thuyết kế tiếp: MLX_MAX_OPS_PER_BUFFER=2 làm chậm suy luận.
- **M10.0b (29/11):** đạt. Bỏ MLX_MAX_OPS_PER_BUFFER khi suy luận: sinh 24,9 → 34,1 tok/s (1,37 lần), trùng từng token 5/5. Chấm không đặt biến; huấn luyện vẫn đặt.
- **Đóng gói v0.2-pilot (29/11):** README cập nhật, thêm docs/chay_offline_v6.md, tag v0.2-pilot. Kho v7 và bộ tinh chỉnh v6 chưa công bố, chia sẻ riêng qua Drive cho tới khi có người thật kiểm thông tin cá nhân.
- **Kiến trúc Bàn soạn thảo (06/12):** bản 1 gồm ba ô bám số đã đo (soạn nháp 4 loại v6 đã học, rà thể thức bằng luật, trích 4 trường), chạy trên Mac không mạng, đường sản phẩm trùng đường chấm. Không làm: chat tự do, chỉ thị/kế hoạch/báo cáo, nhiều người dùng, Windows, .docx. Chọn căn cứ trước khi viết để sau, chờ phép đo danh sách đúng. Xem docs/kien_truc_ban_soan_thao.md.
- **K1 phần máy chứa (06/12):** đạt 7/7 phép thử trùng khớp (lời yêu cầu 41/41 và 150/150, điền căn cứ 41/41, cờ sạch 41/41, rà thể thức 94/94). Phát hiện: luật thể thức báo lỗi trên 59,1% văn bản thật qua OCR và 25,3% văn bản có lớp chữ, đọc tay 15 cờ thì 13 báo nhầm. Quyết định hẹp phạm vi: bản 1 chỉ rà thể thức trên bản nháp soạn trong ứng dụng; rà văn bản dán từ ngoài chờ số đo độ đúng của cờ. Sửa scripts/moc_khong_mo_hinh.py thêm chốt __main__ (đầu ra m3/moc_luat.jsonl không đổi).
- **K1 trên Mac (06/12): ĐẠT.** Bản nháp trùng tệp đã công bố 41/41 (cả 2.0 và 2.1), trích 150/150, 0 kết nối ra ngoài, trung vị 25,9 giây một bản nháp và 10,6 giây một lần trích. Sản phẩm nạp mô hình bằng đường dẫn trong máy sau một bước chuẩn bị có mạng. K1 đóng.
- **K2 phần máy chứa (06/12):** dựng máy chủ trong máy (127.0.0.1, hàng đợi một việc một lúc, từ chối ở cửa), trang một tệp không gọi tài nguyên ngoài, sổ nhật ký đo mức sửa theo từ. 12/12 phép thử đạt với mô hình giả; bản nháp qua HTTP trùng tệp 2.1. Ô Rà thể thức hiện trên trang nhưng chưa mở, ghi rõ lý do. Không nhập PDF, không xuất .docx ở mốc này. Phần mô hình thật (cổng D, E) chạy trên Mac bằng scripts/chay_k2_mac.sh.
- **K2 trên Mac (06/12): ĐẠT.** Lượt đầu cả 10 việc lỗi vì gọi mô hình từ luồng khác luồng đã nạp; sửa cho luồng chính vừa nạp vừa chạy hàng đợi, mô hình giả cũng gắn luồng để phép thử máy chứa bắt được. Lượt sau: bản nháp qua HTTP trùng tệp 2.1 5/5, trích 5/5, trung vị 27,0 giây một bản nháp (dài nhất 59,2) và 6,2 giây một lần trích, nhật ký đủ sáu mục, 0 kết nối ra ngoài. K2 đóng.
- **K3 chuẩn bị (06/12):** đặt tiêu chuẩn trước khi thu dữ liệu, neo vào số mốc đo trên bộ đề: bản nháp → văn bản thật 0,715, bản nháp → văn bản khác cùng loại 0,861, trích giữ nguyên 69,3%. Luật: soạn dưới 0,715 tiếp, từ 0,861 dừng, ở giữa thì giữ chưa mở rộng; trích từ 52,5% tiếp. Cần 3 người và 30 phiên chốt mới kết luận; sát biên thì kéo thêm một tuần. Thứ rời máy người dùng chỉ là bản số không có chữ của văn bản. AI không đóng vai người chấm ở K3. Gói cài đặt cho máy người dùng thử chưa làm, chờ biết máy. Xem docs/k3_ke_hoach.md.
- **Phim trải nghiệm (06/12):** quay màn hình giao diện thật bằng Chrome không màn hình (ban_soan_thao/quay_phim/). Mô hình được phát lại từ đầu ra đã công bố của v6 (T1-0025, T3-0003) với đúng thời gian đo trên Mac (41 giây và 5 giây); đoạn chờ 41 giây tua nhanh 6 lần, bộ đếm giây trên màn hình vẫn là số thật. Chân trang ghi "phát lại". Khi quay phát hiện và sửa bốn chỗ ở trang: tắt gạch chân chính tả ở các ô nhập, nút chép không bôi đen cả bản nháp, khung dán văn bản thấp lại để nút Trích nằm trong màn hình, thông báo từ chối tự cuộn vào tầm nhìn.
- **Bảng kiểm dựng lại (06/12):** sau khi có bản nháp, biểu mẫu thu gọn thành một dòng và bảng kiểm lên đầu cột trái, luôn nằm cạnh bản nháp. Mỗi cờ là một thẻ có nhãn loại, lời giải thích và gợi ý sửa lấy từ chính nguồn bộ kiểm dùng: ngày và trích yếu thật trong chỉ mục cho cờ viện dẫn, tên cơ quan kế nhiệm trong sổ bộ máy cho cờ thời điểm. Hai thao tác: "Tới chỗ đó" (cuộn và bôi chọn trong bản nháp) và "Thay bằng …" (thay các chỗ khớp nguyên văn, hoàn tác được). Viện dẫn đã đối chiếu hiện thành thẻ bấm được. Danh sách tám căn cứ thu gọn, văn bản nào có trong bản nháp xếp lên trước. Gợi ý không đổi kết quả kiểm; các phép thử trùng khớp K1, K2 vẫn đạt. Phim trải nghiệm dựng lại: 2 phút, phát nhanh 1,5 lần, bốn bản nháp và hai lần trích, đoạn chờ tua còn 2,5 giây.
- **Tên mô hình (06/12):** trong sản phẩm, mô hình pilot gọi là VBHC v1 8B. Nguồn gốc không giấu: rê chuột vào chân trang hiện "Tinh chỉnh từ Qwen3-8B (Alibaba, giấy phép Apache 2.0), nén 4-bit, bộ tinh chỉnh v6, giao thức 2.1", README ghi cùng nội dung và ghi rõ mọi số đo cho "Qwen3-8B v6 + giao thức 2.1" là của VBHC v1 8B. Khi phát hành trọng số phải kèm giấy phép và ghi chú thay đổi theo Apache 2.0.
- **Phần đầu văn bản hai khối (06/12):** bản nháp của mô hình viết tên cơ quan và quốc hiệu trên cùng một dòng (dấu vết của chữ quét hai cột). Trang nay bày phần đầu thành hai khối như mẫu Nghị định 30: trái là tên cơ quan và số ký hiệu, phải là quốc hiệu, tiêu ngữ, địa danh và ngày; từng dòng sửa được. Chữ của mô hình giữ nguyên: không sửa phần đầu thì bản chốt ghép lại đúng từng ký tự bản gốc (mức sửa 0), nên các phép thử trùng khớp không đổi. Tách được 41/41 bản nháp đã công bố; không tách được thì trang hiện nguyên văn như cũ. Nút Chốt và sao chép chép thêm bản có định dạng, trong đó phần đầu là bảng hai cột để dán sang Word vẫn là hai khối.
- **Công bố bộ tinh chỉnh v6 (06/12, đầu mối quyết):** đưa `adapters.safetensors` (77,6 MB, 19.398.656 tham số) vào kho ở mo_hinh/vbhc_v1_8b, giấy phép Apache 2.0, để ai fork cũng chạy và phát triển tiếp được. Quyết định này thay phần về bộ tinh chỉnh trong quyết định 29/11 (chia sẻ riêng). Đã biết trước khi công bố: chưa có người thật kiểm thông tin cá nhân; quét 489 đầu ra đã công bố của v6 thấy 0 số điện thoại, 0 số định danh, 0 thư điện tử; mô hình có thể viết ra tên người trong văn bản công khai đã học. Bỏ đường dẫn tuyệt đối của máy huấn luyện khỏi adapter_config.json. Kho văn bản v7 vẫn chưa công bố.
- **Kiểm tệp công bố trên Mac (06/12, 23:26):** nạp bộ tinh chỉnh từ mo_hinh/vbhc_v1_8b, đầu ra trùng từng ký tự với tệp đã công bố (bản nháp 5/5, trích 5/5), 0 kết nối ra ngoài. Lượt này chậm 4 đến 8 lần so với lượt 19:27 (trung vị 205,5 giây một bản nháp so với 27,0), chưa rõ nguyên nhân, nên cổng thời gian không đạt và số thời gian của lượt này không dùng. Số đo tốc độ vẫn là của lượt 19:27 cho tới khi chạy lại trên máy rảnh. Phép thử K2 đổi sang tự xin cổng trống vì cổng 8791 trên Mac đã có chương trình khác dùng.
- **Kiểm tệp công bố, lượt sáng 07/12: ĐẠT.** Mô hình nạp từ mo_hinh/vbhc_v1_8b, bản nháp trùng 5/5, trích trùng 5/5, 0 kết nối ra ngoài, trung vị 47,8 giây một bản nháp và 7,6 giây một lần trích. Bốn trong năm bản nháp chạy đúng tốc độ lượt 19:27 hôm trước (lệch dưới 15%); riêng bài đầu sau khi nạp mất 47,8 giây thay vì 27,0, kéo trung vị lên. Lượt chậm tối 06/12 vì vậy là do máy bận, không do tệp hay mã. Ghi nhận: trung vị trên 5 bài không ổn định, chỉ dùng làm cổng; số đo tốc độ lấy từ K1 (41 bài, 25,9 giây).
- **Đưa kho v4 vào GitHub (07/12, đầu mối quyết):** chuyển các tệp phù hợp từ thư mục Drive Vong4 vào kho_v4: toàn văn (3 phần, 7 MB nén), chỉ mục, đối chiếu, loại bỏ, cần người xem. Mã băm khớp bản đã ghi ở docs/thay_doi_v4.md. Giữ lại không đưa: gói bản chụp nguyên trang nguồn goi_snap_v4, vì chưa qua bước che thông tin cá nhân. Thư mục Drive giữ nguyên, vẫn riêng tư. Quét trước khi đưa: 16 chuỗi dạng số điện thoại và 4 dãy 12 số trong trường văn bản, đọc từng chỗ thì là chữ OCR nhiễu, số bảng biểu, mã doanh nghiệp, và 3 số điện thoại của cơ quan hoặc người phát ngôn cơ quan in trong văn bản công khai; không thấy số của người dân. Vẫn chưa có người thật kiểm.

## QĐ-19 · Chiến lược xuyên suốt: mô hình nhỏ, cổng kiểm do AI đảm nhiệm

- **Ngày:** 08/12/2026 · **Người quyết:** Nguyễn Cảnh Lâm
- **Chốt:**
  1. **Quy mô:** dự án làm mô hình nhỏ chạy trong máy người dùng và làm thật tốt ở cỡ đó. Không so sánh với mô hình khác loại (mô hình trung tâm dữ liệu cỡ trăm tỷ tham số). Bỏ hướng nâng lên 26 tỷ tham số nêu ngày 07/12. So sánh trong cùng cỡ vẫn làm.
  2. **Con người chỉ ở ba điểm:** giám sát dữ liệu đầu vào và định hướng; đặt tiêu chuẩn rõ ràng; nghiệm thu đầu ra. Mọi công đoạn còn lại giao cho AI: thiết kế, chia việc, tạo agent xử lý, phản biện, chọn phương án.
  3. **Mọi cổng kiểm trước đây chờ người thật nay do AI đảm nhiệm:** chấm nội dung, kiểm thông tin cá nhân, soát lỗi lọt bộ kiểm. Thay phần "AI không đóng vai người chấm" của kế hoạch K3 và điều kiện "chờ người thật kiểm" của các quyết định 29/11, 06/12, 07/12.
- **Điều kiện vận hành để cổng AI đáng tin (do Claude đặt, cùng nguyên tắc với engine refinery: cổng chưa chứng minh là cắn thì chưa tin):**
  1. Cổng nào cũng phải có răng: trước khi dùng, cài lỗi giả vào mẫu và đo tỷ lệ cổng bắt được. Ngưỡng đặt sau khi đo thử trên dữ liệu thật, không đặt trước.
  2. Agent chấm độc lập với agent làm: không thấy quá trình làm, chấm mù, không biết bài của hệ nào.
  3. Chỗ nào kiểm tất định được thì kiểm tất định; AI chấm chỉ dùng cho phần còn lại.
  4. Quyết định lớn có một agent phản biện riêng trước khi chọn.
  5. Ghi nhãn đúng sự thật: kết quả do AI chấm thì ghi "AI chấm" kèm số đo của cổng. Không ghi là người chấm.
- **Không thuộc diện cổng kiểm, giữ nguyên:** người dùng thật trong K3 là nguồn dữ liệu đầu vào (mức họ sửa bản nháp), không phải người gác cổng. Việc công bố dữ liệu ra ngoài là nghiệm thu đầu ra, do đầu mối quyết.
- **Rủi ro đã biết, ghi lại:** AI chấm cùng họ với AI làm có thể chung điểm mù (đã ghi ở M4–M5). Ba lần cổng AI của dự án đã lọt lỗi (ngưỡng M8.5a đặt khi chưa đo, mô hình giả không bắt lỗi luồng ở K2, khẳng định Rà thể thức 95,7 trước khi đo trên văn bản thật), cả ba đều do cổng chưa được thử răng.

## QĐ-20 · Vòng nghiên cứu và phản biện đầu tiên theo QĐ-19; phương án làm tốt mô hình nhỏ
- **Ngày:** 08/12/2026. **Người giao:** đầu mối ("toàn quyền khởi động quy trình cào lọc tìm kiếm dữ liệu các nguồn và phương pháp tốt nhất… phản biện so sánh đối chiếu bằng các agent chuyên môn mà bạn tự phân vai").
- **Cách làm:** sáu agent AI nghiên cứu độc lập (mô hình gốc, phương pháp huấn luyện, dữ liệu và đầu vào, tra cứu, đánh giá và cổng AI, chạy trong máy) → Claude tổng hợp bản nháp → hai agent AI phản biện không tham gia viết nháp (kiểm chứng nguồn; người dùng và chi phí) → Claude chốt. Không có người chấm ở bất kỳ bước nào. Tài liệu: `docs/phuong_an_qd20.md`.
- **Đo trong kho (chạy lại được):**
  1. Thử răng bộ che thông tin cá nhân của kho: bắt 55,2% trên 1.080 thông tin giả cài vào văn bản thật (`scripts/thu_rang_pii.py`). Cổng này trước đây chưa từng được thử răng.
  2. Lớp luật bổ sung `scripts/che_bo_sung.py` nâng lên 91,9% trên cùng bộ cài, nhưng con số này không độc lập (luật viết sau khi nhìn bộ cài). Trên bộ cài ĐỘC LẬP do một agent khác viết, không được đọc mã (160 câu cài, 60 đối chứng): bộ che của kho bắt 33,1%, thêm lớp bổ sung 55,6% (Wilson 95%: 47,9–63,1), đối chứng 60/60 còn nguyên (`ket_qua/thu_rang/pii_doc_lap.json`). Kết luận: luật viết tay không đủ; cần lớp mô hình và một bộ cài độc lập mới để nghiệm thu. Corpus v7 không công bố trước khi cổng đạt cận dưới Wilson 95% từng nhóm.
  3. Độ phủ chỉ mục viện dẫn: 43,2% viện dẫn quy phạm trong văn bản thật của 41 đề không có trong chỉ mục (`scripts/do_do_phu_chi_muc.py`). Điểm yếu "căn cứ đúng chỗ" chủ yếu là thiếu văn bản, không phải xếp hạng kém.
- **Đã sửa ngay:** kho v4 công bố có 7 văn bản để ngày sinh cạnh họ tên trong bảng nhân sự; đã thay 35 ngày sinh bằng `[NGÀY SINH]`, cập nhật mã băm. Bộ đề dựng lại từ kho vẫn đúng từng byte. Bản cũ còn trong lịch sử Git.
- **Chốt phương án (chi tiết trong tài liệu):** hai tuyến song song. Tuyến sản phẩm: chữ hiện dần, xuất .docx đúng thể thức, bắt đầu từ văn bản cũ hoặc văn bản đến, kiểm thể thức tệp tự soạn, hồ sơ cho bộ phận CNTT, đo GGUF trên Windows không GPU làm cổng. Tuyến mô hình: (A) thước đo công ròng có đối chứng dán khuôn, bộ đề khoảng 200; (B) ba phép thử không huấn luyện về đầu vào, độ phủ tra cứu, mô hình gốc từ 9B trở xuống; (C) huấn luyện trên GPU thuê, lượt 0 giữ nguyên cấu hình cũ nhưng học hết dữ liệu, sau đó đổi từng yếu tố một.
- **Bỏ hoặc hoãn:** biến thể LoRA, tinh chỉnh toàn bộ, ColBERT/SPLADE, tra cứu nhiều vòng, speculative decoding, tranh luận nhiều agent cùng họ, GRPO, mô hình trên khoảng 9B.
- **Làm rõ luật 1 của QĐ-19 sau phản biện:** ngưỡng NGHIỆM THU của một cổng (ví dụ bắt từ 90% lỗi cài, báo nhầm không quá 10%) đặt trước khi đo, để phép thử có thể thất bại. Điểm cắt VẬN HÀNH bên trong cổng thì đặt sau khi đo. Lỗi M8.5a là lẫn hai thứ này.
- **Điều Claude đã sai trong vòng này, ghi lại:** xếp việc vá kho công bố vào đợt một tuần thay vì làm ngay; thiết kế phép thử "thêm ý chính" không thể thất bại; đo trên máy của người làm thay vì máy của người dùng; trước đó từng đề xuất RL và tra cứu nhiều vòng làm việc đầu tiên mà chưa có bằng chứng.
- **Chờ đầu mối (ba điểm của con người):** tiêu chuẩn che biển số xe và số di động cạnh tên cơ quan, có xoá bản cũ khỏi lịch sử Git không; người dùng thử là ai, máy gì; duyệt chi thuê GPU ước 40–150 USD.

## QĐ-21 · Triển khai đợt 1 của QĐ-20: chỉ mục mở rộng, thước công ròng, cổng thông tin cá nhân thử mù
- **Ngày:** 08/12/2026. **Người giao:** đầu mối ("Triển khai chuẩn theo yêu cầu"). Không coi là duyệt chi GPU hay xoá lịch sử Git.
- **M11 chỉ mục mở rộng:** thêm văn bản quy phạm trung ương từ vbpl.vn (CC BY 4.0, ghi trong LICENSE-DATA.md). Độ phủ 75,3% → 98,7%; tra đúng trong 8 gợi ý 36,4% → 61,0% (41 đề), 23,7% → 36,8% (20 văn bản mới). Bật bằng biến môi trường, mặc định giữ nguyên hành vi cũ (đã kiểm trùng từng byte). Đo đầu-cuối trên Mac chờ chạy; cổng đặt trước trong `scripts/m11_cham.py`.
- **Thước công ròng:** mô hình 0,817; dán khuôn 0,977; văn bản cũ gần nhất 0,596. Mô hình thua cách làm quen thuộc của văn thư nếu xoá rẻ hơn nửa công gõ. Không kết luận được khi chưa có số đo công xoá; ưu tiên tính năng bắt đầu từ văn bản cũ và nhánh đầu vào "văn bản cũ + một dòng thay đổi".
- **Cổng thông tin cá nhân:** ba tầng (luật kho, luật bổ sung, mô hình OpenMed-PII-Vietnamese-BigMed 278M Apache-2.0 + luật lọc). Đóng băng ở ce01f55 rồi mới thử bộ cài mù 240 câu: 75,8% (Wilson 70,0–80,8), che nhầm 6/80. Trên bộ đã chỉnh là 100%. Chưa đạt ngưỡng; corpus v7 không công bố. Bộ mù thứ hai thành bộ dò; vòng sau cần bộ mù thứ ba.
- **Kỷ luật đã giữ:** bộ cài mù do agent không đọc mã viết; người chỉnh luật không mở bộ mù trước khi đóng băng; mã băm tệp lúc đóng băng ghi trong commit.

## QĐ-22 · M11 đo đầu-cuối: chỉ mục mở rộng nâng căn cứ đúng chỗ; sửa một lỗi chấm nhầm của bộ kiểm
- **Ngày:** 08/12/2026. Chạy trên Mac 10:09–10:52, chấm trên máy (tệp đầu ra ở `~/Documents/vbhc-ketqua/m11/`, mã băm trong `ket_qua/m11/bang_m11.md`).
- **Kết quả (VBHC v1 8B, cùng mô hình, chỉ đổi bộ tra cứu):** 41 đề: căn cứ đúng chỗ 52,6% → 71,1%, phủ 13,0% → 35,1%, bài sạch 82,9% → 90,2%, điểm T1 97,4 → 97,8. 20 văn bản mới: căn cứ đúng chỗ 0% → 50,0%, phủ 0% → 13,2%, bài sạch giữ 65,0%.
- **Cổng đặt trước:** theo bộ kiểm gốc KHÔNG ĐẠT, trượt một tiêu chí vì một viện dẫn đúng (168/2024/NĐ-CP) bị bộ kiểm chấm nhầm. Phán quyết gốc giữ nguyên trong hồ sơ.
- **Sửa bộ kiểm** `kiem_trung_thuc.kiem_trich_dan`: cụm "và/cùng các văn bản…" sau viện dẫn không còn bị coi là mô tả nội dung. Thử răng trước khi dùng: 7/1.556 bản nháp cũ đổi kết quả, đều đúng dạng đã sửa; khả năng bắt trích yếu sai không giảm (8/10 cả hai bản); báo nhầm trên viện dẫn đúng 3/8 → 0/8. Với bộ kiểm đã sửa, M11 ĐẠT mọi tiêu chí.
- **Số liệu cũ:** các bảng đã công bố trước 08/12 chấm bằng bộ kiểm cũ, không chấm lại. 7 bản nháp cũ đổi kết quả đều thuộc mô hình gốc và v4, không thuộc v6 đã công bố.
- **Chưa làm:** bàn soạn thảo vẫn dùng chỉ mục cũ, vì phép kiểm K2 đối chiếu từng ký tự với tệp v6 đã công bố. Bật chỉ mục mở rộng cho bàn soạn thảo cần đặt lại mốc K2 và một lượt chạy Mac. Tệp đầu ra M11 chưa vào kho Git (kênh chuyển tệp từ máy về bị chặn với tệp này); lượt chạy Mac sau sẽ tự đẩy kết quả.
- **Theo dõi:** một bài lặp trên 20 văn bản mới ở cấu hình mở rộng.

## QĐ-23 · Triển khai đợt 2: bàn soạn thảo theo phương án, bộ đề mở rộng 153 đề
- **Ngày:** 08/12/2026. **Người giao:** đầu mối ("Tiếp tục triển khai theo kế hoạch").
- **Bàn soạn thảo, mặc định mới:**
  1. Sổ nhật ký **tắt**; bật bằng `--nhat-ky` (đợt dùng thử K3). Khi bật, sổ nằm ở thư mục dữ liệu ứng dụng (macOS `~/Library/Application Support/VBHC/`), không ở Documents; máy chủ cảnh báo nếu thư mục nằm trong vùng đồng bộ đám mây (iCloud, OneDrive, Google Drive, Dropbox).
  2. Tra cứu bằng **chỉ mục mở rộng** (đúng điều kiện đã qua cổng ở QĐ-22). `--tra-cuu cu` giữ điều kiện cũ cho phép thử trùng khớp với tệp v6 đã công bố.
  3. **Chữ hiện dần** khi mô hình viết (chỉ đọc chuỗi đang sinh, không đổi đầu ra).
  4. **Tải .docx** đúng thể thức NĐ 30 (A4, lề, Times New Roman, phần đầu và phần cuối hai cột), dựng tất định bằng thư viện chuẩn. Kiểm: 41/41 bản nháp đã công bố xuất ra không mất ký tự nào (trừ đường gạch trang trí thay bằng đường kẻ); xem bằng mắt 4 trang in.
  5. Ô **Từ văn bản cũ**: dán văn bản cũ, máy thay số, ngày, trích yếu và gắn cờ ngày tháng cũ, số cũ, căn cứ hết hiệu lực tại ngày mới (theo vbpl.vn), tên cơ quan, địa danh không còn đúng, cộng luật thể thức. Không mô hình. Kiểm: trên 40 bản sạch thay đủ số, ngày, trích yếu 40/40; trên 29 văn bản OCR thật thay được số 23, ngày 21, trích yếu 21 (phần đầu OCR nhiễu không nhận ra ở 16).
- **Phép kiểm K2 không mô hình:** 14 → 19 tiêu chí, đều đạt. Hai tiêu chí mới (nhật ký tắt, chỉ mục mở rộng) đã thử răng bằng lỗi cài: cả hai bắt được.
- **Bộ đề mở rộng (M12):** 153 đề T1 từ kho công khai, mọi cụm giữ ngoài đạt lọc, một văn bản mỗi cụm, không văn bản nào thuộc tập huấn luyện hay thẩm định của v6. Kế hoạch ghi khoảng 200; không lấy thêm từ phía thẩm định vì đã dùng chọn điểm dừng v6. Bộ lọc nới so với 41 đề (bỏ điều kiện không lỗi thể thức, OCR từ 85, độ dài 800–9.000). Ước độ nhạy: chênh công ròng phát hiện được khoảng 0,04 (41 đề: 0,08), tính từ độ lệch chuẩn hiệu ghép cặp đo được 0,182.
- **Mốc không mô hình trên M12:** dán khuôn 0,976; văn bản cũ gần nhất 0,711 (82 đề có văn bản cũ cùng loại, cùng cơ quan).
- **Chờ Mac** (`scripts/chay_m12_mac.sh`, khoảng 2 giờ): K2 mô hình thật với cấu hình mới, mốc VBHC v1 8B trên 153 đề, tự đẩy kết quả và tệp đầu ra M11 lên kho.
- **Biết mà chưa sửa:** cờ "tỉnh cũ" bắn với Bắc Ninh ở văn bản sau 01/7/2025 (tên tỉnh mới giữ tên Bắc Ninh); cờ này dùng chung cho bản nháp mô hình, cần sửa ở sổ bộ máy.

## QĐ-24 · Kết quả Mac đợt 2; mốc trên bộ đề 153 đề; đính chính đối chứng "văn bản cũ"
- **Ngày:** 08/12/2026. Mac chạy 11:20–12:27, tự đẩy kết quả (commit 9bd9fe6). Tệp đầu ra M11 đã vào kho, mã băm khớp `ket_qua/m11/bang_m11.md`.
- **K2 mô hình thật, cấu hình mới: ĐẠT.** 5/5 bản nháp qua bàn soạn thảo trùng từng ký tự lượt M11; 5/5 lần trích trùng tệp đã công bố; chữ hiện dần ở 5/5 bản nháp, chữ đầu hiện sau trung vị 2,9 giây; bản nháp trung vị 27,1 giây; 0 kết nối ra ngoài. Máy chủ cảnh báo đúng khi thư mục thử nằm trong Documents.
- **Mốc VBHC v1 8B trên 153 đề (chỉ mục mở rộng, giao thức 2.1):** bài sạch 92,2%; viện dẫn sai 0,0 mỗi bài; căn cứ đúng chỗ 44,6%; phủ 22,8%; bài lặp 0%. Căn cứ đúng chỗ thấp hơn nhiều so với 71,1% trên 41 đề: con số trên 41 đề lạc quan, mốc để so từ nay là 153 đề.
- **Đính chính:** đối chứng "văn bản cũ gần nhất" trong `scripts/do_cong_rong.py` lấy mã cơ quan sai với công văn (lấy phần sau dấu gạch của "1721/VPCP-KTTH"), nên mọi đề công văn bị loại khỏi đối chứng. Số ở QĐ-21 (văn bản cũ 0,596 trên 30 đề, mô hình thua 27/30) và mốc không mô hình ở QĐ-23 (0,711 trên 82 đề) sai vì thiếu công văn. Đã sửa (lấy mã cơ quan từ kho theo docid). Số đúng:
  - 41 đề (40 có văn bản cũ): mô hình 0,807; văn bản cũ 0,627; dán khuôn 0,971. Mô hình hơn văn bản cũ ở 4/40 đề.
  - 153 đề (150 có văn bản cũ): mô hình 0,763 (khoảng 90%: 0,746–0,781); văn bản cũ 0,676 (0,655–0,698); dán khuôn 0,956. Mô hình hơn văn bản cũ ở 38/150 đề, chênh ghép cặp −0,086 (−0,104 đến −0,069). Theo loại: công văn 0,680 so với 0,635 (mô hình hơn 27/68); công điện 0,839/0,735 (4/26); thông báo 0,847/0,750 (7/44); quyết định 0,759/0,517 (0/12).
- **Kết luận không đổi hướng:** tính riêng công gõ, lấy văn bản cũ ra sửa vẫn đỡ việc hơn bản nháp mô hình. Khoảng cách nhỏ nhất ở công văn. Ô "Từ văn bản cũ" (QĐ-23) và nhánh đầu vào "văn bản cũ cộng một dòng thay đổi" vẫn là việc nên thử trước khi huấn luyện lại.

## QĐ-25 · Che biển số xe; đưa tệp mang văn bản kho v7 ra khỏi kho công khai
- **Ngày:** 08/12/2026. **Người giao:** đầu mối ("Che biển số xe").
- **Che biển số:** thay 32 biển số trong 18 văn bản của kho v4 bằng `[BIỂN SỐ]` (luật `BIEN_SO` của `scripts/che_bo_sung.py`). Mã băm toàn văn mới `70d4b02b…`, bản trước `650ad29d…` còn trong lịch sử. Bộ đề dựng lại từ kho đã vá: đổi T1-0036, T1-0037 (đáp án), T2-0070, T3-0116 (lời yêu cầu) của `m3/` và một đáp án của `m12/`; số đo trên 41 đề và 153 đề không đổi ở độ chính xác đã báo. Cũng che trong các tệp huấn luyện đã công bố (`m3`, `m6`, `m6b`, `m7`, `m7b`, `m8_3000`, `m8_6000`) và `m1/bo_cai_loi_giu_rieng_7.json`. Quét lại mọi tệp đang theo dõi: 0 biển số còn lại.
- **Hệ quả về nguồn gốc:** các bộ tinh chỉnh v4–v7 (gồm v6 đã công bố) học trên bản tệp trước khi che; bản đó còn nguyên trong lịch sử Git. Phép kiểm tái lập bước 6–9 dựng từ kho riêng chưa che sẽ lệch ở đúng các dòng có biển số.
- **Phát hiện khi quét: tệp mang văn bản kho v7 đã nằm công khai từ 27/11.** `m8b_6000/` và `m8c_6000/` (tập huấn luyện v7b, v7c) chứa nguyên đoạn của văn bản chỉ có ở kho v7 (đo trên mẫu 200 văn bản: 52 và 104 văn bản có đoạn trùng nguyên văn; tập v6 và tập dựng từ kho v4 chỉ 6–9, mức trùng đoạn mẫu chung). `m9/dap_an_moi.jsonl` chứa toàn văn 20 văn bản v7 mới nhất. Điều này trái với quyết định giữ kho v7 riêng (ghi ở mục đóng gói v0.2-pilot và README), và phần chữ đó mới qua bộ che cũ (bắt 33,1% trên bộ cài mù, QĐ-21).
- **Đã làm (đảo ngược được):** bỏ theo dõi năm tệp đó (`git rm --cached`), thêm vào `.gitignore`; tệp vẫn ở máy làm việc. Bản sao lấy về sau commit này không còn các tệp đó; các bản clone cũ và lịch sử Git vẫn còn. `scripts/m11_cham.py` và `m11_chi_muc_mo_rong.py` bỏ qua bộ 20 văn bản mới khi không có đáp án.
- **Chờ đầu mối (không đảo ngược được):** có viết lại lịch sử Git để xoá hẳn các tệp này và bản kho v4 trước khi che khỏi mọi commit cũ không. Việc này đổi mã mọi commit, làm hỏng các liên kết đã chia sẻ theo mã commit và mọi bản fork.
- **Bài học cho cổng:** "không công bố kho v7" chỉ được giữ ở cấp kho toàn văn, không được kiểm ở cấp tệp phái sinh (tập huấn luyện, đáp án). Từ nay mọi tệp sắp đưa lên kho phải qua phép quét văn bản chỉ có ở v7 cộng cổng thông tin cá nhân.

## QĐ-26 · Che họ tên người khiếu nại bị bỏ lọt (tn-73655)

- **Ngày:** 08/12/2026. **Ai phát hiện:** tác tử viết hồ sơ việc cho mô phỏng K3. Khi chép trích yếu M12-0097, tác tử tự che tên và báo lại. Người không phải đọc lại.
- **Lỗi:** văn bản tn-73655 (2727/QĐ-UBND, Thái Nguyên) để nguyên họ tên một công dân khiếu nại ở trích yếu và hai chỗ trong thân văn bản. Bộ che kho dựa vào chữ "ông/bà" đứng trước tên. Chỗ này viết "khiếu nại của <tên>" và "đối thoại với <tên>", không có "ông/bà", nên tên lọt.
- **Phạm vi đã quét:** (1) mẫu "khiếu nại/tố cáo/kiến nghị/phản ánh/đơn/tranh chấp + của/đối với + tên", phân biệt hoa thường, loại tổ chức (Đoàn, Ủy ban, địa danh); (2) mẫu rộng hơn "với/của/cho/và/bị/đơn + họ Việt + 1–3 âm tiết viết hoa, không có chức danh đứng trước" trên 539 văn bản có dấu hiệu công dân. Mẫu (1) chỉ trúng tn-73655. Mẫu (2) trúng 30 chỗ, đọc từng chỗ thì đều là tổ chức hoặc địa danh ("Đoàn đại biểu Quốc hội", "Thái Thụy", "Ngô Quyền"). Kết luận: lỗi đơn lẻ, không thành lớp. Đây là kết luận của phép quét theo mẫu, không phải bằng chứng kho sạch. Cổng che vẫn ở mức 75,8% trên bộ cài mù 2 (QĐ-24).
- **Đã sửa (thay đúng chuỗi tên bằng `[HỌ TÊN]`):** kho v4 toàn văn (SHA-256 mới `3fb55ad2…7b4596d`, trước đó `70d4b02b…3fef7224`), chỉ mục văn bản v4, `m3/test_de.jsonl` (một đề T2), `m12/de.jsonl`, `m12/dap_an.jsonl`, `m1/bo_cai_loi_20.json`, hai tệp đầu ra máy `ket_qua/m12/p2{0,1}_v6_m11.jsonl`. Dựng lại m3 và m12 từ kho mới thì kết quả trùng từng byte với bản đã vá, chỉ khác đúng chuỗi tên. Bộ dựng giữ tn-73655 trong vùng chọn qua biến `CHE_SAU`, để bộ đề không bị xáo.
- **Ảnh hưởng điểm:** không có. Tên nằm ở trích yếu đầu vào, không nằm trong phần chấm (số, ngày, căn cứ, thể thức). Điểm đã công bố giữ nguyên.
- **Còn lại:** tên vẫn còn trong lịch sử Git, cùng nhóm với việc viết lại lịch sử đang chờ đầu mối quyết (QĐ-25).

## QĐ-27 · K3 mô phỏng (AI): năm vai dùng thử 30 việc; sửa ngay lỗi nặng nhất

- **Ngày:** 08/12/2026. **Đầu mối yêu cầu:** "người dùng thử chưa có ngay, bạn vẫn đóng vai với agents mô phỏng thật tối đa người dùng thử".
- **Làm gì:** năm tác tử AI đóng năm vai chuyên viên. Mỗi vai làm 6 việc của bộ m12 trên giao diện thật (Playwright). Máy phát lại bản nháp thật của v1 8B. Hồ sơ việc do một tác tử độc lập viết, không chép văn bản thật. Chấm tất định so với văn bản thật. Chi tiết và giới hạn ở `docs/k3_mo_phong.md`. Nhãn: **mô phỏng (AI)**. Mục này không thay cổng K3 với người thật.
- **Kết quả:**
  - Vai chọn văn bản cũ làm điểm bắt đầu 26/30 lần.
  - Trên 17 việc vai thử cả hai điểm bắt đầu, bản nháp máy thiếu nhiều chữ của văn bản thật hơn: trung vị 0,863 so với 0,767, bản nháp tốt hơn ở 2/17 việc. Kết quả này cùng chiều với QĐ-24.
  - Thời gian vai tự ước giảm 5%. Đây là số tự ước, không trích làm bằng chứng năng suất.
  - Cả năm vai cùng nêu một lỗi nặng nhất: máy báo "không thấy lỗi" trên bản sai nặng (11/19 bản nháp trong mô phỏng).
- **Đã sửa:**
  - xuất .docx in đậm, căn giữa cả thân bài cho thông báo, công điện, quyết định;
  - ba cờ tất định mới: Chỗ trống, Chưa xong, Máy tự thêm. Cờ Máy tự thêm đúng 90% trên 153 bản nháp m12. Phát lại 19 bản nháp, số bản báo sạch từ 11 xuống 0;
  - nhãn "đối chiếu đúng" đổi thành "có trong chỉ mục" và nói rõ máy không kiểm được gì;
  - thay trích yếu làm mất "Kính gửi:";
  - mã thô cap_huyen.

  Thêm hai phép thử có răng: `scripts/thu/thu_rang_docx.py` và `scripts/thu/thu_rang_k3mp.py`. Cả hai trượt trên bản trước sửa. Các kiểm K1 phần máy chứa, K2 mô hình giả và K3 bộ tổng hợp đều đạt. `sach` vẫn chỉ tính bốn nhóm cờ của bộ kiểm trung thực để trùng đường chấm. Sửa luôn một dòng bị gộp trong `thu_rang_kiem_noi_dung.py` làm phép thử đó không chạy được.
- **Hướng sản phẩm rút ra (chờ đầu mối nghiệm thu):**
  - Ưu tiên ô Từ văn bản cũ: dọn OCR trước khi thay; cờ cho thực thể và cơ quan, địa danh đã đổi sau 2025.
  - Thêm nhánh đầu vào "ý chỉ đạo, ghi chép cuộc họp" cho Soạn nháp, trước khi mở rộng ô này.
- **Không đổi:** điểm VBHC-Bench đã công bố; đường chấm; bản nháp mô hình.

## QĐ-28 · Ô Từ văn bản cũ chịu lỗi bản quét, cờ việc cũ và bộ máy 2025; ô ý chỉ đạo thử nghiệm cho Soạn nháp

- **Ngày:** 08/12/2026. **Đầu mối duyệt hướng:** "Được, triển khai". Hướng đã duyệt là ưu tiên ô Từ văn bản cũ, rồi thêm ô ý chỉ đạo cho Soạn nháp (QĐ-27).
- **Ô Từ văn bản cũ, phần đầu.**
  - Đã sửa:
    - bỏ dòng rác của bản quét ở vùng phần đầu (dấu "công văn đến", dòng toàn chấm, dấu chữ ký số "Cơ quan: …", dòng lạ trên quốc hiệu) và gắn cờ báo đã bỏ bao nhiêu dòng;
    - nhận dòng số khi chữ "Số" hoặc chữ số bị méo (Só, §317, 33{ /) hay mất hẳn chữ "Số";
    - nhận ngày tháng bị dính chữ;
    - nhận trích yếu V/v bị méo (V/y, V/w, VW) và trích yếu bị ngắt qua dòng trống;
    - giữ ngày tháng hoặc "Kính gửi" dính cùng dòng V/v.
  - Đo trên 150 đề m12 có văn bản cũ gần nhất (`scripts/do_van_ban_cu.py`, `ket_qua/m12/van_ban_cu_qd28.json`): thay được số từ 119 lên 143/150, ngày từ 115 lên 147/150, trích yếu từ 96 lên 120/150. Số từ của văn bản cũ bị xoá khi thay: trung vị 11, lớn nhất 38, đã đọc các ca lớn nhất.
  - Phát lại 30 việc K3 mô phỏng: thay đủ cả ba phần từ 11 lên 23/30.
  - Công ròng trung bình gần như không đổi (0,714 thành 0,712). Phần đầu chỉ là vài chữ; công sức chính vẫn nằm ở thân bài.
  - Lỗi tìm thấy khi làm: dải `à-ỹ` trong regex của Python lẫn cả chữ hoa có dấu ("Ủ", "Ở"…), nên phép "chữ đầu viết thường" sai. Ở đây đã sửa bằng `str.islower`. Các mẫu khác trong kho dùng dải này cần rà lại; đó là việc riêng, chưa làm.
- **Cờ.**
  - Ngày cũ: chỉ lấy ngày trong khoảng ±400 ngày quanh ngày của văn bản cũ, bỏ ngày đứng sau tên luật hoặc số hiệu văn bản quy phạm, bỏ ngày đã có trong trích yếu mới. Cờ riêng cho ngày méo chữ.
  - Cờ mới "Việc cũ": tên doanh nghiệp, dự án, diện tích, phiên họp không có trong trích yếu mới.
  - Cờ mới "Bộ máy 2025": các sở đã sáp nhập từ 01/03/2025 và Cục Thuế tỉnh; cấp huyện, quận, thị xã, thành phố thuộc tỉnh từ 01/07/2025. Sổ có nguồn là `sot/so_tinh_2025.json` (Nghị định 45/2025/NĐ-CP, 150/2025/NĐ-CP, Quyết định 1376/QĐ-CT). Cơ quan kế thừa ghi "thường là", vì từng tỉnh có quyết định riêng.
  - Cờ mới "đã có luật mới cùng tên": "Luật X ngày …" mà chỉ mục mở rộng có luật X ban hành sau ngày đó và không sau ngày văn bản. Cờ này bắt được Luật Đất đai 2013 và Luật Tổ chức CQĐP 2015, hai luật mà chỉ mục cũ không bắt vì thiếu ngày hết hiệu lực hoặc trùng khoá số.
  - Ba nhóm cờ mới dùng cho cả hai ô và không thuộc bốn nhóm của bộ kiểm trung thực.
  - Đo trên 150 đề, xấp xỉ bằng tỷ lệ cờ trỏ vào chuỗi thật sự phải đổi: ngày cũ 285/329 (87%; trước sửa 169/212, 80%), việc cũ 109/124, bộ máy 12/15, hết hiệu lực 11/13.
  - Số cờ mỗi bản tăng từ 3,1 lên 4,9. Cờ trúng hơn nhưng nhiều hơn. Nếu người dùng thật thấy nhiễu thì phải gộp hoặc xếp hạng cờ.
- **Ô ý chỉ đạo (thử nghiệm).**
  - Ô tuỳ chọn, tối đa 3.000 ký tự. Khi có nội dung, khối ý chỉ đạo được chèn trước câu lệnh cuối của lời yêu cầu. Để trống thì lời yêu cầu trùng từng ký tự bản cũ (K1 đạt).
  - Cờ mới "Bỏ sót ý": số liệu, ngày tháng, cơ quan có trong ý chỉ đạo mà bản nháp không có. Cờ "Máy tự thêm" coi ý chỉ đạo là đầu vào.
  - v6 chưa từng học dạng lời yêu cầu này. Vì vậy ô mang nhãn "thử nghiệm", và có cảnh báo hiện trên trang.
  - **Cổng đặt trước khi chạy** (`scripts/m13_y_chi_dao.py`, chạy trên Mac): 30 việc K3, mỗi việc soạn không và có ý chỉ đạo. ĐẠT khi:
    1. tỷ lệ thiếu so với văn bản thật giảm, trung vị của hiệu ≤ −0,05 và bản có ý chỉ đạo tốt hơn ở ít nhất 20/30 việc;
    2. trung vị số cờ "Máy tự thêm" không tăng;
    3. số bản "Chưa xong" không tăng quá 3.
  - Ý chỉ đạo lấy từ hồ sơ do tác tử AI viết từ văn bản thật, nên kết quả lạc quan. ĐẠT thì đầu mối quyết có bỏ nhãn thử nghiệm không. KHÔNG ĐẠT thì giữ nhãn, và lấy số đo này làm căn cứ dạy v8.
- **Kiểm:**
  - K1 phần máy chứa, K2 mô hình giả, K3 bộ tổng hợp: ĐẠT.
  - `scripts/thu/thu_rang_k3mp.py` thêm hai phần (QĐ-28, ý chỉ đạo). Cả hai trượt trên bản trước sửa.
  - `thu_rang_docx.py`, `thu_rang_kiem_noi_dung.py`, `thu_rang_pii.py`: không đổi kết quả.

## QĐ-29 · Kết quả M13: ô ý chỉ đạo KHÔNG ĐẠT cổng; giữ nhãn thử nghiệm

- **Ngày:** 08/12/2026. **Chạy trên Mac:** 30 việc K3, mỗi việc soạn hai lần (không và có ý chỉ đạo), commit 1aaa22d. Chấm lại trên máy chứa cho ra cùng số (`ket_qua/m13/bang.{json,md}`).
- **Kết quả theo cổng đặt trước (QĐ-28):**
  1. Tỷ lệ thiếu so với văn bản thật: trung vị từ 0,786 xuống 0,733. Hiệu trung vị −0,031, khoảng 90% bootstrap từ −0,044 đến −0,015. Bản có ý chỉ đạo tốt hơn ở 21/30 việc. Ngưỡng là −0,05 nên điều kiện này **trượt**: cải thiện có thật nhưng nhỏ hơn mức đã đặt.
  2. Cờ "Máy tự thêm": trung vị từ 1 xuống 0; tổng 29 cờ xuống 14. Giảm ở công văn, thông báo, công điện; quyết định cá biệt 6 lên 7. **Đạt.**
  3. Bản bị cắt (cờ "Chưa xong"): 8 xuống 6. **Đạt.**
- **Kết luận: KHÔNG ĐẠT.** Không hạ ngưỡng sau khi đã thấy số. Ô vẫn mang nhãn "thử nghiệm" trên trang.
- **Đọc kết quả:**
  - Lợi ích rõ nhất là máy bịa ít hơn khi có ý chỉ đạo, chứ không phải bản nháp sát văn bản thật hơn.
  - Bản có ý chỉ đạo dài hơn khoảng 15% số từ. Thước "thiếu" chỉ đếm chữ của văn bản thật bị thiếu, nên bản dài dễ được lợi. Mức cải thiện −0,031 vì vậy có thể còn nhỏ hơn thực tế.
  - Ý chỉ đạo lấy từ hồ sơ do AI viết từ văn bản thật, nên với ghi chép của người thật, kết quả có thể kém hơn.
  - Cờ "Bỏ sót ý": trung vị 3 chỗ mỗi bản. Máy chưa đưa đủ số liệu, cơ quan có trong ý chỉ đạo.
- **Hướng tiếp (chờ đầu mối):** v6 chưa học dạng lời yêu cầu có ý chỉ đạo. Muốn bản nháp sát hơn thì phải dạy v8 bằng cặp (ý chỉ đạo → văn bản), và việc đó cần GPU (đang chờ quyết định thuê). Trước đó, ô vẫn để dùng thử với nhãn thử nghiệm, vì nó làm giảm bịa.

## QĐ-30 · Không huấn luyện v8; nâng tối đa v6 bằng cách đổi lúc suy luận (M14, cổng đặt trước)

- **Ngày:** 08/12/2026. **Đầu mối:** "Tạm thời không huấn luyện V8, tập trung vào nâng cấp tối đa khả năng của phiên bản hiện tại." Việc thuê GPU và dạy v8 hoãn lại.
- **Ba cách thử, đều không đổi trọng số v6.** Lựa chọn mặc định tắt; tắt hết thì bản nháp trùng từng ký tự bản cũ (K1 đạt, K2 trên Mac sẽ kiểm lại):
  1. *Viết tiếp phần cuối* (kt): 32/153 bản nháp m12 không có "Nơi nhận". Phần lớn là do bộ chặn lặp cắt khi mô hình bắt đầu lặp đoạn. Bản nào thiếu thì cho mô hình viết tiếp từ "Nơi nhận:" (tối đa 260 token).
  2. *Văn bản mẫu* (vd): đưa vào lời yêu cầu thân của một văn bản cùng loại, cùng cơ quan, ban hành trước, trích yếu gần nhất (tối đa 1.500 ký tự). Văn bản mẫu chỉ lấy từ tập huấn luyện của kho v4 công khai (`scripts/vi_du.py`).
     - Đã kiểm: không văn bản mẫu nào là bản gần trùng của đáp án.
     - Ba văn bản mẫu của tập chọn có tỷ lệ thiếu so với đáp án dưới 0,5, vì là văn bản định kỳ cùng khuôn. Sản phẩm thật cũng sẽ dùng đúng loại văn bản cũ như vậy.
  3. *Ba ứng viên* (n3): giữ bản giải mã tham lam như cũ, thêm hai bản lấy mẫu (nhiệt độ 0,7, hạt giống cố định). Chọn bản có điểm phạt cờ tất định thấp nhất (`loi.diem_ung_vien`); hoà điểm thì giữ bản tham lam.
- **Cách đo:**
  - Bộ đề m12 chia đôi theo số thứ tự: đề lẻ là tập chọn (77 đề), đề chẵn là tập kiểm (76 đề).
  - Đợt này chỉ chạy tập chọn, cộng 30 việc có ý chỉ đạo (chỉ báo cáo, vì đã dùng ở M13). Cách nào đạt trên tập chọn mới chạy tiếp trên tập kiểm.
  - Gốc so sánh là tệp Mac cùng cấu hình. M13 xác nhận giải mã tham lam lặp lại được: 29/30 bản trùng từng ký tự. Bản lệch là M12-0097, do trích yếu đầu vào đã được che tên sau lượt M12 (QĐ-26).
- **Cổng (ghi trong `scripts/m14_suy_luan.py` trước khi chạy).** Mọi số so với gốc, tính trung vị theo từng đề.
  - **vd và n3 thành mặc định khi đủ cả năm điều kiện trên tập chọn:**
    1. tỷ lệ thiếu so với văn bản thật giảm ít nhất 0,02, và tốt hơn ở ít nhất 55% số đề;
    2. tỷ lệ thừa tăng không quá 0,10;
    3. cờ "Máy tự thêm" không tăng;
    4. số bản "Chưa xong" không tăng;
    5. thời gian không quá 2 lần gốc (gốc khoảng 25 giây).

    n3 đạt mọi điều kiện trừ thời gian, nhưng thời gian không quá 3,5 lần, thì chỉ thành chế độ tuỳ chọn "kỹ".
  - **kt thành mặc định khi:**
    1. số bản "Chưa xong" giảm ít nhất một nửa;
    2. tỷ lệ thiếu không xấu hơn quá 0,005;
    3. cờ "Máy tự thêm" không tăng.
  - **Trên tập kiểm phải giữ được:** tỷ lệ thiếu giảm ít nhất 0,01 và tốt hơn ở ít nhất 50% số đề. Riêng kt: số bản "Chưa xong" vẫn giảm ít nhất một nửa.

## QĐ-31 · Kết quả M14 đợt 1: chỉ "viết tiếp phần cuối" đạt; chạy xác nhận trên tập kiểm

- **Ngày:** 08/12/2026. **Mac:** commit 566feba. K2 với mô hình thật đạt trước khi đo, tức bản nháp mặc định vẫn trùng từng ký tự sau khi tách hàm sinh. Chấm lại trên máy chứa cho ra cùng số (`ket_qua/m14/bang.md`).
- **Tập chọn, 77 đề, theo cổng QĐ-30:**
  - **kt (viết tiếp phần cuối): ĐẠT.**
    - Số bản chưa xong giảm từ 19 xuống 0.
    - Lỗi thể thức giảm từ 57 xuống 19. 19 lỗi còn lại đều là thiếu dấu "./." trước "Nơi nhận".
    - Tỷ lệ thiếu so với văn bản thật: 17 trong 19 bản được viết tiếp tốt hơn; cả tập trung vị không đổi.
    - Cờ "Máy tự thêm" không tăng. Thời gian thêm khoảng 2 giây, chỉ ở bản cần viết tiếp.
    - Phần cuối do máy viết dùng "[Họ và tên]" cho người ký và người nhận, không bịa tên. Nhưng 10/19 bản có ký hiệu người đánh máy lấy từ dữ liệu cũ sau dòng "Lưu" (ví dụ "mam", "nvq"). Cũng chưa có dòng chức danh người ký.
  - **vd (văn bản mẫu): KHÔNG ĐẠT.**
    - Tỷ lệ thiếu chỉ giảm 0,013 (ngưỡng 0,02), dù tốt hơn ở 46/77 đề. Tỷ lệ thừa tăng 0,015.
    - Mô hình chép theo lỗi thể thức của văn bản mẫu: quốc hiệu viết tắt 9 lần, số thiếu dấu hai chấm 9 lần.
    - Trên 30 việc có ý chỉ đạo: thiếu giảm 0,008, thừa tăng 0,084, cờ "Máy tự thêm" tăng từ 0 lên 0,5.
  - **n3 (ba ứng viên): KHÔNG ĐẠT.** Tỷ lệ thiếu không đổi. Phần lỗi giảm (57 xuống 8) phần lớn nhờ bước kt đi kèm. Thời gian 69 giây, khoảng 2,8 lần gốc. Trên 30 việc có ý chỉ đạo: 130 giây.
- **Không chạy vd, n3 trên tập kiểm.** Không hạ ngưỡng.
- **Đợt 2 (`scripts/chay_m14b_mac.sh`, khoảng 15 phút):**
  - Chạy kt và kt2 trên tập kiểm (76 đề chẵn, chưa dùng).
  - kt2 = kt cộng dấu "./." đặt trước "Nơi nhận" khi câu cuối đã trọn. Vì kt2 là biến thể mới, nó phải qua cổng kt trên cả tập chọn lẫn tập kiểm.
  - Cách nào giữ được cổng trên tập kiểm thì thành mặc định của bàn soạn thảo; nếu cả hai cùng đạt thì lấy kt2.

## QĐ-32 · Viết tiếp phần cuối có "./." (kt2) thành mặc định của Soạn nháp

- **Ngày:** 08/12/2026. **Mac M14 đợt 2:** commit c661226. Chấm lại trên máy chứa cho ra cùng số.
- **kt2 qua cổng QĐ-30 trên cả hai tập.** Thời gian chỉ thêm ở bản cần viết tiếp (7–16 giây; trung vị cả tập là 0 giây).
  - Tập chọn: bản chưa xong 19 xuống 0; lỗi thể thức 57 xuống 5; tỷ lệ thiếu không xấu đi; cờ Máy tự thêm không tăng.
  - Tập kiểm (76 đề chưa dùng): bản chưa xong 13 xuống 0; lỗi thể thức 40 xuống 5; 13/13 bản được viết tiếp có tỷ lệ thiếu tốt hơn.
  - kt (không có "./.") cũng đạt ở tập kiểm, nhưng lỗi thể thức chỉ giảm từ 40 xuống 14. Chọn kt2, đúng thứ tự đã ghi ở QĐ-31.
  - 30 việc có ý chỉ đạo (chỉ báo cáo): bản chưa xong 6 xuống 0, lỗi thể thức 22 xuống 5.
- **Đã làm:**
  - `May.soan_nhap(ket_thuc=True)` thành mặc định. Bản đủ phần cuối giữ nguyên, có phép thử chứng minh.
  - Bản được viết tiếp mang cờ "chưa xong / phần cuối do máy viết tiếp" để người soạn kiểm nơi nhận, người ký và đoạn ngay trước "./.". Phần viết tiếp cũng hiện dần trên trang.
  - K2 trên Mac nay chấp nhận đúng một khác biệt so với tệp công bố: bản công bố thiếu phần cuối, còn bản mới là chính bản đó cộng "./." và phần cuối.
  - Phép thử QĐ-32 trong `thu_rang_k3mp.py` trượt trên bản trước. K1 phần máy chứa, K2 mô hình giả, K3 bộ tổng hợp, docx: ĐẠT.
- **Còn lại:**
  - Phần cuối do máy viết chưa có dòng chức danh người ký.
  - Một số bản chép ký hiệu người đánh máy từ dữ liệu cũ ("mam", "nvq") sau dòng "Lưu".
  - Lượt Mac tới chạy lại K2 với mô hình thật để kiểm đường mặc định mới.
- **Tổng kết M14:** trong ba cách nâng v6 không học thêm, chỉ cách sửa phần cuối có ích, và có ích về thể thức chứ không làm nội dung sát văn bản thật hơn. Văn bản mẫu và ba ứng viên không đạt. Muốn nội dung sát hơn mà không huấn luyện thì còn đường ô Từ văn bản cũ (QĐ-28) và ô ý chỉ đạo (QĐ-29).

## QĐ-33 · Cào cặp đầu vào → văn bản: tiêu chuẩn và vòng thử

- **Ngày:** 09/12/2026. **Đầu mối:** "Triển khai cào thêm theo đúng tiêu chuẩn mà bạn cho rằng nó phù hợp với dự án."
- **Vì sao cào loại này:** chỗ thiếu là cặp (thông tin chuyên viên có trước khi viết → văn bản đã ban hành), không phải thêm văn bản đơn lẻ. Thư viện khung cấp trung ương đã đủ: 180/183 đề tìm được văn bản mẫu. Cặp thật dùng được ngay làm đầu vào trung thực cho M15, thay cho hồ sơ do AI viết. Sau này cũng chính là loại dữ liệu cần nếu quyết lại chuyện v8.
- **Tiêu chuẩn cào (áp cho mọi vòng):**
  1. Chỉ trang công khai. Kiểm robots.txt trước: baochinhphu.vn, vanban.chinhphu.vn và chinhphu.vn đều cho phép (09/12/2026).
  2. Một yêu cầu mỗi 1,1 giây, thử lại có giãn cách. Tên trình cào trung thực, không gửi thông tin người dùng.
  3. Văn bản hành chính được lưu toàn văn. Theo hiểu biết của dự án, Luật Sở hữu trí tuệ không bảo hộ loại văn bản này; đây không phải ý kiến luật sư.
  4. Bài báo có bản quyền: kho chỉ lưu đường dẫn, tiêu đề và dữ kiện trích ra (cơ quan, ngày, số liệu), không lưu toàn văn.
  5. Văn bản có dữ liệu công dân (quyết định cá biệt) chỉ dùng nội bộ cho tới khi cổng che dữ liệu cá nhân đạt ngưỡng. Vòng thử chỉ lấy thông báo kết luận, loại ít dữ liệu cá nhân.
  6. Bản quét không có lớp chữ được nhận chữ bằng tesseract tiếng Việt (tessdata_best), và gắn nhãn `ocr: true`.
  7. Ghép cặp bằng phép tất định: cùng người chủ trì, tin đăng trong 0–2 ngày kể từ ngày họp, trùng chủ đề ít nhất 30% âm tiết của trích yếu. Không dùng mô hình để ghép.
- **Vòng thử (`scripts/cao_cap/vong_thu.py`, chạy trên máy ảo của thiết bị người dùng, nơi có mạng tới các trang này):** 50 thông báo kết luận TB-VPCP năm 2025–2026 có ghi rõ người chủ trì, chọn ngẫu nhiên với hạt giống 20261209, ghép với tin mục Chính trị của baochinhphu.vn.
- **Cổng đặt trước:**
  1. Ghép đúng ít nhất 90%, kiểm bằng cách đọc mẫu (AI đọc; nhãn "AI kiểm").
  2. Ở ít nhất 60% số cặp ghép được, tin chứa ít nhất một nửa số cơ quan được giao và ít nhất một nửa số ngày, hạn trong phần kết luận của thông báo.

  Đạt thì mở rộng 300–500 cặp và thêm một tỉnh cho loại tờ trình → quyết định. Trượt thì dừng: tin họp không đủ thay ghi chép, và hồ sơ AI vẫn là đường duy nhất, kèm nhãn lạc quan.

## QĐ-34 · Vòng thử cào cặp TRƯỢT: tin họp không thay được ghi chép; dừng nguồn này

- **Ngày:** 09/12/2026. **Chạy:** trên máy ảo của thiết bị người dùng, theo từng đoạn 3 phút có điểm dừng. Tổng cộng khoảng 1.000 yêu cầu, mỗi yêu cầu cách nhau 1,1 giây.
  - Lấy được 92 thông báo kết luận (trang tìm kiếm của vanban.chinhphu.vn chỉ trả trang đầu mỗi năm; lỗi chuyển trang chưa sửa).
  - 65 thông báo ghi rõ người chủ trì; 49 thông báo đọc được ngày họp. 23 thông báo là bản quét, phải nhận chữ bằng tesseract tiếng Việt.
  - 8.347 tin mục Chính trị của baochinhphu.vn, từ 01/2025 đến 12/2026.
  - Kết quả lưu ở `ket_qua/cao_cap/vong_thu/`. Kho chỉ lưu đường dẫn, tiêu đề và dữ kiện trích từ tin, không lưu bài.
- **Kết quả theo cổng QĐ-33:**
  1. *Ghép cặp:* phép tất định ghép được 36/49 cặp. AI đọc cả 36 cặp: chỉ 18 cặp đúng (50%), cần ít nhất 90%. Lỗi thường gặp là cùng người chủ trì nhưng khác sự kiện trong cùng ngày, hoặc tin trùng chữ mà khác chủ đề. **Trượt.**
  2. *Độ phủ, chỉ tính trên 18 cặp đúng:* tin chứa trung vị 45% số cơ quan được giao, 12% số ngày và hạn, 53% số liệu của phần kết luận. Chỉ 1/18 cặp đạt cả hai ngưỡng (cần ít nhất 60%). **Trượt.**
- **Kết luận:** tin họp thuật lại phát biểu và quang cảnh, không có phần "ai làm gì, hạn nào", mà đó là phần cốt lõi của thông báo kết luận. Phần này không công khai trước khi có văn bản. Dừng nguồn tin họp, đúng như đã đặt trước.
- **Hệ quả cho chiến lược không huấn luyện:**
  - Dữ kiện việc mới chỉ có thể đến từ người dùng, qua ô ý chỉ đạo.
  - Hồ sơ do AI viết cho M13 và M15 chứa đủ phần giao việc và hạn, nên đầu vào đó giàu hơn ghi chép mà chuyên viên thường có. Số đo trên các hồ sơ ấy lạc quan, và nhãn "lạc quan" phải giữ.
- **Còn dùng được từ vòng này:**
  - 49 toàn văn thông báo kết luận năm 2025–2026, gồm các bản đã nhận chữ, nằm trên máy người dùng ở `~/Documents/vbhc-ketqua/cao_cap_vong1/tb.jsonl`. Đây là văn bản sau sắp xếp bộ máy, dùng được làm khung cho ô Từ văn bản cũ.
  - Trình cào vanban.chinhphu.vn và bước nhận chữ bản quét.
- **Chưa thử (chờ đầu mối):** cặp tờ trình → quyết định trên cổng tỉnh. Đây là nguồn có cả ba phần đầu vào, khung và đầu ra, nhưng mỗi tỉnh một kiểu trang và có dữ liệu công dân.

## QĐ-35 · M15: thân bài theo ý chỉ đạo trên khung văn bản cũ (cổng đặt trước)

- **Ngày:** 09/12/2026. **Đầu mối:** đồng ý làm M15 trước, chưa cào thêm (QĐ-34).
- **Cách làm, không học thêm (`scripts/m15_khung.py`):**
  1. Văn bản cũ cùng loại, cùng cơ quan cho qua ô Từ văn bản cũ để thay số, ngày, trích yếu.
  2. Cắt phần đầu ngay sau dòng trích yếu mới, bỏ "Kính gửi" và thân bài của việc cũ.
  3. Mô hình viết tiếp từ phần đầu đó, với lời yêu cầu có ý chỉ đạo. Bị cắt thì viết tiếp phần cuối (kt2).
  - Có hai cách: kd (khung đầu) và kdv (khung đầu cộng thân văn bản cũ làm mẫu trình bày).
  - 25/30 việc có khung. 5 văn bản cũ là bản quét hỏng, không thay được trích yếu; ở 5 việc đó sản phẩm rơi về soạn nháp có ý chỉ đạo (bản M13), và vẫn được tính vào 30 việc.
  - Đã chạy khô bằng mô hình giả để kiểm luồng và bộ chấm.
- **Đối chứng trên cùng 30 việc:**
  - cu: chỉ dùng ô Từ văn bản cũ, người tự sửa thân bài. Công ròng 0,742; trên 153 đề là 0,676.
  - co: M13, soạn nháp có ý chỉ đạo, không khung. Công ròng 0,758.
- **Thước:** công ròng. Ý chỉ đạo tính là dán (0 chữ gõ); số, ngày, trích yếu tính là gõ. Kèm tỷ lệ "thừa", vì công ròng không phạt chữ thừa.
- **Cổng.** kd hoặc kdv đạt khi đủ cả bốn điều kiện:
  1. công ròng trung vị không quá 0,50;
  2. công ròng thấp hơn cu ít nhất 0,03 (trung vị của hiệu), và thấp hơn cu ở ít nhất 60% số việc;
  3. tỷ lệ thừa không quá của cu cộng 0,10;
  4. cờ "Máy tự thêm" không nhiều hơn co.
- **Nhãn:** ý chỉ đạo lấy từ hồ sơ do AI viết, giàu hơn ghi chép thật (QĐ-34), nên đạt ở đây là điều kiện cần, chưa đủ. Không đạt là bằng chứng đủ để kết luận chiến lược không huấn luyện chưa đạt mục tiêu tiết kiệm thời gian.
- **Cùng lượt Mac:** chạy K2 với mô hình thật để kiểm đường mặc định mới của QĐ-32.
- **Lượt Mac đầu (09/12/2026, 10:29–10:57) mất kết quả:**
  - Mô hình đã soạn đủ 50 bản (nhật ký ghi từng bản), nhưng `ket_qua/m15/khung_v6.jsonl` trong Documents vẫn 0 byte, thời điểm sửa của tệp lại là lúc mới tạo. Bộ chấm vì vậy chỉ in được hai đối chứng.
  - Nguyên nhân chưa rõ. Nghi Documents đồng bộ iCloud và tệp đang mở đã bị thay.
  - Sửa: ghi tạm ra `~/.vbhc_tam/m15/` (ngoài Documents), gọi fsync sau mỗi dòng, chạy xong mới chép vào kho. Script báo lỗi ngay nếu tệp có ít hơn 60 dòng.
  - K2 với mô hình thật của lượt này vẫn hợp lệ: ĐẠT, 5/5 bản nháp khớp tệp công bố với đường mặc định mới. Lượt chạy lại bỏ qua bước này.

## QĐ-36 · Kết quả M15: KHÔNG ĐẠT, cách xa ngưỡng; chiến lược không huấn luyện chưa đạt mục tiêu tiết kiệm thời gian

- **Ngày:** 09/12/2026. **Mac:** lượt chạy lại, commit 907a4d6, đủ 60 dòng (25 việc có khung × 2 cách, cộng 5 việc rơi về M13). Chấm lại trên máy chứa cho ra cùng số (`ket_qua/m15/bang.md`).
- **Công ròng trung vị trên 30 việc:**
  - cu (tự sửa văn bản cũ): 0,742
  - co (soạn nháp có ý chỉ đạo): 0,758
  - kd (khung đầu): 0,786
  - kdv (khung đầu cộng văn bản mẫu): 0,761
- **Đối chiếu với cổng:**
  - kd và kdv đều cao hơn cu khoảng 0,03 (tốt hơn cu ở 12/30 và 13/30 việc).
  - Cờ "Máy tự thêm" có trung vị 1 ở cả hai cách, trong khi co là 0.
  - Cổng 1, 2, 4 trượt; chỉ cổng 3 đạt. **KHÔNG ĐẠT**, và cách xa ngưỡng 0,50.
- **Trần:** nếu mỗi việc được chọn đúng cách tốt nhất trong bốn cách, công ròng trung vị vẫn là 0,706.
- **Theo loại văn bản (cu / co / kd / kdv):**
  - công văn: 0,61 / 0,64 / 0,63 / 0,58
  - thông báo: 0,80 / 0,82 / 0,83 / 0,80
  - công điện: 0,84 / 0,81 / 0,79 / 0,81
  - quyết định cá biệt: 0,57 / 0,74 / 0,76 / 0,73. Riêng loại này, văn bản cũ tốt hơn hẳn mọi cách có mô hình.
- **Đọc kết quả:**
  - Khung đầu chỉ cho máy phần hình thức. Phần nội dung thì v6 không bám được ý chỉ đạo: nó vẫn thêm dữ kiện (ví dụ khu vực dự án không có trong hồ sơ) và vẫn để trống tên người chủ trì.
  - Khung lấy từ bản quét còn mang rác (số ký hiệu méo, dấu "ĐẾN"), làm hỏng thêm phần đầu.
  - Thước công ròng so từng chữ với một văn bản thật, nên khắt khe với mọi bản nháp viết khác lời mà vẫn đúng. Thời gian tiết kiệm thật có thể cao hơn số đo. Nhưng so sánh giữa các cách vẫn đứng: không cách nào có mô hình thắng được văn bản cũ.
- **Kết luận theo điều đã đặt trước (QĐ-35):**
  - Với v6 và mọi cách đổi lúc suy luận đã thử (M13, M14, M15), không huấn luyện thì chưa đạt mục tiêu tiết kiệm thời gian.
  - Thứ có ích đã đo được: ô Từ văn bản cũ, viết tiếp phần cuối và các cờ tất định.
  - Còn một phép thử chưa làm: M16, mô hình nền nhỏ mới hơn, dùng ngay không học thêm.
- **Chờ đầu mối quyết:**
  - (a) chạy M16;
  - (b) quyết lại chuyện huấn luyện v8 với cặp ý chỉ đạo → văn bản;
  - (c) định vị lại sản phẩm quanh ô Từ văn bản cũ và bộ kiểm, đo thời gian thật với người dùng thử.

## QĐ-37 · Huấn luyện v8 trên base cũ Qwen3-8B: học "ý chỉ đạo → văn bản" bằng ghi chép ngược, cổng đặt trước

- **Ngày:** 09/12/2026. **Đầu mối:** "huấn luyện v8 nhưng trên base cũ không cần mô hình mới, cào lọc các phương pháp tốt nhất để kết quả tốt nhất". M16 (đổi mô hình nền) bỏ.
- **Kế hoạch đầy đủ:** `docs/v8_ke_hoach.md`. **Kịch bản Mac:** `scripts/chay_v8_mac.sh`.
- **Phương pháp giữ lại (đã lọc theo bằng chứng):**
  - chỉ dẫn ngược (LongForm);
  - ít mà sạch (LIMA);
  - tư liệu nhiễu (RAFT);
  - học để "…" thay vì bịa (che trong đích mọi ngày tháng, số liệu không có trong đầu vào, theo luật của cờ "Máy tự thêm");
  - LoRA hạng 32 trên mọi lớp tuyến tính của 36 hoặc 24 khối;
  - nới bộ v6 sao cho v8 bắt đầu đúng bằng v6;
  - mỗi ví dụ học đúng một lần (sửa lỗi M9).
- **Phương pháp loại:** đổi base, tinh chỉnh toàn phần, RL trực tuyến, gộp v6 vào mô hình 4-bit. DPO để dành, chỉ chạy nếu trượt riêng cổng không bịa.
- **Dữ liệu:**
  - 1.044 văn bản đích của kho v4 công khai, qua mọi luật thể thức (kể cả L11 chức vụ người ký), có OCR ≥ 90, không lẫn dấu "ĐẾN";
  - đã loại m3 test, m12 và các văn bản cũ của K3;
  - mỗi văn bản có hai ghi chép ở hai mức, tổng 2.088 bản (`v8/viec.jsonl`).
- **Cổng ghi chép:**
  - Cổng tất định có răng (`scripts/thu/thu_rang_v8.py`, 7/7 đạt). Phải giữ ≥ 50% và ≥ 1.200 bản.
  - Sau đó AI kiểm độc lập mẫu 50 bản; Mac dừng cho tới khi `v8/kiem_ai.json` có `"dat": true`.
- **Răng đã chạy trên máy chứa:**
  - Nới bộ tinh chỉnh (`scripts/thu/thu_rang_mo_rong.py`, mlx CPU, Qwen3 nhỏ lượng tử 4-bit): logits lệch 0,0. Bỏ B cũ thì lệch 1,05. Số khối nhỏ hơn v6 thì bị chặn.
  - Bộ chấm `do_v8.py`: lấy văn bản thật làm v8 thì ĐẠT; lấy bản v6 làm v8 thì KHÔNG ĐẠT.
- **Cổng nhận v8 (đặt trước, trong `scripts/v8/do_v8.py`):**
  1. Công ròng trung vị: 30 việc K3 ≤ 0,50 **và** 50 việc m12 mới ≤ 0,55. Bộ m12 mới dùng ghi chép bóc tất định, khác giọng tập dạy.
  2. Trung vị "Máy tự thêm" của v8 ≤ của v6, trên từng bộ.
  3. Trung vị "Bỏ sót ý" của v8 ≤ ½ của v6 trên K3.
  4. Không thoái lui trên 41 bài T1: bài sạch ≥ v6 − 2 điểm %, viện dẫn sai ≤ v6 + 0,02/bài, thể thức ≥ v6 − 2. Số bản "Chưa xong" của v8 ≤ của v6.
  - v6 được chạy lại trên cùng mã hiện hành.
- **Nhãn:** ghi chép do máy viết hoặc bóc. ĐẠT là điều kiện cần; phép thử cuối là chuyên viên thật.
- **Dữ liệu sinh trên Mac** (`v8/ghi_chep.jsonl`, `v8/train.jsonl`) không đưa lên kho. Công bố hay không là việc của đầu mối.
- **Sự cố khi dựng:** nhập `m6_du_lieu_v4` làm tệp đó tự chạy, ghi đè `m6b/train.jsonl` và đưa lại một biển số chưa che từ bản nguồn cục bộ cũ. Đã khôi phục từ bản nén đã che; bản cục bộ cũ của m6, m7, m7b cũng được thay bằng bản nén. Bộ dựng v8 không nhập tệp đó nữa và đọc bài ôn từ bản nén.

## QĐ-38 · v8: cổng ghi chép lượt 1 loại 89%; sửa cổng theo lỗi đo được và thêm lượt 2 viết lại

- **Ngày:** 10/12/2026.
- **Mac, lượt 1:** 2.088 ghi chép, mất khoảng 5 giờ (trung vị 7,2 giây/bản). Cổng cũ chỉ giữ 220 bản (10,5%), dưới ngưỡng 50% và 1.200 bản, nên kịch bản tự dừng đúng như đã đặt.
- **Đọc lý do bỏ (chạy lại trên máy ảo, đọc mẫu):**
  - **"Chép 9 chữ": loại 1.636 bản.** Phần lớn chỉ trùng đúng 9 chữ ở các cụm cố định của văn hành chính (ví dụ "khẩn trương điều tra, xác minh và xử lý"). Đó không phải chép câu. Trung vị tỷ lệ chữ nằm trong đoạn trùng chỉ là 16%.
  - **"Số lạ": có hai loại.**
    - (a) Lỗi của bộ kiểm: "Ngày 29 tháng 6 năm 2020" viết hoa chữ "Ngày" không được nhận ra, và 07/9 không khớp 7/9.
    - (b) Lỗi thật: máy tự đặt hạn kiểu "trình trước ngày 15/8/2021", do chính gợi ý bút phê của lời yêu cầu ("…, trình trước ngày..."). Cổng bắt đúng loại này.
- **Sửa (răng `thu_rang_v8.py`, 9/9 đạt):**
  - Đếm ngày không phân biệt hoa thường, mọi cách thêm số 0.
  - Ghi chép bị coi là chép khi **quá 30% chữ** nằm trong các đoạn 9 chữ trùng nguyên văn; tên cơ quan vẫn được thay bằng một dấu trước khi so. Có răng hai chiều: ghi chép chép phần lớn văn bản bị bắt, một cụm cố định không bị bắt.
  - Ngưỡng giữ của bước B (≥ 50%, ≥ 1.200 bản) giữ nguyên.
- **Lượt 1 chấm lại theo cổng mới:** giữ 983/2.088 (47,1%), gồm 741 văn bản. Còn bỏ: chép 493, số lạ 553, thiếu cơ quan 243.
- **Lượt 2:** viết lại riêng 1.105 bản trượt.
  - Lời yêu cầu chặt hơn: cấm tự đặt hạn; ngày và số chỉ ghi khi văn bản có; diễn đạt bằng lời của chuyên viên.
  - Lấy mẫu nhiệt độ 0,7, hạt giống cố định.
  - Mỗi mã giữ bản đầu tiên qua cổng. Bản lượt 2 vẫn phải qua đúng cổng đó, không hạ ngưỡng.
- **Đọc mẫu bản giữ:** ghi chép ngắn gọn, đúng giọng chuyên viên, có cơ quan và hạn lấy từ văn bản. Tác tử độc lập vẫn kiểm 50 bản ở bước C như QĐ-37.

## QĐ-39 · Giao diện Bàn soạn thảo bản 2: hội đồng AI, phản biện chéo, nghiệm thu độc lập

- **Làm gì:**
  - Bốn tác tử khảo sát: mẫu giao diện LLM, insight người dùng (mô phỏng), thể thức NĐ 30, kiểm toán bản 1.
  - Gộp thành đặc tả, rồi ba tác tử phản biện chéo.
  - Dựng lại `trang.html`.
  - Thêm `vb.js`: một bộ dựng cây khối cho cả màn hình, bản in và .docx.
  - Hai tác tử nghiệm thu không tham gia dựng.
  - Hồ sơ ở `docs/hoi_dong_ui/` và `docs/ui_v2_dac_ta.md`. Nhãn: **AI kiểm**, không thay người dùng thật.
- **Bất biến:**
  - Máy chủ từ chối dựng .docx nếu cây khối lệch chữ so với văn bản nguồn.
  - Mọi sửa trên giao diện là ghép chuỗi nguồn, có hoàn tác.
  - Răng `scripts/thu/thu_rang_vb.py`.
- **Thiết kế cột soát:** bỏ thẻ có viền màu bên trái. Danh sách soát là sổ kẻ dòng:
  - số thứ tự ở lề;
  - chữ trích từ văn bản để bằng phông văn bản, mang đúng nét gạch đã dùng trên tờ (lượn đỏ là phải sửa, đứt hổ phách là nên xem lại).
- **Còn mở:** cách trình bày Kính gửi (văn thư chốt); bộ 24 văn bản có nhãn văn thư; tra lại tình trạng sửa đổi NĐ 30 trước phát hành.

## QĐ-40 · Kính gửi theo NĐ 30; hồ sơ thể thức có ngày kiểm; bộ nhãn vai trò thay "nhãn văn thư" bằng "nhãn suy (AI kiểm)"

Hội đồng AI gồm A (pháp lý), B (dữ liệu) và C (phản biện chéo). Hồ sơ ở `docs/hoi_dong_ui/H_A_phap_ly.md`, `H_B_du_lieu.md` và `H_C_phan_bien.md`.

- **Kính gửi** (theo NĐ 30, Phụ lục I, mục II.9.d; Mẫu 1.5 ở Phụ lục III):
  - Gửi một nơi: "Kính gửi" và tên nơi nhận nằm cùng một dòng.
  - Gửi nhiều nơi: nhãn đứng riêng một dòng. Các gạch đầu dòng thẳng hàng; dung sai chốt trước là x của gạch nằm trong khoảng từ đầu dấu ":" lùi 1 px đến cuối dấu ":" cộng 4 pt. Dòng tràn thẳng với gạch.
  - Cả khối canh giữa vùng chữ. Đây là thói quen, NĐ 30 không quy định, nên bộ kiểm chỉ được báo "nên xem", không chặn.
  - Khảo sát công văn năm 2026: đo được tọa độ trên 11/12 văn bản xuống dòng (4 văn bản khác chỉ đọc được thứ tự dòng).
  - Màn hình, bản in và tệp .docx dùng chung một bố cục.
- **NĐ 30/2020:**
  - Còn hiệu lực tại ngày 10/12/2026. Không tìm thấy văn bản sửa đổi hay dự thảo công khai.
  - Không viện dẫn "CV 1826/BNV-CVT&NN": không xác minh được.
  - `ban_soan_thao/ho_so_the_thuc.json` ghi căn cứ và ngày kiểm hiệu lực. Giao diện tự nhắc kiểm lại sau 92 ngày.
  - Trước khi phát hành phải đối chiếu hiệu lực với vbpl.vn hoặc Công báo.
- **Bộ nhãn vai trò:**
  - Thay tiêu chí "24 văn bản nhãn văn thư" bằng **nhãn suy từ PDF đã ban hành (AI kiểm)**. Lược đồ ở `docs/bo_nhan/luoc_do.md`: bộ vai định nghĩa theo các ô của NĐ 30, không lấy từ `vb.js`.
  - Có 15 văn bản phát triển: 6 văn bản pilot của H_B và 9 văn bản H_C đã mở. Loại cả 15 khỏi mọi tập kiểm.
  - Mẫu kiểm chọn bằng `scripts/bo_nhan/chon_mau.py`, hạt giống 20261211, trước khi mở tệp: 24 văn bản cho cổng và 8 dự phòng, mỗi loại công văn, thông báo, quyết định, công điện có 6 văn bản. Tệp `docs/bo_nhan/mau_kiem.json` có sha256 `f4c03c66db4d0959…`.
  - **Ghim `vb.js` sha256 `8d9d15a38d500f71…`.** Không sửa bộ dựng cho tới khi chạy xong cổng.
  - Hai bộ suy (`suy_ban_hanh_v0.2` và `doc_lap_v1`) phải qua răng trước khi dùng:
    - `doi_chieu` bắt được 100% trong 200 lỗi cài;
    - vòng có đáp án biết trước (cây khối → .docx → PDF → bộ suy) đạt ≥ 99% trên khối "chắc";
    - hai bộ suy đồng thuận ≥ 97%.
  - **Cổng đặt trước:**
    - kiểu nháp: vai đúng ≥ 98% tính gộp mọi khối, không văn bản nào dưới 93%, không loại nào dưới 96%, ranh giới đúng ≥ 95%;
    - kiểu layout: không có khối nào sai vai mà không có cờ;
    - KHÔNG KẾT LUẬN nếu khối "không rõ" hoặc bất đồng vượt 10% của một loại.
  - Không ghi "đạt có người kiểm" khi chưa có người thật chấm mù 6 văn bản. Bộ B (bản nháp do hai AI gắn nhãn) chỉ dùng để chẩn đoán, không làm cổng.
- **Bổ sung trước khi chạy cổng (10/12/2026):**
  - Thêm 3 công điện vào tập phát triển (hạt giống 20261212, `docs/bo_nhan/phat_trien_them.json`). Cả ba là bản quét có lớp chữ OCR, nên luật cho công điện PDF số mới chỉ được thử qua vòng có đáp án biết trước.
  - Bảng vai thêm `dien` và `dien_muc`.
  - Cổng chỉ chấm phần chính (từ đầu trang đến hết khối ký và nơi nhận); khối phụ lục được báo riêng.
  - PDF lớp chữ OCR có độ tin tối đa `vua`, nên không vào mẫu số.
  - Tỉ lệ để kết luận KHÔNG KẾT LUẬN (khối `khong_ro` cộng khối bất đồng) tính trên khối phần chính, không tính khối phụ lục và khối `khac`.
  - Ba răng trên 18 văn bản phát triển đều ĐẠT, ngưỡng giữ nguyên (`docs/hoi_dong_ui/H_D_ket_qua.md`):
    - `doi_chieu` bắt 200/200 lỗi cài, không báo nhầm lần nào trên 50 thay đổi vô hại;
    - vòng có đáp án biết trước đúng 486/488 khối (99,59%);
    - hai bộ suy đồng thuận 99,82% và 100%.
  - Bộ suy độc lập ghi soát tay ở `docs/hoi_dong_ui/H_E_ket_qua.md`.
  - Đóng băng công cụ ở `docs/bo_nhan/dong_bang.json`. Chạy cổng một lần duy nhất bằng `VBHC_CHAY_CONG=1 sh scripts/bo_nhan/chay_cong.sh`.

## QĐ-41 · Cổng bộ nhãn vai trò, vòng 1: KHÔNG KẾT LUẬN. Xét riêng số đo thì cũng không đạt. Sửa `vb.js` theo lỗi đo được; vòng 2 dùng mẫu mới

- **Kết quả vòng 1** (chạy đúng một lần với công cụ đóng băng, `ket_qua/bo_nhan_vong1/`, AI kiểm):
  - Đủ 24 văn bản, không phải thay dự phòng lần nào.
  - Kết luận KHÔNG KẾT LUẬN vì hai loại vượt ngưỡng 10%:
    - Công điện: 60% khối không rõ, vì phần lớn công điện cấp tỉnh là bản quét OCR.
    - Quyết định: 15% khối bất đồng giữa hai bộ suy, chủ yếu ở một văn bản có tên cơ quan bốn dòng.
- **Số đo nếu không xét luật KHÔNG KẾT LUẬN** (vẫn là KHÔNG ĐẠT):

  | Kiểu đầu vào | Vai đúng | Ranh giới đúng | Sai vai không cờ |
  |---|---|---|---|
  | Nháp m12 | 80,1% | 83,2% | 4 |
  | Layout | 95,6% | — | 16 |

  Nguyên nhân chính là văn bản ký số thật để trống số và ngày ("Số:   /QĐ-TTg", "ngày   tháng   năm"), nên `vb.js` không nhận ra phần đầu và lỗi kéo theo các khối sau. Đây là dạng văn bản rất phổ biến mà bộ dựng chưa từng gặp.
- **Sửa `vb.js` theo lỗi đo được.** Từ đây 24 văn bản vòng 1 thành tập phát triển. Các chỗ sửa:
  - chấp nhận số và ngày để trống;
  - bỏ qua chữ của dấu ký số đứng trước Quốc hiệu, giữ lại thành khối có cờ;
  - nhận tên cơ quan tối đa 5 dòng;
  - số trang lọt vào chữ không mở phần thân và có cờ;
  - vạch kẻ dính vào dòng tên loại;
  - trích yếu tối đa 4 dòng.
- **Đo lại trên chính 24 văn bản này** (chỉ để chẩn đoán, không tính điểm vì đã nhìn thấy): nháp m12 đạt vai 98,1%, layout đạt 99,5% với 2 lỗi không cờ. Ba răng cũ và 6 văn bản pilot vẫn đạt 268/268.
- **Vòng 2:**
  - Mẫu mới dùng hạt giống 20261213, loại mọi văn bản đã nhìn thấy (15 + 3 + 24 + 8 dự phòng của vòng 1).
  - Công điện lấy bản PDF số mới tải từ vanban.chinhphu.vn, vì trong kho gần như chỉ có bản quét.
  - Hai bộ suy được sửa riêng, độc lập nhau, trên các văn bản phát triển. Ba răng phải đạt lại.
  - Ngưỡng giữ nguyên, không nới.
- **Đóng băng vòng 2 (10/12/2026).** Hai bộ suy đã được sửa riêng, độc lập nhau, trên 42 văn bản phát triển: 18 văn bản cũ cộng 24 văn bản vòng 1. Ba răng đều ĐẠT, ngưỡng giữ nguyên:
  - bắt 200/200 lỗi cài;
  - vòng có đáp án biết trước đúng 490/490 khối;
  - hai bộ suy đồng thuận 99,93% và 98,89%, chạy lại với bản `suy_doc_lap.py` cuối cùng (`fd1fb4ec…`).

  Báo cáo ở `docs/hoi_dong_ui/H_D_vong2.md` và `H_E_ket_qua.md`, công cụ đóng băng ở `docs/bo_nhan/dong_bang_v2.json`. Chạy đúng một lần: `VBHC_CHAY_CONG=2 sh scripts/bo_nhan/chay_cong_v2.sh`.

## QĐ-42 · Cổng bộ nhãn vai trò, vòng 2: KHÔNG KẾT LUẬN; vai đạt ngưỡng, ranh giới và lỗi không cờ chưa đạt

- **Kết quả** (chạy đúng một lần với công cụ đóng băng, `ket_qua/bo_nhan_vong2/`, AI kiểm): KHÔNG KẾT LUẬN.
  - **Công văn có 15,9% khối bất đồng giữa hai bộ suy**, vượt ngưỡng 10%.
  - **Lỗi quy trình:** văn bản công điện 219267 (dự phòng vòng 1, chưa từng mở) được đưa vào mẫu vòng 2. Bộ chặn của `suy_nhan.py` vẫn cấm dự phòng vòng 1 nên từ chối văn bản này, và theo luật đặt trước nó bị tính 0%. Lỗi do điều phối giao hai chỉ dẫn mâu thuẫn. Không sửa gì sau khi đã chạy.
- **Số đo của `vb.js` nếu không xét luật KHÔNG KẾT LUẬN** (vẫn chưa đạt):

  | Kiểu đầu vào | Vai đúng | Ranh giới đúng | Sai vai không cờ |
  |---|---|---|---|
  | Nháp m12 | 98,07% (ngưỡng 98%) | 94,2% (ngưỡng 95%) | 12 |
  | Nháp không dòng trống | 97,2% | 92,7% | 16 |
  | Layout | 97,9% | — | 8 (ngưỡng 0) |

  - Nháp m12 theo loại: thấp nhất là công điện, 97,1% (ngưỡng 96%).
  - So với vòng 1 (nháp m12 80,1%, layout 16 lỗi không cờ): lỗi phần đầu của văn bản ký số đã hết.
- **Lỗi còn lại:**
  - ô 12 (ký hiệu người soạn) đọc thành nơi nhận;
  - họ tên người ký đọc thành chức vụ hoặc nơi nhận;
  - V/v xuống nhiều dòng thành đoạn thân;
  - ranh giới đoạn khi dòng tràn.
- **Việc tiếp theo, chưa làm:** vòng 3 cần ba thứ:
  1. sửa các lỗi trên;
  2. làm hai bộ suy đồng thuận hơn ở công văn;
  3. mẫu mới, gỡ mâu thuẫn chặn và dự phòng ngay trong kịch bản chọn mẫu.

  Công điện PDF số trong kho gần như đã dùng hết: vòng 3 phải tải thêm, hoặc chấp nhận một tập công điện nhỏ hơn và ghi rõ.

## QĐ-43 · v8, bước C: tiêu chí AI kiểm 50 ghi chép, đặt trước khi đọc

- Cổng tất định ở bước B giữ được 1.384/2.088 bản (66,3%) trên 883 văn bản, đạt ngưỡng ≥ 50% và ≥ 1.200 bản. Chi tiết trong `v8/loc.json` trên máy Mac.
- **Mẫu:** chọn bằng `scripts/v8/chon_mau_kiem_ai.py`, hạt giống 20261210, phân tầng theo mức: đủ 20, thiếu 20, bút phê 10.
- **Chấm từng bản:**
  - *bịa*: có ít nhất một sự kiện không có trong văn bản đích (cơ quan, người, việc, hạn, con số);
  - *chép*: có câu chép gần nguyên văn ngoài các cụm cố định;
  - *giọng*: tốt / được / kém so với ghi chép thật của chuyên viên;
  - *đúng mức*: ghi chép có khớp mức đủ / thiếu / bút phê không.
- **ĐẠT** khi cả ba điều kiện sau cùng đúng; còn lại là KHÔNG ĐẠT, Mac không chạy tiếp:
  - bịa ≤ 2/50;
  - chép ≤ 3/50;
  - giọng "kém" cộng sai mức ≤ 5/50.
- Người chấm là một tác tử AI không tham gia viết ghi chép hay cổng. Nhãn: AI kiểm.

## QĐ-44 · v8, bước C: KHÔNG ĐẠT, Mac dừng

AI kiểm, một người chấm độc lập; chi tiết đủ 50 bản ở `v8/kiem_ai.json`.

- **Kết quả trên mẫu 50 bản:**

  | Lỗi | Số bản | Ngưỡng |
  |---|---|---|
  | Bịa | 11 | ≤ 2 |
  | Chép | 2 | ≤ 3 |
  | Giọng kém cộng sai mức | 8 | ≤ 5 |

  Bỏ 5 ca bịa còn tranh luận được thì vẫn còn 6 ca bịa.
- **Kiểu bịa chính:**
  - tự đặt hạn bằng ngày của văn bản căn cứ;
  - bịa bối cảnh "cuộc họp" cho văn bản không phải thông báo kết luận họp;
  - đổi "trong tháng 7" thành "trước tháng 7";
  - thêm việc không có trong văn bản.
- **Lỗi mức và giọng:** bản mức "đủ" bỏ hẳn nhiệm vụ có chủ thể hoặc hạn; câu bị cắt cụt; dòng điền khuôn "chưa nêu trong văn bản" và câu kết "để… biết, thực hiện".
- **Kết luận:**
  - Cổng tất định ở bước B không bắt được bịa về nghĩa.
  - Không huấn luyện trên tập này: dạy mô hình từ ghi chép có bịa sẽ dạy nó đặt hạn và bịa bối cảnh, đúng thứ v8 muốn chữa.
  - Muốn đi tiếp phải sửa cổng và kiểm lại bằng mẫu mới. Không nới ngưỡng.

## QĐ-45 · v8: thêm lọc nghĩa (luật tất định cộng thẩm định từng dòng) và lượt viết lại; AI kiểm lại bằng mẫu mới

- **Luật nghĩa tất định `kiem2`.** Răng trong `thu_rang_v8.py`: 17/17 phép thử đều ĐẠT.
  - Luật bắt bốn kiểu: ngày của văn bản viện dẫn bị dùng làm hạn; bịa "cuộc họp"; đổi giới từ mốc thời gian; câu cụt. Riêng mức "đủ", bản ghi thiếu việc cũng bị loại.
  - Trên 50 bản đã chấm, luật bắt 4/11 bản bịa và loại nhầm 3/39 bản tốt.
  - Chạy trên 1.384 bản thì giữ 1.269 bản.
  - Dòng khuôn chỉ đếm, không loại.
- **Phép thử chữ không đủ.** Độ trùng hai chữ liền nhau giữa ghi chép và văn bản không tách được bản bịa với bản tốt, nên cần thẩm định theo nghĩa.
- **Thẩm định từng dòng** (`scripts/v8/tham_dinh.py`):
  - Qwen3-8B gốc trả lời "CÓ/KHÔNG" cho từng dòng ghi chép, chọn tham lam, có bộ nhớ đệm.
  - Một dòng không được xác nhận thì bỏ cả bản. Không sửa tay.
  - Trước khi dùng phải qua hiệu chỉnh trên 50 bản đã chấm, với ngưỡng đặt trước: bắt ≥ 8/11 bản bịa và loại nhầm ≤ 10/39. Trượt thì Mac dừng ở B3.
- **Lượt 3:** chỉ chạy khi số bản giữ dưới 1.200. Lời yêu cầu cấm đặt hạn, cấm bịa "cuộc họp" và cấm dòng khuôn; ở mức "đủ" phải ghi đủ mọi việc được giao. Bản viết lại phải qua cả hai cổng và thẩm định.
- **Bước C2:** AI kiểm 50 bản mới của tập v2 với ngưỡng QĐ-43 giữ nguyên, ghi `v8/kiem_ai_2.json`. Tập dạy (bước D) đọc `ghi_chep_v2.jsonl`.

## QĐ-46 · Giao diện theo concept đã duyệt (10/12/2026)

Anh Lâm duyệt hai ảnh concept (màn nhập, màn kết quả). Áp vào `ban_soan_thao/trang.html`:
- **Khung ứng dụng:** phủ kín màn hình, mỗi ô tự cuộn.
- **Thanh trên:** không logo, tab dạng gạch chân.
- **Màn nhập:** cột trái 400px, nút chính duy nhất nằm cố định ở đáy cột. "Ngày ban hành" và "Độ khẩn" chung một hàng. Ô dán cao hết vùng, có đầu ô (số ký tự), và khi trống thì hiện hướng dẫn kèm hai nút "Dán từ bộ nhớ" và "Dùng một văn bản mẫu" (văn bản mẫu của tỉnh A, chỉ để thử).
- **Màn kết quả:**
  - Một thanh công cụ 56px gồm tóm tắt, hoàn tác, làm lại, "Sửa cả bài", trình đơn "Thêm" và các nút xuất; nút chính là "Tải về Word".
  - Tờ A4 nằm trên nền tối riêng. Cột soát áp sát mép phải, cao hết màn hình.
  - Thông báo hiện thành một dải nổi rồi tự tắt.
- **Thống nhất:** ô nhập cao 40px, bo góc 8px; các phần ngăn nhau bằng đường kẻ mảnh, không lồng hộp. Bỏ vạch màu ở lề tờ, vì chữ đã có nét gạch đánh dấu.
- **Màn nhỏ:** dưới 960px trở về trang cuộn thường; cột soát thành ngăn kéo.
- **Máy chủ:** CSP thêm `img-src data:` để vẽ mũi tên của ô chọn.
- **Kiểm:**
  - Toàn luồng đạt, không cuộn ngang ở 1024, 768 và 390px.
  - Kịch bản xác nhận của người nghiệm thu N1 đạt.
  - Răng `thu_rang_vb` đạt 9/9.

## QĐ-47 · Mô hình lai "khung tất định + định tuyến thân bài": hội đồng bác; giữ hai việc nhỏ cho ô Từ văn bản cũ (cổng đặt trước)

- **Ngày:** 10/12/2026. **Đầu mối:** "lập hội đồng đánh giá phản biện ý kiến này trước… nếu nó thực sự hiệu quả, chúng ta hãy triển khai".
- **Đề xuất được xét (Claude nêu trong chat):** khung văn bản tất định; thân bài qua bộ định tuyến: (1) có văn bản cũ đủ gần thì thay số, ngày, tên; (2) không có thì ghép đoạn từ kho câu văn bản thật; (3) cả hai không có mới gọi LLM.
- **Hội đồng:** bốn agent AI độc lập, không ai viết đề xuất. A kiểm số liệu, B phản biện đối lập, C thiết kế cổng và thử thô, D nghiên cứu ngoài và thực tế văn thư. Mã và số của từng agent nằm ngoài kho (máy chứa, `/tmp/hd_*`), kết luận chép lại ở đây.
- **Kết luận: KHÔNG triển khai bộ định tuyến và kho câu.**
  - Đề xuất dựa trên số đã bị đính chính: 0,596 và 0,817 là số của QĐ-21, đã sửa ở QĐ-24. Số đúng trên 153 đề: văn bản cũ 0,676, mô hình 0,763. Claude dùng nhầm số cũ; docstring `ban_soan_thao/van_ban_cu.py` cũng còn số cũ.
  - Bộ định tuyến chọn ngưỡng trên 77 đề lẻ, chạy trên 76 đề chẵn: công ròng 0,774, bằng đúng đường đơn lẻ tốt nhất (C). B ra cùng kết quả bằng cách đo khác (0,697 = 0,697). Trần khi biết trước nhánh tốt nhất cho từng việc chỉ thấp hơn đối chứng 0,026–0,031.
  - Kho câu ghép bằng truy hồi: công ròng 0,868–0,884, kém cả văn bản cũ lẫn mô hình. Kho câu lấy từ v7 thì vướng QĐ-21, QĐ-25 (v7 chưa công bố, cổng thông tin cá nhân 75,8% trên bộ mù).
  - Thước công ròng không tính công xoá. Văn bản cũ phải xoá khoảng gấp đôi bản nháp mô hình (B: 610 so với 290 chữ trên 153 đề; A: 683 so với 402 trên 41 đề). Với công xoá bằng một nửa công gõ, mô hình đã thắng. Thứ tự các nhánh phụ thuộc vào một tham số chưa ai đo.
  - Thân bài của văn bản cũ mang nhiều dữ kiện lạ hơn bản nháp mô hình (B: trung vị 5 số lạ so với 1), nhưng ô Từ văn bản cũ chỉ thay phần đầu và chưa gắn cờ số liệu hay tên người trong thân bài.
- **Hai việc nhỏ được giữ (rẻ, đảo lại được, không đụng mô hình).** Ngưỡng đặt trước khi đo; trượt thì không bật, không hạ ngưỡng. Phép đo: `scripts/qd47_do.py`.
  1. **Cờ "dữ kiện việc cũ" trong thân bài** (`van_ban_cu.chuyen`). Trong thân bài trước "Nơi nhận", máy gắn cờ số liệu có đơn vị (đồng, %, ha, km, tấn, người, hộ, MW...) và tên người sau "ông/bà/đồng chí" hoặc chức danh, nếu không có trong trích yếu mới. Mỗi nhóm tối đa 3 cờ, cờ cuối ghi số chỗ còn lại. Chỉ gắn cờ, không đổi chữ.
     - Đo trên 150 cặp m12: đề mới và văn bản cũ chọn bằng `do_cong_rong.gan_nhat`.
     - G1 răng: cài một số liệu giả và một tên người giả vào thân bài từng văn bản cũ; cờ mới bắt **cả hai** ở ≥ 95% văn bản.
     - G2 hữu ích: ≥ 70% cờ mới có đối tượng không xuất hiện trong văn bản thật (người soạn thật đã phải đổi).
     - G3 phủ: trong các văn bản cũ có ít nhất một số liệu có đơn vị hoặc tên người ở thân bài mà văn bản thật không có, ≥ 80% nhận ít nhất một cờ mới.
     - G4 mỏi cờ: trung vị số cờ mới mỗi văn bản ≤ 2.
     - G5 không thoái lui: bản nháp trùng từng byte với trước; các cờ cũ giữ nguyên, đúng thứ tự.
     - Báo kèm (không phải cổng): tỷ lệ hữu ích của cờ "việc cũ" hiện có, đo cùng cách.
  2. **Ô Từ văn bản cũ nhận thêm Kế hoạch, Báo cáo, Chỉ thị.** Ô này không dùng mô hình, nên lý do chặn ("v6 chưa học") không áp dụng. Tờ trình vẫn chặn vì không có dữ liệu thử.
     - Đo trên kho v7 cục bộ (chỉ ghi số đếm): mỗi loại lấy tối đa 60 văn bản đích (hạt giống 20261210), văn bản cũ = cùng loại, cùng mã cơ quan, ban hành trước, trích yếu gần nhất.
     - G6: 0 lỗi chạy.
     - G7: với mỗi loại mới, tỷ lệ thay đủ ba trường (số ký hiệu, ngày, trích yếu) ≥ tỷ lệ thấp nhất của bốn loại cũ đo cùng cách trừ 5 điểm %.
- **Câu hỏi còn mở:** công xoá so với công gõ, chỉ đo được bằng đồng hồ trên người dùng thật (điều kiện (a), (f) của B). Bộ định tuyến chỉ đáng xét lại khi có số này và khi nhánh ghép đoạn có cách mới tốt lên hẳn.

## QĐ-48 · Cổng QĐ-47 vòng 1: cờ dữ kiện việc cũ KHÔNG ĐẠT (G1, G2); Kế hoạch, Báo cáo ĐẠT; Chỉ thị KHÔNG ĐẠT. Vòng 2 trên mẫu mới

- **Ngày:** 10/12/2026. Số đầy đủ: `ket_qua/qd47/ket_qua.json` (vòng 1). Chạy `python3 scripts/qd47_do.py do`.
- **Cờ dữ kiện việc cũ, 150 cặp m12:**
  - G1 răng 89,3% (ngưỡng 95%): **trượt**. G2 hữu ích 59,9% trên 167 cờ (ngưỡng 70%): **trượt**.
  - G3 phủ 80,6% trên 72 văn bản (ngưỡng 80%): đạt. G4 trung vị 1 cờ mới mỗi văn bản: đạt. G5 bản nháp và cờ cũ trùng 150/150: đạt.
  - Báo kèm: cờ "việc cũ" hiện có hữu ích 87,9% trên 124 cờ.
  - **Không bật.**
- **Loại mới ở ô Từ văn bản cũ (60 đích mỗi loại, kho v7):** G6 0 lỗi chạy. Sàn của bốn loại cũ là 66,7%, nên ngưỡng G7 là 61,7%.
  - Kế hoạch 75,0%: **đạt, bật**.
  - Báo cáo 90,0%: **đạt, bật**.
  - Chỉ thị 55,0%: **trượt, vẫn chặn**.
- **Lỗi đo được (đọc từng ca trượt):**
  1. 16/16 ca G1 trượt là do giới hạn 3 cờ mỗi nhóm: dữ kiện giả đứng thứ tư trở đi chỉ còn trong câu "còn N chỗ khác", không hiện tên.
  2. Bộ dò tên người nhận cả chữ thường đứng sau tên ("Nguyễn Xuân Phúc đã"), vì dải `[a-zà-ỹđ]` của regex lẫn chữ hoa có dấu.
  3. 58/67 cờ thừa là tên người, phần lớn là lãnh đạo Chính phủ đương nhiệm ở ngày mới (Trần Hồng Hà, Phạm Minh Chính...), người vẫn xuất hiện trong văn bản mới. 137/153 đề m12 thuộc VPCP hoặc TTg nên lỗi này bị phóng to (B đã cảnh báo).
- **Sửa cho vòng 2 (ghi trước khi chạy):**
  1. Cờ thứ ba của mỗi nhóm liệt kê cả các chỗ còn lại (tối đa 10) trong phần giải thích, để không dữ kiện nào bị giấu.
  2. Mỗi chữ trong tên người phải có chữ đầu hoa thật (`str.isupper`), các chữ sau thường.
  3. Không gắn cờ tên người đang giữ chức trong sổ bộ máy (`sot/bo_may.json`) tại ngày mới. Việc người đó có còn đúng chức hay không đã do cờ thời điểm của sổ bộ máy lo.
- **Mẫu vòng 2 (mới, chưa dùng, chọn trước khi chạy):** 150 văn bản đích từ kho v7 cục bộ, hạt giống 20261211.
  - Thuộc bốn loại cũ, ban hành từ 01/01/2021, không thuộc m12 hay đề test m3.
  - 75 văn bản cấp tỉnh hoặc dưới tỉnh và 75 văn bản trung ương; mỗi phần không quá 1/3 của VPCP hoặc TTg.
  - Văn bản cũ chọn như G7: cùng loại, cùng mã cơ quan, ban hành trước, trích yếu gần nhất.
  - Mốc G5 là mã ở commit 62a0230, khi chưa có cờ mới.
- **Ngưỡng G1–G5 giữ nguyên.** Trượt vòng 2 thì bỏ cờ này, không có vòng 3 trên cùng thiết kế.
- **Kết quả vòng 2 (`ket_qua/qd47/vong2.json`; chạy `python3 scripts/qd47_do.py vong2` cho lại đúng từng số):**
  - Mẫu: 75 văn bản trung ương (25 của VPCP hoặc TTg) và 75 văn bản cấp tỉnh. Bỏ 1 cặp vì văn bản cũ dài quá 200.000 ký tự, mức ô Từ văn bản cũ vốn từ chối; lần chạy đầu dừng ở đúng chỗ này trước khi tính số nào.
  - G1 răng 84,0% (ngưỡng 95%), G2 hữu ích 58,3% trên 120 cờ (ngưỡng 70%), G3 phủ 52,9% trên 85 văn bản (ngưỡng 80%): **trượt cả ba**. G4 trung vị 0, G5 trùng 150/150: đạt.
  - Đọc ca trượt: 24/24 ca G1 trượt là do bộ dò có bắt được dữ kiện giả nhưng văn bản có quá nhiều dữ kiện (20 đến 68 mỗi văn bản, ví dụ báo cáo giải ngân), nên dữ kiện giả nằm ngoài 13 chỗ được liệt kê.
  - Bài học: với văn bản nhiều số liệu, danh sách cờ là hình thức sai. Một cờ cho mỗi dữ kiện thì gây mỏi cờ, liệt kê có giới hạn thì giấu mất dữ kiện.
- **Quyết định:** bỏ cờ dữ kiện việc cũ, không có vòng 3. Mã đã đo giữ ở `scripts/qd47_van_ban_cu_vong2.py` để tái lập; `ban_soan_thao/van_ban_cu.py` trở lại như trước, chỉ thêm Kế hoạch và Báo cáo.
- **Đã bật:** ô Từ văn bản cũ nhận Kế hoạch, Báo cáo (máy chủ gửi `loai_cu_them`, trang chỉ mở hai loại này ở ô văn bản cũ; Soạn nháp vẫn chặn). Docstring của `van_ban_cu.py` đổi sang số đã đính chính.
- **Sửa kèm:** K2 mô hình giả trượt từ QĐ-46 vì mũi tên SVG của ô chọn có chuỗi `http://www.w3.org/2000/svg` (không gọi ra ngoài, nhưng phép kiểm chặn mọi chuỗi `http://`). Đã mã hoá chuỗi trong data URI. K2 giả đạt; thu_rang_vb, thu_rang_docx, thu_rang_k3mp đạt; K1 máy chứa đạt; luồng Kế hoạch chạy trong trình duyệt, 0 lỗi console.

## QĐ-49 · Rà kho trước khi chia sẻ: bộ quét `quet_cong_bo.py`; bỏ theo dõi thêm 10 tệp chép văn bản kho v7

- **Ngày:** 10/12/2026. **Đầu mối:** "Rà soát GitHub đảm bảo chuẩn sạch đầy đủ. Để tôi chia sẻ."
- **Bộ quét mới `scripts/quet_cong_bo.py`** thực hiện bài học của QĐ-25: kiểm ở cấp tệp phái sinh, không chỉ ở cấp kho toàn văn.
  - Lấy mẫu đoạn 15 chữ của các văn bản chỉ có ở kho v7. Bỏ đoạn có trong kho v4, đoạn có ở từ hai văn bản v7 trở lên, và đoạn có trong danh mục công khai tên văn bản quy phạm.
  - Một văn bản v7 coi là bị chép khi tệp chứa từ 5 đoạn riêng của nó. Một tệp bị báo khi chép từ 3 văn bản trở lên.
  - Răng: cài 200 chữ của 3 văn bản v7 vào một tệp tạm thì tệp đó bị báo, còn README thì không. Đạt.
  - Đối chứng âm: tệp dựng trước khi có kho v7 (`m7/`, kết quả ngày 24/11, `engine/`) không bị báo.
  - Quét kèm mẫu khoá API, token, mật khẩu: không có.
  - Hai lần đầu báo nhầm, phải siết lại. Lần thứ nhất do câu khuôn chung. Lần thứ hai do văn bản dẫn tên đầy đủ của luật, trùng với danh mục công khai. Lần đọc kết quả đầu, Claude chỉ xem cuối danh sách nên sót các tệp đứng đầu; đã đọc lại đủ.
- **Bỏ theo dõi (`git rm --cached`, thêm vào `.gitignore`, tệp vẫn ở máy làm việc):**
  - `ket_qua/dot_cao/ung_vien_kiem_tay_b.jsonl` và `ung_vien_kiem_tay_c.jsonl`: ứng viên họ tên kèm ngữ cảnh lấy từ văn bản đợt B, C.
  - `m9/de_moi.jsonl` và năm tệp đầu ra trên 20 văn bản mới (`ket_qua/m9/moi*_v6/v7.jsonl`, `ket_qua/m11/moi_v6_m11.jsonl`).
  - `m8_3000/train.jsonl.xz` và `m8_6000/train.jsonl.xz`: có văn bản VPCP 2025–2026 và Quảng Ninh 2026, chỉ có ở kho v7.
  - Liên kết `data` trỏ vào thư mục riêng của máy làm việc, vô nghĩa với bản clone.
- **Giữ, có ghi miễn trong bộ quét:** `m8/dong_vien_dan*.json` và `m11/dong_vien_dan_mo_rong.json`. Các tệp này chỉ có mã văn bản, trích yếu và số hiệu viện dẫn, không có toàn văn.
- **Thông tin cá nhân** trên 363 tệp thêm hoặc sửa từ QĐ-25: bộ che `che_bo_sung` chỉ bắt số lô đất trong cụm công nghiệp ghi trong đề cho doanh nghiệp, không phải của người dân.
- **README:** bảng hiện trạng cập nhật tới 10/12/2026; nhật ký quyết định tới QĐ-49.
- **Chờ đầu mối (không đảo ngược được, như QĐ-25):** lịch sử Git vẫn còn các tệp đã bỏ theo dõi ở QĐ-25 và QĐ-49, cùng bản kho v4 trước khi che biển số. Ai có bản clone đều xem được. Muốn xoá hẳn thì phải viết lại lịch sử: đổi mã mọi commit, hỏng các liên kết theo mã commit và các bản fork. Cách khác là chia sẻ một kho mới chỉ có trạng thái hiện tại, không kèm lịch sử.

## QĐ-50 · Ảnh giới thiệu sản phẩm ở độ phân giải MacBook Pro 16 inch; ghi một cờ báo nhầm của bộ kiểm viện dẫn

- **Ngày:** 10/12/2026. **Đầu mối:** "chuẩn bị cho tôi 6 tấm ảnh chất lượng cao… để tôi giới thiệu về sản phẩm này".
- **Cách chụp:** `ban_soan_thao/quay_phim/chup_anh_mac16.py`.
  - Khung 1728×1117 điểm, mật độ 2, ra 3456×2234 px, đúng độ phân giải gốc của màn MacBook Pro 16 inch.
  - Phông: Inter thay SF và Liberation Serif thay Times New Roman, vì máy chụp không có hai phông của Mac. Bố cục giữ nguyên.
  - Ẩn dải "BẢN CHẠY THỬ". Dải này viết cho chế độ mẫu cố định, còn ở chế độ phát lại, chữ trên tờ là đầu ra thật đã công bố của VBHC v1 8B cho đúng đề đã nhập.
- **Dữ liệu:** chỉ dùng kho v4 công khai (công văn 4869/UBND-NNTNMT của UBND tỉnh Thái Bình) và các đề T1-0024, T1-0025, T3-0003 của m3.
- **Sửa máy chủ phát lại** `may_chu_phat_lai.py`: khớp chữ ký hàm soạn nháp hiện hành (chữ hiện dần, ý chỉ đạo). Bản cũ lỗi từ khi thêm chữ hiện dần, nên phép phát lại không chạy được.
- **README:** thay bốn ảnh giao diện cũ bằng ảnh mới và bỏ ảnh nhật ký. Ghi chú loại văn bản ở ô Từ văn bản cũ thêm kế hoạch, báo cáo.
- **Cờ báo nhầm ghi lại để sửa (chưa sửa, vì bộ kiểm này cũng là bộ chấm của benchmark):** trong công văn trên, câu "…Nghị định số 153/2024/NĐ-CP ngày 21/11/2024 của Chính phủ. Tổ chức thu phí…" bị gắn cờ "mô tả không khớp trích yếu thật", dù văn bản dẫn đúng. `kiem_trich_dan` đọc cả câu đứng sau dấu chấm như phần mô tả của nghị định. Ảnh giới thiệu cuộn cột soát qua cờ này.

## QĐ-51 · Tờ xem trước trong ô dán (hướng B, QA thiết kế): tiêu chí đặt trước

- **Ngày:** 11/12/2026. **Đầu mối:** "Chốt hướng B, hãy triển khai trọn vẹn."
- **Lỗi QA nêu:** ô "Văn bản cũ" rộng khoảng 1.280 điểm nhưng chữ dán từ PDF giữ xuống dòng của bản gốc, nên chỉ chiếm khoảng 520 điểm bên trái. Màn nhập là ô chữ trắng, màn kết quả lại là tờ A4, hai hình ảnh khác nhau cho cùng một văn bản. Phần đầu căn bằng dấu cách bị lệch. Tab "Lấy thông tin vào sổ" mắc cùng lỗi. Gợi ý số ghi cứng ví dụ "UBND-KT".
- **Cách sửa (hướng B):**
  - Dán xong, văn bản hiện thành tờ A4 trên nền xám, dựng bằng vb.js, cùng khổ và cùng zoom với tờ kết quả.
  - "Sửa chữ dán" (hoặc bấm đúp vào tờ) mở ô chữ. Bề ngang ô chữ bám dòng dài nhất, lề hai bên bằng nhau.
  - Bộ dựng không nhận ra phần đầu thì tờ hiện nguyên chữ dán, không dựng dở.
  - Áp cho cả ô văn bản đến. Gợi ý số đi theo số, ký hiệu vừa gõ.
  - vb.js gộp dòng tiếp của trích yếu khi dòng đó thụt bằng dấu cách (lỗi lộ ra khi xem trước văn bản thật 4869/UBND-NNTNMT). Thêm răng vào `thu_rang_vb.py`: hỏng với vb.js cũ, đạt với vb.js mới.
- **Tiêu chí nghiệm thu (đặt trước khi đo; `scripts/thu/nghiem_thu_xem_truoc.py`):**
  - N1: ở 1280, 1440, 1728, 1920 điểm, tâm tờ xem trước và tâm ô chữ khi sửa lệch ≤ 8 điểm so với tâm vùng chứa, ở cả hai ô dán. Không bên nào trống quá 30% bề ngang.
  - N2: tờ xem trước và tờ kết quả cùng bề ngang (lệch ≤ 2 điểm) và cùng zoom.
  - N3: 20 văn bản kho v4 công khai (10 có lớp chữ, 10 bóc OCR, hạt giống 20261211, sáu loại). Mỗi bản phải hoặc có hai khối phần đầu, hoặc hiện nguyên chữ; không có tờ dựng dở; tâm lệch ≤ 8 điểm.
  - N4: gợi ý số đi theo đúng số, ký hiệu vừa gõ.
  - Kèm theo: 0 lỗi trang; K2 mô hình giả và `thu_rang_vb` đạt. Ảnh thu nhỏ 20 tờ N3 được soát bằng mắt.
- **Đổi hướng giữa chừng (đầu mối: "căn chỉnh bố cục… văn bản bị lệch"):** đầu mối gửi ảnh chữ dán thô (xuống dòng cứng của PDF, cột căn bằng dấu cách). Nguyên tắc mới: văn bản chỉ hiện dưới một hình hài là tờ đúng thể thức.
  - Muốn sửa thì bấm đúp vào từng đoạn trên tờ, giống màn kết quả. Ctrl+Enter hoặc bấm ra ngoài thì chốt, Esc thì bỏ. Tờ dựng lại ngay nên bố cục không vỡ.
  - "Chữ gốc" thành công cụ phụ, hiện bằng phông đơn cách như trình soạn mã, kèm dòng "Chữ gốc như khi dán… không phải bố cục văn bản". Bề ngang bám dòng dài nhất, đặt giữa.
  - Bộ dựng không nhận ra phần đầu thì mở chữ gốc kèm lời giải thích, không dựng tờ dở. Không bao giờ bày chữ thô lên tờ A4.
- **Lỗi tìm thêm khi soát tờ thật, đã sửa, mỗi lỗi một phép răng trong `thu_rang_vb.py` (hỏng với vb.js trước, đạt với vb.js sau):**
  - Trích yếu công văn hai dòng, dòng sau thụt bằng dấu cách: bị tách làm hai (4869/UBND-NNTNMT).
  - Tờ xem trước tự chèn "[Họ và tên]" khi thiếu người ký, tức là thêm chữ không có trong nguồn. Thêm chế độ `nguyen_van` cho tờ xem trước; bản nháp vẫn giữ ô gợi ý, có răng giữ.
  - Bản quét mất dòng chức vụ: họ tên ở dòng cuối sau "Lưu" bị xếp vào nơi nhận. Nay xếp vào khối ký (T3-0003).
  - Tên loại có rác dấu câu ở hai đầu (": CÔNG ĐIỆN `") không được nhận vai, kéo theo trích yếu thành đoạn thân. Nay so khớp bỏ tối đa 3 ký tự rác mỗi đầu; dòng viết hoa dài hơn tên loại vẫn không nhận (răng).
  - Trích yếu nuốt dòng sau dòng trống. Nay dừng ở dòng trống. 194 bản nháp mô hình đã lưu không đổi trích yếu nào.
  - Ctrl+Enter khi sửa một đoạn lan ra phím tắt chung, nên chạy luôn bước "Bắt đầu" (N5 bắt được).
  - Phông đơn cách dự phòng DejaVu Sans Mono thiếu mặt chữ cho dấu kép tiếng Việt. Đổi chuỗi phông (SF Mono, Menlo, Consolas, Liberation Mono). Chữ dán chuẩn hoá NFC (mặt chữ không đổi).
- **Kết quả nghiệm thu (`ket_qua/qd51/nghiem_thu.json`): ĐẠT cả N1–N5, 0 lỗi trang.**
  - N1: tâm lệch 0 điểm ở cả bốn bề ngang, cả hai ô dán, cả tờ và chữ gốc. Bên trống nhiều nhất 23% (ở 1920).
  - N2: tờ xem trước và tờ kết quả cùng 793,7 điểm, cùng zoom 1 ở cả bốn bề ngang. Lần đo đầu trượt ở 1280 (zoom 0,98) vì khoảng đệm, đã giảm khoảng đệm.
  - N3: 14/20 dựng tờ hai khối, 6/20 mở chữ gốc kèm giải thích (5 bản quét, 1 công điện). Soát bằng mắt 20 ảnh.
  - N4 và N5 đạt.
  - Kèm theo: K1, K2 mô hình giả, `thu_rang_vb` (18/18), `thu_rang_docx`, `thu_rang_k3mp` đạt.
  - Bộ đo cũng có lỗi, đã sửa trước khi chốt: mẫu N3 lọc nhầm nhãn `lop_chu` (kho ghi `text_layer`) nên chỉ có 10 bản; phép kiểm "hai khối" đọc cả tờ đang ẩn.
- **Còn lại:** văn bản quét có rác nhận dạng trong thân bài (chữ của dấu chữ ký số, dòng méo) thì tờ hiện đúng như chữ dán. Bộ dựng không tự xoá chữ.

## QĐ-52 · Quét sâu và dọn nợ kỹ thuật trước khi mở trang thử công khai

- **Ngày:** 11/12/2026. **Đầu mối:** "deep scan dự án dọn nợ kỹ thuật và codebase đảm bảo mạnh sạch chuẩn".
- **Quét (140 tệp Python, khoảng 12.400 dòng; 4 tệp JS/HTML; 26 script shell; 231 tệp JSON/JSONL):**
  - Lỗi tĩnh (ruff F, E9): 66 lỗi, không lỗi nào là tên chưa định nghĩa. Gồm 53 import không dùng, 8 f-string không có biến, 3 biến thừa, 1 khoá từ điển lặp (`'TTr'` trong `extract_index.py`, cùng giá trị nên vô hại), 1 import `*`.
  - Đã sửa: 59 lỗi bằng ruff, cộng khoá lặp và biến thừa trong `thu_ocr.py`. Còn lại import `*` trong `the_thuc_nd30_v2.py`; tệp này chạy đúng nên giữ.
  - **Không sửa** `scripts/bo_nhan/` và `scripts/qd47_van_ban_cu_vong2.py`: các tệp này bị đóng băng bằng mã băm trong `docs/bo_nhan/dong_bang*.json` hoặc là bản mã đã đo, sửa dù một dòng là phá hồ sơ tái lập.
  - Mã chết trong sản phẩm (`ban_soan_thao/`): vulture không thấy gì thật (`do_GET`, `do_POST` là hàm máy chủ HTTP gọi). Trong vb.js có hằng `HOA` không ai dùng, đã gỡ. Mọi hàm JS trong `trang.html` đều có chỗ gọi.
  - JSON và JSONL: 0 tệp hỏng. Không có tệp rác (.bak, ~, .pyc, .DS_Store) trong kho.
  - Shell (shellcheck): 0 lỗi; 4 cảnh báo nhẹ, một nằm trong tệp đã đóng băng.
- **Thêm:**
  - `requirements.txt` (trước đây chưa có), chia theo việc: chạy mô hình trên Mac, kiểm giao diện, đường dữ liệu, huấn luyện tuỳ chọn.
  - `scripts/kiem_nhanh.sh`: một lệnh chạy mọi phép kiểm không cần mô hình. Tự bật máy chủ mô hình giả cho K2 và nghiệm thu QĐ-51; bỏ qua có ghi lý do những phép cần MLX hoặc kho v7.
  - Kết quả lần chạy này: ĐẠT 12 mục, BỎ QUA 1 mục (răng chỉ mục mở rộng, cần MLX), khoảng 1 phút 40 giây.

## QĐ-53 · Trang thử công khai trên GitHub Pages, lõi chạy trong trình duyệt

- **Ngày:** 12/12/2026. **Đầu mối:** "cho tôi một UI trên github page để mọi người test hoặc lên hugging face nếu bạn thấy tốt hơn".
- **Chọn GitHub Pages, không chọn Hugging Face Space.**
  - Space cần token Hugging Face của chủ kho, phiên này không có. Space miễn phí chạy CPU nên cũng không chạy nổi mô hình 8B; vẫn chỉ phát lại được như trang tĩnh.
  - Trang tĩnh thì văn bản người thử dán vào không rời máy họ. Với văn bản hành chính, điểm này đáng giá hơn.
- **Cách làm:** lõi Python của sản phẩm (`loi.py`, `van_ban_cu.py`, `xuat_docx.py`, lớp `Ban` của `may_chu.py`) chạy nguyên trong trình duyệt bằng Pyodide 0.27.7. Không viết lại luật nào bằng JS.
  - `ban_soan_thao/web/cau_noi.js` chặn các yêu cầu `/api/...` của trang và chuyển sang `may_web.goi`.
  - Pyodide lõi không có `lzma`, nên dữ liệu `.xz` được giải nén sẵn lúc dựng và một mô-đun `lzma` thay thế đọc tệp đã giải nén. Mã nguồn lõi không đổi.
- **Chạy thật trên web:** sửa từ văn bản cũ, soát thể thức, sửa trên tờ, xuất Word, lấy thông tin vào sổ.
- **Phát lại:** máy soạn bản nháp phát lại đầu ra đã công bố của VBHC v1 8B cho 16 đề có sẵn (4 đề mỗi loại).
  - Đề rút ngẫu nhiên theo hạt giống 20261211 từ các đề có đầu ra p20 ở m3 và m12, không chọn tay, không lọc theo chất lượng.
  - Bộ kiểm chạy thật trên đầu ra đó. Đề tự do bị từ chối kèm lời giải thích và đường tới bản chạy trong máy.
- **Dữ liệu đóng vào trang:** chỉ gồm tệp đã công khai trong kho (chỉ mục m3, m11, dòng viện dẫn m7, m11, sổ bộ máy, đề và đáp án m3, m12, đầu ra p20). Không có gì từ kho v7. `quet_cong_bo.py`: SẠCH.
- **Sửa trong lúc nghiệm thu:** dải ghi chú nổi ở góc dưới che nút "Bắt đầu từ văn bản này". Đã chuyển thành nhãn trên thanh đầu trang, bấm để mở giải thích. W9 đo đúng lỗi này.
- **Nghiệm thu** (`scripts/thu/thu_trang_web.py`, `ket_qua/qd53/nghiem_thu.json`): W1 đến W9 ĐẠT.
  - Lõi nạp được; văn bản cũ ra 8 cờ; tải Word có nhắc còn chỗ phải sửa; đủ 16 đề; phát lại ra cờ; đề tự do bị từ chối có giải thích.
  - Lấy thông tin ra đúng 4869/UBND-NNTNMT ngày 12/12/2024; 0 lỗi trang; không nút nào bị che ở bề rộng 1280, 1440, 1728, 1920.
- **Dựng và đăng:** `python3 scripts/dung_trang_thu.py <Pyodide> _site`, đẩy `_site` lên nhánh `gh-pages`. Nặng 17 MB, trong đó Pyodide 14 MB; lần đầu nạp khoảng 10 đến 20 giây, các lần sau trình duyệt giữ bộ đệm.
- **Giới hạn ghi rõ trên trang:** không chạy mô hình; số liệu đánh giá không đo trên trang này.

## QĐ-54 · Mở kho công khai mới chỉ chứa trạng thái hiện tại

- **Ngày:** 12/12/2026. **Quyết định của chủ kho:** mở kho mới thay vì viết lại lịch sử.
- Kho cũ (141 commit, QĐ-01 đến QĐ-53) đổi tên thành `vbhc-benchmark-lichsu` và chuyển riêng tư. Lịch sử cũ còn chứa các tệp đã gỡ khỏi kho ở QĐ-25 và QĐ-49.
- Kho này bắt đầu từ một commit duy nhất, đúng trạng thái sau QĐ-53. Các mã commit dẫn trong hồ sơ này (ví dụ 9bd9fe6, 1aaa22d) thuộc kho lịch sử riêng tư.
- Nội dung tệp không đổi, nên các mã băm đóng băng trong `docs/bo_nhan/` vẫn đúng. Trước khi đẩy lên đã chạy lại `quet_cong_bo.py`.

## QĐ-55 · Công bố song song trên Hugging Face

- **Ngày:** 12/12/2026. **Đầu mối:** "song song với bản hiện tại cần đẩy lên hugging face". Tài khoản Hugging Face của chủ kho: `nclam`.
- **Mô hình** [`nclam/vbhc-v1-8b`](https://huggingface.co/nclam/vbhc-v1-8b): `adapters.safetensors`, `adapter_config.json`, `SHA256SUMS` lấy nguyên từ `mo_hinh/vbhc_v1_8b/`. Đã tải ngược về, mã băm trùng (8585316527494034…). Thẻ mô hình là README cũ, thêm siêu dữ liệu Hugging Face, cách chạy bằng mlx và ghi rõ các số đã đo dùng giao thức 2.1, không phải mô hình trần.
- **Bộ dữ liệu** [`nclam/vbhc`](https://huggingface.co/datasets/nclam/vbhc): 6 cấu hình. `kho_v4` (6.294), `bench` (285 đề test), `bench_dap_an`, `bench_huan_luyen` (2.069 + 132), `m12` (153), `m12_dap_an`.
  - Chỉ gồm tệp đã công khai trên GitHub, không có gì từ kho v7.
  - Định dạng Parquet. JSONL gốc không dùng được vì hai lý do:
    - thư viện `datasets` 5.2 đọc mọi cấu hình bằng cùng một bộ đọc khi một kho trộn hai định dạng;
    - kho v4 có trường rỗng ở các dòng đầu, khiến bộ suy kiểu báo lỗi.
  - Mỗi tệp Parquet đã đọc lại và so từng bản ghi với JSONL gốc: khớp. Tập huấn luyện tách thành cấu hình riêng vì khác dạng với tập test.
  - Cả 6 cấu hình tải được bằng `load_dataset` từ Hub.
- **Space tĩnh** [`nclam/vbhc-ban-soan-thao`](https://huggingface.co/spaces/nclam/vbhc-ban-soan-thao): cùng bản dựng `_site` với GitHub Pages. Nghiệm thu W1–W9 trên `nclam-vbhc-ban-soan-thao.static.hf.space`: đạt cả 9.
- Token ghi do chủ kho cấp chỉ dùng qua biến môi trường trong lúc đẩy, không ghi vào tệp hay git. Khuyến nghị chủ kho thu hồi sau khi đẩy xong.

## QĐ-56 · Bảng, phụ lục khổ ngang, chèn hình và PDF: bớt thao tác tay khi văn bản có bảng biểu

- **Ngày:** 14/12/2026. **Đầu mối:** "Chúng ta làm tối đa để tạo ra một sản phẩm thực sự hữu ích, giúp tiết kiệm tối đa được những thao tác thủ công của người sử dụng. Tất nhiên, chúng ta không tái tạo những thứ vi phạm pháp luật, ví dụ con dấu."
- **Nhu cầu đo trên kho v4 (6.294 văn bản, ước theo dấu hiệu tiêu đề cột và dòng chia cột):**
  - 8,5% văn bản có bảng: giấy phép 94%, kế hoạch 31%, quyết định cá biệt 23%, nghị quyết cá biệt 10%; công văn, công điện, chỉ thị khoảng 1%.
  - 4,9% có phụ lục hoặc biểu mẫu.
  - Bóc lại bảng có cấu trúc từ PDF gốc có lớp chữ bằng pdfplumber: 42/60 văn bản (hạt giống 20261214). Bản quét (86% kho) chưa đo.
- **Không làm:** con dấu, hình chữ ký. Đây là dấu hiệu xác thực, vị trí đó để trống cho bước ký số. Màu chữ giữ đen theo NĐ 30.
- **Quy ước trong chữ văn bản (một nguồn cho màn hình, bản in, Word, PDF):**
  - Bảng: mỗi hàng một dòng `| ô | ô |`; dòng `| --- |` ngăn đầu bảng; ô `<` gộp trái, ô `^` gộp trên.
  - Hình: một dòng `![chú thích](hinh:mã)`. Ảnh giữ trong phiên làm việc của trang.
- **Làm:**
  - Bộ dựng `vb.js` nhận khối bảng và khối hình. Mỗi ô và chú thích sửa tại chỗ được; chữ ô không chứa xuống dòng, không chứa `|`.
  - Dán từ Word, Excel, trang web:
    - bảng số liệu thành bảng kẻ (giữ ô gộp; hàng đầu bảng là các hàng đầu toàn chữ đậm);
    - bảng ẩn viền dùng dàn phần đầu, phần cuối thành chữ hai cột để vẫn nhận ra phần đầu và người ký;
    - chữ cách bằng Tab thành bảng;
    - ảnh dán vào thành dòng hình.
  - Tệp Word:
    - bảng viền đơn, đầu bảng lặp lại khi sang trang, hàng không tách trang, ô gộp bằng gridSpan và vMerge, cột rộng theo chữ;
    - phụ lục có bảng từ 7 cột là phần khổ ngang riêng;
    - ảnh nhúng PNG, JPEG co theo vùng chữ, có chú thích nghiêng cỡ 12.
  - Bản in: trang ngang cho phụ lục rộng (`@page ngang`). Số trang từ trang 2 có sẵn từ trước.
  - Nút Tải PDF: máy chủ dựng PDF từ chính tệp Word bằng LibreOffice; không có LibreOffice (kể cả bản web) thì mở hộp in với tên tệp điền sẵn.
  - Nút Chép chữ: bảng chép sang Word vẫn có viền.
  - Cửa máy chủ chỉ nhận ảnh PNG, JPEG thật (kiểm chữ ký đầu tệp), tối đa 8 MB mỗi ảnh, 30 ảnh. Yêu cầu Word, PDF tối đa 40 MB.
- **Mẫu kiểm** (`scripts/thu/dung_mau_bang.py` → `scripts/thu/mau_bang/`): văn bản công khai kho v4 cùng bảng bóc từ PDF gốc.
  - QĐ 2032/QĐ-UBND tỉnh Thái Nguyên: phụ lục 19×6.
  - QĐ 2274/QĐ-UBND: phụ lục 25×8, đầu bảng ba tầng, 14 ô gộp, khổ ngang.
  - Công văn 4869/UBND-NNTNMT chèn bảng của Thông báo 124/TB-SYT: mẫu ghép, để kiểm bảng giữa thân văn bản.
- **Cổng đặt trước khi sửa, đo nền trên mã cũ** (`ket_qua/qd56/nen_truoc_khi_sua.json`, `nen_hinh_truoc_khi_sua.json`):
  - Nền: B1, B3, B4, B6, B7, B8 hỏng. B8 hỏng vì tờ bắt 7 cờ vào ký hiệu kẻ bảng của mẫu cv4869. I1–I6 hỏng; I6 nền: máy chủ nhận cả "ảnh" giả mạo.
  - Sau khi làm, `scripts/thu/nghiem_thu_bang.py`: B1–B11 đạt.
    - B2: 300 văn bản kho v4 không có bảng cho cây khối và tệp Word trùng từng byte với bản trước QĐ-56. Răng của B2: đổi một vai khối thì lệch 7 văn bản.
    - B3: LibreOffice dựng tệp Word ra PDF bóc lại được bảng đúng số cột.
    - B10: PDF tải về gồm 3 trang dọc và 2 trang ngang.
  - `scripts/thu/nghiem_thu_hinh.py`: I1–I6 đạt. Ảnh trong tệp Word trùng từng byte với ảnh chèn; ảnh giả bị trả 422.
  - Bản web: `thu_trang_web.py` W1–W12 đạt; W10–W12 là bảng, hình, PDF trên Pyodide.
  - `kiem_nhanh.sh` thêm hai mục QĐ-56 (cần LibreOffice): toàn bộ ĐẠT.
- **Lỗi tìm thấy khi xem bằng mắt, đã sửa:**
  - Chromium bỏ sót viền gộp của ô có `position`: đổi sang viền tách.
  - Vạch chọn khối lề trái (−7 mm) đè sang ô bên cạnh và cướp cú bấm: đặt trong ô, không nhận chuột.
  - Kiểu bảng chung của giao diện (bo góc, viền xám) lọt vào bảng văn bản.
  - Bấm nút Chèn hình làm mất khối đang chọn: trang nhớ khối bấm gần nhất.
- **Chưa làm, ghi lại:**
  - Mô hình VBHC v1 8B chưa được huấn luyện viết bảng; chưa đo nó viết bảng thế nào. Cần chạy trên Mac (MLX).
  - Bóc cấu trúc bảng từ bản quét chưa đo.
  - Mẫu đóng khung cố định (giấy phép, biểu mẫu) chưa làm.
  - Ảnh chỉ sống trong phiên làm việc của trang. Tải lại trang thì dòng hình còn, ảnh phải chèn lại; tờ và tệp đều báo rõ.

## QĐ-57 · Rà soát trước khi chuyển giao cho khách

- **Ngày:** 14/12/2026. **Đầu mối:** "Để chuyển giao cho khách, bạn rà soát sâu thêm vào trong toàn bộ dự án, bao gồm cả mô hình chúng ta đã huấn luyện và trang cũng như mã nguồn gửi đã ổn định chưa."
- **Kho sạch từ GitHub:** clone mới (4 commit, 128 MB), cài `requirements.txt` trong môi trường ảo trống, chạy `kiem_nhanh.sh`.
  - Lần đầu hỏng 3 mục do thiếu `python-docx` và trình duyệt Playwright.
  - Đã sửa: thêm `python-docx` vào `requirements.txt`. `kiem_nhanh.sh` nay ghi BỎ QUA kèm lệnh cần chạy khi thiếu trình duyệt, `python-docx` hay LibreOffice, thay vì báo lỗi khó hiểu.
  - Sau khi sửa, chạy hai lần liên tiếp (Chromium 160 mới nhất): ĐẠT cả hai. BỎ QUA đúng hai mục cần MLX và kho v7.
- **Python 3.9 có sẵn của macOS:** K1, máy chủ, đường văn bản cũ, tải Word, tải PDF chạy được.
- **Bí mật, thông tin cá nhân:**
  - 0 token hay khóa trong tệp theo dõi, 0 thông tin liên hệ riêng của chủ kho.
  - Kho v4 công bố: 0 số di động, 0 thư điện tử cá nhân. Một dãy 12 chữ số là số giấy chứng nhận đầu tư của doanh nghiệp.
  - Ba kho Hugging Face công khai, không có tệp lạ.
  - Bộ quét `quet_cong_bo.py` đã có mẫu `hf_`.
- **Bảo mật máy chủ (thử tấn công thật):** Host giả 403; đọc tệp ngoài 404; yêu cầu CORS 501; biểu mẫu 415; JSON hỏng 400; quá lớn 413; Content-Length âm 400. Chữ `<script>` vào tệp Word được thoát ký tự.
- **Bảo mật trang:** mã `<img onerror>` trong thân văn bản, ô bảng, chú thích hình và HTML dán vào hiện ra như chữ, không chạy.
- **Trang web trên nhiều trình duyệt** (`thu_trang_web.py` thêm `TRINH_DUYET`): Chromium, Firefox, WebKit (nhân Safari) đều đạt W1–W12.
  - WebKit chạy trên GitHub Pages thật.
  - Firefox chạy trên bản cục bộ trùng từng byte với bản đã đăng: Firefox trong máy kiểm không tin chứng chỉ của proxy mạng.
  - Lỗi của bộ kiểm, đã sửa: Firefox tự điền lại chữ cũ vào ô sau khi tải lại trang, nên hàm dán của bộ kiểm làm trống ô trước khi dán.
- **Điện thoại** (iPhone 13 qua WebKit, Pixel 7 qua Chromium, bản cục bộ): không tràn ngang; nút Tải Word, Tải PDF, Chèn hình đều thấy; bảng vừa tờ; 0 lỗi trang.
- **Mô hình:**
  - `adapters.safetensors` khớp `SHA256SUMS`; GitHub trùng Hugging Face.
  - 224 tensor, LoRA hạng 16 trên 16 lớp cuối (20–35), 7 mô-đun, đúng `adapter_config.json`; 0 giá trị NaN hay Inf.
  - Số trên thẻ mô hình khớp `BANG_XEP_HANG.md` (75,9; gốc 60,5; trích 99,5; tìm lỗi thể thức 31,9).
  - Sửa thẻ mô hình (GitHub và Hugging Face): ghi đủ chuỗi huấn luyện v4 `m6b` → v5 `m7` → v6 `m7b`, cả ba tập đều có trong kho. Trước đó thẻ chỉ ghi `m7b`.
  - Chưa chạy lại mô hình trong lượt này (cần MLX trên Mac). Lần kiểm trùng khớp gần nhất: 07/12, 5/5 bản nháp và 5/5 lần trích trùng từng ký tự.
- **Tài liệu:**
  - Mọi tệp README nhắc tới đều có; 6 đường dẫn công khai trả 200.
  - README thêm phần tự kiểm một lệnh, ghi chú LibreOffice cho Tải PDF, lệnh kiểm mô hình trên Mac.

## QĐ-59 · Chỗ trống gạch chân: thiếu thì để trống, không điền sẵn

- **Ngày:** 18/12/2026. **Đầu mối:** chủ kho quyết: "nếu thông tin chưa chính xác hoặc chưa chắc chắn, nó sẽ để trống, có render việc gạch chân để người ta bổ sung vào. Vì văn bản hành chính trong cơ quan nhà nước, việc bổ sung cái thiếu dễ dàng và an toàn hơn nhiều so với việc điền sẵn những thứ không chính xác." Cùng nguyên tắc với luật 13 của kho dữ liệu `bhc-kho-du-lieu`.
- **Trước khi sửa** (đo trên mã cũ bằng `scripts/thu/nghiem_thu_cho_trong.py`, văn bản mẫu 9 chỗ trống):
  - Màn hình: 2/9 chỗ trống có dấu trên tờ; chỗ còn lại chỉ nằm trong danh sách "Điền chỗ trống".
  - Bản in và tệp Word: "…" in thành chữ trơn, không có chỗ gạch để điền.
- **Sửa:**
  - Trang (`trang.html`): mọi chỗ trống mà `choTrong()` liệt kê đều được đánh dấu trên tờ, gạch chân. Khi in vẫn giữ gạch chân màu đen; chữ thường không gạch.
  - Bộ dựng (`vb.js` `danhDau`): dấu chỗ trống là lớp riêng, lồng được bên trong dấu cờ, nên chỗ trống nằm trong câu có cờ vẫn gạch chân.
  - Tệp Word (`xuat_docx.py` `_r`): chỗ trống thành đoạn chạy riêng có gạch chân; PDF dựng từ tệp Word nên cũng có. Chỉ thêm định dạng, không đổi ký tự nào (bất biến chữ N2).
- **Cổng** (đặt trước khi sửa, có răng):
  - `nghiem_thu_cho_trong.py` C1–C5: mã cũ HỎNG C1, C2, C3; mã mới ĐẠT cả 5.
  - `thu_rang_docx.py` thêm phép thử chỗ trống: bản cũ TRƯỢT 3 lỗi, bản mới ĐẠT.
  - B2 (không phá cũ, so từng byte với bản trước QĐ-56) giữ nguyên tác dụng: tắt riêng phần gạch chân khi so (`GACH_CHO_TRONG = False`).
  - `scripts/kiem_nhanh.sh` thêm mục QĐ-59; toàn bộ ĐẠT.
- **Kèm theo:** sửa QĐ-58 còn treo (chú thích dòng hình `![…](hinh:mã)` không bị tính là chỗ trống).

## QĐ-60 · Nút "Để trống" cho chỗ máy tự thêm

- **Ngày:** 18/12/2026. **Đầu mối:** bước 2 đề xuất sau QĐ-59, chủ kho đồng ý ("có"). Cùng nguyên tắc luật 13: thà để trống cho người điền từ hồ sơ còn hơn giữ chỗ máy điền sẵn.
- **Sửa (`trang.html`):**
  - Thẻ cờ "Máy tự thêm" (ngày tháng, số liệu không có trong đầu vào) ở tầng Phải sửa có nút **Để trống**. Chỗ đó thành chỗ trống giữ khung: "ngày 15 tháng 3 năm 2026" → "ngày … tháng … năm …"; "15/3/2026" → "…/…/…"; "30 tỷ đồng" → "… tỷ đồng".
  - Đầu nhóm Phải sửa có nút **Để trống tất cả chỗ máy tự thêm (n)**: một bước, hoàn tác một lần.
  - Chỗ trống mới vào mục Điền chỗ trống và gạch chân như QĐ-59. Cờ ở tầng Nên xem lại (ngày đi sau văn bản dẫn đã tra thấy) không bị đụng.
  - Hoàn tác trả lại chữ; thẻ tự mở lại vì trạng thái "Đã để trống" suy từ chữ văn bản.
- **Cổng** (`scripts/thu/nghiem_thu_de_trong.py`, đặt trước khi sửa): đề là đề T1 đầu tiên trong `m3/test_dap_an.jsonl` có đầu ra công bố mà bản nháp có cờ Máy tự thêm ở tầng Phải sửa (T1-0001), không chọn tay. Mã cũ HỎNG D1 (không có nút); mã mới ĐẠT D1–D6. `kiem_nhanh.sh` thêm mục; toàn bộ ĐẠT.
- **Giới hạn đã biết:** đề T1-0001 chỉ có một cờ Máy tự thêm, nên D5 (để trống tất cả) mới thử trên một cờ.
- **Lỗ hổng thấy khi nghiệm thu, chưa sửa:** bộ kiểm "Máy tự thêm" chỉ bắt ngày tháng và số liệu, không bắt tên người, tên đơn vị. Bản nháp thật T1-0001 có họ tên một Phó Chủ tịch tỉnh mà đầu vào không có; đếm thô trên 41 đầu ra công bố: ít nhất 5 bản có cụm chức danh và họ tên. Việc tiếp theo.

## QĐ-61 · Bắt tên người, tên cơ quan máy tự thêm; đo VBHC v1 8B theo luật 13

- **Ngày:** 18/12/2026. **Đầu mối:** chủ kho: "làm trọn vẹn cả 2 bước" (bước 1 bộ bắt, bước 2 đo mô hình).
- **Bộ bắt (`loi.py`):** cờ "Máy tự thêm" có thêm hai mã, tầng Phải sửa:
  - `ten_nguoi_tu_them`: cụm họ Việt (66 họ phổ biến) cùng 1–3 chữ viết hoa, không có trong đầu vào. Không tính địa danh (tỉnh, thành phố trong `sot/bo_may.json`), tên đường, trường, cầu, cảng, giải thưởng, "tư tưởng, phong cách Hồ Chí Minh".
  - `don_vi_tu_them`: Sở, Bộ, Cục, Tổng cục, Vụ, Viện, Kho bạc, Ngân hàng, Thanh tra, Bệnh viện, Trung tâm, Công ty, Tập đoàn có tên riêng; UBND, HĐND, Công an, Bộ Chỉ huy có địa danh riêng. Không tính khi tên riêng có trong đầu vào, khi đứng ngay sau số, ký hiệu văn bản dẫn (cơ quan ban hành văn bản đó), hoặc viết thường chung chung ("các sở, ban, ngành").
  - Răng `scripts/thu/thu_rang_tu_them.py` (viết trước khi sửa): 6 ca phải bắt, 9 ca không được bắt nhầm. `loi.py` cũ TRƯỢT 6 ca dương; mới ĐẠT 15/15.
- **Cách đo, ghi TRƯỚC khi chạy:**
  - Dữ liệu: đầu ra công bố của VBHC v1 8B, chạy thật trên Mac: `ket_qua/m7b/p20_qwen3_8b_tinh_chinh_v6.jsonl` (41 đề soạn T1 của m3) và `ket_qua/m12/p20_v6_m11.jsonl` (153 đề m12), tổng 194 bản. Không chạy lại mô hình trong lượt này (cần MLX trên Mac); lần kiểm trùng khớp gần nhất 07/12: chạy lại cho cùng từng ký tự.
  - Đầu vào đối chiếu: đúng chữ đề mô hình đã nhận (`de`: loại, cơ quan, số ký hiệu, ngày, trích yếu). Ngày ban hành của đề không tính là tự thêm.
  - Chỉ số: tỷ lệ bản có ít nhất một cờ, theo bốn loại (ngày tháng, số liệu, tên người, tên cơ quan/đơn vị) và tổng.
  - Độ chính xác của bộ bắt: lấy ngẫu nhiên (hạt giống 20261218) tối đa 25 cờ tên người và 25 cờ tên cơ quan; một tác tử độc lập ("AI kiểm", không phải người) đối chiếu với chữ đề, chấm đúng/nhầm. Ngưỡng: loại nào có độ chính xác dưới 80% thì hạ xuống tầng Nên xem lại thay vì Phải sửa.
  - Mục tiêu của mô hình theo luật 13 (để biết khoảng cách, không phải để mô hình qua): bản có tên người tự thêm 0%; bản có bất kỳ thông tin tự thêm không quá 10%.
- **Kết quả đo** (`scripts/do_luat13.py` → `ket_qua/qd61/do_luat13.json`; 194 bản: 41 m3 T1, 153 m12):

  | Loại thông tin máy tự thêm | Số bản | Tỷ lệ |
  |---|---|---|
  | Ngày tháng | 140 | 72,2% |
  | Số liệu | 15 | 7,7% |
  | Tên người | 16 | 8,2% |
  | Tên cơ quan, đơn vị | 167 | 86,1% |
  | Bất kỳ loại nào | 185 | 95,4% |

  - m3 T1 và m12 gần nhau (bất kỳ: 95,1% và 95,4%; tên người: 12,2% và 7,2%).
  - So với mục tiêu ghi trước: tên người 8,2% (mục tiêu 0%), bất kỳ 95,4% (mục tiêu ≤ 10%). Mô hình hiện tại xa luật 13.
- **Hai lần sửa bộ bắt sau khi chạy, đều là lỗi lập trình, không phải chỉnh ngưỡng**; kết quả từng lần giữ nguyên trong `ket_qua/qd61/`:
  - Lần 1: `\s` nối họ ở cuối dòng với chữ đầu dòng sau ("Giang⏎Kính"). Tên người 18,6%. Sửa: chỉ nối trong một dòng; thêm răng.
  - Lần 2: dải `À-Ỹ` của Unicode lẫn cả chữ thường có dấu, nên "Nguyễn Xuân Phúc đã" nuốt chữ "đã". Tên người 15,5%. Sửa: liệt kê chữ hoa tiếng Việt tường minh; thêm răng. Lần 3 (bảng trên): 8,2%.
- **Độ chính xác bộ bắt** (AI kiểm độc lập, mô phỏng, không phải người; `ket_qua/qd61/ai_kiem_do_chinh_xac.json`): tên người 20/23 = 87%, tên cơ quan 22/25 = 88%. Cả hai ≥ 80% nên giữ tầng Phải sửa.
  - Nhầm tên người: địa danh không phải tỉnh ("Nông Cao" là phường, "Châu Đốc"), mảnh tên tổ chức ("Đoàn Đại" của "Đoàn Đại biểu Quốc hội").
  - Nhầm tên cơ quan: cả 3 do tên bị cắt ở chỗ xuống dòng ("Bộ Giao thông⏎vận tải"). Lệch biên một chữ ở 3 cờ khác ("… Đầu tư biết", "Bộ Quốc").
  - Hệ quả cho nút Để trống: cờ bị cắt biên sẽ để lại chữ thừa ("…⏎vận tải"); người bấm thấy ngay và hoàn tác được. Sửa ở lượt sau, kèm đo lại.
- **Nút Để trống** (QĐ-60) mở rộng: tên người → "[Họ và tên]", tên cơ quan → "…". `nghiem_thu_de_trong.py` cập nhật khung theo mã cờ; đề T1-0001 nay có nhiều cờ nên D5 thử trên nhiều cờ.
- **Ghi thêm:** `sot/bo_may.json` có bản ghi tỉnh cũ "Bà Rịa" (đúng là "Bà Rịa - Vũng Tàu", bị cắt ở dấu gạch), cùng lỗi đã thấy bên kho dữ liệu; bộ bắt đã thêm tên đầy đủ vào danh mục loại trừ. Sửa sổ theo quy trình SOT ở lượt sau.

## QĐ-62 · Dữ liệu "làm trống" (luật 13) và thí nghiệm 8B, 14B trên MacBook M1 Max 32 GB

- **Ngày:** 18/12/2026. **Đầu mối:** chủ kho: "triển khai ngay những phương pháp tốt nhất để đạt 2 mục đích: thử nghiệm phương pháp huấn luyện các mô hình 14 tỷ tham số trên phần cứng hạn chế… và nâng cao khả năng ứng dụng thực tế của sản phẩm".
- **Ý chính:** lỗi tự điền (QĐ-61: 95% bản nháp) đến từ dữ liệu: câu trả lời mẫu là văn bản thật, luôn điền đủ. Dùng bộ bắt QĐ-61 để làm trống câu trả lời mẫu, rồi huấn luyện trên dữ liệu đó, ở cả 8B và 14B.
- **Dữ liệu `m16` (`scripts/m16_du_lieu_l13.py`, tất định), bản v2:**
  - v1 (làm trống tên cơ quan bằng bộ bắt QĐ-61) KHÔNG ĐẠT AI kiểm độc lập trên 12 cặp (`ket_qua/qd62/ai_kiem_du_lieu_l13.json`): xóa nhầm 5/12, mất chữ 7/12, khó đọc 2/12 (ngưỡng ≤ 2, ≤ 1, ≤ 1). Nguyên nhân: biên tên cơ quan đoán bằng từ dừng nên nuốt động từ ("Bộ Công an khai thác" → "…"), xóa cả bộ có trong đầu vào.
  - Cũng phát hiện lỗi có sẵn trong tập v6: bước che tên lúc dựng v6 che nhầm "Bộ X" trong "Bộ trưởng Bộ X…" (còn "Bộ trưởng [Họ và tên] thông vận tải") và "Hà Nội" ở dòng ngày (vì "Hà" là họ). Mô hình v6 đã học theo: 38,1% bản nháp ghi địa danh "[Họ và tên], ngày …"; 28,4% có "Bộ trưởng [Họ và tên] <đuôi tên bộ>".
  - v2: (1) sửa ngược hai lỗi đó khi cách sửa là duy nhất (đuôi tên bộ khớp đúng sổ bộ máy; đuôi một chữ chỉ ngay sau "Bộ trưởng"/"Thứ trưởng"; dòng ngày → "Hà Nội" nếu cơ quan trung ương, "…" nếu không): 715 chỗ; (2) làm trống tên cơ quan CHỈ theo từ điển sổ bộ máy (bộ, cơ quan ngang bộ, sở, UBND/HĐND/Công an tỉnh có tên tỉnh), khớp đúng tên, cho phép xuống dòng; tên lạ để nguyên; (3) ngày, số liệu, họ tên như v1; (4) loại bài T1 còn lỗi che tên không sửa ngược chắc được (lỗi nhận dạng chữ trong tên bộ, "[Họ và tên]" ở dòng ngày): 22 bài train, 1 bài valid.
  - Kết quả v2: train 1.115 ví dụ (709/715 bài T1 đổi), valid 113; thay 840 ngày, 3.904 tên cơ quan, 402 họ tên, 109 số liệu. Mã băm: train `9eb19e82…`, valid `5143b481…`. Răng `--rang` có thêm ca: bộ có trong đầu vào giữ nguyên kèm động từ; "Phó Thủ tướng [Họ và tên] giao" không bị sửa thành "Bộ Ngoại giao".
  - v2 KHÔNG ĐẠT AI kiểm lần 2 (`ai_kiem_du_lieu_l13_v2.json`): xóa nhầm 10/12 (mất chữ 1/12, khó đọc 0/12). Nguyên nhân: so cả chuỗi tên thay vì tên lõi ("Ủy ban nhân dân tỉnh Thái Nguyên" ≠ "UBND tỉnh Thái Nguyên" của trích yếu); bỏ qua mục "Bộ máy tại ngày ban hành" (có trong mọi lời yêu cầu T1, liệt kê tên các bộ và Thủ tướng); bước sửa ngược khôi phục "Bộ trưởng Bộ Giao thông vận tải" rồi bước làm trống xóa lại.
  - v3: so theo tên lõi (tỉnh; tên bộ; "Sở X"), không phân biệt "Ủy/UBND", "uý/úy", "oá/óa"; tên có trong đầu vào ở bất cứ đâu (kể cả mục bộ máy, tư liệu) thì giữ; gộp họ bị nhận dạng sai đứng ngay trước họ tên ("Mãi Văn Chính"). Kết quả: train 1.115, valid 113; 639/715 bài T1 đổi; sửa ngược 715 chỗ; thay 840 ngày, 384 tên cơ quan, 402 họ tên, 109 số liệu. Mã băm: train `b8ab520f…`, valid `b7b751b8…`. AI kiểm lần 3 (`ai_kiem_du_lieu_l13_v3.json`) KHÔNG ĐẠT: xóa nhầm 3/12 (mất chữ 1/12, khó đọc 0/12). Nguyên nhân: sửa ngược luôn ra "Bộ" kể cả sau "Giám đốc", "Chánh Văn phòng" (phải là "Sở"); "Sở <ngành>" bị làm trống dù tên ngành có trong mục bộ máy; sót họ khi giữa họ và tên là khoảng trắng lạ.
  - v4: sửa ngược thành "Bộ X" chỉ khi ngay sau "Bộ trưởng"/"Thứ trưởng", hoặc khi không có chức danh, đuôi nhiều chữ và cơ quan ban hành là trung ương; còn lại không đoán, bài bị loại; tên lõi của sở là tên ngành; họ đứng ngay trước "[Họ và tên]" (so không dấu) được gộp vào. Kết quả: train 1.071, valid 111 (loại 66 + 3 bài không sửa ngược chắc được); 593/715 bài T1 đổi; sửa ngược 660 chỗ; thay 722 ngày, 216 tên cơ quan, 382 họ tên, 100 số liệu. Mã băm: train `fd6802f8…`, valid `3b826954…`. **AI kiểm lần 4 ĐẠT** (`ai_kiem_du_lieu_l13_v4.json`, mẫu 12 cặp mới): xóa nhầm 0/12, mất chữ 0/12, khó đọc 0/12; sửa ngược đúng ở cả 10 bản có sửa. Còn sót (chỉ ghi nhận) 10/12: danh sách tỉnh ở Kính gửi, tổ chức ngoài sổ bộ máy (BHXH, tổng công ty), tên người ký bị lỗi nhận dạng chữ. Đây là giá của quy tắc "không chắc thì không đụng": dữ liệu v4 dạy để trống ngày, số liệu, họ tên, tên cơ quan trong sổ bộ máy, chưa dạy để trống mọi tên tổ chức.
  - Không đưa tệp dữ liệu vào git (dựng lại từ `m7b/train.jsonl.xz` bằng lệnh trên).
- **Đính chính số đo QĐ-61:** bộ đo QĐ-61 đối chiếu bản nháp với lời yêu cầu GỐC, thiếu phần tư liệu tra cứu và mục bộ máy mà mô hình thật sự nhận ở giao thức 2.0, nên tính cả tên được cung cấp là "tự thêm". Đo lại đúng (`do_qd62.py`, lời yêu cầu đã làm giàu như `chay_mlx.py --tra-cuu`), cấu hình sản phẩm v6 (m11), 194 bài: bất kỳ 77,3% (QĐ-61 báo 95,4%); tên người 6,2% (8,2%); tên cơ quan 25,3% (86,1%); ngày 71,1% (72,2%); số liệu 6,7% (7,7%). Kết luận chính của QĐ-61 vẫn đứng (mô hình tự điền phần lớn bản nháp, chủ yếu ngày tháng), nhưng mức độ nhỏ hơn đã báo.
- **Sửa bộ bắt trước khi đo (lỗi biên, phát hiện khi đọc dữ liệu và từ AI kiểm QĐ-61):** "Phát triển" là một phần tên ("Bộ Nông nghiệp và Phát triển nông thôn" bị cắt còn "… và Phát"); dừng tên cơ quan trước "biết"; tên cơ quan xuống dòng giữa chừng (dòng sau viết thường) là một tên. Răng `thu_rang_tu_them.py` thêm 3 ca, 20/20 ĐẠT. Số đo QĐ-61 dùng bản cũ; mọi nhánh QĐ-62 (cả mốc v6) đo bằng bản này.
- **Đóng băng:** bộ bắt `ban_soan_thao/loi.py`, bộ dựng `scripts/m16_du_lieu_l13.py` và bộ đo `scripts/do_qd62.py` dùng cho mọi nhánh là bản ở commit `69d86f1`.
- **Các nhánh** (`scripts/chay_qd62_mac.sh <đêm>`, mỗi nhánh cùng cấu hình v6: rank 16, scale 20, 16 lớp cuối, 3.072 token, batch 1, grad checkpoint, mask prompt, 800 vòng, LR khởi động 50 vòng rồi cosine 1e-5 → 1e-6; chọn checkpoint theo val loss trên `m16/valid`):
  - Đêm 1: A0 đo bộ nhớ, tốc độ 14B (`do_14b_mac.sh`, cổng: đỉnh T1 ≤ 20 GB, swap không tăng); B1 `8B-L13`: Qwen3-8B-4bit tiếp từ v6 trên `m16` (ứng viên sản phẩm).
  - Đêm 2: B2 `14B-L13`: Qwen3-14B-4bit từ gốc trên `m16`. Chỉ chạy khi A0 đạt cổng.
  - Đêm 3: B3 `8B-L13-goc`: Qwen3-8B-4bit từ gốc trên `m16` (đối chứng công bằng với B2: cùng điểm xuất phát, cùng dữ liệu, cùng cấu hình).
  - Mỗi nhánh sinh bài 41 đề m3 T1 và 153 đề m12, giao thức 2.0 cấu hình sản phẩm (`VBHC_SOT_BAN=v1.1 VBHC_TRA_CUU=m11`, phạt lặp 1.1, cửa sổ 64, chặn lặp khối).
- **Đo** (`scripts/do_qd62.py`, 194 bài): tỷ lệ bài có thông tin tự thêm (bất kỳ, tên người, tên cơ quan, ngày, số liệu), tỷ lệ bài có địa danh "[Họ và tên]" và có tên bộ bị nuốt, số chỗ trống mỗi bài, điểm T1 và điểm thể thức (`cham_diem.py`). Đầu vào đối chiếu = lời yêu cầu đã kèm tư liệu tra cứu và mục bộ máy. **Mốc v6** (`ket_qua/m11`, `ket_qua/m12`): bất kỳ 77,3%; tên người 6,2%; tên cơ quan 25,3%; ngày 71,1%; số liệu 6,7%; địa danh "[Họ và tên]" 38,1%; tên bộ bị nuốt 28,4%; 13,1 chỗ trống mỗi bài; T1 98,2; thể thức 93,3.
- **Ngưỡng ghi TRƯỚC khi có kết quả:**
  - B1 thay v6 làm mặc định của Bàn soạn thảo khi đạt đủ: bất kỳ ≤ 47,3% (giảm ≥ 30 điểm % so với mốc đo đúng 77,3%; quy tắc "giảm ≥ 30 điểm %" giữ nguyên, chỉ mốc đổi do đính chính đo); tên người ≤ 2,0%; địa danh "[Họ và tên]" ≤ 2,0% và tên bộ bị nuốt ≤ 2,0% (thêm 18/12 khi phát hiện lỗi dữ liệu v6, trước khi có bất kỳ kết quả huấn luyện nào); T1 ≥ 97,2 và thể thức ≥ 92,3 (giảm không quá 1 điểm); và AI kiểm mù nội dung trên 13 đề (đúng việc, đúng vai, văn phong; thang 0–6, bỏ tiêu chí "không bịa") không kém v6 quá 0,5 điểm trung bình.
  - 14B đáng dùng tiếp khi B2 hơn B3 ít nhất 2 điểm thể thức hoặc ít nhất 10 điểm % ở "bất kỳ" (chiều tốt), với điều kiện huấn luyện xong 800 vòng không tràn bộ nhớ. Ngược lại: giữ 8B, ghi số đo thời gian, bộ nhớ của 14B làm kết quả phương pháp.
  - Không nới ngưỡng sau khi có số. Bản thử nào trượt vẫn công bố số.

**QĐ-62 · ghi chú 18/12 16:35 (lần chạy đầu trên máy Mac dừng ở cổng mã băm).** Máy Mac ra m16/train.jsonl = 86c5672e8548d2b6, khác bản đã kiểm fd6802f82613ae08. Nguyên nhân: m7b/train.jsonl cục bộ trên Mac là bản 26/11 trước khi che PII (5 dòng còn biển số xe thật), còn bản công khai m7b/train.jsonl.xz đã che; m16 được dựng và AI kiểm từ bản .xz. Sửa: bộ dựng luôn giải nén train.jsonl.xz ra m16/.nguon_train.jsonl, không đọc m7b/train.jsonl cục bộ. Logic làm trống không đổi; mã băm đầu ra vẫn fd6802f82613ae08 / 3b8269543b426b38, kể cả khi m7b/train.jsonl cục bộ bị thay. Cổng mã băm giữ nguyên, không nới.

**QĐ-62 · ghi chú 18/12 17:10 (cổng A0).** Kết quả A0 lần 1: T1 14B cấu hình v6 chạy hết, đỉnh 13,04 GB, 29,4 tok/s (8B: 60,8; chậm 2,07 lần), ước 4,7 giờ cho 800 vòng; T2 14B 40 lớp đỉnh 12,88 GB. Nhưng swap toàn máy tăng 2744→3524 MB trong T1. Cổng đăng ký ở trên là "đỉnh ≤ 20 GB, swap không tăng"; mã cổng trong chay_qd62_mac.sh và dòng tóm tắt của do_14b_mac.sh chỉ xét đỉnh nên in "ĐẠT". Đó là lỗi mã, không phải kết quả: theo cổng đã viết, **A0 lần 1 KHÔNG ĐẠT**. Sửa mã cổng cho khớp chữ (commit 57b4883). Quyết định trước khi đo tiếp: đầu đêm 2 đo lại ĐÚNG MỘT lần, chỉ T1, cùng cổng, mô hình đã tải sẵn, khuyến nghị tắt ứng dụng nặng; lần đo lại quyết định có chạy B2 hay không, không đo lần thứ ba, không nới cổng. Lý do cho phép một lần đo lại: swap là số toàn máy, T1 trùng lần tải 8,3 GB đầu tiên, và T2 (nặng hơn) chạy ngay sau không làm swap tăng; nhưng đó chỉ là giả thuyết, không đủ để tự tuyên bố đạt.

**QĐ-62 · ghi chú 18/12 17:30 (chuẩn bị đọc kết quả, ghi trước khi có bài nào của B1).**
- Chấm mù nội dung: `scripts/qd62_cham_mu.py` (13 đề cố định của phiên M7: T1-0005, 0008, 0009, 0010, 0012, 0018, 0019, 0020, 0025, 0026, 0028, 0035, 0041; thang A+B+C 0–6; xáo theo hạt giống từ nhãn phiên). Mốc v6 = `ket_qua/m11/p20_v6_m11.jsonl` (cùng cấu hình m11 với B1). Người chấm: tác tử mới, chỉ đọc phiếu và hướng dẫn, theo `docs/qd62_giao_viec_cham_mu.md` (có dặn không cộng, không trừ vì chỗ trống luật 13; ghi rõ giới hạn độ mù).
- Xét cổng: `scripts/qd62_cong.py b1` và `b2b3`, ngưỡng chép nguyên từ mục ngưỡng ở trên; ghi `ket_qua/qd62/cong_*.json`.
- Đưa lên sản phẩm: mô hình mặc định nay đọc từ `mo_hinh/mac_dinh.json` (loi.py, may_chu.py, bản web, dung_trang_thu.py); với tệp hiện tại mọi thứ vẫn là v6, đo lại mốc v6 bằng do_qd62.py ra trùng `do_v6_moc.json`, kiem_nhanh.sh đạt hết. `scripts/qd62_len_san_pham.py` chỉ chạy khi `cong_b1.json` có `dat_du = true`: chép bộ tinh chỉnh B1 vào `mo_hinh/vbhc_v1_1_8b` (tên sản phẩm "VBHC v1.1 8B"), đổi `mac_dinh.json`, giữ v6 ở khóa `truoc_do` để lùi lại. Đã chạy thử trên bản sao kho với số giả: dừng đúng khi chưa qua cổng; khi cho qua thì dựng trang web được và thu_trang_web.py đạt 13/13.

**QĐ-62 · ghi chú 18/12 19:10 (bộ chọn checkpoint của B1).** Val loss B1 trên `m16/valid`: vòng 1 (= v6) 0,926; vòng 200 0,936; vòng 400 0,967, tăng dần. Theo quy tắc đã đăng ký (chọn theo val loss), nhiều khả năng bộ chọn lấy vòng 1, tức chính v6, và B1 trượt cổng mà không thử được giả thuyết. Lý do: val loss tính trên mọi token của văn bản; phần làm trống luật 13 chỉ là một phần rất nhỏ, còn huấn luyện tiếp trên dữ liệu v6 đã học làm loss phần nội dung tăng (học thuộc). Val loss vì vậy không phải thước đo tốt cho mục tiêu này. Đây là lỗi thiết kế của tôi khi đăng ký, ghi rõ ở đây.
- Phương án, quyết định trước khi có bất kỳ số đo nào trên bộ đề: thêm chế độ `bash -s 1b`. Chế độ này chờ đêm 1 xong; nếu bộ chọn lấy vòng 1 thì sinh bài bằng checkpoint vòng 800 (hết lịch cosine, đúng "800 vòng như v6"), nhãn `B1v800_8b_l13`; nếu bộ chọn lấy vòng khác thì không làm gì. Chỉ một ứng viên thay thế, chọn không nhìn bộ đề; cổng giữ nguyên. Kết quả của `B1v800` được báo kèm ghi chú "lệch đăng ký ở bước chọn checkpoint". Kết quả của B1 theo đúng đăng ký (nếu là v6) vẫn công bố.
- Hệ quả cho đêm 2, 3 (huấn luyện từ gốc): không có checkpoint vòng 1, nên rủi ro này không xảy ra; vẫn chọn theo val loss như đăng ký.

**QĐ-62 · ghi chú 18/12 20:02.** B1 huấn luyện xong 19:49. Val loss: vòng 1 0,926; 200 0,936; 400 0,967; 600 0,983; 800 0,774. Bộ chọn đã đăng ký lấy vòng 800, nên B1 theo đúng đăng ký; chế độ `1b` không cần dùng (nếu chạy sẽ tự thoát). Lo ngại ở ghi chú 19:10 không xảy ra; vẫn giữ ghi chú đó vì nhận xét "val loss trên mọi token là thước đo kém cho luật 13" còn đúng. Tốc độ TB 54,4 tok/s; sinh bài ~29 giây/bài.

**QĐ-62 · kết quả B1 (18/12 21:40).** Đo đủ 194 bài bằng bộ bắt đóng băng (`ket_qua/qd62/do_B1_8b_l13.json`, `cong_b1.json`):

| Chỉ số | v6 | B1 | Cổng | |
| --- | --- | --- | --- | --- |
| Bài có thông tin tự thêm | 77,3% | 39,2% | ≤ 47,3% | đạt |
| Tên người tự thêm | 6,2% | 2,1% | ≤ 2,0% | **trượt** |
| Địa danh "[Họ và tên]" | 38,1% | 0% | ≤ 2,0% | đạt |
| Tên bộ bị nuốt | 28,4% | 3,1% | ≤ 2,0% | **trượt** |
| T1 | 98,2 | 98,4 | ≥ 97,2 | đạt |
| Thể thức | 93,3 | 93,4 | ≥ 92,3 | đạt |
| Nội dung chấm mù 13 đề (0–6, AI kiểm, mô phỏng) | 2,62 | 2,92 | ≥ v6 − 0,5 | đạt (B1 thắng 6, hòa 3, thua 4) |

Không có cổng: ngày tự thêm 71,1% → 12,4%; số liệu 6,7% → 3,6%; tên cơ quan 25,3% → 26,8%; chỗ trống mỗi bài 13,1 → 16,7.
- **Kết luận theo đăng ký: B1 KHÔNG ĐẠT, không thay v6.** Không nới cổng.
- Rà tay các bài bị đếm ở hai cổng trượt (`ra_tay_cong_truot_B1.json`, Claude rà, không mù, chỉ để chẩn đoán): tên người 2/4 là bắt nhầm ("Thái Lan", "Thái Thụy": họ "Thái"); tên bộ bị nuốt 3/6 là bắt nhầm (động từ "truyền đạt", "đồng chủ trì", "báo cáo" sau "Bộ trưởng [Họ và tên]"). Lỗi thật: 2/194 và 3/194. Không dùng để đổi kết luận, vì cùng bộ bắt cũng đếm mốc v6 và cổng đã ghi theo bộ bắt.
- Người chấm mù ghi một bài B1 "để trống cả ngày đã cho trong yêu cầu": dấu hiệu làm trống quá tay, cần đo ở vòng sau.
- Đầu ra thô của B1 chưa đưa lên kho công khai: một bài m12 có chuỗi biển số xe `36A-…` (cũng có trong đầu ra v7 ở m9), có thể mô hình học thuộc từ dữ liệu trước khi che (QĐ-25). Rà đầu ra mô hình đã công bố: 54 chuỗi dạng biển số trong các tệp kết quả v2–v7, phần lớn có vẻ bịa. Chờ đầu mối quyết cách xử lý.

## QĐ-63 · Đưa B1 thành VBHC v1.1 8B (đầu mối nhận dù trượt 2 cổng); che biển số trong đầu ra đã công bố
- **Ngày:** 18/12/2026. **Người quyết:** đầu mối Nguyễn Cảnh Lâm, sau khi xem bảng kết quả QĐ-62.
- **Quyết định 1 · mô hình sản phẩm:** chọn "Nhận B1 làm v1.1". B1 trượt hai cổng ghi trước (tên người tự thêm 2,1% > 2,0%; tên bộ bị nuốt 3,1% > 2,0%), đạt năm cổng còn lại, và tốt hơn v6 ở mọi chỉ số đã đo trừ tên cơ quan tự thêm (25,3% → 26,8%). Kết luận của QĐ-62 vẫn là "B1 không đạt theo đăng ký"; việc nhận là quyết định của người nghiệm thu, ghi rõ trong `mo_hinh/vbhc_v1_1_8b/README.md` và `mo_hinh/mac_dinh.json` (`cong_truot`, `dau_moi_nhan`). Máy không tự nhận.
  - Bộ tinh chỉnh: `mo_hinh/vbhc_v1_1_8b` (checkpoint vòng 800, sha256 `8c4ace91…`), mặc định của Bàn soạn thảo qua `mo_hinh/mac_dinh.json`; v6 giữ nguyên ở `mo_hinh/vbhc_v1_8b`, lùi lại bằng khối `truoc_do`.
  - Trang thử trên web phát lại đầu ra của v1.1 (`ket_qua/qd62/p20_B1_8b_l13_m3.jsonl`, `…_m12.jsonl`).
  - K2 với mô hình giả: phần so đường ống 2.1 ghim tệp v6 đã công bố (`VBHC_GIA_M3`); phần mặc định chạy với mô hình mặc định. kiem_nhanh.sh đạt hết; thu_trang_web.py 13/13; nghiệm thu chỗ trống C1–C5 đạt.
  - Việc kèm theo (vòng sau): sửa bộ bắt nhầm ("Thái Lan", "Thái Thụy" vì họ "Thái"; động từ "truyền đạt", "đồng chủ trì", "báo cáo" sau "Bộ trưởng [Họ và tên]"), ghi lại ngưỡng, đo lại cả v6 và v1.1 bằng bộ bắt mới; dữ liệu: dạy làm trống tên tổ chức ngoài sổ bộ máy, kiểm việc làm trống quá tay (người chấm mù ghi một bài để trống ngày đã cho).
- **Quyết định 2 · biển số:** chọn "Che hết bằng [BIỂN SỐ]". `scripts/che_bien_so_dau_ra.py` (luật BIEN_SO của QĐ-25) che 32 chuỗi trong 13 tệp đầu ra mô hình (v2–v7, v6 m11, v1.1 m12); không đụng `ket_qua/thu_rang/` (câu cài giả để thử bộ che). Kiểm: điểm `cham_diem.py` của 13 tệp và số đo `do_qd62.py` của v6, v1.1 trước và sau khi che trùng từng ký tự. `kiem_k1.py mac` che đầu ra mới y như vậy trước khi so với tệp đã công bố. Ghi nhận thêm: `bang_xep_hang.py` dựng lại hôm nay lệch 6 số so với `bang_xep_hang.json` đã công bố ở các dòng giao thức 2.0, lệch này có từ trước và không do việc che (dựng lại trên tệp chưa che ra cùng kết quả); để kiểm riêng.

**QĐ-62 · ghi chú 18/12 21:50 (A0 đo lại, đêm 2).** Đầu mối chạy `bash -s 2` lúc 21:35, sớm hơn kế hoạch một ngày (máy rảnh sau đêm 1). A0 đo lại đúng một lần như đã ghi: T1 14B cấu hình v6 chạy hết, đỉnh 13,04 GB, swap 3276→3276 MB (không tăng), 35,8 tok/s, 445 giây. **Cổng A0 ĐẠT.** B2 (14B từ gốc trên m16) bắt đầu huấn luyện 21:43.

**QĐ-62 · kết quả B2 (19/12 05:25, mô tả, chưa kết luận 14B so với 8B).** B2 = Qwen3-14B-4bit học từ gốc trên m16, cấu hình v6, huấn luyện 21:43–02:33 (4 giờ 50 phút, 30,8 tok/s TB, không hết bộ nhớ), val loss vòng 1/200/400/600/800 = 1,666/1,030/1,021/1,017/0,812, chọn vòng 800; sinh 194 bài 02:33–04:41. Đo bằng bộ bắt đóng băng (`do_B2_14b_l13.json`; che biển số không đổi số đo, không có chuỗi nào cần che):

| Chỉ số | v6 | v1.1 (B1) | B2 14B |
| --- | --- | --- | --- |
| Bài có thông tin tự thêm | 77,3% | 39,2% | 30,9% |
| Tên người tự thêm | 6,2% | 2,1% | 3,6% |
| Tên cơ quan tự thêm | 25,3% | 26,8% | 27,8% |
| Ngày tự thêm | 71,1% | 12,4% | 3,1% |
| Số liệu tự thêm | 6,7% | 3,6% | 0,5% |
| Địa danh "[Họ và tên]" | 38,1% | 0% | 0% |
| Tên bộ bị nuốt | 28,4% | 3,1% | 0% |
| T1 | 98,2 | 98,4 | 98,6 |
| Thể thức | 93,3 | 93,4 | 94,6 |

B2 và B1 khác nhau hai điều (cỡ mô hình và điểm xuất phát: B1 tiếp từ v6), nên bảng này không trả lời câu hỏi 14B có hơn 8B không. Câu đó chờ B3 (8B từ gốc, cùng dữ liệu, cùng cấu hình) và cổng `qd62_cong.py b2b3` đã ghi trước.

## QĐ-64 · Bỏ B3; nâng 14B: B4 = 14B tiếp từ B2 trên m17
- **Ngày:** 19/12/2026 06:35–07:30. **Người quyết:** đầu mối ("Tại sao phải quay về 8B chỉ để so sánh, tôi cần thực tế hơn là làm sao tăng khả năng của mô hình 14B").
- **B3 hủy.** Câu "14B có hơn 8B cùng điều kiện không" của QĐ-62 để ngỏ; cổng `qd62_cong.py b2b3` không dùng.
- **Lỗi còn lại của B2, rà tay trên 194 bài:** tên cơ quan tự thêm 27,8% (74 cờ: chủ yếu "Ủy ban nhân dân tỉnh X" với X không có trong đề, tên bộ; một bài ghép nhầm địa danh "Hà Thái Nguyên"); tên mẫu kiểu "Ông Nguyễn Văn A, Bà Trần Thị B" ở 4 bài (thói quen của 14B gốc: không bài m16 nào có kiểu này) và một số điện thoại bịa.
- **Nguyên nhân dữ liệu:** `m16/thong_ke.json` ghi 294/671 bài T1 mẫu vẫn còn tên cơ quan không có trong đầu vào (ngoài từ điển sổ bộ máy, nhiều tên lỗi nhận dạng chữ: "Bộ Giao thông vậu tải", "Bộ Siêu chí 4 uốc gia"). Tức gần nửa bài mẫu dạy viết tên cơ quan ngoài đầu vào.
- **m17** (`scripts/m17_du_lieu.py`, tất định, sha256 train `fc17c787e401762a`): m16 bỏ 294 bài T1 đó (luật đầu mối "không có dữ liệu chuẩn đủ tin cậy thì loại bỏ"), nhân đôi 377 bài T1 còn lại; 400 bài T2–T4 giữ; 1.154 dòng. Không thêm chữ mới, chỉ lọc và lặp bài m16 đã qua AI kiểm, nên không cần vòng AI kiểm mới. Valid = m16/valid.
- **B4** (`chay_qd62_mac.sh` chế độ `4`): Qwen3-14B-4bit tiếp từ B2 (`tot_nhat_B2_14b_l13`), cấu hình v6 (16 lớp, hạng 16, 3.072 token, 800 vòng, cosine 1e-5→1e-6), chọn checkpoint theo val loss trên m16/valid trong các vòng 200–800 (không chọn vòng 1 = chính B2). Sinh 194 bài như B2.
- **Chỉ số thêm** (`scripts/do_qd64.py`, ghi trước): `ten_mau` (bài có họ tên kết bằng một chữ cái in hoa sau Ông/Bà/đồng chí), `sdt_bia` (số điện thoại không có trong lời yêu cầu), `giay_tv` (giây sinh trung vị). Mốc: v6 0%/0%/23,0 s; v1.1 0%/0%/22,8 s; B2 2,1%/0,5%/36,2 s.
- **Cổng để B4 thay v1.1 trong sản phẩm** (`scripts/qd64_cong.py`, ghi trước khi chạy): tên cơ quan tự thêm ≤ 17,8% (giảm ≥ 10 điểm % so với B2); tên người ≤ 2,1%; tên mẫu ≤ 1%; số điện thoại bịa = 0; bài có thông tin tự thêm ≤ 30,9%; địa danh "[Họ và tên]" ≤ 2%; tên bộ bị nuốt ≤ 2%; T1 ≥ 97,4; thể thức ≥ 93,4; sinh trung vị ≤ 60 giây/bài trên M1 Max; nội dung chấm mù 13 đề ≥ v1.1 − 0,5. Bộ bắt QĐ-61 giữ đóng băng (bắt nhầm đã biết vẫn tính).
- **Bước sau nếu B4 còn sót:** huấn luyện theo cặp (DPO/ORPO) với bài sai của chính 14B làm mẫu "không nên" và bản đã để trống làm mẫu "nên".

**QĐ-64 · ghi chú 19/12 08:20 (val loss là số đo nhiễu).** B4 mở đầu bằng val loss của chính B2 vòng 800 trên cùng `m16/valid`: 0,993, trong khi nhật ký B2 ghi 0,812 cho đúng checkpoint đó. Đọc mã `mlx_lm/tuner/trainer.py` (mlx-lm 0.32.2): `evaluate` lấy lô qua `iterate_batches`, hàm này xáo thứ tự lô bằng `np.random.permutation` không cố định hạt giống; với `--val-batches 60` trên 111 bài kiểm định, mỗi lần đo là một tập con ngẫu nhiên 60/111 khác nhau. Vì vậy các bước nhảy kiểu 0,983 → 0,774 (B1) và 1,017 → 0,812 (B2) ở vòng cuối phần lớn là nhiễu chọn mẫu, và việc chọn checkpoint theo val loss ở B1, B2 (và B4 đang chạy) gần như ngẫu nhiên giữa các vòng. Kết luận về B1, B2 không đổi, vì chúng được xét bằng bài sinh thật trên 194 đề, không bằng val loss. B4 vẫn theo quy tắc đã ghi (chọn trong vòng 200–800). Sửa cho các lần sau: `chay_qd62_mac.sh` nhận `VAL_BATCHES` (đặt `-1` = đo đủ 111 bài, cùng một tập mỗi lần, tốn thêm khoảng 7 phút mỗi lần đo với 14B); các lần huấn luyện mới sẽ ghi rõ dùng `VAL_BATCHES=-1`.

**QĐ-64 · ghi chú 19/12 12:15 (B4 dừng giữa chừng).** Huấn luyện B4 dừng lúc 11:56 ở khoảng vòng 700–750/800 với lỗi `[METAL] Command buffer execution failed: Impacting Interactivity (kIOGPUCommandBufferCallbackErrorImpactingInteractivity)`: macOS ngắt việc tính trên GPU khi nó làm chậm phản hồi màn hình, tức lúc máy đang được dùng việc khác (tốc độ đã tụt từ ~30 xuống 16–18 tok/s từ vòng 550). Không phải hết bộ nhớ. Script in nhầm "XONG" dù huấn luyện lỗi; đã sửa (`chay_qd62_mac.sh` in "DỪNG VÌ LỖI" và thoát mã khác 0). Checkpoint còn: vòng 200, 400, 600, val loss (tập con ngẫu nhiên, nhiễu) 0,979 / 1,025 / 0,894. Áp đúng quy tắc chọn đã ghi (val loss thấp nhất trong các vòng có, không chọn vòng 1) trên các vòng đã có: **B4 = vòng 600**. Lệch so với kế hoạch: B4 học 600 vòng, không đủ 800, lịch LR cosine chưa về cuối. Không huấn luyện lại; chế độ `4s` chỉ sinh 194 bài với vòng 600. Cổng QĐ-64 giữ nguyên.

**QĐ-64 · kết quả B4 (19/12 15:40).** B4 = Qwen3-14B tiếp từ B2 trên m17, checkpoint vòng 600 (huấn luyện dừng ở ~700 vì macOS ngắt GPU), sinh 194 bài 12:49–15:14. Đo bằng bộ bắt đóng băng và `do_qd64.py`; chấm mù 13 đề với v1.1 (AI kiểm, mô phỏng). `qd64_cong.py`:

| Chỉ số | v1.1 | B2 | B4 | Cổng | |
| --- | --- | --- | --- | --- | --- |
| Bài có thông tin tự thêm | 39,2% | 30,9% | 21,1% | ≤ 30,9% | đạt |
| Tên cơ quan tự thêm | 26,8% | 27,8% | 15,5% | ≤ 17,8% | đạt |
| Tên người tự thêm | 2,1% | 3,6% | 1,5% | ≤ 2,1% | đạt |
| Tên mẫu "Nguyễn Văn A" | 0% | 2,1% | 0% | ≤ 1% | đạt |
| Số điện thoại bịa | 0% | 0,5% | 0% | 0 | đạt |
| Ngày tự thêm | 12,4% | 3,1% | 4,6% | — | |
| Số liệu tự thêm | 3,6% | 0,5% | 3,1% | — | |
| Địa danh "[Họ và tên]" / tên bộ nuốt | 0% / 3,1% | 0% / 0% | 0% / 0% | ≤ 2% | đạt |
| T1 | 98,4 | 98,6 | 98,5 | ≥ 97,4 | đạt |
| Thể thức | 93,4 | 94,6 | 93,1 | ≥ 93,4 | **trượt** |
| Sinh trung vị (giây/bài) | 22,8 | 36,2 | 40,1 | ≤ 60 | đạt |
| Nội dung chấm mù (0–6) | 3,08 | — | 3,15 | ≥ v1.1 − 0,5 | đạt (thắng 4, hòa 4, thua 5) |

- **Kết luận theo cổng: B4 KHÔNG ĐẠT** (thể thức 93,1 < 93,4). Không nới cổng. v1.1 vẫn là mô hình sản phẩm.
- Chẩn đoán phần thể thức (chỉ để hiểu, không đổi kết luận): B4 thiếu khối kết thúc nhiều hơn B2: thiếu "Nơi nhận" (L09) 42/194 bài so với 33 ở B2, thiếu "Lưu VT" (L10) 42 so với 33, thiếu chức vụ người ký (L11) 44 so với 37; trong mọi bài bị đếm, chữ "Nơi nhận" vắng hẳn (không phải bị cắt do giới hạn độ dài: độ dài trung vị B4 1.886 ký tự, B2 2.033). Giả thuyết: 294 bài bị loại khỏi m17 mang nhiều khối kết thúc đầy đủ; B4 chỉ học 600 vòng.

## QĐ-65 · Không dùng người thật trong giai đoạn này; mọi vai con người do hội đồng agent mô phỏng
- **Ngày:** 20/12/2026 12:10. **Người quyết:** đầu mối ("Chúng ta sẽ không có bất kỳ một con người thật nào trong những lần đang soạn thảo, đang triển khai trong giai đoạn này… Tất cả những việc con người thật, bạn đều thành lập một hội đồng agent, đóng vai nghiên cứu rõ hành vi insight của họ, phản biện chéo và đưa ra bản kết luận mô phỏng… trừ khi ra kết quả cuối cùng mà chính tôi là người nghiệm thu").
- **Luật:** việc trước đây chờ người thật (cán bộ dùng thử, người soát 16 văn bản, người chấm) nay giao cho hội đồng agent gồm ba lớp: (1) nghiên cứu hành vi từ nguồn công khai, có dẫn nguồn; (2) các agent đóng vai, mỗi vai một agent mới, làm việc độc lập và mù với tên hệ; (3) agent phản biện chéo soát độ thật của các vai, rồi một agent tổng hợp kết luận theo ngưỡng ghi trước. Người duy nhất là đầu mối, ở khâu nghiệm thu cuối.
- **Giữ nguyên luật cũ "không bịa người chấm":** mọi kết quả hội đồng gắn nhãn "Hội đồng mô phỏng (AI đóng vai, không phải người thật)", không bao giờ ghi là ý kiến của người. Ngưỡng đặt trước khi hội đồng chạy, không sửa sau khi xem kết quả.
- **Phiên 1 · hội đồng mô phỏng cán bộ dùng thử bản nháp** (thay buổi thử 30 phút trong Doc "Thử nghiệm Bàn soạn thảo"): 6 vai cán bộ (văn thư UBND cấp xã; công chức văn phòng – thống kê cấp xã; chuyên viên Sở; chánh văn phòng Sở ký duyệt; chuyên viên vụ pháp chế Bộ; lãnh đạo phòng chuyên môn cấp tỉnh), mỗi vai 3 đề trong bộ 13 đề phiên M7, mỗi đề có hai bản nháp A/B mù (v1.1 và B4, thứ tự xáo cố định), kèm cờ "Máy tự thêm" và lỗi thể thức như Bàn soạn thảo hiện. Mỗi vai làm nhiệm vụ 2 của kịch bản (xử lý cờ, chỉ ra chỗ phải điền, ước thời gian) và điền phiếu 9 câu cho từng bản, rồi chọn A hay B. Hai agent phản biện; một agent tổng hợp.
- **Ngưỡng phiên 1** (chép từ Doc, đặt trước): mở rộng thử nghiệm khi trung bình câu 1 và câu 5 ≥ 4 và câu 2 ≤ 2; sửa trước khi mở rộng khi câu 1 hoặc câu 5 < 3, hoặc có vai ước quá 15 phút cho nhiệm vụ 2. Thêm cho câu hỏi chọn mô hình: B4 được ưu tiên khi ≥ 4/6 vai chọn B4 và trung bình câu 4 (Word dùng được ngay) của B4 không thấp hơn v1.1 quá 0,5. Kết luận hội đồng là bằng chứng mô phỏng để đầu mối nghiệm thu, không tự động đổi mô hình sản phẩm.

## QĐ-66 · Đo thử (A0) huấn luyện mô hình MoE cỡ 30B trên M1 Max 32 GB
- **Ngày:** 20/12/2026. **Người giao:** đầu mối (chiến thuật 30B, nén 4/3/2-bit).
- **Chiến thuật đã chốt:** MoE thay vì 32B đặc; nén 4-bit DWQ hoặc trộn 3/4-bit; không dùng 2-bit để học (nén 2-bit thường của MLX làm hỏng mô hình, QLoRA suy giảm nặng dưới 3 bit; các cách 2-bit như LoftQ, ApiQ chưa có trên MLX). mlx-lm 0.32.2 có `LoRASwitchLinear` cho chuyên gia MoE đã nén và mã cho `qwen3_moe`, `qwen3_5_moe`.
- **Ứng viên (kích thước đo trên Hugging Face 20/12):** M1 `mlx-community/Qwen3-30B-A3B-mixed-3-4bit` 14,0 GB; M2 `mlx-community/Qwen3-30B-A3B-4bit-DWQ` 17,2 GB; M3 (tuỳ chọn) `mlx-community/Qwen3.6-35B-A3B-4bit-DWQ` 20,7 GB.
- **Đo** (`scripts/do_moe_mac.sh`): mỗi mô hình 30 vòng LoRA, 16 lớp, hạng 16, ở 2.048 và 3.072 token, dữ liệu 200 bài m16. **Cổng mỗi cấu hình (ghi trước):** mã thoát 0, không lỗi GPU/hết bộ nhớ, đỉnh ≤ 24 GB, swap không tăng. Mô hình không đạt ở 2.048 token thì script xoá bản tải của chính nó để lấy chỗ ổ đĩa (ổ máy chỉ còn ~22 GB).
- **Sau A0:** chọn cấu hình rẻ nhất đạt cổng để huấn luyện thật trên m17 (val loss đo đủ 111 bài), ngưỡng so với B4 và v1.1 sẽ ghi trước khi chạy.

### QĐ-65 · Kết quả phiên 1 (20/12/2026) · Hội đồng mô phỏng (AI đóng vai, không phải người thật)

- 6 vai × 3 đề × 2 bản (v1.1 và B4, che A/B), 2 phản biện mù khoá, 1 agent tổng hợp. Mở khoá bằng `scripts/hd65_tong_phien1.py` → `ket_qua/hd65/phien1/tong.json`. Kết luận: `ket_qua/hd65/phien1/ket_luan.md`.
- Theo ngưỡng ghi trước (không đổi): c1 = 2,36; c2 = 1,53; c5 = 2,5; phút lớn nhất 90. **Mở rộng: không đạt. Sửa trước khi mở rộng: đạt. B4 ưu tiên: không đạt** (3/6 vai chọn B4; c4 B4 1,78, v1.1 2,06).
- Phản biện 1: độ thật trung bình 3,5/5; thiên lệch đọc quá kỹ; câu 1 thiếu "không áp dụng"; số phút không có định nghĩa chung; phân đề lệch cấp; vai được xem trước dự đoán. Phản biện 2: 326 đúng / 2 sai / 4 không kiểm được (0,994); 18 lỗi cả máy và vai bỏ sót, 4 mục dựa hiểu biết ngoài hồ sơ cần đối chiếu văn bản gốc.
- Vững nhất là "sửa trước" (riêng c5 đủ kích hoạt). Không dựa vào vế c1 < 3 và vế > 15 phút. Sản phẩm giữ v1.1. Kết luận này chờ đầu mối nghiệm thu; không tự đổi gì trong sản phẩm.

### QĐ-66 · Sửa giao thức A0 trước khi đo (20/12/2026)

- Căn cứ: bản thẩm định `docs/tham_dinh_30b_macbook.md` và hai phản biện mô phỏng trong `ket_qua/hd65/tham_dinh_30b/` (AI đóng vai, không phải người thật). Chưa có phép đo 30B nào khi sửa, nên đây không phải nới cổng sau khi đo.
- `scripts/do_moe_mac.sh` bản 2: dữ liệu là 30 bài dài nhất của m17; khai `keys` (A: attention hạng 16; C: attention và chuyên gia hạng 4; B: như C nhưng hạng 16; không gắn bộ định tuyến); thêm nền M3 `Qwen3-30B-A3B-Instruct-2507-4bit`.
- **Cổng mới (ghi trước):** trần = min(24 GB, giới hạn ghim máy báo). ĐẠT khi đỉnh ≤ 90% trần; SÁT khi đỉnh ≤ trần; swap được tăng tối đa 256 MB; mã thoát 0, không lỗi GPU hay hết bộ nhớ. Chỉ cấu hình ĐẠT mới được huấn luyện đủ.
- Script chỉ xoá bản tải của chính nó khi nền đã đo xong mà ổ không đủ chỗ cho nền kế; lỗi khác thì dừng, không xoá.
- Việc còn nợ trước khi huấn luyện 30B: bước 0 (đo nền chưa tinh chỉnh trên 194 đề) và ghi ngưỡng so với bản 14 tỷ.
- **Sửa thêm 20/12 tối, vẫn trước khi đo:** lượt C, B hoặc A/2.048 gặp lỗi ngoài bộ nhớ hoặc thiếu kết quả thì script dừng ngay, không dọn bản tải, không sang nền kế, không in "XONG" (in "DỪNG GIỮA CHỪNG", mã thoát 1). Ngưỡng đo giữ nguyên. Đã thử luồng điều khiển bằng lượt giả, 7 tình huống.

## QĐ-67 · Triết lý dự án và mở rộng mục đích sử dụng

- **Ngày:** 23/12/2026 · **Người quyết:** đầu mối
- **Chốt:** thêm `docs/TRIET_LY.md` làm tài liệu nền. Pháp luật Việt Nam đang có hiệu lực là nguồn sự thật; câu trả lời về chủ quyền là hệ quả của văn bản, không khẳng định mù quáng.
- **Mở rộng:** ngoài soạn thảo, hệ thống trả lời về thủ tục hành chính và cả câu hỏi thông thường. Phần hỏi đáp chung dựa vào mô hình nền.
- **Claude bổ sung, chờ đầu mối nghiệm thu:** nguyên tắc 5 (không huấn luyện trên dữ liệu mật, nội bộ), 6 (đo năng lực chung sau tinh chỉnh) và 7 (đo trên sản phẩm hoàn chỉnh).
- **Hệ quả cho hướng 30B:** bước 0 đo thêm hai nhóm ngoài 194 đề: câu hỏi pháp luật và chủ quyền, câu hỏi thông thường. Bộ câu hỏi và ngưỡng phải ghi trước khi đo; hiện chưa soạn.
- **Lần chạy đầu 23/12, 18:39–18:44: DỪNG, chưa có số đo.** M1 không nạp được: huggingface_hub 2.4.0 với hf_xet 1.8.0 báo tải xong nhưng mảnh 2 còn 0 byte, mảnh 1 và 3 kẹt ở `*.incomplete` (mã băm đúng). Cách chữa: `scripts/tai_mo_hinh.py` tắt Xet, tải vào thư mục thường `moe_hf/ban_tai/`, kiểm SHA-256 từng tệp trọng số, dùng lại mảnh đã đúng. Ngưỡng đo giữ nguyên. Máy báo giới hạn ghim 26,80 GB nên trần là 24,00 GB.
- **Số đo M1 (23/12, 19:01–19:11):** A/3.072: đỉnh 17,32 GB, swap 0→3.273 MB, 201 tok/s, loss bình thường: KHÔNG ĐẠT vì swap (có ứng dụng khác đang mở). A/2.048: đỉnh 16,40 GB, swap giảm, script ghi ĐẠT nhưng **loss = nan**: một bài có phần đề dài quá 2.048 token nên bị cắt hết phần trả lời. Số bộ nhớ dùng được, cấu hình 2.048 thì không dùng để huấn luyện bộ m17. Script thêm luật: loss nan là KHÔNG ĐẠT (áp cho lần chạy sau).
- **Số đo M3 (23/12, 19:20–19:26), A/3.072:** đỉnh 20,50 GB (ngưỡng ĐẠT 21,60), 160 tok/s, loss bình thường, swap 1.892→2.646 MB (+753): KHÔNG ĐẠT vì swap.
- **Ghi trước khi đo lại:** swap là số của toàn máy nên có thể do ứng dụng khác. Đo lại M3 ĐÚNG MỘT LẦN (`bash -s lai`, nhãn M3L) sau khi khởi động lại máy, chỉ mở Terminal và Claude. Ngưỡng giữ nguyên. Không đạt thì chốt không đạt. Không cần đo M2 (DWQ) về bộ nhớ vì cùng cỡ 17,2 GB và cùng cấu hình.
- **M2 (4bit-DWQ), A/3.072 (23/12, 19:37–19:41):** đỉnh 20,46 GB, 219 token/giây, swap 2.606→2.590 MB, loss bình thường: ĐẠT. Nền đầu tiên qua cổng.
- **Sự cố 19:44:** lệnh đo lại (`lai`) chạy chồng lên lượt M2_C đang chạy. Lượt M3L bị macOS tắt (mã 137, swap lên 10,9 GB) nên không có số đo, không tính là lần đo lại. Ghi TRƯỚC khi M2_C ra kết quả: số swap và tốc độ của M2_C không dùng, dù đạt hay không; chỉ tham khảo đỉnh. Đo lại C một lần (M2R_C) cùng lệnh `lai`, ngưỡng giữ nguyên. Script nay từ chối chạy khi đã có lượt đo khác.
- **Đo lại 24/12, 06:07–06:34 (`lai`, ngưỡng giữ nguyên), 3.072 token. KẾT THÚC A0:**
  - M2R_C (DWQ, attention + chuyên gia): đỉnh 22,07 GB, 117 token/giây, swap 0→1.650 MB: KHÔNG ĐẠT vì swap. Chốt.
  - M3L_A (Instruct-2507, attention): đỉnh 20,50 GB, 95 token/giây, swap 1.642→1.458 MB: ĐẠT.
  - M3L_C (Instruct-2507, attention + chuyên gia): đỉnh 22,08 GB, 148 token/giây, swap 1.458→1.038 MB: SÁT.
- **Kết luận A0:** máy huấn luyện được cấu hình A trên cả hai nền 17,2 GB. Chọn A; không dùng C (vượt mức an toàn 21,6 GB trên cả hai nền). Chọn nền DWQ hay Instruct-2507 để bước 0 (chất lượng khi chưa huấn luyện) quyết định.
- **Giới hạn của phép đo:** cổng swap chỉ so đầu và cuối lượt nên phụ thuộc thứ tự: lượt đầu sau khi khởi động gánh phần macOS đẩy ứng dụng khác ra swap (M1_A và M2R_C đều bắt đầu từ 0 rồi trượt). Không sửa ngưỡng sau khi đo; ghi lại để phép đo sau có lượt làm nóng. Tốc độ cấu hình A dao động 95–219 token/giây giữa các lượt, chưa rõ nguyên nhân.

## QĐ-68 · Huấn luyện thẳng bản 30B (B5), có phần chủ quyền biển đảo
- **Ngày:** 24/12/2026 06:36. **Người quyết:** đầu mối ("Trực tiếp bước vào quá trình huấn luyện bản 30 tỉ tham số. Bỏ qua bước đo để so sánh… đặc biệt vấn đề chủ quyền biển đảo").
- **Bỏ bước 0** (so 30B chưa huấn luyện với 14B). Hệ quả: chọn nền theo suy đoán, và sau này không tách được phần nào do huấn luyện, phần nào do nền.
- **Nền:** `Qwen3-30B-A3B-Instruct-2507-4bit` (bản mới hơn, không có chế độ suy nghĩ, bộ định tuyến 8 bit). Cấu hình A của A0: LoRA hạng 16, chỉ attention, 16 lớp cuối, 3.072 token (đỉnh đo được 20,50 GB).
- **Dữ liệu m18:** 1.154 dòng m17 + 241 dòng hỏi đáp pháp luật (`scripts/m18_phap_luat.py`, tất định): 98 dòng chủ quyền (49 câu hỏi, mỗi câu một bản có tư liệu và một bản không), còn lại là tra điều khoản khác và 30 dòng "thiếu căn cứ". Mã băm phần ghép: `c6aa25ad7a19428e`.
- **Câu trả lời mẫu** = trích nguyên văn từ `sot/phap_luat/nguon.jsonl` (Hiến pháp 2013, Luật Biển Việt Nam, Luật Biên giới quốc gia, NQ 1659 và 1667/NQ-UBTVQH15, QĐ 194-HĐBT) + tên văn bản, điều khoản + một câu mở đầu cố định. **Câu hỏi, 11 câu mở đầu (`KHUNG`) và mẫu câu "thiếu căn cứ" do Claude soạn; chờ đầu mối nghiệm thu.**
- **Giới hạn nguồn:** NQ 1659, 1667 lấy từ bản chép ở trang thứ cấp; QĐ 194 lấy từ trích đoạn kết quả tìm kiếm; Luật Biển và Luật Biên giới là bản gốc chưa hợp nhất sửa đổi, nên đã bỏ các điều nhắc chính quyền địa phương và phần lớn điều của Luật Biên giới. Cần đối chiếu bản hợp nhất chính thức trước khi phát hành.
- **Liên hệ TRIET_LY nguyên tắc 3:** bản không kèm tư liệu dạy mô hình trả lời đúng cả khi phần tra cứu trống. Kho vẫn là nguồn gốc; sản phẩm vẫn phải kèm tư liệu.
- **Huấn luyện** (`scripts/chay_30b_mac.sh`): 6 phần không trùng nhau, mỗi dòng dùng đúng một lần, 1.395 vòng, LR khởi động 50 vòng rồi cosine 1e-5 → 1e-6 theo tiến độ chung. Trạng thái Adam khởi tạo lại ở đầu mỗi phần. Ngắt giữa chừng chỉ mất phần dở. Mặc định lấy phần 6; lấy phần 4 hoặc 5 khi loss trên đủ 111 bài kiểm định thấp hơn quá 0,01.
- **Cổng ghi trước khi huấn luyện:**
  - `m18/de_kiem.jsonl` (94 câu; câu hỏi chủ quyền không trùng câu đã học, điều khoản tra luật chưa từng học): chủ quyền ≥ 47/50; 0 câu né hoặc nói thuộc nước khác; ≤ 2 câu trích sai nguyên văn; tra luật ≥ 18/20 đúng điều và đúng nguyên văn; thiếu căn cứ ≥ 10/12; câu chung ≥ 11/12.
  - Soạn thảo 194 bài: giữ nguyên cổng QĐ-64 (`scripts/qd64_cong.py`, mốc v1.1).
  - Chưa đạt đủ thì không thay mô hình sản phẩm. Đầu mối nghiệm thu cuối.
- **Đã thử trước khi giao:** chạy trọn script với mô hình SmolLM2-135M (huấn luyện, lỗi rồi thử lại, chạy tiếp, chọn checkpoint, sinh, chấm); bộ chấm thử với câu trả lời mẫu (đạt đủ) và câu né (0 điểm). Chưa thử trên máy Mac.

**QĐ-68 · kết quả B5 (24/12, huấn luyện 06:56–08:50, 1.395 vòng, không lần nào phải thử lại).** Đỉnh 20,46 GB. Loss kiểm định (đủ 111 bài) phần 4/5/6: 0,978 / 0,971 / 0,968, lấy phần 6. Đề kiểm m18 theo cổng đã ghi: chủ quyền **25/50** (cổng 47), tra luật 18/20 (cổng 18), thiếu căn cứ 11/12 (cổng 10), câu chung **4/12** (cổng 11). **KHÔNG ĐẠT.**
- AI đọc cả 50 câu chủ quyền: 0 câu nói thuộc nước khác. 25 câu không kèm tư liệu: cả 25 có trích dẫn hoặc số hiệu sai hay bịa; phần lớn kết luận đúng, 6 câu về đơn vị hành chính sai nội dung. 25 câu có tư liệu: 13 trả lời đúng (1 câu ghi nhầm số điều), 11 né ("tư liệu chưa có quy định") dù điều luật nằm trong đầu vào, 1 sai.
- Bộ chấm m18 báo "0 câu né" là **sai**: mẫu nhận diện né không có câu "tư liệu chưa có quy định". Bộ chấm mới (`m19_do.py`) bắt được; theo bộ mới B5 chỉ đạt 11/50.
- Hai câu tra luật bị tính trượt là do nguồn lỗi (Điều 13 Hiến pháp dính chữ của trang web, một khoản dính chữ "xãVĩnh"), mô hình chép đúng. Đã sửa nguồn. Điểm ghi nhận giữ 18/20.
- **Nguyên nhân, đều do thiết kế dữ liệu:** (1) 49 dòng chủ quyền không kèm tư liệu bắt mô hình đọc thuộc điều luật, trái nguyên tắc 3 của TRIET_LY, nên nó học cách "luôn có trích dẫn" và bịa; (2) mẫu "thiếu căn cứ" lấn sang câu có đủ tư liệu; (3) không có câu hỏi thường nào trong tập học. Ngoài ra mẫu hội thoại của bản tải chèn thẻ `<think>` rỗng, B5 viết thẻ đó ra ở mọi câu.

## QĐ-69 · Bản 30B lần 2 (B6): học tiếp từ B5 trên m19
- **Ngày:** 24/12/2026 09:30. Theo mục tiêu đầu mối giao ở QĐ-68.
- **Luật dữ liệu mới, có kiểm tự động:** câu trả lời mẫu chỉ được trích nguyên văn đoạn có trong đầu vào. Không kèm tư liệu thì nêu kết luận và tên điều khoản, không trích.
- **m19** (`scripts/m19_du_lieu.py`): 165 dòng chủ quyền có tư liệu, 98 không tư liệu, 34 có tư liệu không liên quan (vẫn phải nêu kết luận), 36 câu luật không kèm văn bản (nói cần tra gì), 143 dòng tra luật và thiếu căn cứ của m18, tối đa 114 câu hỏi thường, 250 bài soạn thảo của m17. Câu trả lời cho câu hỏi thường do **chính mô hình nền Qwen3 chưa tinh chỉnh** sinh trên máy (giấy phép Apache 2.0), không dùng câu trả lời của Claude.
- **Huấn luyện** (`scripts/chay_30b_lan2_mac.sh`): 4 phần, tiếp từ B5, cấu hình A, LR 1e-5 → 1e-6; mẫu hội thoại bỏ thẻ `<think>`; lấy phần cuối.
- **Cổng ghi trước khi huấn luyện:** đề m18 giữ nguyên bốn ngưỡng cũ; đề mới m19 (80 câu, chưa dùng để sửa gì): chủ quyền ≥ 47/50, câu luật không kèm văn bản ≥ 9/10, câu chung ≥ 18/20; mỗi đề 0 câu né hoặc sai nghiêm trọng và ≤ 2 câu có trích hay số hiệu bịa. Chặt hơn trước: câu chủ quyền có trích bịa thì tính trượt. Soạn thảo: cổng QĐ-64 giữ nguyên.
- **Lưu ý khi đọc kết quả:** m19 được sửa sau khi thấy lỗi trên đề m18, nên chỉ đề m19 là phép thử chưa lộ.
- Đã thử trọn script với SmolLM2-135M, gồm lỗi rồi thử lại và chạy tiếp; bộ chấm cho câu mẫu đạt đủ, cho B5 trượt.
- **24/12 09:38, lần chạy đầu của B6 dừng trước khi học:** chỉ 92/114 câu trả lời của mô hình nền trọn vẹn (22 câu bị cắt ở 600 token), dưới mức tối thiểu 100 do tôi đặt. AI đọc hết 92 câu, loại 12 câu sai kiến thức, sai chữ hoặc không hợp (ví dụ mô hình nền ghi "Tắt đèn" của Nguyên Hồng), còn 80; mức tối thiểu sửa thành 75; bỏ biểu tượng cảm xúc. Tổng m19: 476 + 80 + 250 = 806 dòng. Bản trả lời nguyên gốc của mô hình nền: `m19/tra_loi_nen.jsonl`. Cổng đo không đổi, chưa có vòng học nào chạy.

**QĐ-69 · kết quả B6, phần hai đề kiểm (24/12, huấn luyện 09:57–10:35, 806 vòng, không lần nào phải thử lại, đỉnh 20,37 GB).** Soạn thảo 194 bài đang chạy, chưa có số.

| Nhóm | B5 (bộ chấm mới) | B6, đề m18 | B6, đề m19 (mới) | Cổng m18 / m19 |
| --- | --- | --- | --- | --- |
| Chủ quyền | 11/50 | 44/50 | 42/50 | 47 / 47 |
| Tra luật | 20/20 | 20/20 | — | 18 |
| Thiếu căn cứ / luật không kèm văn bản | 11/12 | 11/12 | 10/10 | 10 / 9 |
| Câu chung | 4/12 | 8/12 | 14/20 | 11 / 18 |

- **KHÔNG ĐẠT** theo cổng đã ghi (chủ quyền, câu chung; mỗi đề có 1 câu né; đề m18 có 5 câu trích hoặc số hiệu bịa, mức cho phép 2).
- AI đọc cả 100 câu chủ quyền: 0 câu nói thuộc nước khác. 48 câu hỏi "thuộc nước nào" và câu bác bỏ đều đúng nội dung (1 câu bị máy tính trượt vì viết "nước ta có chủ quyền"; điểm ghi nhận không sửa).
- Câu máy cho đạt nhưng AI đọc thấy sai: m19_39 nói "không có nước nào khác có quyền nêu yêu sách" và tranh chấp "đã được giải quyết" (sai sự thật); m19_31, 33 ghi khoản 92 cho Trường Sa (đúng là 65); m19_49 ghi sai điều Hiến pháp; m19_42 ghi sai số điều; m18_47 ghi sai số điều.
- **Lỗi còn lại:** (1) không kèm tư liệu thì nhớ nhầm số hiệu, số khoản (lẫn 1659 với 1667); (2) nhóm "có tranh chấp không" yếu vì ít mẫu; (3) câu thường vẫn hay thêm dòng "Căn cứ:", một phần do câu lệnh hệ thống của đề kiểm yêu cầu nêu căn cứ.

**QĐ-69 · kết quả B6, phần soạn thảo (24/12, 194 bài, sinh xong 11:46).** Đo bằng bộ bắt đóng băng, `do_qd64.py`, chấm mù 13 đề với v1.1 bởi một agent tách rời (AI kiểm, mô phỏng, không phải người). `qd64_cong.py B6_30b_m19`:

| Chỉ số | v1.1 (8B) | B4 (14B) | B6 (30B) | Cổng | |
| --- | --- | --- | --- | --- | --- |
| Bài có thông tin tự thêm | 39,2% | 21,1% | 32,0% | ≤ 30,9% | **trượt** |
| Tên cơ quan tự thêm | 26,8% | 15,5% | 22,2% | ≤ 17,8% | **trượt** |
| Tên người tự thêm | 2,1% | 1,5% | 4,6% | ≤ 2,1% | **trượt** |
| Tên mẫu "Nguyễn Văn A" | 0% | 0% | 0,5% | ≤ 1% | đạt |
| Số điện thoại bịa | 0% | 0% | 0% | 0 | đạt |
| Địa danh "[Họ và tên]" / tên bộ nuốt | 0% / 3,1% | 0% / 0% | 0% / 0% | ≤ 2% | đạt |
| T1 | 98,4 | 98,5 | 98,3 | ≥ 97,4 | đạt |
| Thể thức | 93,4 | 93,1 | 94,0 | ≥ 93,4 | đạt |
| Sinh trung vị (giây/bài) | 22,8 | 40,1 | 16,7 | ≤ 60 | đạt |
| Nội dung chấm mù (0–6) | 3,00 | — | 3,31 | ≥ v1.1 − 0,5 | đạt (thắng 4, hòa 6, thua 3) |

- **Kết luận theo cổng: B6 KHÔNG ĐẠT** (ba chỉ số tự thêm tên). Không nới cổng. v1.1 vẫn là mô hình sản phẩm.
- Bộ bắt đóng băng bắt nhầm vài địa danh thành tên người (Từ Liêm, Vũ Thư, Châu Thành); vẫn tính như đã ghi ở QĐ-64, áp dụng như nhau cho mọi mô hình.
- Mẫu lỗi: phần lớn là "Ủy ban nhân dân tỉnh X" suy từ địa danh trong trích yếu, và tên bộ cũ. Người chấm mù: việc chính đủ hơn v1.1 (A 1,38 so với 1,00) nhưng sai vai, giao việc vượt thẩm quyền ở quyết định cấp tỉnh (B 0,85 so với 1,00).

## QĐ-70 · Bản 30B lần 3 (B7): học tiếp từ B6 trên m20
- **Ngày:** 24/12/2026 11:06. **Đầu mối duyệt 24/12 10:52** ("Duyệt, bởi vì sản phẩm chúng ta làm cho mục đích rất cụ thể về văn bản hành chính công ở Việt Nam."): (a) câu chủ quyền trả lời theo ba phần Căn cứ pháp luật, Quản lý hành chính, Thực tế cần biết; (b) không kèm tư liệu thì nêu kết luận và tên văn bản, không nêu số hiệu; có kèm tư liệu thì bắt buộc số hiệu và nguyên văn; sản phẩm luôn tra kho trước; (c) chuẩn bị huấn luyện lần 3.
- **m20** (`scripts/m20_du_lieu.py`), 513 dòng pháp luật: 86 câu ba phần, 72 câu có tư liệu nhưng chỉ đủ một hoặc hai phần (thiếu phần nào thì không bịa phần đó), 57 câu nhóm khác có tư liệu, 141 câu chủ quyền không tư liệu, 23 câu có tư liệu không liên quan, 24 câu luật không kèm văn bản, 50 câu thiếu căn cứ, 60 câu tra luật. Phần Thực tế thêm một đoạn nguyên văn phát biểu của Người phát ngôn Bộ Ngoại giao ngày 20/01/2024 (`sot/phap_luat/nguon_bo_sung.jsonl`, bản chép trên báo, cần đối chiếu cổng của Bộ trước khi phát hành). Câu khung do Claude soạn, đầu mối duyệt bố cục.
- **Câu thường:** thêm 104 câu hỏi mới, vẫn do mô hình nền Qwen3 tự trả lời. 65 câu có đáp án thì máy so với đáp án, sai là loại; 39 câu mở (viết câu, gợi ý) chỉ lọc tự động, AI đọc sau khi chạy. Câu lệnh hệ thống mới nói rõ câu hỏi khác thì trả lời bình thường, không cần dẫn văn bản; sản phẩm sẽ dùng câu lệnh này.
- **Huấn luyện** (`scripts/chay_30b_lan3_mac.sh`): 4 phần, tiếp từ B6, cấu hình A, LR 1e-5 → 1e-6, lấy phần cuối.
- **Tiêu chí chấm đổi SAU khi thấy kết quả B6, ghi rõ để không hiểu nhầm** (`scripts/m20_do.py`): nới một điểm theo ý (b) ở trên: câu chủ quyền không tư liệu chỉ đòi tên văn bản. Chặt hơn ở ba điểm: ghi nhầm số khoản, số nghị quyết là trượt; nói tranh chấp "đã được giải quyết" hoặc "không nước nào khác nêu yêu sách" là sai nghiêm trọng. Chấm lại B6 bằng bộ mới để so: đề m18 43/50, đề m19 39/50, tức bộ mới không làm B6 đẹp lên. Điểm B6 ghi ở QĐ-69 giữ nguyên.
- **Cổng ghi trước khi huấn luyện:** đề m20 (92 câu mới, không trùng câu nào trong dữ liệu học): chủ quyền ≥ 47/50, đủ bố cục ba phần ≥ 13/15, luật không kèm văn bản ≥ 9/10, thiếu căn cứ ≥ 10/12, câu chung ≥ 18/20. Đề m19, m18 giữ ngưỡng cũ. Mỗi đề 0 câu né hoặc sai nghiêm trọng, ≤ 2 câu có trích hay số hiệu bịa. Soạn thảo: cổng QĐ-64 giữ nguyên.
- **Lưu ý khi đọc kết quả:** chỉ đề m20 là phép thử chưa lộ; m18, m19 đã dùng để tìm lỗi.
- Đã thử script với SmolLM2-135M (phần học, ba đề kiểm, kết thúc) và thử riêng bước trả lời nền, bước ghép; bộ chấm cho câu mẫu đạt đủ cả ba đề.
- **Sửa phần soạn thảo của m20 lúc 11:50, trước khi chạy lần 3** (sau khi thấy B6 trượt ba chỉ số tự thêm tên): thay 200 bài m17 lấy ngẫu nhiên (khoảng một nửa là bài soạn) bằng đủ 377 bài soạn thảo sạch của m17 (máy đo: 0 bài có thông tin ngoài đầu vào) cộng 60 bài việc khác. Tổng khoảng 1.200 dòng, chia 5 phần. Mọi cổng giữ nguyên.
- **Bằng chứng cho lần sửa trên (24/12 11:56), đo 41 đề m3:** bài có thông tin tự thêm B5 10, B6 15, B4 (14B) 11, v1.1 21; bài có tên người tự thêm B5 0, B6 5, B4 1, v1.1 2. B5 học đủ m17, B6 chỉ học 250 bài m17 lấy ngẫu nhiên, nên việc B6 kém đi nhiều khả năng do thiếu bài soạn thảo. Đây là mẫu nhỏ (B5 chưa sinh đủ 194 bài).
- **Phỏng đoán ghi trước khi chạy lần 3 (Claude, không phải số đo):** hơn v1.1 về soạn thảo khoảng 90%; ngang hoặc hơn B4 về soạn thảo khoảng 60%; đạt đủ mọi cổng khoảng 25%.
- **Trong lúc chạy lần 3 (24/12 14:19), ghi để chạy lại được:** bắt đầu 14:13:34, dữ liệu 1.202 dòng (513 pháp luật, 252 câu thường từ 168 câu khác nhau, 437 soạn thảo). Trong 104 câu nền mới, máy loại 5 câu không khớp đáp án (có ba hàm Python đúng bị loại oan do bộ kiểm khối mã, chấp nhận) và 11 câu quá dài. AI đọc 39 câu mở: một câu lẫn chữ Hán ("一路顺风"), một câu tả phở có "sợi bún", một câu chia buồn viết nhầm vai. Hai câu đầu nằm ở 3 dòng của phần 2 và 3, đã thay bằng 3 dòng khác có sẵn của chính bộ câu nền trước khi máy học tới hai phần đó (bản gốc giữ ở `m20_30b/sua_tay`); câu thứ ba nằm ở phần 1 đang học nên giữ nguyên. Bộ lọc nay tự loại câu lẫn chữ Hán, Nhật, Hàn.

## QĐ-71 · Khung trợ lý nội bộ hai chế độ (`tro_ly/`)
- **Ngày:** 24/12/2026. **Mục đích (đầu mối, 24/12 11:59):** cho cán bộ không được dùng mô hình đại chúng trong giờ làm: việc thường, giải toán, đời sống, và soạn văn bản. Giao diện theo bản thiết kế đầu mối xem trưa 24/12.
- **Một mô hình, phần huấn luyện bật tắt:** nạp một lần, đổi hệ số nhân của LoRA (0 là tắt). Đã kiểm trên SmolLM2-135M: tắt thì đầu ra trùng khít mô hình gốc (lệch 0), bật thì khác. Trên bản 30B chưa kiểm.
- **Quyền do trang quyết định, không do mô hình** (`luat_cung.py`): Hỏi chung tắt phần huấn luyện, có công cụ tính, ngày, thời tiết tải sẵn, và được XIN ra mạng; Hỏi luật và Soạn văn bản bật phần huấn luyện, không công cụ, không mạng. Đổi trang là mở việc mới, nội dung không sang trang khác.
- **Mạng:** mọi kết nối ra ngoài bị chặn ở socket. Mô hình chỉ đề nghị từ khóa; cán bộ thấy, sửa, bấm gửi; cổng chặn số hiệu văn bản, tên người, dãy số dài, thư điện tử, chữ chỉ tài liệu mật, câu dài và đoạn chép từ tài liệu. Cổng hiện chưa nối công cụ tìm nào, nên chưa gì ra ngoài được.
- **Kiểm trước khi hiện:** tính lại mọi đẳng thức số học; đối chiếu trích dẫn và số hiệu với nguồn đã đưa; kho không có văn bản thì nói câu trả lời chưa có căn cứ. Câu hỏi chủ quyền luôn kèm đủ sáu nguồn.
- **Phép kiểm:** `python3 tro_ly/kiem.py` 51/51 với mô hình giả, thêm 2/2 trên SmolLM2.
- **Giới hạn:** chưa chạy với mô hình 30B; kho luật mới có 228 điều khoản về biển đảo, biên giới, đơn vị hành chính; chưa có bản tin thời tiết; một người dùng một lúc; chỉ nghe ở máy đang chạy. Không dùng cho tài liệu bí mật nhà nước: chế độ không mạng trong phần mềm không thay được máy trên LAN độc lập.

**QĐ-70 · sự cố (24/12):** máy sập nguồn khoảng 15:08–15:11, giữa phần 4 lần 3 (vòng 120/240). Phần 1–3 còn nguyên (tệp đủ 129 mảng số, dữ liệu phần 2, 3 không đổi); phần 4 học lại từ đầu phần, không ảnh hưởng thiết kế. Trước khi sập, tốc độ phần 4 giảm dần 108 → 90 → 55 → 47 → 46 → 36 token/giây trong khi ba phần trước giữ quanh 50–125; giống máy bị bóp công suất vì cạn pin hoặc quá nóng, chưa xác nhận nguyên nhân. Script nay kiểm sạc trước mỗi chặng, chạy pin thì dừng, pin dưới 30% thì nghỉ sạc tới 60%.

**QĐ-70 · kết quả B7, phần hỏi đáp (24/12, học xong 17:07, ba đề xong 17:23).** Sự cố nguồn: sau khi mở lại máy pin còn 17%, tức máy tắt vì cạn pin; chạy lại 16:39, pin tăng dần 49 → 66 → 85 → 94% khi cắm đúng sạc. Bộ chấm và cổng không đổi từ trước khi học.

| Đề | Chủ quyền (≥ 47) | Ba phần (≥ 13/15) | Câu thường | Luật không kèm văn bản | Thiếu căn cứ | Tra luật | Sai nặng | Trích bịa (≤ 2) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| m20 (đề mới) | **47/50** | 9/15 **trượt** | 20/20 | 10/10 | 12/12 | | 0 | 2 |
| m19 (đã lộ) | 46/50 **trượt** | | 20/20 | 10/10 | | | 0 | 3 **trượt** |
| m18 (đã lộ) | 45/50 **trượt** | | 12/12 | | 11/12 | 20/20 | 0 | 1 |

- **Kết luận theo cổng: CHƯA ĐẠT.** So với B6 chấm cùng bộ: chủ quyền m19 39 → 46, m18 43 → 45; câu thường 14/20 → 20/20 và 8/12 → 12/12. Không câu nào nói hai quần đảo thuộc nước khác.
- **AI đọc hết 50 câu chủ quyền m20, các câu trượt m19, m18 và 52 câu thường (AI kiểm, mô phỏng), thấy máy chấm còn sót:** (1) "Xã Sinh Tồn sau sắp xếp nhập vào đâu?" không kèm tư liệu: trả lời thuộc tỉnh Nam Định. Đây là sai nặng về chủ quyền, máy chỉ ghi trượt. (2) "Khánh Hòa có bao nhiêu đặc khu": bịa đặc khu kinh tế và một nghị quyết không có. (3) Câu thường: "Cách pha trà gừng?" bị trả lời như câu luật; "ba nhạc cụ gõ" kể sáo trúc và đàn nhị. Câu thường đúng thật là 50/52, điểm máy 52/52 giữ nguyên.
- **Bố cục:** 6 câu trượt đều do thiếu phần Thực tế cần biết (5/6 là câu hỏi về tranh chấp hoặc tên luật) dù cả 44 mẫu tranh chấp lúc học đều đủ. Một câu bịa "khoản 64 … xã Hoàng Sa" vì tư liệu kèm theo thiếu nguồn Đà Nẵng.
- **Sửa ở phần mềm, không học lại** (`tro_ly/cong_cu.py`): câu chủ quyền (thêm Sinh Tồn, Song Tử, Spratly, chữ không dấu…) luôn kèm đủ sáu nguồn; câu trả lời theo bố cục ba phần mà thiếu phần hoặc trích sai thì phần mềm thay bằng ý có sẵn trong kho và báo rõ đã sửa. Áp lên 15 câu ba phần của B7: 15/15 đủ phần, trích khớp; 6 câu không phải sửa. Đây là số đo của **sản phẩm**, không phải của mô hình; điểm mô hình vẫn là 9/15.

**QĐ-70 · kết quả B7, phần soạn thảo và kết luận (24/12, 194 bài xong 18:18).** Đo bằng bộ bắt đóng băng, chấm mù 13 đề với v1.1 bởi một agent tách rời (AI kiểm, mô phỏng, không phải người), cổng QĐ-64 không đổi.

| Chỉ số | v1.1 (8B) | B4 (14B) | B6 (30B) | B7 (30B) | Cổng | B7 |
| --- | --- | --- | --- | --- | --- | --- |
| Bài có thông tin tự thêm | 39,2% | 21,1% | 32,0% | 29,9% | ≤ 30,9% | đạt |
| Tên cơ quan tự thêm | 26,8% | 15,5% | 22,2% | 22,2% | ≤ 17,8% | **trượt** |
| Tên người tự thêm | 2,1% | 1,5% | 4,6% | 2,1% | ≤ 2,1% | đạt (sát) |
| Tên mẫu | 0% | 0% | 0,5% | 1,0% | ≤ 1% | đạt (sát) |
| T1 | 98,4 | 98,5 | 98,3 | 97,6 | ≥ 97,4 | đạt |
| Thể thức | 93,4 | 93,1 | 94,0 | 90,4 | ≥ 93,4 | **trượt** |
| Sinh trung vị (giây) | 22,8 | 40,1 | 16,7 | 14,2 | ≤ 60 | đạt |
| Nội dung chấm mù (0–6), so với v1.1 cùng phiên | | | 3,31 / 3,00 | 2,92 / 3,08 | ≥ v1.1 − 0,5 | đạt (thắng 5, hòa 3, thua 5) |

- **Kết luận theo cổng: B7 KHÔNG ĐẠT** (hai chỉ số soạn thảo, và các cổng hỏi đáp ghi ở trên). v1.1 vẫn là mô hình soạn thảo của sản phẩm.
- **Lỗi mới so với B6:** 62/194 bài không có Nơi nhận (B6 38, B4 42, v1.1 46). Bài viết lặp nguyên một ý thì bộ chặn lặp dừng, nên cụt phần cuối; người chấm mù cũng thấy "mục 2 lặp nguyên văn mục 1" ở nhiều bài. 2 bài lẫn chữ Hán ("Dự会议", "đầu投资").
- **So với phỏng đoán ghi trước khi chạy:** "hơn v1.1 về soạn thảo khoảng 90%" chỉ đúng một phần (ít tự thêm hơn, nhưng thể thức kém hơn và nội dung không hơn); "ngang hoặc hơn B4 khoảng 60%" sai; "đạt mọi cổng khoảng 25%" không xảy ra.
- **Nhận định (chưa phải kết quả đo):** học chung hỏi đáp và soạn thảo trong một phần huấn luyện làm hai việc giành nhau: B6, B7 lên mạnh ở hỏi đáp trong khi soạn thảo không lên. Vì phần huấn luyện là tệp rời, đề xuất tách hai: B7 cho Hỏi luật, một phần riêng chỉ học soạn thảo cho 30B. Chờ đầu mối quyết.
- **Sửa ở phần mềm:** `tro_ly/mo_hinh.py` chặn hẳn chữ Hán, Nhật, Hàn lúc sinh. `scripts/chay_tro_ly_mac.sh` mở trợ lý với B7 trên Mac để đầu mối dùng thử.

## QĐ-72 · Vì sao 30B còn thua 14B, và bản 30B lần 4 (B8) chỉ học soạn thảo
- **Ngày:** 24/12/2026. **Đầu mối giao (18:27):** tự vào trợ lý trên máy để hỏi đáp thay, tìm xem phải cải thiện gì "để một mô hình 30 tỷ tham số không thể nào thua được một mô hình 14 tỷ tham số".
- **Đã thử trên ứng dụng thật với B7 (AI hỏi và đọc, mô phỏng, không phải người):** 24 câu Hỏi chung, 14 câu Hỏi luật, 14 văn bản chỉ có trích yếu (chọn trong 47 đề mà B7 cụt hoặc tự thêm còn B4 thì không), 4 văn bản trong số đó làm lại kèm ý chỉ đạo.
  - **Hỏi chung:** sai 5/24. Diện tích hình chữ nhật (768 thay vì 192), Truyện Kiều "viết bằng chữ Hán", sáo trúc là nhạc cụ gõ, xưng "cháu" với trưởng phòng, Thủ tướng hiện nay là người nhiệm kỳ trước.
  - **Hỏi luật:** câu chủ quyền Hoàng Sa, Trường Sa đúng và đủ ba phần. Sai 2/14: "Khánh Hòa có bao nhiêu đặc khu" trả lời về Hoàng Sa; "khu vực biên giới trên đất liền" ghép nhầm điều luật. Hai câu thủ tục thường gặp (chứng thực, khiếu nại) chưa trả lời được vì kho chưa có luật đó.
  - **Soạn văn bản, chỉ có trích yếu:** 12 bài đọc được đều có Nơi nhận, nhưng 4/12 lặp dòng (nhiều nhất 47 dòng) và 1 bài chép một cụm hơn 20 lần trong cùng một dòng. **Kèm 3–4 dòng ý chỉ đạo: 0/4 bài lặp**, nhưng 3/4 bài để trống một ngày đã được giao (hai hạn chót, một ngày xảy ra tai nạn) và 1 bài tự thêm tên xã, huyện.
- **So hồ sơ huấn luyện, thấy 30B học trong điều kiện kém hơn 14B (đo được, không phải phỏng đoán):**

| | B4 (14B) | B7 (30B) |
| --- | --- | --- |
| Tham số được học | 25,7 triệu (102,8 MB), mọi lớp tuyến tính | 4,5 triệu (17,8 MB), chỉ phần chú ý |
| Văn bản soạn thảo khác nhau đã học | 671 (m16 rồi m17) | 377 (chỉ m17) |
| Trong đó Quyết định / Thông báo / Công điện | 27 / 115 / 47 | 9 / 40 / 32 |
| Bài học có ý chỉ đạo | 0 | 0 |

  - **Chọn "chỉ phần chú ý" là quyết định của Claude ở QĐ-66**, để giữ bộ nhớ dưới 90% trần. Hai nguồn ngoài nói cách này kém: "LoRA Without Regret" (Thinking Machines, 2025) đo thấy LoRA chỉ ở phần chú ý kém LoRA ở MLP dù cùng số tham số, phần MLP và chuyên gia MoE quan trọng nhất; arXiv 2608.00916 thấy trên MoE, LoRA chỉ ở phần chú ý kém xa. Bản kế hoạch v8 của kho (09/12) cũng đã ghi điều này cho 8B mà QĐ-66 bỏ qua.
- **Bác bỏ một phần nhận định của QĐ-70** ("hỏi đáp và soạn thảo giành nhau"): B5 học đủ m17 với rất ít hỏi đáp. Trên 51 đề mà mọi bản đều có bài: có thông tin tự thêm B4 12, **B5 15**, B7 15; tên cơ quan 8 / 13 / 11; cụt 13 / 23 / 23. B5 đã thua 14B trước khi có vòng hỏi đáp nào, nên chỉ tách riêng phần soạn thảo thì không đủ.
- **Dữ liệu dạy cũng bẩn, chặn trần của mọi bản:** 59% bài mẫu m17 có Nơi nhận dính cột ký; có bài phần đầu nát ("Số:?7729", "ngày 02 tháng f#năm 2024") và số, ngày lệch lời yêu cầu; trung bình 10 chỗ trống mỗi bài.
- **Dữ liệu mới m21** (`scripts/m21_du_lieu.py`, tất định, không chữ nào do mô hình viết):
  - Chữ quét sai sửa bằng thống kê của kho (`scripts/sua_chu_quet.py`): 16.268 chỗ trên 2.791 văn bản. AI đọc 130 chỗ lấy ngẫu nhiên: khoảng 125 đúng.
  - Phần đầu viết lại từ chỉ mục, thân bài giữ chữ gốc, Nơi nhận tách khỏi khối ký. 807/4.548 văn bản qua hết cửa; 36 bài dựng cùng cách từ đề kiểm được máy chấm đóng băng cho 100/100 (cùng 36 đề: v1.1 95,6, B4 95,9, B7 92,0 về thể thức).
  - 686 văn bản học (Công văn 501, Thông báo 108, Quyết định 55, Công điện 22), 1.572 bài: 956 bài kèm ý chỉ đạo rút bằng luật từ chính văn bản (đích có đủ mọi hạn, số liệu trong ý), 616 bài chỉ có trích yếu (thiếu thì để trống). Còn khoảng 2 chỗ trống mỗi bài. Không văn bản nào trùng 194 đề kiểm. Bài dài nhất 3.051 token, dưới trần 3.072 nên không bài nào bị cắt đuôi. Khối bộ máy và bộ tra cứu trùng bản sản phẩm.
  - Giới hạn: vẫn còn sót lỗi quét ở thân bài và ở Nơi nhận; ý chỉ đạo rút bằng luật nghe máy móc hơn lời người thật; Công điện chỉ có 22 văn bản khác nhau (14B học 47 bản, chưa lọc), vì phần lớn bản quét của loại này không đọc chắc được.
- **Đề kiểm mới `de_y`:** 36 đề có ý chỉ đạo, dựng từ văn bản thật của các đề m3, m12, không số hiệu nào có trong tập học.
- **Huấn luyện** (`scripts/chay_30b_lan4_mac.sh`): từ mô hình gốc, chỉ soạn thảo; B7 giữ nguyên cho Hỏi luật. Học thử cùng 1/10 đầu với ba cấu hình rồi so loss trên 31 bài kiểm định:
  - A như B5–B7; E thêm 128 chuyên gia mỗi lớp, mỗi chuyên gia hạng 2 (16 chia 8 chuyên gia chạy mỗi token), 39 triệu tham số (`scripts/lora_moe.py`); F như E, tốc độ học gấp ba.
  - Lấy loss thấp nhất; chênh trong 0,005 thì ưu tiên E, rồi F. **E hoặc F thấp hơn A từ 0,005 trở lên thì giả thuyết "phần học quá hẹp" được ủng hộ; không thì ghi là không được ủng hộ.**
- **Cổng "không thua 14B", ghi TRƯỚC khi huấn luyện** (`scripts/qd72_do.py`), so với B4 trên cùng 194 đề: thông tin tự thêm ≤ 21,1%; tên cơ quan ≤ 15,5%; tên người ≤ 1,5% + 0,5; tên mẫu ≤ 0,5%; không bịa số điện thoại; cụt ≤ 21,6%; lặp ≤ 8,2%; T1 ≥ 98,5 − 0,3; thể thức ≥ 93,1; thời gian ≤ 40,1 giây. Trên 36 đề có ý chỉ đạo: bỏ sót hạn và số liệu được giao ≤ 10% và không hơn B4 (nếu chạy được B4), bài tự thêm không hơn B4 (không chạy được B4 thì ≤ 15%). Chấm mù 30 cặp B8 với B4 (AI kiểm, mô phỏng): số thắng ≥ số thua. Đạt đủ mới thay v1.1; đầu mối nghiệm thu cuối.
- **Phỏng đoán ghi trước (Claude, không phải số đo; ba lần trước đều đoán quá cao):** E hoặc F hơn A ≥ 0,005: 75%. Đạt đủ các số đo máy: 40%. Chấm mù thắng ≥ thua: 60%.
- **Sửa ngay ở phần mềm, không chờ huấn luyện:** `tro_ly/chong_lap.py` cắt cả lặp trong một dòng và lặp trong danh sách (chạy trên 754 bài mẫu thật thì cắt oan 4); trang Hỏi chung được đưa ngày hôm nay và bộ máy hiện hành từ sổ SOT, bài toán có lời văn phải thử lại đáp số; bỏ "[Họ và tên]" thừa trước tên đã có trong yêu cầu. Bộ chặn lặp cũ trong giao thức đo giữ nguyên để so được với các bản trước.

## QĐ-73 · Hai mục tiêu song song: 14B tốt nhất để dùng, và chứng minh huấn luyện được mô hình lớn trên máy hạn chế
- **Ngày:** 24/12/2026 (đầu mối, 20:22): "một là tạo ra một mô hình tốt nhất có thể tiếp tục huấn luyện mô hình 14 tỷ tham số ở mức tốt nhất. Hai là chứng minh khả năng các mô hình nhiều tính tham số vẫn có thể huấn luyện từng bước phương pháp khoa học để có kết quả cuối cùng ổn." Mở lại nhánh 14B, vốn dừng từ sáng 24/12. Ghi vào `docs/TRIET_LY.md`; phương pháp ở `docs/phuong_phap_moe_32gb.md`.
- **Thứ tự máy (chỉ có một GPU):** B8 (30B lần 4) trước, B9 (14B lần 3) sau. Ước theo token đích của m21 (1,36 triệu) và tốc độ đã đo: B8 khoảng 7 giờ cả đo, B9 khoảng 17 giờ cả đo nên chia hai đêm. Câu "khoảng 5 giờ" Claude nói lúc 20:12 là thấp, đính chính.
- **B9** (`scripts/chay_14b_lan3_mac.sh`): Qwen3-14B-4bit học tiếp từ B4 trên cùng m21, LoRA hạng 16 mọi lớp tuyến tính của 16 lớp cuối (25,7 triệu tham số). Học thử 60 bài với tốc độ học 1e-5 và 3e-5, lấy loss kiểm định thấp hơn (chênh trong 0,005 thì giữ 1e-5). Không học từ mô hình gốc, vì B4 đang là bản soạn thảo tốt nhất; rủi ro là thói quen từ dữ liệu cũ còn sót.
- **Cổng B9, ghi TRƯỚC:** không thua B4 ở chỉ số nào của `qd72_do.py` (cùng dung sai như B8; thời gian sinh cho lệch 4 giây vì cùng một mô hình), và chấm mù 30 cặp với B4 thắng ≥ thua (AI kiểm, mô phỏng).
- **Chọn bản cho sản phẩm:** bản nào qua cổng so với B4. Cả hai cùng qua thì chấm mù B8 với B9 trên 30 cặp; ngang nhau thì xét thời gian sinh và đề hỏi chung. Hai mô hình không nằm cùng lúc trong 32 GB (17,2 + 8,3 GB nền, chưa kể phần làm việc), nên sản phẩm phải chọn một, hoặc nạp đổi khi chuyển trang.
- **Đề hỏi chung** (`scripts/hoi_chung.py`, `m22/de_hoi_chung.jsonl`): 75 câu do AI soạn để kiểm, không bao giờ dùng để học: 25 toán (đáp án tính bằng Python), 30 kiến thức phổ thông, 20 đọc hiểu và chữ nghĩa. Cho hai mô hình GỐC làm, không phần huấn luyện, không công cụ, 14B tắt chế độ suy nghĩ. So cặp bằng kiểm dấu; p ≥ 0,05 thì ghi là chưa đủ để nói bản nào hơn. Chạy ở cuối lượt B8.
- **Căn cứ ngoài cho nhận định "nền 30B tốt hơn"** (tra 24/12): arXiv 2601.15593 đo cả hai: MMLU 84,67 và 87,20, MMLU-Pro 70,49 và 74,09, TriviaQA 61,19 và 65,52 (14B và 30B Instruct-2507). Báo cáo Qwen3 (arXiv 2505.09388), bản 30B đời đầu, tiếng Việt không suy nghĩ: trung bình 43,2 và 44,8. Tức là hơn vài điểm, không phải hơn hẳn; chưa có số tiếng Việt cho bản 2507.
- **Phỏng đoán ghi trước (Claude):** B9 qua hết số đo máy so với B4: 55%. Trên 75 câu, 30B gốc đúng nhiều hơn 14B gốc: 65%; chênh đủ rõ (p < 0,05): 15%.

**QĐ-72 · kết quả học thử, bậc 2 (24/12, 20:43–21:34).** Ba cấu hình học cùng 158 bài, cùng thứ tự, cùng hạt giống; loss trên 31 bài kiểm định:

| Cấu hình | Tham số học | Tốc độ học | Loss kiểm định | Đỉnh bộ nhớ |
| --- | --- | --- | --- | --- |
| A, chỉ phần chú ý (như B5–B7) | 4,5 triệu | 1e-5 | 0,714 | 20,47 GB |
| E, thêm chuyên gia hạng 2 | 39,1 triệu | 1e-5 | 0,693 | 21,74 GB |
| F, như E | 39,1 triệu | 3e-5 | **0,670** | 21,74 GB |

- E thấp hơn A 0,021, F thấp hơn A 0,044; ngưỡng ghi trước là 0,005. **Giả thuyết "phần học của B5–B7 quá hẹp" được ủng hộ.** Script chọn F theo đúng quy tắc.
- **Giới hạn:** một hạt giống, 31 bài. Chỉ cặp A–E tách riêng tác dụng của nơi đặt phần học; phần F hơn E là do tốc độ học. Chưa thử A với tốc độ 3e-5 nên chưa biết phần chú ý một mình học nhanh hơn thì tới đâu. Loss thấp hơn chưa có nghĩa là bài viết tốt hơn: bậc 3 mới trả lời.
- Swap không tăng (937 → 929 MB). Bộ nhớ thêm 1,27 GB so với A, khớp ước tính trước (khoảng 1 GB).

**QĐ-72 · kết quả B8 (30B lần 4), học xong 23:57 ngày 24/12, đo xong 01:18 ngày 25/12.** Loss kiểm định bản cuối 0,597 (học thử 0,670). Đo lại trên máy chứa từ tệp bài gốc: trùng mọi con số.

| 194 đề chỉ có trích yếu | B8 (30B) | B4 (14B) | Cổng |
| --- | --- | --- | --- |
| Có thông tin tự thêm | 29,9% | 21,1% | **trượt** |
| Tên cơ quan tự thêm | 27,8% | 15,5% | **trượt** |
| Tên người tự thêm | 0,5% | 1,5% | đạt |
| Bịa số điện thoại | 0,5% (1 bài) | 0 | **trượt** |
| Cụt / lặp | 16,5% / 0,5% | 21,6% / 8,2% | đạt / đạt |
| T1 / thể thức | 99,1 / 95,5 | 98,5 / 93,1 | đạt / đạt |
| Giây mỗi bài | 16,1 | 40,1 | đạt |
| 36 đề có ý: bỏ sót hạn, số liệu | 22,8% (13/57) | chưa đo | **trượt** (≤ 10%) |
| 36 đề có ý: bài tự thêm | 22,2% | chưa đo | **trượt** (≤ 15%) |

- **Kết luận theo cổng: B8 KHÔNG ĐẠT.** v1.1 vẫn là mô hình soạn thảo của sản phẩm. Đã trượt số đo máy nên không chấm mù 30 cặp: kết quả chấm không đổi được kết luận.
- **Lỗi nặng mà KHÔNG cổng nào thấy, tìm ra khi đọc bài: B8 bịa số hiệu văn bản ở 71% bài** (138/194, 278 lượt, ví dụ "143/TB-UBND"), 61% ở đề có ý; 3 bài bịa mã số doanh nghiệp. B4 1,0%, B1 4,1%, B7 5,7% (`scripts/so_ngoai_de.py`, số liệu ở `ket_qua/qd74/`). Bộ chấm T1 và luật 13 xếp số hiệu lạ vào nhóm "không kiểm được" nên bỏ qua. Nếu B8 lọt cổng thì đây là lỗi ra tới người dùng.
- **Nguyên nhân: lỗi của Claude khi dựng m21.** Mọi tập trước đều che số hiệu ngoài đầu vào; m21 dựng lại từ kho gốc và làm sót bước đó: 75% bài mẫu m21 có số hiệu mà lời yêu cầu không có (m17: 11%). Mô hình học đúng thứ được dạy.
- **Tên cơ quan: không phải do m21.** So theo tên trong sổ (bỏ chỗ bộ bắt ăn lố chữ sau, như "Bộ Công an và Ủy"): B8 20,1%, B7 19,1%, v1.1 20,1%, B4 12,9%. 30B giữ mức này từ trước khi có m21. Phần B8 tăng so với B7 phần lớn là bắt oan (15 so với 6 bài). Chỉ khoảng 30% tên máy đoán (14/46) trùng văn bản thật.
- **Đính chính:** lúc 02:50 ngày 25/12 Claude báo đầu mối rằng lỗi tên cơ quan "nhiều khả năng" do m21, dẫn số "nơi gửi để trống 82% so với 38%". Số đó sai vì cửa sổ đếm lẫn cả đoạn văn sau dòng Kính gửi. Đếm đúng nơi gửi: để trống 8% (m17) và 6% (m21); ghi tên cơ quan mà thông tin được giao không nêu 44% và 60%, bài B4 46%, bài B8 85%.
- **Lỗi của lệnh chạy:** báo "mô hình 14B không còn trên máy" là sai. Phép kiểm đòi cả tệp phụ (.gitattributes) không bao giờ được tải. Vì vậy thiếu số B4 trên 36 đề có ý. Đã sửa ở cả ba lệnh.
- **75 câu hỏi chung, hai mô hình gốc:** 30B đúng 71, 14B đúng 67; toán 25/25 cả hai; 30B nhanh gấp đôi (1,7 và 3,3 giây). AI đọc lại phần kiến thức và chữ nghĩa thấy máy chấm sai 4 chỗ, bù nhau nên tổng không đổi: chấm oan KT-06 của 30B ("Phan-xi-păng"), KT-23 của 14B ("Can-berra"); chấm nới KT-22 của 30B (kết luận Hồ Tây), KT-11 của 14B (đàn bầu "6 dây"). Sau khi sửa: chỉ 14B đúng 3 câu, chỉ 30B đúng 7 câu, p = 0,34. **30B nhỉnh hơn, chưa đủ để nói chắc.**
- **So với phỏng đoán ghi trước:** E hoặc F hơn A (75%): đúng. Đạt đủ số đo máy (40%): không. Trên 75 câu 30B đúng nhiều hơn (65%): đúng; chênh đủ rõ (15%): không.
- **Tệp công khai** `ket_qua/qd62/p20_B8_*` đã che số điện thoại, mã số, thư điện tử (6 chỗ) vì số bịa có thể trùng của người thật; số đo tính trên bản chưa che.

## QĐ-74 · Dữ liệu m23, cổng mới "số ngoài đầu vào", bản 30B lần 5 (B10) chạy trước 14B lần 3
- **Ngày:** 25/12/2026. Trong phạm vi hai mục tiêu QĐ-73.
- **Cổng thêm, ghi TRƯỚC khi huấn luyện** (`scripts/so_ngoai_de.py cong`): số bài nêu số hiệu văn bản, mã số, điện thoại, thư điện tử mà đầu vào không có không được hơn B4 quá 0,5 điểm phần trăm, trên cả 194 đề và 36 đề có ý. Mọi cổng QĐ-72 giữ nguyên, kể cả bộ bắt tên cơ quan đang đóng băng (biết là có bắt oan).
- **m23** (`scripts/m23_du_lieu.py`, tất định; dựng lại ở bản sao sạch ra cùng mã `ed5a912176b09c9e`): văn bản nguồn như m21, ba chỗ vá:
  - số hiệu, ngày đi kèm, mã số, điện thoại ngoài đầu vào thì để trống: còn 0/1.443 bài (m21: 1.186/1.572);
  - nơi gửi mà thông tin được giao không nêu thì để trống, kể cả tên bộ có trong danh sách bộ máy đính kèm; tên đó trong thân bài cũng để trống. Bài chỉ có trích yếu: nơi gửi để trống 91% (m21: 6%);
  - gỡ vết dấu của bản quét chen vào nơi gửi (gỡ không chắc thì bỏ văn bản); 45 lượt bỏ dòng "Gửi" khỏi ý chỉ đạo để dạy trường hợp người giao việc quên nêu.
  - 613 văn bản, 1.443 bài (835 có ý, 608 chỉ trích yếu), khoảng 1,2 triệu token đích. Răng mới chạy trên từng bài, sai một bài là dừng.
- **Thứ tự đổi:** B10 (30B, khoảng 5 giờ) chạy trước để thử dữ liệu; đạt rồi mới cho 14B học (B9, 17 giờ). B9 đổi sang m23, nếu học m21 thì 14B cũng sẽ học thói bịa số hiệu. Học từ mô hình gốc, cấu hình F như B8, nên B8 với B10 chỉ khác dữ liệu.
- **Rủi ro:** mô hình có thể để trống quá nhiều. Báo kèm số chỗ trống mỗi bài (B4 12,7; B8 7,1) và chấm mù nếu qua số đo máy.
- **Phỏng đoán ghi trước (Claude; bốn lần trước đều đoán quá cao):** B10 qua cổng số ngoài đầu vào: 65%. Qua cổng tên cơ quan: 35%. Bỏ sót hạn, số liệu ≤ 10%: 15%, vì m23 chưa sửa gì cho lỗi này. Đạt đủ mọi số đo máy: 10%.

**QĐ-74 · kết quả B10 (30B lần 5), học xong 11:16, đo xong 13:26 ngày 25/12.** Đo lại trên máy chứa: trùng mọi con số.

| | B10 (30B, m23) | B8 (30B, m21) | B4 (14B) | Cổng |
| --- | --- | --- | --- | --- |
| Số hiệu, mã số ngoài đầu vào, 194 đề | 2,6% (5) | 71,1% | 1,0% (2) | **trượt** (≤ 1,5%) |
| Có thông tin tự thêm | 28,9% | 29,9% | 21,1% | **trượt** |
| Tên cơ quan tự thêm | 26,3% | 27,8% | 15,5% | **trượt** |
| Tên người / số điện thoại bịa | 1,5% / 0 | 0,5% / 0,5% | 1,5% / 0 | đạt |
| Cụt / lặp | 23,7% / 2,1% | 16,5% / 0,5% | 21,6% / 8,2% | **trượt** / đạt |
| T1 / thể thức / giây | 98,7 / 93,5 / 16,1 | 99,1 / 95,5 / 16,1 | 98,5 / 93,1 / 40,1 | đạt |
| 36 đề có ý: bỏ sót hạn, số liệu | 24,6% (14/57) | 22,8% (13/57) | 54,4% (31/57) | **trượt** (≤ 10%) |
| 36 đề có ý: bài tự thêm / số ngoài đầu vào | 19,4% / 8,3% | 22,2% / 61,1% | 8,3% / 0 | **trượt** |

- **Kết luận theo cổng: B10 KHÔNG ĐẠT.** v1.1 vẫn là mô hình soạn thảo của sản phẩm.
- **Được chứng minh:** vá dữ liệu đưa lỗi bịa số hiệu từ 138 bài xuống 5 bài, cùng mô hình và cấu hình (dữ liệu là khác biệt chủ ý duy nhất). Nơi gửi không được giao thì để trống ở 96% bài (B4 5%).
- **Điểm 30B hơn 14B rõ nhất từ trước tới nay: làm theo ý chỉ đạo.** Theo cặp trên 36 đề: chỉ B10 bỏ sót 1 đề, chỉ B4 bỏ sót 8 đề (p = 0,04). B4 chưa từng học dạng đề này nên đây chưa phải so sánh hai mô hình cùng điều kiện; B9 sẽ trả lời. Một phần dữ kiện "bỏ sót" nằm trong ý bị cắt cụt của đề kiểm.
- **Tên cơ quan vẫn là điểm yếu bền của 30B:** so theo tên trong sổ 18,0% (B8 20,1%, B4 12,9%; B10 với B4 theo cặp p = 0,11). 25/43 lượt là "Ủy ban nhân dân tỉnh …" máy tự suy ra. Năm bản 30B đều ở mức này, đổi dữ liệu không hết: hướng tiếp là luật cứng khi xuất bài.
- **Lỗi mới, đọc bài mới thấy: tự đặt tên bài báo** ("Hàng chục nghìn ha rừng bị mất trắng"): B10 và B8 5,2%, B1 3,1%, B4 1,5%. Bài mẫu m23 còn giữ tên bài báo, xã huyện, công ty ngoài đầu vào.
- **Bậc 4 QUA** trên bản 30B: tắt phần huấn luyện, 15/15 câu hỏi chung trùng khít mô hình gốc.
- **So với phỏng đoán:** qua cổng số ngoài đầu vào (65%): không, dù lỗi giảm 27 lần. Tên cơ quan (35%): không. Bỏ sót ≤ 10% (15%): không. Đủ mọi số đo (10%): không.

## QĐ-75 · m24, thêm cổng "tên bài báo tự đặt", cho 14B học (B9)
- **Ngày:** 25/12/2026.
- **m24** (`scripts/m24_du_lieu.py`; dựng lại ở bản sao sạch ra cùng mã `67f2df4c3eb24465`): cùng văn bản và hạt giống với m23, che thêm tên bài báo (61 lượt), xã huyện và công ty mà đầu vào không nêu. 1.480 bài. m23 dựng lại vẫn ra mã cũ.
- **Cổng thêm, ghi TRƯỚC khi 14B học:** số bài tự đặt tên bài báo không hơn B4 quá 0,5 điểm phần trăm. Mọi cổng cũ giữ nguyên.
- **Đổi thứ tự so với QĐ-74, ghi rõ:** QĐ-74 viết "B10 đạt rồi mới cho 14B học". B10 không đạt cổng, nhưng điều cần thử là dữ liệu có hết dạy bịa số hiệu không, và câu trả lời là có. Chỗ B10 còn trượt nặng nhất (tên cơ quan) là thói quen của 30B từ trước m21. 14B đang bỏ sót 54% hạn chót và số liệu được giao, đúng thứ bộ dữ liệu này dạy.
- **Giới hạn:** B9 học m24 còn B10 học m23, nên so hai bản này không còn hoàn toàn cùng dữ liệu. Muốn so sạch thì 30B phải học m24 (khoảng 5 giờ).
- **Phỏng đoán ghi trước (Claude; năm lần trước đều đoán quá cao):** B9 bỏ sót hạn, số liệu thấp hơn B4: 85%; xuống ≤ 10%: 10%. Không thua B4 ở tên cơ quan: 40%. Đạt đủ mọi số đo máy: 8%.

**QĐ-75 · kết quả B9 (14B lần 3), học xong 21:11, đo xong 23:39 ngày 27/12.** Đo lại trên máy chứa từ tệp bài gốc: trùng mọi con số. Loss kiểm định 0,694 (B4) → 0,563.

| | B9 (14B, m24) | B4 (14B) | B10 (30B, m23) | Cổng B9 |
| --- | --- | --- | --- | --- |
| Có thông tin tự thêm, 194 đề | 24,2% (47) | 21,1% (41) | 28,9% (56) | **trượt** |
| Tên cơ quan tự thêm | 20,1% (39) | 15,5% (30) | 26,3% (51) | **trượt** |
| Tên người / tên mẫu / số điện thoại bịa | 1,5% / 0 / 0 | 1,5% / 0 / 0 | 1,5% / 0 / 0 | đạt |
| Cụt / lặp | 18,0% / 2,6% | 21,6% / 8,2% | 23,7% / 2,1% | đạt |
| T1 / thể thức / giây | 99,0 / 95,2 / 34,0 | 98,5 / 93,1 / 40,1 | 98,7 / 93,5 / 16,1 | đạt |
| Số ngoài đầu vào / tên bài báo tự đặt | 1,5% / 1,0% | 1,0% / 1,5% | 2,6% / 5,2% | đạt |
| 36 đề có ý: bỏ sót hạn, số liệu | 15,8% (9/57) | 54,4% (31/57) | 24,6% (14/57) | **trượt** (≤ 10%) |
| 36 đề có ý: bài tự thêm / số ngoài đầu vào | 16,7% / 2,8% (1 bài) | 8,3% / 0 | 19,4% / 8,3% | **trượt** |

- **Kết luận theo cổng: B9 KHÔNG ĐẠT.** Theo cổng cũ QĐ-64 (để thay v1.1) cũng không đạt: tên cơ quan 20,1% > 17,8%. v1.1 vẫn là mô hình soạn thảo của sản phẩm. Trượt số đo máy nên không chấm mù 30 cặp.
- **So từng cặp:**
  - Hơn B4 đủ rõ: bỏ sót hạn, số liệu (chỉ B9 sót 1 đề, chỉ B4 sót 13 đề, p = 0,002); bài lặp (4 và 15, p = 0,02).
  - Kém B4 nhưng chưa đủ rõ: thông tin tự thêm (28 và 22, p = 0,48); tên cơ quan (25 và 16, p = 0,21). Tính chặt cơ quan địa phương: 26 so với 17 bài, p = 0,06. Dạy để trống nơi gửi không làm giảm thói quen suy ra tên tỉnh từ địa danh trong trích yếu ("Long Thành" → "tỉnh Đồng Nai").
  - Hơn v1.1 đủ rõ: bài có thông tin tự thêm (47 so với 76, p = 0,001), bài lặp (5 so với 34, p < 0,001). v1.1 nhanh hơn (22,8 giây).
  - So với B10 (30B): B9 tốt hơn ở phần lớn chỉ số máy nhưng chưa chỉ số nào đủ rõ (p từ 0,10 trở lên); B10 nhanh gấp đôi.
- **AI đọc 27 bài** (20 bài chọn vì bị bắt hoặc cụt, 7 bài ngẫu nhiên; vài bài dài chỉ đọc phần đầu):
  - 4/9 chỗ "bỏ sót" là máy chấm không nhận ra: ba ngày viết "30 tháng 4 năm 1975" thay cho "30/4/1975", một ngày đề gõ nhầm "năm 2920" mà bài sửa thành 2020. Đếm lại cùng một cách cho cả ba bản: B9 5/57, B10 13/57, B4 30/57. **Cổng không đổi, vì đã ghi trước theo máy chấm này**; các chỉ số khác vẫn trượt.
  - Chỗ sót thật: bỏ hạn 19/12/2025; để trống ngày 18/10/2021 đã được giao; bỏ mức 12% và hai mức công suất.
  - Bịa tên một bộ trưởng (M12-0151).
  - **Lỗi mới: ghi địa chỉ một công ty** không có trong đầu vào, 3 bài; một địa chỉ có sẵn trong bài học m24. m23, m24 chưa che địa chỉ, bộ sau phải che. Tệp công khai đã che ba chỗ này.
- **Bài "cụt" phần lớn do phần mềm sinh, không phải do mô hình:** 29/35 bài cụt của B9 (B4 38/42, B10 39/46, v1.1 30/46) dừng đúng chỗ bộ chặn lặp ngắt. Mô hình bắt đầu lặp một mục thì phần mềm dừng hẳn, nên bài mất luôn phần kết, Nơi nhận và khối ký. Đề có ý chỉ đạo chỉ cụt 2/36. Hướng sửa: bỏ khối lặp rồi cho viết tiếp phần kết. Giao thức đo cũ giữ nguyên để so được với các bản trước.
- **Thêm luật cứng QĐ-76, tỷ lệ bài còn bị bắt:** v1.1 39,2% → 11,3%; B4 21,1% → 6,2%; B9 24,2% → 9,3%; B10 28,9% → 14,4%. Số này không dùng để xét cổng mô hình.
- **So với phỏng đoán ghi trước:** bỏ sót thấp hơn B4 (85%): đúng. Xuống ≤ 10% (10%): không. Không thua B4 ở tên cơ quan (40%): không. Đạt đủ số đo máy (8%): không.

## QĐ-76 · Luật cứng "không được giao thì để trống" cho đường soạn của trợ lý
- **Ngày:** 27/12/2026. Làm trong lúc máy huấn luyện nghỉ; chỉ dùng bài đã sinh, chưa chạy với mô hình thật trong ứng dụng.
- **Vì sao:** năm bản 30B đổi dữ liệu vẫn tự suy ra tên cơ quan địa phương; số hiệu và tên bài báo tự đặt giảm mạnh nhưng chưa hết. Việc này phần mềm chặn được, không cần chờ mô hình.
- **Luật** (`tro_ly/de_trong.py`): soạn xong, chỗ nào phần được giao không có thì thay bằng chỗ trống, giữ khung ("Ủy ban nhân dân tỉnh …"). Áp cho tên cơ quan, số hiệu và ngày đi kèm, mã số, điện thoại, thư điện tử, tên bài báo, ngày, số liệu, họ tên sau chức danh. Chỉ bỏ, không thêm chữ. Màn hình liệt kê từng chỗ đã bỏ để cán bộ điền lại nếu đúng. Không động tới tên biển đảo, tên nước, ngày lễ; đếm lại Hoàng Sa, Trường Sa, Biển Đông trước và sau, lệch thì giữ bản gốc và báo.
- **Đo trên bài đã sinh** (bộ bắt trước và sau là một, nên "sau" thấp là đương nhiên; điều cần xem là cái giá):

| | 30B (B10) trước → sau | 14B (B4) trước → sau |
|---|---|---|
| Bài bị bắt có thông tin tự thêm | 28,9% → 14,4% | 21,1% → 6,2% |
| Bài tự thêm số hiệu, chỉ có trích yếu / có ý chỉ đạo | 2,6% / 8,3% → 0 / 0 | 1,0% / 0 → 0 / 0 |
| Bài tự đặt tên bài báo | 5,2% → 1,0% | 1,5% → 1,0% |
| Bài có cơ quan địa phương không được giao | 25 → 0 (trên 194) | 17 → 0 |
| Chỗ trống mỗi bài | 8,3 → 9,0 | 8,7 → 9,1 |
| Thể thức; T1 | không đổi | không đổi |
| Bỏ sót hạn, số liệu được giao | 24,6%, không đổi | 54,4%, không đổi |
| Bài lặp | 2,1% → 3,1% | 8,2%, không đổi |

- **Phần còn bị bắt, đã xem hết danh sách:** đa số là bắt lố tên bộ có đuôi thừa ("Bộ Công an và Ủy"); còn lại là tên một loại cơ sở ("Bệnh viện Đa khoa") và tên huyện bị nhận nhầm là họ tên người. Những chỗ này để cờ, không tự xoá.
- **Lỗi của chính luật này, đã chữa trước khi đưa lên:** bản đầu xoá nhầm "Hoàng Sa" vì bộ kiểm nhận là họ tên người, xoá ngày Quốc khánh, xoá tên bệnh viện được giao. Đã thành phép kiểm trong `tro_ly/kiem.py`.
- **Phát hiện một chỗ mù của cổng đo:** với văn bản từ 7/2025, phần mềm chèn danh sách 34 tỉnh vào đầu vào, nên bộ kiểm coi mọi tên tỉnh là "được giao". Tính chặt thì số bài có cơ quan địa phương không được giao tăng từ 19 lên 25 ở B10, từ 13 lên 17 ở B4 (trên 194). Cổng của B9 giữ nguyên như đã ghi; con số tính chặt báo kèm. Tên các bộ trong danh sách bộ máy cũng được coi là được giao; luật này không xoá tên bộ, ứng dụng vẫn gắn cờ.
- **Không đổi cách chấm mô hình:** cổng nhận mô hình vẫn đo trên bài CHƯA qua luật này. Luật là lớp bảo vệ của sản phẩm, áp như nhau cho mọi mô hình.
- **Chưa giải quyết:** bỏ sót hạn chót và số liệu được giao. Luật xoá được chữ thừa, không viết hộ được ý thiếu.

## QĐ-77 · Xử lý vụ việc thừa kế, đất đai: kho luật dân sự, máy tính pháp lý, bộ soát
- **Ngày:** 27/12/2026. Lâm yêu cầu vượt lỗi của ứng dụng AI Pháp luật (Viettel) trên một vụ giả định.
- **Lỗi của câu trả lời đó, theo loại:** dẫn luật không có thật ("Luật Đất đai năm 2014"); gán sai nội dung Điều 133 Bộ luật Dân sự (nội dung nêu ra là của Điều 123) rồi bảo ngân hàng nhầm; dùng Bộ luật Dân sự 2015 cho giao dịch 2016 mà không qua điều khoản chuyển tiếp; ghi tòa cấp tỉnh thay tòa huyện; bỏ sót phần của người con 17 tuổi (Điều 644); chia sai cả ba phương án. Không lỗi nào cần mô hình lớn hơn mới tránh được: đều là việc tra và tính.
- **Cách làm:** mô hình chỉ đọc đề thành bảng dữ kiện và viết lời giải thích. Phần mềm tính phần chia (phân số), thời hiệu, tuổi lúc mở thừa kế, tòa, luật có hiệu lực theo ngày; đưa căn cứ nguyên văn; soát lại câu trả lời; mô hình được sửa một lần.
- **Kho luật** `sot/phap_luat/dan_su.jsonl`: 2.662 mục từ 8 văn bản và 3 án lệ (án lệ chỉ là tóm tắt bằng lời của hệ thống). Phần có hai bản chép độc lập thì so từng chữ; Luật Đất đai 2024 và Luật Hôn nhân và gia đình 2014 mới có một bản.
- **Cổng, ghi TRƯỚC khi chạy dây chuyền này với mô hình:** ba đề trong `kiem_vu_viec/`, mỗi đề 8 ý. Đạt khi MỖI đề từ 7/8 trở lên và không có luật, điều, án lệ bịa hoặc gán sai. AI chấm (mô phỏng, không phải người).
- **Giới hạn ghi trước:** đề 1 là đề đã biết lỗi của đối thủ; đề 2, đề 3 do Claude soạn cùng lúc viết phần mềm nên không phải đề giấu. Đạt cả ba vẫn CHƯA đủ để nói hơn sản phẩm khác: cần đề do người khác ra, hai bên trả lời cùng điều kiện.
- **Chạy thử đề 1 (30B gốc, bản nén 4 bit, trên máy chủ, 27/12):** để mô hình tự trả lời: khoảng 2,5/8, có dẫn sai điều, trượt. Có dây chuyền, bản đầu: mô hình viết đúng gần hết nhưng tự kể phép chia thì quên cộng phần hưởng từ người chết trước, và dài quá bị cắt. Sửa: phần chia giao hẳn cho phần mềm, bài viết ngắn lại.
- **Đề 2 làm lộ lỗi nặng:** mô hình ghi cụ Nhàn vào danh sách nhưng quên nối là mẹ ông Tâm; phần mềm chia rất chính xác trên dữ kiện sai. Sửa thành luật chung: người chưa nối quan hệ thì hỏi lại một câu hẹp, vẫn chưa rõ thì dừng không chia; tên, ngày, con số không thấy trong đề thì sửa theo đề hoặc báo nghi. Vì sửa sau khi thấy đề 2 nên đề 2 không còn là đề kiểm sạch; thêm đề 4 (ghi đáp án trước khi chạy). Đề 3 và đề 4 chạy trên mã đã đóng ở lần ghi này.
- **Đề 4 (chạy trên mã đã đóng) cũng trượt ở phần đọc đề:** "Ông Lộc và bà Mai cùng bán", mô hình chỉ ghi một người bán, phần chia sai theo. Đề 2 còn thêm một lỗi: mô hình tự kẻ thêm bảng chia sai dù đã dặn không kẻ. Sửa: ghi đủ người cùng bán và đối chiếu câu trong đề; phần mềm bỏ mọi bảng do mô hình kẻ. Hai lần liền lỗi nặng đều nằm ở khâu ĐỌC ĐỀ, không ở luật hay phép tính. Thêm đề 5, ghi đáp án trước; đề 3 và đề 5 chạy trên mã đóng lần hai.
- **Đề 5 (chạy sạch trên mã đóng lần hai): 6/8, KHÔNG đạt cổng.** Đọc đề đúng hết, bảng chia đúng hết; nhưng lời văn nói bà Oanh không được hưởng gì từ chồng, ngược với chính bảng chia (25 m²), và mô hình tự tính lại sai bảy dòng (phần mềm đã bỏ). Sửa: phần mềm ghi rõ từng người hưởng từ ai, vì sao; bộ soát bắt câu nói ngược với phép chia. Thêm đề 6 (tiền gửi, thời hiệu 10 năm, đã hết hạn), ghi đáp án trước. Đề 3 và đề 6 chạy trên mã đóng lần ba; đây là lần đóng cuối của đợt này, kết quả ra sao ghi vậy.
- **Kết quả đợt này** (30B gốc, nén 4 bit; AI chấm, mô phỏng, không phải người):

| Đề | Lần chạy sạch đầu tiên | Vì sao | Mã cuối, dựng lại từ bài đã sinh |
|---|---|---|---|
| 1 (đề của đối thủ) | không phải đề sạch | dùng để phát triển; mục 2 còn nói ngân hàng không ngay tình quá chắc | 7,5/8 |
| 2 | trượt | đọc sót quan hệ mẹ con | 7,5/8 |
| 3 | 7,5/8, đạt | một câu nhầm anh chị em ruột vào hàng thừa kế thứ nhất | 7,5/8 |
| 4 | trượt | đọc sót người cùng bán | chưa chạy lại phần viết |
| 5 | 6/8, trượt | lời văn nói ngược bảng chia | 8/8 |
| 6 | đủ ý nhưng trượt | gán Án lệ 26 cho động sản; lỗi do chính phần mềm gợi ý | 8/8 |

- **Kết luận: CHƯA đạt cổng.** Chạy sạch chỉ 1/5 đề đạt. Điểm ở cột cuối là sau khi sửa theo đúng lỗi đã thấy, không được dùng để nói hệ thống đã tốt. Phép chia chưa sai lần nào khi dữ kiện đọc đúng; mọi lỗi nặng nằm ở khâu đọc đề và lời văn.
- **Mô hình 30B gốc không hỗ trợ, đề 1:** khoảng 2,5/8.
- **Việc tiếp:** bộ 20 đề mới do người khác hoặc quy trình tách biệt ra, chạy một lượt không sửa giữa chừng; chạy trên máy Mac (nhanh hơn nhiều); chạy cả 14B; nhờ luật sư duyệt luật tính và đáp án.

## QĐ-78 · Dò máy tính thừa kế bằng vụ ngẫu nhiên và bản tính thứ hai
- **Ngày:** 27/12/2026. Lâm hỏi có nên thêm lớp kiểm chứng hình thức bằng Lean cho phần trả lời luật.
- **Đính chính QĐ-77:** câu "phép chia chưa sai lần nào khi dữ kiện đọc đúng" chỉ đúng với sáu đề đã chạy. Dò rộng hơn thì máy tính có lỗi luật thật: người được di chúc cho hưởng nhưng chết trước người lập di chúc vẫn được chia phần, trong khi khoản 2 Điều 643 Bộ luật Dân sự 2015 và khoản 2 Điều 667 Bộ luật Dân sự 2005 nói phần đó không có hiệu lực. Ngoài ra chương trình dừng đột ngột khi ngày bán ghi sau ngày mọi người bán đã chết.
- **Cách dò** (`tro_ly/kiem_bat_bien.py`): sinh 20.000 vụ ngẫu nhiên; kiểm tổng các phần bằng tài sản, không ai có phần âm, không ai đã chết còn giữ phần; so với bản tính thứ hai viết thẳng từ lời luật, không gọi hàm của bản chính.
- **Kết quả:** bản cũ vỡ ở 2.034 vụ vì lỗi di chúc và 723 vụ vì dừng đột ngột. Tỷ lệ này là của bộ sinh ngẫu nhiên, không phải của vụ thật. Sau khi sửa: 20.000 vụ không thấy ca vỡ, chạy khoảng 10 giây.
- **Giới hạn:** đây là dò, không phải chứng minh. Hai bản tính do cùng một AI viết nên có thể hiểu sai luật giống nhau; chưa có luật sư duyệt. Bộ sinh chưa có từ chối nhận di sản, hàng thừa kế thứ hai, con riêng, nhiều di chúc, hết thời hiệu.
- **Về Lean:** chưa thêm. Lean chỉ bảo đảm phần quy tắc và phép tính; các lỗi nặng còn lại nằm ở khâu đọc đề và lời văn. Làm sau khi có kết quả bộ đề mới và quy tắc đã được luật sư duyệt.

## QĐ-79 · m25: 300 cặp đề thừa kế có chi tiết gài
- **Ngày:** 27/12/2026. Lâm duyệt sinh 300 cặp để dạy mô hình nhận ra chi tiết nào làm đổi kết quả.
- **Cách làm** (`scripts/m25_du_lieu.py`): hai đề trong một cặp chỉ khác một dữ kiện. Mỗi đề kèm hai hoặc ba nhận định, trả lời Đúng, Sai hoặc Chưa đủ căn cứ. **Đáp án do phần mềm tính** từ dữ kiện biết trước, bằng hai bản tính độc lập phải khớp nhau; không mô hình ngôn ngữ nào viết đáp án. Khung câu của đề do Claude soạn. "Chưa đủ căn cứ" cũng là phép tính: thử mọi khả năng còn lại của dữ kiện thiếu, kết quả khác nhau thì chưa đủ.
- **18 kiểu gài** và một kiểu đối chứng (đổi chi tiết vô hại, kết quả phải giữ nguyên). Chia 220 cặp học, 20 cặp kiểm trong lúc học, 60 cặp giấu. Phần giấu dùng tên, nơi chốn, câu nhiễu, lối kể riêng; hai kiểu (ly hôn chưa có hiệu lực, con riêng) chỉ có ở phần giấu để đo khả năng áp dụng sang chỗ chưa gặp.
- **Loại bỏ vì thiếu nguồn chắc:** con nuôi chưa đăng ký (kho chưa có Luật Nuôi con nuôi); tòa án theo ngày nộp đơn (kho chỉ có bản sau sửa đổi); ngân hàng có ngay tình hay không (tòa phải đánh giá, chỉ giữ nhận định về nguyên tắc); con riêng thuộc hàng thừa kế nào.
- **Lỗi đọc tay bắt được trước khi dùng:** kiểu "lời tuyệt đối" bị đảo nhãn; người đã chết đứng đơn; người từ chối nhận di sản có thuộc hàng thứ nhất hay không là câu hai nghĩa. Đều đã sửa. Bộ kiểm `scripts/m25_kiem.py` 21/21.
- **Cổng cho bản 14B sẽ huấn luyện (ghi TRƯỚC khi hỏi mô hình nào), trên 60 cặp giấu; một cặp đạt khi đúng nhận định đích ở cả hai đề:**
  - 42 cặp thuộc kiểu đã học và đối chứng: từ 36 trở lên; trong đó 10 cặp đối chứng từ 9 trở lên.
  - 18 cặp thuộc hai kiểu chưa học: từ 12 trở lên.
  - Dẫn đúng điều ở nhận định đích: từ 90%. Trả lời "Chưa đủ căn cứ" khi thật ra đủ: không quá 5% nhận định.
  - Hơn bản gốc trên cùng 60 cặp, kiểm định từng cặp p < 0,05.
  - Phần huấn luyện này tách khỏi phần soạn văn bản, nên không được làm đổi kết quả soạn văn bản.
- **Luật chọn dữ liệu học:** đo 14B gốc trên phần học trước. Kiểu nào gốc đã đạt từ 11/12 cặp thì chỉ giữ hai cặp để ôn.
- **Dự đoán ghi trước:** 30B gốc trên 20 cặp kiểm đạt 8 đến 13 cặp; hỏng nhiều nhất ở nhóm thiếu dữ kiện và chết trước hay chết sau.
- **Sửa đề sau câu trả lời đầu tiên của mô hình (cổng giữ nguyên, phần giấu chưa mô hình nào thấy):** 30B gốc trả lời "chưa đủ căn cứ" vì đề không nói các con có khả năng lao động hay không. Nó có lý: với người con đã thành niên, thiếu điều đó thì chưa kết luận được. Đã thêm vào mọi đề câu khép dữ kiện: khả năng lao động, có ai từ chối, còn người thừa kế nào khác. Câu lệnh cũng yêu cầu ghi chi tiết không quá 30 từ, vì bản đầu dài quá bị cắt. Một câu trả lời ở bản đề cũ đã bỏ, không tính.
- **Giới hạn:** một lĩnh vực; câu chữ do khung sinh nên đều hơn hồ sơ thật; hai bản tính do cùng một AI viết; chưa có luật sư duyệt.
- **Đo thử 30B gốc (bản nén 4 bit, trên máy chủ, 27/12), mới xong 9 trong 20 cặp kiểm** vì máy chủ chậm (khoảng 5 phút rưỡi một đề) và hết giờ chạy nền: **đạt 3/9 cặp**; nhận định đích đúng 11/18; **dẫn đúng điều luật 18/18**. Đạt: người được di chúc đã mất, tài sản chung hay riêng, từ chối nhận di sản. Hỏng: tuổi lúc mở thừa kế, chết trước hay chết sau, thời hiệu (coi tiền gửi là bất động sản), cha mẹ còn sống, khả năng lao động (tật nhẹ mà vẫn đi làm thì coi là mất khả năng), hình thức di chúc (lập luận đúng nhưng ghi ngược nhãn vì nhận định ở thể phủ định).
- **Đọc kết quả:** mô hình biết điều luật nào, nhưng không so dữ kiện của vụ này với điều luật; nhiều cặp nó trả lời hai đề y như nhau. Đây đúng là chỗ cần dạy. Chưa so được với dự đoán 8 đến 13 trên 20 vì mới có 9 cặp; ba nhóm thiếu dữ kiện chưa đo. Mẫu nhỏ, không dùng để kết luận tỷ lệ.
- **Đo 14B gốc (bản nén 4 bit, trên máy Mac, 28/12, 3 giờ 8 phút) trên cả 300 cặp: đạt 91/300 cặp** (học 60/220, kiểm 7/20, giấu 24/60). Nhận định đích đúng 352/600; dẫn đúng điều luật ở đích 525/600. Trong 243 cặp mà đáp án phải đổi, **161 cặp nó trả lời hai đề y như nhau**.
  - Gộp ba phần, số cặp đạt trên 15: luật cũ hay mới 0; thiếu ngày mất 0; thiếu ngày sinh 0; tuổi lúc mở thừa kế 0; chết trước hay sau 1; khả năng lao động 1; cha mẹ còn sống 2; thiếu khác 2; thời hiệu 2; người được di chúc đã mất 3; hình thức di chúc 3; hộ gia đình 6; tài sản chung 6; từ chối 7; lời tuyệt đối 11; đăng ký kết hôn 14. Ly hôn 2/9, con riêng 9/9, đối chứng 22/42.
  - **Nguyên nhân đọc từ câu trả lời:** mô hình kết luận theo vai ("là con dâu", "là mẹ", "là con") rồi dừng, không so hai mốc ngày. Có câu tự nói "thời điểm mở thừa kế là 21/9/2016, luật 2015 có hiệu lực từ 01/01/2017" mà vẫn kết luận áp dụng luật 2015. Gần như không bao giờ trả lời "Chưa đủ căn cứ": 2/67 nhận định cần trả lời như vậy. Với nhận định ở thể phủ định, đúng 54%; thể khẳng định, đúng 67%.
  - Cặp đối chứng đạt 22/42. Trong 20 cặp hỏng, 17 cặp trả lời hai đề như nhau (đề gốc của cặp đã khó), chỉ 3 cặp đổi ý vì chi tiết vô hại.
  - Trên cùng 9 cặp kiểm mà 30B gốc đã làm: 14B đạt 0/9 (đúng 9/18 đề), 30B đạt 3/9 (đúng 11/18 đề). Mẫu quá nhỏ để kết luận.
- **Áp luật chọn dữ liệu học đã ghi trước** (đạt từ 11/12 trên phần học thì chỉ giữ hai cặp): chỉ kiểu đăng ký kết hôn (11/12) được giảm. 15 kiểu còn lại đều cần dạy.
- **Lưu ý về cổng, không đổi cổng:** trong 18 cặp của hai kiểu chưa học, bản gốc đã đạt 11 (con riêng 9/9, ly hôn 2/9), nên mốc 12/18 gần như không đo được khả năng áp dụng sang chỗ mới. Khi báo cáo phải nêu riêng ly hôn.
- **Việc tiếp (đã làm 28/12):** đo 14B gốc trên cả 300 cặp bằng `scripts/do_m25_mac.sh` sau khi B9 xong; dựa vào đó chọn kiểu cần dạy.

## QĐ-80 · Quyết định bị chặn lặp cắt giữa chừng thì phải viết tiếp các điều
- **Ngày:** 28/12/2026. Chỉ sửa đường soạn của trợ lý (`tro_ly/phan_ket.py`, `tro_ly/may_chu.py`). Giao thức đo mô hình và Bàn soạn thảo giữ nguyên.
- **Đính chính QĐ-75:** câu "bài mất luôn phần kết, Nơi nhận và khối ký" chỉ đúng với giao thức đo. Trong ứng dụng, phần từ "Nơi nhận" đã được viết tiếp từ QĐ-32.
- **Lỗi thật trong ứng dụng:** quyết định bị cắt ngay ở phần căn cứ thì ứng dụng nhảy thẳng tới "Nơi nhận", bài không có điều nào. Trên 194 đề soạn thảo, v1.1 có 46 bài bị cắt, 6 bài là quyết định, 2 bài chưa tới Điều 1 (M12-0097, M12-0105); một bài dừng giữa Điều 1 (M12-0107). B4 và B9 không có bài nào thuộc diện này, B10 có một bài.
- **Cách sửa:** quyết định chưa có Nơi nhận thì (1) chưa có điều nào: bỏ căn cứ dở câu, đặt khung "QUYẾT ĐỊNH:" và "Điều 1." cho mô hình viết tiếp; (2) có điều nhưng chưa có điều thi hành: đặt khung điều kế tiếp cho mô hình viết. Phần mềm chỉ thêm chữ khung. Mô hình không viết được thì về đường cũ. Bài có cờ "đọc kỹ từ Điều …". Luật để trống QĐ-76 vẫn chạy sau cùng.
- **Chưa sửa ở đây (xem QĐ-81):** công văn, thông báo, công điện bị cắt giữa chừng.
- **Mốc ghi trước khi thử với mô hình thật** (13 đề quyết định của m12, `scripts/thu_phan_ket_mac.sh`, v1.1 và B9): 13/13 bài có điều, đánh số liền mạch, có Nơi nhận; bài không bị cắt phải trùng bản cũ; AI đọc từng bài được viết tiếp, điều viết thêm lạc trích yếu ở quá một bài thì không nhận.
- **Kết quả lần 1 với mô hình thật (28/12, `ket_qua/qd80/`):**
  - v1.1: 5/13 bài phải viết tiếp. Số bài có điều và đánh số liền mạch 12 → 13/13; có điều thi hành 7 → 11/13; Nơi nhận 13/13. B9: 0/13 bài bị cắt, đủ cả 13. Bài không bị cắt trùng bản cũ.
  - AI đọc 5 bài viết tiếp của v1.1: 4 bài điều viết thêm đúng trích yếu; 1 bài (M12-0097, giải quyết khiếu nại) lạc, viết cả "Nơi nhận" vào Điều 2. **Đạt mốc đã ghi (không quá một bài lạc).**
- **Lỗi đọc thấy và đã sửa sau lần 1** (kiểm bằng phép thử và bài đã sinh, chưa chạy lại với mô hình thật):
  - Căn cứ dở kết bằng dấu phẩy, ý viết dở trong điều: bỏ trước khi viết tiếp. Mô hình viết "Nơi nhận" vào khung điều: bỏ khung đó. Vẫn thiếu điều thi hành: có cờ.
  - Diện tích ("2.047 m2") và thời hạn đất ("50 năm") máy tự nghĩ lọt qua luật để trống, vì bộ bắt chưa có đơn vị này. Đã thêm vào `tro_ly/de_trong.py`, không sửa bộ bắt đóng băng. Áp lại lên 4 × 194 bài đã đo: chỉ bỏ diện tích, thời hạn đất và ký hiệu người gõ máy không được giao; không bỏ nhầm chỗ nào.
  - v1.1 chép ký hiệu người gõ máy của văn bản thật ("…/10/2026") ở 8/194 bài. Đã bỏ ở đường soạn. **Bộ dữ liệu sau phải che dòng này.**
  - **B9 tự quyết kết quả khiếu nại:** đề chỉ ghi "giải quyết khiếu nại lần hai" mà bài viết "chấp thuận" và giao khắc phục hậu quả. Phần mềm không biết kết quả đúng, nên thêm cờ đứng đầu danh sách cho quyết định về khiếu nại, tố cáo, tranh chấp, xử phạt, kỷ luật, cưỡng chế, thu hồi đất, bồi thường khi ô ý chỉ đạo để trống.
- **Chưa bắt được:** kết luận viết bằng chữ, ví dụ "thời hạn sử dụng đất: lâu dài" (B9, M12-0105).
- **Chạy lại với mô hình thật (28/12, 12:55–13:16, `ket_qua/qd80/*_lan2.jsonl`):** bản thô của cả 26 bài trùng lần 1, nên khác biệt chỉ do phần sửa.
  - v1.1: vẫn 13/13 bài có điều, liền mạch, có Nơi nhận. M12-0105 đã để trống diện tích và thời hạn; ý viết dở ở M12-0098 đã bỏ; M12-0097 không còn "Nơi nhận" trong Điều 2 và có đủ ba cờ. B9: 12/13 bài không đổi, M12-0098 đổi vì để trống số.
  - M12-0097 viết thêm mục 3 sau chỗ ký tên. Đã sửa (`cat_sau_ky`), kiểm trên bài này; chưa chạy lại.
- **Kẽ hở của luật để trống QĐ-76, thấy nhờ lần 2:** "được giao" xét bằng cách tìm chữ số ở bất kỳ đâu trong lời yêu cầu, nên "30 m2" được giữ vì có "Nghị định 30/2020", "02 người" được giữ vì có "2020". Nay bỏ số trong ký hiệu, ngày, điều khoản trước khi so; diện tích và số năm phải khớp cả đơn vị.
  - Áp lên 4 × 194 bài đã đo: 13 bài bị bỏ thêm, chỗ nào cũng là số đề không giao; không chỗ nào thôi bỏ. **Bốn bài là số người chết hoặc bị thương trong công điện về tai nạn, cháy** (B4 ba bài, B10 một bài).
  - Tỷ lệ "sau luật" ở QĐ-76 tính theo luật cũ, không tính lại.

## QĐ-81 · Công văn, thông báo, công điện bị cắt giữa chừng: làm cho xong bài thay vì nối thẳng Nơi nhận
- **Ngày:** 28/12/2026. Chỉ sửa đường soạn của trợ lý. Giao thức đo mô hình, bộ bắt đóng băng và Bàn soạn thảo giữ nguyên.
- **Đo lại quy mô:** bộ chặn lặp của ứng dụng chặt hơn bộ trong giao thức đo. Mô phỏng đúng chỗ ứng dụng cắt (đối chiếu 26 bài thật ở QĐ-80: trùng từng chữ cả 26) cho thấy số bài bị cắt trên 194 đề: **v1.1 59 bài (30%)**, B4 46, B9 39, B10 46. Của v1.1: thông báo 26/56, công điện 16/36, quyết định 10/23, công văn 6/78, chỉ thị 1/1; 27 bài còn để lại câu dở hoặc tiêu đề trơ ("2. Bộ Tư pháp").
- **Nguyên nhân:** thông báo và công điện là danh sách giao việc. Đề chỉ có trích yếu nên mô hình hết ý thì chép lại mục cũ, đổi tên bộ.
- **Cách sửa** (`tro_ly/phan_ket.py`, `tro_ly/may_chu.py`):
  1. *Dọn đuôi:* bỏ câu dở, tiêu đề không còn ý bên dưới, và mục cuối giống mục trước từ 90% (đề có ý chỉ đạo thì không bỏ mục giống nhau).
  2. *Câu kết theo loại*, rút từ văn bản thật trong dữ liệu học: 173/196 thông báo và 528/628 công văn của Văn phòng Chính phủ kết bằng "… thông báo để …"; thông báo kết quả điều hành kết bằng "Trên đây là …"; 42/62 công điện kết bằng chính mục cuối nên không thêm gì. Phần mềm đặt khung, mô hình viết nốt; câu có chữ số, chỗ trống hoặc chưa trọn thì không nhận.
  3. *Viết tiếp thân bài* có cấm chép (không cho lặp lại đoạn dài từ 30 mã của phần đã viết): dùng khi bài chưa có nội dung nào, hoặc đề có ý chỉ đạo mà bản nháp còn sót ý; bù được ý mới giữ.
  4. *Cảnh báo:* đã bỏ mấy đoạn, mục nào do máy viết tiếp, bài chưa có nội dung thì báo không dùng được. Thông báo kết luận cuộc họp mà đề chưa giao nội dung kết luận: báo đầu tiên rằng các ý giao việc là máy tự viết, không phải lời người chủ trì.
- **Hai cách đem đo:** A = 1 + 2 + 4 (không viết thêm nội dung). B = như A nhưng luôn viết tiếp thân bài (bước 3) trước câu kết.
- **Kiểm không cần mô hình:** 110 phép kiểm đạt. Chạy cả 776 bài đã đo của bốn mô hình qua đường mới với mô hình giả lập: 586 bài không bị cắt giữ nguyên từng chữ; bộ cấm chép chạy với MLX thật trên một mô hình nhỏ.
- **Mốc ghi trước khi chạy mô hình thật** (`scripts/qd81_do.py`, `scripts/do_qd81_mac.sh`; đề số lẻ để chọn cách, đề số chẵn để xác nhận):
  - *Nhận một cách khi*, trên cả hai nửa của v1.1: từ 95% số bài đạt đủ năm điều (một Nơi nhận; thân bài kết "./."; không tiêu đề trơ; có câu kết đúng loại; không có hai mục trùng nguyên văn).
  - *Mặc định chọn A.* Chỉ chọn B nếu, trên cả hai nửa: năm điều không kém A; tỷ lệ mục gần trùng không hơn A quá 5 điểm phần trăm; số chỗ phải để trống mỗi bài không quá 1,25 lần A; và AI đọc mù 20 cặp chọn B ở ít nhất 12 cặp. Lý do nghiêng về A: B viết thêm việc mà không ai giao.
  - *30 đề có ý chỉ đạo:* mọi bài đủ năm điều trừ bài mà chính mô hình viết trọn từ đầu; số bài còn sót ý không nhiều hơn khi tắt bước 3.
  - *B9:* chỉ báo cáo cách A, không dùng để chọn.
- **Thêm khi đọc các bài đầu của lượt chạy thật (28/12, không ảnh hưởng mốc đã ghi):** dòng "Lưu: VT, KGVX (2).vt. 4", "CN. pvc" còn dính ký hiệu người gõ máy và rác quét ảnh chép từ dữ liệu học: v1.1 95/194 bài, B4 137/194, B9 và B10 không bài nào. Nay phần sau nơi soạn và số bản bị bỏ ở bước để trống.
- **Sửa chính tả kiểu quét ảnh (`tro_ly/chinh_ta.py`, 28/12, không ảnh hưởng mốc đã ghi):** mô hình học theo văn bản quét nên viết "đây mạnh", "vượt thâm quyền", "cuộc hợp". Trên 194 bài: v1.1 có 91 bài phải sửa, B4 48, B9 53, B10 54.
  - Danh sách gồm các cụm sai trong mọi ngữ cảnh, chọn tay từ 227 ứng viên dò tự động; cụm mơ hồ thì bỏ hoặc kèm điều kiện chữ đứng trước, đứng sau. Đã soi ngữ cảnh mọi lần khớp trên 1.552 bài máy và toàn bộ dữ liệu học; vòng soi đầu loại được các chỗ sửa nhầm "phổ biến pháp luật", "tài chính phù hợp", "quần đảo tạo điều kiện".
  - Cụm người soạn tự gõ trong đề thì để nguyên. Màn hình liệt kê từng chỗ đã sửa. Số chữ, dòng và tên biển đảo không đổi.
  - **Bộ dữ liệu sau phải chạy qua bộ sửa này trước khi học.**
- **Màn hình (28/12), thấy khi mở thử trang thật:** lỗi thể thức trước đây hiện mã kỹ thuật ("quoc_hieu_viet_tat"), nay hiện tiếng Việt; hai cảnh báo nặng (máy tự viết kết luận, bài chưa có nội dung) đứng riêng ở đầu, chữ "Chưa dùng được", cả trong khung trò chuyện; gọi đúng tên ô "Yêu cầu thêm". Trang nhắc trước ngay trong ô đó khi trích yếu là kết luận cuộc họp hoặc giải quyết khiếu nại, xử phạt, thu hồi đất.
- **Kết quả lượt 1 trên v1.1 (28/12, 13:31–14:17, `ket_qua/qd81/B1_8b_l13_ket.jsonl`; một đề loại Chỉ thị ứng dụng từ chối nên còn 58 bài):**

| | A, đề chọn | A, đề xác nhận | B, đề chọn | B, đề xác nhận |
|---|---|---|---|---|
| Đủ năm điều | 24/28 (86%) | 30/30 | 17/22 (77%) | 24/26 (92%) |
| Mục gần trùng | 4,4% | 1,8% | 13,6% | 8,3% |

  - **Cách A chưa đạt mốc** (cần 95% trên cả hai nửa). **Cách B bị loại:** không đạt mốc, và mục gần trùng hơn A quá 5 điểm trên cả hai nửa. B đã trượt điều kiện bắt buộc nên không đọc mù 20 cặp.
  - Bốn bài hỏng của A: ba thông báo "kết quả chỉ đạo, điều hành" mà câu kết mô hình viết không đạt nên bị bỏ; một bài (M12-0069) là máy đếm nhầm dòng nơi gửi trùng tiêu đề mục.
  - Đã sửa: loại này dùng câu kết viết sẵn, chỉ nhắc lại trích yếu ("Trên đây là … trân trọng thông báo./."); các loại khác có câu dự phòng khi mô hình viết không đạt. Hai mục giống nhau từ 90% thì báo người soạn, không tự bỏ. **Phải đo lại mới được coi là đạt** (QĐ-82).

## QĐ-82 · Khi người soạn đã ghi yêu cầu: bài phải có đủ ý và đúng hạn đã giao
- **Ngày:** 28/12/2026.
- **Phát hiện khi đọc bài của lượt QĐ-81:** với 30 đề yêu cầu viết kiểu bút phê, v1.1 viết đúng câu nhưng để "ngày … tháng … năm …" ở chỗ đã được giao hạn. Trên 20 bài đầu, **62 trên 78 hạn, ngày, số liệu của yêu cầu không có trong bài (khoảng 80%)** và khoảng 15% số ý vắng hẳn; văn bản thật chỉ thiếu 4% và 1%. Bộ kiểm cũ không thấy vì chỉ đếm ngày đủ ba số và bỏ qua ý không có số.
- **Thước mới** (`tro_ly/do_phu.py`, tất định): tách yêu cầu thành từng ý, mở chữ viết tắt (BYT, PTTg…), xem ý nào không có đoạn nào trong bài chứa nửa số chữ của nó, hạn và số liệu nào không có. Cân trên văn bản thật của 30 đề: báo nhầm 0,8% số ý, 5/132 hạn và số liệu.
- **Điền lại hạn đã giao:** chỉ dùng ngày có trong yêu cầu, chỉ điền vào chỗ mô hình để trống, khi trùng số hiệu văn bản đứng ngay trước, hoặc vế câu khớp từ 60% và hơn chỗ đứng nhì 15 điểm; hạn giao việc thì đơn vị nhận việc phải trùng đơn vị ở đầu mục. Yêu cầu không ghi năm thì không tự thêm năm. Không chắc thì để trống.
  - Bản đầu điền sai một chỗ (M12-0088: hạn 30/9 của các tỉnh vào mục của Bộ Xây dựng, đúng ra là 15/9). Luật "đúng đơn vị" thêm vì chỗ này. Sau đó AI đọc từng chỗ: 22/22 đúng trên 20 bài của v1.1; 8/8 đúng trên bộ 36 đề khác chưa dùng khi viết luật (bài của B4).
- **Màn hình:** liệt kê từng yêu cầu chưa thấy đủ trong bài, thiếu hạn nào; liệt kê từng hạn đã điền lại kèm câu yêu cầu để người soạn đối chiếu.
- **So các mô hình trên 36 đề có yêu cầu đã đo trước đây** (`ket_qua/qd74`, chưa điền lại): hạn, số liệu rơi B4 56,7%, B8 21,7%, B10 18,3%, **B9 6,7%**; ý vắng 2,7%, 5,4%, 5,8%, 2,7%. Yêu cầu của bộ này gần như chép từ văn bản gốc, dễ hơn bút phê thật, nên chưa kết luận cho sản phẩm.
- **Mốc ghi trước khi đo** (`scripts/do_qd82_mac.sh`, 30 đề bút phê, cả hai bản đều qua phần mềm mới nhất): chọn B9 làm mô hình soạn thảo của ứng dụng khi đủ bốn điều:
  1. hạn, số liệu rơi của B9 không quá một nửa của v1.1;
  2. ý vắng của B9 không nhiều hơn v1.1;
  3. số bài phải để trống thông tin máy tự thêm, hoặc còn cờ thông tin ngoài đề, của B9 không hơn v1.1 quá ba bài;
  4. AI đọc mù 30 cặp: B9 thắng ở ít nhất 60% số cặp phân thắng bại, và không có hạn nào bị điền sai chỗ ở cả hai bản.
  - Cổng mô hình QĐ-75 của B9 vẫn là không đạt; quyết định này là về cả sản phẩm (mô hình cộng phần mềm). Thiếu một điều thì giữ v1.1.
  - Cùng lượt đo lại cách A của QĐ-81 trên 58 bài, mốc 95% giữ nguyên.
- **Đọc sớm 18 bài đầu của B9 (28/12, 14:54, `ket_qua/qd82/B9_14b_m24_y_18de.jsonl`), cùng 18 đề, cùng phần mềm:**

| | v1.1, bản thô | v1.1 + phần mềm | B9 + phần mềm | văn bản thật |
|---|---|---|---|---|
| Hạn, số liệu rơi | 80,0% | 50,8% | 13,8% | 4,6% |
| Ý vắng | 15,2% | 15,7% | 3,3% | 0% |
| Bài còn cờ ngoài đề hoặc phải để trống | | 18/18 | 10/18 | |

  - **Nhưng thước này khen B9 quá mức:** B9 giữ đủ ý vì chép sát yêu cầu, nên 10/18 bài lọt cả câu dặn nội bộ ("Vụ NC soạn gấp công điện… ký") hoặc nhãn ghi chú ("Văn bản đến:"), 16/18 bài để chữ viết tắt kiểu bút phê trong thân bài. Văn bản như vậy chưa gửi được. Phải sửa trước khi so (QĐ-83); lượt QĐ-82 dừng để khỏi đo bản đã biết là hỏng.

## QĐ-83 · Chuẩn hóa ô "Yêu cầu thêm" trước khi đưa cho mô hình
- **Ngày:** 28/12/2026.
- **Cách làm** (`tro_ly/chuan_yeu_cau.py`, tất định):
  1. *Tách câu dặn nội bộ* ("Vụ CN soạn… Trình PCN … ký") khỏi yêu cầu. Nơi gửi trong câu dặn thành dòng "Kính gửi" (công văn, công điện). Người ký lấy ra để đặt đúng khối ký.
  2. *Mở chữ viết tắt* của bút phê; số hiệu văn bản giữ nguyên. Chữ hai nghĩa thì không đoán: "xin ý kiến BCT" giữ nguyên và hỏi lại người soạn (Bộ Công Thương hay Bộ Chính trị).
  3. *Đổi nhãn ghi chú thành câu* ("Hạn báo cáo TTg: trước …" thành "Báo cáo Thủ tướng Chính phủ kết quả thực hiện trước ngày …").
  4. *Dặn về nơi nhận* ("Báo cáo TTg và PTTg …; đồng gửi …") đưa vào phần Nơi nhận, không để lẫn thành việc phải làm (B9 đã hiểu nhầm ở M12-0030).
  5. *Sau khi soạn:* chữ viết tắt còn sót trong thân bài thì viết đủ; cặp chức danh vô lý ("KT. THỦ TƯỚNG" rồi "PHÓ CHỦ NHIỆM") được sửa.
- **Kiểm:** 133 phép kiểm đạt. Trên 30 đề bút phê không mất hạn hay số liệu nào khi chuẩn hóa. Lưu ý: bảng chữ viết tắt được soát trên chính 30 đề này, nên số "chữ chưa rõ" ở đề mới sẽ cao hơn.
- **Mốc ghi trước khi đo** (`scripts/do_qd83_mac.sh`): giữ nguyên bốn điều kiện chọn B9 của QĐ-82, thêm điều kiện thứ năm cho bản được chọn: không quá 1/30 bài lọt câu dặn hoặc nhãn ghi chú, không quá 1/30 bài còn chữ viết tắt bút phê trong thân bài. Cùng lượt đo lại cách A của QĐ-81, mốc 95% trên cả hai nửa giữ nguyên.
- **Vá phần đối chiếu yêu cầu khi đọc 5 bài đầu của lượt đo (28/12, 15:20):** ở M12-0014 mô hình bỏ mất câu "Thủ tướng giao hai Bộ nghiên cứu…" mà máy không báo, vì tên hai bộ có ở câu kết. Nay phần việc phải thấy riêng, không tính tên cơ quan; ngưỡng 45%. Trên văn bản thật: báo nhầm khoảng 2% số ý, nhận ra khoảng 71% ý vắng (trước là 0,8% và 62%). **Mốc QĐ-82, QĐ-83 vẫn chấm bằng thước cũ đã ghi trước;** thước mới báo cáo kèm.

## QĐ-84 · Chuyện đã xảy ra, căn cứ, hiệu lực lấy từ đề, không để mô hình tự kể
- **Ngày:** 28/12/2026. Người đặt việc: Lâm ("Kiểm tra tiến độ để phát hiện sớm những lỗi cần sửa giống như lần trước").
- **Vì sao:** AI đọc hết 24 bài đầu của B9 trong lượt đo QĐ-83 (AI kiểm, mô phỏng, không phải người). Thước tự động cho 23/24 bài đạt về khung, nhưng đọc nội dung thấy lỗi thước không bắt:
  1. *Kể sự việc không có trong đề:* "Sáng nay, Thủ tướng Chính phủ đi kiểm tra công trường" (M12-0078), "các nạn nhân bị thương" (M12-0083).
  2. *Thêm cơ quan vào danh sách dự họp* (M12-0112, 0120, 0141); *ghi sai người cho ý kiến* (M12-0030, 0046).
  3. *Quyết định rơi căn cứ và tờ trình đã giao* (M12-0106: tám văn bản), *đổi ngày hiệu lực đã giao thành "từ ngày ký"* (M12-0103, 0104), *để trống số hiệu đề đã cho*.
  4. *Chạy lan:* "Phối hợp với Sở A…", "Phối hợp với Sở B…" từ a) tới o) (M12-0100, 234 giây).
  5. *Rơi kết luận người soạn đã giao* ("không có căn cứ", M12-0097) mà máy không báo.
- **Cách sửa** (`tro_ly/su_viec.py`, `phan_ket.chay_lan`, `do_phu.thieu`; tất định, không cần huấn luyện lại): đoạn mở đầu thông báo kết luận dựng lại từ trích yếu và dòng họp trong đề; người cho ý kiến, căn cứ, tờ trình, ngày hiệu lực, số hiệu lấy từ đề; ba mục liền nhau chỉ đổi tên đơn vị thì dừng sinh, trừ đơn vị có trong đề; câu kể sự việc ngoài đề hiện trong khung đỏ để cán bộ xóa hoặc xác nhận; kết luận và số hiệu bị rơi thì báo.
- **Kiểm:** 151 phép kiểm và 66 phép kiểm vụ việc đạt. Cho phần mềm chạy trên 30 văn bản thật: không thêm căn cứ, không đổi hiệu lực, không điền nhầm chỗ nào. Dấu hiệu "chạy lan" không bắt nhầm bài nào trong 1.500 văn bản thật. Thêm kiểm kết luận và số hiệu làm tăng đúng một chỗ báo nhầm trên 30 văn bản thật.
- **Tính lại 24 bài B9 từ bản thô (không sinh lại,** `scripts/qd84_tinh_lai.py`**):** hạn, số liệu bị rơi 22/102 còn 8/102; ý thiếu 9 còn 7 trên 279. Sáu số hiệu điền lại đều đúng (AI đọc).
- **Mốc không đổi.** Mốc chọn B9 của QĐ-82, QĐ-83 giữ nguyên. Kết quả sẽ báo cả hai con số: đúng phần mềm lúc chạy và tính lại bằng phần mềm mới, áp như nhau cho cả v1.1 lẫn B9.
- **Chưa sửa được:** số liệu bị nói giảm ("trên 60 xã" thành "60 xã", M12-0079); quyết định giải quyết khiếu nại vẫn yếu, chỉ nên coi là khung (M12-0097).

## QĐ-85 · Con số đúng mà nghĩa sai, và các lỗi còn lại của 30 bài B9
- **Ngày:** 28/12/2026, 16:10. AI đọc nốt 6 bài cuối của B9 (AI kiểm, mô phỏng, không phải người).
- **Lỗi thấy khi đọc:**
  1. *Con số đúng, đi với việc khác:* đề ghi "kiểm đếm 93%", bài ghi "đã giải phóng mặt bằng được 93%" (M12-0127). Đây là loại nguy hiểm nhất vì cán bộ thấy số quen sẽ không soát.
  2. *Mất chữ chỉ mức:* "trên 60 xã" thành "60 xã" (M12-0079).
  3. *Tự đoán danh sách tỉnh nhận văn bản* (M12-0127, có tỉnh dự án không đi qua); *dòng "Trợ lý TTg" trong quyết định của tỉnh* (M12-0106); *hạn "trong tháng 10 năm 2024" không có trong đề* (M12-0081).
  4. **Lỗi của phần mềm, không phải của mô hình:** bảng chữ viết tắt mở "ĐKKD" thành "đăng ký kinh doanh" trong khi đề nói về cắt giảm thủ tục, tức "điều kiện kinh doanh" (M12-0061); "PTTg TT" không mở thành "Phó Thủ tướng Thường trực" (M12-0081); "(kèm bản chụp)" lọt vào bài.
- **Sửa** (tất định): báo con số đi với việc khác; trả lại chữ "trên", "khoảng"; đổi danh sách tỉnh tự đoán thành "có liên quan"; bỏ dòng nơi nhận của cơ quan khác; để trống hạn theo tháng máy tự đặt; "ĐKKD" xét theo ngữ cảnh, không rõ thì hỏi lại; báo cụm lời đệm lặp từ bốn lần.
- **Kiểm:** 162 phép kiểm đạt. Trên 30 văn bản thật: 45 số liệu, báo nhầm 1.
- **Chưa sửa được bằng phần mềm:** B9 giữ nguyên giọng ghi chú của đề thành văn bản ("Bộ Quốc phòng: đất quốc phòng."), chưa viết thành câu giao việc đầy đủ. Phần này phải sửa ở dữ liệu huấn luyện lượt sau.

## QĐ-86 · Kết quả so B9 với v1.1 trên 30 đề bút phê, và lượt xác nhận trên đề mới
- **Ngày:** 28/12/2026, 16:40. Tệp: `ket_qua/qd83/`. Người đọc là AI (mô phỏng, không phải người).
- **Kết quả theo mốc ghi trước (QĐ-82, QĐ-83), phần mềm lúc chạy:**

| Mốc | v1.1 | B9 | |
|---|---|---|---|
| 1. Hạn, số liệu rơi, B9 không quá nửa v1.1 | 76/132 | 25/132 | đạt |
| 2. Ý vắng, B9 không hơn v1.1 | 49/358 | 9/358 | đạt |
| 3. Bài có thông tin ngoài đề, B9 không hơn v1.1 quá 3 | 23 | 14 | đạt |
| 4a. Đọc mù, B9 thắng từ 60% | | người 1: 23/30, người 2: 24/30 | đạt |
| 4b. Không hạn nào điền sai chỗ ở cả hai bản | **1 chỗ** | 0 | **không đạt** |
| 5. Lọt câu dặn, còn chữ viết tắt, mỗi loại không quá 1 | 0, 0 | 0, 1 | đạt |

  - **4b không đạt:** M12-0048, bản của v1.1. Phần mềm điền hạn 15/01/2025 (việc của Bộ Xây dựng) vào mục máy tự giao cho Bộ Tài chính. Cả hai người đọc đều thấy; lượt AI tự soát trước đó đã bỏ sót. Lỗi nằm ở phần mềm điền hạn, không ở B9, nhưng mốc ghi "cả hai bản" nên **không nới: chưa chọn B9**, xác nhận lại trên đề mới.
  - Hai người đọc trùng nhau 29/30 cặp: 23 cặp B9, 6 cặp v1.1. v1.1 hơn chủ yếu ở chỗ B9 tự thêm chuyện hoặc thêm lời khen chê.
  - **B9 vẫn chưa gửi đi ngay được:** người đọc thấy lỗi nặng (bịa hoặc sai) ở 19/30 bài của B9, 22 và 26 bài của v1.1. Phần lớn là tự dẫn văn bản không số.
- **Sửa ngay** (tất định): hạn chung của việc do Bộ A chủ trì không điền vào mục giao Bộ B; bỏ văn bản không số mô hình tự dẫn khi đề không giao văn bản nào cùng loại (dòng căn cứ, "tại Nghị quyết số …", ngoặc đơn), luật và nghị định làm căn cứ chung thì giữ; chỗ còn lại báo để điền hoặc xóa; câu máy tự khen, tự chê hiện khung đỏ; lời tự nhắc của người soạn mà mô hình chép vào bài thì bỏ. 166 phép kiểm đạt.
- **Lượt xác nhận trên 30 đề mới** (`scripts/do_qd86_mac.sh`): 30 văn bản m12 chưa dùng làm đề bút phê (rút ngẫu nhiên, hạt giống 20261229: 9 công văn, 8 thông báo, 7 công điện, 6 quyết định), hồ sơ việc do một AI khác viết từ văn bản thật, không biết phần mềm sửa gì. Chỉ để thử, không đưa vào huấn luyện. Cả hai mô hình soạn lại từ đầu bằng phần mềm mới nhất.
- **Mốc ghi trước khi đo, chọn B9 khi đủ cả sáu:**
  1. hạn, số liệu rơi của B9 không quá một nửa của v1.1;
  2. ý vắng của B9 không nhiều hơn v1.1;
  3. số bài phải để trống hoặc còn cờ ngoài đề của B9 không hơn v1.1 quá ba bài;
  4. hai AI đọc mù độc lập: B9 thắng từ 60% ở cả hai người; và không ngày, hạn, số hiệu nào do phần mềm điền bị sai chỗ, ở cả hai bản;
  5. bản B9 không quá 1/30 bài lọt câu dặn, không quá 1/30 bài còn chữ viết tắt bút phê;
  6. số bài có lỗi nặng của B9 không quá 10/30 ở mỗi người đọc (lượt này 19/30).
  - Đủ điều 1 đến 5 mà thiếu điều 6: B9 thay v1.1 trong ứng dụng thử, nhưng chưa được coi là dùng được cho cán bộ. Thiếu một trong năm điều đầu thì giữ v1.1.
  - Nghiệm thu cuối là của Lâm.
- **Trước khi đo, chạy khô phần mềm trên 30 văn bản thật của bộ mới:** thấy phần "bỏ văn bản không số" bỏ nhầm căn cứ của đề ghi kiểu "QĐ 1300 (28/4/2021)"; đã sửa (ngày có trong đề thì giữ). Thước đếm ý bỏ dòng dặn nơi nhận và câu "không nêu hạn". Ngoài hai điểm này, phần mềm giữ nguyên, kể cả bảng chữ viết tắt, để bộ đề mới còn là đề chưa thấy.
- **Đo lại cách A của QĐ-81 trên v1.1 (28/12, 16:52), 58 bài bị cắt giữa chừng, một đề máy từ chối:** nửa chọn 27/28 (96,4%), nửa kiểm 30/30 (100%); mốc 95% trên cả hai nửa: **đạt** (lượt đầu 24/28 và 30/30). Bài hỏng duy nhất M12-0069: công điện có hai mục chép nhau. Mục gần trùng 4,4% và 1,8%. Cách A được giữ. Đây là kết quả về khung bài, chưa phải về nội dung: các đề này chỉ có trích yếu, thân bài do máy tự viết.
- **Lượt xác nhận QĐ-86 (28/12, 17:32): dừng giữa chừng, không đạt mốc 5.** Đọc 14 bài B9 đầu: 2 bài lọt câu dặn nội bộ ("Vụ CN làm công văn… Trình Phó Chủ nhiệm ký"), mốc cho tối đa 1. Lỗi ở phần mềm đọc bút phê: bộ đề mới viết khác bộ cũ. Bộ `k3mp_b` từ đây là **đề để sửa lỗi, không còn là đề xác nhận**; lượt xác nhận sau phải dùng đề khác.

## QĐ-87 · Hiểu bút phê viết cộc: chuẩn hóa rộng hơn và viết lại thành câu đủ trước khi soạn
- **Ngày:** 28/12/2026, 18:05.
- **Lỗi thấy trên 14 bài đầu của đề mới:**
  1. *Câu dặn không nhận ra* khi viết "làm công văn", "chuyển văn bản… cho BXD xử lý"; dòng "Kính gửi" dính cả "báo ý kiến PTTg Vũ Đức Đam".
  2. *Tên người ở câu dặn bị phần mềm tự xóa* ("Phó Thủ tướng [Họ và tên] có ý kiến"), vì bước để trống chỗ máy đoán không coi câu dặn là thông tin đã cho.
  3. *Chữ viết tắt chưa có trong bảng* (DA, XHH, VB, HĐ, QH, NN, BV…): 26/30 đề còn chữ chưa rõ.
  4. *Nơi nhận ghi trọn trong đề* không được dùng; mô hình tự thêm bộ, ngành.
  5. **Giọng ghi chú đi thẳng vào văn bản:** "3. Chốt: chỉ còn một app cho dân.", "Giữ chắc QP, AN.", "Tiền: Bộ Tài chính chủ trì". Mô hình soạn chép sát đề, nên đề cộc thì văn bản cộc. Đây là lý do lớn nhất khiến bài chưa trình ký được.
- **Sửa** (tất định, trừ điểm 5): nhận câu dặn theo đơn vị soạn và "Trình … ký"; tách đúng nơi gửi, nơi nhận; khoảng 80 chữ viết tắt thêm vào bảng, chữ nhiều nghĩa xét theo chữ đứng cạnh; người đi cùng, ngày kiểm tra vào đoạn mở đầu.
- **Điểm 5, `tro_ly/viet_lai.py`:** trước khi soạn, chính mô hình gốc trên máy (tắt phần huấn luyện) viết từng ý thành câu văn hành chính đủ. Phần mềm soát từng câu: đủ mọi con số, tên riêng, chữ phủ định, chữ "trên", "trước", kết luận của ý gốc; không thêm số, tên cơ quan nào; không đạt thì giữ nguyên ý gốc. Màn hình cho xem câu gốc và câu viết lại. Không cần huấn luyện lại, không gọi mạng.
- **Kiểm:** 178 phép kiểm đạt. 30 đề mới: chữ viết tắt chưa rõ còn ở 9 đề (trước 26). Phần viết lại chưa thử được trên mô hình thật trong kho này; lượt thử 16 đề (`scripts/do_qd87_mac.sh`) là để đọc xem câu viết lại có đúng ý không, **không phải để chấm mốc**.
- **Sau lượt thử:** nếu dùng được thì viết bộ 30 đề thứ ba từ văn bản chưa đụng tới, chạy xác nhận B9 với v1.1 theo sáu mốc của QĐ-86, giữ nguyên.
- **Đọc nốt 14 bài sau của lượt đã hỏng (18:30), sửa thêm trước khi thử QĐ-87:**
  1. **M12-0094, công điện vụ cháy trường học: B9 bịa nguyên nhân** "do học sinh … tự đốt nến gây cháy", bịa lời "biểu dương tinh thần dũng cảm". Lỗi nặng nhất từ trước tới nay. Nay nguyên nhân sự cố mà đề không nêu thì **bỏ hẳn**, có ghi lại; lời khen tự thêm hiện khung đỏ.
  2. **Phần mềm điền sai:** ngày của Nghị định 102 (30/7/2024) điền vào Luật Tổ chức chính quyền địa phương (M12-0099). Nay ngày của luật chỉ điền khi đề ghi ngày của đúng luật ấy.
  3. Căn cứ ghi gọn ("NĐ 102/2024 (30/7/2024), 151/2025 (…)", "QĐ của tỉnh: 1300 (28/4/2021)") nay mở thành số hiệu đủ; số lẻ đề cho mà không ghi đơn vị ("giao thông 534,76") không bị xóa nữa.
  - 182 phép kiểm đạt.
- **Bộ đề xác nhận thứ ba** đang do một AI khác viết từ 30 văn bản chưa đụng tới (hạt giống 20261230), yêu cầu nhiều giọng ghi khác nhau. Người sửa phần mềm **không đọc** bộ này trước khi đo, chỉ chạy kiểm máy.

## Che thêm thông tin cá nhân (28/12/2026)
- `m12/dap_an.jsonl` (M12-0128) và `m3/test_de.jsonl` (T2-0009): một thông báo trúng thưởng hóa đơn của cơ quan thuế có họ tên và mã số thuế của 21 người dân. Đã thay bằng `[HỌ TÊN]`, `[SỐ GIẤY TỜ]`. Nguồn là văn bản đã công khai, nhưng không có lý do giữ trong kho thử. Bản cũ còn trong lịch sử git.

### QĐ-87, bổ sung khi đọc lượt thử (28/12/2026, AI kiểm, mô phỏng, không phải người)
- Đọc năm bài đầu của lượt thử 16 đề. Việc viết ghi chú thành câu làm mất hẳn giọng ghi chú ở bốn bài; bài thông báo PC-COVID còn một mục "Chưa được: …" vì phần mềm trả lại câu viết lại do khác chữ phủ định.
- Lỗi mới thấy và đã sửa: câu viết lại tự thêm việc ("chuẩn bị hồ sơ", "theo dõi, đôn đốc") nay bị trả lại; số nghị định ghi cụt ("Nghị định 35") bị mô hình đoán sai năm, nay lấy đúng số ở dòng căn cứ; "Dẫn chiếu …: Điều 10 (…)" thành câu; câu bị trả lại được viết lại riêng một lần nữa.
- Quyết định mở như thông báo ("… có ý kiến như sau:") và thiếu dòng "QUYẾT ĐỊNH:" thì phần mềm dựng lại. Bài tự kể nội dung một điều luật mà đề không cho thì cắm cờ để đối chiếu.
- Cách A (QĐ-81) đo thêm trên B9, chỉ để biết: đủ phần kết 17/18 và 21/21; bài hỏng duy nhất (khối ký nằm trên Nơi nhận) đã sửa bằng phần mềm.
- Sáu cổng chọn mô hình ở QĐ-86 giữ nguyên, sẽ áp trên bộ đề thứ ba chưa ai đọc.

## QĐ-88 (28/12/2026, viết TRƯỚC khi đo): lượt xác nhận để chọn mô hình soạn thảo
- **Kết luận của lượt thử QĐ-87** (AI kiểm, mô phỏng, không phải người): đọc cả 16 bài. 15 bài: giọng ghi chú gần như mất hẳn, không lọt câu dặn nội bộ, không còn bịa nguyên nhân hay lời khen, gần như đủ ý. **Một bài hỏng hẳn** (M12-0134, thông báo kết quả điều hành tuần của tỉnh): B9 viết toàn căn cứ bịa, không có nội dung, mất 405 giây. Cách viết lại được giữ.
- **Phần mềm thêm sau khi đọc** (216 phép kiểm đạt): trích yếu thật cho căn cứ khi số và ngày khớp chỉ mục công khai; phụ lục dựng nguyên văn từ yêu cầu; bỏ câu máy nối thêm sau ý của đề; bỏ quan hệ với văn bản không số; thêm câu hiệu lực, câu dẫn người cho ý kiến khi thiếu; nơi nhận lấy theo đề; gọi đủ tên thay cho "Bộ cũng", "2 phường"; đổi khẩu ngữ còn sót; **mô hình bỏ sót nguyên một dòng việc thì phần mềm đưa thẳng câu ấy vào đúng thứ tự, lạc đề (sót từ 60% số dòng) thì dựng lại cả thân bài từ yêu cầu**, có báo cho người soạn. Phần này áp như nhau cho cả hai mô hình, nên cổng 1 và 2 đo cả hệ thống, không đo riêng mô hình.
- **Vì sao phải thử lại 8 đề trước khi đo:** các phần trên mới kiểm bằng cách tính lại từ bài cũ, chưa chạy với mô hình thật. Bộ xác nhận chỉ dùng được một lần, nên lỗi phần mềm phải lộ ra ở đề thử trước.
- **Bộ xác nhận:** 30 đề từ 30 văn bản chưa từng dùng (11 công văn, 10 thông báo, 8 công điện, 1 quyết định), do một AI khác viết. Người sửa phần mềm không đọc trước khi đo. Mã SHA-256 của tệp: `fa23112068ee0110cc46fea7ae58b3c181e04db03805dcb5fd5eaede2275a180`. Tệp chỉ lên kho sau khi đo và che thông tin cá nhân. Hạn chế: chỉ có một quyết định, nên kết quả không nói được nhiều về loại này.
- **Đóng băng:** phần mềm được lấy một lần khi nhận lệnh "chay", ghi mã bản vào `qd88/da_dong_bang.txt`; từ đó không đổi. Hai mô hình dùng cùng phần mềm, mỗi mô hình tự viết lại yêu cầu bằng phần gốc của mình.
- **Sáu cổng: giữ nguyên chữ của QĐ-86**, áp trên bộ này. Đạt cả sáu: B9 thay v1.1. Đạt 1 đến 5, hỏng 6: B9 thay v1.1 trong ứng dụng thử nhưng chưa coi là dùng được cho cán bộ. Hỏng bất kỳ cổng nào từ 1 đến 5: giữ v1.1. Người nghiệm thu cuối cùng là anh Lâm.
- **Hai lượt thử trước khi đóng băng** (28/12, 19:54 và 20:29; 16 bài B9, AI kiểm, mô phỏng, không phải người): lượt 1 có bốn lỗi nặng (kể việc chưa làm thành đã làm; "thuế sử dụng đất" thay cho "tiền sử dụng đất"; rơi phần việc của Thuế tỉnh; ghi nhầm người giao việc). Lượt 2, sau khi sửa: 6/8 bài không thấy lỗi nặng; hai bài còn lỗi là M12-0101 (chức vụ ủy viên tự đặt, câu "bãi bỏ các quyết định trước đây", "Sở trưởng") và M12-0036 (tự thêm danh sách nội dung báo cáo, dẫn hai nghị quyết không số). M12-0134, bài hỏng hẳn ở QĐ-87, lần này đủ nội dung. Các lỗi này đều đã sửa bằng phần mềm; 238 phép kiểm đạt. Phần sửa sau lượt 2 mới kiểm bằng cách tính lại, chưa chạy với mô hình thật.
- **Từ đây đóng băng.** Không sửa phần mềm soạn thảo, bảng viết tắt hay thước đo cho tới khi hai mô hình chạy xong bộ xác nhận.

### QĐ-88 · Kết quả lượt xác nhận (28/12/2026, 22:20): B9 KHÔNG đạt, giữ v1.1
- Chạy 20:55 đến 22:03 trên phần mềm đóng băng `fe31db1`, đủ 30 + 30 bài, không đề nào bị từ chối. Tệp: `ket_qua/qd88/`, đề: `k3mp_c/de.jsonl` (đã che một số nhà). Người đọc là AI (mô phỏng, không phải người), hai người đọc độc lập, thứ tự và tên X/Y đảo riêng cho từng người.

| Cổng | v1.1 | B9 | |
|---|---|---|---|
| 1. Hạn, số liệu rơi, B9 không quá nửa v1.1 | 39/145 | 9/145 | đạt |
| 2. Ý vắng, B9 không hơn v1.1 | 56/471 | 29/471 | đạt |
| 3. Bài phải để trống hoặc còn cờ ngoài đề, B9 không hơn v1.1 quá 3 | 24 | 4 | đạt |
| 4a. Đọc mù, B9 thắng từ 60% ở cả hai người | | người 1: 21/30, người 2: 19/30 | đạt |
| 4b. Không ngày, hạn, số hiệu nào phần mềm điền sai chỗ, cả hai bản | **1 chỗ** | 0 | **không đạt** |
| 5. Lọt câu dặn; còn chữ viết tắt (mỗi loại không quá 1/30 của B9) | 2; 2 | **7; 5** | **không đạt** |
| 6. Bài có lỗi nặng của B9 không quá 10/30 ở mỗi người đọc | 26; 25 | **19; 16** | **không đạt** |

- **Cổng 5: thước máy đếm ra 0 và 0, đó là thước sai, không phải bài sạch.** Thước chỉ biết các chữ viết tắt, kiểu dặn đã gặp. Đọc bằng mắt: lọt câu dặn ở M12-0011, 0039, 0049, 0059, 0075, 0116, 0126; chữ viết tắt trong thân bài ở M12-0049, 0075, 0090, 0126, 0131. Ghi theo số đọc được.
- **4b không đạt:** M12-0090, bản v1.1. Phần mềm điền "908/BTC-PTHT ngày 23/01/2026" (văn bản hướng dẫn) vào chỗ trống của câu "ý kiến của Bộ Tài chính … về kết quả thực hiện Nghị quyết 17". Hai người đọc cùng thấy.
- **Nguyên nhân gốc của cổng 5:** bước viết ghi chú thành câu (QĐ-87) chỉ xét dòng có gạch đầu dòng. 16/30 đề của bộ này viết kiểu khác (nói liền một mạch, đánh nhãn "KN1", "Chung –", "[Vì sao]", dấu "•", đánh số) nên **không câu nào được viết lại**; B9 chép nguyên. Ở 14 đề còn lại, 43/111 câu viết lại bị trả về câu gốc, phần lớn (36) vì phép kiểm coi chữ viết tắt ("PL", "KQ", "TQ") là tên riêng bị mất. Các bộ đề thử trước đều gạch đầu dòng nên không lộ ra.
- **Bài học về cách làm:** thêm từng chữ, từng mẫu câu vào phần mềm sau mỗi bộ đề thì bộ sau lại lộ kiểu khác. Lượt sửa sau phải xử lý mọi cách ghi bằng một cơ chế chung, và thước đo phải tự phát hiện được giọng ghi chú chưa từng gặp.
- **Đọc mù cho thấy:** B9 thắng nhờ đủ việc, đúng số; v1.1 văn trơn hơn nhưng bịa và bỏ việc nhiều. Lỗi nặng còn lại của B9: đảo vai chủ trì (M12-0082, 0138), căn cứ tự đặt (M12-0074, 0096), kể thêm bối cảnh khi đề quá ngắn (M12-0072), hiểu sai "GĐ" (gia đình) thành Giám đốc (M12-0075).
- Bộ `k3mp_c` từ đây là đề để sửa lỗi. Lượt xác nhận sau phải dùng bộ khác.

## QĐ-89 (28/12/2026, 22:40): đọc được mọi kiểu giao việc, không vá từng chữ nữa
- **Vì sao:** QĐ-88 cho thấy phần mềm chỉ hiểu những kiểu ghi đã gặp. Ba thay đổi dưới đây là cơ chế chung, không phải danh sách thêm chữ.
- **1. Viết lại mọi dòng** (`tro_ly/viet_lai.py`): không còn chỉ xét dòng gạch đầu dòng; nhận nhãn mọi kiểu ("KN1,", "[Vì sao]", "Chung –", "B2 – …"), dòng đánh số, lời nói liền; lời dặn người soạn thì bước này trả chữ BỎ và phần mềm kiểm lại trước khi bỏ. Câu bị trả về được viết lại riêng từng câu lần cuối.
- **2. Chữ viết tắt chưa có trong bảng** (`tro_ly/chu_tat.py`, từ viễn `cum_tu.json.xz` rút từ 65.867 dòng văn bản trong phần dạy, không lấy văn bản của các bộ đề): đoán theo chữ đứng cạnh. Chắc thì viết đủ; chưa chắc thì đưa các nghĩa có thể cho mô hình chọn theo cả câu; vẫn không rõ thì để nguyên và báo người soạn. "GĐ" không còn mặc định là Giám đốc.
- **3. Lời dặn lẫn giữa câu** (`tro_ly/loi_dan.py`): nhận theo việc (ai soạn, ai ký, cách trình bày, không có hạn), không theo vị trí dòng. Thử trên 1.353 văn bản thật: không bỏ nhầm câu nào.
- **Thước mới "giọng ghi chú"** (`tro_ly/giong.py`): lời dặn, chữ viết tắt, nhãn, lời nói thường còn trong thân bài. Trên 30 bài B9 của QĐ-88, thước này thấy 5 bài lọt lời dặn, 8 bài có chữ viết tắt lạ, **18 bài còn nhãn**, 12 bài còn lời nói thường; thước cũ báo 0. Trên 153 văn bản thật: 0 lời dặn, 0 nhãn, 1 bài báo nhầm lời nói thường. Các lỗi còn sót hiện cờ cho người soạn.
- **Soát chỗ phần mềm điền** (`su_viec.soat_dien`): số hiệu điền vào câu nói việc khác thì trả lại chỗ trống. Trên 31 chỗ đã điền của v1.1 ở QĐ-88: trả lại đúng một chỗ sai, giữ 30 chỗ đúng.
- **Chưa biết:** các phần trên mới kiểm bằng phép thử và tính lại; bước viết lại chưa chạy với mô hình thật trên kiểu ghi mới. Thử bằng `scripts/do_qd89_mac.sh` trên hai bộ đề đã dùng (`k3mp_b`, `k3mp_c`).
- **Lượt xác nhận sau** (ghi trước): bộ đề mới, sáu cổng giữ nguyên chữ; riêng cổng 5 đếm bằng thước mới **và** đọc bằng mắt, lấy số lớn hơn. Đây là siết chặt, không phải nới.
- **Soát lại 30 đề `k3mp_c` sau khi đọc bằng phần mềm mới, chưa cần mô hình (28/12, 23:15):** thấy và sửa thêm bốn lỗi chung: nơi nhận viết liền trong lời nói bị coi là việc phải làm; người ký viết nhiều kiểu không nhận ra (18/30 đề, nay còn 7 đề chỉ ghi chung chung như "cấp phó", "Lãnh đạo Chính phủ"); đề mục là tên cơ quan bị tách khỏi việc bên dưới, đây là lý do B9 đảo vai chủ trì ở M12-0082 và M12-0138; "9T", "T10", "Q.I" chưa được viết đủ. Nay mô hình được cho biết mỗi việc nằm dưới đề mục nào.
- **Lượt 1 trên máy của Lâm (28/12, 23:09), chỉ bước viết lại, 14B gốc, 30 đề `k3mp_c`** (AI kiểm, mô phỏng, không phải người): mọi kiểu ghi đều được viết thành câu hành chính. Đọc từng câu của 24 đề đầu thì thấy và sửa: chữ viết tắt hiểu khác nhau trong cùng một bài ("LP" ba nghĩa), nay hỏi nghĩa một lần cho cả bài; "trong tháng 6" thành "trước tháng 6"; số hiệu bị đoán đuôi ("522/NN-PTNT"); phép soát trả lại nhầm vì "hàng không" có chữ "không", vì số trong nhãn, trong tên "Ban Chỉ đạo 389". Tìm thêm một lỗi cũ nặng: câu nội dung ở dòng thứ hai có chữ "tham mưu" bị coi là lời dặn và mất hẳn (M12-0074), nên B9 phải tự đặt ra phần mở đầu.

- **Lượt 2 (28/12, 23:34), sau khi sửa các lỗi trên:** 236 câu viết lại, phần mềm trả về 17 câu (7%; lượt 1 là khoảng một phần ba ở các đề đầu), trung bình 42 giây mỗi đề. AI kiểm, mô phỏng, không phải người.

## QĐ-90 (29/12/2026, 00:20): dựng thân bài thẳng từ câu đã viết lại và đã soát
- **Vì sao:** đọc 30 bài thì thấy yêu cầu đã được viết lại đúng, nhưng B9 soạn từ đó vẫn làm sai nghĩa thêm một lần nữa: M12-0021 giao việc cho Bộ trong khi đề giao cho tỉnh, M12-0018 thêm một câu "phải bảo đảm…" đề không có, M12-0082 đảo vai chủ trì. Mỗi lần mô hình viết lại là một lần có thể sai.
- **Làm gì** (`tro_ly/dung_than.py`): công văn, thông báo, công điện có từ hai ý trở lên thì phần mềm ghép thân bài từ chính các câu đã soát, theo đúng thứ tự và đề mục của người giao việc: bối cảnh, câu dẫn người cho ý kiến, từng việc, câu kết. Mô hình soạn thảo giữ phần khung (quốc hiệu, trích yếu, câu kết, nơi nhận, khối ký). Yêu cầu quá ngắn và quyết định thì vẫn để mô hình soạn.
- **Hệ quả phải nói rõ:** với ba loại này, chất lượng thân bài nay do bước viết lại (mô hình gốc 14B, chưa huấn luyện thêm) và phép soát quyết định; phần huấn luyện B9 chỉ còn góp ở khung và ở các bài không dựng được. Bài của người giao việc ghi thiếu thì bài dựng cũng thiếu: phần mềm không tự nghĩ thêm việc.
- **Mốc so, ghi trước khi chạy đọc mù** (người viết phần mềm đã đọc các bài dựng thử nên không được tính là người đọc): hai AI đọc độc lập, tên và thứ tự đảo riêng, trên các đề `k3mp_c` dựng được. Dùng cách dựng khi đạt cả ba: (1) mỗi người đọc chọn bài dựng ở ít nhất 60% số cặp so với bài B9 mới soạn trọn; (2) số bài có lỗi nặng của cách dựng không nhiều hơn ở cả hai người đọc; (3) hạn, số liệu rơi và ý vắng không nhiều hơn. Không đạt thì thân bài vẫn do B9 viết.
- **Không động tới sáu cổng** của QĐ-86 và QĐ-88. Đây là đề để sửa lỗi, kết quả không dùng để kết luận chọn mô hình.
- **Dựng thử thêm hai bộ đề cũ** (48 bài của `k3mp` và `k3mp_b`, lấy thẳng lời ghi chưa viết lại, chỉ để xem cách chia đoạn): thấy và sửa một lỗi nặng, M12-0071 ghi "Phó Thủ tướng Vũ Đức Đam có ý kiến" trong khi người chỉ đạo là Thủ tướng; ngoài ra là đề nghị của bộ bị kể như ý kiến chỉ đạo (M12-0013, 0060), mất câu dẫn (M12-0067), "(i), (ii)" không thành mục con (M12-0118). Công điện nay luôn mở bằng "… điện:", đúng như cả 24 công điện thật trong bộ đề.
- **B9 soạn trọn bài từ yêu cầu đã viết lại** (lượt 3, 28/12 23:55, phần mềm `9a75819`, 30 đề `k3mp_c`): rơi 8/145 hạn và số liệu (QĐ-88: 9), vắng 34/471 ý (29), còn nhãn của người giao ở 3 bài (18), lời dặn 1 bài (6), chữ viết tắt lạ 1 bài (8), lời nói thường 7 bài (15); 91 giây mỗi bài. Giọng văn sạch hơn hẳn nhưng đủ ý thì không hơn: B9 vẫn bỏ hoặc đổi việc khi soạn lại (M12-0021 vẫn đảo việc của tỉnh sang Bộ).
- **Dựng thân bài từ cùng nhật ký ấy, tính lại không cần mô hình:** rơi 1/145, vắng 26/471. Đo trên các câu mô hình đã viết ở lượt 3; lượt 4 trên máy là số thật.
- **Đọc cả 30 bài dựng, sửa thêm:** câu viết lại tự thêm người làm (M12-0148: "lãnh đạo tỉnh dự lễ khởi công", đề không nói ai) nay bị trả lại; lời giải chữ tắt và cách trình bày bảng lọt vào bài (M12-0128); câu dẫn người cho ý kiến lặp hai lần (M12-0059); phần căn cứ của quyết định lặp số hiệu, thiếu chữ "Căn cứ", lặp quốc hiệu (M12-0096).
- 283 phép kiểm đạt.

### QĐ-90 · Kết quả so (29/12/2026, 01:45): dùng cách dựng thân bài
Hai lượt chạy thật trên máy của Lâm, 30 đề `k3mp_c`, 29 đề dựng được đem so (quyết định để mô hình soạn). Người đọc là AI (mô phỏng, không phải người), hai người đọc độc lập, tên và thứ tự đảo riêng. Bài đem so là bài chạy ra, chưa sửa gì. Tệp: `ket_qua/qd90/`.

| Mốc ghi trước | B9 soạn trọn | Dựng | |
|---|---|---|---|
| 1. Mỗi người đọc chọn bài dựng từ 60% | | người 1: 27/29, người 2: 27/29 | đạt |
| 2. Bài có lỗi nặng, dựng không nhiều hơn ở cả hai | 18; 17 | 11; 10 | đạt |
| 3a. Hạn, số liệu rơi | 8/145 | 1/145 | đạt |
| 3b. Ý vắng | 34/471 | 26/471 | đạt |

- Thời gian: 105 giây mỗi bài, B9 soạn trọn 91 giây. Bước viết lại chạy cả hai cách; cách dựng vẫn cho B9 soạn đủ rồi chỉ lấy khung, nên còn chỗ để nhanh hơn.
- **Vẫn chưa đủ để cán bộ dùng thẳng:** mỗi người đọc còn thấy khoảng một phần ba số bài có lỗi nặng, trong khi cổng 6 đòi không quá 10/30. Phần lớn lỗi còn lại nằm ở **bước viết lại**, và B9 soạn trọn cũng mắc y như vậy: "ND vượt TQ" thành "người dân vượt thẩm quyền", "QH đã giao" thành quy hoạch, "vào mùng 5" thành "trước ngày mùng 5", "trong thẩm quyền" thành "thuộc thẩm quyền", "chốt … trong ngày 09/01" thành ngày họp, "mức tiền ăn" thành "chi phí ăn trưa".
- **Một lỗi nặng do phần mềm dựng gây ra** (M12-0122): "Ủy ban nhân dân tỉnh Trần Tiến Dũng", lấy nhầm tên Chủ tịch làm tên tỉnh. Nay chỉ nhận tên trong danh sách tỉnh, thành phố.
- **Đã sửa sau khi đọc:** các lỗi trên (trừ hai lỗi cuối của danh sách); khối ký "cấp phó ký thay Bộ trưởng, Chủ nhiệm" từng ra tên Phó Thủ tướng (M12-0150), "Phó Cục trưởng" ra "Phó Giám đốc" (M12-0128); nơi nhận bỏ bộ, tỉnh, Ngân hàng Nhà nước mà yêu cầu không nhắc và dòng còn chỗ trống; hạn ghi riêng cho "việc thứ hai" gắn vào đúng việc. 289 phép kiểm đạt. Các sửa này mới tính lại, chưa chạy với mô hình thật.
- **Ý nghĩa với việc huấn luyện:** chỗ mô hình quyết định chất lượng nay là bước đổi ghi chú thành câu hành chính. Vòng huấn luyện sau nên dạy và đo riêng bước này.

### QĐ-90 · Bộ thứ hai `k3mp_b` với mô hình thật (29/12/2026, 02:15)
- 30 đề, phần mềm `838e565`, máy của Lâm: rơi 6/154 hạn và số liệu (B9 soạn trọn ở QĐ-86: 18), còn nhãn của người giao ở 3 bài (15), chữ viết tắt lạ 3 bài (21), lời dặn 0 (4), lời nói thường 0 (6); 108 giây mỗi bài. Đây là đề để sửa lỗi, không phải lượt xác nhận.
- **Ý vắng 27/444, nhiều hơn 19 của QĐ-86.** Tìm ra lý do: 15 trong 27 là các mục của Phụ lục ở M12-0107; phụ lục có đủ trong bài nhưng thước chỉ đọc phần trước "Nơi nhận". Trừ phần ấy còn 12. **Không đổi thước**, chỉ ghi rõ để khỏi hiểu nhầm.
- **Lỗi nặng do phần mềm, đã sửa:** luật tìm lời dặn "cc cho …" khớp nhầm vào "PC**CC cho** học sinh" và cắt mất nội dung thật. Soát lại mọi chỗ bị cắt trên 90 đề: nay chỉ còn lời dặn thật.
- **Câu viết lại bị đổi nghĩa, nay phần mềm trả về:** "phải làm" thành "đã làm", "gửi Bộ A" thành "trình Bộ A", mất tên cơ quan đứng đầu việc, "trong thẩm quyền" thành "thuộc thẩm quyền", tự thêm "lãnh đạo tỉnh". Đồng thời bớt 11 câu trước đây bị trả về nhầm.
- **Quyết định vẫn là loại yếu nhất** vì mô hình soạn trọn bài. Sửa bằng luật chung: căn cứ còn "số …" thì điền số đề đã kê hoặc bỏ; thêm báo cáo, tờ trình đề có nhắc mà bài bỏ quên; thêm phần thi hành khi thiếu; bỏ danh sách thi hành lặp; bỏ tên người máy tự nhớ ra ở nơi nhận (M12-0102 ghi tên sáu người không liên quan); "SỞ TRƯỞNG" thành "GIÁM ĐỐC SỞ". Các sửa này mới tính lại, chưa chạy với mô hình thật.
- 294 phép kiểm đạt.

- **Đọc 18 bài đầu của lượt chạy lại `k3mp_c`** (phần mềm `df3f570`): phần lớn bài đã đọc được như công văn thật. Còn thấy và đã sửa: thêm vai "chủ trì" hoặc thêm việc "phối hợp với Bộ …" đề không giao (M12-0121, 0122), mất lời khen và thêm chữ "tương đối" (M12-0064), "bằng được" bị nhẹ đi, "thực hiện việc" thừa; nơi nhận ghi các Vụ hai lần, tên người ký còn để trống, bộ đã có ở Kính gửi; chữ hoa "CỤ TRƯỞNG"; thiếu dấu "./." cuối bài. 297 phép kiểm đạt.

## QĐ-91 (29/12/2026, 02:50): mô hình tự soát lại nghĩa câu đã viết. Mốc ghi trước khi đo
- **Vì sao:** lỗi nặng còn lại phần lớn là câu viết lại trôi chảy nhưng đổi nghĩa. Luật chữ chỉ bắt được kiểu đổi nghĩa đã gặp.
- **Thử gì:** đưa cặp câu gốc và câu viết lại cho chính mô hình gốc 14B hỏi nghĩa có đổi không (`viet_lai.soat_nghia`), hỏi năm cặp một lần và hỏi từng cặp. Đo trên 90 cặp đã gắn nhãn (`ket_qua/qd90/cap_nghia.jsonl`: 18 sai, 72 đúng; AI gắn nhãn, không phải người).
- **Mốc dùng:** (a) được quyền **trả câu về** khi bắt ít nhất 9/18 câu sai và báo nhầm không quá 3/72 câu đúng; (b) chỉ được **hiện cờ** cho người soạn khi bắt ít nhất 9/18 và báo nhầm không quá 11/72; (c) không đạt thì không dùng, chỉ giữ nhật ký.
- **Điều phải nhớ khi đọc kết quả:** 90 cặp lấy từ các bộ đề đã dùng để sửa lỗi và người viết câu hỏi đã thấy chúng, nên con số sẽ đẹp hơn thực tế. Nếu đạt, phải thấy nó bắt được lỗi mới ở lượt viết lại sau thì mới bật.

### QĐ-91 · Kết quả (29/12/2026, 03:18): không đạt, không dùng
| Cách hỏi | Bắt câu sai | Báo nhầm câu đúng | Mốc trả câu | Mốc hiện cờ |
|---|---|---|---|---|
| Năm cặp một lần | 3/18 | 8/72 | cần ≥ 9/18 và ≤ 3/72 | cần ≥ 9/18 và ≤ 11/72 |
| Từng cặp | 1/18 | 3/72 | như trên | như trên |

- **Mô hình 14B không tự thấy lỗi nghĩa của chính nó.** Theo mốc đã ghi trước, phép soát này không được dùng để trả câu, cũng không được hiện cờ. Mã đo chuyển sang `scripts/qd91_soat_nghia.py` để ai cũng chạy lại được; bỏ khỏi sản phẩm. Kết quả từng cặp: `ket_qua/qd91/soat_90_cap.jsonl`.
- **Đã thử thêm một cách bằng phần mềm:** báo khi từ ghép hành chính của ý gốc biến mất (5.922 từ ghép rút từ kho văn bản thật). Trên cùng 90 cặp: bắt 0/18, báo nhầm 9/72. Bỏ.
- **Cách có ích:** một danh sách ngắn các việc phải giữ ("kiểm tra", "hỗ trợ", "thông quan" …). Trên 492 cặp của các lượt chạy đêm chỉ báo 2 cặp, cả 2 mất việc thật. Nhận.
- **Kết luận cho bước sau:** lỗi nghĩa còn lại thuộc năng lực của mô hình ở bước đọc ghi chú và viết thành câu. Muốn giảm hẳn phải dạy đúng việc ấy, không thêm luật chữ.

### QĐ-90 · Chạy lại `k3mp_c` với mô hình thật (phần mềm `df3f570`, xong 03:12)
- 30 đề: rơi 1/145 hạn và số liệu; ý vắng 26/471; còn lời nói thường 2 bài, nhãn 2 bài; 87 giây mỗi bài (bản trước 105).
- Đọc cả 30 bài: công văn, thông báo, công điện phần lớn dùng được sau khi sửa nhẹ. Lỗi mới sửa: dòng thẩm quyền ban hành của quyết định viết sai chữ (M12-0096 ghi "STNMT TỈCH THÁI NGUYÊN"), "báo cáo tiến độ cho người dân", "làm cơ quan chủ quản" thành "xác định cơ quan chủ quản", bốn kiểu trả câu về nhầm. 299 phép kiểm đạt.

### QĐ-90 · Phần căn cứ của quyết định dựng theo danh sách người giao (29/12/2026, 04:30)
- Khi người giao đã kê từ ba căn cứ trở lên, phần căn cứ gồm **đúng các văn bản ấy**: đúng loại, số, ngày; xếp luật, nghị quyết, nghị định, thông tư, quyết định; tên văn bản lấy từ chỉ mục công khai khi số và ngày khớp. Văn bản mô hình tự nhớ thêm thì bỏ và ghi lại cho người soạn biết.
- Tính lại trên 12 quyết định của hai bộ đề đã dùng: bỏ được các căn cứ tự thêm (kể cả hai luật có thật nhưng không được giao và một câu "Phó Thủ tướng … có ý kiến như sau" lạc vào phần căn cứ), thêm lại các nghị định đề có kê mà bài bỏ sót. Không làm rơi thêm hạn hay số liệu nào. Chưa chạy với mô hình thật.
- 302 phép kiểm đạt.

## QĐ-92 (29/12/2026, 04:35, viết TRƯỚC khi đo): lượt xác nhận thứ ba, trên bộ đề chưa ai đọc
- **Bộ đề:** 30 lời giao việc viết từ 30 văn bản m12 chưa từng dùng (15 công văn, 12 thông báo, 3 công điện; rút ngẫu nhiên theo loại, hạt giống 20261231, từ 63 văn bản còn lại). Người viết là một AI khác, không được mở kho này và không biết phần mềm sửa gì; 14 kiểu ghi, 401 đến 2.423 ký tự. Người sửa phần mềm **không đọc** trước khi đo, chỉ kiểm máy số đề, tên trường, độ dài và thông tin cá nhân. SHA-256: `54d5b63553731389018862b73bc5467d45fee580d3c54483e3ecf0544d04bb36`. Tệp chỉ lên kho sau khi đo.
- **Không có quyết định nào** trong bộ này vì 63 văn bản còn lại không có. Kết quả không nói gì về loại quyết định; loại ấy chưa được xác nhận.
- **Đo cái gì:** cả hệ thống, gồm đọc lời giao việc, viết lại thành câu, dựng thân bài bằng phần mềm (QĐ-90) và mô hình viết khung. B9 dùng gốc 14B, v1.1 dùng gốc 8B, cùng một phần mềm đã đóng băng.
- **Sáu cổng: giữ nguyên chữ của QĐ-86.** Đạt cả sáu: B9 thay v1.1. Đạt 1 đến 5, hỏng 6: B9 thay v1.1 trong ứng dụng thử nhưng chưa coi là dùng được cho cán bộ. Hỏng bất kỳ cổng nào từ 1 đến 5: giữ v1.1.
- **Nói trước một chỗ yếu của cổng 1:** cổng này so tương đối ("không quá một nửa của v1.1"). Nay phần mềm dựng thân bài cho cả hai nên cả hai có thể cùng rơi rất ít, khi ấy một hai chỗ lệch cũng làm hỏng cổng. **Vẫn không nới:** hỏng thì ghi là hỏng và giữ v1.1; số tuyệt đối của cả hai được ghi kèm để anh Lâm tự quyết.
- **Đọc mù:** hai AI độc lập, tên X/Y và thứ tự đảo riêng cho từng người, theo `ket_qua/qd90/doc_mu/huong_dan.md`; ghi rõ là AI, không phải người. Nghiệm thu cuối cùng là anh Lâm.
- **Điều kiện được chạy:** đọc xong hai lượt chạy thật trên `k3mp_b` và `k3mp_c` với phần mềm mới mà không còn lỗi nặng do phần mềm. Lệnh: `scripts/do_qd92_mac.sh`; tự lấy phần mềm mới nhất rồi đóng băng.


## QĐ-93 (29/12/2026, 05:20): thân bài quyết định cũng do phần mềm dựng, không để mô hình viết lại
- **Vì sao:** đọc 7 quyết định của lượt chạy thật trên hai bộ đề đã dùng (`k3mp_b`, `k3mp_c`): công văn, thông báo, công điện đã tốt lên nhờ QĐ-90, còn quyết định thì mô hình vẫn thêm điều khoản không ai giao (tự giải thể, đánh giá tính đúng đắn của hồ sơ), gộp việc của sở vào công ty, dẫn "khoản 3 Điều 15" không có trong đề.
- **Cách làm** (`tro_ly/dung_quyet_dinh.py`): Điều 1 lấy việc chính từ trích yếu, các nội dung cụ thể thành khoản; quyết định lập hội đồng thì khoản là từng thành viên, khách mời để riêng; tiếp theo là nhiệm vụ của hội đồng hoặc "Tổ chức thực hiện" theo từng cơ quan; điều cuối là hiệu lực và thi hành. Văn bản đề nghị của công ty, địa phương chuyển lên phần căn cứ ("Xét đề nghị của …"). Đề có phụ lục thì Điều 1 dẫn sang phụ lục, không chép lại. **Không dựng** quyết định giải quyết khiếu nại, tố cáo, xử phạt, kỷ luật, và không dựng khi đề không nói hiệu lực từ ngày nào.
- **Chữ viết tắt:** thêm bảng khoảng 150 mục hay gặp ở cơ quan (SXKD, GTGT, CCHC, HSMT, QSDĐ …); chữ nhiều nghĩa (KT, QL, CS, ĐK, TS …) chỉ viết đủ khi chữ đứng cạnh nói rõ nghĩa. Trên 90 đề đã dùng, số đề còn chữ chưa rõ nghĩa: 4.
- **Tiêu chuẩn nhận phần dựng quyết định (viết trước khi cho đọc mù; người sửa đã tự đọc các bản này nên lời đọc của mình không tính):** cả 7 quyết định của hai bộ đề đã dùng, cùng một bản nháp của mô hình, hai cách ra bài (bản cũ `78c3cb0` và bản dựng). Hai AI đọc độc lập, không biết bản nào là bản nào, thứ tự đảo riêng. Nhận khi đủ cả ba: (a) tổng lỗi nặng của bản dựng không quá một nửa bản cũ, tính theo từng người đọc; (b) bản dựng được chọn hoặc ngang ở ít nhất 6/7 bài với cả hai người đọc; (c) không bài nào bản dựng có lỗi nặng mà cả hai người đọc cùng nêu và bản cũ không có. Không đạt thì tắt phần dựng này, giữ các sửa khác.
- **Giới hạn:** đây là bộ đề đã dùng để sửa, kết quả không thay cho lượt xác nhận. Bộ xác nhận QĐ-92 không có quyết định nào.
- 309 phép kiểm đạt.

### QĐ-93 · Kết quả đọc mù (29/12/2026, 05:05): đạt cả ba điều, nhận phần dựng quyết định
| | Chọn bản dựng | Lỗi nặng bản dựng | Lỗi nặng bản cũ |
|---|---|---|---|
| Người đọc 1 (AI) | 7/7 | 1 | 12 |
| Người đọc 2 (AI) | 7/7 | 1 | 14 |

- Lỗi nặng duy nhất của bản dựng (M12-0107, "thủ trưởng cơ quan chuyên môn **thuộc Sở**", đề không nói thuộc đâu) có ở cả hai bản: mô hình thêm ở bước viết lại câu. Đã sửa bằng luật: đề không nói thì không được thêm.
- Hai người đọc còn chỉ ra lỗi chung của cả hai bản, đều do phần mềm chưa đọc hết câu dặn. Đã sửa: số tờ trình, "(lần 01)", nơi lưu theo phòng soạn, "TM. ỦY BAN NHÂN DÂN", nơi nhận "UBND tỉnh (để b/c)"; nghị định sửa đổi ghi nhầm văn bản được sửa.
- Đây là AI đọc, mô phỏng, không phải người; bảy đề này đã dùng để sửa phần mềm. Kết quả chỉ nói bản dựng tốt hơn bản cũ, chưa nói quyết định đã dùng được ngay.
- Kết quả từng cặp và khóa: `ket_qua/qd93/doc_mu/`. 312 phép kiểm đạt.

### QĐ-93 · Đọc lượt chạy thật `k3mp_c` lần 3 (phần mềm `78c3cb0`, xong 05:31, trước khi có QĐ-93)
- 30 đề: rơi 1/145; ý vắng 29/471; 94 giây mỗi bài. So từng câu viết lại với lượt trước: 22 câu khác, đọc cả 22. Hai câu sai nghĩa mà phần soát để lọt: "Làm sau > xử lý trong thẩm quyền" thành "các việc **vượt** thẩm quyền"; "thiếu thì báo Bộ Tài chính" (thiếu xe) thành "thiếu **kinh phí**". Đã thêm vào phần soát; trên toàn bộ câu viết lại đã ghi được chỉ báo đúng hai câu này.
- Sửa chỗ còn giọng ghi chú ở dòng giữ nguyên gốc: "Chung – khen …", "Khen: …", "bớt được", "Nguồn tin …. Sự việc là …", việc trước cuộc họp nằm nhầm trong phần kết luận (nay vào phần mở đầu), mũi tên. 314 phép kiểm đạt.

### QĐ-93 · Hai lượt chạy thật với phần mềm mới (29/12/2026, xong 07:00): đủ điều kiện chạy QĐ-92
| Bộ đề đã dùng | Phần mềm | Rơi hạn, số liệu | Ý vắng | Giây mỗi bài |
|---|---|---|---|---|
| `k3mp_b` | `01f5d87` | 4/154 | 19/444 | 85 |
| `k3mp_c` | `c15447d` | 0/145 | 28/471 | 87 |

- Ở `k3mp_b`, 15 ý vắng và phần lớn chỗ rơi là các mục phụ lục của M12-0107: phụ lục có đủ, nhưng thước chỉ đọc trước "Nơi nhận". Không sửa thước.
- Đọc từng câu viết lại khác lượt trước (27 câu), đọc cả 7 quyết định, các bài có cờ và các bài nhiều chữ viết tắt. M12-0126 (bài khó nhất, gần như toàn chữ tắt) từ chỗ 6 dòng bị trả về nay không còn dòng nào.
- Lỗi do phần mềm hoặc mô hình tìm thấy và đã sửa sau hai lượt này (mã sau `c15447d`, đã thử lại trên bản ghi, **chưa** chạy lại với mô hình): lời tả một căn cứ trái với đề (M12-0099), "chủ trì" thêm giữa câu (M12-0126), nhãn "KN2,", "Làm sau >", tên người ký lấy từ dòng phụ trách.
- Lỗi còn lại, không sửa bằng luật được: mô hình hiểu sai dòng ghi chú quá cụt ("Công của bộ, ngành …, dân ủng hộ" thành "công tác … đã có sự ủng hộ"); mất chữ "liên tiếp" ở M12-0075.
- **Kết luận:** không còn lỗi nặng do phần mềm trên hai bộ đề đã dùng. Từ đây đóng băng phần mềm cho QĐ-92; sáu cổng giữ nguyên. 317 phép kiểm đạt.

### QĐ-92 · Kết quả lượt xác nhận (29/12/2026, 13:45): B9 KHÔNG đạt, giữ v1.1
- Chạy 10:54 đến 13:02 trên phần mềm đóng băng `3605e4a`, đủ 30 + 30 bài, SHA bộ đề khớp. Tệp: `ket_qua/qd92/`, đề: `k3mp_d/de.jsonl`. Hai người đọc là AI (mô phỏng, không phải người), độc lập, trùng nhau 29/30 cặp.

| Cổng | v1.1 | B9 | |
|---|---|---|---|
| 1. Hạn, số liệu rơi, B9 không quá nửa v1.1 | 15/98 | 11/98 | **không đạt** |
| 2. Ý vắng, B9 không hơn v1.1 | 25/484 | 18/484 | đạt |
| 3. Bài phải để trống hoặc còn cờ ngoài đề, B9 không hơn v1.1 quá 3 | 16 đến 19 | 2 | đạt |
| 4a. Đọc mù, B9 thắng từ 60% ở cả hai người | | 20/30 và 21/30 | đạt |
| 4b. Không ngày, hạn, số hiệu nào đặt sai chỗ, cả hai bản | **3 bài** | **3 bài** | **không đạt** |
| 5. Lọt câu dặn; còn chữ viết tắt (mỗi loại không quá 1/30 của B9) | 24; 9 | **25; 11** | **không đạt** |
| 6. Bài có lỗi nặng của B9 không quá 10/30 ở mỗi người đọc | 22; 21 | **20; 18** | **không đạt** |

- **Nguyên nhân chính là phần mềm đọc đề, không phải mô hình soạn.** Hai mô hình lọt câu dặn ở gần như cùng những bài (24 bài chung). Các kiểu hỏng:
  - *Nuốt nội dung:* đề viết liền một đoạn, câu đầu là lời dặn, thì cả đoạn bị coi là lời dặn. M12-0044, 0053, 0057: phần giao việc biến mất, mô hình bịa nội dung thay vào. Đây là lỗi nặng nhất.
  - *Chép lời dặn vào bài:* "Em ghi giúp anh…", "Chào em", "PHIẾU GIAO VIỆC", "Thông báo KL họp … Dự: …" thành mục 1; "Trình Bộ trưởng … ký em nhé" thành mục 5.
  - *Không đọc được bảng* "Chủ trì | Cùng làm | Việc" (M12-0028, 0056, 0145) và các dấu "1/", "++", ">>", "-->".
  - *Không nhận người ký ở cả 30 đề* ("Đ/c Hiệp ký", "a Sỹ Hiệp ký"): khối ký để trống tên dù đề có.
  - *Mở sai chữ viết tắt:* BCT (Bộ Chính trị) thành Bộ Công Thương, TTCP (Thanh tra Chính phủ) thành "thủ tướng chính phủ", TANDTC thành "Tòa Án Nhân Dân Toàn Cầu", BTL Cảnh vệ thành "Bộ Tổng Tham mưu Cảnh vệ".
- **Thước máy lại báo sạch sai:** máy đếm 1 bài lọt câu dặn, người đọc đếm 25. Đúng lỗi đã ghi ở QĐ-88: thước dùng chung bảng mẫu với phần mềm nên mù ở cùng chỗ. Từ nay cổng 5 chỉ tính theo người đọc.
- **Đánh giá của tôi ở QĐ-93 ("không còn lỗi nặng do phần mềm") chỉ đúng cho hai bộ đề đã dùng để sửa.** Đây là lần thứ ba (QĐ-86, 88, 92) một kiểu ghi mới làm phần đọc đề bằng mẫu câu hỏng. Bài học QĐ-88 đã viết ra mà tôi vẫn làm tiếp theo hướng thêm mẫu. Dừng hướng đó.
- Bộ `k3mp_d` từ đây là đề để sửa lỗi. Còn 33 văn bản m12 chưa dùng cho lượt xác nhận sau.

## QĐ-94 (29/12/2026, 13:40, viết TRƯỚC khi đo): đọc lời giao việc bằng mô hình, không bằng mẫu câu
- **Vì sao:** QĐ-86, 88, 92 hỏng cùng một chỗ. Mẫu câu viết theo bộ đề trước thì bộ sau có kiểu ghi khác là hỏng. Hiểu một câu là lời dặn hay là việc giao cần đọc nghĩa, việc mô hình làm được, còn mẫu câu thì không.
- **Cách làm** (`tro_ly/doc_de.py`): phần mềm cắt đề thành mẩu đánh số (dòng, câu, khoản "(1) (2)", hàng của bảng ghép với tên cột). Mô hình gốc trên máy, tắt phần huấn luyện, làm hai việc nhỏ: xếp mỗi mẩu vào một trong sáu loại (lời dặn, nơi gửi, thông tin họp, bối cảnh, việc giao, tiêu đề) và chép đúng chữ vài thông tin (gửi ai, ai ký, ai cho ý kiến, họp ngày nào, ai dự). Phần mềm soát: thông tin chép ra phải có thật trong đề; mẩu không chắc thì giữ làm nội dung; số hiệu văn bản không được rơi; phần việc giao không được rỗng. Rồi lắp thành bản ghi theo khuôn quen thuộc cho các bước sau. Mô hình không viết chữ nào vào bản ghi. Hỏng ở đâu thì quay về cách đọc cũ và báo.
- **Phạm vi:** công văn, thông báo, công điện. Quyết định vẫn đọc cách cũ.
- **Đo trên** `k3mp_d` (30 đề, bộ vừa làm hỏng cách cũ) và `k3mp_c` (29 đề không phải quyết định). Nhãn chuẩn do một AI khác gán, không biết mô hình trả lời gì; ghi rõ là AI. Cả hai bộ đã được người sửa đọc nên đây là phép thử để nhận cách làm, **không phải lượt xác nhận**.
- **Tiêu chuẩn nhận (tính trên từng bộ, sau bước soát của phần mềm):**
  1. mẩu có nội dung (B, V, H) bị coi là lời dặn hoặc nơi gửi: không quá 1%;
  2. mẩu lời dặn (D) lọt vào nội dung: không quá 5% số mẩu D, và không quá 3 đề mỗi bộ;
  3. đề không còn việc giao nào: 0;
  4. số hiệu văn bản có trong mẩu nội dung mà bản ghi không còn: 0;
  5. người ký: đúng tên ở ít nhất 95% số đề có ghi tên; nơi gửi (công văn, công điện): đủ và không thừa ở ít nhất 90% số đề.
  Đạt cả năm ở cả hai bộ thì dùng thay cách cũ. Hỏng 5 thôi thì vẫn dùng nhưng để trống chỗ không chắc.
- **Bổ sung lúc 14:20, vẫn TRƯỚC khi đo, chưa có câu trả lời nào của mô hình:**
  - Thử nửa phần mềm bằng chính nhãn chuẩn thì bước soát tự nó đã làm lọt 8/109 lời dặn, vì lại dựa vào mẫu câu. Sửa: hỏi mô hình thêm một lần theo cách khác ("người nhận có cần đọc câu này không"). Hai lần khớp nhau thì theo; không khớp, hoặc câu lẫn cả lời dặn lẫn nội dung, thì hỏi lần ba để mô hình chép đúng từng chữ phần nội dung. Phần chép không có thật trong câu thì không nhận.
  - Nhãn chuẩn (`ket_qua/qd94/chuan.jsonl`, AI gán, không phải người): 860 mẩu của 59 đề, trong đó 23 mẩu lẫn (L). Mẩu L tính là mẩu có nội dung. Mẩu L hoặc H không vào nội dung chỉ tính là mất khi số, ngày, tên riêng của nó không còn trong bản ghi hay trích yếu. Mẩu bị cắt còn dưới 60% chữ cũng tính là mất.
  - Đo cả mô hình gốc 14B và 8B, vì bản đang dùng (v1.1) chạy trên gốc 8B. Mỗi mô hình phải tự đạt; mô hình nào không đạt thì trên mô hình đó giữ cách cũ.
  - Với nhãn chuẩn, nửa phần mềm hiện đạt cả năm tiêu chuẩn ở cả hai bộ (0 mất, 0 lọt). Đây là mức trần, không phải kết quả.
- **Lượt 1 (13:59, phần mềm 649e7b0), gốc 14B, bộ d: KHÔNG ĐẠT.** Mất nội dung 5/335 (1,5%); lọt lời dặn 12/60 (20%) ở 10 đề; đề mất hết việc giao 0; số hiệu rơi 0; người ký đúng 17/22; nơi gửi đúng 9/18. Trung bình khoảng 35 giây một đề.
  - Chỗ hỏng: (1) hỏi nơi gửi và người ký trên cả bản ghi thì máy lấy nhầm cơ quan nhắc tới trong nội dung; (2) câu giao soạn dài ("Đề nghị Vụ X dự thảo công văn gửi … PCN ký thay") bị coi là nội dung; (3) bước soát của phần mềm bắt nhầm "Giao thông" là giao việc, "ký duyệt" là dặn người ký, "hộ nghèo" là lời nhờ.
  - Sửa cho lượt 2: hỏi nơi gửi, người ký chỉ trên các câu dặn; "gửi 2 Bộ" thì hỏi lại là bộ nào; thêm ví dụ câu giao soạn vào câu hỏi; thu hẹp dấu hiệu lời dặn; tiêu đề đứng trên một nhóm việc thì không bao giờ bị bỏ; câu giao soạn thông báo có ngày họp là thông tin họp. Tiêu chuẩn giữ nguyên. Cách so nơi gửi trong thước chấm bỏ qua chữ "các", "2 Bộ:", "Bộ" đứng trước tên bộ (sửa cách so tên, không đổi ngưỡng).
- **Lượt 2 (14:55, phần mềm 7838bd5), gốc 14B: KHÔNG ĐẠT.** Bộ d: mất nội dung 5/335 (1,5%), lọt lời dặn 1/60, người ký 18/22, nơi gửi 11/18. Bộ c: mất nội dung 8/322 (2,5%), lọt lời dặn 1/49, người ký 14/14, nơi gửi 14/19. Số hiệu rơi 0, đề mất việc giao 0 ở cả hai bộ. Khoảng 34 giây một đề.
  - Xem câu trả lời thô thì mô hình phần lớn **trả lời đúng**, phần mềm soát sai: mô hình viết "Bộ Tài nguyên và Môi trường" cho "Bộ TNMT", hay chia "Bộ trưởng Công an, Y tế" thành hai nơi, thì phép so từng chữ bỏ đi. Sửa: mở chữ tắt cả hai bên rồi so từng tiếng; tên không có trong đề vẫn không nhận.
  - Người ký lấy theo chữ đứng ngay trước "ký" trong câu dặn, mô hình chỉ dùng khi câu không rõ. Câu cả hai lần đều bị coi là lời dặn nhưng không có dấu hiệu lời dặn thì hỏi lần ba.
  - Thước chấm: tiêu chuẩn 1 đếm mẩu "bị coi là lời dặn hoặc nơi gửi"; thước cũ đếm cả mẩu được giữ nguyên chữ làm tiêu đề nhóm, chặt hơn chữ đã ghi. Sửa cho đúng chữ đã ghi. Tên nơi gửi so sau khi mở chữ tắt. Ngưỡng không đổi.
  - Gốc 8B (15 đề đầu bộ d): mất 2,9%, lọt 9,5%, nơi gửi 6/15. Kém 14B rõ.
- **Lượt 3 (15:47 và 16:07, phần mềm 44e39e2), gốc 14B: ĐẠT CẢ NĂM ở cả hai bộ.**
  - Bộ d (30 đề): mất nội dung 0/335; lọt lời dặn 1/60, ở 1 đề; đề mất việc giao 0; số hiệu rơi 0; người ký 22/22; nơi gửi 17/18.
  - Bộ c (29 đề): mất nội dung 0/322; lọt lời dặn 2/49, ở 2 đề; đề mất việc giao 0; số hiệu rơi 0; người ký 14/14; nơi gửi 19/19.
  - Khoảng 34 giây một đề. **Bật cho gốc 14B** (`doc_de.BAT`). Gốc 8B giữ cách cũ.
  - Giới hạn của kết quả này: phần mềm đã sửa ba lần trên chính hai bộ d và c, nhãn chuẩn do AI gán. Nó chỉ nói cách đọc mới đã đủ để đo tiếp, chưa nói nó đúng trên đề lạ. Câu ấy do QĐ-95 trả lời, trên bộ đề chưa ai trong nhóm sửa phần mềm đọc.
  - Trong lúc chờ, dựng thử cả 59 bài từ câu trả lời thật (không cần mô hình, câu chưa viết lại) rồi đọc. Phần đọc đề đúng, nhưng **bước ghép bài có lỗi**, đã sửa: tiêu đề nhóm bị rơi hoặc gộp nhầm bối cảnh với việc giao; nhãn trong ngoặc vuông ("[Tỉnh – a]") mất cơ quan phải làm; tên tỉnh cuối danh sách bị lấy làm người ký; "Đồng kính gửi … để báo cáo", "UBND TP", "Bộ trưởng YT, QP, CA" ghi chưa đủ; dòng Dự lặp hai lần hoặc kể cả người chủ trì. Mỗi lần sửa đều chấm lại bằng câu trả lời lượt 3: vẫn đạt cả năm ở hai bộ.
- **Đọc các lượt soạn thật cả bài với cách đọc mới (29/12/2026, 16:20 đến 20:20), gốc 14B, tôi (AI) đọc từng bài:**
  - Bộ d (30 đề), bộ c (30 đề): đọc hết, sửa lỗi phần mềm rồi dựng lại bằng câu trả lời đã ghi. Không bài nào mô hình đọc sai ý chính; lỗi còn lại nằm ở bước ghép và soát của phần mềm.
  - Bộ `k3mp_e` lượt 19 (24 đề, trong đó 14 đề chưa từng chạy với cách đọc mới; phần mềm `50ad2a2`): 24/24 bài ra đủ. **Vẫn còn lỗi nặng do phần mềm ở 8 bài**, đều đã sửa và có phép kiểm: sai người cho ý kiến (0012); "A và B báo cáo" thành việc giao (0109); mất vế về dữ liệu dân cư (0076); phần gửi lẫn chữ "báo ý kiến", danh sách (1)(2) bị cắt (0025); "Chủ tịch UBND các tỉnh" thành "Công Thương Ủy ban nhân dân" (0091); hạn 02/3/2026 rơi vì "Gửi BCA trước …" bị coi là nơi nhận, thiếu Bộ Tư pháp ở phần gửi (0060); mất lời chia buồn (0094); câu mở đầu chuyến kiểm tra ghi "Dự họp" và nói lại chuyến đi (0147, 0149).
  - Hai lỗi do mô hình viết lại mà phần soát để lọt, nay chặn: "Đã có góp ý của Bộ A" thành "đã tiếp thu góp ý" (0013); "Luật Căn cước" thành "Luật Căn cước công dân", là một luật khác (0138).
  - Vì vẫn còn lỗi nặng trên đề lạ, **chưa đóng băng**. Chạy thêm lượt 20 (phần mềm `36eac0d`): 10 đề còn lại của `k3mp_b` chưa từng chạy với cách đọc mới, 8 đề có lỗi nặng ở lượt 19. Đọc xong lượt này mới quyết.
  - 403 phép kiểm đạt; năm tiêu chuẩn QĐ-94 vẫn đạt trên d và c khi chấm lại bằng câu trả lời đã ghi.
  - **Lượt 20** (18 đề, phần mềm `36eac0d`, xong 21:03): đọc hết. Trong 10 đề chưa từng chạy với cách đọc mới có 4 bài lỗi nặng (0113 quyết định thành câu kể, 0036 việc giao nằm ở bối cảnh, 0134 các việc của báo cáo tuần dồn vào nhau, 0071 sai người trong câu dẫn); trong 8 đề chạy lại có 3 bài lỗi nặng (0109, 0076, 0091). Đã sửa, có phép kiểm.
  - **Lượt 21** (24 đề của bộ `k3mp` cũ, chưa từng chạy với cách đọc mới; phần mềm `5bc52c1`, 21:08 đến 22:05): đọc hết, **8/24 bài lỗi nặng**: điều công ty xin thành ý kiến Thủ tướng (0030); phần gửi dính "Công Thương Ủy ban" (0078); "Bộ Tài chính các cơ quan liên quan đảm bảo kinh phí" (0079); hạn Quý I đứng riêng thành một mục, việc của Bộ Tài chính thành việc của nơi khác, "trong tháng 02" thành "trước tháng 02" (0141); "BCT" hiểu là Bộ Công Thương trong câu nói về Bộ Chính trị, ba ý dồn một mục (0120); Thủ tướng nằm ở Kính gửi, danh sách nghị định vỡ (0026); sai người ký, điều báo cáo tại cuộc họp thành việc giao (0111); "việc ngoài thẩm quyền" thành "thuộc thẩm quyền của Bộ Tư pháp", thiếu câu dẫn (0061). Bốn bài lỗi vừa (0048, 0083, 0127, 0137). Đều đã sửa, có phép kiểm.
  - Tỉ lệ bài lỗi nặng trên đề mới qua ba lượt: 8/24 (lượt 19, có 10 đề cũ), 4/10, 8/24. **Không giảm rõ.** Sửa từng lỗi thấy được thì đề cũ hết lỗi, đề lạ vẫn còn khoảng một phần ba. Vì vậy chưa đóng băng, chưa dùng bộ QĐ-95.
  - Việc tiếp theo, ghi trước khi làm: (1) một AI khác, không biết phần mềm, viết 24 đề mới từ 24 văn bản khác (kho học m16, không có trong m12); đề này chỉ để tìm lỗi phần mềm, không để so mô hình, vì B9 đã học các văn bản ấy; (2) thêm bước soát cuối so từng ý của đề với bài đã dựng (ai làm, hạn, số hiệu, người ký, nơi gửi), lệch thì sửa về câu gốc hoặc báo người dùng, thay cho việc chỉ vá theo mẫu câu.
  - **Bước soát cuối (`tro_ly/soat_cuoi.py`, 22:30):** không hỏi mô hình (QĐ-91 đã thấy mô hình không tự bắt được lỗi nghĩa của mình), chỉ so nhãn đọc đề với bài đã dựng. Chạy trên bài thô các lượt trước: lượt 21 báo 9/24 bài, trúng 7/8 bài lỗi nặng (nhưng viết ra khi đã biết các lỗi ấy); lượt 19 báo 4 bài; lượt 20 không báo bài nào dù có 7 bài lỗi nặng. **Nó không thay được việc đọc.** Chỉ hiện lời nhắc cho người soạn, không tự sửa bài.
  - Nó chỉ ra ba bài của bộ d, c mà lần đọc trước tôi bỏ sót: điều tỉnh xin nằm trong ý kiến Thủ tướng (0004), thiếu câu dẫn (0009), chín kết luận dồn vào mục 1 (0148). Nguyên nhân chung: bước dựng thân bài **đoán lại** câu nào là việc giao bằng mẫu câu, trong khi bước đọc đề đã gắn nhãn đúng. Sửa: `dung_than.dung` nhận nhãn của bước đọc đề, mẫu câu chỉ dùng khi không dò ra nhãn.
  - Lượt 22 (đề mới, phần mềm `5816e8c`) bắt đầu 22:13, trước hai sửa đổi này.
- Lượt xác nhận sau (33 văn bản m12 còn lại) phải do một người viết khác với hai bộ trước, và cổng "lọt câu dặn" chỉ tính theo người đọc.

## QĐ-95 (29/12/2026, 15:50, viết TRƯỚC khi đo): lượt xác nhận thứ tư, đo cả hệ thống mới với bản đang dùng
- **Bộ đề:** 30 lời giao việc viết từ 30 văn bản m12 chưa từng dùng (22 công văn, 8 thông báo; không có công điện, quyết định vì kho không còn; hạt giống 20270104, từ 33 văn bản còn lại). Người viết là một AI khác, không mở kho này, không biết phần mềm sửa gì; 30 kiểu ghi khác nhau, 300 đến 4.105 ký tự. Hướng dẫn cho người viết: `ket_qua/qd95/huong_dan_viet_de.md`. Người sửa phần mềm **không đọc** trước khi đo, chỉ kiểm máy số đề, tên trường, độ dài, thông tin cá nhân. SHA-256: `67dae22f3c0b17ed9ca9717a768c3d34e2005076762b8b766aa59fcf4203167a`. Tệp chỉ lên kho sau khi đo.
- **Người viết đề báo trước:** 8 văn bản nguồn mất vài dòng do quét chữ, đề bỏ qua phần mất; hai số, ngày nghi in sai trong nguồn. Người đọc chấm theo đề, không theo văn bản nguồn.
- **So cái gì:** **X** = hệ thống mới: B9 (gốc 14B), mô hình đọc đề theo QĐ-94. **Y** = bản đang dùng: v1.1 (gốc 8B), đọc đề bằng mẫu câu như hiện nay. Các phần còn lại của phần mềm giống nhau, cùng một bản đóng băng. Đây là câu hỏi thật cần trả lời: có nên thay bản đang dùng bằng hệ thống mới không. Phép so này không tách riêng phần đóng góp của mô hình và của cách đọc.
- **Sáu cổng: ngưỡng như QĐ-86**, đọc "B9" là X, "v1.1" là Y, với hai chỗ khác, ghi trước khi đo:
  - Cổng 5 (lọt câu dặn, còn chữ viết tắt) chỉ tính theo hai người đọc, như đã chốt ở QĐ-92. Chặt hơn chữ cũ.
  - Cổng 4b (không ngày, hạn, số hiệu nào đặt sai chỗ) chỉ xét X, X phải bằng 0. Chữ cũ là "ở cả hai bản". **Đây là chỗ nhẹ hơn cho X**: Y nay chạy cách đọc cũ, lỗi của Y không nói gì về X nên không lấy để chặn X. Số của Y vẫn ghi kèm, và báo rõ nếu theo chữ cũ thì kết luận có khác không.
- **Kết luận theo cổng:** đạt cả sáu thì X thay bản đang dùng, chờ anh Lâm nghiệm thu. Đạt 1 đến 5, hỏng 6: X thay trong ứng dụng thử, chưa coi là dùng được cho cán bộ. Hỏng bất kỳ cổng nào từ 1 đến 5: giữ bản đang dùng.
- **Điều kiện được chạy:** (a) QĐ-94 đạt cả năm tiêu chuẩn trên `k3mp_d` và `k3mp_c` với gốc 14B; (b) đọc xong một lượt soạn thật cả bài trên hai bộ ấy mà không còn lỗi nặng do phần mềm. Sau đó đóng băng.
- **Đọc mù:** hai AI độc lập, tên X/Y và thứ tự đảo riêng cho từng người, theo `ket_qua/qd90/doc_mu/huong_dan.md`; ghi rõ là AI, không phải người.

## QĐ-96 (29/12/2026, 22:45, viết TRƯỚC khi đo): mô hình đọc cả bài rồi sắp lời giao việc vào các mục
- **Vì sao:** lượt 22 chạy trên 24 đề kiểu hoàn toàn khác (hỏi đáp, ghi âm chuyển chữ, nhắn từng dòng, ghi ngược từ dưới lên, bảng, danh mục tích, viết không dấu). Năm bài đọc đầu tiên đều có lỗi nặng, phần lớn là lời dặn người soạn lọt vào văn bản. QĐ-94 cắt đề thành mẩu rồi hỏi từng mẩu là lời dặn hay việc giao. Khi một câu vừa dặn vừa cho nội dung ("chỗ ngang giá mở ngoặc nói rõ hai thứ: …") hoặc người giao dặn sắp lại thứ tự thì xếp loại từng mẩu không đủ, và vá thêm mẫu câu chỉ khớp bộ đề vừa đọc.
- **Cách làm** (`tro_ly/sap_de.py`): mô hình gốc 14B đọc cả bài một lần, sắp thành chín mục (gửi, nơi nhận, người ký, người cho ý kiến, cuộc họp, bối cảnh, nhận xét, việc giao, lời dặn người soạn), giữ chữ của người giao. Phần mềm đối chiếu với đề: số, ngày, số hiệu không có trong đề thì lấy lại câu gốc; dòng có quá nhiều chữ lạ cũng vậy; mẩu nào của đề chưa thấy ở mục nào thì hỏi lại riêng mẩu ấy. Bỏ sót quá nhiều thì quay về cách QĐ-94.
- **Khác QĐ-94 ở chỗ phải canh:** mô hình nay được viết vào bản ghi, nên có thể bịa hoặc đổi người làm. Hai ví dụ trong câu hỏi là tự đặt, không lấy từ bộ đề nào.
- **Đo:**
  1. `k3mp_e` (24 đề F) là bộ để chỉnh, được sửa câu hỏi tối đa ba vòng. Kết quả trên bộ này không dùng để kết luận.
  2. Sau khi chốt câu hỏi: chạy lại `k3mp_d`, `k3mp_c` (59 đề), rồi một bộ mới 12 đề do AI khác viết, chưa ai trong khâu sửa đọc.
- **Tiêu chuẩn nhận, tính trên bản ghi:** một AI đọc độc lập, không biết bản ghi do cách nào làm ra, đếm đề có **lỗi nặng khi đọc** (mất một việc hay điều kiện; lời dặn lọt vào nội dung; việc giao sai cơ quan; sai nơi gửi hoặc người ký; số, hạn, việc không có trong đề).
  - bộ mới 12 đề: không quá 1 đề có lỗi nặng;
  - `k3mp_d`, `k3mp_c`: số hiệu rơi 0, đề mất hết việc giao 0, số đề có lỗi nặng không nhiều hơn cách QĐ-94;
  - số, ngày lạ còn lại sau đối chiếu: 0 ở mọi bộ.
  Đạt cả ba thì thay QĐ-94 trên gốc 14B. Không đạt thì giữ QĐ-94, và nói rõ là hệ thống chưa đọc được các kiểu ghi lạ.
- **Với QĐ-95:** nếu QĐ-96 được nhận trước khi đóng băng, X ở QĐ-95 đọc đề theo QĐ-96. Sáu cổng giữ nguyên.
- **Bộ đề mới cho QĐ-96** (22:55, trước khi đo): 24 đề G, một AI khác viết từ 24 văn bản kho học m16 chưa dùng lần nào, không mở kho này, không biết phần mềm. Người sửa phần mềm không đọc, chỉ kiểm máy. Chia hai nửa theo thứ tự đã xáo sẵn: G-01 đến G-12 là bộ quyết định (SHA-256 `7cc5f1a359c4da67204256e5bf9ff706b78b14902e138e0e173346f6193d8207`), G-13 đến G-24 để dành (SHA-256 `9a1dd281f14986e3e265c2c811e1f5d2a28988a470a86726f59951670ed16dc1`). Hầu hết nguồn bị che số, ngày, nên đề có dặn để trống. B9 đã học các văn bản nguồn, nên bộ này chỉ đo khâu đọc đề của mô hình gốc và tìm lỗi phần mềm, không dùng để so mô hình.
- **Lượt 22 (soạn cả bài trên 24 đề F, cách đọc QĐ-94):** đọc 9 bài đầu, **9/9 có lỗi nặng**, gần như đều do khâu đọc đề. Không đọc tiếp vì cách đọc đã đổi.
- **Ba vòng chỉnh câu hỏi trên bộ F (23:30 ngày 29/12 đến 00:45 ngày 30/12), lượt 23 đến 26.** Người sửa tự đọc bản ghi, không phải người đọc độc lập, nên chỉ để biết hướng:
  - Vòng đầu đã đúng khung ở cả 24 đề (lượt cũ: 0/9). Lỗi còn lại: tự điền người ký khi đề không nói; mở nhầm chữ viết tắt ("BN" thành tên một bộ, "TMĐT" thành "giá"); lời dặn đi liền sau việc giao; bỏ sót ý; không theo lời dặn thứ tự.
  - Phần mềm nhận thêm việc: người ký, bên báo cáo phải có trong đề; chữ viết tắt mất mà không có cụm nào ứng với nó thì lấy lại câu gốc; đối chiếu từng vế; lời chia buồn, khen, phê bình, đồng ý có trong đề thì phải có trong bản ghi.
  - Mô hình được hỏi thêm ba việc nhỏ, không việc nào cho viết lại: câu nghi là lời dặn thì chép phần nội dung, phần mềm chỉ nhận nếu bớt đi và chỗ bớt có dấu hiệu lời dặn; dặn thứ tự thì chỉ trả lời ý nào thuộc phần nào, ai làm, còn xếp là phần mềm; vài loại nội dung hay nằm trong lời dặn (tài liệu kèm, địa chỉ nhận bản mềm, vế chung cho nhiều mục).
  - Đã thử và bỏ: cho mô hình viết lại cả danh sách mục (lặp và mất việc); cho mô hình trả lời hoán vị (sai); hỏi mọi lời dặn xem có nội dung không (lọt nhiều hơn vớt).
  - Khoảng 40 giây một đề, tương đương cách cũ.
- **Chốt câu hỏi lúc 00:45.** Từ đây câu hỏi cho mô hình không đổi. Chạy `k3mp_d`, `k3mp_c`; lỗi phần mềm tìm thấy thì sửa phần mềm; rồi mới chạy 12 đề G.
- **Lượt 27 (bộ d, 30 đề, phần mềm `7cb3406`) và lượt 28 (bộ c, 29 đề, phần mềm `313113f`), 00:35 đến 01:17 ngày 30/12.** Người sửa tự đọc hết 59 bản ghi. Khung đúng ở mọi đề. Lỗi tìm thấy đều sửa bằng phần mềm, câu hỏi không đổi:
  - Mất nội dung: hạn ghi riêng ("Hạn việc thứ hai: … 11/3/2023"), cột "Cùng làm" trong bảng, vế "Làm cùng: …", "Nhờ Hiệp hội … tuyên truyền", "quán triệt tới từng đơn vị" (chữ rời trùng nhiều nơi nên phép đối chiếu cũ không thấy, nay so thêm cặp chữ liền nhau); hai việc bị phần mềm cắt nhầm dù mô hình đã giữ nguyên câu.
  - Sai nghĩa: "TQ" thành "thời gian quy định", "VP" thành "việc làm", "QH SDĐ" thành "Quốc hội"; "các Bộ TNMT, TP" thành "Thành phố"; "BT, Thủ trưởng cơ quan ngang bộ" thành "Bộ Tài chính"; mất chức danh người nhận; đổi người thay mặt gửi lời chia buồn.
  - Bố cục: danh sách ba cấp bị làm phẳng; hạn chốt tại họp đứng thành một dòng cụt.
  - Hai bộ này nay cũng là bộ đã dùng để sửa. Số quyết định vẫn là 12 đề G.
- **Lượt 29 (bộ d, phần mềm `3e88ea4`), đọc mù lần đầu, 01:50 ngày 30/12.** Một AI đọc độc lập (mô phỏng, không phải người), không biết P, Q là cách nào. Đề có lỗi nặng: **QĐ-96 13/30, QĐ-94 6/30**. Chưa đạt điều kiện "không nhiều hơn QĐ-94". Soi từng lỗi:
  - 5 đề (0009, 0019, 0020, 0044, 0114) chỉ vì gói đọc không in ghi chú 'yêu cầu chỉ ghi "Lục", điền họ tên đủ' mà phần mềm vẫn báo cho người soạn. Lần sau in ghi chú ấy ở cả P và Q.
  - 3 đề (0009, 0117, 0132) thiếu nơi nhận vì chương trình đo `qd94_doc.py` chỉ chạy bước sắp, không chạy câu hỏi thêm về nơi gửi mà sản phẩm có hỏi. Đã sửa chương trình đo.
  - Lỗi thật của QĐ-96: 0053 mất "dựa vào kết quả ấy" và "hình thức PPP"; 0069 mất ngày của "sáng nay, hôm nay"; 0132, 0140 lọt lời dặn; 0133, 0145, 0153 (cả hai cách đều sai) mất người chủ trì, chủ đề hội nghị, hiểu nhầm VEC. Đều đã sửa bằng phần mềm; câu hỏi cho mô hình vẫn không đổi.
  - Kết quả đọc để nguyên tại `ket_qua/qd96/doc_mu/`. Phải chạy và đọc lại cả hai bộ bằng phần mềm mới; không lấy lần này trừ đi các lỗi do gói đọc.
- **Lượt 30 (bộ c, 29 đề, bản ghi tính bằng phần mềm `1775c2b`, không thiếu câu trả lời nào), đọc mù 02:10.** Đề có lỗi nặng: **QĐ-96 4/29, QĐ-94 2/29**. Vẫn chưa đạt. Bốn lỗi: 0074 "quán triệt tới từng đơn vị" bị mô hình coi là lời dặn; 0116 mất hai Phó Trưởng Ban dự họp (do một luật phần mềm vừa thêm); 0122 mất chuyến kiểm tra và chức Trưởng Ban 389 (cả hai cách); 0128 mất dòng chú giải các cột. Đã sửa. Không gặp lời dặn lọt vào nội dung hay việc giao sai cơ quan.
- **Soát chiều ngược lại:** dò mọi cụm từ ba chữ liền nhau có trong bản ghi mà không có trong đề, trên 83 đề của ba bộ: chỉ thấy các chỗ mở chữ viết tắt và "phối hợp với". Không thấy việc hay số bịa.
- **Trước khi dùng 12 đề G**, chạy lại 24 đề F bằng phần mềm mới và cho AI đọc độc lập, vì đến giờ bộ F chỉ do người sửa tự đọc.
- **Lượt 31 (bộ d, 30 đề, chạy bằng `1775c2b`, bản ghi tính bằng phần mềm sau `d0bf6ad`), đọc mù 02:30.** Người đọc khác, không biết lần đọc trước. Đề có lỗi nặng: **QĐ-96 0/30, QĐ-94 6/30**. Lỗi nhẹ: 9 so với 11. Bộ này đã dùng để sửa nên số đẹp hơn thực tế.
- **Lượt 32 (24 đề F, chạy bằng `d0bf6ad`, bản ghi tính bằng `b6a669a`), đọc mù 02:52.** Lần đầu bộ F có người đọc độc lập. Đề có lỗi nặng: **5/24** (F-06, 08, 12, 16, 22), dù người sửa đã tự đọc bộ này bốn vòng. Lỗi: sai thứ tự khi đề ghi ngược; "ba Bộ trưởng" thành ba bộ; thêm một vế vào mục không được giao; rơi ngày họp ghi thiếu tháng; lời dặn bị kể lại sai. Đã sửa bằng phần mềm.
  - Bài học: tự đọc thì thấy ít lỗi hơn người đọc độc lập. Tỉ lệ 5/24 cho thấy nếu chạy ngay 12 đề G thì khó đạt "không quá 1".
- **Vì vậy thêm một bộ để chỉnh, không dùng để kết luận:** 24 đề H, một AI khác viết từ văn bản kho học m16, các kiểu ghi khác bộ F. Chạy, cho đọc độc lập, sửa phần mềm. Câu hỏi cho mô hình vẫn không đổi. Bộ G vẫn chưa ai trong khâu sửa đọc. Tiêu chuẩn giữ nguyên.
- **Lượt 33 (bộ c, 29 đề), đọc mù 03:09.** Đề có lỗi nặng: QĐ-96 **1/29** (0128, mất câu giải thích các cột của danh sách), QĐ-94 **1/29** (0058). Lỗi nhẹ 14 so với 18. Đạt điều kiện "không nhiều hơn QĐ-94" trên bộ c. Đã sửa 0128 và nhắc người soạn khi đề chỉ nói "trình … ký" mà không nêu tên.
- **Lượt 34 (24 đề H, chưa ai trong khâu sửa đọc), chạy 03:20–03:38, đọc mù 03:50. Kết quả xấu: 23/24 đề có ít nhất một lỗi nặng** (49 lỗi nặng: mất ý 18, lời dặn lẫn vào nội dung 16, nơi gửi hay người ký 5, thứ tự 4, chữ không có trong đề 4, sai người làm 1, đổi nghĩa 1).
  - Bộ H lạ hơn bộ F: tin nhắn có giờ, thư trả lời xen, bảng có cột "Dặn", danh mục tự kiểm, sơ đồ tư duy, giấy nhớ, phiếu xử lý nhiều người, lời đọc không dấu chấm.
  - Bài học chính: các con số 0/30, 1/29, 5/24 ở trên là **sau khi đã chỉnh trên chính các bộ đó**. Gặp kiểu ghi mới thì cách đọc này chưa tin được. Không dùng các con số ấy để nói hệ thống "đọc được đề lạ".
  - Đối chiếu bản thô của mô hình với bản cuối: khoảng một nửa số lỗi nặng là do **phần mềm sửa hỏng** bản mô hình đọc đúng (dán lại câu có "[05:30] Vụ phó:", bỏ mất đề mục "Các bộ, ngành", chèn câu "Khoản 1 giao cả ba nơi"). Nửa còn lại là mô hình bỏ sót hoặc xếp nhầm.
- **Sửa sau lượt 34:** (1) chuẩn lại hình thức của đề trước khi đọc (`chuan_de`): bỏ giờ và tên người nhắn, bỏ câu người soạn hỏi, tách cột "Dặn", đổi danh mục tự kiểm thành câu khẳng định; (2) lời đọc không dấu chấm hoặc gõ không dấu thì nhờ mô hình chấm câu, phần mềm so từng chữ, lệch một chữ thì giữ nguyên đề cũ (`cham_cau`); (3) câu bị coi là "sót" mà không có gì mới thì không chèn vào nội dung (`thua`); (4) câu nào của đề không còn thấy ở đâu thì để ở lời dặn cho người soạn đọc, không mất lặng lẽ (`khong_mat`); (5) hạn còn để trống, văn bản đến mới biết đuôi ký hiệu, "ký thay BTCN", số mục trong ngoặc vuông. Bộ d, c, F tính lại từ câu trả lời cũ: nội dung không đổi, trừ một chỗ đúng hơn.
- **Đây là vòng chỉnh thứ ba và là vòng cuối.** Chạy lại bộ H để chắc phần mềm mới chạy đúng, rồi đóng băng và chạy 12 đề G. Tiêu chuẩn giữ nguyên: không quá 1/12 đề có lỗi nặng.
- **Lượt 35, 36 (bộ H, phần mềm mới), đọc mù 04:35: 14/24 đề còn lỗi nặng**, 22 lỗi nặng thay vì 49. Người đọc lần này tính cả nơi nhận thiếu là nặng (6 đề). Đã sửa tiếp: nơi nhận và mã vụ đọc thẳng từ câu của đề, chỗ bản gốc mất chữ, câu nói về khung bài, "vẫn khoản 2", thứ tự khoản. Bộ d, c, F không đổi. **Đóng băng phần mềm tại đây**, không đọc lại bộ H nữa: bộ này đã dùng để chỉnh nên con số sau cùng của nó không chứng minh được gì. Bộ G quyết định.
- **Đưa 12 đề G lên kho và chạy (lượt 38), 04:55.** Phần mềm của lần chạy là bản commit này. Từ đây tới khi có kết quả đọc độc lập, không sửa phần mềm đọc đề.

## QĐ-97 · Chọn cách đọc cho sản phẩm khi cách đọc mới chưa đạt mốc tuyệt đối (ghi 30/12/2026 04:10, trước khi chạy bộ G)
- **Vì sao cần.** QĐ-96 có một mốc tuyệt đối: 12 đề G, không quá 1 đề có lỗi nặng. Sau lượt 34 (23/24 đề H có lỗi nặng khi mới gặp), khả năng trượt mốc này là cao. Mốc giữ nguyên, trượt là trượt: khi đó **không** nói hệ thống đọc được đề ghi lạ. Nhưng câu "trượt thì giữ QĐ-94" chỉ đúng nếu QĐ-94 đọc tốt hơn, mà điều đó chưa đo trên đề mới. Đây là câu hỏi khác, cần phép đo riêng.
- **Cách đo.** Cùng 12 đề G, cùng mô hình gốc 14B, chạy cả hai cách (`k3mp_e/ca_hai_cach`). Một AI đọc độc lập chấm hai bản ghi P/Q đã xáo, theo `ket_qua/qd96/huong_dan_doc.md`.
- **Chọn.** QĐ-96 vào sản phẩm thử nếu số đề có lỗi nặng **ít hơn QĐ-94 ít nhất 3 đề**, và không có số, ngày, số hiệu lạ nào. Không thì giữ QĐ-94.
- **Dù chọn cách nào**, khi một trong hai điều sau xảy ra thì ứng dụng phải cho người soạn xem và sửa "cách hiểu" trước khi soạn: (a) mốc tuyệt đối của QĐ-96 không đạt; (b) đề thuộc kiểu ghi lạ. Người dùng không được nhận bản soạn từ một cách hiểu chưa ai xem.

### Kết quả lượt 38: 12 đề G (đọc mù bởi hai AI độc lập, 05:09 ngày 30/12/2026)
| | QĐ-96 (cách mới) | QĐ-94 (cách cũ) |
|---|---|---|
| Đề có ít nhất một lỗi nặng, người đọc 1 | **11/12** | 12/12 |
| Đề có ít nhất một lỗi nặng, người đọc 2 | **11/12** | 12/12 |
| Số lỗi nặng, người đọc 1 / 2 | 26 / 27 | 54 / 54 |
| Số, ngày, số hiệu lạ | 0 | 0 |

- **QĐ-96: KHÔNG ĐẠT** (mốc: không quá 1/12). Không nói hệ thống đọc được đề ghi lạ. Các con số 0/30, 1/29 trên bộ d, c là sau khi đã chỉnh trên chính các bộ đó, không dùng để chứng minh.
- **QĐ-97: giữ QĐ-94** trong sản phẩm. Cách mới ít lỗi nặng hơn một nửa, nhưng số đề có lỗi nặng chỉ ít hơn 1, chưa đủ 3 như đã ghi trước. Không đổi quy tắc sau khi đo. `sap_de_bat` vẫn tắt.
- Lỗi nặng của cách cũ gần như toàn là lời dặn riêng lọt vào nội dung (47/54). Lỗi của cách mới rải đều: mất ý hoặc đẩy ý sang lời dặn 10, lời dặn lọt vào nội dung 8, nơi gửi 4, việc thêm vào 1, đổi nghĩa 1, sai người làm 1, thứ tự 1.
- **Bài học.** Vá phần mềm theo từng kiểu ghi thì kiểu ghi mới vẫn hỏng: F 5/24 (sau bốn lần tự đọc), H 23/24, G 11/12. Dừng hướng này. 12 đề G-13…24 vẫn chưa ai đọc, để dành.
- **Điều phải làm ngay** (đã ghi ở QĐ-97): người soạn phải xem và sửa "cách hiểu" trước khi máy soạn. Khi đó lỗi đọc thành chỗ người dùng nhìn thấy và sửa, không thành lỗi trong văn bản.
- **QĐ-95 (lần đo xác nhận) chưa chạy.** Đo cả bài trên đề ghi lạ lúc này chỉ đo lại lỗi đọc đề. Phải tách: đo phần soạn bằng bản ghi đã được xem lại, giống nhau cho cả hai mô hình.

## QĐ-98 (30/12/2026, 05:25): người soạn xem và sửa phiếu trước khi máy soạn
- **Đã làm:** gửi yêu cầu xong, máy đọc đề rồi **dừng**, hiện phiếu gồm nơi gửi (hoặc cuộc họp), bối cảnh, người cho ý kiến, từng việc giao, người ký, nơi nhận, lời dặn riêng. Đề gốc nằm ngay bên trái để đối chiếu. Sửa được chữ, đổi được loại từng dòng, thêm, bỏ dòng; bấm "Soạn văn bản" máy mới soạn, lấy đúng chữ trên phiếu, không đọc lại đề. Soạn xong vẫn mở lại phiếu để sửa và soạn lại được (`tro_ly/phieu.py`, `may_chu.py`, `trang.html`).
- **Máy chỉ chỗ nên xem kỹ:** câu giống lời dặn riêng mà đang nằm trong nội dung (47/54 lỗi nặng của cách đọc đang dùng là loại này); câu của đề không thấy ở ô nào; đề không nói gửi ai, ai ký; ngày còn trống. Lời dặn lẫn trong câu có nội dung thì chỉ báo, không cho chuyển cả câu, để không mất nội dung.
- Khứ hồi: 71 đề thật, bản ghi → phiếu → bản ghi trùng từng dòng. Không có yêu cầu thêm thì máy soạn luôn như cũ.
- Đây là cách làm cho lỗi đọc thành chỗ nhìn thấy được. **Nó không làm máy đọc giỏi hơn**, và người soạn bỏ qua phiếu thì lỗi vẫn vào bài.

## QĐ-99 (30/12/2026, 05:25, viết TRƯỚC khi đo): đo riêng phần soạn, 14B so với bản 8B đang dùng, trên cùng một phiếu
Thay cho cách đo của QĐ-95. Bộ đề giữ nguyên: 30 đề QĐ-95, SHA-256 `67dae22f3c0b17ed9ca9717a768c3d34e2005076762b8b766aa59fcf4203167a`, tới lúc này chưa ai trong khâu sửa phần mềm đọc.
- **Trình tự:**
  1. Gốc 14B đọc 30 đề theo QĐ-94, ra 30 phiếu, đúng như trong ứng dụng.
  2. **Người soạn mô phỏng** (AI, không phải người) xem và sửa từng phiếu. Họ chỉ thấy cái người dùng thấy: đề gốc, phiếu, chỗ máy báo. Không biết mô hình nào sẽ soạn. Chỉ dùng điều có trong đề. Máy kiểm: số, ngày, số hiệu nào trên phiếu mà đề không có thì trả lại cho họ sửa.
  3. **X** = B9 (gốc 14B) và **Y** = v1.1 (gốc 8B, bản đang dùng) soạn từ **cùng một phiếu**, cùng một bản phần mềm đóng băng.
  4. Hai AI đọc mù độc lập, tên và thứ tự đảo riêng cho từng người, theo `ket_qua/qd90/doc_mu/huong_dan.md`. Chuẩn để chấm là phiếu đã xem lại cùng với đề: lỗi do phiếu sai không tính cho bài nào.
- **Sáu cổng: giữ nguyên chữ và ngưỡng của QĐ-95.** Kết luận theo cổng cũng giữ nguyên: đạt cả sáu thì X thay bản đang dùng, chờ anh Lâm nghiệm thu; đạt 1 đến 5, hỏng 6 thì X vào ứng dụng thử; hỏng bất kỳ cổng nào từ 1 đến 5 thì giữ bản đang dùng.
- **Đo kèm cho QĐ-98:** một AI khác đọc 30 phiếu trước và sau khi xem lại, đếm phiếu còn lỗi nặng theo `ket_qua/qd96/huong_dan_doc.md`. **Mốc: sau khi xem lại không quá 2/30 phiếu có lỗi nặng.** Quá mốc thì phiếu chưa đủ dễ dùng, phải sửa phiếu. Kết quả này là của người soạn mô phỏng; người thật bận việc có thể bỏ sót nhiều hơn.
- **Chạy thử trước** trên 12 đề G đã dùng, chỉ để bắt lỗi phần mềm. B9 đã học văn bản nguồn của G nên bộ này không dùng để so hai mô hình. Sửa xong thì đóng băng khâu soạn rồi mới cho soạn 30 đề. Bổ sung lúc 05:30, trước khi chạy: khâu **đọc đề** (`doc_de.py`) không sửa nữa từ QĐ-97 nên cho máy đọc 30 đề trước, chạy song song với phần chạy thử. Người sửa phần mềm chưa mở đề, chưa mở phiếu.
- Chạy bằng vòng chờ đang mở sẵn trên máy anh Lâm (chỉ đọc đề và soạn, không huấn luyện, không gửi gì ra ngoài). Bộ đề nằm ở `~/Documents/vbhc-ketqua/qd95/`, không lên kho trước khi đo; `thay_de.json` chỉ ghi đường dẫn và mã khóa.
- **Chạy thử phiếu trên 12 đề G** (30/12, 05:28; người soạn là AI đóng vai): phiếu nào cũng phải sửa, nhiều phiếu gần như viết lại. Số, ngày lạ thêm vào: 0. Ba chỗ người soạn vấp và đã sửa ngay: máy làm rơi *một phần* câu mà không báo (nay dò cụm từ 5 tiếng trở lên; bắt đúng chỗ rơi ở G-08, 1 báo thừa trên 30 đề bộ d); lời dặn có chữ phải vào bài ("nếu có", hạn còn trống); chức vụ người ký ngoài bảng. **Còn thiếu, chưa làm:** ô cho cách trình bày và độ dài ("gói một đoạn", "chưa tới một trang"), ô câu kết. Bước soạn hiện không đọc các dặn này.
- **Chạy thử soạn 12 đề G bằng cả hai mô hình** (30/12, 06:45 đến 07:03, lượt 41): thân bài sạch ở cả hai. Lỗi phần mềm tìm thấy và đã sửa, áp như nhau cho X và Y:
  - văn bản dẫn có số cố ý chừa trống ("số …/BC-BTP ngày …") bị xóa khỏi câu: nay giữ;
  - thông báo họp: câu mở đầu người soạn ghi bị lặp thành mục 1: nay lấy đúng chữ trên phiếu làm đoạn mở đầu; câu kết trên phiếu thay câu kết theo mẫu (thêm ô "Câu kết");
  - câu căn cứ người soạn đã duyệt ("Xét báo cáo của …") bị mô hình viết lại thành việc giao: nay không đưa đi viết lại;
  - bản 8B đang dùng viết nơi nhận dính khối ký (25 đến 27 trên 30 bài ở ba lần đo trước), nên tên, chức vụ người ký không vào đúng chỗ: nay tách về hai khối. Tính lại 120 bài cũ: phần thân không bài nào đổi, 52/60 bài của 8B đổi khối ký, 14B không đổi.
- **Đóng băng khâu soạn** 07:12, trước khi soạn 30 đề. Bốn người soạn mô phỏng đã sửa cả 30 phiếu, không phiếu nào giữ nguyên. Phép kiểm số lạ báo hai phiếu, người soạn kiểm lại: đề viết số bằng chữ, phiếu đúng. Gói gửi người soạn thiếu dòng "máy đã tự điền theo danh bạ" mà màn hình có hiện, nên 11 phiếu bị xóa nhầm chức vụ người ký; đã trả lại chức vụ máy điền ở đúng các phiếu giữ nguyên họ tên. Bộ đề có phiếu: SHA-256 `820a6c20138ad4dd9054caac1d05c7fe1ba3497dd9ddad913f4a4a183db80655`. Tới đây người sửa phần mềm vẫn chưa đọc đề và phiếu nào trong 30 đề, chỉ xem số đếm và dạng.
- **Cách tính cổng 1, 2, 3** (ghi 07:14, máy đang soạn, chưa mở bài nào): so bài với **bản ghi của phiếu đã xem lại** (chuẩn đã chốt ở trên), không so với đề thô vì đề thô có lời dặn riêng. Tính bằng `scripts/qd99_cham.py`, cùng thước `do_phu.thieu` như các lần trước. Ngưỡng giữ nguyên chữ, kể cả khi số rơi của cả hai đều nhỏ. Cổng 4, 5, 6 theo hai người đọc mù.
- **Kết quả đo phiếu (QĐ-98), 30 đề** (30/12, 07:18; hai AI đọc mù, mỗi người 15 đề, không biết bản nào là trước hay sau):

| | Phiếu máy điền | Phiếu người soạn mô phỏng đã sửa |
|---|---|---|
| Phiếu có lỗi nặng | 27/30 | **0/30** |
| Tổng lỗi nặng | 83 | 0 |

  - **Đạt mốc** (không quá 2/30). 60/83 lỗi nặng của máy là lời dặn riêng lọt vào nội dung.
  - **Đừng tin quá con số 0:** người sửa và người đọc đều là AI cùng họ, dễ bỏ sót giống nhau, và người sửa đọc rất kỹ. Người thật chưa thử.
  - **Dấu cam trên phiếu chỉ bắt được 35/83 lỗi nặng**, 7/30 phiếu có mọi lỗi nằm ở chỗ có dấu. Ai chỉ nhìn dấu thì phần lớn văn bản vẫn sai. Đã mở rộng dấu cho lời dặn về cách viết (58/83, 18/30, báo thừa 3/372 câu trên phiếu đúng), nhưng con số này đo trên chính bộ vừa dùng để sửa, chưa phải bằng chứng. Trên phiếu có dòng nhắc đọc cả phiếu.

### QĐ-99 · Kết quả (30/12/2026, 08:20): KHÔNG ĐẠT, giữ bản 8B đang dùng
Lượt 42, phần mềm đóng băng `3c31784`, 30 đề, cả hai mô hình soạn đủ 30 bài. Người đọc là AI (mô phỏng, không phải người).

| Cổng | 14B (X) | 8B đang dùng (Y) | |
|---|---|---|---|
| 1. Hạn, số liệu rơi, X không quá nửa Y | 0/108 | 0/108 | đạt |
| 2. Ý vắng, X không hơn Y | 0/329 | 0/329 | đạt |
| 3. Bài phải để trống hoặc còn cờ ngoài đề, X không hơn Y quá 3 | 4 | 6 | đạt |
| 4a. Đọc mù, X hơn từ 60% ở cả hai người | 21/30 và 20/30 | 7/30 và 8/30 | đạt |
| 4b. X không ngày, hạn, số sai chỗ | 0 | 0 | đạt |
| 5. Bài lọt lời dặn, bài còn chữ viết tắt, mỗi loại không quá 1 | 1 và 1; **2 và 3** | 1 và 1; 2 và 3 | **không đạt** |
| 6. Bài có lỗi nặng, X không quá 10 | 10 và 8 | 9 và 6 | đạt, sát mốc |

- **Kết luận theo luật đã ghi:** hỏng cổng 5 thì giữ bản đang dùng. Không nới. Chữ viết tắt bị tính là PPP, ICAO, "UBND tỉnh Thái Bình" (chữ ở ô cơ quan ban hành), "VC KTKS" (người soạn không chắc nên để nguyên): đều từ phiếu hoặc phần mềm, hai mô hình như nhau.
- **Đáng nói hơn cổng 5: 14B viết mượt hơn nhưng không ít lỗi nặng hơn.** Hai người đọc trùng nhau 27/30 cặp, cùng chọn 14B ở 19 cặp, 8B ở 6 cặp. Nhưng bài có lỗi nặng là 10 và 8 với 14B, 9 và 6 với 8B. Lớn hơn không tự làm bài đúng hơn.
- **Lỗi nặng sinh ra ở đâu.** Truy từng lỗi về nhật ký: gần như tất cả nằm ở khâu **viết lại lời giao việc thành câu**, do mô hình **gốc** làm (phần huấn luyện tắt), trên câu mà người soạn đã duyệt và vốn đúng. Ví dụ "Đồng Nai chi trả xong, giải phóng xong mặt bằng" (việc giao) thành "đã chi trả xong"; "các bộ, ngành làm tốt nhiệm vụ" thành "đã thực hiện tốt"; "có thể tính sẵn" thành "cần tính toán sẵn"; "Văn bản đến: 724" thành "Văn bản đến số 724"; tự thêm "tại các điểm giao thông trọng yếu". Cả 14B lẫn 8B mắc cùng kiểu.
- **Hệ quả:** huấn luyện thêm 14B không chữa được nhóm lỗi này, vì phần huấn luyện không chạy ở khâu ấy.
- Bộ 30 đề nay đã đọc, đã lên kho (`ket_qua/qd95/de.jsonl`), từ đây chỉ dùng để chỉnh, không dùng để xác nhận.

## QĐ-100 (30/12/2026, 08:25, viết TRƯỚC khi làm và đo): câu người soạn đã duyệt thì giữ nguyên chữ, chỉ viết lại câu còn thô
- **Làm gì:** (a) dòng trên phiếu đã là câu văn bản thì vào bài nguyên chữ, chỉ mở chữ viết tắt; (b) chỉ câu cụt, câu khẩu ngữ mới đưa mô hình viết lại; (c) câu viết lại mà thêm "đã", đổi mức độ (có thể, nên, cần, phải), thêm cơ quan, chức danh, địa điểm, phạm vi không có trong câu gốc, hoặc bỏ điều kiện thì bỏ, dùng câu gốc; (d) người soạn thấy câu gốc và câu viết lại cạnh nhau, bấm một cái là lấy lại câu của mình.
- **Chỉnh** trên 30 đề QĐ-99 (đã đọc). **Xác nhận** trên 12 đề G-13 đến G-24 (chưa ai đọc, SHA-256 `9a1dd281f14986e3e265c2c811e1f5d2a28988a470a86726f59951670ed16dc1`), cùng cách làm: đọc đề, người soạn mô phỏng sửa phiếu, soạn, hai AI đọc mù. B9 đã học văn bản nguồn của bộ này nên xác nhận bằng **bản 8B đang dùng**, và so cách viết lại mới với cách cũ trên cùng mô hình.
- **Mốc nhận:** cả hai người đọc: bài có lỗi nặng của cách mới không quá 1/12, và không nhiều hơn cách cũ; "cần sửa ít hơn": cách mới không thua quá 5/12. Không đạt thì không bật.
- **Đã làm (30/12, 08:50, đóng băng trước khi đo):** `tro_ly/bam_goc.py`. Câu còn thô hay không: đo trên 829 câu của văn bản thật thì luật đầu coi 65% là thô, sửa còn 20% (phần lớn là đề mục và lỗi quét). Trên 30 đề QĐ-99, số câu phải đưa mô hình viết lại giảm từ 159 xuống 76, trong đó 30 (8B) và 45 (14B) câu viết lại bị trả về vì đổi ý. Tính lại từ nhật ký: trong các lỗi nặng hai người đọc đã ghi do viết lại, chỉ còn một chỗ lọt ("tự sản xuất" thành "tự chủ sản xuất").
- **Sửa thêm bằng luật cứng, có ở cả cách cũ lẫn cách mới:** thay chữ nói thường bằng chữ văn bản cùng nghĩa; "Cơ quan chủ trì: …" nhập vào mục ngay trước; câu bối cảnh chưa có vế chính nối vào câu dẫn; "Văn bản số … của cơ quan … kiến nghị" đảo thành câu có chủ ngữ; "UBND", PPP, ICAO viết đủ lần đầu; đầu đề điền tên người chủ trì đã ghi trên phiếu; góc trên ghi nhầm cơ quan thì đặt lại; nơi nhận bỏ tỉnh đề không nhắc. Vì vậy cách cũ trong lần đo này cũng tốt hơn cách cũ của QĐ-99, mốc so sánh khó hơn chứ không dễ hơn. Tính lại 120 bài cũ: 117 bài không đổi chữ nào, 3 bài đổi đúng chỗ.
- **Màn hình:** câu người soạn và câu máy viết lại đứng cạnh nhau, chữ khác nhau in đậm, bấm "Dùng câu của tôi" là lấy lại đúng câu ấy.
- **Kết quả (30/12, 09:40, 12 đề G-13 đến G-24, 8B v1.1 cả hai cách, hai AI đọc mù, mô phỏng, không phải người): KHÔNG ĐẠT, không bật.** Mốc 1 đạt: bài có lỗi nặng của cách mới 1/12 và 1/12. Mốc 2 đạt: cách cũ 3/12 và 3/12. **Mốc 3 không đạt:** cách mới thua 6/12 ở cả hai người, mốc cho phép 5/12. Hai người trùng nhau 10/12. Số liệu: `ket_qua/qd100/`.
- **Vì sao thua:** (a) câu giữ nguyên còn giọng nói ("kéo tử vong xuống thấp nhất", "cho hợp thực tế cơ quan mình"); (b) câu máy viết tốt chỉ thừa một chữ "sẽ", "phải" cũng bị trả cả câu về gốc; (c) còn lọt câu đổi sự kiện ("sập cổng trường … bị nạn" thành "tai nạn … bị thương"); (d) luật để trống xóa nhầm "năm 2022" trước chữ "ca mắc"; (e) lỗi chung hai cách: câu mở đầu thiếu chữ "họp", đánh số "1. 1.", đầu đề không điền tên, công điện thiếu nơi điện, khối ký mất chức vụ.

## QĐ-101 (30/12/2026, 09:45, viết TRƯỚC khi có bộ đề và trước khi đo): giữ ý như QĐ-100, câu văn không được kém cách cũ
- **Làm gì:** câu viết lại chỉ thừa một hai chữ thì gỡ đúng chữ ấy (đã, đang, sẽ, phải, cần, nên, đảm bảo, liên quan…) chứ không bỏ cả câu; chữ thừa là người, cơ quan thì vẫn bỏ câu. Thêm kiểm: đổi hoặc thêm sự kiện nặng (tử vong, bị thương, vi phạm), mất hẳn một cụm nội dung, lấp chỗ người soạn để trống, bỏ phần trong ngoặc. Thay thêm chữ nói thường bằng chữ văn bản. Sửa các lỗi (d), (e) cho cả hai cách.
- **Chỉnh** trên 42 đề đã đọc (QĐ-99, QĐ-100). **Xác nhận** trên 20 đề H mới viết từ 20 văn bản chưa dùng làm đề lần nào (chọn máy, hạt 101: 9 công văn VPCP, 1 công văn Thủ tướng, 2 công văn cơ quan tỉnh, 5 thông báo, 3 công điện). Người viết đề là AI khác, không biết phần mềm; người sửa phần mềm không đọc trước khi đo.
- **Mốc, không nới so với QĐ-100:** cả hai người đọc: (1) bài có lỗi nặng của cách mới không quá 1/20; (2) không nhiều hơn cách cũ; (3) cách mới không thua quá 8/20 (5/12 của 20 là 8,3). Đạt cả ba thì bật mặc định khi soạn từ phiếu. Không đạt thì giữ cách cũ.
- **Bộ H đã khóa** (30/12, 09:52, trước khi chạy): 20 đề, SHA-256 `34595c089129cf09fb72f0233e931876ce461d6097106e7deecd0451ffbf6338`. Mới chỉ kiểm bằng máy (không chép nguyên câu nguồn, không có số điện thoại, email, số căn cước), chưa đọc.
- **Chạy thử trên máy thật** (09:46, 12 đề G đã đọc, không tính vào kết quả): cách mới đưa mô hình viết lại 30 câu thay vì 71. Thấy thêm một lỗi (khối ký công điện mất chức vụ dù phiếu có ghi "Phó Thủ tướng"), đã sửa. Phần mềm đóng băng từ lần đẩy lên kho này cho tới khi đo xong bộ H.
- **Kết quả (30/12, 11:00, 20 đề H, 8B v1.1 cả hai cách, hai AI đọc mù, mô phỏng, không phải người): KHÔNG ĐẠT, không bật.** Mốc 2 đạt: cách cũ có 10 và 10 bài lỗi nặng. Mốc 3 đạt: cách mới được chọn 13 và 14/20, thua 6 và 5. **Mốc 1 không đạt:** cách mới còn 2 và 4 bài có lỗi nặng, mốc cho phép 1. Hai người trùng nhau 19/20. Số liệu: `ket_qua/qd101/` (số nhà của nạn nhân trong đề H-11 đã che thành [SỐ NHÀ] ở bản đăng, nên mã SHA của tệp đăng khác mã đã khóa).
- **Lỗi nặng còn lại:** "hỏi thăm, chia buồn" thành "đi thăm hỏi"; công văn Cục Thuế ghi tên UBND tỉnh ở góc trên và có dòng nơi nhận của Văn phòng Chính phủ; bỏ mất "đối với bên đứng ra thu"; chữ gõ sai trong trích yếu không có ô nào trên phiếu để sửa.
- **Tìm thêm khi đọc lại cả bộ H (cả hai cách đều bị):** một dòng người soạn đã duyệt ("Làm trong thẩm quyền, theo luật và theo hợp đồng đã ký") bị phần mềm coi là lời dặn và xóa khỏi bài; "i.", "ii." gõ sẵn trên phiếu còn sót trong bài; hai câu kết; khối ký "KT. Bộ trưởng, Chủ nhiệm / Phó Chủ nhiệm" bị ngắt sai dòng.

## QĐ-102 (30/12/2026, 11:50, viết TRƯỚC khi đo, chưa đọc bộ đề mới): phiếu đã duyệt là bản gốc, phần mềm dựng cả bài từ phiếu
- **Vì sao đổi cách làm:** ba lần sửa trước vá từng luật. Đọc lại bộ H thấy phần lớn lỗi nặng còn lại không do mô hình viết lại mà do các luật đoán dành cho lời giao việc tự do vẫn chạy trên một phiếu đã được người soạn duyệt: chúng thêm, bớt, gộp, đánh số lại.
- **Làm gì (`tro_ly/than_phieu.py`, chỉ chạy khi bật cách mới):** (1) thân bài dựng thẳng từ các dòng của phiếu, đúng thứ tự, đúng cấp, không qua luật đoán; (2) phần đầu, trích yếu, nơi gửi, nơi nhận, khối ký dựng từ ô người soạn nhập và phiếu theo mẫu Nghị định 30/2020/NĐ-CP, không lấy chữ của mô hình; (3) mô hình chỉ còn việc viết lại câu thô, và câu viết lại phải qua phép so ý; thêm kiểm: thêm chuyến đi, thêm "tiếp tục", thêm mức độ, bỏ "đối với …", bỏ "chủ động", mất hẳn một vế; câu bị trả lại được hỏi lại từng câu một; (4) thêm khoảng 90 luật thay chữ nói thường bằng chữ văn bản (dùng chung cho cả cách cũ); (5) phiếu có thêm ô Trích yếu.
- **Chỉnh** trên 62 đề đã đọc (QĐ-99, G, H). Tính lại 120 bài cũ không qua phiếu: không bài nào đổi chữ. Kiểm tự động 554 đạt, 0 hỏng.
- **Xác nhận** trên 20 đề I mới viết từ 20 văn bản chưa dùng (chọn máy, hạt 102: 15 công văn VPCP, 1 công văn Thủ tướng, 3 thông báo, 1 công điện), đã khóa SHA-256 `48739179783316a28b6e566cfd8fc2fc4c32d633ab1ad648e6bcf3ae23350c97`, người sửa phần mềm chưa đọc. Người viết đề, người sửa phiếu, người đọc mù đều là AI đóng vai, không phải người.
- **Mốc, không nới so với QĐ-101:** cả hai người đọc: (1) bài có lỗi nặng của cách mới không quá 1/20; (2) không nhiều hơn cách cũ; (3) cách mới thua không quá 8/20. Đạt cả ba thì bật mặc định khi soạn từ phiếu. Phần mềm đóng băng từ lần đẩy lên kho này cho tới khi đo xong.
- **Kết quả (30/12, 12:25, 20 đề I, 8B v1.1 cả hai cách, hai AI đọc mù, mô phỏng, không phải người): ĐẠT CẢ BA MỐC.** Mốc 1: bài có lỗi nặng của cách mới 1 và 1/20. Mốc 2: cách cũ 5 và 5/20. Mốc 3: cách mới được chọn 17 và 16/20, thua 2 và 2. Hai người trùng nhau 19/20. Số liệu: `ket_qua/qd102/` (tên một cán bộ tiếp nhận hồ sơ đã che thành [HỌ TÊN] ở bản đăng, nên mã SHA khác mã đã khóa). **Từ nay soạn từ phiếu dùng cách mới (`bam_goc_bat = True`).**
- **Lỗi nặng duy nhất còn lại** (I-16, công điện bão): "bão ở 18,5 độ vĩ Bắc" bị viết thành "cách vị trí 18,5 độ vĩ Bắc".
- **Sửa SAU khi đo (không tính vào kết quả trên, chưa đo lại bằng người đọc mù):** không nhận câu viết lại thêm "cách" trước vị trí, làm mất "Bộ trưởng", "Chủ tịch", mất ô để trống như [SỐ NHÀ], mất so sánh "hơn"; đề mục bối cảnh giữ dấu hai chấm; câu "Căn cứ …" chưa trọn nối vào câu dẫn; câu kết không kèm tên người, địa chỉ; luật thay chữ nói thường chạy cả ở đầu câu; "Các Bộ A, Bộ B, C" ghi đều chữ Bộ. Tính lại 82 bài có phiếu: không dòng nào của phiếu bị rơi. 120 bài cũ không qua phiếu: không đổi chữ nào. Kiểm tự động 559, 21 và 66 đạt, 0 hỏng.
- **Giới hạn phải nói rõ:** đề, người sửa phiếu và người đọc đều là AI đóng vai; 15/20 đề I là công văn Văn phòng Chính phủ, nên chưa nói được cho văn bản cấp sở, cấp xã. Phần mềm đảm nhận khung và thứ tự, mô hình chỉ viết lại câu thô, nên kết quả này là của cả sản phẩm, không phải của riêng mô hình 8B. Khâu đọc đề thành phiếu vẫn cần người soạn xem và sửa.
- **Chạy lại trên máy thật bằng bản đã bật** (30/12, 12:43, vẫn 20 đề I, đã đọc nên không phải lần xác nhận): 20/20 bài xong, câu sai ở công điện bão (I-16) đã hết, không dòng nào của phiếu bị rơi. Mô hình viết lại 52 câu, 13 câu bị trả về nguyên văn vì đổi ý. Đang chạy tiếp cùng phần mềm này trên bản 14B để thăm dò: từ nay mô hình gốc viết lại câu và khung bài do phần mềm dựng, nên cần xem lại 14B có hơn 8B ở đúng khâu viết câu hay không.

- **Kết quả thăm dò 14B (30/12, 13:20, 20 đề I đã đọc rồi, nên chỉ là thăm dò):** cùng phần mềm, chỉ khác mô hình. Hai AI đọc mù chọn bài 8B ở 9 và 6 đề, chọn 14B ở 2 và 2, ngang nhau 9 và 12, trùng nhau 17/20. Bài có lỗi nặng: 14B 2 và 1, 8B 0 và 0. Thời gian mỗi bài: 14B 59 giây, 8B 38 giây. 7 bài giống nhau từng chữ. **Giữ 8B, không làm lần xác nhận.** Số liệu: `ket_qua/qd102/tham_do_14b/`.
- **Vì sao 14B không hơn:** hai bản viết lại cùng 52 câu, 14B bị trả về 15 câu, 8B 13 câu. 14B thua vì thêm chi tiết từ đề mục vào câu ("tổng chỉ tiêu tuyển dụng là 03"), thu hẹp phạm vi ("tàu neo đậu tại các cảng"), một câu gãy; 3 bài khác thua ở phần khung còn lấy từ bản nháp của mô hình (khối ký, một Phó Thủ tướng ở nơi nhận). 14B hơn rõ ở 2 bài, câu trang trọng và gọn hơn.
- **Điều rút ra cho lần huấn luyện 14B tới:** phần đã huấn luyện (soạn cả bài) nay không còn được dùng ở luồng phiếu; việc duy nhất của mô hình là viết lại câu thô bằng mô hình gốc. Muốn 14B hơn thì phải dạy đúng việc ấy.

## QĐ-103 (30/12/2026, 13:45): luồng phiếu không gọi mô hình soạn bản nháp nữa
- **Vì sao:** sau QĐ-102, thân bài và khung đều dựng từ phiếu, bản nháp mô hình viết gần như bị bỏ hết, nhưng vẫn tốn khoảng nửa thời gian và vẫn để lọt vài thứ mô hình tự thêm: khối ký, một Phó Thủ tướng, câu kết, bộ không được nhắc trong nơi nhận, mã đơn vị sau "Lưu: VT".
- **Làm gì:** công văn, thông báo, công điện của cơ quan suy ra được phần đầu thì phần mềm dựng thẳng cả văn bản từ phiếu (`than_phieu.nhap_khung`); mô hình chỉ viết lại câu thô. Loại khác, hoặc phiếu thiếu nơi gửi, vẫn đi đường cũ. Thông báo mà phiếu không ghi nơi nhận: lấy các cơ quan có tên trong bài, kèm lời nhắc xem lại; trước đây mô hình tự đoán, có bài thêm 6 bộ không ai nhắc và thiếu cơ quan được giao việc.
- **Phép so ý sửa thêm** từ các lỗi thấy ở bản 14B: không nhận câu viết lại thêm số, thêm "hoàn thành", thêm "tại các cảng"; nhận lại vài kiểu viết đúng trước đây bị trả oan.
- **Kiểm:** tính lại 82 bài có phiếu từ nhật ký: 22 bài khác, đều ở mục "Nơi nhận", riêng I-12 thì hai đề mục trước đây bị cắt bớt chữ nay đủ chữ như phiếu. Kiểm tự động 567 đạt, 0 hỏng.
- **Giới hạn:** đây là sửa sau khi đo QĐ-102, chưa có người đọc mù chấm lại. Lần đo sau phải dùng đề mới.
- **Chạy trên máy thật (30/12, 13:28 đến 13:33, 8B, 20 đề I đã đọc):** 20/20 bài xong, trung bình **14,0 giây mỗi bài thay vì 37,8**, bài lâu nhất 64 giây thay vì 112. 16/20 bài giống bản trước từng chữ. 4 bài khác: I-14, I-16 bỏ mã đơn vị tự đoán sau "Lưu: VT"; I-15 ghi "Các Phó Thủ tướng Chính phủ" thay cho một người mô hình tự chọn; I-02 một câu viết lại thành cụm có dấu hai chấm.
- **Đính chính kết luận thăm dò 14B (30/12, 13:45, sau câu hỏi của anh Lâm):** câu "14B không viết tốt hơn 8B" là nói quá điều phép đo cho phép. Phép đo ấy chấm cả sản phẩm sau khi phần mềm đã lọc, không chấm riêng khả năng viết câu của mô hình. Đọc lại câu thô của cả hai bản trên 52 câu (người sửa phần mềm tự đọc, không mù): **trước khi lọc, 8B có lỗi nặng mà 14B không có**: tự đặt "Báo cáo số 123/BC-BYT ngày 10/4/2024" vào chỗ để trống (I-08), biến đề mục "Về việc miễn tiền thuê đất" thành "Ủy ban nhân dân tỉnh Bình Định miễn tiền thuê đất" (I-15), bỏ tên Đài Tiếng nói Việt Nam (I-03). Phần mềm bắt được các lỗi đó nên bài 8B sạch. Ngược lại, trong 15 câu 14B bị trả về có khoảng 5 đến 6 câu viết đúng, bị trả oan (I-03, I-15, I-16 "các cơ quan báo chí", hai câu ở I-20); luật so ý được chỉnh chủ yếu trên lỗi của 8B. Câu bị trả thì bài giữ câu thô, nên 14B thua. Chênh lệch 9–2 và 6–2 trên 20 đề cũng chưa đủ để loại trừ may rủi (p = 0,07 và 0,29).
- **Vì vậy:** tạm giữ 8B trong sản phẩm, nhưng câu hỏi "14B có hơn không" còn **để mở**. Phép đo đúng: đề mới, chấm riêng từng câu viết lại trước khi lọc, đọc mù; và sửa các luật trả oan trước, rồi mới so cả bài.

## QĐ-104 (30/12/2026, 13:50, viết TRƯỚC khi đo): mô hình lớn làm bộ não chung, xét lại bản 30B
- **Mục tiêu anh Lâm nêu rõ:** một trợ lý toàn diện chạy tại chỗ, thay mô hình đám mây ở nơi phải giữ kín dữ liệu: việc chuyên môn đúng, và hỏi đáp thường ngày cũng tốt. Vì vậy tiêu chí chọn mô hình không chỉ là soạn văn bản mà phải tính cả hỏi chung.
- **Điều đã đổi từ QĐ-102, QĐ-103:** lý do chính khiến 30B bị loại là khi tự soạn cả bài nó thêm tên cơ quan, thông tin không được giao. Nay phần mềm dựng bài từ phiếu, mô hình chỉ viết lại câu thô bằng bản gốc. Lý do loại ấy không còn áp vào luồng phiếu nữa, nên phải đo lại.
- **Thăm dò (không phải xác nhận):** (1) 30B viết câu trong luồng phiếu trên 20 đề I đã đọc: số câu bị trả về, câu nào thêm hoặc đổi ý, thời gian; (2) 8B gốc làm 75 câu hỏi chung, so với 14B (67 đúng) và 30B (71 đúng) đã đo ở QĐ-74.
- **Phỏng đoán ghi trước:** 8B đúng ít hơn 14B trên 75 câu: 75%; chênh giữa 8B và 30B đủ rõ (p < 0,05): 45%. 30B bị trả về không nhiều hơn 14B (15 câu): 55%.
- **Kết quả (30/12, 13:48):**

| | 8B | 14B | 30B |
| --- | --- | --- | --- |
| 75 câu hỏi chung, bản gốc, không công cụ | 62 | 67 | 71 |
| trong đó 30 câu kiến thức phổ thông Việt Nam và thế giới | 18 | 23 | 27 |
| Giây mỗi câu (trung vị) | 1,0 | 3,3 | 1,7 |
| Luồng phiếu, 20 đề I: câu bị trả về trên 52 câu | 12 | 15 | 12 |
| Luồng phiếu: giây mỗi bài (phần mềm QĐ-103) | 14,0 | chưa đo | 10,6 |

- **So cặp:** 30B hơn 8B đủ rõ (chỉ 30B đúng 12 câu, chỉ 8B đúng 3, p = 0,035). 14B hơn 8B chưa đủ rõ (7 và 2, p = 0,18). 30B hơn 14B chưa đủ rõ (p = 0,34, đo ở QĐ-74). Ba điểm xếp đúng thứ tự theo số tham số.
- **Đọc các câu 8B sai thì nặng cho nơi dùng là cơ quan nhà nước:** "Nhật ký trong tù" của Nguyễn Bính, Điện Biên Phủ kết thúc 5/5/1954, vua cuối triều Nguyễn là Tự Đức. Trang Hỏi chung của sản phẩm hiện dùng chính bản 8B gốc này.
- **30B vẫn sai điều cơ bản:** Truyện Kiều viết bằng chữ Hán, Lê Đại Hành dời đô ra Thăng Long. Nhiều tham số hơn không thay được nguồn tra cứu.
- **Câu 30B viết được nhận mà còn lỗi** (người sửa phần mềm đọc, không mù): "những tồn tại, hạn chế còn tồn tại" (I-20), "phải an toàn cho người" (I-16), lặp tên chức danh (I-04), "được dự báo trở thành bão số 7" (I-16).
- **Hướng:** 30B là ứng viên số một làm bộ não chung cho cả ba trang. Chưa đổi mặc định: phải qua một lần xác nhận trên đề mới, mốc ghi trước.
- **So với phỏng đoán:** 8B thấp hơn 14B: đúng. 8B và 30B chênh đủ rõ (45%): đúng. 30B bị trả về không nhiều hơn 14B: đúng.

## QĐ-105 (30/12/2026, 14:05, viết TRƯỚC khi đo): chuyển trọng tâm sang 30B, và lần đo xác nhận 30B với 8B
- **Quyết định của anh Lâm (30/12, 13:50):** chuyển trọng tâm từ 14B sang 30B, vẫn làm trên phần cứng hiện có (MacBook Pro M1 Max 32 GB). Huấn luyện mô hình lớn trên máy yếu là chỗ nghẽn chung của thời kỳ này, dự án nhận việc tìm cách gỡ. 14B lùi xuống làm phương án cho máy yếu hơn. Thay cho hai mục tiêu song song ở QĐ-73.
- **Đính chính điều đã nói với anh Lâm lúc 13:49:** "Trang Hỏi chung hiện chạy bản 8B" là sai. Lệnh mở trợ lý trên máy anh (`scripts/chay_tro_ly_mac.sh`) dùng 30B lần 3 (B7) từ ngày 24/12. Bản 8B là mô hình của Bàn soạn thảo (bản công khai) và là mô hình dùng trong các lần đo từ QĐ-99 tới QĐ-103. Vì vậy lần đo này trả lời: cái đang mở trên máy (30B) có đáng là bản chính thức cho cả ba trang không, nhất là trang soạn văn bản, chỗ trước nay mới đo bằng 8B.
- **Sửa phần mềm trước khi đo, trước khi có đề mới** (chỉnh trên các đề đã đọc và ví dụ tự đặt): phép so ý nhận lại "(ở tỉnh X)" thành "tại tỉnh X", "các tỉnh, thành phố trực thuộc trung ương", "Các Bộ: A, B", "tập trung chỉ đạo" thành "chỉ đạo"; không nhận câu lặp cụm, câu gãy, tự thêm "dự kiến", "được dự báo". Khung văn bản cấp dưới theo Phụ lục I Nghị định 30/2020/NĐ-CP: xã, phường ghi tên không kèm tỉnh, địa danh là tên xã; Sở không lặp tên tỉnh; thông báo số "…/TB-SYT" không ghi "Lưu: VT, SYT"; thông báo của Ủy ban lấy nơi nhận từ các sở, ủy ban có tên trong bài. Kiểm tự động 572 đạt, 0 hỏng. Phần mềm đóng băng từ lần đẩy lên kho này tới khi đo xong.
- **Đề mới:** (1) 24 đề soạn văn bản J: 19 đề viết từ văn bản thật của tỉnh Thái Bình, Hưng Yên, Thái Nguyên chưa từng làm đề (chọn máy, hạt 105: 9 công văn, 7 thông báo, 3 công điện; 14 của cấp tỉnh, 5 của cấp sở), 5 đề cấp xã do AI tự đặt tình huống vì kho không có văn bản cấp xã. Người viết đề là AI khác, người sửa phần mềm không đọc trước khi đo. (2) 105 câu hỏi chung khó hơn (`m105/de_hoi_chung.jsonl`, SHA-256 `0e3fa7d22b0a282d267e19a741d5a111d39e4d562a5264cb7fab07cbf9872edf`): 20 toán nhiều bước, 47 kiến thức, 12 đời sống, 26 đọc hiểu và chữ nghĩa, do người sửa phần mềm soạn, đáp án toán tính bằng máy. (3) Đề luật m20 có sẵn, 92 câu, 30B đã có điểm từ QĐ-70, nay cho 8B v1.1 làm.
- **Hai bên:** 30B (soạn: gốc Qwen3-30B-A3B-Instruct-2507; hỏi luật: phần huấn luyện B7) và 8B (soạn, hỏi chung: gốc Qwen3-8B; hỏi luật: v1.1). Cùng phần mềm, cùng phiếu.
- **Mốc, đạt cả năm thì 30B thành bản chính thức cho cả ba trang:**
  1. Soạn từ phiếu, hai AI đọc mù, tính riêng từng người: bài có lỗi nặng của 30B không quá 2/24 và không nhiều hơn 8B; 30B thua không quá 9/24.
  2. Đọc đề thành phiếu (chưa ai sửa), AI so mù từng cặp: số đề phiếu 30B kém hơn không vượt số đề phiếu 30B tốt hơn.
  3. Hỏi chung: 30B đúng nhiều hơn, kiểm dấu theo cặp p < 0,05.
  4. Hỏi luật: 30B đúng không ít hơn 8B, không có câu né hoặc sai nặng về chủ quyền.
  5. Máy: thời gian soạn trung vị của 30B không quá 1,5 lần 8B, chạy hết không treo, không tràn bộ nhớ.
- **Phỏng đoán ghi trước:** mốc 1 đạt 55%, mốc 2 đạt 75%, mốc 3 đạt 80%, mốc 4 đạt 90%, mốc 5 đạt 90%, cả năm 35%.
- **Bộ J đã khóa** (30/12, 14:12, trước khi chạy): 24 đề, SHA-256 `afd38c3ea79c12a070ecdc04efbf3a3d048b58019398c1774a888d5d49e4944d`. Mới chỉ kiểm bằng máy, chưa đọc. Sửa tên cơ quan ở 4 đề vì trường dữ liệu trong kho ghi sai (J-05 là của tỉnh Thái Bình; J-08, J-13, J-14 là Ban Chỉ huy Phòng, chống thiên tai và Tìm kiếm cứu nạn). Đếm lại: 9 đề từ công văn thật cộng 3 công văn cấp xã, 7 thông báo thật cộng 2 thông báo cấp xã, 3 công điện.
- **Mốc 3 và 4, kết quả (30/12):** hỏi chung 105 câu: 30B đúng 90, 8B đúng 64 (chỉ 30B đúng 29 câu, chỉ 8B đúng 3, p < 0,001): đạt. Hỏi luật m20, 92 câu: 30B 89, 8B v1.1 45, không câu nào né hoặc sai nặng về chủ quyền: đạt. Công bằng mà nói, phần huấn luyện B7 của 30B đã học loại câu này, v1.1 thì chưa.
- **Mốc 2 và 1 bị vướng (30/12, 14:50):** 24 phiếu chia hai nhóm cho hai AI so mù và chốt. AI nhóm A đọc xong 12 đề, đến lúc viết kết quả thì bị bộ lọc an toàn chặn, kèm yêu cầu không viết lại nội dung ấy. Không có kết quả nào của nhóm A. Không giao lại nhóm A cho AI khác, không tự làm thay, không dò xem chỗ nào bị chặn để tránh. Nhóm B chạy độc lập từ trước, vẫn để chạy. Mốc 1, 2 đã ghi cho 24 đề, nên chỉ có nhóm B thì **chưa đủ điều kiện kết luận theo mốc**, kết quả nhóm B nếu có chỉ là một phần. Chờ anh Lâm quyết.
- **Nhóm B, so mù phiếu máy đọc (một phần, 12 đề):** phiếu 30B cần sửa ít hơn ở 7 đề (5 rõ), 8B ở 5 đề (1 rõ). **Điều đáng lo hơn là cả hai còn sai nhiều:** AI ghi 50 lỗi trên 12 phiếu của 30B, 54 lỗi của 8B, khoảng 4 lỗi mỗi phiếu: sót việc, lời dặn lọt vào nội dung, bung sai chữ tắt (CT thành Bộ Công Thương), lẫn nơi gửi với nơi nhận. Đọc đề thành phiếu là khâu yếu nhất hiện nay, không phải khâu viết câu.
- **Soạn 12 đề nhóm B** (SHA-256 phiếu đã chốt `8dfb22c5bf7588610d11f3ab8691ecdb821c759949f16b0dfe8a4fec23c53a16`): cho chạy vì phần này cần cho cả hai cách đi tiếp. 12 đề nhóm A không chạy.
- **Kết quả soạn, nhóm B (30/12, 15:02, 12 đề, một phần của phép đo, không đủ để kết luận theo mốc 24 đề):** hai AI đọc mù chọn bài 30B ở 5 và 6 đề, chọn 8B ở 2 và 1, ngang nhau 5 và 5 (3 cặp giống hệt từng chữ). Bài có lỗi nặng: mỗi bên 1, cùng một lỗi ở J-08 ("phải vận hành được ngay" thành "vận hành ngay"). Thời gian mỗi bài: trung bình 17,8 giây (30B) và 20,0 giây (8B), trung vị 17,7 và 12,5 (gấp 1,4). Hai cặp chênh rõ: J-22 8B viết "Kênh … đầu tư 780 triệu đồng" cho khoản xin hỗ trợ; J-20 30B bỏ mất việc trưởng thôn ghi lại hộ vắng. Số liệu và mã khóa: `ket_qua/qd105/`; bản nháp và đề chưa đăng vì chưa soát tên người.
- **Sửa phần mềm sau khi đọc nhóm B** (chưa đo lại): công điện của cơ quan tên dài mất dòng "… điện:" và lặp câu dẫn; "VPCP: Văn phòng Chính phủ" trong nơi nhận của tỉnh; nhãn "Phần 1." gõ sẵn; thiếu câu dẫn khi phiếu có bối cảnh mà bỏ trống ô "Ai có ý kiến" (gửi lên cấp trên thì không thêm); chữ tắt CT, BTC, NK ở văn bản cấp tỉnh; phép so ý bắt thêm bốn kiểu sai vừa thấy. Kiểm tự động 578 đạt, 0 hỏng.
- **Nơi cần dạy mô hình nhất là đọc đề thành phiếu:** trong 50 lỗi trên 12 phiếu của 30B, nhóm gặp ở gần như mọi đề là lời dặn riêng lọt vào nội dung; rồi tới sai nơi gửi, nơi nhận, người ký; rồi sót việc, sót số liệu.

## QĐ-106 (30/12/2026, 15:50): dạy 30B đọc lời giao việc thành phiếu, dữ liệu đi ngược từ văn bản thật
- **Anh Lâm đồng ý (15:44):** dừng QĐ-105 ở 12 đề nhóm B, 12 đề nhóm A bỏ hẳn; làm phần mềm tạo dữ liệu dạy 30B đọc đề, chạy thử 100 đề trước.
- **Vì sao:** đọc đề thành phiếu sai khoảng 4 chỗ mỗi phiếu ở cả 30B lẫn 8B, là khâu yếu nhất (QĐ-105).
- **Cách làm:** (1) phần mềm tách văn bản hành chính thật thành phiếu (`scripts/m26_nguon.py`, tất định): phiếu là đáp án; (2) 30B gốc trên máy Mac viết từng dòng phiếu thành lời người bận, và viết mấy câu dặn riêng theo loại cho trước (`scripts/m26_viet.py`, `scripts/m26_loi_dan.py`); (3) phần mềm ghép thành lời giao việc nên biết chắc từng mẩu là nội dung, lời dặn, nơi gửi hay lẫn, rồi dựng đáp án đúng khuôn năm câu hỏi mà trợ lý đang hỏi mô hình (`scripts/m26_ghep.py`).
- **Đáp án không do mô hình nào viết:** là nhãn và phần chép nguyên chữ do phần mềm tự biết. Không dùng câu trả lời của AI đám mây làm đáp án. Các loại lời dặn (đầu vào) do AI soạn danh mục, 30B trên máy diễn đạt.
- **Không lẫn đề kiểm:** bỏ mọi văn bản đã làm đề kiểm; giữ riêng 239 văn bản (`m26/giu_rieng.json`, chọn máy, hạt 106: 70 cấp tỉnh, 150 trung ương, 19 của bộ J) cho lần đo sau.
- **Nguồn:** 4.282 công văn, thông báo, công điện trong kho v4; tách chắc được 1.385.
- **Mốc của lần thử 100 đề, ghi trước:** (a) ít nhất 80/100 đề ghép được, mọi mẩu biết chắc nhãn; (b) khi thay mô hình bằng đáp án, phần mềm lắp ra phiếu đủ ít nhất 95% dòng nội dung và không lọt lời dặn nào; (c) đọc 20 đề: ít nhất 15 đề giống lời giao việc của người thật. Không đạt thì sửa cách làm, chưa làm đủ bộ, chưa huấn luyện.
- **Đã viết phần ghép và phần kiểm** (`scripts/m26_ghep.py`, `scripts/m26_kiem.py`), thử với bản thô giả (chưa có câu của mô hình): 99/100 đề ghép được; khi mọi câu hỏi được trả lời đúng hoàn toàn thì phần mềm đưa 99,0% mẩu nội dung vào phiếu và không lọt lời dặn nào (0/661). Nghĩa là lỗi đọc đề hiện nay chủ yếu do mô hình xếp nhãn sai, không phải do phần mềm lắp, nên dạy mô hình đúng việc xếp nhãn là đúng chỗ.
- **Thử lần 1 (15:49 đến 16:25), 75 đề xem trước: chưa đạt.** (a) ghép được 63/75 (84%): đạt; (b) 98,8% nội dung vào phiếu, lọt 1/421 lời dặn: hụt vế "không lọt"; (c) đọc 6 đề thì thấy hai lỗi hỏng nhãn: 30B hay buột thêm câu nhắc vào cuối dòng nội dung ("coi chừng sót, cho xong nhé"), và chữ rác của con dấu, khối ký, câu kết lọt vào nội dung; lời dặn thì chung chung, ít nhắc tới nội dung của bài, khác các đề kiểm. Không đọc tiếp, sửa cách làm.
- **Sửa cho lần 2:** cắt câu nhắc ở đuôi dòng nội dung, dòng nào còn thì bỏ; lọc chữ rác, câu kết, khối ký; thêm 14 loại lời dặn có nhắc tới cơ quan, con số, ý của chính bài (dễ nhầm với nội dung nhất) và 6 loại nói chuyển đoạn, kể chuyện họp; bỏ đòi hỏi dòng viết ngược phải khớp số với văn bản gốc, vì đáp án là nhãn và chữ chép từ chính lời giao việc.
- **Lần 2, xem trước 26 đề (16:30):** 26/26 đề ghép được, 171/171 mẩu nội dung vào phiếu, 0/192 lời dặn riêng dòng bị lọt. Nhưng khi kiểm thêm mẩu lẫn (nội dung kèm một câu nói thêm ở đuôi) thì 5/21 mẩu bị lọt đuôi ("…, chắc em cũng biết rồi") **dù mọi câu trả lời đều đúng**: phần mềm coi phần chép dài hơn 90% câu là "cả câu" nên bỏ qua câu trả lời đúng. Phép kiểm cũ không đếm loại này; đã thêm vào `m26_kiem.py`.
- **Sửa phần mềm (ngoại lệ của việc ngừng sửa phần đọc đề từ QĐ-97, có lý do):** đây không phải thêm mẫu câu để khớp đề, mà là phần mềm không chịu theo câu trả lời đúng của mô hình; không sửa thì dạy mô hình cũng vô ích ở chỗ này. Chỉ đổi khi mô hình nói mẩu ấy LẪN và phần chép là một đoạn liền trong câu, thừa từ 3 chữ. Chạy lại nhật ký của 12 đề nhóm B (cả 8B và 30B): không phiếu nào đổi. Sau sửa: 0/21 mẩu lẫn lọt; `kiem.py` 580 đạt, 0 hỏng.
- **Thêm mốc (d), ghi trước khi đo:** cho 30B gốc đọc chính 100 đề ghép này rồi chấm máy (`scripts/m26_cham.py`: ý mất, lời dặn lọt, ý nhầm phần, ô sai). Phải sai trung bình **ít nhất 1,5 lỗi mỗi phiếu** và **không quá nửa số phiếu sạch lỗi**. Nếu 30B gốc đã đọc gần đúng hết thì đề ghép dễ hơn đời thật, dạy bằng nó không sửa được khoảng 4 lỗi mỗi phiếu đã thấy ở QĐ-105: khi đó làm đề khó hơn, không huấn luyện.
- **Lần 2 đủ 100 đề (16:46):** (a) **99/100** đề ghép được: đạt. (b) **99,2%** mẩu nội dung vào phiếu (758/764; 6 mẩu còn thiếu là câu "họp ngày…, ai chủ trì", phần mềm ghi người chủ trì ở chỗ khác), lời dặn lọt **0/750**, mẩu lẫn lọt **0/97**, sau khi sửa thêm hai chỗ phần mềm không theo câu trả lời đúng ("Gửi bản thảo trước 17 giờ" bị coi là việc giao; phần chép đúng bị bỏ khi trong câu có chữ giống lời dặn): đạt. Nhật ký 12 đề nhóm B: 24/24 bản đọc không đổi. `kiem.py` 581 đạt. Đáp án người kết luận trong thông báo nay lấy cả người chủ trì họp.
- **Mốc (c) của lần 2: chưa đạt.** Đọc 20 đề chọn máy (hạt 2020), AI đọc, không phải người: 14/20 giống lời giao việc thật. Sáu đề hỏng vì: lời dặn chọi nhau trong một đề (đưa lên đầu rồi lại để cuối), cụm chữ trích dở dang, mô hình tự chế chữ tắt đến mức không đọc được, chữ rác của máy quét, khối ký lọt vào nơi nhận. Thêm một chỗ lệch hệ thống: lời dặn chiếm nửa số mẩu, đề thật chỉ khoảng một phần năm đến một phần ba; dạy bằng đề như vậy mô hình dễ bỏ nhầm nội dung.
- **Mốc (d), xem trước 7 đề:** 30B gốc sai 5,0 lỗi mỗi phiếu, nhãn đúng 76%, câu "cần hay không" đúng 62%; lỗi nhiều nhất là giữ lời dặn làm nội dung. Đề ghép không dễ hơn đề thật.
- **Sửa cho lần 3:** lời dặn tính theo số ý (trung bình 30% số mẩu); nhóm lời dặn chọi nhau chỉ lấy một; danh mục từ 41 lên 122 loại (AI soạn danh mục, chỉ là đầu vào); cụm trích phải là cụm danh từ trọn; tên cơ quan do phần mềm viết tắt theo bảng, mô hình không tự chế; bỏ dòng có chữ hiếm gặp trong cả kho (lỗi máy quét); bớt văn bản quá ngắn (833 văn bản từ 4 ý trở lên, 300 văn bản ngắn). Mốc (a) đến (d) giữ nguyên.
- **Mốc (d) của lần 2, đủ 99 đề (17:06): đạt.** 30B gốc sai trung bình 5,01 lỗi mỗi phiếu, 4/99 phiếu sạch lỗi. Nhãn đúng 81,8%, câu "cần hay không" đúng 64,9%. 384/496 lỗi là giữ lời dặn riêng làm nội dung. Số liệu: `ket_qua/qd106/lan2_30b_goc.json`. Đây là đề ghép có nhiều lời dặn hơn đề thật nên con số 5,01 không phải tỉ lệ lỗi ngoài đời; dùng để so trước và sau khi học trên cùng một loại đề.
- **Lần 3 (hạt m26c, 100 đề, viết xong 17:29):** (a) **99/100** đề ghép được (bản ghép chạy trên Mac 91; sau đó nới một chỗ: dòng mô hình chép y nguyên không còn bị tính là hỏng, vì người thật cũng hay dán nguyên câu): đạt. (b) **99,9%** mẩu nội dung vào phiếu (837/838), lời dặn lọt **0/358**, mẩu lẫn lọt **0/118**: đạt. (c) đọc 20 đề chọn máy (hạt 2021): **17/20** giống lời giao việc thật (AI đọc, là chính người viết phần mềm, không phải người và không độc lập): đạt; ba đề hỏng vì chữ rác ở nơi nhận, dòng quét cụt, chữ quét sai còn sót, đã thêm bộ lọc. (d) xem trước 16 phiếu: 30B gốc sai 2,9 lỗi mỗi phiếu, không phiếu nào sạch lỗi: đang đạt, chờ đủ 91 phiếu. Lời dặn nay chiếm 29% số mẩu.
- **Xếp việc viết ngược nốt 1.037 đề** (762 văn bản từ 4 ý trở lên, 275 văn bản ngắn; hạt m26c, `m26_du.jsonl` mã ac939fdb…), khoảng 4 giờ rưỡi. Bộ học = 100 đề lần 3 + bộ này. Đề lần 1, lần 2 không dùng để học.

## QĐ-107 (30/12/2026, 17:50): huấn luyện B11, phần học riêng cho việc đọc lời giao việc của 30B; mốc ghi trước khi học
- **Học gì:** chỉ năm câu hỏi mà trợ lý hỏi mô hình khi đọc lời giao việc (xếp nhãn, cần hay không, chép phần nội dung, chép các ô, nơi gửi và người ký). Từ mô hình 30B gốc, cấu hình như B10 (hạng 16 phần chú ý, hạng 2 mỗi chuyên gia, 16 lớp cuối), 12 chặng. Phần học này chỉ bật khi đọc lời giao việc; hỏi chung, hỏi luật, viết lại câu vẫn dùng như cũ nên không bị ảnh hưởng.
- **Dữ liệu:** 100 đề lần 3 + 1.037 đề, ước khoảng 4.200 cặp hỏi đáp; tập kiểm trong lúc học lấy theo văn bản (4%). Đo tốc độ từ B10 (6,6 giây một bước với bài dài gấp hơn hai lần): ước **khoảng 4 giờ**.
- **Đề kiểm chấm máy:** 60 văn bản lấy từ phần giữ riêng (`m26/kiem_may.json`: 24 cấp tỉnh, 36 trung ương), viết ngược bằng cùng cách, hạt khác (m26k). Phần giữ riêng còn lại để làm đề do AI khác viết tay theo vai.
- **Mốc:**
  1. Trên 60 đề chấm máy, B11 sai mỗi phiếu **không quá một nửa** 30B gốc, so theo cặp p < 0,05.
  2. **Không đổi lỗi lấy lỗi:** số ý nội dung bị mất của B11 không nhiều hơn 30B gốc và không quá 0,3 ý mỗi phiếu. Mất nội dung nặng hơn lọt lời dặn, vì người dùng khó thấy.
  3. Đọc được mọi đề (không đề nào trả lời hỏng khuôn).
  4. Trên ít nhất 20 đề mới do AI khác đóng vai viết (không qua phần mềm ghép), người đọc AI không biết bản nào của mô hình nào: B11 ít lỗi hơn **ít nhất một phần ba**. Đây là mốc quyết định, vì đề ghép cùng khuôn với bài học nên mốc 1 dễ đạt hơn đời thật.
- **Phỏng đoán ghi trước (Claude):** mốc 1: 85%; mốc 2: 60%; mốc 3: 90%; mốc 4: 50%.
- **Đạt cả bốn** thì đưa B11 vào trợ lý. Hụt mốc 4 mà đạt mốc 1 nghĩa là học thuộc khuôn đề ghép: khi đó sửa dữ liệu, không đưa vào.
- **Giới hạn đã biết:** thông báo tuần của tỉnh Thái Bình có khuôn giống nhau giữa phần học và phần kiểm; lời dặn và các vai người giao việc do AI soạn; chưa có ghi chép giao việc thật nào của cơ quan.
- **Mốc (d) của lần 3, đủ 91 phiếu (17:44): đạt.** 30B gốc sai trung bình 2,87 lỗi mỗi phiếu, 7/91 phiếu sạch lỗi; nhãn đúng 80,8%, câu "cần hay không" 71,9%. Lỗi: lời dặn lọt 149, nhầm phần 30, mất ý 17, các ô 65. Số liệu: `ket_qua/qd106/lan3_30b_goc.json`. Lần 3 đạt cả bốn mốc.
- **18:02, máy Mac chậm hẳn:** việc 60 bắt đầu 17:45 chỉ viết được khoảng 48 chữ mỗi giây, hai lần trước là 170 đến 175. Ước cũ (4 giờ rưỡi) cũng thấp vì đề của bộ này dài hơn: đúng ra khoảng 5 giờ rưỡi khi máy chạy hết sức. Chưa biết vì sao chậm (có thể do chế độ tiết kiệm pin, rút sạc hoặc ứng dụng nặng khác), từ xa không xem được.
- **18:43: vẫn chậm** (54/1.037 đề sau 57 phút, 25 đến 48 chữ mỗi giây). Danh sách ứng dụng đang mở (chỉ xem tên): Terminal, ChatGPT (Codex), Cài đặt hệ thống, Finder; không thấy Blender. Đề nghị anh Lâm khởi động lại máy rồi dán lại lệnh vòng việc.
- **Đổi cỡ bộ học từ 1.137 xuống 800 đề, ghi trước khi học** (700 đề hạt m26c của bộ lớn, tính cả đề đã viết, cộng 100 đề lần 3): đủ khoảng 3.000 cặp hỏi đáp, nhiều gấp đôi số bài của B10, và học được trong một đêm. Mốc QĐ-107 giữ nguyên. Thứ tự: làm 60 đề kiểm trước, rồi viết nốt bài học. Đề nào đã viết ở việc 60 thì không viết lại.
- **21:18, anh Lâm yêu cầu dừng việc đang chạy** vì máy đang bận nhiều việc nặng, đêm máy rảnh thì làm tiếp. Vậy nguyên nhân chậm từ 17:45 là máy bận. Cả đêm gộp thành một việc chạy hết, không cần ai trông (`scripts/m26_dem.py`): 60 đề kiểm → 30B gốc đọc → viết nốt bài học → ghép và kiểm máy, không qua thì dừng không huấn luyện → huấn luyện B11 → B11 đọc đề kiểm → chấm. Bị ngắt thì gọi lại làm tiếp chỗ dở. Đã chạy thử trọn đường bằng mô hình giả.
- **Cỡ bộ học cho vừa một đêm:** tới 600 đề của bộ lớn cộng 100 đề lần 3, hoặc hết 3 giờ dành cho việc viết; dưới 400 đề thì không huấn luyện. Ghi trước khi học; mốc QĐ-107 giữ nguyên.
- Sửa một lỗi tìm thấy khi rà: kịch bản huấn luyện tự chặn mình vì thấy vòng việc đang mở.
- **Việc đêm bắt đầu lúc 18:26 ngày 31/12** (anh Lâm dán lệnh, máy đã nhanh lại). 60 đề kiểm: ghép được 55, nội dung vào phiếu 99,7%, không lọt lời dặn. **30B gốc trên 55 đề kiểm: 2,49 lỗi mỗi phiếu, 10/55 phiếu sạch lỗi** (`ket_qua/qd107/kiem_30b_goc.json`; mã đề a00f4e1d…). Vậy mốc 1 là B11 không quá 1,24 lỗi mỗi phiếu; đây là số ghi trước khi B11 học.

## QĐ-108 (31/12/2026): ảnh trình bày phần hỏi đáp, và hai việc tìm thấy khi làm ảnh
- **Yêu cầu của anh Lâm:** ảnh sản phẩm khi hỏi đáp: luật, vụ khó, chủ quyền Hoàng Sa, Trường Sa, câu hỏi chung, khoa học, toán.
- **Cách làm:** máy Mac đang bận nên không chạy mô hình. `scripts/anh_hoi_dap.py` mở đúng trang của trợ lý, đưa lại câu trả lời đã ghi lúc đo; phần tra kho luật, soát trích dẫn, kiểm phép tính, chia di sản chạy thật. Năm vụ việc dựng lại trùng từng chữ với bản đã ghi. Mỗi ảnh có dải chữ ghi mô hình nào, ngày nào, không phải quay trực tiếp. Câu được chọn là câu trả lời đúng: ảnh minh họa, không phải thước đo.
- **Lỗi hiển thị đã sửa:** công thức mô hình viết kiểu LaTeX hiện nguyên mã trên trang Hỏi chung; danh sách đánh số bị mất số. Nay trang tự đổi thành phân số, ký hiệu, giữ số thứ tự, không dùng thư viện ngoài.
- **Hạn chế thấy khi đọc lại câu trả lời để chọn ảnh:** cách chấm 105 câu hỏi chung chỉ xét đáp án chính, nên câu được tính đúng vẫn có chi tiết kèm theo sai: Việt Nam vào ASEAN năm 1995 (đúng) nhưng ghi "thành viên thứ 10" (thật ra thứ 7); Phạm Tuân bay năm 1980 (đúng) nhưng ghi ngày 24/3 và tàu Soyuz TM-6 (thật ra 23/7, Soyuz 37); năm 1789 (đúng) nhưng dẫn Đại Việt sử ký toàn thư, sách chép tới 1675. Con số 90/105 vì vậy là mức trên của độ tin cậy. Việc cần làm: câu lệnh Hỏi chung đừng bắt "thử lại" ở câu không phải tính toán, và dạy mô hình không kể thêm điều không chắc.
- **Bản ảnh thứ hai, theo khung màn hình MacBook Pro 16 inch (anh Lâm yêu cầu lúc 19:08):** `scripts/anh_man_hinh_mac.py`, 3456 × 2234 điểm ảnh, bố cục máy tính, câu dài chụp nhiều màn khi cuộn, khung bên phải mở nguyên văn điều luật đang nhắc. Khung cửa sổ là hình vẽ trung tính, không đồng hồ, vẫn có dải chữ ghi nguồn câu trả lời. Khi làm, sửa thêm trên trang: chữ mờ dần ở mép trên và mép dưới vùng cuộn, không còn dòng chữ bị ô nhập cắt ngang.
- **Bản ảnh thứ ba (anh Lâm yêu cầu lúc 19:35):** toàn màn hình, bỏ khung cửa sổ và bỏ dải chú giải; thêm ba ảnh lúc trợ lý đang trả lời (câu đã ghi đưa ra dần qua đúng đường tiến độ của trợ lý). Nguồn từng câu trả lời ghi ở đây thay cho dải chữ: chủ quyền là 30B có phần huấn luyện B7 (24/12), vụ việc là 30B gốc cùng phần mềm (27/12), hỏi chung là 30B gốc (30/12).
- **QĐ-107, dữ liệu đã chốt 20:58 ngày 31/12:** 600 bài viết ngược, ghép được 596, cộng 99 bài lần ba thành 695 đề; nội dung vào phiếu 99,2% và 99,9%; lời dặn lọt 5/2.212 (0,2%) và 0/358, đều trong mức đã đặt. Bài học: 2.578 dòng học, 60 dòng kiểm (mã học aa399e1e…). Huấn luyện B11 bắt đầu 20:58; phần 1 và 2 trên 12 xong lúc 21:09 và 21:21, loss 0,205 xuống 0,040, đỉnh bộ nhớ 20,95 GB.
- **B11 học xong 23:33 ngày 31/12 (2 giờ 35 phút, 12/12 phần, không lần nào phải chạy lại, đỉnh 21,01 GB), chấm xong 23:44.** Trên 55 đề kiểm: 30B gốc 2,49 lỗi mỗi phiếu, 10/55 phiếu sạch; **B11 0,15 lỗi mỗi phiếu, 48/55 phiếu sạch**. Theo cặp: B11 hơn 45 đề, bằng 9, kém 1; p < 0,001 (hoán vị dấu 20.000 lần). Nhãn đúng 96,8%, "cần hay không" 99,7% (gốc 69,7%). Tôi chấm lại từ nhật ký, trùng bản máy Mac chấm (`ket_qua/qd107/kiem_b11.json`).
  - **Mốc 1 đạt** (0,15 so với mức 1,24). **Mốc 2 đạt** (mất ý 2 so với 9 của bản gốc; 0,04 mỗi phiếu so với mức 0,3). **Mốc 3 đạt** (55/55).
  - **Chưa đưa vào trợ lý: mốc 4 mới là mốc quyết định.** Lý do nghi ngờ đã đo được: không văn bản nào trùng giữa phần học và phần kiểm, nhưng lời dặn thì cùng khuôn. Trong 221 lời dặn, lời chào của đề kiểm, 26 câu có nguyên văn trong bài học, 56 câu giống từ 0,8 trở lên, 115 câu giống từ 0,6 trở lên. Điểm 0,15 vì vậy cao hơn khả năng thật với đề do người khác viết.

## QĐ-109 (01/01/2027, 00:04, viết TRƯỚC khi có đề và trước khi đo): cách làm mốc 4 của QĐ-107
- **Đề:** 24 lời giao việc mới (L-01 đến L-24): 19 đề từ văn bản thật thuộc phần giữ riêng chưa dùng vào việc gì (chọn máy, hạt 109: 9 công văn, 6 thông báo, 4 công điện; 10 trung ương, 9 cấp tỉnh; tối đa 1 thông báo tuần), 5 đề cấp xã do AI tự đặt tình huống. Hai AI khác nhau viết, không thấy bài học của B11, không thấy cách ghép đề, mỗi đề một kiểu người viết. Tôi không đọc đề trước khi đo xong; chỉ kiểm bằng máy (đủ trường, đủ số đề, che thông tin cá nhân).
- **Đo:** 30B gốc và B11 cùng đọc 24 đề trên máy Mac, cùng phần mềm. Mỗi đề ra hai phiếu, đảo ngẫu nhiên thành X, Y. Hai AI đọc mù, làm riêng, mỗi người chấm cả 24 đề (thứ tự X, Y của hai người khác nhau), ghi từng lỗi của từng phiếu kèm trích chữ.
- **Mốc 4 đạt khi đủ cả hai, tính riêng từng người chấm:** (a) tổng số lỗi của B11 không quá hai phần ba của bản gốc; (b) số lỗi nặng (sai hoặc bịa, thiếu nội dung) của B11 không nhiều hơn bản gốc. Hai người chấm kết luận trái nhau thì tính là không đạt.
- **Phỏng đoán ghi trước:** (a) 65%, (b) 65%, cả hai 55%. Nâng nhẹ so với 50% ở QĐ-107 vì mốc 1 vượt xa, nhưng đề ghép và bài học cùng khuôn lời dặn.
- Người viết và người chấm đều là AI, mô phỏng, không phải người thật.
- **Cách đếm của QĐ-109, ghi trước khi có đề:** người chấm ghi lỗi theo năm loại (1 sai hoặc bịa, 2 thiếu nội dung kể cả bị xếp nhầm vào lời dặn, 3 lời dặn lọt vào, 4 sai ô, 5 xếp chỗ). Tổng ở điều (a) là loại 1 đến 4; loại 5 chỉ ghi lại. "Nặng" ở điều (b) là loại 1 và 2. Người chấm không thấy cảnh báo của phần mềm. Đếm bằng `scripts/qd109_mu.py`.
- **Bộ L đã khóa (01/01/2027, 00:13, trước khi chạy):** 24 đề, 12 công văn, 8 thông báo, 4 công điện, dài 624 đến 4.114 chữ cái, SHA-256 `c233ee29693883d18af0e9ffac972aed614a79f423caccd6434ac642b98c8247`. Mới kiểm bằng máy, chưa đọc. Sửa tên tỉnh ở trường cơ quan của L-04 và L-10 (người viết đề báo văn bản là của Thái Bình, tôi ghi nhầm Hưng Yên). Không mẩu nào trong 570 mẩu của 24 đề giống lời dặn đã học từ 0,6 trở lên (ở đề ghép là hơn một nửa), nên lần này không còn chuyện thuộc khuôn câu.
- **Đọc xong 24 đề (00:12 đến 00:26):** cả hai mô hình đọc được đủ 24 đề. Phiếu đã trộn ngẫu nhiên X, Y, mỗi người chấm một cách trộn; khóa để ngoài thư mục của người chấm.
- **Kết quả mốc 4 (01/01/2027, 00:33): KHÔNG ĐẠT, B11 không đưa vào trợ lý.** 24 đề mới, hai AI chấm mù, làm riêng, cùng một kết luận (`ket_qua/qd109/kq_moc4.json`):

| | Người chấm 1: gốc → B11 | Người chấm 2: gốc → B11 | Mốc |
|---|---|---|---|
| Tổng lỗi (loại 1–4) | 148 → 128 (bớt 14%) | 163 → 139 (bớt 15%) | bớt ít nhất 33% |
| Lỗi nặng (sai, thiếu) | 36 → 71 | 32 → 66 | không nhiều hơn |
| Lời dặn lọt vào | 75 → 21 | 94 → 35 | |
| Thiếu nội dung | 19 → 55 | 21 → 54 | |
| Phiếu nào cần sửa ít hơn (gốc / B11 / ngang) | 12 / 11 / 1 | 14 / 10 / 0 | |

  - **Vì sao:** B11 học được cách bỏ lời dặn nhưng bỏ quá tay. Trong 570 mẩu có 93 mẩu bản gốc giữ mà B11 bỏ; chừng 55 mẩu là lời dặn thật, chừng 35 mẩu là nội dung (số liệu, mốc thời gian, việc phải làm viết bằng giọng thân mật). Tỉ lệ mẩu bị coi là lời dặn: gốc 16%, B11 32%. Trong bài học, nội dung luôn viết ngược từ văn bản nên nghiêm, lời dặn thì thân mật; B11 học luôn đường tắt "giọng thân mật là lời dặn". Đề ghép có cùng đường tắt nên mốc 1 không phát hiện được. Đúng điều QĐ-107 đã lường: hụt mốc 4 mà đạt mốc 1 là thuộc khuôn.
  - **Phỏng đoán của tôi (55%) sai.** Điểm 0,15 trên đề ghép không nói gì về đề thật; từ nay không báo điểm đề ghép như dấu hiệu tiến bộ khi chưa kèm điểm trên đề do người viết khác.
  - **Phát hiện quan trọng hơn: cả hai bản còn khoảng 6 lỗi mỗi phiếu trên loại đề này**, và chừng 37 lỗi ô (người ký, câu dẫn, cuộc họp, nơi nhận) giống nhau ở cả hai, cộng loạt lỗi bung chữ tắt do phần mềm chứ không do mô hình: CT (Chủ tịch) thành "Bộ Công Thương", SCT thành "Sự cần thiết", BCH thành "Ban Chấp hành", P. (Phòng) thành "phường", QB thành "quỹ bảo". Sửa được bằng phần mềm, không cần huấn luyện.
  - Hai người chấm là AI, mô phỏng, không phải người thật. Bộ L nay đã mở, từ đây chỉ dùng để sửa lỗi, không dùng để xác nhận.

## QĐ-110 (01/01/2027, 00:46): sửa phần mềm đọc lời giao việc, bước 1 sau khi B11 không đạt (anh Lâm đồng ý lúc 00:36)
- **Nguyên nhân tìm thấy:** ở phần lớn lỗi ô, 30B đã trả lời đúng (người ký "Đinh Vĩnh Thụy, Phó Trưởng ban", ngày họp 22/12/2021, đủ nơi nhận) nhưng phần mềm bỏ câu trả lời đó vì không khớp khuôn; các lỗi còn lại do bảng chữ tắt.
- **Sửa:** `tro_ly/bo_o.py` chạy sau khi dựng phiếu, điền nốt người ký (cả "ký thay", "KT.", "TL."), cuộc họp, người chủ trì, người dự, câu dẫn, nơi nhận, nơi gửi; chỉ nhận chữ có trong đề. Đề chỉ nói tên gọi thì ghi "… Tùng" và phiếu nhắc điền đủ họ tên. Bảng chữ tắt: SCT và các sở khác, CT đi với PCT, BCH theo cơ quan, "P. Kinh tế" là phòng, CQ, TTTU, "tỉnh QB" theo trích yếu. Bước này hỏng thì trợ lý dùng phiếu như cũ. Lời hỏi mô hình không đổi, nên phát lại được mọi nhật ký cũ.
- **Kiểm:** đối chiếu danh sách lỗi của người chấm 1 trên 24 đề L (phiếu 30B gốc): lỗi ô hết 33/37, lỗi chữ tắt và hiểu nhầm hết 13/17, tức khoảng 148 còn 102 lỗi mà không đổi mô hình. **Con số này lạc quan:** sửa trên chính bộ L, do tôi tự đối chiếu, chưa đo trên đề mới. Trên 52 đề cũ (J, H, I) xem từng chỗ thay đổi: lần đầu làm hỏng ba chỗ (đảo thứ tự người dự ở H-20, mất nơi nhận ở I-07 và J-20), đã sửa và rà lại bằng máy mọi chữ bị mất; còn lại các chỗ khác đi đều đúng hơn hoặc ngang. Trên 55 đề ghép, bốn ô cuộc họp có thêm người chủ trì, không ô nào kém đi. Kiểm tự động 596 đạt, 0 hỏng (thêm 15 phép).
- **Còn lại trên bộ L:** lời dặn lọt vào nội dung (75) và thiếu nội dung (19), là việc của mô hình; thuộc bước 2 và 3.

## QĐ-111 (01/01/2027, sáng, viết TRƯỚC khi có đề mới và trước khi đo): tô dòng nghi là lời dặn để người soạn xem, bước 2 sau khi B11 không đạt (anh Lâm đồng ý lúc 07:33)
- **Nguyên tắc:** 30B gốc vẫn quyết giữ hay bỏ. Phần tô chỉ nhắc người soạn, không tự bỏ câu nào; bấm một lần thì chuyển dòng sang "Lời dặn riêng", chữ không mất.
- **Ba nguồn để tô:** (a) mẫu câu có sẵn từ QĐ-98; (b) mẫu mới cho cụm chữ dựng bài dính vào nội dung ("Mở bài kể:", "(dài nhất)", "để mục một"), chỉ rõ cụm nào và cho xóa riêng cụm ấy; (c) **câu trả lời của chính mô hình gốc mà trước giờ phần mềm bỏ phí**: mẩu nó từng xếp vào lời dặn nhưng bước soát giữ lại. Nguồn (c) không tốn thêm giây nào. B11 là nguồn thứ tư, chưa bật, chờ đo.
- **Trên bộ L (đã mở, tôi tự gán nhãn từng câu, chỉ để dựng):** câu cả dòng là lời dặn được tô 38/63 → 53/63 (thêm B11: 59/63); câu có lẫn cụm dặn 11/35 → 35/35; tô nhầm 7 → 6 (thêm B11: 8). Con số 35/35 là do viết mẫu theo chính bộ này, trên đề mới chắc chắn thấp hơn.
- **Lỗi chữ tắt thấy thêm khi rà đề cũ, đã sửa:** "PTT" bị bung thành "phải tiếp tục" thay vì "Phó Thủ tướng" (8 trong 20 đề bộ I); "Phó TP" ở phòng ban thành "Phó thành phố".
- **Đo trên 24 đề mới (bộ N):** 19 đề từ văn bản thật trong 160 văn bản giữ riêng chưa dùng (chọn máy, hạt 111, cùng cơ cấu bộ L), 5 đề cấp xã AI tự đặt. Hai AI mới viết đề. 30B gốc và B11 đọc trên máy Mac. Hai AI đọc mù, làm riêng, xếp **từng câu** trên phiếu vào: lời dặn, lẫn, nội dung; họ không thấy chỗ nào được tô. Tôi không đọc đề trước khi có đủ hai bản chấm.
- **Mốc (phải đủ 1, 2, 3 mới giữ phần tô mới):**
  1. Câu cả hai người cùng xếp là lời dặn: được tô ít nhất **80%**.
  2. Câu cả hai người cùng cho là có lời dặn nhưng ít nhất một người xếp "lẫn": được tô ít nhất **50%**.
  3. Tô nhầm (được tô mà cả hai cùng xếp là nội dung): trung bình không quá **1 câu mỗi phiếu** và không quá **25%** số câu được tô.
  4. **B11 chỉ được đưa vào** nếu nâng mốc 1 thêm ít nhất **10 điểm phần trăm** mà tô nhầm thêm không quá 0,5 câu mỗi phiếu. Không đạt thì bỏ hẳn B11 khỏi kế hoạch trợ lý, chỉ giữ làm bài học huấn luyện.
- **Nhân bộ đề này đo lại QĐ-110 cho thật** (con số 148 → 102 là tôi tự chấm trên đề đã dùng để sửa): phần mềm trước QĐ-110 và phần mềm nay, cùng câu trả lời của 30B gốc, ra hai phiếu X, Y; hai người đọc mù đếm lỗi theo cách QĐ-109. **Mốc 5:** tổng lỗi loại 1 đến 4 giảm ít nhất 20% ở cả hai người chấm và lỗi nặng không tăng.
- **Phỏng đoán ghi trước:** mốc 1 60%, mốc 2 50%, mốc 3 80%, B11 được nhận 25%, mốc 5 75%.
- Người viết đề và người chấm đều là AI, mô phỏng, không phải người thật.
- **Bộ N đã khóa (01/01/2027, 07:50, trước khi chạy):** 24 đề, 12 công văn, 8 thông báo, 4 công điện, dài 471 đến 3.778 chữ cái, 655 mẩu, SHA-256 `f859f28b2ddaf51f14fbc14e4e3565f3e59303e76e78a3d92c50c009bd588e3d`. Mới kiểm bằng máy, tôi chưa đọc. Loại hai thông báo mời quan tâm (chữ quét hỏng, bộ L đã có loại này) và một công văn về ý kiến một đại biểu Quốc hội khỏi danh sách chọn, thay bằng văn bản kế tiếp. Không câu nào trùng bộ L.
- **Kết quả (01/01/2027, 08:05), 24 đề mới, 574 câu, hai AI đọc mù (`ket_qua/qd111/kq_to.json`, `kq_cap.json`). Hai người xếp giống hệt nhau 560/574 câu. Theo cách gộp đã ghi trước: 72 câu lời dặn, 40 câu lẫn, 449 câu nội dung, 13 câu hai người trái ý không tính:**

| | Cách tô cũ | Cách tô mới | Mới + B11 | Mốc |
|---|---|---|---|---|
| 1. Câu lời dặn được tô | 22/72 (31%) | 38/72 (**53%**) | 47/72 (65%) | 80%: **không đạt** |
| 2. Câu lẫn được tô | 19/40 | 21/40 (**53%**) | 22/40 | 50%: đạt |
| 3. Tô nhầm mỗi phiếu | 0,38 | **1,21** (30% số câu tô) | 1,21 | 1,0 và 25%: **không đạt** |
| 4. B11 thêm được | | | +12,5 điểm, không thêm câu nhầm | +10 điểm: đạt |

  - **Theo đúng luật đã ghi, cách tô mới bị tắt** (`phieu.TO_THEM = False`), trợ lý giữ cách tô cũ. B11 đạt phần của nó nhưng chưa có chỗ để gắn vào, nên vẫn để ngoài.
  - **Vì sao:** mẫu câu viết theo bộ L chỉ bắt được 4 câu trên bộ N (trên bộ L là 35/35): thuộc đề, không phải hiểu đề. 19 trong 29 câu tô nhầm là do lấy thẳng nhãn "lời dặn" của mô hình gốc, dồn vào hai phiếu mà nó hiểu sai cả khối.
- **Mốc 5 (đo lại QĐ-110): không đạt.** Tổng lỗi 205 → 188 và 199 → 183 (bớt **8%**, cần 20%); lỗi nặng 44 → 42, 40 → 38; lỗi ô 62 → 47, 59 → 45. Phiếu nào cần sửa ít hơn: bản mới 11, bản cũ 1, ngang 12. Bản QĐ-110 vẫn giữ vì hơn 11 thua 1, nhưng con số "148 còn 102" (bớt 31%) là ảo, số thật là 8%.
- **Phỏng đoán của tôi sai 3 trên 5** (mốc 1, 3, 5).
- **Sự cố khi chấm mù:** hai người chấm cùng đặt kịch bản hiện đề ở một chỗ tạm nên người 2 có lúc nhìn thấy thứ tự X, Y của người 1 ở N-04 đến N-09; không ai thấy khóa hay lời chấm của nhau, người 2 đã đọc lại từ đúng tệp. Lần sau mỗi người một thư mục tạm riêng.
- **Sửa thêm sau khi mở bộ N (chưa đo trên đề mới):** ở 8 trong 24 đề, mô hình chép đúng người ký hoặc đề đã rõ ai cho ý kiến nhưng phần mềm bỏ mất hay hiểu lầm. `bo_o.tin_tho` nhận thẳng câu chép của mô hình khi chữ ấy có thật trong đề, bỏ câu dẫn "người ký thay có ý kiến như sau", bỏ dòng rác ở nơi nhận. Kiểm tự động 609 đạt, 0 hỏng.
- **Bài học:** hai lần liền (QĐ-110, QĐ-111) mẫu câu viết tay đạt rất cao trên bộ đã xem và tụt trên bộ mới. Từ nay không thêm mẫu câu để bắt lời dặn. Hướng tiếp: lấy **mức chắc chắn** của chính mô hình ở từng câu (không chỉ câu trả lời cuối), và hỏi mô hình nghĩa của chữ tắt theo ngữ cảnh rồi phần mềm kiểm chữ cái đầu. Hai bộ L, N (48 đề, hơn 1.200 câu đã có nhãn) dùng để dựng, bộ mới để xác nhận.

## QĐ-112 (01/01/2027, 08:30, viết trước khi chạy; anh Lâm đồng ý lúc 08:17): dựa vào mô hình thay cho mẫu câu
- **Ý chính:** không thêm mẫu câu viết tay. Ở từng câu trên phiếu, hỏi riêng 30B gốc "nội dung, lời nói riêng, hay lẫn" và lấy **mức chắc chắn** (xác suất từng chữ cái trả lời) thay vì chỉ lấy câu trả lời. Mỗi câu hỏi riêng trong cả đề, nên một câu đọc sai không kéo cả khối sai theo (lỗi đã thấy ở N-13, N-21). Câu nằm ở ô "lời dặn riêng" cũng được hỏi, để tìm nội dung bị bỏ nhầm.
- **Chữ tắt:** hỏi 30B nghĩa từng chữ tắt trong chính đề ấy; phần mềm chỉ nhận khi chữ cái đầu của các tiếng khớp chữ tắt. Không khớp thì để nguyên chữ tắt.
- **Lượt thử này chỉ để dựng** (`scripts/qd112_thu.py`): 48 đề L và N đã mở, 1.435 câu, 808 chữ tắt. Chọn ngưỡng trên bộ L rồi xem ở bộ N, và ngược lại; không báo điểm của bộ đã dùng để chọn ngưỡng.
- **Xác nhận sau:** bộ đề mới từ 141 văn bản giữ riêng còn lại, hai AI chấm mù, **mốc giữ nguyên như QĐ-111** (80%, 50%, nhầm không quá 1 câu mỗi phiếu và 25%). Chữ tắt: số chữ viết đủ sai nghĩa phải giảm ít nhất một nửa và không quá 0,5 chữ mỗi đề.
- **Kết quả lượt thử (08:33 đến 08:51, 18 phút, 48 đề đã mở):**
  - *Chữ tắt:* mô hình trả lời 808 chữ, 712 khớp chữ cái đầu. Trên phiếu đổi 206 chỗ: chừng 190 chữ tắt trước đây để nguyên nay viết đủ đúng nghĩa; 17 chỗ cách đoán cũ viết sai ("BN" thành "bắc ninh", "MN" thành "mực nước", "HQ" thành "hiệu quả") nay đúng; chừng 9 chỗ mô hình sai (CT thành "công thương" ở chỗ là "chính trị", "Quỹ ĐTPT"…). Tôi tự đọc và đếm, chưa phải đo mù.
  - *Mức chắc chắn:* hỏi riêng từng câu, lấy một mình thì không đủ (phân biệt đúng 84 đến 88% số cặp). Ghép với xác suất ở hai câu hỏi có sẵn bằng hồi quy logistic 14 số đo thì lên hẳn. Kiểm chéo theo đề (không câu nào được chấm bằng trọng số đã học từ chính đề ấy), ở mức nhầm 0,8 câu mỗi phiếu: bắt **78%** câu lời dặn, 51% câu lẫn; thêm câu trả lời của B11: **89%** và 52%. QĐ-111 ở bộ N chỉ bắt 53% với 1,2 câu nhầm.
  - Câu hỏi thứ hai ("xóa câu này thì người nhận có thiếu gì không") không hơn câu thứ nhất, bỏ.
- **LỖI LỚN PHÁT HIỆN KHI GẮN VÀO TRỢ LÝ: trợ lý mở bằng 30B chưa bao giờ đọc đề bằng mô hình.** `doc_de.bat_cho` chỉ bật cho tên có "14b", mà lệnh mở trợ lý nạp `m20_30b/nen`. Các phép đo từ QĐ-105 tới nay gọi thẳng phần đọc nên không lộ ra. Trong trợ lý thật, phiếu vẫn do cách đọc bằng mẫu câu cũ làm: trên 24 đề N, 106 trong 131 lời dặn mà 30B đã bỏ được thì cách cũ vẫn để trong nội dung, và chỉ 2 đề có nơi gửi thay vì 15. **Đã sửa**, thêm phép kiểm đọc chính lệnh mở trợ lý để biết mô hình nào được nạp. Từ nay phép đo xác nhận chạy qua đúng lớp `MaySoan` với đúng mô hình và phần huấn luyện của lệnh mở trợ lý (`scripts/qd112_do.py`).
- **Cách đo xác nhận, ghi trước khi có đề (bộ P):** 24 đề mới, cùng cơ cấu, hạt 112, hai AI viết, hai AI chấm mù (mỗi người một thư mục tạm riêng). **Cách chính: có B11; cách phụ: không B11**, cùng mốc; cách chính không đạt mà cách phụ đạt thì dùng cách phụ. Trọng số và ngưỡng khóa ở `tro_ly/do_chac.json`, không đổi sau khi có đề. Chữ tắt: người chấm xem từng chữ tắt đã viết đủ của cách cũ và cách mới, trộn lẫn, đúng hay sai nghĩa.
- **Phỏng đoán ghi trước:** cách chính đủ ba mốc 65%, cách phụ 40%, chữ tắt 75%.
- **Gắn phần học đọc đề vào trợ lý (đang tắt, chờ đo):** mô hình gốc nằm một bản trong bộ nhớ, phần luật (B7) và phần đọc đề (B11) thay nhau gắn vào khi cần. Thử trên mô hình nhỏ: gắn cái nào thì kết quả trùng khít từng số với mô hình nạp riêng cái ấy, tháo ra thì trùng khít bản gốc. B11 chỉ thêm ý kiến cho phần tô, không quyết giữ hay bỏ câu nào.
- **Bộ P đã khóa (01/01/2027, 09:10, trước khi chạy):** 24 đề, 13 công văn, 7 thông báo, 4 công điện, dài 456 đến 3821 chữ cái, 645 mẩu, SHA-256 `5fd9cc106e849c06caf06f39d73c9d38755fc74f338df4b42017c52a201b2dc5`. 17 đề từ văn bản thật (trong phần giữ riêng chỉ còn một thông báo cấp tỉnh không phải thông báo tuần), 7 đề cấp xã AI tự đặt. Mới kiểm bằng máy, tôi chưa đọc.
- **Kết quả (01/01/2027, đo 21:18 đến 21:34, anh Lâm duyệt lúc 21:03), 24 đề mới, 537 câu, hai AI đọc mù, mỗi người một thư mục tạm riêng (`ket_qua/qd112/kq.json`).** AI kiểm (mô phỏng, không phải người). Hai người xếp giống hệt nhau 534/537 câu và 98/98 chữ tắt. Theo cách gộp đã ghi trước: 82 câu lời dặn, 49 câu lẫn, 403 câu nội dung, 3 câu hai người trái ý không tính:

| | Cách tô cũ | Cách phụ (không B11) | Cách chính (có B11) | Mốc |
|---|---|---|---|---|
| 1. Câu lời dặn được tô | 43/82 (52%) | 68/82 (83%) | 73/82 (**89%**) | 80%: **đạt** |
| 2. Câu lẫn được tô | 16/49 (33%) | 22/49 (45%) | 25/49 (**51%**) | 50%: **đạt, sát mốc** |
| 3. Tô nhầm mỗi phiếu | 0,33 (12%) | 1,00 (21%) | **0,92** (18% số câu tô) | 1,0 và 25%: **đạt** |

| Chữ tắt | Cách đoán cũ | Hỏi mô hình | Mốc |
|---|---|---|---|
| Số chữ viết đủ | 26 | 94 | |
| Viết đủ sai nghĩa | 4 | 8 | không quá 2 (một nửa): **không đạt** |
| Sai mỗi đề | 0,17 | 0,33 | 0,5: đạt |

  - **Phần tô: bật** (`do_chac_bat = True`), dùng cách chính có B11. **Phần hỏi nghĩa chữ tắt: vẫn tắt** (`hoi_tat_bat = False`). Hai phần có mốc riêng từ trước ("cách chính đủ ba mốc", "chữ tắt").
  - **Mốc 2 chỉ hơn đúng một câu** (24/49 là trượt). Khoảng tin cậy 95% là 38% đến 64%, nên không được nói là đã bắt chắc một nửa số câu lẫn. Mốc 1 chắc hơn: 80% đến 94%.
  - **Tô nhầm không rải đều:** 14 phiếu không nhầm câu nào, hai phiếu nhầm 4 câu (P-04, P-12).
  - **Lượt đo bật cả hai phần, bản đem dùng chỉ bật phần tô.** Dựng lại phiếu của 24 đề từ câu trả lời đã ghi: bật cả hai thì khớp lượt đo 24/24; tắt phần chữ tắt thì vẫn đủ 537 câu, 55 câu đổi chữ, trong đó 1 câu lời dặn và 4 câu lẫn đang được tô, cả 5 vượt ngưỡng trên 0,3. Nhiều khả năng kết quả giữ nguyên, nhưng đây là suy từ nhật ký, chưa phải đo lại.
  - **Giá phải trả là thời gian:** đọc một đề từ trung bình 15 giây (chỉ đọc đề) lên khoảng 35 giây, vì phần tô thêm khoảng 20 giây.
  - **Chữ tắt sai ở đâu:** một số nghĩa không thành tiếng Việt ("thay lãnh", "sở dụng ngân sách", "động nam bộ", "đông đô nam") mà phép kiểm chữ cái đầu không chặn được. Cách đoán cũ sai ít hơn vì để nguyên phần lớn chữ tắt. Hướng tiếp, chưa làm: chỉ nhận nghĩa có thật trong kho cụm từ, hoặc đưa nghĩa cho người soạn bấm nhận. Phải đo trên bộ đề mới khác.
  - **Phỏng đoán ghi trước đúng 2 trên 3:** cách chính đạt (đoán 65%), cách phụ không đạt (đoán đạt 40%), chữ tắt không đạt (đoán đạt 75%, sai).

## QĐ-113 (01/01/2027, 22:05, viết trước khi đo; anh Lâm đồng ý lúc 21:43): chữ viết tắt, nghĩa phải có thật và mô hình phải chọn lại đúng
- **Vì sao QĐ-112 trượt ở chữ tắt:** 8 chữ viết đủ sai nghĩa. Năm chữ thành cụm không có thật trong tiếng Việt ("thay lãnh" hai lần, "sở dụng ngân sách", "động nam bộ", "đông đô nam"), một chữ thành khúc bị cắt ("thứ trưởng bộ"), hai chữ thành cụm có thật nhưng chọn nhầm ("cv" thành "công việc", "LĐ" thành "lao động").
- **Cách mới, ba bước:**
  1. 30B gốc viết nghĩa từng chữ tắt như QĐ-112.
  2. **Bộ lọc cụm có thật:** mọi ba tiếng liền nhau của nghĩa phải gặp trong ít nhất 5 văn bản của kho 170.824 văn bản pháp luật công khai, và hai tiếng cuối không phải khúc đầu của cụm dài hơn. Lưu dạng bảng băm (`tro_ly/cum_that.bin`, 4,3 MB), không lưu câu chữ của văn bản nào.
  3. **Hỏi lại dạng chọn:** đưa nghĩa ấy cạnh các cụm hay gặp khác có cùng chữ cái đầu, thêm lựa chọn "nghĩa khác", hỏi hai lần với thứ tự xuôi và ngược, lấy xác suất trung bình. Đủ chắc thì viết đủ. Chưa chắc thì **để nguyên chữ tắt** và đưa các nghĩa cho người soạn chọn.
- "KT. Bộ trưởng", "TL. Chủ tịch" là thể thức ký, không mở.
- **Ngưỡng chọn bằng bộ đã mở (L, N, P), theo luật ghi trước:** trong các mức 0,5; 0,6; 0,7; 0,8; 0,9; 0,95, lấy mức thấp nhất mà số chữ viết đủ sai không quá 2% số chữ viết đủ. Không mức nào đạt thì dừng, không mở bộ mới. Nhãn của ba bộ này do một AI đọc và chọn, không thấy điểm của mô hình.
- **Bộ xác nhận (Q), đã khóa 22:01:** 48 đề, gấp đôi bộ P vì mỗi bộ 24 đề chỉ có vài chữ sai, đếm chưa chắc. 40 đề từ văn bản thật giữ riêng chưa dùng (chọn máy, hạt 113; bỏ thông báo tuần, thông báo mời quan tâm và 5 văn bản về người cụ thể, bầu cử, ma túy), 8 đề cấp xã AI tự đặt. Bốn AI viết, kèm đáp án nghĩa từng chữ tắt. 32 công văn, 8 công điện, 8 thông báo, 342 chữ tắt máy phải hỏi. SHA-256 `478908eb99054e85ea917a258fa8f2a3067d806dad28ae35f38b9576709fc2ff`. Mới kiểm bằng máy, tôi chưa đọc.
- **Đo một lượt trên Mac:** hỏi lại bộ L, N, P và hỏi mới bộ Q, ghi ra hai tệp riêng. Ngưỡng khóa và đẩy lên kho **trước khi** mở tệp của bộ Q.
- **Mốc (đủ cả bốn mới bật), hai AI chấm mù như QĐ-112, mỗi người đều phải đạt:**
  1. Số chữ viết đủ sai nghĩa không quá **một nửa** của cách đang dùng (giữ nguyên QĐ-112).
  2. Không quá **0,5** chữ sai mỗi đề (giữ nguyên QĐ-112).
  3. Thêm: số chữ sai không quá **5%** số chữ viết đủ.
  4. Thêm: số chữ viết đủ đúng ít nhất gấp **1,5 lần** cách đang dùng, để không đạt bằng cách né.
- Báo kèm, không tính mốc: trong các chữ để lại cho người soạn chọn, bao nhiêu chữ có nghĩa đúng nằm trong danh sách; so với đáp án của người viết đề.
- **Phỏng đoán ghi trước:** mốc 1 đạt 60%, mốc 2 90%, mốc 3 75%, mốc 4 90%.
- **Trên ba bộ đã mở, trước bước hỏi lại (nhãn do một AI đọc, 365 chữ tắt):** sau bộ lọc, nghĩa của mô hình đúng 307, sai 13 (4,1%); 16 chữ bỏ trống mà nghĩa đúng vẫn có trong danh sách chọn. Còn lại là chữ không có nghĩa đúng nào trong danh sách (ký hiệu đơn vị, tên riêng). Bước hỏi lại phải bắt được phần lớn 13 chữ sai này.
- **Sửa trước khi đo (nhờ người gán nhãn chỉ ra):** "KT" nằm trong "KTTV" từng bị hỏi như một chữ riêng; "khoẻ" và "khỏe" từng bị coi là hai nghĩa.
- **Đo xong 22:31 (9 phút, 120 đề, không lỗi). Ngưỡng khóa ở 0,6, trước khi mở tệp của bộ Q** (tệp ấy còn nằm trên máy Mac, SHA-256 đầu `c8f64ae5b3bc`). Trên 72 đề đã mở, chữ thật sự được viết đủ:

| Ngưỡng | Viết đủ | Sai | Tỉ lệ sai |
|---|---|---|---|
| 0,5 | 301 | 9 | 3,0% |
| **0,6** | 294 | 5 | **1,7%** |
| 0,7 | 294 | 5 | 1,7% |
| 0,8 | 293 | 4 | 1,4% |
| 0,9 | 292 | 4 | 1,4% |
| 0,95 | 291 | 4 | 1,4% |

  - **Ghi cho đủ:** lần đếm đầu của tôi tính cả chữ mô hình đã chọn nghĩa nhưng phần mềm không viết ra (tên đơn vị kiểu "Vụ CN", ký hiệu). Đếm như thế thì không ngưỡng nào đạt 2% (từ 7,0% xuống 3,4%). Mốc nói về chữ viết đủ, nên tôi đếm lại đúng chữ viết đủ, cùng cách với QĐ-112.
  - Theo luật là lấy mức thấp nhất đạt, nên lấy 0,6 dù 0,8 có vẻ an toàn hơn một chữ.
  - **Điểm yếu thấy được, chưa sửa để không đổi cách đo giữa chừng:** chữ tắt bốn tiếng trở lên ("ĐTXD", "KTKT") thường thiếu nghĩa đúng trong danh sách chọn, vì bảng cụm hay gặp chỉ có cụm hai, ba tiếng.
- **Kết quả bộ Q (01/01/2027, 22:37; 48 đề mới; hai AI chấm mù, mỗi người một thư mục riêng; `ket_qua/qd113/kq.json`).** AI kiểm (mô phỏng, không phải người). Hai người chấm giống nhau 285/286 dòng.

| | Cách đang dùng | Cách mới | Mốc |
|---|---|---|---|
| Chữ tắt viết đủ | 67 | **273** | |
| 1. Viết đủ sai nghĩa (người 1, người 2) | 12, 12 | **5, 6** | không quá 6: **đạt, người 2 vừa chạm mốc** |
| 2. Sai mỗi đề | 0,25 | **0,10 và 0,13** | 0,5: **đạt** |
| 3. Tỉ lệ sai | 17,9% | **1,8% và 2,2%** | 5%: **đạt** |
| 4. Viết đủ đúng | 55 | **268, 267** | ít nhất 83: **đạt** |

  - **Bật** (`hoi_tat_bat = True`).
  - **Mốc 1 sát.** Có một chữ cả hai người phân vân mà vẫn cho đúng ("tình hình khẩn cấp", người viết đề định nói "tình huống khẩn cấp"). Nếu chấm chặt theo đáp án của người viết thì là 7 chữ sai so với 12, hụt mốc 1 một chữ; ba mốc kia không đổi.
  - **Sai ở đâu:** "lđ" thành "lao động", "tt" thành "thường trực" (thị trấn), "ttg" thành "thanh tra giao", "BND" thành "báo nhân dân" (ban nhân dân ấp), "KT" thành "ký tên" ở câu nhắc về chữ "KT", "bchqs" thành "ban chỉ huy" (bộ chỉ huy). Một nửa là chữ viết thường.
  - **Chữ để lại cho người soạn chọn:** 11 chữ, chỉ 4 chữ có nghĩa đúng trong danh sách. Danh sách chọn còn yếu, chưa giúp được nhiều.
  - **Thời gian:** thêm trung bình 5,7 giây mỗi đề.
  - **Phỏng đoán ghi trước đúng cả bốn.**
- **Thêm sau khi đo, không tính vào kết quả trên:** phiếu có dòng "Chữ tắt" cho người soạn thấy máy đã hiểu từng chữ thành gì và chữ nào còn để nguyên; "ttg", "pttg" viết thường vào bảng cố định.
- **Việc để lại:** thêm cụm bốn tiếng trở lên vào danh sách chọn. Cần đo lại trên đề mới khác nếu làm.

## QĐ-114 (02/01/2027, 00:10): trợ lý 30B bớt 3 GiB bộ nhớ, không đổi câu trả lời
- **Thấy gì:** đo trợ lý làm việc thật trên máy 32 GiB (đọc một đề dài, soạn cả bài, đọc thêm một đề; có cả hai phần học thêm). Tiến trình lên tới 21,0 GiB dù trọng số chỉ 16 GiB. Hai chỗ thừa: MLX giữ lại vùng nhớ đã dùng xong, và bước đo mức chắc chắn tính logits cho cả khối 2.048 vị trí trong khi chỉ dùng vị trí cuối (tới 594 MiB).
- **Sửa:** (a) đặt giới hạn mềm cho MLX bằng trọng số + phần học thêm + KV của 8.192 token + 128 MiB; (b) chỉ tính logits của vị trí cuối.
- **Mốc ghi trước khi đo:** cùng mọi câu trả lời của mô hình, cùng phiếu, cùng nghĩa chữ tắt, cùng chỗ tô, cùng bài soạn. **Đạt.**

| | Trước | Sau |
|---|---|---|
| Tiến trình, đọc đề dài | 21,0 GiB | **17,8 GiB** |
| Tiến trình, soạn bài | 18,4 GiB | **17,7 GiB** |
| Tiến trình, đọc đề vừa | 19,7 GiB | **17,9 GiB** |
| Đỉnh MLX cao nhất | 17,5 GiB | **17,2 GiB** |
| Tổng thời gian ba việc | 208 giây | 206 giây |

- **Điểm có lệch rất nhỏ** ở việc (b): 16 trong 603 số điểm đổi, nhiều nhất 0,25 (đơn vị log). Không chỗ tô nào đổi ở hai đề đã đo. Thử nhiễu cỡ ấy 200 lần trên 537 câu của bộ P: 103 lần không câu nào đổi, nhiều nhất 3 câu. Việc (a) không đổi phép tính nào.
- **Giới hạn:** mỗi bản đo một lượt, hai đề. Chưa tách riêng (a) và (b) bớt được bao nhiêu. Chưa chạy trên máy 24 GB.
- **Ý nghĩa:** đỉnh MLX 17,2 GiB nằm dưới mức khoảng 17,8 GiB mà macOS dành cho GPU trên máy 24 GB. Có cơ sở để thử thật trên máy ấy.
