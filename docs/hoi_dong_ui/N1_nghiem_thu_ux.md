# N1 · Nghiệm thu độc lập UX — Bàn soạn thảo VBHC bản 2

Thành viên nghiệm thu độc lập 1, 10/12/2026. Không tham gia thiết kế hay dựng, không sửa tệp nào trong kho.

**Bản đã chấm:** `trang.html` sha256 `dd8c9c41…`, `vb.js` `d20f9f39…`, `may_chu.py` `3ace1e1a…`. Hai tệp đầu được sửa trong lúc tôi đang chấm (07:47–07:48). Mọi lỗi Chặn và Nặng dưới đây đã chạy lại và tái hiện trên bản `dd8c9c41` (`/tmp/n1/t6_xac_nhan.py`).

**Cách chấm:**
- Máy chủ `--gia --nhat-ky`, Playwright Chromium.
- Kịch bản đã chạy: `/tmp/n1/t1…t6*.py`. Ảnh: `/tmp/n1/anh/`.
- Phép thử hồi quy đều ĐẠT: `kiem_k2.py gia`, `thu_rang_vb.py` (phần đầu 234/235), `thu_rang_docx.py`, `thu_rang_k3mp.py`. Không chạy K1 (cần Mac).

## 1. Chấm từng mục

Bảng v2 thắng ở chỗ khác với v1.

| Mục | Kết quả | Bằng chứng |
|---|---|---|
| G1 | ĐẠT | Đủ 3 tab và nhãn v2; nhãn ngắn ở 390; đèn ghi đúng; nhớ tab gần nhất. Lệch nhẹ: thanh cao 56 px (đặc tả 52); chấm đèn màu xanh lá (P2 đề nghị màu mực). |
| G2 | ĐẠT | Băng ghi đúng câu v2 (`sang_ket_qua.png`). |
| G3/G4 (v2) | **CHƯA ĐẠT** | Ô số để trống được: số tạm 9999 không lên tờ, Word hay bản chép (`t4`). Ngày dd/mm/yyyy mặc định hôm nay; có ô độ khẩn; có câu "chưa nhận bản quét". Nhưng nút "Làm trống phần thân, giữ khung" **xoá luôn khung** (lỗi N1). |
| G5 | ĐẠT | Ở 1440 và 1366: dải tóm tắt, tờ, cột Soát dính khi cuộn. |
| G6 | ĐẠT | Chờ lượt → Máy viết → Xong; nút Dừng; khoá mọi lối xuất. Bước "Máy kiểm" không bao giờ sáng. |
| G7 | **CHƯA ĐẠT** | Lỗi C1. Ngưỡng dùng 960/640 thay cho 900/600. |
| G8–G10 | ĐẠT | CSS dòng 141–180 khớp bộ cỡ chữ 13, lưới 40/60, kẻ dưới dòng ban hành. Nhãn "hết trang n (ước tính)" đè lên chữ ở lề phải (`cu_a.png`). |
| G11, Thể thức (v2) | CHƯA ĐẠT (nhẹ) | Bảng v2 quyết bỏ lớp `[A-ZĐÀ-Ỹ]`, nhưng `vb.js` vẫn dùng ở dòng 92 (`benPhai`) và 120 (`hoTen`); dòng 88 (`HOA`) là mã chết. Lớp này khớp cả "ủ" và "đ" (`vb_thu.js`). |
| G12 (v2) | ĐẠT | Bấm đúp mở ô chữ; Esc bỏ; Ctrl+Enter giữ. Enter tách đoạn (18→19 khối). Dán 3 đoạn ra 3 khối. Mũi tên rồi Enter mở sửa. |
| G13 | ĐẠT | Lượn đỏ, đứt hổ phách, đứt xám, viền chấm. Văn bản dẫn tra thấy không gạch. Vạch lề chỉ ở thân. |
| G14 (v2) | ĐẠT | Tắt mặc định, một màu. Thiếu bộ đếm "còn n đoạn chưa đụng tới" (nhẹ). |
| G15 (v2) | ĐẠT | Có "Quay về bản ban đầu", không có So sánh. |
| G16/G21 | CHƯA ĐẠT (nhẹ) | Chỉ lấy lưu ý năm 2026 (`cb2026`). Các lưu ý khác của máy chủ bị bỏ im lặng: "ký hiệu thường mang chữ…", "ô ý chỉ đạo đang thử nghiệm". |
| G17/G18 | ĐẠT | Mặc định chỉ mở Phải sửa và Điền chỗ trống. Ngày của luật đã tra thấy hạ xuống ⑤⑥. Có cờ rác trong thân ⑨⑩. Thẻ Thể thức thiếu link "Không phải lỗi" (nhẹ). |
| G19 | CHƯA ĐẠT (nhẹ) | Chỗ trống "[Nội dung mới: …]" dài 44 ký tự nên regex `{1,40}` bỏ sót. |
| G20 | ĐẠT | "Tra thấy / Không tra thấy" kèm câu giải thích; văn bản hết hiệu lực bị loại khỏi danh sách tra thấy. |
| G22 (v2) | ĐẠT | Nút "Tải về Word (.docx)"; không còn nút Chốt; dải "Còn 3 chỗ phải sửa · Vẫn tải / Quay lại soát". Ctrl+S chạy. Tên tệp `1138_QĐ-UBND.docx`. |
| G23 | ĐẠT | Máy chủ trả 422 khi cây khối lệch chữ; răng ĐẠT. |
| G24 | ĐẠT | |
| G25 | CHƯA ĐẠT (nhẹ) | Mất mạng khi bấm Soạn: thiếu dòng "làm gì tiếp" và không có nút (`soan_mat_mang.png`). |
| G26, Huỷ (v2) | ĐẠT | Esc hoặc nút Dừng gọi `/api/huy`; có trạng thái "Đang dừng…"; giữ phần chữ đã viết. |
| G27 (v2) | **CHƯA ĐẠT** | Đường soạn đạt (404 báo ngay; đứng yên 120 giây mới báo). Đường trích treo (lỗi N3). |
| G28 | ĐẠT | Lý do hiện dưới ô chọn loại; không có mã nội bộ. Chưa nối `aria-describedby`. |
| G29 | ĐẠT | Câu "…ở phần đầu"; rác trong thân có cờ. |
| G30 | ĐẠT | |
| G31 | ĐẠT | Xem trong bảng "Lưu gì, ở đâu". Bảng gần đây lộ "9999/VPCP-QHĐP" (nhẹ). |
| G32 | **CHƯA ĐẠT** | Lỗi N5. |
| G33, G34, G36 | ĐẠT | |
| G35 | **CHƯA ĐẠT** | Lỗi N4. Vùng bấm dưới 36 px: nút trong thẻ 30, Chỗ trước/sau 32, chip 27, "Không phải lỗi" 19, đèn và nút ? 34. |
| G37 (v2) | CHƯA ĐẠT | Đạt: Esc đóng lớp trên cùng trước (hộp Trợ giúp mở thì không dừng viết); Chỗ trước/sau; F8. Chưa đạt: lỗi N7; Esc ngay sau Ctrl+Enter không dừng vì tiêu điểm còn ở ô trích yếu. |
| G38 | CHƯA ĐẠT | `#tien` có `aria-live` nên đọc số giây mỗi 0,7 s. Thẻ là `div tabindex=0`. Ở Nhật ký cả 3 tab có `tabindex=-1`. Khối trên tờ có `aria-label` nhưng không có `role` (trình đọc bỏ qua). Ngăn kéo đóng vẫn nhận Tab (lỗi C1). |
| G39 | **CHƯA ĐẠT** | Lỗi N8. Trợ giúp còn chữ "15 cờ"; thẻ nổi còn chữ "chỉ mục". |
| CSP (v2) | ĐẠT | Đã đọc mọi chỗ `innerHTML`: chữ mô hình đều qua `ESC`. |

