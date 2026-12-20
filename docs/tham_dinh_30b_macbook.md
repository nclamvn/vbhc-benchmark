# Thẩm định: tinh chỉnh mô hình 30 tỷ tham số trên MacBook Pro M1 Max 32 GB

> Bản thẩm định do AI viết ngày 20/12/2026, phản biện bài đánh giá cùng ngày. Căn cứ là mã nguồn mlx-lm v0.32.2 và mlx v0.32.4 (đúng bản đang cài trên máy), cấu hình mô hình, và nhật ký huấn luyện thật của dự án. Chưa có phép đo nào với mô hình 30 tỷ tham số trên máy này; mọi con số bộ nhớ cho mô hình đó là ước tính và có điều kiện bác bỏ ghi ở mục 6.

## 1. Phán quyết

Bài trước đúng hướng nhưng có ba lỗi làm kết luận kém tin: gọi sai bản chất bản nén 14,0 GB, ước tính bộ nhớ trên cơ sở sai, và script đo thử A0 đo một cấu hình khác với cấu hình bài đề xuất. Sau khi sửa, kết luận là:

- **Dự kiến vừa bộ nhớ, chờ đo:** tinh chỉnh LoRA chỉ ở attention trên Qwen3-30B-A3B, nền 14,0 GB. Đỉnh ước tính 16,1–18,9 GB.
- **Vừa có điều kiện:** cùng cấu hình trên nền 4 bit 17,2 GB. Đỉnh ước tính 19,3–22,1 GB, có thể sát giới hạn bộ nhớ ghim của máy nếu giới hạn đó là 22,9 GB.
- **Sát trần hoặc vượt ở hạng 16:** gắn LoRA vào cả 128 chuyên gia vượt trần trên nền 17,2 GB (24,3–27,5 GB) và sát trần trên nền 14,0 GB (21,1–24,3 GB).
- "Vừa bộ nhớ" chưa có nghĩa là "đáng làm": xem mục 8.
- **Không khả thi:** huấn luyện toàn bộ trọng số (61 GB), tự chưng cất DWQ trên máy.
- **Chưa biết:** mô hình 30 tỷ tham số có cho văn bản tốt hơn bản 14 tỷ (B4) hay không. Chỉ phép đo trả lời được.

## 2. Phần bài trước nói đúng

- Việc làm được là QLoRA, không phải huấn luyện toàn bộ. Cần nói rõ hơn: ở cấu hình attention, số tham số được học là 4,5 triệu, bằng 0,015% mô hình.
- Kiến trúc MoE là lý do bài toán khả thi. Tính lại từ cấu hình: 30,53 tỷ tham số, 96,9% nằm ở các chuyên gia, mỗi token chạy qua khoảng 3,0 tỷ.
- Không dùng nền 2 bit; Qwen4-35B-A3B chưa là đích; giữ bộ điều hợp rời; đo thử trước khi huấn luyện; có tiêu chí dừng.

## 3. Lỗi và điểm yếu của bài trước

