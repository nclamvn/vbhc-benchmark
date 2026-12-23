# VBHC · Bộ dữ liệu và bộ đánh giá văn bản hành chính tiếng Việt

> Mục tiêu và nguyên tắc nền của dự án: [docs/TRIET_LY.md](docs/TRIET_LY.md)

Bộ dữ liệu mở và bộ đánh giá đo năng lực soạn và rà soát văn bản hành chính đúng thể thức Nghị định 30/2020/NĐ-CP. Kèm mốc so sánh từ các mô hình mở nhỏ.

**Đây là bản pilot.** Theo QĐ-08, các việc cần người (kiểm thông tin cá nhân, xác nhận luật, kiểm đáp án) trong pilot do AI làm và được ghi nhãn "mô phỏng". Chưa có người kiểm lại.

## Hiện trạng (10/12/2026)

| Thành phần | Trạng thái | Tài liệu |
| --- | --- | --- |
| Kho văn bản v7: 7.876 văn bản thật 2020–11/2026, 41.096 trang, ba vòng cào lọc | Đạt ở mức pilot (mô phỏng); chưa công bố, chia sẻ theo nơi nhận | `docs/goi_ket_qua_pilot.md`, `docs/m8_ke_hoach.md` |
| Kho v4 công khai: 6.294 văn bản, đã che thông tin cá nhân | Công bố trong repo | `kho_v4/README.md` |
| Nguồn sự thật bộ máy (108 bản ghi), chỉ mục 24.874 văn bản quy phạm, chỉ mục mở rộng từ vbpl.vn | Đạt | `sot/`, `m11/`, QĐ-21, QĐ-22 |
| Bộ đánh giá VBHC-Bench: 285 câu, ba nhiệm vụ, bộ kiểm trung thực; bộ đề 153 đề (m12) | Đạt ở mức pilot (mô phỏng) | `docs/m3_bo_danh_gia_bao_cao.md`, QĐ-24 |
| Mô hình VBHC v1 8B (Qwen3-8B + bộ tinh chỉnh v6, giao thức 2.1): tổng hợp 75,9, hạng 1/11 | Đạt, chạy offline trên MacBook | `docs/chay_offline_v6.md`, `docs/m7_bao_cao.md` |
| v7 học trên kho v7 | Không qua cổng, chưa thay v6 | `docs/m9_bao_cao.md` |
| v8 học "ý chỉ đạo → văn bản" bằng ghi chép ngược | Tạm hoãn: ghi chép do máy viết còn bịa (11/50, AI kiểm) | `docs/v8_ke_hoach.md`, QĐ-44, QĐ-45 |
| Bàn soạn thảo (ứng dụng chạy trong máy) | K1, K2 đạt trên Mac; giao diện bản 2; chưa có người dùng thật | `docs/kien_truc_ban_soan_thao.md`, `docs/thu_thuc_te_ban_soan_thao.md` |
| Bộ nhãn vai trò khối văn bản (hai bộ suy nhãn độc lập) | Hai vòng cổng, chưa kết luận | `docs/bo_nhan/`, QĐ-41, QĐ-42 |
| Người thật kiểm thông tin cá nhân, chấm nội dung, dùng thử | Chưa | |

Mọi số chấm nội dung và kiểm thông tin cá nhân trong kho là AI làm, ghi nhãn "mô phỏng" hoặc "AI kiểm". Trước khi chia sẻ, chạy `python3 scripts/quet_cong_bo.py` (cần kho v7 cục bộ) để chắc không tệp nào chép văn bản chỉ có ở kho v7 (QĐ-49).

Bộ tinh chỉnh v6 (mô hình VBHC v1 8B) công bố trong kho từ 06/12/2026, ở `mo_hinh/vbhc_v1_8b/`, giấy phép Apache 2.0. Kho văn bản v7 chưa công bố công khai, chia sẻ theo từng nơi nhận cho tới khi có người thật kiểm thông tin cá nhân.

## Bàn soạn thảo VBHC

