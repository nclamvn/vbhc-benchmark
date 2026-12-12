# A4 · Kiểm toán chức năng và giao diện — Bàn soạn thảo VBHC (hiện trạng)

Người kiểm: Kiểm toán viên chức năng và giao diện. Ngày 10/12/2026. Kho `/home/claude/vbhc-benchmark`, không sửa tệp nào.
Cách kiểm: đọc mã, gọi API trực tiếp, chạy `may_chu.py --gia --cong 8799` và Playwright (chromium headless) ở 1440×900, 1024×768, 390×844. Ảnh ở `anh_hien_tai/`.

---

## 1. Bản đồ chức năng (hợp đồng giao diện mới phải giữ)

### 1.1 API (máy chủ `may_chu.py`, chỉ nghe 127.0.0.1)

| Đường dẫn | PT | Đầu vào | Đầu ra / mã |
|---|---|---|---|
| `/` | GET | — | `trang.html` |
| `/api/trang_thai` | GET | — | `che_do` (`that`/`thu`/`phat_lai`), `mo_hinh`, `goc`, `loai_soan[4]`, `loai_chua{loại: lý do}`, `dang_cho`, `ket_noi_ngoai_bi_chan`, `nhat_ky{bat, noi, canh_bao}`, `tra_cuu` (`m11`/`cu`) |
| `/api/soan` | POST | `loai, co_quan, so_ky_hieu, ngay (YYYY-MM-DD), trich_yeu, y_chi_dao?` | 200 `{id}` (xếp hàng); 422 `{tu_choi}` từ chối ngay, không xếp hàng |
| `/api/viec/<id>` | GET | — | `{id, o (soan/trich), trang_thai, truoc, da_cho, tam? (khi dang_chay), ket_qua? (khi xong, bỏ ban_nhap_tho), loi?}`; 404 `{loi}` |
| `/api/trich` | POST | `van_ban` (≤200.000 ký tự) | 200 `{id}`; 422 |
| `/api/cu` | POST | `loai, so_ky_hieu, ngay, trich_yeu, van_ban_cu` | 200 `{id, ket_qua}` ngay, không qua hàng đợi; 422 |
| `/api/chot` | POST | `id, ban_chot` (chuỗi; với trích là đối tượng 4 trường) | 200 `{muc_sua}` (0–1); 422 nếu việc chưa xong. Gọi nhiều lần được |
| `/api/docx` | POST | `van_ban, loai, ten` | tệp .docx (A4, NĐ 30); 422 nếu rỗng |
| `/api/thong_ke` | GET | — | `bat, soan/trich/cu{phien, da_chot, muc_sua_trung_vi, giu_nguyen, thoi_gian_trung_vi}, tu_choi, du_sau_muc, da_chot, gan_day[≤30]{id,o,luc_tao,sach,thoi_gian,muc_sua,so_co,tom_tat}` |
| Chung | | Chỉ `Content-Type: application/json` (415), thân ≤1 MB (413), JSON hỏng (400), `Host` khác 127.0.0.1/localhost (403), đường lạ (404) | CSP `default-src 'self'`, `no-store` |

### 1.2 `ket_qua` của soạn nháp (`loi.py:258-260`, thêm `giay`) và của "Từ văn bản cũ" (`van_ban_cu.py:175-178`)