| # | Bài trước viết | Kiểm chứng | Hệ quả |
|---|---|---|---|
| 1 | Bản 14,0 GB là "hỗn hợp 3–4 bit", sơ đồ xếp vào ô "nén có chưng cất" | Công thức `mixed_3_4` trong `convert.py`: chỉ `v_proj`, `down_proj` của 24/48 lớp và `lm_head` ở 4 bit (16,9% trọng số). Còn lại 3 bit, gồm bộ định tuyến, q/k/o và hai phần ba mỗi chuyên gia. Trung bình 3,67 bit. Thẻ mô hình không nhắc chưng cất | Đây gần như là bản 3 bit làm tròn thường, mức nền yếu nhất. Số 81,6% MMLU của một bản Qwen4 (chuyên gia 3 bit, phần còn lại 6 bit, có chưng cất) không áp dụng cho bản này |
| 2 | Đỉnh 18–21 GB và 21–24 GB, suy từ "phần thêm 4,7 GB" của bản 14 tỷ | Phần thêm gần như không đổi theo cỡ mô hình: 3,8 GB ở 8 tỷ, 4,3 GB ở 14 tỷ; 40 lớp LoRA đỉnh 12,88 GB so với 13,04 GB của 16 lớp. Nhưng bài bỏ sót bộ nhớ của chính bộ điều hợp trên mô hình MoE | Xem lỗi 3. Ước tính phải tách theo nơi gắn LoRA |
| 3 | Đề xuất "LoRA ở attention trước", script A0 không khai `keys` | `linear_to_lora_layers`: không khai `keys` thì gắn LoRA vào mọi lớp tuyến tính, gồm 128 chuyên gia (`LoRASwitchLinear`) và bộ định tuyến. Với rank 16, 16 lớp: 281,8 triệu tham số học, cần khoảng 4,5 GB cho tham số, gradient và hai trạng thái Adam. Công thức đếm đã đối chứng khớp nhật ký 14 tỷ (25,690 triệu) | A0 bản 1 sẽ đo cấu hình nặng nhất và nhiều khả năng báo nền 17,2 GB không đạt, trái với cấu hình bài đề xuất. Nó còn huấn luyện cả bộ định tuyến, điều Unsloth mặc định tắt |
| 4 | Cổng "đỉnh không quá 24 GB" | `trainer.py` ghim bộ nhớ tới `max_recommended_working_set_size`. Bộ cấp phát Metal của MLX: bắt đầu dọn bộ đệm ở 95% mức đó, trần cấp phát là min(1,5 lần mức đó, 95% RAM) | 24 GB không gắn với giới hạn thật. Nếu máy báo hai phần ba RAM thì giới hạn ghim là 22,9 GB; nếu 75% thì 25,8 GB. Phải đọc số này trên máy |
| 5 | A0 chạy 30 bước trên 200 bài đầu | Bài dài nhất trong dữ liệu là 2.982 token. Lấy 30 bài ngẫu nhiên trong 200 có 44% khả năng không gặp bài nào dài từ 95% mức đó | Đỉnh đo được có thể thấp hơn đỉnh thật |
| 6 | "Bẫy Peak mem": phải đặt giới hạn bộ đệm | Báo cáo đó đóng ngày 8/10/2025. Trong v0.32.2, `clear_cache_threshold` mặc định 0, bộ đệm được dọn sau mỗi bước | Khuyến nghị thừa. Vẫn nên đo swap |
| 7 | Bảng sai lệch 4 bit và 2 bit của Unsloth dùng làm căn cứ chính | Số đo trên Qwen4, định dạng GGUF, 40 bước, GPU Nvidia | Chỉ là bằng chứng gián tiếp cho Qwen3 trên MLX, và bảng không có hàng 3 bit. Kết luận "không dùng 2 bit" hợp lý nhưng căn cứ gián tiếp; lập luận ấy cũng làm yếu nền 14,0 GB |
| 8 | "Thời gian tính theo 3,3 tỷ" | Không có số đo. Nhật ký: 8 tỷ 12,6 giây mỗi bước, 14 tỷ 21,8 giây | Chỉ được nói là "kỳ vọng nhanh hơn bản 14 tỷ", chưa có số |
| 9 | Bảng dung lượng 8 bit, 6 bit | Lấy từ bản Coder cùng kiến trúc | Đã kiểm lại bằng phép tính: 3 bit 13,4 GB, 4 bit 17,2 GB khớp tệp |

Hai điểm bài trước thiếu:

- **Trộn bộ điều hợp vào nền DWQ làm mất phần chưng cất.** `LoRASwitchLinear.fuse` giải lượng tử, cộng, rồi gọi `to_quantized`, tức lượng tử lại từ đầu bằng làm tròn. Giữ bộ điều hợp rời là bắt buộc, không chỉ là khuyến nghị.
- **Bản DWQ 17,2 GB được chưng cất từ bản 6 bit**, không phải từ bản 16 bit. Thẻ mô hình không công bố số đo chất lượng.

