# M11 · VBHC v1 8B: chỉ mục viện dẫn cũ so với mở rộng (khối bộ máy v1.1, giao thức 2.1)

Chạy trên Mac 08/12/2026 10:09–10:52 (`scripts/chay_m11_mac.sh`), chấm bằng `scripts/m11_cham.py`.
Tệp đầu ra nằm trên máy chạy, `~/Documents/vbhc-ketqua/m11/`:
- `p20_v6_m11.jsonl` sha256 `a8e656fa80560169aca036c8560f4bc711ec1746e986e8b41ba0c4fae70f8c58` (41 đề)
- `moi_v6_m11.jsonl` sha256 `fb32e2473bd43fe940274193cee06f3a4ed392febeebc69ae73d3a8781fa3a8b` (20 văn bản mới nhất)

## Theo bộ kiểm gốc (phán quyết chính thức của cổng đặt trước): KHÔNG ĐẠT

| Bộ | Chỉ mục | T1 | Bài sạch | Viện dẫn sai/bài | Ngoài chỉ mục mở rộng/bài | Căn cứ đúng chỗ | Phủ | Bài lặp |
|---|---|---|---|---|---|---|---|---|
| 41 | cũ | 97,4 | 82,9% | 0,0 | 0,02 | 52,6% | 13,0% | 0,0% |
| 41 | mở rộng | 97,8 | 90,2% | 0,02 | 0,0 | 71,1% | 35,1% | 0,0% |
| 20 | cũ | — | 65,0% | 0,1 | 0,05 | 0,0% | 0,0% | 0,0% |
| 20 | mở rộng | — | 65,0% | 0,05 | 0,05 | 50,0% | 13,2% | 5,0% |

Trượt đúng một tiêu chí: viện dẫn sai mỗi bài trên 41 đề, 0,0 → 0,02 (một viện dẫn trong 41 bài).
Viện dẫn đó là `Nghị định số 168/2024/NĐ-CP ngày 26 tháng 12 năm 2024 của Chính phủ và các văn bản pháp luật có liên quan` (T1-0025, công điện về an toàn giao thông dịp 30/4): đúng số, đúng ngày, đúng chủ đề. Bộ kiểm coi cụm "và các văn bản pháp luật có liên quan" là mô tả nội dung rồi so với trích yếu, nên báo sai nội dung. Đây là lỗi của bộ kiểm.

## Sau khi sửa bộ kiểm (thay đổi riêng, có thử răng): ĐẠT

Chỉ khác ô "Viện dẫn sai/bài" của 41 đề, chỉ mục mở rộng: 0,02 → 0,0. Mọi ô khác giữ nguyên; mọi tiêu chí của cổng đều đạt.

Thử răng bản sửa (`scripts/thu/thu_rang_kiem_noi_dung.py`):
- Chấm lại 1.556 bản nháp T1 đã công bố: 7 bản đổi kết quả, cả 7 đều đúng dạng "… và các văn bản (hướng dẫn, pháp luật) liên quan"; không bản nào đổi theo chiều ngược lại.
- Cài trích yếu sai sau viện dẫn đúng (10 lần): bản cũ bắt 8, bản sửa bắt 8.
- Viện dẫn đúng có và không có đuôi "và các văn bản…" (8 câu): bản cũ báo nhầm 3, bản sửa báo nhầm 0.

## Ghi chú
- 20 văn bản mới: một bài lặp (5%) ở cấu hình mở rộng, cấu hình cũ không có. Cổng không có tiêu chí này; ghi lại để theo dõi.
- Bản nháp mất 36–48 giây mỗi bài trên Mac, dài hơn mốc 25,9 giây của K1. Tư liệu tra cứu dài hơn có thể là một lý do; chưa đo riêng.
