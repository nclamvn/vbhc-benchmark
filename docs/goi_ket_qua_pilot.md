# Gói kết quả pilot VBHC · 29/11/2026

Một trang để thuyết trình. Mọi số tái lập được từ repo (`scripts/kiem_tai_lap.sh`, 9 bước khớp từng byte).

## 1. Kho văn bản (kho v7, `data/stage4_v7/corpus.jsonl`)

7.876 văn bản hành chính thật, ban hành từ 05/3/2020 (Nghị định 30/2020 có hiệu lực) đến 25/11/2026. Tổng 41.096 trang, 59,6 triệu ký tự toàn văn.

| Vòng | Nguồn | Văn bản | Bổ sung chính |
|---|---|---|---|
| Gốc (M1–M7) | vanban.chinhphu.vn, cổng Thái Nguyên, cổng Hưng Yên | 6.294 | công văn, thông báo, quyết định, công điện trung ương và hai tỉnh |
| Đợt B (M8.2) | vanban.chinhphu.vn | 872 | văn bản sau sắp xếp bộ máy (03/2025–11/2026), quyết định cá biệt, công điện |
| Đợt C (M8.4) | cổng Lai Châu, cổng Quảng Ninh | 710 | kế hoạch, chỉ thị, báo cáo cấp tỉnh |

- Loại văn bản: công văn 2.391, quyết định cá biệt 1.813, thông báo 1.362, công điện 642, kế hoạch 589, nghị quyết cá biệt 457, chỉ thị 359, báo cáo 157, giấy phép 100.
- Cấp ban hành: trung ương 5.980, tỉnh 1.760, dưới tỉnh 136; 130 cơ quan.
- Thời gian: 3.014 văn bản (38%) từ 03/2025, tức sau sắp xếp bộ máy; 2026 có 1.443 văn bản.
- Bóc chữ: 6.312 OCR tiếng Việt, 1.564 lớp chữ sẵn; mọi trang được bóc, không chỉ trang đầu và cuối.

## 2. Tiêu chuẩn cào lọc (5 lớp, mỗi lớp có số đo và điều kiện dừng)

1. Nguồn: tôn trọng robots.txt, 1 yêu cầu mỗi giây, bỏ cổng cấm hoặc chặn.
2. Bản chụp: mỗi tệp gốc có sha256, đường dẫn nguồn, giờ tải.
3. Từng văn bản: nhiễu ≤ 3%, trích yếu khớp toàn văn ≥ 0,9, số ký hiệu và ngày đối chiếu, bỏ trùng, che thông tin cá nhân.
4. Cân bằng: mỗi loại ≤ 35%, phần sau 03/2025 ≥ 40%, ≥ 6 cơ quan, một người ký ≤ 3%.
5. Nghiệm thu vòng: không chồng bộ đề, để riêng văn bản mới nhất, dừng nếu không chỉ số nào nhích.

Tỷ lệ giữ lại sau lọc: đợt B 872/1.112 tệp (78%), đợt C 710/978 tệp (73%). Lý do loại chính: quá 12 trang, quyết định nhân sự cá nhân, ký hiệu lệch loại, văn bản Đảng, trùng tệp, gần trùng bộ đề.

Thông tin cá nhân: che bằng máy rồi kiểm tay 200 mẫu (chuyên gia mô phỏng, AI): 0/200 còn thông tin người dân. Tên cán bộ đi cùng chức vụ được giữ.

## 3. Nguồn sự thật (SOT) đi kèm

- `sot/bo_may.json`: 108 bản ghi bộ máy theo thời gian, mỗi bản ghi có văn bản căn cứ. Gồm bộ và cơ quan ngang bộ trước và sau 01/3/2025, Thủ tướng và Phó Thủ tướng theo nhiệm kỳ, 34 tỉnh, 9 thành phố trực thuộc trung ương. Có cổng kiểm tự cắn khi dữ liệu mâu thuẫn.
- Chỉ mục 24.874 văn bản quy phạm, dùng để kiểm từng viện dẫn trong bài viết của mô hình.

## 4. Bộ đánh giá VBHC-Bench

285 câu từ văn bản thật không nằm trong tập huấn luyện. Gồm soạn văn bản đúng thể thức (T1) 41 câu, tìm lỗi thể thức (T2) 94 câu, trích thông tin (T3) 150 câu. Kèm bộ kiểm trung thực bằng máy (viện dẫn có thật, đúng thời điểm, người ký đúng vai, không lặp) và 20 văn bản 2026 để riêng.

## 5. Mô hình tốt nhất: Qwen3-8B tinh chỉnh v6 + giao thức 2.1

Chạy hoàn toàn offline trên MacBook M1 Max 32 GB (MLX, 4-bit, QLoRA rank 16).

| Chỉ số | v6 + 2.1 | Qwen3-8B gốc |
|---|---|---|
| Tổng hợp benchmark (giao thức 1.1) | **75,9** (hạng 1/11) | 60,5 |
| Soạn văn bản: bài sạch (có tra cứu) | 85,4% | 36,6% |
| Viện dẫn sai mỗi bài | 0,05 | 0,63 |
| Trích thông tin T3 | 99,5 | 85,5 |
| Chấm nội dung, thang 8 (chuyên gia mô phỏng) | 4,38 | 3,77 |

Giới hạn cần nói: tìm lỗi thể thức (T2) mới 31,9 điểm, luật viết tay làm tốt hơn (95,7); phủ căn cứ pháp lý thấp (17,5%); chấm nội dung chưa có người chấm thật; bộ đề T1 có 41 câu.

## 6. Đã thử mà chưa thắng

v7 (M9) học trên tập mới v7c: bằng v6 về bài sạch, kém về chọn căn cứ đúng chỗ; tốt hơn trên văn bản 2026 chưa từng học (bài sạch 85% so với 65%). Chưa thay v6. Chi tiết `docs/m9_bao_cao.md`.
