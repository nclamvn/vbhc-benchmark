# H_B · Dữ liệu kiểm cho bộ dựng cây khối `vb.js`: không có văn thư thì lấy nhãn ở đâu

Người viết: thành viên hội đồng B (dữ liệu kiểm). Ngày 10/12/2026. Nhãn của báo cáo: **AI kiểm**. Không có người chấm nào tham gia. Tôi không sửa tệp nào trong kho.
Căn cứ: QĐ-39 ("Còn mở: bộ 24 văn bản có nhãn văn thư"), N2 §3–§4, P3 mục 4′.
Tệp làm việc nằm ở `/home/claude/hoi_dong/H_B/`.

## 1. Các phương án và điểm chấm

Thang điểm 1–5, điểm cao là tốt. Riêng cột "Rủi ro sai nhãn": 5 là rủi ro thấp.

| | Gần sự thật | Chi phí | Tái lập | Rủi ro sai nhãn | Pháp lý | Dữ liệu cá nhân | Tổng |
|---|---|---|---|---|---|---|---|
| **P1** Chờ văn thư thật | 5 | 1 (chưa có người, không biết bao giờ có) | 3 | 4 (cần hai người gắn và chấm độ đồng thuận) | 5 | 5 | 23 |
| **P2** Nhãn suy từ bản PDF đã ban hành (sinh từ Word) | 4 | 5 | 5 | 4 | 5 | 4 | **27** |
| **P3** Tệp .doc/.docx gốc trên cổng cơ quan | 5 (nếu đúng là bản ban hành) | 4 | 3 (đường dẫn hay chết) | 4 | 4 | 3 | 23 |
| **P4** Hai tác tử AI gắn nhãn độc lập | 2 | 5 | 2 (mô hình thay đổi theo thời gian) | 2 (hai AI dễ sai giống nhau) | 5 | 5 | 21 |
| **P5** Kết hợp P2 làm lõi, P4 cho bản nháp, P1 kiểm mẫu | 4 | 4 | 4 | 4 | 5 | 4 | **25** (xếp đầu, lý do dưới) |

**Lý do chấm**
- **P2.** Phông, đậm, nghiêng, cỡ chữ, canh lề, thụt đầu dòng và đường kẻ đều do văn thư cơ quan ban hành trình bày thật. Nhãn chỉ *suy* từ các dấu hiệu đó, nên một luật sai sẽ cho nhãn sai. Vì thế phương án này không được 5 điểm ở cột "gần sự thật".
- **P3.** Tệp .docx cho kiểu đoạn chính xác, kể cả ranh giới đoạn. Nhưng:
  - ba trang danh sách tôi tải trên vanban.chinhphu.vn chỉ có PDF, kể cả tệp đính kèm `-kem.pdf`;
  - .doc trên cổng địa phương thường là dự thảo xin ý kiến, không phải bản ban hành (tôi chưa đo tỷ lệ này);
  - thuộc tính `core.xml` lộ tên người soạn.
- **P4.** Chỉ dùng được với nhãn ghi "AI kiểm", và không thay được nhãn văn thư.

**Xếp hạng: P5 > P2 > P3 > P1 > P4.**
- P2 là lõi duy nhất vừa rẻ, vừa tái lập được, lại mang dấu tay văn thư thật.
- P2 **không gắn được nhãn cho bản nháp mô hình**, vì bản nháp không có bản ban hành. Mục 4′ lại đòi 4 bản nháp mỗi loại. Vì vậy cần P5.
- P1 không bị bỏ. Nó chuyển thành bước kiểm mẫu khi có văn thư, không chặn tiến độ.

