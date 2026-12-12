# N2 · Nghiệm thu thể thức tờ A4 và tệp .docx của "Bàn soạn thảo VBHC"

Người nghiệm thu: thành viên độc lập 2, cán bộ kiểm soát thể thức. Tôi không tham gia thiết kế hay dựng. Ngày 10/12/2026.
Căn cứ: A3 §1.2 và §2, P3 §1–§4, đặc tả `docs/ui_v2_dac_ta.md` (G8–G11, G23 và hàng "Thể thức" ở bảng v2). Tôi không sửa tệp nào trong kho.

## 0. Cách làm

**Mẫu thử: 12 bản nháp** lấy từ `ket_qua/m12/p20_v6_m11.jsonl`; loại văn bản lấy theo `m12/dap_an.jsonl`.
- Công văn: 0001 (gửi nhiều nơi), 0002 (gửi một nơi), 0058 (gửi bốn nơi, địa danh là chỗ trống).
- Thông báo: 0110 (thông báo kết luận), 0128 (tên cơ quan hai dòng, có chủ quản), 0134 (tên cơ quan "ỦY BAN NHÂN DÂN / TỈNH…").
- Quyết định: 0095, 0098, 0104 (có phụ lục).
- Công điện: 0069 (đặt độ khẩn HỎA TỐC qua giao diện), 0071, 0078.

**Bản màn hình**
- Dựng bằng `VB.dung`, rồi `VB.ve`. CSS lấy nguyên văn từ `trang.html`: dòng 29 (`box-sizing`), dòng 138–206 (`.trang`) và dòng 346–359 (in).
- Chụp bằng Chromium (Playwright), khung 794 px tương ứng khổ A4.
- Đo bằng `getComputedStyle` và `Range.getClientRects`.
- In ra PDF bằng chính `@media print` của trang.

**Bản .docx**
- Dựng bằng `xuat_docx.tao_khoi(VB.khoiDocx(cay))`. Cả 12 bản đều qua `kiem_khoi` và `khop_nguon`.
- Đổi sang PDF bằng `soffice`, rồi sang ảnh bằng `pdftoppm`.
- Đo đường kẻ và vị trí bằng pdfplumber; đo cỡ, kiểu, lề bằng python-docx.

**Lưu ý môi trường:** máy thử không có Times New Roman, nên cả hai bản đều thay bằng Liberation Serif, phông có cùng số đo chữ. Bản .docx được xem bằng LibreOffice, không phải Word.

**Tệp đã lưu**
- Ảnh: `/home/claude/hoi_dong/anh_n2/` (`<mã>_man_hinh.png`, `<mã>_docx-<trang>.png`).
- Kịch bản và số đo: `anh_n2/kich_ban/`.

## 1. Phần đạt ở cả 12 văn bản

**Phần đầu, trên cả màn hình và .docx**
- Quốc hiệu 12, in hoa, đậm.
- Tiêu ngữ 13, đậm. Đường kẻ dưới **dài đúng bằng dòng chữ**: 56,0/56,0 mm trên màn hình; 56,1/56,1 mm trong .docx.
- Tên cơ quan 12. Dòng chủ quản không đậm, dòng ban hành đậm. "ỦY BAN NHÂN DÂN / TỈNH …" được đậm cả hai dòng (0098, 0104, 0134).
- Kẻ dưới tên cơ quan dài 0,39–0,40 lần **dòng tên cơ quan ban hành**, đúng ý P3 (0128: 21,7/54,4 mm). Không dòng tên cơ quan nào bị tự ngắt.
- **"Số" và địa danh cùng một dòng**: chênh 0 px trên màn hình, 0 mm trong .docx, vì bảng .docx có hai hàng.
- Số 13 đứng; địa danh 13 nghiêng.
- V/v 12, canh giữa dưới số, cách 6 pt.
- "[Họ và tên]" ở chỗ địa danh được gắn cờ chỗ trống.