## 2. Ba kịch bản của P1, chạy thật

**KB1 · 5 bút phê.**
- Chạy tốt: loại chưa làm báo đúng ("…Hãy soạn trong Word như thường lệ"); số để trống; ngày hôm nay; ô cơ quan nhớ lần trước.
- Vấp 1: đang viết việc A mà bấm "Việc mới" thì **mất đường về A**: ô chọn việc ẩn khi phiên mới có 1 việc, vòng theo dõi A cũng dừng.
- Vấp 2: khi có từ 2 việc, ô chọn hiện **hai nhãn giống hệt nhau**: "Thông báo · …/TB-VPCP · 09/10/2020" ×2.
- Vấp 3: việc A lỗi, bấm "Cho máy viết lại" thì máy gửi **nội dung việc B** (`viet_lai_A_gui: "Việc B"`).

**KB2 · Công điện gấp.**
- Chạy tốt: chọn HỎA TỐC thì tờ hiện khung đỏ, tệp Word có chữ HỎA TỐC. Dòng "… điện:" canh giữa. Không còn chỗ phải sửa nên không bị nhắc khi tải.
- Vấp 1: "Điền chỗ trống" mở sẵn 7 dòng. Một viện dẫn "…/BC-VPTT ngày … tháng … năm" tách thành 4 ô.
- Vấp 2: nút Tải nằm sau cả trang A4 (y≈2030 ở màn 1366×768), chỉ tới nhanh được bằng Ctrl+S.

