# Bộ nhãn vai trò khối (QĐ-40) — lược đồ

**Nguồn nhãn:** không có nhãn nào ở đây do văn thư gắn.
- `suy_ban_hanh_v0.2` là nhãn suy tất định từ PDF đã ban hành (định dạng do văn thư thật trình bày, còn vai thì do máy suy).
- `doc_lap_v1` là bộ suy thứ hai, do một tác tử khác viết mà không đọc `vb.js` hay bộ suy kia.
- Mọi số đo đều ghi **AI kiểm**.

## Bộ vai: định nghĩa theo ô của NĐ 30/2020, Phụ lục I, Mục IV (không lấy từ `vb.js`)

| Vai | Ô NĐ 30 | Định nghĩa |
|---|---|---|
| `quoc_hieu` | 1 | Dòng "CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM" |
| `tieu_ngu` | 1 | Dòng "Độc lập - Tự do - Hạnh phúc" |
| `co_quan` | 2 | Tên cơ quan chủ quản và cơ quan ban hành (mỗi dòng một khối) |
| `so_ky_hieu` | 3 | "Số: …/…" |
| `dia_danh_ngay` | 4 | "…, ngày … tháng … năm …" |
| `ten_loai` | 5a | Tên loại văn bản in hoa |
| `trich_yeu` | 5a | Trích yếu dưới tên loại (một khối, có thể nhiều dòng) |
| `vv` | 5b | Trích yếu công văn "V/v …" |
| `do_khan` | 10b | KHẨN, THƯỢNG KHẨN, HỎA TỐC |
| `kinh_gui` | 9a | Nhãn "Kính gửi:" (cả nơi nhận khi cùng dòng) |
| `kinh_gui_muc` | 9a | Mỗi nơi nhận dưới "Kính gửi:" |
| `chu_the` | 6 | Thẩm quyền ban hành in hoa trước căn cứ ("THỦ TƯỚNG CHÍNH PHỦ") |
| `dien` | 9a (công điện) | Dòng "THỦ TƯỚNG CHÍNH PHỦ điện:" / "… điện:" của công điện |
| `dien_muc` | 9a (công điện) | Mỗi nơi nhận "- …" dưới dòng "… điện:" |
| `can_cu` | 6 | Mỗi dòng căn cứ ban hành ("Căn cứ…", "Xét…", "Theo đề nghị…") |
| `menh_lenh` | 6 | "QUYẾT ĐỊNH:" |
| `dieu` | 6 | Đoạn bắt đầu bằng "Điều n." |
| `muc` | 6 | Đề mục in hoa trong thân, hoặc mục La Mã ("I. …") |
| `doan` | 6 | Đoạn văn thân còn lại, kể cả gạch đầu dòng, điểm a), b) |
| `nn_tieu` | 9b | "Nơi nhận:" |
| `nn` | 9b | Mỗi mục nơi nhận, kể cả "Lưu: …" |
| `o12` | 12 | Ký hiệu người soạn, số lượng bản |
| `ky_chuc_vu` | 7a, 7b | Quyền hạn, chức vụ người ký (mỗi dòng một khối) |
| `ky_ho_ten` | 7c | Họ tên người ký |
| `pl_tieu` | — | Tiêu đề phụ lục |
| `khac` | — | Số trang, đầu trang, dấu, chữ ký số, ô bảng: không tính điểm |

**Ánh xạ sang `vb.js`**, nằm trong `scripts/bo_nhan/anh_xa.json` và chỉ dùng lúc đối chiếu:

| Vai bộ nhãn | Vai `vb.js` |
|---|---|
| `quoc_hieu` | `dau.qh` |
| `tieu_ngu` | `dau.tn` |
| `co_quan` | `dau.cq` |
| `so_ky_hieu` | `dau.so` |
| `dia_danh_ngay` | `dau.dd` |
| `do_khan` | `khan` |
| `kinh_gui` | `kinh_gui` |
| `kinh_gui_muc` | `kinh_gui.muc` |
| `muc` | `muc` hoặc `muc_la_ma` |
| `o12` | `nn_o12` |
| `ky_chuc_vu` | `ky` |
| `ky_ho_ten` | `hoTen` |
| Các vai còn lại | Trùng tên |

## Tệp nhãn
`<docid>.nhan.json`:

```json
{"docid": "...", "nguon_nhan": "suy_ban_hanh_v0.2", "sha256_pdf": "...", "sha256_cong_cu": "...",
 "khoi": [{"vai": "can_cu", "o_nd30": "6", "chu": "...", "trang": 1, "bbox": [x0, y0, x1, y1],
           "do_tin": "chac|vua|khong_ro", "dau_hieu": {"co_pt": 14.0, "dam": false, "nghieng": true, "can": "deu", "thut_pt": 28.3}}]}
```

**Mức độ tin:**
- Khối mà vai chỉ dựa vào chữ (ví dụ chữ "Điều") thì không được ghi `chac`.
- Phụ lục, bảng và đường kẻ dạng nét vẽ được ghi `khong_ro`.
- `dau_hieu` phải là số đo thật lấy từ PDF.

## Phạm vi chấm (bổ sung trước khi chạy cổng)
Chỉ chấm phần chính, từ đầu trang đến hết khối ký và nơi nhận. Mỗi khối có thêm trường `"phan": "chinh" | "phu_luc"`; khối phụ lục được loại khỏi mẫu số và báo riêng.
Với PDF có lớp chữ OCR (bản quét), độ tin cao nhất là `vua`, nên các khối này không vào mẫu số.

## Cổng (đặt trước, QĐ-40)
Mẫu số là các khối `chac` mà cả hai bộ suy cùng gán một vai.
- **Kiểu nháp:** vai đúng ≥ 98% tính gộp mọi khối; không văn bản nào dưới 93%; không loại nào dưới 96%; ranh giới đúng ≥ 95%.
- **Kiểu layout:** không có khối nào sai vai mà không có cờ.
- **KHÔNG KẾT LUẬN:** khi khối `khong_ro` hoặc bất đồng vượt 10% số khối của bất kỳ loại nào.