**Thân**
- Cỡ 14, canh đều, lùi đầu dòng 10,0 mm, cách đoạn 6 pt, cao dòng 1,26 (màn hình) và 264 (.docx).
- "Điều n." đậm. Khoản "1." và điểm "a)" đứng, không đậm.
- Chủ thể ban hành và "QUYẾT ĐỊNH:" đậm, canh giữa.
- Căn cứ nghiêng chỉ trong QĐ. Đoạn "Xét…" trong công văn giữ chữ đứng.
- Dòng "… điện:" cỡ 14, không đậm, canh giữa. Danh sách nơi nhận điện có các "-" thẳng hàng.

**Phần cuối**
- "Nơi nhận:" 12, nghiêng, đậm, đỉnh ngang dòng quyền hạn (chênh 0 px).
- Danh sách nơi nhận cỡ 11, "-" sát lề trái, dòng xuống được thụt treo.
- Quyền hạn, chức vụ và họ tên 14 đậm. Khoảng ký 22,0 mm trên màn hình, 62 pt trong .docx.

**Trang .docx**
- Khổ A4 11906×16838; lề 20/20/30/15 mm; phông Times New Roman.
- Số trang: trường PAGE cỡ 13, đặt giữa vùng chữ (112,5 mm), cách mép trên 10,7 mm. Có `titlePg`, nên trang 1 không hiện số.

## 2. Bảng thành phần × văn bản

Ký hiệu:
- **Đ**: đúng ở cả màn hình và .docx.
- **S**: sai ở cả hai bản.
- **M**: chỉ màn hình (hoặc bản in từ màn hình) sai.
- **W**: chỉ .docx sai.
- **·**: văn bản không có thành phần này.
- **\***: lỗi bắt nguồn từ chữ sai của mô hình ("THÔNG BẢO", "QUYÉT"), nhưng máy không gắn cờ.

Cột:
- C1 Phông, lề
- C2 Quốc hiệu
- C3 Tiêu ngữ và kẻ
- C4 Tên cơ quan và kẻ
- C5 Số cùng dòng địa danh
- C6 V/v
- C7 Kính gửi
- C8 Tên loại
- C9 Trích yếu và kẻ
- C10 Chủ thể, "QUYẾT ĐỊNH:" hoặc "… điện:"
- C11 Căn cứ
- C12 Thân, Điều
- C13 Nơi nhận
- C14 Khối ký
- C15 Số trang (khi có từ hai trang)
- C16 Độ khẩn

| VB | C1 | C2 | C3 | C4 | C5 | C6 | C7 | C8 | C9 | C10 | C11 | C12 | C13 | C14 | C15 | C16 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| CV 0001 | Đ | Đ | Đ | Đ | Đ | Đ | M | · | · | · | · | Đ | Đ | Đ | · | · |
| CV 0002 | Đ | Đ | Đ | Đ | Đ | Đ | Đ | · | · | · | · | Đ | Đ | Đ | · | · |
| CV 0058 | Đ | Đ | Đ | Đ | Đ | Đ | M | · | · | · | · | Đ | Đ | S | M | · |
| TB 0110 | Đ | Đ | Đ | Đ | Đ | · | · | Đ | W | · | · | Đ | Đ | Đ | M | · |
| TB 0128 | Đ | Đ | Đ | Đ | Đ | · | · | Đ | Đ | · | · | Đ | Đ | Đ | · | · |
| TB 0134 | Đ | Đ | Đ | Đ | Đ | · | · | S\* | S\* | · | · | Đ | Đ | S | M | · |
| QĐ 0095 | Đ | Đ | Đ | Đ | Đ | · | · | S\* | S\* | Đ | S\* | Đ | S | S | M | · |
| QĐ 0098 | Đ | Đ | Đ | Đ | Đ | · | · | Đ | Đ | Đ | Đ | Đ | Đ | Đ | M | · |
| QĐ 0104 | Đ | Đ | Đ | Đ | Đ | · | · | Đ | W | Đ | Đ | Đ | S | S | M | · |
| CĐ 0069 | Đ | Đ | Đ | Đ | Đ | · | · | Đ | Đ | Đ | · | Đ | Đ | S | M | W |
| CĐ 0071 | Đ | Đ | Đ | Đ | Đ | · | · | Đ | S | ·¹ | · | Đ | S | S | · | · |
| CĐ 0078 | Đ | Đ | Đ | Đ | Đ | · | · | Đ | W | Đ | · | Đ | S | S | M | · |