| Trường | Soạn | Cũ | Nghĩa |
|---|---|---|---|
| `ban_nhap` | ✓ | ✓ | văn bản sau điền căn cứ tất định |
| `ban_nhap_tho` | máy chủ bỏ khi trả | | bản mô hình viết thô |
| `da_dien_can_cu` | ✓ | false | máy đã điền căn cứ |
| `phan_dau` | ✓ | ✓ | `{co_quan[≤3 dòng], so, quoc_hieu, tieu_ngu, dia_danh_ngay, dau_tho, noi}` hoặc `null` |
| `co[]` | ✓ | ✓ | các cờ (1.3) |
| `sach` / `sach_ca_noi_dung` | ✓ | `sach` | không cờ thuộc 4 nhóm trung thực / không cờ nào |
| `vien_dan_dung[]`, `vien_dan_nguoi_soat[]` | ✓ | ✓ | ký hiệu có trong chỉ mục / máy không kiểm được (có lặp) |
| `the_thuc` | ✓ | ✓ | `{so_ky_hieu_doc_duoc, loai_doc_duoc, ma_dau, loi[{ma, ten, chi_tiet, can_cu}], khong_xac_dinh[]}` |
| `can_cu_dua[]` | ✓ (8) | [] | `{ky_hieu, ngay, trich_yeu}` tra cứu đưa vào lời yêu cầu |
| `canh_bao[]` | ✓ | ✓ (bỏ cảnh báo 2026) | văn bản 2026, ký hiệu lệch loại, ô ý chỉ đạo thử nghiệm |
| `da_thay[]` | — | ✓ | "số, ký hiệu", "ngày tháng", "trích yếu" |
| `giay` | ✓ | ✓ | |
| `da_viet_tiep`, `so_ung_vien`, `diem_ung_vien[]` | chỉ chế độ thật (`loi.py:314-318`) | | phần cuối do máy viết tiếp; chọn ứng viên |

Trích (`o=trich`): `{tho, truong{so_ky_hieu, ngay_ban_hanh, loai_van_ban, trich_yeu} | null, giay}`.

### 1.3 Cờ

Cấu trúc: `{nhom, ma, doi_tuong, giai_thich, goi_y?, thay?{tu, bang}}`. Thể thức là danh sách riêng `the_thuc.loi[]` với `{ma, ten, chi_tiet, can_cu}` (11 luật, `loi.py:21-26`).

| nhom | ma | Nguồn |
|---|---|---|
| vien_dan | khong_co, sai_ngay, sau_ngay_van_ban, sai_noi_dung (+goi_y) | trung thực |
| vai | chu_tich_nuoc_ky_thay, thu_tuong_sai_nhiem_ky | trung thực |
| thoi_diem | bo_cu (+goi_y, +thay), tinh_cu (+goi_y), cap_huyen, tinh_da_len_thanh_pho… | trung thực |
| lap | lap | trung thực |
| cho_trong, chua_xong (chua_xong, da_viet_tiep), khong_co_trong_dau_vao, bo_sot | | kiểm nội dung |
| bo_may (so_cu, dia_gioi_cu), het_hieu_luc (co_luat_moi, het_hieu_luc) | | sổ bộ máy, vbpl |
| phan_dau (don_rac, khong_nhan_ra_phan_dau, khong_thay_duoc_trich_yeu, so_khong_chu_so), ngay_cu (ngay_cu, ngay_meo, nam_cu), viec_cu, so_cu | | chỉ "Từ văn bản cũ" |

### 1.4 Trạng thái việc, chế độ, giới hạn

- Việc: `cho` → `dang_chay` (có `tam` chữ hiện dần) → `xong` | `loi` (`Lỗi: Kiểu: …` ≤300 ký tự, ghi `loi.txt`) | `tu_choi`. Một hàng đợi, một việc mô hình một lúc. "Từ văn bản cũ" tạo việc `o=cu` ở trạng thái `xong` ngay. **Không có API huỷ/dừng.**
- Chế độ: `that` (`--model`, MLX), `thu` (`--gia`, trả đầu ra đã công bố nếu trùng đề m3/m12, còn lại bản mẫu cố định), `phat_lai` (`--phat-lai`, cùng lớp `MayGia`, chỉ khác nhãn). `--tra-cuu m11|cu`.
- Nhật ký: tắt mặc định, `--nhat-ky` để bật, `--du-lieu` chỗ lưu; cảnh báo khi thư mục nằm trong vùng đồng bộ đám mây. Ghi `tao`, `chot`, `tu_choi` (chỉ loại và lý do).
- Giới hạn: 4 loại soạn (Công văn, Thông báo, Quyết định (cá biệt), Công điện); 4 loại chưa hỗ trợ có lý do riêng; số ký hiệu `\d+[a-z]?/\S+`; ngày ≥ 05/3/2020; ý chỉ đạo ≤3000 ký tự sau chuẩn hoá; văn bản dán ≤200.000 ký tự; phần đầu chỉ tách khi ≤3 dòng cơ quan, mỗi dòng ≤90 ký tự.

---

