Phản biện mô phỏng (AI đóng vai kỹ sư hệ thống MLX, không phải người thật)

# Phản biện hệ thống: QLoRA Qwen3-30B-A3B trên M1 Max 32 GB

Ký hiệu: `lm/` = `tham_dinh/mlx-lm/mlx_lm` (v0.32.2), `mx/` = `tham_dinh/mlx/mlx` (v0.32.4), `sh` = `scripts/do_moe_mac.sh`. Không chạy được MLX ở đây; mọi số GB cho 30B vẫn là ước tính.

## (a) Từng luận điểm

| Luận điểm | Kết luận | Bằng chứng |
|---|---|---|
| Đếm LoRA: A 4,46 triệu, B 281,3 triệu, mặc định 281,8 triệu | ĐÚNG | `lm/tuner/lora.py:173-178`; `lm/models/qwen3_moe.py:53-56,122-123`; mặc định gồm `mlp.gate`: `lm/tuner/utils.py:95-111` |
| LoRA fp32; Adam mặc định, 2 trạng thái | ĐÚNG | `lm/lora.py:49,290-291`; `lm/tuner/lora.py:88-93`; `optimizers.py:523-524` (đọc bằng `git show`) |
| Bộ điều hợp = 4 × fp32, cộng thẳng vào đỉnh | CHƯA ĐỦ CĂN CỨ | Là cận trên ở cuối lan truyền ngược; ở pha loss chưa có gradient (3×). Số của chính bài (40 lớp 12,88 < 16 lớp 13,04) trái mô hình cộng |
| "Một bản logits fp32 = 1,8 GB" | SAI | scales của cả hai nền là BF16 (đầu tệp safetensors công khai) nên logits là bf16, 0,91 GB (`mx/ops.cpp:4957`). Loss và VJP chạy nhân GPU, trả bf16 (`mx/fast.cpp:233-238,284-288`). Cả pha loss ≈ 1,83 GB |
| Phần thêm 3,7–4,8 GB "chủ yếu logits, không phụ thuộc mô hình" | CHƯA ĐỦ CĂN CỨ | Logits giải thích dưới một nửa; `--mask-prompt` không giảm logits (`lm/tuner/trainer.py:92-99`). Attention đầu 128 chiều, bf16, causal dùng nhân hợp nhất, không có ma trận L×L (`mx/fast.cpp:927-929,983-1010`). Giả thuyết thay thế, chưa kiểm: nhánh LoRA fp32 (`lm/tuner/lora.py:95-98`) trên các phép chiếu MLP rộng, tăng theo bề rộng lớp, khớp chênh 8B→14B (+0,5 GB) |
| MoE có khoản nổ bộ nhớ không | KHÔNG; bài thiếu chi tiết | Chỉ số luôn được sắp (`lm/models/switch_layers.py:204-208`) nên gradient đi qua `segmented_mm`, không tạo tích ngoài theo token (`mx/primitives.cpp:140-154,3828-3829`). Bỏ sót: mỗi tensor 8L hàng × 2048 × 2 B ≈ 99 MB, khoảng 1 GB tạm thời mỗi lớp khi lan truyền ngược |
| Ghim tới `max_recommended_working_set_size` | ĐÚNG, có điều kiện | `trainer.py:231`, `lm/utils.py:74-83`; chỉ hiệu lực từ macOS 15 (`mx/backend/metal/resident.cpp:21`); phần vượt chỉ không được ghim (`resident.cpp:179-183`). Không cần sudo |
| gc 95 %; dọn bộ đệm mỗi bước | ĐÚNG | `mx/backend/metal/allocator.cpp:64,132-138`; `trainer.py:22-24,332`. Cờ `--clear-cache-threshold` không được truyền (`lm/lora.py:272-283`) |
| "Trần cấp phát" min(1,5×, 95 % RAM) | SAI bản chất | Số đúng (`allocator.cpp:63`) nhưng chỉ là ngưỡng chờ tác vụ (`mx/transforms.cpp:278-291`); `malloc` không từ chối |
| Đỉnh đo là gì | Bài không nêu | Đỉnh bộ nhớ đang dùng, không gồm bộ đệm, gồm trọng số và val (`allocator.cpp:166-167`). Trong một bước, dùng + đệm có thể lên 0,95 × GHIM dù đỉnh thấp hơn |
| Nền = cỡ tệp | ĐÚNG | Không mmap, không lazy (`lm/utils.py:601-602`); tệp thật 14,00 và 17,17 GB |
| `keys` khớp tên mô-đun | ĐÚNG | `lm/tuner/utils.py:114`; `mlp.gate` không bị gắn |
| 30 vòng, 30 bài: mỗi bài một lần | ĐÚNG | `trainer.py:136-145`; val vẫn chạy ở vòng 1 và 30 (`trainer.py:285-287`) |
| Biểu thức phân tích nhật ký | ĐÚNG một phần | Khớp `lm/cli_ui.py:211-216` (đã thử). Hỏng khi tok/s ≥ 1.000 (dấu phẩy). `Peak mem`, `Tokens/sec` không còn được in |

