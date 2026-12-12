# M9 · Báo cáo: v7 không qua cổng, pilot giữ v6

Ngày 29/11/2026. Chạy trên MacBook M1 Max 32 GB, offline. Chấm bằng `scripts/m9_cham.py`, bảng đầy đủ ở `ket_qua/m9/bang_m9.md`.

## Huấn luyện thực tế

- Tiếp từ v6, khung 6.144 token, bộ nhớ đỉnh 10–13 GB.
- Dừng ở vòng 1.200/1.500 theo điều kiện dừng. Ba lần mất điện hoặc macOS ngắt GPU giữa chừng, rồi 4 lần lỗi GPU liền ở cùng checkpoint.
- Do lỗi seed khi chạy tiếp (đã sửa), v7 học khoảng 850 ví dụ khác nhau của v7c (25%), phần lớn hai lượt.
- Chọn checkpoint trên cùng 60 ví dụ thẩm định cố định:

| Vòng | 0 (v6) | 300 | 600 | 900 | 1.200 |
|---|---|---|---|---|---|
| Loss | 1,304 | 1,273 | **1,271** | 1,299 | 1,284 |

Chọn vòng 600. Đường loss gần như phẳng sau vòng 300, nên học thêm cùng phần dữ liệu không giúp.

## Kết quả, 41 bài T1, giao thức 2.1

| Hệ | Khối bộ máy | Bài sạch | Viện dẫn sai/bài | Căn cứ đúng chỗ | Phủ căn cứ | Thể thức | Bài lặp |
|---|---|---|---|---|---|---|---|
| v6 đã công bố | cũ | 85,4% | 0,05 | 50,0% (10/20) | 17,5% | 88,9 | 0% |
| v7 | cũ | 73,2% | 0,44 | 42,2% | 33,3% | 90,4 | 2,4% |
| v6 chạy lại | v1.1 | 82,9% | 0,00 | 56,2% (9/16) | 15,8% | 90,1 | 0% |
| v7 | v1.1 | 82,9% | 0,02 | 38,9% (14/36) | 24,6% | 87,5 | 0% |

Cổng M9 (so cùng điều kiện v1.1): bài sạch ✓ (bằng nhau), viện dẫn sai ✗ (1 viện dẫn sai trên 41 bài so với 0), căn cứ đúng chỗ ✗ (38,9% so với 56,2%). **v7 không đạt. Pilot giữ v6 với giao thức 2.1.** Không chấm mù nội dung (cổng D) vì đã trượt cổng C.

## 20 văn bản mới nhất chưa từng huấn luyện (chỉ ghi số)

| Hệ | Bài sạch | Viện dẫn sai/bài | Căn cứ đúng chỗ | Bài lặp |
|---|---|---|---|---|
| v6 | 65,0% | 0,10 | 0% | 0% |
| v7 | 85,0% | 0,00 | 40,0% | 10,0% |

v7 tốt hơn rõ trên văn bản 2026 (6 bài v6 sai thời điểm, v7 chỉ 1 bài) nhưng lặp ở 2/20 bài kế hoạch dài. Mẫu 20 bài quá nhỏ để làm căn cứ, đúng như đã đăng ký trước.

## Chẩn đoán

1. **v7 dẫn nhiều hơn, chọn kém hơn.** Số căn cứ trích tăng từ 16 lên 36, số đúng tăng từ 9 lên 14, nhưng số sai chỗ tăng từ 7 lên 22. Viện dẫn sai chỗ ở đây là văn bản có thật nhưng văn bản gốc không dẫn.
   - Dữ liệu đúng hướng. Đích huấn luyện v7c dẫn trung bình 0,51 văn bản quy phạm mỗi bài (v6 là 0,26), gần với 1,39 của bộ đề hơn.
   - Danh sách tra cứu lúc huấn luyện đúng 5,9% (v6 là 3,0%), lúc chấm chỉ đúng 8,5%. Mô hình học được rằng chép từ danh sách có lợi, nhưng chưa học được cách chọn đúng văn bản.
   - Nút thắt là chất lượng tra cứu lúc dùng, khớp với kết luận M8.5a: trần 75,6% ở k = 50.
2. **Học thiếu.** v7 chỉ học 25% dữ liệu. Phần lớn kế hoạch, báo cáo và văn bản đợt C chưa được học.
3. **Nhạy với lời yêu cầu.** Với khối bộ máy cũ (khác lúc huấn luyện), v7 bịa 18 viện dẫn. Khi đưa vào dùng phải khớp đúng giao thức đã huấn luyện.
4. **Chặn lặp bị lách.** Văn bản đích giữ xuống dòng cứng theo trang PDF (97,8% bài của v6, 96,2% của v7c). Đoạn lặp vắt qua nhiều dòng nên bộ chặn lặp theo đoạn không bắt được. Lỗi này có từ trước nhưng lộ rõ ở văn bản dài.

## Hướng sau pilot (M10, chưa làm)

- Học đủ v7c một lượt trên máy không bị ngắt. Chia văn bản rất dài hoặc hạ khung xuống 4.500 token để tránh lỗi GPU của macOS.
- Dựng danh sách tra cứu huấn luyện giống lúc dùng (tra thật thay cho oracle 70%) để mô hình học chọn lọc. Đo lại cổng C.
- Nối các dòng gãy trong văn bản đích và chặn lặp theo câu thay vì theo đoạn.