## 2. Kết quả chạy thử (chế độ `thu`)

| Luồng | Đầu vào | Thời gian | Kết quả |
|---|---|---|---|
| Tải trang | — | 0,04–0,6 s | không lỗi console |
| Soạn nháp | M12-0102: Quyết định (cá biệt), UBND, 1138/QĐ-UBND, 2026-04-25 | 1,5–2,0 s (giả lập 1,2 s) | "7 chỗ cần soát": 2 thời điểm (1 có nút "Thay bằng Bộ Tài chính"), 1 chỗ trống (17 chỗ), 4 "máy tự thêm"; 4 viện dẫn đúng; căn cứ 4/8; 1 lưu ý năm 2026 |
| Thay, chốt, sao chép | | tức thì | "Đã thay 1 chỗ", mức sửa 0,6% |
| **Tải .docx** | 1138/QĐ-UBND | — | **Thất bại im lặng** (mục 3, lỗi C1) |
| Từ văn bản cũ | dán văn bản M12-0056 (Công văn VPCP), số mới 7012/VPCP-QHĐP, 10/12/2026 | 0,06 s | 9 chỗ: dọn 1 dòng rác, 3 ngày cũ, năm cũ, Sóc Trăng, Cân Thơ (bộ máy), thiếu phần cuối + thể thức thiếu Nơi nhận |
| Trích | văn bản M12-0133 | 0,04 s | đủ số, ngày, loại; **trích yếu rỗng** (mốc không mô hình), không có cảnh báo |
| Trích văn bản rác "xin chào" | | | trả 4 trường gần rỗng, loại "Công văn", không cảnh báo |
| Bản dài | M12-0097, 6.072 ký tự | | khung cuộn trong (cao 2.496 px trong ~640 px) |
| Lỗi mạng khi chờ | chặn `/api/viec` | | hiện "Lỗi / TypeError: Failed to fetch" |
| Việc mất (404) | `/api/viec` trả 404 | | **treo mãi** "Đang viết… n giây", nút Soạn bị khoá |
| Lỗi mạng ở "Từ văn bản cũ" | chặn `/api/cu` | | **không có phản hồi nào**; `pageerror: Failed to fetch` |

Lỗi console ở 1440: chỉ các lỗi do kịch bản cố ý gây (422, 404, mạng) và 2 `pageerror: Failed to fetch` chưa bắt (docx, "Từ văn bản cũ"). 1024 và 390: không lỗi console.

---

## 3. Đánh giá hiện trạng

### 3.1 Lỗi chức năng