**Pháp lý.** Điều 15 Luật SHTT liệt kê các đối tượng không thuộc phạm vi bảo hộ quyền tác giả. Theo bản tóm tắt điều này, nhóm đó gồm [văn bản quy phạm pháp luật, văn bản hành chính và văn bản thuộc lĩnh vực tư pháp, kèm bản dịch chính thức](https://thuvienphapluat.vn/hoi-dap-phap-luat/cac-doi-tuong-khong-thuoc-pham-vi-bao-ho-quyen-tac-gia-235097.html). Cả trang này lẫn [LuatVietnam](https://luatvietnam.vn/tin-phap-luat/3-doi-tuong-khong-duoc-bao-ho-quyen-tac-gia-230-30625-article.html) đều trích Luật 2005 cùng Điều 19 NĐ 22/2018. **Tôi chưa đọc nguyên văn văn bản hợp nhất mới nhất.** Cần đối chiếu trước khi phát hành dữ liệu, cùng lúc với việc tra lại NĐ 30 như QĐ-39 đã ghi.

**Dữ liệu cá nhân.** Văn bản có tên công chức và người ký, đã được công bố công khai.
- Tránh quyết định cá biệt về **một công dân** (khen thưởng, kỷ luật, xử phạt). Ưu tiên quyết định về tổ chức (thành lập, giải thể Hội đồng, Ban).
- Không phát lại tệp PDF. Chỉ lưu URL kèm sha256, chữ đã dựng và nhãn.

## 2. Khả thi

**Mạng**
- `vanban.chinhphu.vn/robots.txt` trả `User-agent: * / Allow: /`.
- Tệp PDF nằm ở `datafiles.chinhphu.vn` (kho lưu đối tượng). Ở đó `robots.txt` trả 403 `AccessDenied` của chính kho, tức là không có tệp đó, không phải proxy chặn.
  - Tôi tải các PDF được trang chủ (đã cho phép) liên kết thẳng tới, mỗi lần cách ≥ 3 giây, User-Agent chung.
  - Tôi không gặp 403 hay 407 nào trên tệp PDF.
- Cả container cloud lẫn VM đều tải được.

**Công cụ.** VM có `pdftotext`, `pdffonts`, `pdfinfo`, `python3`, `pdfplumber 0.11.10`, `pip 25.3`, `node`; không có `fitz`. Container có `pdfplumber 0.11.10` và `node 22`, nên pilot chạy hẳn trong container.

**Chất lượng nguồn**
- Trong 10 PDF đã tải, **2 tệp là bản quét** (597/TB-VPCP, 2385/QĐ-TTg). `pdffonts` chỉ thấy chữ của dấu ký số, không có lớp chữ thân. Phải lọc theo `Creator: Microsoft Office Word` và có lớp chữ, đồng thời **tải dư khoảng 25%**.
- Tệp sinh từ Word có phông Times New Roman nhúng (Bold, Italic, BoldItalic), chữ dựng sẵn và có dấu cách thật.
- Hai biến thể trang khiến luật suy nhãn phải đo lề theo từng trang: có tệp khổ Letter (612×792), có trang lề trái 99 pt thay vì 85 pt.
- Dấu ký số của Ban Cơ yếu nằm trong annotation. pdfplumber không lấy chữ của nó, nhưng pdftotext có lấy.

## 3. Pilot P2 trên 6 văn bản

**Mẫu**
- CV 12449/VPCP-KGVX: Kính gửi ba nơi, xếp thành danh sách.
- CV 12394/VPCP-PL: Kính gửi một dòng.
- TB 615/TB-VPCP và TB 599/TB-VPCP: thông báo kết luận; 599 có mục I/II/III in hoa.
- QĐ 2367/QĐ-TTg (giải thể Ban Chỉ đạo) và QĐ 2353/QĐ-TTg (thành lập Hội đồng): Điều có khoản.

Danh sách nguồn kèm URL và sha256 ở `H_B/nguon.json`.

**Cách làm**
- `suy_nhan.py` đọc từng ký tự qua pdfplumber.
- Gom ký tự thành hàng theo đường chân chữ, tách cột khi khoảng trống > 15 pt, đo lề trái và lề phải cho từng trang.
- Gắn vai **chỉ theo định dạng và vị trí**:
  - Phần đầu: hàng có đoạn nghiêng bên phải là địa danh, ngày tháng; đoạn đứng cùng độ cao bên trái là Số.
  - Thân: đậm, in hoa, canh giữa và đứng đầu thân là tên loại; đậm, chữ thường, ngay sau tên loại là trích yếu; đoạn nghiêng trước "QUYẾT ĐỊNH:" là căn cứ.
  - Đoạn: bắt đầu ở hàng thụt đầu dòng. Hàng sát lề là phần nối, nhưng chỉ khi hàng trước chạm lề phải.
  - Phần cuối: bắt đầu ở đoạn đậm nghiêng ngắn sát lề trái (Nơi nhận). Cỡ chữ nơi nhận được tính tương đối theo chính văn bản.
- Không dùng biểu thức chính quy vai trò của `vb.js`. Chỗ phải dựa vào chữ thì có cờ (ví dụ `chu_Dieu`).
- Chữ cho `VB.dung` được dựng từ chính PDF: bỏ dấu ký số, số trang và đường kẻ. Có bốn cách dựng để đo độ nhạy:
  - layout kiểu pdftotext, đường kẻ bị bỏ;
  - layout, đường kẻ giữ dạng "____";
  - layout, đường kẻ thay bằng dòng trống;
  - kiểu bản nháp: cột cách một dấu cách, dòng trống giữa các đoạn, không thụt lề.
- `doi_chieu.js` gọi `require(.../vb.js)`. Với mỗi khối vàng, nó lấy khối `VB.dung` phủ nhiều ký tự nhất rồi so vai. Ranh giới được tính là khớp khi khối đó phủ ≥ 95% khối vàng và không phủ quá 5% khối vàng khác.

**Kết quả: 268 khối vàng**

| Cách dựng chữ | Khớp vai | Khớp cả ranh giới | Văn bản đúng trọn vai |
|---|---|---|---|
| layout, bỏ kẻ | 266 (99,25%) | 257 (95,9%) | 4/6 |
| layout, giữ "____" | 266 (99,25%) | 257 (95,9%) | 4/6 |
| layout, kẻ thành dòng trống | 267 (99,63%) | 259 (96,6%) | 5/6 |
| kiểu bản nháp | 266 (99,25%) | 257 (95,9%) | 4/6 |

Ở ba cách layout, công văn và quyết định đều đạt 100% vai. Ở kiểu bản nháp, quyết định vẫn đạt 100%, nhưng hai công văn sai vai họ tên người ký (lệch 4 bên dưới). `VB.dung` **không gắn cờ nào** (`ghi` rỗng) ở cả 6 văn bản. Như vậy các khối sai vai đều **không có cờ**, trượt tiêu chí của P3 cho bản OCR.

**Lệch cụ thể**
1. **Trích yếu thông báo bị nuốt vào đoạn đầu** (599 ở cả ba cách layout; 615 khi bỏ kẻ hoặc giữ "____").
   - Ví dụ: "Kết luận của Phó Thủ tướng … tại buổi làm việc với lãnh đạo tỉnh Hưng Yên Chiều ngày 18 tháng 11…" thành một khối `doan`.
   - Nguyên nhân: luật 22 (`donVi`, `vb.js` dòng 79) nối dòng khi dòng trước không kết thúc bằng dấu câu. Trích yếu không có dấu câu cuối, còn đường kẻ ngăn cách ở 599 là **nét vẽ**, không phải chữ.
2. **Tách đoạn sai khi dòng ngắt cứng rơi đúng dấu câu** (vai đúng, ranh giới sai; 6 chỗ ở 599 và 615).
   - Ví dụ: "…đại diện các Bộ:" xuống dòng "Công Thương, Xây dựng, Nông nghiệp và Môi trường". Phần nối bị dính vào đoạn sau: "…Môi trường Sau khi nghe Báo cáo…".
   - Ví dụ: "e) … thuộc phạm vi quản lý;" xuống "bảo đảm an toàn thông tin…".
   - Nguyên nhân: `truocXong` (dòng 79). `vb.js` gọi `trim()` nên bỏ mất thông tin thụt đầu dòng, dù chữ dạng layout vẫn còn khoảng trắng đầu dòng.
3. **Mục in hoa hai dòng bị tách làm hai `muc`**: "I. VỀ TÌNH HÌNH … TRONG" / "10 THÁNG ĐẦU NĂM 2026". Lý do là dòng in hoa luôn mở đơn vị mới (dòng 78).
4. **Chỉ gặp ở kiểu bản nháp: họ tên người ký thành `nn_o12`** (12449 "Đỗ Ngọc Huỳnh", 12394 "Phạm Mạnh Cường").
   - Luật ô 12 (dòng 111) dựa vào độ thụt dưới 20 ký tự. Bản nháp không thụt lề nên luật trượt.
   - Đây cùng họ lỗi với B1 của N2.

**Phát hiện phụ.** Bản ban hành thật cũng lệch NĐ 30. Đó là lý do bộ thử phải lấy từ văn bản thật:
- 599: "Nơi nhận:" cỡ 14, danh sách nơi nhận cỡ 12;
- 2353: cả dòng Điều 6, Điều 7 đều in đậm.

**Độ tin của nhãn suy**
- Theo luật, 268/268 khối mang `do_tin = "chac"`. Các nhánh `vua` và `khong_ro` có sẵn nhưng không bị kích hoạt:
  - căn cứ in đứng;
  - đoạn đậm không có chữ "Điều";
  - dòng trước ngắn mà dòng sau không thụt;
  - đoạn nằm ngoài luật phần cuối.
- Tôi (AI) đã đọc soát cả 268 khối và không thấy sai vai. Đây vẫn là **AI kiểm**, chưa phải người kiểm.
- **Cảnh báo quá khớp:** trong pilot tôi sửa 5 lỗi của chính bộ suy nhãn trên cùng 6 văn bản này: gom hàng, lề theo trang, Số khác hàng địa danh, Nơi nhận cỡ 14, nơi nhận cỡ 12. Vì vậy con số 100% "chắc" chưa có giá trị ngoài mẫu.
- **Chỗ phải để "không rõ"** khi mở rộng:
  - dấu khẩn dạng con dấu ảnh;
  - đường kẻ dạng nét vẽ (nhãn vẫn suy được, nhưng không có trong chữ);
  - đoạn không thụt sau dòng ngắn;
  - phụ lục tách thành tệp riêng;
  - danh sách "-" trong thân có thụt treo;
  - bảng.

## 4. Đề xuất

**Phương án: P5**
- **Bộ A (thật, nhãn suy):** 24 văn bản đã ban hành, mỗi loại 6. Mỗi văn bản dựng thành 2 đầu vào: layout (đo theo tiêu chí OCR của P3) và kiểu bản nháp (đo theo ngưỡng ≥ 98%). Tổng là 48 đầu vào.
- **Bộ B (bản nháp, đúng như 4′):** mỗi loại 4 bản nháp mô hình và 2 bản m12, tổng 24. Nhãn do hai tác tử AI gắn độc lập và ghi "AI kiểm".
  - Chỉ dùng Bộ B khi cả hai tác tử đạt ≥ 99% vai so với Bộ A.
  - Chỗ hai tác tử bất đồng thì nhãn là `khong_ro`.
- **P1:** khi có văn thư, cho chấm mù 6 văn bản của Bộ A và 6 văn bản của Bộ B, rồi ghi độ đồng thuận.

**Phân bổ Bộ A (vanban.chinhphu.vn, 2024–2026, tải dư 25% để bù bản quét)**
- CV: 2 gửi một nơi, 3 gửi nhiều nơi, 1 của bộ có cơ quan chủ quản hai dòng.
- TB: 4 thông báo kết luận (≥ 1 có "I. Về…" chữ thường, để thử `muc_la_ma`), 2 thông báo khác.
- QĐ: 4 quyết định có khoản trong Điều (cá biệt về tổ chức), 1 có phụ lục chung tệp, 1 của UBND tỉnh ("ỦY BAN NHÂN DÂN / TỈNH …").
- CĐ: 4 công điện TTg (trang chủ có `77_cdttg`), ≥ 1 có V/v, ≥ 1 có dấu khẩn. Nếu dấu khẩn là ảnh thì vai `khan` đặt `khong_ro` và lấy chữ từ trích yếu trên cổng.
- **Đóng băng luật suy nhãn trước khi chạy** (`suy_nhan.py` v0.1, sha256 ghi vào tệp nhãn). Văn bản nào luật không phủ thì ghi `khong_ro`, không sửa luật giữa chừng. Muốn sửa luật thì phải lên phiên bản mới và chạy lại toàn bộ.

**Tệp nhãn (JSON, mỗi văn bản một tệp)**
```json
{"ma":"615_tb-vpcp","loai":"thong_bao","url":"https://datafiles.chinhphu.vn/…pdf","sha256_pdf":"…",
 "nguon_nhan":"suy_tu_ban_da_ban_hanh",          // | "ai_kiem_2_tac_tu" | "van_thu"
 "cong_cu":"suy_nhan.py v0.1 (pdfplumber 0.11.10)","sha256_cong_cu":"…",
 "cach_dung_chuoi":{"ke":"trong","kieu":"layout"},"sha256_src":"…",
 "khoi":[{"vai":"trich_yeu","tu":512,"den":640,"chu":"…",
          "do_tin":"chac","dau_hieu":["giua","dam","thuong","sau_ten_loai"],
          "ghi_chu":null}],
 "kiem":[{"ai":"H_B","nhan":"AI kiểm","ngay":"2026-12-10","ket_qua":"268/268 không thấy sai"}]}
```
- `do_tin`: `chac` khi chỉ cần định dạng là xác định được; `vua` khi phải dựa thêm vào chữ; `khong_ro` khi luật không phủ hoặc hai AI bất đồng.
- Ngưỡng 98% chỉ tính trên khối `chac`. Khối `vua` và `khong_ro` được báo riêng.
- `nguon_nhan` là bắt buộc. Báo cáo kết quả phải tách số đo theo từng giá trị `nguon_nhan`. Không bao giờ ghi "văn thư" cho nhãn suy hay nhãn AI.

**Kịch bản tái lập**
- Chạy `sh /home/claude/hoi_dong/H_B/chay_pilot.sh`. Kịch bản này:
  - kiểm sha256 sáu PDF;
  - chạy `python3 -I suy_nhan.py <pdf> <ra> <loai> <ke> <kieu>`;
  - chạy `node doi_chieu.js <ra> [vb.js]` và ghi `doi_chieu.json`.
- Khi mở rộng, thêm `tai.sh`: đọc `nguon.json`, tải cách nhau ≥ 3 giây, dừng ngay khi gặp 403 hoặc 407, lọc bản quét bằng `pdffonts` và `pdfinfo`.

**Việc cho đội dựng** (từ pilot; không thuộc phạm vi tôi sửa)
1. `donVi`: nếu chuỗi còn khoảng trắng đầu dòng, dùng độ thụt để mở hoặc nối đơn vị. Dòng in hoa nối khi dòng trước chạm lề.
2. Trích yếu dừng ở dòng thụt hoặc dòng trống.
3. `nn_o12` không dựa vào độ thụt.
4. Khối `doan` dài trong thông báo phải mang cờ "có thể gộp nhầm".
