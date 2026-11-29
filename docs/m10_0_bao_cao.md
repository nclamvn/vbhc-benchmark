# M10.0 · Đo suy luận v6 trên Mac: chạy theo lô không qua cổng

29/11/2026, MacBook M1 Max 32 GB, Qwen3-8B 4-bit + v6, 41 đề T1 giao thức 2.0, phạt lặp 1,1, tối đa 1.800 token, không dừng sớm. Số liệu: `ket_qua/m10/bang_m10.json`.

## Chạy đơn (nền)

| Chỉ số | Giá trị |
|---|---|
| Prompt trung bình | 961 token |
| Sinh trung bình | 1.151 token |
| Nạp prompt | 275 tok/s |
| Sinh | 24,5 tok/s |
| Phần thời gian nạp prompt | 6,9% |
| Bộ nhớ đỉnh | 5,3 GB |
| Tổng 41 đề | 34,5 phút |

Nút thắt là pha sinh, không phải nạp prompt. Bài học "tách hai pha" từ llm.asm đúng về cách đo, nhưng ở đây nạp prompt chỉ chiếm 7% thời gian.

## Chạy theo lô

| | Lô 4 | Lô 8 | Cổng |
|---|---|---|---|
| Nhanh hơn chạy đơn | 1,25 lần | 1,30 lần | ≥ 2 lần ✗ |
| Đề trùng từng token với chạy đơn | 3/41 | 2/41 | 41/41 ✗ |
| Bộ nhớ đỉnh | 7,3 GB | 9,6 GB | < 28 GB ✓ |

Đầu ra lệch từ token thứ 62–719, nghĩa là lô đổi phép tính số học (đệm trái, nhân ma trận theo lô) đủ để giải mã tham lam rẽ nhánh. Muốn dùng lô phải chấm lại toàn bộ, không còn so được với bảng xếp hạng.

**Quyết định: giữ chạy đơn.** Theo điều kiện dừng đã đăng ký.

## Một giả thuyết chưa kiểm

24,5 tok/s thấp so với mức thường gặp của mô hình 8B 4-bit trên M1 Max. Nghi phạm là `MLX_MAX_OPS_PER_BUFFER=2`, đặt ở M9 để tránh lỗi GPU khi huấn luyện, nay vẫn bật khi suy luận. Nó chia việc GPU thành lệnh rất nhỏ. Phép thử: 5 đề, có và không có biến này, so tok/s sinh và đối chiếu từng token.
