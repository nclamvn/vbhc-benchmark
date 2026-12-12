# H_D · Vòng 2: `suy_ban_hanh_v0.3`, ba răng trên tập phát triển mở rộng, `chay_cong_v2.sh`

Kỹ sư D, ngày 10/12/2026. Nhãn: **AI kiểm**. Chưa commit.

**Không mở mẫu kiểm vòng 2.** `suy_nhan.py` và `dung_dau_vao.py` từ chối mọi docid hoặc sha256 nằm trong `mau_kiem_v2.json`, trừ khi `VBHC_CHAY_CONG=2` và sha256 khớp `dong_bang_v2.json`. Tôi chưa tạo `dong_bang_v2.json`.

## 1. Tập phát triển: 42 văn bản

Danh sách ở `scripts/bo_nhan/tap_phat_trien.json`:
- 18 văn bản cũ;
- 24 văn bản "cong" của vòng 1, sha256 khớp `mau_kiem.json`.

**Luật chặn mới:**
- Cấm mọi văn bản của `mau_kiem_v2.json`, trừ khi chạy cổng vòng 2 đóng băng.
- Cấm các văn bản dự phòng vòng 1 (`vai_tro=du_phong`).
- Văn bản "cong" vòng 1 nay được mở.

Đã thử: 219116 (mẫu v2) và 219890 (dự phòng vòng 1) đều bị từ chối, kể cả khi đặt `VBHC_CHAY_CONG=2`, vì chưa có `dong_bang_v2.json`.

## 2. Sửa `suy_nhan` (v0.3, sha256 `b2ebdf8a549155f5…`)

| Lỗi thấy ở vòng 1 | Cách sửa |
|---|---|
| **219026**: tên cơ quan 4 dòng, "Số:" nằm dưới dòng ngày, chủ thể 2 dòng gần chạm hai lề. Chủ thể rơi thành căn cứ, nên mệnh lệnh và căn cứ trượt theo thành `doan`/`muc`. | Khối tên cơ quan là các dòng cột trái liền mạch. Ô 3 là mảnh cột trái đầu tiên sau khối đó. Chủ thể và trích yếu nhận dòng canh giữa dù dài gần chạm hai lề. Nay đồng thuận 14/15 ở chiều bộ 2 → bộ 1. Các chỗ còn lệch là do bộ 2 gán `khac` cho nơi nhận và khối ký. |
| Ký số để trống ("Số: /QĐ-TTg", "ngày   tháng   năm") | Gộp các mảnh cùng hàng, cùng cột ở phần đầu. Ô 3 và ô 4 ra `chac` (219026, 219340, tn-*). |
| **Công điện TTg** (219206, 219340, 220271) | Tách mảnh vắt qua ranh hai cột ("THỦ TƯỚNG CHÍNH PHỦ␣␣CỘNG HOÀ…"). "Số" in đậm vẫn nhận đúng. Gạch kẻ chấm dứt trích yếu. Dòng "… điện:" ra `dien` `chac`. Mục "-…" có dòng tràn thụt treo ra `dien_muc` `chac`, các gạch phải thẳng hàng. Kết quả: 219206 có 39 khối `chac`, 219340 có 29, 220271 có 27, không khối nào sai so với bộ 2. |
| Chỉ số trên (m²) tách thành dòng `doan` riêng (tn-75274) | Gộp vào dòng chứa nó. |
| "PHÓ CHỦ NHIỆM [da…" thành họ tên, nơi nhận phía sau rơi vào phụ lục (220030) | Bỏ phần trong ngoặc vuông trước khi xét in hoa. |
| Cỡ chữ nơi nhận bị kéo lên bởi phụ lục, nên dòng tràn bị gán thành `o12` (tn-87218) | Chỉ đo cỡ chữ trên trang có "Nơi nhận". |

**Số khối trên 42 văn bản** (phần chính, bỏ `khac`):

| Loại | `chac` | `vua` | `khong_ro` |
|---|---|---|---|
| Công văn | 304 | 20 | 6 |
| Thông báo | 498 | 23 | 6 |
| Quyết định | 600 | 9 | 1 |
| Công điện | 97 | 0 | 293 |

Toàn bộ 293 khối `khong_ro` của công điện nằm ở 6 bản quét OCR cấp tỉnh. Kiểm bất biến: không khối nào chỉ dựa vào chữ mà được `chac`.

## 3. Ba răng (ngưỡng giữ nguyên)

