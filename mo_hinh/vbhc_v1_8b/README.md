# VBHC v1 8B · bộ tinh chỉnh v6

Bộ tinh chỉnh LoRA cho văn bản hành chính tiếng Việt theo Nghị định 30/2020/NĐ-CP. Ghép với mô hình gốc để thành mô hình mà Bàn soạn thảo VBHC dùng.

| | |
| --- | --- |
| Mô hình gốc | Qwen3-8B của Alibaba Cloud, 8,2 tỷ tham số, giấy phép Apache 2.0. Dùng bản nén 4-bit `mlx-community/Qwen3-8B-4bit` (4,62 GB), tải riêng từ Hugging Face |
| Tệp ở đây | `adapters.safetensors`, 77,6 MB, 19.398.656 tham số (khoảng 0,24% mô hình gốc), cùng `adapter_config.json` |
| Cách huấn luyện | QLoRA bằng `mlx-lm`: hạng 16, hệ số 20, dropout 0,05, 16 lớp cuối, 800 vòng, tốc độ học 1e-5 giảm theo cosine, tiếp từ bộ tinh chỉnh v5 của dự án |
| Dữ liệu huấn luyện | Ba chặng, mỗi chặng tiếp từ chặng trước: v4 trên `m6b/train.jsonl.xz` (2.124 bài), v5 trên `m7/train.jsonl.xz` (1.537 bài), v6 trên `m7b/train.jsonl.xz` (1.137 bài); cấu hình từng chặng ở `m6b/`, `m7/`, `m7b/` trong kho. Văn bản công khai của cơ quan nhà nước (kho v4), đã che thông tin cá nhân của người dân bằng máy; không dùng kho v7 riêng |
| Giấy phép | Apache 2.0, như mô hình gốc. Thay đổi so với mô hình gốc: thêm bộ tinh chỉnh này |
| Kiểm tệp | `shasum -a 256 -c SHA256SUMS` |

## Kết quả đã đo

Trên bộ đề VBHC-Bench 285 câu của kho này, chạy với giao thức 2.1 (tra cứu căn cứ trong máy rồi điền số và ngày tất định): tổng hợp 75,9 (mô hình gốc 60,5); soạn văn bản 34/40 bài sạch lỗi viện dẫn, vai và thời điểm; trích thông tin 99,5. Trên M1 Max 32 GB: khoảng 34 token mỗi giây, trung vị 26 giây một bản nháp và 11 giây một lần trích. Chi tiết ở `docs/m7_bao_cao.md`, `docs/m10_0_bao_cao.md`, `docs/kien_truc_ban_soan_thao.md`.

Các số này đo với `mlx-lm` 0.32.2 và `mlx` 0.32.4. Trên máy đó, đầu ra trùng từng ký tự với các tệp trong `ket_qua/m7b/`. Đổi máy hoặc đổi bản thư viện thì chạy lại `python3 ban_soan_thao/kiem_k1.py mac` trước khi tin các số trên.

## Dùng để làm gì, không dùng để làm gì

Dùng để soạn nháp bốn loại văn bản đã học (công văn, thông báo, quyết định cá biệt, công điện) và trích số ký hiệu, ngày, loại, trích yếu. Luôn có người đọc, sửa và ký.

Không dùng làm nguồn tra cứu pháp luật: căn cứ pháp lý mô hình dẫn đúng chỗ mới khoảng một nửa. Chưa học chỉ thị, kế hoạch, báo cáo, tờ trình. Tìm lỗi thể thức thì luật viết tay trong kho làm tốt hơn mô hình (95,7 so với 31,9).

## Thông tin cá nhân

Văn bản huấn luyện đã qua bước che tự động họ tên, số điện thoại, số định danh của người dân; tên cán bộ ký văn bản công khai được giữ. Việc kiểm tay do người thật làm thì **chưa có**, mới có lượt của chuyên gia mô phỏng (AI). Quét 489 đầu ra đã công bố của mô hình: 0 số điện thoại, 0 dãy 9 hoặc 12 chữ số, 0 địa chỉ thư điện tử. Mô hình vẫn có thể viết ra tên người có trong văn bản công khai mà nó đã học.

Nếu thấy mô hình viết ra thông tin cá nhân của người dân, xin mở một issue trên kho, không dán lại thông tin đó.