**KB3 · Thông báo kết luận từ văn bản cũ (M12-0115, có rác bản quét).**
- Máy không nhận ra phần đầu và có cờ cho việc này. Trích yếu được thay.
- Bấm "Làm trống phần thân, giữ khung" thì **mất Quốc hiệu, số, tên loại, trích yếu**. Chỉ còn "[Nội dung mới…]" và Nơi nhận (`kb3_lam_trong.png`). Hoàn tác được.
- Dán 3 đoạn vào khối thì ra 3 đoạn (đạt).

## 3. Khả năng tiếp cận

**Tương phản.** Đo bằng màu tính ra trong trình duyệt, trộn theo lớp nền thật, ở 9 trạng thái × 2 chủ đề:

| Chỗ | Chủ đề | Tỉ lệ |
|---|---|---|
| Số cờ Phải sửa: chữ trắng trên `#F4877B` | Tối | **2,44:1** |
| "hết trang n (ước tính)": `#8b8680` trên `#F5F4F0` | Sáng | 3,28:1 |
| Số trên thẻ đã xử lý: trắng trên `#8C877F` | Sáng | 3,57:1 |
| Nút bị khoá | Sáng | 4,33:1 |
| Nút bị khoá | Tối | 4,18:1 |
| Viền thẻ hổ phách `#C98A1E` (không phải chữ) | Sáng | 2,94:1 |

Mọi chữ khác đạt từ 4,5:1.

**Bàn phím.**
- Tab toàn trang theo đúng thứ tự.
- **Không thấy vòng tiêu điểm** ở các thành phần dùng `all:unset` (`outlineStyle: none` khi Tab tới).
- Sau Thay, tiêu điểm rơi về `body`.
- Ctrl+Z hoàn tác đúng sau Thay và sau sửa khối. Sau Điền chỗ trống thì không (lỗi N7).

**Khổ màn.**
- Không cuộn ngang ở 1440, 1366, 1024, 768, 390.
- Ở 390, tờ chuyển sang chữ chảy 16 px (đạt).
- Ở 768 và 390, cột Soát không mở được (lỗi C1).

## 4. Quét chữ trên giao diện

Quét `innerText` cùng `title`, `aria-label`, `placeholder` ở 22 trạng thái:
- Câu "Máy **không thấy lỗi** thể thức nào trong 15 luật nó kiểm" (`trang.html` dòng 908) trái nguyên văn tiêu chí 6.
- Không có chữ "sạch". Không có chữ "đúng" gắn với viện dẫn.
- Không có chữ tiếng Anh thô. Các chuỗi "TypeError"/"Failed" chỉ nằm trong "Chi tiết cho kỹ thuật", đã thu gọn.
- Mã nội bộ chỉ lộ ở chế độ thật (lỗi N8).

## 5. Danh sách lỗi

**Chặn**

- **C1 · Cột Soát không mở được ở màn ≤960 px; Tab lọt vào ngăn kéo khuất.**
  - Tái hiện: màn 768 hoặc 390, soạn xong; nút "Việc cần soát" có `display:none` (`t3b`: `nut_display: none`, `soat_left: 408`). Bấm Tab thì có 49 điểm dừng nằm ngoài màn hình.
  - Nguyên nhân: `trang.html` dòng 332 `.mo-soat{display:none!important}` đứng **sau** dòng 329 trong `@media`.
  - Sửa:
    1. Đưa dòng 332 lên trước khối `@media (max-width:960px)`.
    2. Thêm `@media (max-width:960px){.cot-soat:not(.mo){visibility:hidden}}`, hoặc `inert` khi đóng.

**Nặng**

- **N1 · "Làm trống phần thân, giữ khung" xoá cả khung khi máy không nhận ra phần đầu.**
  - Tái hiện: KB3 như trên.
  - Nguyên nhân: dòng 962–964 lấy khối thân đầu tiên làm điểm đầu, mà khi `CAY.dau = null` thì khối đầu tiên chính là phần đầu.
  - Sửa:
    1. Nếu `!CAY.dau` thì không làm, báo "Chưa nhận ra phần đầu, hãy sửa cả bài trong một khung".
    2. Điểm đầu là sau khối cuối cùng có vai `ten_loai`, `trich_yeu`, `kinh_gui`, `chu_the` hoặc `menh_lenh`.
- **N2 · "Cho máy viết lại" gửi nội dung đang có trong biểu mẫu, không phải đầu vào của việc lỗi.**
  - Nguyên nhân: dòng 765, biến `dv` khai báo mà không dùng.
  - Sửa: đổ `S.dau_vao`, `S.khan` và `so_tam` vào biểu mẫu (như `suaVao`) rồi mới `requestSubmit()`. Hoặc gọi thẳng `/api/soan` với `S.dau_vao`.