## 4. Ngân sách bộ nhớ tính lại

Đỉnh = nền + bộ điều hợp (tham số, gradient, Adam, đều fp32) + phần thêm cố định 3,7–4,8 GB. Phần thêm cố định lấy từ số đo 8 tỷ và 14 tỷ, nới biên vì MoE chưa được đo.

| Nơi gắn LoRA (rank 16, 16 lớp cuối) | Tham số học | Bộ điều hợp | Nền 14,0 GB | Nền 17,2 GB |
|---|---|---|---|---|
| A · chỉ attention | 4,5 triệu | 0,07 GB | 17,8–18,9 GB | 21,0–22,1 GB |
| B · attention và chuyên gia, không bộ định tuyến | 281,3 triệu | 4,5 GB | 22,2–23,3 GB | 25,4–26,5 GB |

Các dải trên là ước tính vòng một. Dải cuối, sau khi gộp với ước tính độc lập của phản biện hệ thống, ở mục 8. Giả thuyết ban đầu rằng phần thêm cố định chủ yếu do logits đã bị phản biện bác một phần: logits ở bf16 chỉ 0,91 GB mỗi bản, giải thích dưới một nửa phần thêm.

## 5. Giao thức đo A0 bản 2

Script `scripts/do_moe_mac.sh` đã sửa trước khi có phép đo nào, và sửa tiếp theo phản biện hệ thống:

1. In phiên bản macOS và giới hạn bộ nhớ ghim của máy. Trần = min(24 GB, giới hạn ghim).
2. Dữ liệu đo là 30 bài dài nhất của tập huấn luyện (2.679–2.982 token), nên mọi bước đều là trường hợp xấu.
3. Khai rõ `keys`, không gắn vào bộ định tuyến. Ba nền M1, M3 (Instruct-2507-4bit), M2. Mỗi nền đo A (hạng 16, attention) ở 3.072 token; đạt thì đo C (hạng 4, attention và chuyên gia) và đo B (hạng 16) nếu đỉnh A + 4,5 GB còn dưới trần; không đạt thì đo A ở 2.048.
4. Cổng: mã thoát 0, không lỗi GPU, swap tăng không quá 256 MB. ĐẠT khi đỉnh ≤ 90% trần, SÁT khi đỉnh ≤ trần.
5. Script chỉ xoá bản tải của chính nó, và chỉ khi nền đó đã đo xong mà ổ (còn khoảng 22 GB) không đủ chỗ cho nền kế. Lỗi mạng hay lỗi lạ thì dừng, không xoá.

## 6. Điều kiện bác bỏ

- Nếu cấu hình A trên nền 14,0 GB đo đỉnh trên 21 GB, cách ước tính ở mục 4 sai và phải xem lại toàn bộ.
- Nếu cấu hình B không nặng hơn A khoảng 3–5 GB, phép tính bộ nhớ bộ điều hợp sai.
- Nếu sau huấn luyện đủ, mô hình 30 tỷ tham số không vượt B4 trên các cổng đã ghi, dừng hướng này.

## 7. Điều vẫn chưa biết

- Giới hạn ghim thật của máy và tốc độ mỗi bước với MoE.
- Chất lượng tiếng Việt hành chính của nền 3,67 bit so với nền 4 bit DWQ. Nếu chỉ nền 14,0 GB đạt cổng bộ nhớ, đây là rủi ro chính.
- Nhánh phát triển của mlx-lm sau ngày 16/10/2026 chưa kiểm.

## 8. Hiệu chỉnh sau phản biện

Hai phản biện độc lập đã soát bản này: `ket_qua/hd65/tham_dinh_30b/phan_bien_he_thong.md` và `phan_bien_phuong_phap.md`. Đây là hội đồng mô phỏng (AI đóng vai, không phải người thật). Các phát hiện dưới đây đã được kiểm lại trên mã nguồn hoặc tệp cấu hình trước khi nhận.