¹ Bản nháp 0071 không có dòng "… điện:".

**Tỷ lệ đúng: 137 ô có thành phần ở mỗi bản**

| | Đúng | Tỷ lệ | Bỏ 5 ô lỗi do chữ nguồn (\*) |
|---|---|---|---|
| Màn hình | 110/137 | 80,3% | 83,9% |
| .docx | 116/137 | 84,7% | 88,3% |
| Chung | 226/274 | **82,5%** | |

Chỉ 2/12 văn bản (0002, 0128) đúng trọn ở cả hai bản. Lỗi dồn vào **phần cuối**: cột C14 sai ở 7/12 văn bản.

## 3. Khớp vai trò giữa màn hình và .docx

**Vai trò.** `tao_khoi` duyệt đúng dãy `khoiDocx`, nên dãy vai trò của hai bản trùng nhau. Tôi đã đối chiếu từng đoạn ở 0001 và 0098. Vì vậy mọi lỗi vai trò, như ở C13 và C14, đều hiện **giống nhau ở cả hai bản**.

**Kiểu trình bày lệch ở 4 chỗ:**
1. **Kính gửi nhiều nơi.** Màn hình đặt mục đầu trên cùng dòng với "Kính gửi:" (đỉnh 198,5 = 198,5 px), dấu "-" nằm bên phải dấu hai chấm. Tệp .docx để "Kính gửi:" một dòng riêng, các "-" xuống dòng dưới, đúng câu PL I.II.9.d "xuống dòng … thẳng hàng … dưới dấu hai chấm".
2. **Kẻ dưới trích yếu.** Màn hình tính 40% bề rộng dòng dài nhất. Tệp .docx tính 40% chiều dài **cả chuỗi**.
3. **Độ khẩn.** Màn hình: khung đỏ cao 8 mm, rộng theo chữ. Tệp .docx: khung đen cao 6,3 mm, rộng cố định 34 mm.
4. **Số trang.** Có trong .docx, nhưng không có khi in từ màn hình.

## 4. Danh sách lỗi

### Chặn

**B1. Chữ của nơi nhận bị đẩy sang cột người ký, in 14 đậm như chức vụ (0071, 0078, 0095).**
- Ví dụ 0078: phần "TC, XD, TP;" và các dòng "TNMT, TP, XD, LĐTBXH, VHTTDL," hiện dưới "PHÓ THỦ TƯỚNG". Dòng nơi nhận bị cụt thành "- Các Bộ: YT,". Máy không gắn cờ.
- Nguyên nhân:
  - `vb.js` dòng 99 tách sau bất kỳ dấu `[;,.)]` nào hễ phần đuôi viết hoa hết (`laChucVu`, dòng 83).
  - Dòng 103 (`benPhai`) chạy **trước** luật nối dòng 104, nên dòng nối viết hoa sang cột phải.
- Sửa:
  - Không tách sau dấu ",".
  - Chỉ tách khi đuôi cách phần trước từ 3 khoảng trắng hoặc một tab trở lên, hoặc khi đuôi khớp bảng chức danh: KT./TM./TL./TUQ./Q., THỦ TƯỚNG, BỘ TRƯỞNG, CHỦ NHIỆM, CHỦ TỊCH, GIÁM ĐỐC, PHÓ …, TRƯỞNG ….
  - Đưa luật nối dòng lên trước `benPhai`: nếu mục `nn` trước đó chưa kết thúc bằng `;` hoặc `.` thì nối vào.

**B2. Phụ lục không mang chữ "PHỤ LỤC" bị đổ vào khối ký và nơi nhận (0104).**
- Cột ký có 19 dòng, trong đó có "TÌNH HƯỚNG THỦ TỤC", "STT" và cả bảng thủ tục, đều in 14 đậm. Khối ký chiếm hơn nửa trang 2. Không có cờ.
- Nguyên nhân:
  - `vb.js` dòng 122 chỉ nhận dòng "PHỤ LỤC / Phụ lục".
  - `tachCuoi` (dòng 85–112) không có điểm dừng.
