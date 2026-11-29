# VBHC · Bộ dữ liệu và bộ đánh giá văn bản hành chính tiếng Việt

Bộ dữ liệu mở và bộ đánh giá đo năng lực soạn và rà soát văn bản hành chính đúng thể thức Nghị định 30/2020/NĐ-CP. Kèm mốc so sánh từ các mô hình mở nhỏ.

**Đây là bản pilot.** Theo QĐ-08, các việc cần người (kiểm thông tin cá nhân, xác nhận luật, kiểm đáp án) trong pilot do AI làm và được ghi nhãn "mô phỏng". Chưa có người kiểm lại.

## Hiện trạng (29/11/2026, bản `v0.2-pilot`)

| Thành phần | Trạng thái | Tài liệu |
| --- | --- | --- |
| Kho văn bản v7: 7.876 văn bản thật 2020–11/2026, 41.096 trang, ba vòng cào lọc | Đạt ở mức pilot (mô phỏng) | `docs/goi_ket_qua_pilot.md`, `docs/m8_ke_hoach.md` |
| Nguồn sự thật bộ máy (108 bản ghi) và chỉ mục 24.874 văn bản quy phạm | Đạt | `sot/`, `scripts/sot_bo_may.py` |
| Bộ đánh giá VBHC-Bench: 285 câu, ba nhiệm vụ, bộ kiểm trung thực | Đạt ở mức pilot (mô phỏng) | `docs/m3_bo_danh_gia_bao_cao.md` |
| Mô hình pilot: Qwen3-8B v6 + giao thức 2.1, tổng hợp 75,9, hạng 1/11 | Đạt, chạy offline trên MacBook | `docs/chay_offline_v6.md`, `docs/m7_bao_cao.md` |
| v7 học trên kho v7 | Không qua cổng, chưa thay v6 | `docs/m9_bao_cao.md` |
| Đo suy luận | Giữ chạy đơn, bỏ giới hạn lệnh Metal (nhanh 1,37 lần) | `docs/m10_0_bao_cao.md` |
| Người thật kiểm thông tin cá nhân và chấm nội dung | Chưa | |

Kho v7 và bộ tinh chỉnh v6 chưa công bố công khai. Chia sẻ theo từng nơi nhận cho tới khi có người thật kiểm thông tin cá nhân.

## Chấm một mô hình

```bash
# tệp trả lời: mỗi dòng {"id": "...", "tra_loi": "..."}, id lấy từ m3/test_de.jsonl
python3 scripts/cham_diem.py ket_qua/<ten>.jsonl
python3 scripts/bang_diem.py ket_qua/*_diem.json
```

Luôn báo điểm kèm mốc luật viết tay (`m3/moc_luat.jsonl`): mốc này đạt 95,7 ở T2 và 86,7 ở T3 mà không cần mô hình ngôn ngữ.

## Dữ liệu ở đâu

Tệp lớn nằm trên Google Drive, thư mục `VBHC_Dataset_v1_2026-11-20/Vong4_2026-11-21_QD09`. Repo này giữ:

- `scripts/`: mã mọi bước cào, lọc, OCR, làm sạch, đối chiếu, xuất, dựng bộ đánh giá, chấm.
- `engine/`: engine tinh lọc và 180.308 claims có dẫn chứng của bản v4 (`engine/domains/vbhc_v4/claims.jsonl.xz`).
- `m3/`: đề, đáp án, tập huấn luyện và thẩm định, bảng chia tập theo cụm.
- `meta/`: manifest SHA-256 của các tệp đã tải, kết quả kiểm, số liệu kiểm độc lập.
- `docs/`: báo cáo từng mốc, hướng dẫn chấm, data card.

## Tái lập

Đã diễn tập ngày 24/11/2026 từ một bản clone sạch.

| Việc | Chỉ cần repo | Kết quả diễn tập |
| --- | --- | --- |
| Chấm điểm, bảng điểm, dựng lại các mốc không mô hình | Có | Chạy được |
| Dựng lại bộ đánh giá từ toàn văn | Cần `toan_van_v4.jsonl` từ Drive | Ra đúng từng byte như `m3/` (`VBHC_TOAN_VAN=<tệp> python3 scripts/m3_dung_bo.py`) |
| Kiểm lại registry bằng engine | Cần gói bản chụp `goi_snap_v4.tar.xz.phan00`–`phan15` từ Drive | Ra đúng build digest `e2d15831dda6bf98`, 0 cổng cắn |
| Cào lại từ đầu | Cần mạng và các cổng còn giữ trang cũ | Chưa diễn tập |

Lệnh kiểm lại registry:

```bash
cd engine && xz -dk domains/vbhc_v4/claims.jsonl.xz
cat <thư mục tải về>/goi_snap_v4.tar.xz.phan* | xz -dc | tar -C domains/vbhc_v4 -xf -
python3 refinery.py domains/vbhc_v4 | tail -2   # phải ra build digest e2d15831dda6bf98 và VALIDATION PASSED
```

Bản chụp toàn văn trong gói là bản đã che thông tin cá nhân, giống tệp toàn văn công bố.

## Giấy phép

Mã nguồn theo Apache 2.0 (`LICENSE`). Dữ liệu dự án theo CC BY 4.0, có ghi nguồn bắt buộc cho từng cổng (`LICENSE-DATA.md`).

## Mô hình pilot (29/11/2026)

Qwen3-8B tinh chỉnh QLoRA bản v6, giao thức 2.1: tổng hợp 75,9 (Qwen3-8B gốc 60,5), soạn văn bản 85,4% bài sạch và 0,05 viện dẫn sai mỗi bài, trích thông tin 99,5, chấm mù nội dung 4,38/8 (mô phỏng AI). Tìm lỗi thể thức nên dùng luật viết tay (95,7). Các bản trước (v4 ở `v0.1-pilot`, M4–M5) xem `docs/m6b_bao_cao.md`, `docs/m4_m5_bao_cao.md`.

## Bảng xếp hạng và tái lập

- Bảng xếp hạng là [BANG_XEP_HANG.md](BANG_XEP_HANG.md), tính lại bằng `python3 scripts/bang_xep_hang.py`.
- Kiểm tái lập từ bản clone sạch bằng `bash scripts/kiem_tai_lap.sh`. Thêm `VBHC_TOAN_VAN=<toan_van_v4.jsonl>` để dựng lại cả bộ đo và tập huấn luyện. Kết quả kiểm ngày 27/11/2026: khớp từng byte ở cả 9 bước, gồm kho v7 và tập v7c.
- Nhật ký quyết định nằm ở [DECISIONS.md](DECISIONS.md), từ QĐ-01 đến QĐ-18 và các ghi chú M8–M10.