**Về bộ nhớ**

- Phép đếm tham số đúng. Hệ số 4 lần cho bộ điều hợp là cận trên: ở pha tính mất mát chưa có gradient.
- Ước tính độc lập của phản biện thấp hơn khoảng 1 GB cho cấu hình A và rộng hơn cho B. Dải gộp:

| Cấu hình | Nền 14,0 GB | Nền 17,2 GB |
|---|---|---|
| A · attention, hạng 16 | 16,1–18,9 GB | 19,3–22,1 GB |
| C · attention và chuyên gia, hạng 4 | 17,2–20,0 GB | 20,4–23,2 GB |
| B · attention và chuyên gia, hạng 16 | 21,1–24,3 GB | 24,3–27,5 GB |

- Nguyên nhân phần thêm 3,8–4,3 GB chưa rõ. Phép phân xử: A trên nền 14,0 GB đo từ 17,5 GB trở xuống thì ước tính thấp đúng; từ 18 GB trở lên thì ước tính cao đúng.
- Số 12,88 GB (40 lớp LoRA) thấp hơn 13,04 GB (16 lớp) của bản 14 tỷ chưa giải thích được.
- "Trần cấp phát" của MLX là ngưỡng chờ tác vụ, không phải mức từ chối cấp phát. Ghim bộ nhớ chỉ có hiệu lực từ macOS 15.

**Về nền**

- mlx-lm 0.32.2 mặc định giữ bộ định tuyến `mlp.gate` ở 8 bit khi nén (`models/qwen3_moe.py`, `quant_predicate`). M1 để 3 bit, M2 (DWQ) để 4 bit. Bản `Qwen3-30B-A3B-Instruct-2507-4bit` (17,2 GB) giữ 8 bit và dựa trên bản Qwen3 cập nhật tháng 7/2025; đã thêm làm ứng viên M3.
- Bit mỗi trọng số phải so cùng đơn vị: 3,67 so với 4,50 (đã gồm 0,5 bit thang và độ lệch), hay 3,17 so với 4,00 danh nghĩa.
- Chưa có số đo công bố nào so chất lượng ba nền.

**Về phương pháp**

- Cấu hình A không nên là cấu hình cuối. arXiv 2610.26370 (10/2026, ba mô hình MoE, có Qwen3-30B-A3B-Base): chỉ gắn ở attention đạt 61,7%, thấp nhất; chỉ gắn ở chuyên gia đạt 68,6%. Điều kiện khác xa dự án (80.000 mẫu, 16 bit, hạng 64–256). Vì vậy A0 đo thêm cấu hình C.
- Trộn bộ điều hợp: chỉ mô-đun có LoRA bị lượng tử lại; thiệt hại chính là phần cập nhật LoRA bị làm tròn, trên mọi nền.
- Tiêu chí dừng "không vượt B4" chưa công bằng: B4 học tiếp từ B2 và có 25,7 triệu tham số học. Tiêu chí mới: trước khi huấn luyện, đo nền chưa tinh chỉnh trên 194 đề (bước 0); dừng hướng 30 tỷ khi cả A và C trên nền tốt nhất vừa máy đều không hơn bản 14 tỷ ngoài mức nhiễu (khoảng 6 điểm phần trăm với 194 đề). Ngưỡng cụ thể phải ghi vào DECISIONS trước khi đo.

**Phần phản biện đề xuất mà chưa làm**

- Script bước 0 (sinh 194 đề bằng nền chưa tinh chỉnh) chưa viết.
- Dò tốc độ học, nhiều hạt giống, biến thể có LoRA ở bộ định tuyến: để sau khi có kết quả A0.
- Bọc `train_model` để đo riêng bộ nhớ sau khi nạp mô hình: chưa làm; script hiện in đỉnh, bộ nhớ đang dùng và bộ đệm ở cuối lượt.