| # | Mức | Mô tả | Chỗ |
|---|---|---|---|
| C1 | **Nghiêm trọng** | Tải .docx hỏng với mọi số ký hiệu có chữ ngoài Latin-1 (Đ trong QĐ, ĐMDN…): `send_header` mã hoá latin-1 → `UnicodeEncodeError`, máy chủ đóng kết nối. 47/153 đề m12 (31%) dính, gồm mọi Quyết định. Trang không bắt lỗi nên không báo gì, dòng trạng thái vẫn hiện thông báo cũ, phiên không được chốt | `may_chu.py:112`, `:150`; `trang.html:363-368` |
| C2 | Cao | Khi đang viết, chỉ nút "Chốt bản này" bị khoá; "Chốt và sao chép", "Tải .docx" vẫn bấm được → chốt vào **phiên cũ** (`phien_soan`) với phần đầu cũ (`dau`) ghép bản đang viết dở | `trang.html:260`, `300-305`, `350-367` |
| C3 | Cao | `cho_viec` không có giới hạn thời gian, không xử lý 404/`trang_thai` lạ → vòng lặp mãi khi máy chủ khởi động lại | `trang.html:252-265` |
| C4 | Cao | "Từ văn bản cũ" không try/catch, không khoá nút (bấm hai lần tạo hai phiên), lỗi mạng không báo | `trang.html:369-376` |
| C5 | Trung bình | Loại chưa hỗ trợ: trang bỏ lý do của máy chủ và luôn viết "Nhu cầu đã được ghi vào nhật ký", kể cả khi nhật ký tắt (mặc định) → **nói sai** | `trang.html:280`; `nhat_ky.py:35` |
| C6 | Trung bình | Lỗi sau khi đã hiện chữ dần: khung vẫn chỉ đọc, chữ dở dang, khối kiểm cũ ẩn; không có cách quay về bản trước | `trang.html:260-261`, `282` |
| C7 | Trung bình | Lỗi hiện nguyên văn kỹ thuật tiếng Anh ("TypeError: Failed to fetch"); `goi()` gọi `r.json()` không kiểm, phản hồi không phải JSON sẽ ném lỗi | `trang.html:228-231`, `285`, `390` |
| C8 | Trung bình | Không huỷ/dừng được việc đang viết hay đang chờ (không có API) | `may_chu.py:56-75` |
| C9 | Thấp | Trích: không kiểm trường rỗng, ngày không đúng dạng, loại ngoài danh sách; `truong=null` thì hiện chuỗi thô của mô hình làm thông báo lỗi | `trang.html:385-389` |
| C10 | Thấp | Đếm trùng: "chua_xong" (Thiếu phần cuối) và thể thức "thieu_noi_nhan" cùng một chỗ, cộng 2 vào "n chỗ cần soát" | `trang.html:317` |
| C11 | Thấp | Cờ không có `doi_tuong` và không có trong `MA_TEN` hiện **mã thô**: `lap`, `chu_tich_nuoc_ky_thay`, `thu_tuong_sai_nhiem_ky` | `trang.html:314`, `322` |
| C12 | Thấp | "Tới chỗ đó" chỉ tìm trong thân (không tìm phần đầu), phân biệt hoa thường, và bị bỏ với cờ chỗ trống vì `doi_tuong` là danh sách nối dấu phẩy ("…, [Họ và tên]") | `trang.html:323`, `332-337` |
| C13 | Thấp | Sửa phần đầu thì bản chốt dựng lại bằng 5 dấu cách, mất bố cục gốc | `trang.html:302-304` |
| C14 | Thấp | Chế độ `phat_lai` không hiện băng "chế độ thử" (chỉ xét `thu`), dù không phải mô hình chạy sống | `trang.html:249` |
| C15 | Ghi chú | Ở chế độ thử, `MayGia` không gọi `viet_tiep_cuoi` nên nhiều bản phát lại có cờ "Thiếu phần cuối" mà chế độ thật (QĐ-32) đã xử lý → ảnh chụp có nhiều cờ hơn thực tế | `may_chu.py:35-41` |

### 3.2 Trạng thái chưa xử lý

| Trạng thái | Hiện trạng |
|---|---|
| Đang chờ hàng | chỉ một dòng chữ "Đang chờ, trước đó còn n việc"; không có ước lượng thời gian, không huỷ |
| Đang viết | chữ hiện dần, tự cuộn; **chữ thay đổi khi xong** vì căn cứ được điền sau (`…/…/NĐ-CP` → `175/2024/NĐ-CP`), không báo |
| Lỗi mạng, máy chủ tắt | soạn: báo tiếng Anh; cũ, docx: im lặng; việc mất: treo |
| Huỷ/dừng | không có |
| Bản rất dài | ba vùng cuộn lồng nhau (trang, cột cờ sticky `max-height`, khung nháp); không có mục lục hay thanh vị trí cờ |
| Không có cờ | có câu "Máy không bắt được chỗ nào" kèm lời nhắc tốt (`:319`); chưa có ảnh thực vì đề m12 nào cũng có cờ |
| Rà thể thức | ô trên thanh bên dẫn tới trang giải thích "chưa mở" (`:201-208`) |
| Nhật ký tắt | có giải thích tốt (`:212`) |

### 3.3 Khả năng tiếp cận