**Trên Hugging Face:** mô hình [nclam/vbhc-v1-8b](https://huggingface.co/nclam/vbhc-v1-8b) · bộ dữ liệu [nclam/vbhc](https://huggingface.co/datasets/nclam/vbhc) · Space [nclam/vbhc-ban-soan-thao](https://huggingface.co/spaces/nclam/vbhc-ban-soan-thao).

**Thử ngay trên web:** https://nclamvn.github.io/vbhc-benchmark/ · sửa từ văn bản cũ, soát thể thức, xuất Word và lấy thông tin vào sổ chạy thật trong trình duyệt, văn bản không gửi đi đâu; máy soạn nháp phát lại đầu ra đã công bố của VBHC v1 8B cho 16 đề có sẵn (QĐ-53).

Ứng dụng chạy ngay trên máy, không gửi gì ra ngoài. Mô hình viết bản nháp, máy tự kiểm viện dẫn, thời điểm và thể thức, người duyệt, sửa và ký.

Từ 08/12/2026: tra cứu căn cứ bằng chỉ mục mở rộng (thêm văn bản quy phạm trung ương từ vbpl.vn, căn cứ đúng chỗ 52,6% → 71,1% trên 41 đề, QĐ-22); chữ hiện dần khi mô hình viết; tải tệp Word đúng thể thức; ô **Từ văn bản cũ** (dán văn bản cũ cùng loại, máy thay số, ngày, trích yếu và gắn cờ chỗ hay quên sửa, không dùng mô hình; từ 10/12 nhận thêm Kế hoạch, Báo cáo); sổ nhật ký **tắt mặc định**, bật bằng `--nhat-ky`.

Từ 14/12/2026 (QĐ-56): **bảng** trong thân văn bản và phụ lục (dán thẳng từ Word, Excel, giữ ô gộp và hàng đầu bảng; sửa từng ô ngay trên tờ; tệp Word có bảng viền thật, đầu bảng lặp lại khi sang trang); **phụ lục bảng rộng từ 7 cột tự sang khổ ngang**; **chèn hình** (sơ đồ, ảnh chụp: nút Chèn hình hoặc dán Ctrl+V; tệp Word nhúng ảnh, có chú thích); nút **Tải PDF** (PDF dựng từ chính tệp Word bằng LibreOffice nếu máy có, không có thì mở hộp in). Không tái tạo con dấu, chữ ký: vị trí đó để trống cho bước ký số.

![Sửa từ văn bản cũ: công văn năm 2024 thành văn bản tháng 12/2026, máy gắn cờ tên bộ, sở, cấp huyện đã đổi và gợi ý tên mới](docs/hinh/tu_van_ban_cu.jpg)

| | |
| --- | --- |
| ![Soạn nháp một quyết định: cờ viện dẫn sai ngày, ngày máy tự thêm, chỗ trống để điền](docs/hinh/soan_nhap_quyet_dinh.jpg) | ![Soạn nháp một công điện: cờ tên bộ đã đổi kèm nút thay](docs/hinh/soan_nhap_cong_dien.jpg) |
| ![Lấy bốn trường vào sổ từ một văn bản quét](docs/hinh/trich_thong_tin.jpg) | Ảnh chụp giao diện ngày 10/12/2026 ở độ phân giải MacBook Pro 16 inch. Văn bản cũ lấy từ kho v4 công khai (4869/UBND-NNTNMT). Bản nháp và kết quả trích là đầu ra đã công bố của VBHC v1 8B cho các đề T1-0024, T1-0025, T3-0003, phát lại với đúng thời gian đo trên M1 Max. Kịch bản chụp: `ban_soan_thao/quay_phim/chup_anh_mac16.py`. |

**Xem giao diện, không cần mô hình** (đã thử với Python 3.9, 3.11, 3.13, không cần cài gói nào; Python 3.9 là bản có sẵn của macOS):

```bash
git clone https://github.com/nclamvn/vbhc-benchmark && cd vbhc-benchmark
python3 ban_soan_thao/may_chu.py --gia        # rồi mở http://127.0.0.1:8765
```

Ở chế độ này trang ghi rõ "Chế độ thử giao diện": nhập đúng số ký hiệu và ngày của một đề trong `m3/test_dap_an.jsonl` thì nhận lại bản nháp đã công bố của mô hình cho đề đó, nhập khác thì nhận một bản mẫu cố định.

**Chạy với mô hình thật** cần Mac Apple Silicon từ 16 GB bộ nhớ. Bộ tinh chỉnh đi kèm kho (`mo_hinh/vbhc_v1_8b/`, 78 MB); mô hình gốc Qwen3-8B 4-bit (4,6 GB) tự tải về ở lần chạy đầu. Sau lần đầu không cần mạng.

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install "mlx-lm==0.32.2" "mlx==0.32.4"   # hai bản đã đo; đổi bản thì chạy lại phép thử trùng khớp
bash scripts/mo_ban_soan_thao.sh               # tải mô hình gốc nếu chưa có, rồi mở http://127.0.0.1:8765
```

Mới đo trên M1 Max 32 GB với Python 3.14. Chi tiết và cách chạy bằng dòng lệnh ở `docs/chay_offline_v6.md`; thẻ mô hình ở `mo_hinh/vbhc_v1_8b/README.md`.

**Tự kiểm**, không cần mô hình, một lệnh (khoảng 5 phút, in ĐẠT, HỎNG hoặc BỎ QUA kèm lý do từng mục):

```bash
pip install -r requirements.txt && python3 -m playwright install chromium
bash scripts/kiem_nhanh.sh
```

Nút **Tải PDF** và phép kiểm PDF cần LibreOffice (macOS: `brew install --cask libreoffice`); không có thì nút mở hộp in để lưu PDF, phép kiểm ghi BỎ QUA. Kiểm mô hình thật trên Mac: `python3 ban_soan_thao/kiem_k1.py mac` (đầu ra phải trùng từng ký tự với tệp đã công bố).

Giới hạn của bản 1: soạn bốn loại (công văn, thông báo, quyết định cá biệt, công điện); căn cứ pháp lý mô hình dẫn đúng chỗ mới khoảng một nửa; chưa nhận PDF hay ảnh quét; chưa có người dùng thật và chưa có người thật chấm nội dung.

## Chấm một mô hình

```bash
# tệp trả lời: mỗi dòng {"id": "...", "tra_loi": "..."}, id lấy từ m3/test_de.jsonl
python3 scripts/cham_diem.py ket_qua/<ten>.jsonl
python3 scripts/bang_diem.py ket_qua/*_diem.json
```

Luôn báo điểm kèm mốc luật viết tay (`m3/moc_luat.jsonl`): mốc này đạt 95,7 ở T2 và 86,7 ở T3 mà không cần mô hình ngôn ngữ.

## Dữ liệu ở đâu

Repo này đủ để chạy ứng dụng, chạy mô hình, chấm điểm, chạy mọi phép thử và dựng lại bộ đề từ toàn văn. Repo giữ:

- `kho_v4/`: toàn văn 6.294 văn bản của kho v4 (đã che thông tin cá nhân bằng máy), chỉ mục, bảng đối chiếu, danh sách loại bỏ và danh sách cần người xem. Cách ghép và giới hạn ở `kho_v4/README.md`.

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
| Dựng lại bộ đánh giá từ toàn văn | Có (ghép `kho_v4/` trước) | Ra đúng từng byte như `m3/` (`VBHC_TOAN_VAN=kho_v4/toan_van_v4.jsonl python3 scripts/m3_dung_bo.py`) |
| Kiểm lại registry bằng engine | Cần gói bản chụp nguyên trang nguồn `goi_snap_v4`; chưa công bố vì bản chụp chưa qua bước che thông tin cá nhân | Ra đúng build digest `e2d15831dda6bf98`, 0 cổng cắn |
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

**Tên gọi.** Trong sản phẩm, mô hình pilot mang tên **VBHC v1 8B**. Đó là Qwen3-8B (Alibaba, giấy phép Apache 2.0, 8,2 tỷ tham số) nén 4-bit, cộng bộ tinh chỉnh v6 của dự án (19,4 triệu tham số), chạy với giao thức 2.1. Mọi số đo ghi cho "Qwen3-8B v6 + giao thức 2.1" trong kho này là số đo của VBHC v1 8B.

Qwen3-8B tinh chỉnh QLoRA bản v6, giao thức 2.1: tổng hợp 75,9 (Qwen3-8B gốc 60,5), soạn văn bản 85,4% bài sạch và 0,05 viện dẫn sai mỗi bài, trích thông tin 99,5, chấm mù nội dung 4,38/8 (mô phỏng AI). Tìm lỗi thể thức nên dùng luật viết tay (95,7). Các bản trước (v4 ở `v0.1-pilot`, M4–M5) xem `docs/m6b_bao_cao.md`, `docs/m4_m5_bao_cao.md`.

## Bảng xếp hạng và tái lập

- Bảng xếp hạng là [BANG_XEP_HANG.md](BANG_XEP_HANG.md), tính lại bằng `python3 scripts/bang_xep_hang.py`. Bảng công bố chấm bằng bộ kiểm trung thực trước ngày 08/12. Bộ kiểm hiện hành đã sửa một lỗi chấm nhầm (QĐ-22), nên chạy lại sẽ ra khác ở ba dòng giao thức 2.0 của Qwen3-8B gốc, Qwen3-14B gốc và v4: bài sạch lần lượt 41,5%, 70,7%, 80,5% thay cho 36,6%, 63,4%, 78,0%. Các dòng của v6 không đổi.
- Phụ thuộc Python nằm ở `requirements.txt`, chia theo việc. Bàn soạn thảo và các phép kiểm không cần mô hình chỉ dùng thư viện chuẩn.
- Kiểm nhanh mọi thứ không cần mô hình bằng `bash scripts/kiem_nhanh.sh`: cú pháp, lỗi tĩnh, răng của bộ dựng, tệp .docx, K1, K2 với mô hình giả, nghiệm thu tờ xem trước, bảng, PDF, hình (QĐ-56, cần LibreOffice). Mất khoảng 5 phút, in ĐẠT hoặc HỎNG từng mục.
- Kiểm tái lập từ bản clone sạch bằng `bash scripts/kiem_tai_lap.sh`. Thêm `VBHC_TOAN_VAN=<toan_van_v4.jsonl>` để dựng lại cả bộ đo và tập huấn luyện. Kết quả kiểm ngày 27/11/2026: khớp từng byte ở cả 9 bước, gồm kho v7 và tập v7c.
- Nhật ký quyết định nằm ở [DECISIONS.md](DECISIONS.md), từ QĐ-01 đến QĐ-49. Phương án hiện hành: [docs/phuong_an_qd20.md](docs/phuong_an_qd20.md).
