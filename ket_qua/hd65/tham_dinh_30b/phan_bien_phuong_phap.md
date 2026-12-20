Phản biện mô phỏng (AI đóng vai nhà nghiên cứu lượng tử hoá, không phải người thật)

# Phản biện phương pháp: thẩm định 30B trên MacBook (20/12/2026)

Phần đối chiếu mã của bản thẩm định đúng. Ba chỗ hỏng: lý do loại 2 bit sai logic, tiêu chí dừng không công bằng và chưa chạy được, bỏ sót nền 2507 có bộ định tuyến 8 bit. Chưa có số đo chất lượng công bố nào cho hai nền ứng viên.

Mã: `/home/claude/tham_dinh/mlx-lm/mlx_lm/`. Cấu hình và dung lượng repo đọc từ `config.json` và API tệp Hugging Face ngày 20/12/2026.

## (a) Từng luận điểm

| # | Luận điểm | Phán | Bằng chứng |
|---|---|---|---|
| 1 | mixed-3-4: 16,9% ở 4 bit; bộ định tuyến, q/k/o 3 bit; không chưng cất | ĐÚNG | `convert.py:28-30, 61-75`; `config.json` repo: 83,1% trọng số 3 bit, `gate` 3 bit cả 48 lớp. Thẻ ghi mlx-lm 0.24.0; công thức v0.24.1 trùng (tag v0.24.0 không tải được) |
| 2 | "3,67 bit" đặt cạnh "4 bit" | SAI đơn vị | 3,67 đã cộng 0,5 bit scale-bias. Cùng đơn vị: 3,67 so với 4,50, hay 3,17 so với 4,00 danh nghĩa |
| 3 | "Gần như 3 bit làm tròn thường, nền yếu nhất" | ĐÚNG cấu tạo; CHƯA ĐỦ CĂN CỨ về mức hại | Bản 3 bit thuần 13,36 GB, bản này 14,00 GB. Không tìm thấy số đo cho Qwen3-30B-A3B 3 bit. Gián tiếp: GPTQ 3,03 bit trên bốn MoE mất 1,5–3,7 điểm (arxiv.org/abs/2508.01625) |
| 4 | Bộ định tuyến 3 bit | ĐÚNG, nói thiếu | `models/qwen3_moe.py:325-332`: mlx-lm v0.32.2 tự ép `mlp.gate` lên 8 bit. M1: 3 bit; M2: 4 bit; `2507-4bit` và `2507-4bit-ODWQ`: 8 bit |
| 5 | DWQ từ thầy 6 bit, thẻ không có số đo | ĐÚNG | huggingface.co/mlx-community/Qwen3-30B-A3B-4bit-DWQ. `quant/dwq.py:89-96` chỉ học scales, biases; dữ liệu mặc định tulu-3 (`dwq.py:283`), lợi ích cho tiếng Việt chưa kiểm |
| 6 | Fuse làm mất phần DWQ | ĐÚNG với mã, quá rộng | `tuner/lora.py:57-63, 144-147`; `models/switch_layers.py:150-171`. Chỉ mô-đun có LoRA bị lượng tử lại (cấu hình A: 1% trọng số, qua `LoRALinear.fuse`). Chưa nêu: chính phần cập nhật LoRA cũng bị làm tròn, trên cả hai nền |
| 7 | Hàng 7: "không dùng 2 bit vẫn đứng nhờ mã fuse" | SAI logic | Giữ bộ điều hợp rời thì fuse không chạy. Bảng Unsloth đo chênh loss huấn luyện: 0,009 (Q4), 0,028 (NF4), 0,044 (IQ2), nhiễu nền 0,005, không có hàng 3 bit (unsloth.ai/docs/models/qwen4/train) |
| 8 | Không khai `keys` thì gắn cả bộ định tuyến | ĐÚNG | `tuner/utils.py:95-111` |
| 9 | Không huấn luyện bộ định tuyến là thông lệ | CHƯA ĐỦ CĂN CỨ | Unsloth tắt mặc định (unsloth.ai/docs/models/tutorials/qwen3-how-to-run-and-fine-tune); MoE-Sieve (arxiv.org/abs/2603.24044) và HELLoRA (arxiv.org/abs/2605.18795) có huấn luyện; arxiv.org/abs/2610.26370: không lợi rõ |
| 10 | A "khả thi, mức tin cao" | CHƯA ĐỦ CĂN CỨ | Chưa đo MoE; suy từ hai điểm mô hình đặc (`ngan_sach.py:23-25`) |
| 11 | "MoE là lý do khả thi" | SAI một phần | Cả 30,5 tỷ trọng số vẫn nằm trong RAM; MoE giảm thời gian, không giảm bộ nhớ nền |
| 12 | 81,6% MMLU của một bản Qwen4 | Không truy được nguồn | Bản thẩm định không dẫn |

## (b) Phản đối nghiêm trọng, xếp theo mức