- Sửa:
  - Kết thúc khối cuối khi gặp, sau dòng họ tên hoặc "[Họ và tên]", một dòng trống rồi đến dòng in hoa từ 15 ký tự trở lên (P3, luật 21). Từ đó mở phụ lục và gắn cờ.
  - Cột ký nhiều hơn 4 dòng thì gắn cờ "chưa nhận ra thể thức".

### Nặng

**N1. Khối ký bị đẩy một mình sang trang mới.**
- Gặp ở 5/8 văn bản nhiều trang (0058, 0069, 0078, 0104, 0134), ở cả .docx lẫn bản in từ màn hình.
- Nguyên nhân trong .docx: `xuat_docx.py` dòng 227 đặt `keepNext` cho đoạn thân cuối, nhưng dòng 228 chèn ngay sau đó một đoạn rỗng không có `keepNext`. Chuỗi giữ trang bị đứt ở đoạn rỗng này.
- Sửa .docx: viết `X.append(_p2([], sau=0, giu=True))`, hoặc bỏ đoạn rỗng và dùng `truoc=6` cho đoạn đầu trong bảng.
- Nguyên nhân trên màn hình: `trang.html` dòng 171 chỉ có `break-inside:avoid`.
- Sửa màn hình: thêm `.trang .p:has(+ .vb-cuoi){break-after:avoid}` và `.vb-cuoi{break-before:avoid}`.

**N2. Tên loại viết sai thì vỡ cả chuỗi vai trò mà không có cờ (0095 "QUYÉT", 0134 "THÔNG BẢO").**
- Hậu quả: trích yếu thành đoạn thân (không đậm, lùi đầu dòng, không có đường kẻ), căn cứ in đứng.
- Nguyên nhân:
  - `vb.js` dòng 133 so khớp tuyệt đối.
  - Tham số `loai` của `dung` (dòng 115) **không được dùng ở đâu**.
- Sửa:
  - Khi `loai` khác Công văn mà chưa thấy tên loại trong 5 dòng đầu thân, nhận dòng in hoa ngắn gần đúng (khác không quá 1 ký tự) làm tên loại.
  - Gắn cờ "Tên loại có thể sai chính tả". Không sửa chữ.
  - Dùng `loai` làm điều kiện cho luật căn cứ ở dòng 148.

**N3. Trích yếu nuốt dòng "- Bộ trưởng …" (0071).**
- Dòng này in đậm và đường kẻ nằm dưới nó. Mục "- Chủ tịch…" ngay sau lại thành đoạn thân.
- Nguyên nhân: `vb.js` dòng 135 (`laTy`) không loại dòng mở đầu bằng gạch.
- Sửa: thêm `!/^[-–+]\s/.test(g)`. Với công điện có danh sách "-" mà không có dòng "… điện:" thì dựng khối nơi nhận điện và gắn cờ "thiếu dòng … điện:".

**N4. Bản in từ màn hình không có số trang.** Gặp ở 8/8 văn bản nhiều trang, trái G22.
- Nguyên nhân: `trang.html` dòng 347 chỉ có `@page{size:A4;margin…}`.
- Sửa: thêm `@top-center{content:counter(page);font:13pt "Times New Roman"}` và `@page:first{@top-center{content:none}}` (A3 §2.1).

### Nhẹ

**L1. Kẻ dưới trích yếu trong .docx dài quá 1/2 dòng chữ khi trích yếu có hai dòng.**
- 0110: 115/158 mm, tỷ lệ 0,73. 0104: 0,67. 0078: 0,63. Màn hình đều ở mức 0,40–0,42.
- Nguyên nhân: `xuat_docx.py` dòng 188 dùng `_rong` của cả chuỗi.
- Sửa: lấy `min(_rong(t,14,True), W)`.