- **N3 · Trích treo tới 300 giây khi máy chủ trả 404.**
  - Tái hiện: chặn `/api/viec/*` trả 404; sau 5 giây vẫn hiện "Đang đọc · 5 giây", không có lỗi.
  - Nguyên nhân: dòng 1086, `v.trang_thai` là `undefined` nên vòng lặp không thoát.
  - Sửa: thoát khi `ma !== 200 || !v.trang_thai`. Dùng chung luật đứng yên 120 giây của `theoViec`, bỏ giới hạn 300 giây.
- **N4 · Mất vòng tiêu điểm** (WCAG 2.4.7) ở đèn, nút ?, "Không phải lỗi", thẻ văn bản dẫn, chip, thẻ mẫu.
  - Nguyên nhân: `all:unset` ở các dòng 49, 52, 68, 85, 104, 268 đè lên `:focus-visible` khai báo ở dòng 33.
  - Sửa: thêm ở cuối khối CSS: `:is(.den,.nut-i,.lk,.chip,.vd,.vd-the):focus-visible{outline:2px solid var(--muc);outline-offset:2px}`.
- **N5 · Tương phản không đạt** (số đo ở mục 3).
  - Sửa:
    - Chủ đề tối: `.the.do .so-co{color:#161514}` (≈8:1).
    - Dòng 203: dùng `color:var(--phu)`.
    - Dòng 257: dùng `background:var(--phu)`.
    - Dòng 66: dùng `color:var(--phu)`.
- **N6 · Nhiều việc trong phiên (KB1)**: mất đường về việc đang viết; nhãn trùng nhau.
  - Sửa:
    1. Dòng 778: hiện ô chọn việc khi `PHIEN.length ≥ 1`.
    2. Dòng 698: tiếp tục hỏi việc cả khi `S !== P`.
    3. `tomViec` thêm 40 ký tự đầu của trích yếu.
- **N7 · Ctrl+Z không hoàn tác lần điền chỗ trống.**
  - Nguyên nhân: sau khi điền, tiêu điểm trả về ô điền (dòng ~951), mà dòng 1150 `if (go) return` bỏ qua phím tắt khi đang ở ô nhập.
  - Sửa: sau khi điền thì chuyển tiêu điểm sang ô trống kế tiếp. Trong `#soat_than`, khi ô nhập đang rỗng thì bắt Ctrl+Z và gọi `hoanTac()`.
- **N8 · Mã nội bộ lộ ở chế độ thật.**
  - Bảng "Lưu gì, ở đâu" hiện `GOC_MO_HINH`: "Qwen3-8B… nén 4-bit, bộ tinh chỉnh v6, giao thức 2.1". Nguồn: `may_chu.py` dòng 19 và 199, `trang.html` dòng ~616.
  - Sửa: đổi thành "Tinh chỉnh từ một mô hình mã nguồn mở (giấy phép Apache 2.0)". Chi tiết để ở README.

**Nhẹ**

- Dòng 908: câu "không thấy lỗi" → "Thể thức: 0 chỗ trong 15 luật máy kiểm; người vẫn đọc lại."
- G21: hiện các lưu ý không phải năm 2026 trong cùng đoạn phạm vi kiểm.
- G19: rút chỗ trống thành "[Nội dung mới]" hoặc nới regex thành `{1,60}`.
- `aria-live`: chỉ đặt trên một vùng đổi theo mốc.
- Nhật ký: thay 9999 bằng "…" khi hiện tóm tắt.
- Tab trong Nhật ký: giữ `tabindex=0` cho tab cuối đã dùng.
- Thẻ: đổi thành `button`, hoặc thêm `role=button`.
- Thẻ Thể thức: thêm "Không phải lỗi".
- Vùng bấm: `min-height:36px`.
- G14: thêm bộ đếm.
- `vb.js` dòng 92 và 120: bỏ `[A-ZĐÀ-Ỹ]`, dùng `\p{Lu}` với cờ `u`.
- G25: lỗi ở biểu mẫu soạn phải có nút "Thử lại".
- Trợ giúp: đổi "cờ" thành "chỗ"; thẻ nổi: bỏ chữ "chỉ mục".
- Nhãn ngắt trang: đặt ra ngoài lề tờ.

## 6. Kết luận

**NGHIỆM THU CÓ ĐIỀU KIỆN.**

Luồng chính trên máy bàn chạy tốt:
- Soạn, văn bản cũ, Thay, Điền, sửa khối, hoàn tác, tải Word, độ khẩn, số trống.
- Thể thức tờ A4 đúng.
- Hồi quy đạt.

Điều kiện: sửa **C1, N1–N8**, rồi chạy lại `t6_xac_nhan.py` và đo lại tương phản ở cả hai chủ đề. Các sửa đều cỡ vài dòng. Nếu chưa sửa C1, N1 và N2 thì chuyển thành **KHÔNG NGHIỆM THU**. Lỗi Nhẹ xử lý trong đợt sau.