## (b) Lỗi nghiêm trọng, theo mức

1. **Script xoá bản tải 14–17 GB vì lý do ngoài bộ nhớ** (`sh:75,82,92-93`): lỗi mạng, Traceback bất kỳ, swap toàn hệ thống tăng 1 MB do ứng dụng khác, hoặc bước phân tích ném lỗi nên thiếu dòng KQ.
2. **Script vẫn đo B trên nền 17,2 GB khi A đạt** (`sh:88-89`) dù bản thẩm định đã kết luận 25–27 GB, vượt GHIM: rủi ro swap nặng, không thêm thông tin.
3. **Ngoại suy "phần thêm cố định" sai kiểu dữ liệu, chưa kiểm.** Hai điểm đo là mô hình đặc, LoRA trên mọi lớp, và chưa rõ có đo bằng đúng bản mlx này. MoE với LoRA chỉ ở attention là chế độ khác.
4. **Cổng "≤ GHIM" không có biên** và bỏ qua macOS < 15. Sát 0,95 × GHIM bộ cấp phát thu hồi liên tục.
5. Đo lường yếu: không tách nền thật; `giay` gồm thời gian tải; tok/s chỉ đếm token không bị che; chọn bài theo ký tự; KQ không đạt cũ chặn chạy lại (`sh:48`); `curl | bash` với `git pull` không đóng stdin.

## (c) Ước tính của tôi (L = 3.008 sau đệm)

Pha loss S₁ = 2 × L × 151.936 × 2 B = 1,83 GB. Pha một lớp MoE khi lan truyền ngược S₂ ≈ 1,0–1,6 GB cho A. Phần thêm nằm giữa max(S₁, S₂) và S₁ + S₂, cộng 0,2–0,5 GB. Với B: tham số + Adam 3,38 GB, gradient tới 1,05 GB, S₂ ≈ 2,5–3,5 GB do nhánh LoRA fp32 và dropout trên 8L hàng.

| | Nền 14,0 | Nền 17,2 |
|---|---|---|
| A | 16,1–18,0 (giữa 17,1) | 19,3–21,2 (giữa 20,3) |
| B | 21,1–24,3 (giữa 22,9) | 24,3–27,5 (giữa 26,1) |

So với bài: A thấp hơn khoảng 1 GB, kết luận khả thi vẫn đứng. B rộng hơn; trên nền 14,0, nếu GHIM = 22,9 GB thì là năm ăn năm thua, không phải "sát trần". Phép phân biệt: A nền 14,0 đo ≤ 17,5 GB thì giả thuyết logits của bài bị bác; ≥ 18 GB thì ước tính của tôi sai.

## (d) Đề xuất sửa

1. Bỏ tự xoá, hoặc chỉ xoá khi có lỗi hết bộ nhớ hay đỉnh > trần.
2. Swap: dung sai 256 MB; ghi thêm `vm_stat` và `kern.memorystatus_vm_pressure_level`.
3. Chỉ chạy B khi đỉnh A + 4,5 GB ≤ trần; bỏ M2 nếu M1 hỏng vì bộ nhớ.
4. Bọc `train_model` thay cho `runpy`: in `mx.get_active_memory()` sau khi nạp, gọi `mx.reset_peak_memory()`, cuối in `mx.get_cache_memory()`.
5. Cổng hai mức: ĐẠT ≤ 0,90 × GHIM, SÁT đến GHIM; ghi điều kiện macOS ≥ 15.
6. In số token thật của 30 bài; regex nhận dấu phẩy; đo giây mỗi bước; chỉ bỏ qua KQ đã DAT.
7. `git pull </dev/null`; tải script về tệp rồi chạy.
8. Bản thẩm định: logits bf16 × 2; "trần cấp phát" thành "ngưỡng chờ"; nêu `sudo sysctl iogpu.wired_limit_mb` làm đổi GHIM; giải thích số 12,88/13,04; với B thử rank 4–8.