**L2. Kính gửi nhiều nơi lệch giữa hai bản** (§3, điểm 1).
- Nguyên nhân: `trang.html` dòng 163–167 đặt `.kg` là flex ngang.
- Sửa:
  - `.kg{display:block;width:fit-content;margin:6pt auto}`;
  - `.kg-ds{margin-left:` bằng bề rộng "Kính gửi: " `}`;
  - để danh sách xuống dòng, giống .docx.

**L3. Ô độ khẩn trong .docx sai kích thước.**
- Nguyên nhân: `xuat_docx.py` dòng 199–200 đặt `w:ind` bằng `L//4`, nên khung luôn rộng 34 mm; chiều cao không được đặt.
- Sửa:
  - rộng theo mức: HỎA TỐC 30 mm, THƯỢNG KHẨN 40 mm, KHẨN 20 mm;
  - `w:spacing w:line="454" w:lineRule="exact"` để khung cao 8 mm;
  - cân nhắc chữ màu `FF0000`.

**L4. Đoạn mở đầu bằng chữ thường thành đoạn riêng, có lùi đầu dòng** (0098, 0104, 0110). Dòng trước kết thúc bằng ";", nên `vb.js` dòng 73 không nối. Cách này đúng luật 22 của A3, nhưng trông như ngắt sai. Đề xuất: nếu dòng sau bắt đầu bằng chữ thường thì nối lại, kể cả khi dòng trước kết thúc bằng ";".

## 5. Kết luận

**KHÔNG NGHIỆM THU** ở đợt này. Tỷ lệ thành phần đúng là **82,5%**: màn hình 80,3%, .docx 84,7%. Ngưỡng của P3 là 100%.

**Phần đầu và thân đã đạt hoàn toàn trên 12/12 văn bản.** Đó là các mục G10 về cỡ, kiểu, đường kẻ tiêu ngữ và tên cơ quan, "Số" cùng dòng địa danh, căn cứ, Điều, "… điện:", lề và số trang .docx. Tôi đề nghị ghi nhận phần này.

Hai lỗi Chặn (B1, B2) làm **khối ký mang chữ không phải chức vụ**, xảy ra mà không có cờ. Chúng gặp ở 4/12 văn bản và đi thẳng vào tệp .docx. Lỗi N1 làm khối ký mồ côi ở 5/8 văn bản nhiều trang.

Sửa B1, B2 và N1–N4 rồi chạy lại đúng 12 văn bản này bằng `anh_n2/kich_ban/`. Nếu khi đó không còn ô S, M, W nào ở cột C9–C15 thì có thể nghiệm thu, với điều kiện còn lại là bộ 24 văn bản có nhãn của văn thư (P3, mục 4′).

---

## Lần 2: chạy lại sau khi sửa (10/12/2026)

**Cách làm.** Tôi chạy lại đúng 12 văn bản và đúng kịch bản của lần 1. Chỉ đổi một chỗ trong kịch bản: CSS được cắt theo dấu mục trong `trang.html` (vì số dòng đã dịch), không cắt theo số dòng cố định.
- Bản màn hình dựng lại, chụp ảnh và in ra PDF bằng `@media print`.
- Bản .docx dựng lại, đổi sang PDF và sang ảnh.
- Cả 12 bản vẫn qua `kiem_khoi` và `khop_nguon`.
- Tệp: ảnh trong `anh_n2/lan2/`, kịch bản trong `anh_n2/kich_ban/lan2/`.

### Các lỗi lần 1 đã khép