| Vấn đề | Chỗ |
|---|---|
| Ô nhập `outline:none`, chỉ đổi viền 1 px → dấu hiệu focus yếu; viền ô `#d9d9d9` trên trắng 1,41:1 (cần 3:1) | `:30-31`, `:8` |
| Chữ `--nhat #8a8a8a` (ô trống, chữ hướng dẫn, nút bị khoá) 3,45:1 < 4,5:1; cờ "đã xử lý" `opacity:.55` | `:8`, `:45`, `:68`, `:97` |
| Thẻ viện dẫn `.the` là `<span>` có `data-toi`: bấm chuột được, **bàn phím không tới** | `:325-326` |
| Sáu ô sửa phần đầu (`contenteditable`) không nhãn, không `role="textbox"`; trình đọc màn hình không biết là ô gì | `:291`, `296` |
| Khối lỗi `.loi` không `role="alert"`; khối kết quả `#kiem` không có vùng thông báo → người dùng trình đọc màn hình không biết soạn đã xong và có bao nhiêu cờ | `:142`, `:143`, `:266` |
| Điều hướng là các nút có `aria-current`, đúng hơn là tab (`role=tablist`, `aria-controls`); đổi ô không chuyển focus | `:115-121`, `:232-236` |
| Thứ tự Tab đo được: thanh bên → tóm tắt đầu vào → 6 nút cờ → căn cứ → 6 ô phần đầu → khung nháp → 3 nút. Ổn, nhưng không có lối tắt (Cmd+Enter để soạn, phím sang cờ kế tiếp) | |

### 3.4 Tiếng Việt

- `lang="vi"` đúng; số thập phân dùng dấu phẩy (`pt()`, giây) đúng.
- Phông Inter, Noto Serif không đi kèm (CSP chặn tải ngoài) → phụ thuộc phông máy.
- Ngày lẫn ba dạng: ô `type=date` theo khu vực của hệ điều hành (ảnh chụp hiện `04/25/2026`), tóm tắt `25/04/2026`, ô trích `2023-11-22`.
- `text-transform:uppercase` cho nhãn nhóm cờ: đọc được, nhưng chữ in hoa nhỏ 10,5 px có dấu khó đọc.

### 3.5 Màn nhỏ

| Khổ | Nhận xét |
|---|---|
| 1440 | Ổn. Phần đầu hai cột đẹp; cột cờ dài 1.539 px phải cuộn riêng |
| 1024 | Dùng được; phần đầu xuống dòng ("ỦY BAN NHÂN / DÂN"), nút xuống hàng |
| 390 | **Không dùng được.** Không có `@media` nào; thanh bên cố định 192 px chiếm 49% bề ngang; lưới `340px 1fr` tràn, `scrollWidth` 707 px; chữ đầu trang vỡ mỗi chữ một dòng; Playwright báo `aside` chắn khi bấm "Soạn nháp" (`:15`, `:24`, `:28`) |

### 3.6 Độ chính xác hiển thị thể thức

- Phần đầu: hai cột, kẻ ngang, in đậm dòng cơ quan cuối, nghiêng địa danh — đúng tinh thần NĐ 30. Nhưng **trích yếu "V/v" của công văn nằm trong thân**, không ở cột trái dưới số ký hiệu (docx thì đúng, `xuat_docx.py:79-88`).
- Thân là `textarea` chữ thuần (`:149`): tên loại, trích yếu không căn giữa/in đậm; thụt đầu dòng lộn xộn theo dấu cách mô hình viết; dòng bị ngắt cứng; khối Nơi nhận và người ký không thành hai cột. Màn hình và tệp .docx là hai cách trình bày khác nhau.
- Phần đầu không nhận ra (`phan_dau=null`) thì cả văn bản về chữ thuần, không báo.

### 3.7 Thuật ngữ

| Không nhất quán | Ví dụ |
|---|---|
| "cờ" / "chỗ cần soát" / "lỗi" | tóm tắt "7 chỗ cần soát", ô đếm "7 cờ", thể thức gọi "lỗi" ở máy chủ |
| Tiêu đề "Trung thực" chứa cả nhóm không thuộc bộ kiểm trung thực (chỗ trống, máy tự thêm, bộ máy, phần đầu, ngày cũ) | `:322` so với `loi.py:117` |
| "Thời điểm" và "Bộ máy 2025" trùng nghĩa; `cap_huyen` "Cấp huyện (không còn từ 01/7/2025)" và `dia_gioi_cu` "Cấp huyện cũ" | `:313-314` |
| "người tự soát" / "người soát" / "Người soát lại" | `:320`, `:326`, `:180` |
| Ô "Từ văn bản cũ" đổ kết quả sang ô "Soạn nháp" (tiêu đề vẫn "Mô hình viết…") dù không dùng mô hình | `:374` |
| "Chốt", "Chốt bản này", "Chốt và sao chép", "Tải .docx" (cũng là chốt nhưng tên không nói) | `:151-153` |