1. **Tiêu chí dừng không công bằng, chưa vận hành được.** B4 tiếp từ B2 (800 bước m16), dừng ở vòng 600, LoRA phủ cả MLP: 25,69 triệu tham số (`ngan_sach.py:19-21`). Cấu hình A chỉ có 4,5 triệu ở attention. So A với B4 trộn bốn biến: cỡ mô hình, nơi gắn LoRA, lịch sử huấn luyện, mức nén. "Huấn luyện đủ", "vượt", "các cổng đã ghi" chưa định nghĩa. B4 đã trượt cổng QĐ-64; mốc sản phẩm là v1.1.
2. **Thiếu đối chứng rẻ nhất:** sinh 194 đề bằng nền 30B chưa tinh chỉnh. Phép này đo thẳng "rủi ro chính" của mục 7, không tốn bộ nhớ huấn luyện.
3. **"Chỉ attention" trái bằng chứng công bố gần nhất.** arxiv.org/abs/2610.26370 trên Qwen3-30B-A3B-Base: attention thấp nhất (61,7% so với 68,6% khi gắn vào chuyên gia), quên nhiều nhất (MMLU-Pro −10,4). Điều kiện khác xa (80.000 mẫu, BF16, rank 64–256), nên chỉ đủ để không coi A là cấu hình cuối. Unsloth cho Qwen4 lại bắt đầu bằng attention. Phải đo.
4. **Bỏ sót nền 2507.** Thẻ Qwen (huggingface.co/Qwen/Qwen3-30B-A3B-Instruct-2507): không có chế độ suy nghĩ; so với bản cũ không suy nghĩ, MMLU-Pro 69,1 → 78,4, WritingBench 72,2 → 85,5; MultiIF giảm 70,8 → 67,9. Số hãng tự báo, độ chính xác đầy đủ. Dùng 2507 thì "30B hơn 14B" không còn là kết luận về cỡ mô hình.
5. **Rủi ro kết luận sai.** Với 194 đề, tỷ lệ 15,5% có khoảng tin 95% khoảng ±5 điểm; B4 trượt vì 0,3 điểm thể thức; chấm mù 13 đề không đủ lực. Một hạt giống, 11 cổng.
6. **Nguy cơ học thiếu ở A:** 16/48 lớp (33% chiều sâu, 14B là 40%), tham số ít hơn B4 5,7 lần, cùng tốc độ học 1e-5. Thua khi đó là âm tính giả.

## (c) Đề xuất sửa

**Bản thẩm định**

- Ghi "3,67 bit/trọng số (3,17 danh nghĩa) so với 4,50 (4,00)".
- Hàng 7: "Loại 2 bit vì MLX chỉ có làm tròn thường hoặc DWQ ở 2 bit, và GPTQ 2,06 bit trên MoE mất 5–10 điểm (arXiv 2508.01625); bảng Unsloth không chứng minh điều này." Nêu rõ lập luận ấy cũng làm yếu M1.
- Fuse: "Giữ rời là bắt buộc vì lượng tử lại làm tròn cả phần LoRA; với DWQ còn mất scales, biases đã học ở mô-đun được trộn."
- Mục 1: đổi "mức tin cao" thành "dự kiến đạt, chờ A0"; tách "vừa bộ nhớ" khỏi "đáng làm".
- Thêm số bit bộ định tuyến từng nền và nền 2507. `2507-4bit-DWQ` nặng 19,08 GB (nhóm 32), đỉnh ước 22,9–24,0 GB, không vừa.

**Kế hoạch thí nghiệm** (ngưỡng ghi trước)

1. Bước 0: sinh 194 đề, đo cổng QĐ-64 và val loss đủ 111 bài cho nền chưa tinh chỉnh: M1, M2, một nền 2507 cỡ 17,18 GB (`2507-4bit`; `2507-4bit-ODWQ` chỉ khi xác minh được phương pháp, thẻ để trống), kèm 14B gốc. Ổ còn 22 GB: mỗi lần một nền. Giữa 14 và 17 GB không có bản nào khác (không có 3bit-DWQ, mixed_3_6).
2. A0 thêm cấu hình giữa bằng mlx-lm sẵn có: rank 4 cho attention và chuyên gia (1,1 GB), rank 8 (2,3 GB), hoặc rank 16 chỉ `down_proj` (1,5 GB); thêm attention 48 lớp. Chỉ gắn chuyên gia nóng (MoE-Sieve, HELLoRA) đòi sửa `LoRASwitchLinear`; chưa đáng làm.
3. Đối chứng công bằng: 14B từ nền gốc trên m17, hoặc 30B đi hai chặng như B4. Dò 2–3 tốc độ học cho A.
4. So theo cặp trên 194 đề (McNemar), ít nhất 2 hạt giống. Không dừng hướng 30B chỉ vì A trên M1 thua.
5. Bộ định tuyến: mặc định đóng băng; thử một biến thể có LoRA bộ định tuyến trên M1 (giả thuyết, theo arxiv.org/abs/2603.02217, vốn xét cắt tỉa chứ không phải lượng tử hoá).