| Lỗi | Kết quả lần 2 |
|---|---|
| B1 nơi nhận lọt sang cột ký | **Khép.** 0071: "- Các Bộ: GTVT, Y tế, CA, NG, VHTTDL;" nằm trọn bên trái. 0078: các dòng nối "TNMT, TP, …" được nối vào mục "- Các Bộ: YT, …". 0095: "TC, XD, TP;" ở lại cột nơi nhận. Cột ký chỉ còn quyền hạn và chức vụ. |
| B2 phụ lục đổ vào khối ký | **Khép.** 0104 tách phụ lục, có cờ `phu_luc_khong_tieu_de`. "TÌNH HƯỚNG THỦ TỤC" là tiêu đề phụ lục, bắt đầu trang mới khi in. "Tungnt, QĐ/T12/2026" thành ô 12, cỡ 11. 0098: "Minh Tuấn" nằm dưới dòng Lưu, nay là ô 12; người ký là "[Họ và tên]". |
| N1 khối ký mồ côi | **Khép trên bản in từ màn hình:** cả 8 văn bản nhiều trang đều có đoạn thân đi cùng khối ký. **Chưa khép trong .docx:** xem R1. |
| N2 tên loại viết sai | **Khép.** "QUYÉT ĐỊNH" (0095) và "THÔNG BẢO" (0134) nhận vai trò tên loại. Cây có `saiTenLoai`, trang hiện cờ "Phải sửa" kèm nút Thay. Trích yếu in đậm, căn cứ của 0095 in nghiêng. |
| N3 trích yếu nuốt dòng "-" | **Khép.** Trích yếu của 0071 chỉ còn hai dòng "Về việc …". |
| N4 số trang bản in | **Khép.** Từ trang 2 có số trang ở lề trên; trang 1 không có. |
| L1 kẻ dưới trích yếu .docx | Đường kẻ đầu tiên nay dài 66 mm, bằng 0,42 dòng chữ, **nhưng xem R1**. |
| L3 ô khẩn .docx | Một phần. Khung rộng 28,2 mm, ôm chữ, nhưng vẫn chỉ cao **6,3 mm** (quy định 8 mm). |

### Lỗi mới hoặc còn lại

**R1 (Chặn, hồi quy). Tệp .docx có thêm một đường kẻ ngang sau mọi đoạn đứng sau trích yếu.**
- Gặp ở 9/12 văn bản: mọi thông báo, quyết định và công điện. Đường kẻ dài 66 mm, chen giữa các đoạn căn cứ, các Điều và đoạn thân, ngay đến trước khối ký. Ảnh `lan2/M12-0110_docx-1.png`.
- Nguyên nhân: `xuat_docx.py` dòng 188. Lệnh `ty_dong.clear()` bị dán vào **sau dấu `#`** nên thành chú thích. Danh sách `ty_dong` không bao giờ được xoá, và `dong_ty()` vẽ một đường kẻ trước mỗi khối.
- Hệ quả kéo theo:
  - `keepNext` ở dòng 227 rơi vào đoạn kẻ thừa thay vì đoạn thân cuối. Khối ký .docx vì thế **vẫn mồ côi** ở 0069, 0078 và 0104.
  - 0098 bị đẩy lên 3 trang.
- Sửa: tách `ty_dong.clear()` ra khỏi chú thích.
- Thử trên một bản chép trong `/tmp`, không chạm kho: chỉ sửa dòng này là hết đường kẻ thừa. Khi đó không văn bản nào mồ côi khối ký, kẻ dưới trích yếu của 0069 là 32,4/88 mm (0,37) và của 0110 là 66/158 mm (0,42). Tôi **không** tính bản thử này vào điểm.

**R2 (Nhẹ). Kính gửi nhiều nơi: hai bản nay khớp nhau, nhưng khớp theo cách màn hình.**
- Mục đầu nằm cùng dòng với "Kính gửi:"; gạch "-" ở 64,4 mm, bên phải dấu hai chấm (63,1 mm), không ở dưới nó.
- Lần 1 tôi chấm theo PL I.II.9.d ("xuống dòng … thẳng hàng … dưới dấu hai chấm", cùng cách hiểu của A3 và P3). Giữ nguyên cách chấm đó thì 0001 và 0058 sai ở cả hai bản.
- Đề nghị văn thư chốt một cách trình bày, rồi áp cho cả `trang.html` (dòng 163–167) và `ds_dong` trong `xuat_docx.py`.

**R3 (Nhẹ).** Ô khẩn trong .docx cao 6,3 mm. Cần thêm `w:spacing w:line="454" w:lineRule="exact"` (`xuat_docx.py` dòng 199–200).