---

## 4. Cơ hội (dữ liệu đã có, giao diện chưa dùng)

| Dữ liệu sẵn có | Cơ hội |
|---|---|
| `co[].doi_tuong` + vị trí tìm được trong văn bản | tô sáng ngay trong dòng, thước cờ ở lề khung nháp, đi tới cờ kế tiếp bằng phím; cần bỏ `textarea` để tô được |
| `thay{tu, bang}`, `goi_y` | nút sửa ngay tại chỗ tô sáng; hiện "Đã sửa / Bỏ qua" theo từng cờ, đếm cờ còn lại |
| `can_cu_dua[]` (ký hiệu, ngày, trích yếu) và `da_dien_can_cu` | khung "căn cứ máy đưa" đặt cạnh từng dòng "Căn cứ…"; đánh dấu căn cứ được điền tất định; chèn căn cứ chưa dùng |
| `vien_dan_dung`, `vien_dan_nguoi_soat` | gắn dấu xanh/xám ngay trên ký hiệu trong văn bản thay vì danh sách tách rời |
| `ban_nhap_tho` (máy chủ đang bỏ) | so sánh "mô hình viết" và "sau điền căn cứ" |
| Ô "Từ văn bản cũ": `van_ban_cu` gốc + `da_thay[]` + `ban_nhap` | xem song song văn bản cũ/mới, tô những chỗ máy đã thay |
| `/api/chot` → `muc_sua`; `thong_ke` trich/cu/tu_choi, `thoi_gian_trung_vi`, `gan_day.sach` | hiện mức sửa theo thời gian thực khi người dùng sửa; nhật ký đủ ba ô, số lần từ chối theo loại |
| `the_thuc.khong_xac_dinh`, `ma_dau`, `can_cu` | nói rõ luật nào máy không kết luận được; dẫn điều khoản NĐ 30 theo từng lỗi |
| `canh_bao` (ký hiệu lệch loại, năm 2026) | báo ngay khi điền form (máy chủ đã có `kiem_dau_vao`), không đợi soạn xong |
| `loai_chua{lý do}`, `tra_cuu`, `ket_noi_ngoai_bi_chan`, `dang_cho` | lý do ngay trong ô chọn loại; huy hiệu "chỉ mục m11"; hàng đợi chung |
| `da_viet_tiep`, `so_ung_vien`, `diem_ung_vien` (chế độ thật) | đánh dấu đoạn cuối do máy viết tiếp; cho xem ứng viên khác |
| `phan_dau` + `xuat_docx` | xem trước "đúng như .docx" (thân theo trang A4) thay vì chữ thuần |

---

## 5. Ảnh đã chụp (`/home/claude/hoi_dong/anh_hien_tai/`, 39 tệp)

- Từng ô, ba khổ: `{1440,1024,390}_o_{soan,cu,trich,ra,nhatky}.png` (15)
- Kết quả soạn: `{1440,1024,390}_soan_ket_qua.png`, `{…}_soan_ket_qua_toan_trang.png` (6)
- 1440 luồng soạn: `1440_soan_dang_viet.png`, `1440_soan_cot_kiem_cuoi.png`, `1440_soan_toi_cho_do.png`, `1440_soan_sau_thay.png`, `1440_soan_da_chot.png`, `1440_soan_docx_that_bai.png`, `1440_soan_ban_mau_che_do_thu.png`, `1440_soan_ban_dai.png`
- Lỗi: `1440_loi_loai_chua_ho_tro.png`, `1440_loi_so_ky_hieu.png`, `1440_loi_mat_mang_khi_cho.png`, `1440_loi_viec_404_treo.png`
- Văn bản cũ: `1440_cu_da_dien.png`, `1440_cu_ket_qua.png`, `1440_cu_ket_qua_toan_trang.png`, `1440_cu_loi_mat_mang.png`
- Trích: `1440_trich_ket_qua.png`, `1440_trich_van_ban_rac.png`
