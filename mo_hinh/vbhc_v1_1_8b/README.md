# VBHC v1.1 8B · bộ tinh chỉnh B1 (QĐ-62, luật 13)

Bộ tinh chỉnh LoRA cho văn bản hành chính tiếng Việt. Khác v6 ở một điểm: học thêm **luật 13**, thông tin không có trong đầu vào thì để trống
("…", "ngày … tháng … năm …", "[Họ và tên]") cho người soạn điền, không điền sẵn.

| | |
| --- | --- |
| Mô hình gốc | Qwen3-8B (Alibaba, Apache 2.0), bản 4-bit `mlx-community/Qwen3-8B-4bit`, tải riêng |
| Tệp ở đây | `adapters.safetensors`, `adapter_config.json` |
| Cách huấn luyện | Tiếp từ v6 (`mo_hinh/vbhc_v1_8b`), cấu hình y như v6 (QLoRA `mlx-lm`, hạng 16, hệ số 20, 16 lớp, 3.072 token, 800 vòng, tốc độ học 1e-5 giảm cosine). Chọn vòng 800 theo val loss. Máy: MacBook Pro M1 Max 32 GB |
| Dữ liệu | `m16` dựng bằng `scripts/m16_du_lieu_l13.py` từ tập v6 (`m7b/train.jsonl.xz`, bản đã che biển số): làm trống ngày, số liệu, tên người, tên cơ quan không có trong đầu vào; sửa lỗi che của tập v6. 1.071 bài huấn luyện, 111 bài kiểm định. Qua 4 vòng AI kiểm (mô phỏng, không phải người) |
| Giấy phép | Apache 2.0 |
| Kiểm tệp | `shasum -a 256 -c SHA256SUMS` |

## Kết quả đo (194 bài: 41 đề m3 T1 + 153 đề m12, cấu hình sản phẩm m11, `scripts/do_qd62.py`)

| Chỉ số | v6 | VBHC v1.1 8B |
| --- | --- | --- |
| Bài có thông tin máy tự thêm (bất kỳ) | 77,3% | 39,2% |
| Tên người tự thêm | 6,2% | 2,1% |
| Tên cơ quan tự thêm | 25,3% | 26,8% |
| Ngày tự thêm | 71,1% | 12,4% |
| Số liệu tự thêm | 6,7% | 3,6% |
| Địa danh thành "[Họ và tên]" | 38,1% | 0,0% |
| Tên bộ bị nuốt | 28,4% | 3,1% |
| Chỗ trống mỗi bài | 13,1 | 16,7 |
| Điểm T1 | 98,2 | 98,4 |
| Điểm thể thức | 93,3 | 93,4 |
| Nội dung, chấm mù 13 đề, 0–6 (AI kiểm, mô phỏng) | 2,62 | 2,92 |

Theo cổng ghi trước (DECISIONS.md, QĐ-62) bản này **trượt 2 cổng**: ten_nguoi, bo_truong_hong. Đầu mối nghiệm thu quyết nhận: 18/12/2026, đầu mối Nguyễn Cảnh Lâm chọn "Nhận B1 làm v1.1" sau khi xem số đo, kèm vòng QĐ-63 sửa bộ đếm và dữ liệu. Bản này tốt hơn v6 ở các chỉ số trên trừ tên cơ quan tự thêm. Còn giới hạn: bộ bắt tên cơ quan dựa trên sổ bộ máy nên sót tổ chức ngoài sổ;
số đo trên là do máy đếm, chưa có người thật chấm. Luôn có người đọc, điền chỗ trống, sửa và ký.

Lùi về v6: chép khối `truoc_do` trong `mo_hinh/mac_dinh.json` đè lên khối chính.