**R4 (Nhẹ, không tính điểm).** Bản nháp 0071 không có dòng "… điện:". Hai mục "-" phía sau hiện như đoạn thân, có lùi đầu dòng, và không có cờ "thiếu dòng … điện:".

### Bảng thành phần × văn bản, lần 2

Ký hiệu giữ như lần 1.
- Lỗi R1 được ghi ở **C9** (đường kẻ trích yếu lặp lại) và **C12** (đường kẻ chen vào thân). Lỗi này cũng làm khối ký mồ côi, ghi ở C14.
- Các văn bản nhiều trang ở C15 giữ đúng như lần 1, để hai lần so được với nhau.

| VB | C1–C6 | C7 | C8 | C9 | C10 | C11 | C12 | C13 | C14 | C15 | C16 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| CV 0001 | Đ | S (R2) | · | · | · | · | Đ | Đ | Đ | · | · |
| CV 0002 | Đ | Đ | · | · | · | · | Đ | Đ | Đ | · | · |
| CV 0058 | Đ | S (R2) | · | · | · | · | Đ | Đ | Đ | Đ | · |
| TB 0110 | Đ | · | Đ | W | · | · | W | Đ | Đ | Đ | · |
| TB 0128 | Đ | · | Đ | W | · | · | W | Đ | Đ | · | · |
| TB 0134 | Đ | · | Đ | W | · | · | W | Đ | Đ | Đ | · |
| QĐ 0095 | Đ | · | Đ | W | Đ | Đ | W | Đ | Đ | Đ | · |
| QĐ 0098 | Đ | · | Đ | W | Đ | Đ | W | Đ | Đ | Đ | · |
| QĐ 0104 | Đ | · | Đ | W | Đ | Đ | W | Đ | W | Đ | · |
| CĐ 0069 | Đ | · | Đ | W | Đ | · | W | Đ | W | Đ | W |
| CĐ 0071 | Đ | · | Đ | W | · | · | W | Đ | Đ | · | · |
| CĐ 0078 | Đ | · | Đ | W | Đ | · | W | Đ | W | Đ | · |

Ở cột C1–C6, C6 (V/v) chỉ có ở công văn.

**Tỷ lệ đúng (137 ô mỗi bản)**

| Bản | Lần 1 | Lần 2 | Lần 2, nếu văn thư chấp nhận cách trình bày Kính gửi |
|---|---|---|---|
| Màn hình và bản in | 80,3% | **98,5%** (135/137) | 100% |
| .docx | 84,7% | **82,5%** (113/137) | 83,9% |
| Chung | 82,5% | **90,5%** (248/274) | |

Nếu sửa riêng dòng 188 (kết quả bản thử, không tính điểm), .docx sẽ đạt 97,8%: chỉ còn R2 và R3.

### Kết luận lần 2

**KHÔNG NGHIỆM THU tệp .docx, vì có lỗi Chặn hồi quy R1.**
- Tệp .docx là lối xuất chính. Hiện 9/12 tệp mang đường kẻ thừa giữa các đoạn, và 3 tệp có khối ký mồ côi.

**Màn hình và bản in đạt.** Tất cả lỗi Chặn và Nặng của lần 1 đã khép. Chỉ còn R2 chờ văn thư chốt.

**Điều kiện để nghiệm thu:**
1. Sửa `xuat_docx.py` dòng 188 (một dòng).
2. Đặt chiều cao 8 mm cho ô khẩn (R3).
3. Văn thư chốt cách trình bày Kính gửi nhiều nơi (R2).
4. Thêm một phép thử máy: đếm đường kẻ trong `document.xml`. Mỗi văn bản chỉ được có 2 đường kẻ phần đầu và nhiều nhất 1 đường kẻ trích yếu.

Sau đó chạy lại `anh_n2/kich_ban/lan2/`. Nếu không còn ô W hay S ở C9, C12 và C14 thì nghiệm thu, với điều kiện còn lại là bộ 24 văn bản có nhãn của văn thư (P3, mục 4′).