| Răng | Kết quả | Số đo |
|---|---|---|
| 1. `rang_doi_chieu` | **ĐẠT** | Bắt 200/200 lỗi cài (67/67/66); 0/50 thay đổi vô hại bị báo nhầm. |
| 2. `rang_vong_biet_truoc` | **ĐẠT** | 490/490 khối `chac` đúng (100%). Trước khi sửa là 486/488: hai lỗi `dien_muc` ở M12-0090 đã hết. |
| 3. `rang_dong_thuan` | **ĐẠT** | Bộ 1 → bộ 2: 1466/1499 (97,8%). Bộ 2 → bộ 1: 1508/1526 (98,8%). Riêng quyết định: 95,5% và 97,6%. |

**Cảnh báo về răng 3.** Nhãn bộ 2 lấy từ chính `scripts/bo_nhan/suy_doc_lap.py` lúc tôi chạy, ghi `sha256_cong_cu = e3a6c7a1b00e3d47…`. Đây là một bản trung gian: không phải bản v1 đã commit (`382747…`), cũng không phải bản trong kho lúc kết thúc (`fd1fb4ec…`), vì tác tử kia đang sửa tệp này. **Phải chạy lại răng 3 khi `doc_lap` vòng 2 được chốt.**

Các chỗ còn lệch ở răng 3 tập trung vào tn-77699 (bộ 2 gán `nn`/`o12` cho Điều 2–3 và nơi nhận) và tn-87218 (bộ 2 tách khối Điều theo dòng). Tôi đã soát tay: nhãn của tôi ở hai văn bản này đúng (AI kiểm).

## 4. Đối chiếu `vb.js` hiện tại (chỉ để chẩn đoán)

`vb.js` sha256 `15032ce0134fa582…`. Mẫu số 1430 khối.

| Kiểu đầu vào | Vai đúng | Ranh giới | Văn bản thấp nhất | Loại thấp nhất | Sai vai không cờ |
|---|---|---|---|---|---|
| Nháp m12 | 97,7% | 93,9% | 84,6% | 94,7% (CĐ) | — |
| Nháp không dòng trống | 97,5% | 92,6% | — | — | — |
| Layout | 98,3% | 97,7% | — | — | 9 |

Theo loại, kiểu nháp m12:

| Loại | Vai | Ranh giới |
|---|---|---|
| Công văn | 94,9% | 96,3% |
| Thông báo | 97,9% | 89,8% |
| Quyết định | 99,5% | 96,6% |
| Công điện | 94,7% | 91,6% |

Cả ba kiểu ra KHÔNG KẾT LUẬN, chỉ vì công điện có 75% khối `khong_ro` (bản quét OCR). Tỉ lệ bất đồng cao nhất là quyết định, 6,1%.

## 5. `chay_cong_v2.sh`

Kịch bản dựng giống `chay_cong.sh`, khác ở các điểm sau:
- đọc `mau_kiem_v2.json`, lấy đường dẫn từ trường `duong_dan`;
- dừng ngay nếu thiếu `VBHC_CHAY_CONG=2`, thiếu `dong_bang_v2.json`, hoặc có sha256 không khớp;
- công văn, thông báo, quyết định thay dự phòng khi công cụ sập (ghi vào `thay.tsv`);
- **công điện không thay**: công cụ sập thì ghi vào `sap.tsv`, và `doi_chieu.js --sap` tính văn bản đó 0% vai, 0% ranh giới, nên cổng không thể ĐẠT. Tôi đã thử nhánh này trên tập phát triển với một văn bản sập giả lập.

`doi_chieu.js` có thêm đúng một tuỳ chọn `--sap`; chạy không có tuỳ chọn này thì kết quả như cũ. sha256 hiện tại là `97c394e5017defe1…`.

## 6. Giới hạn còn lại

1. Bản quét OCR vẫn ra toàn `khong_ro`, vì chưa có chế độ suy theo chữ.
2. Răng 3 đo với một bản `suy_doc_lap` trung gian (xem mục 3).
3. Tập phát triển chỉ có 3 công điện PDF số, cùng một mẫu trình bày TTg.

## 7. Lệnh chạy lại

```sh
cd /home/claude/vbhc-benchmark
sh scripts/bo_nhan/chay_phat_trien.sh /home/claude/hoi_dong/H_D/v2/ra <thư_mục nhãn doc_lap trên 42 văn bản>
VBHC_CHAY_CONG=2 sh scripts/bo_nhan/chay_cong_v2.sh <thư_mục_ra>   # sau khi điều phối commit dong_bang_v2.json
```

Kết quả nằm trong `/home/claude/hoi_dong/H_D/v2/ra/`. Nhãn bộ 2 đã dùng ở `/home/claude/hoi_dong/H_D/v2/nhan2_v1/`.
