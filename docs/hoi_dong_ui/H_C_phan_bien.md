# H_C · Phản biện chéo H_A, H_B và phán quyết bộ thử `vb.js`

Thành viên hội đồng C, ngày 10/12/2026. Nhãn: **AI kiểm**, không có người chấm. Không sửa kho; mọi lần chạy đều làm trên bản chép ở `/tmp/hc/`.

## 1. Kiểm lại số pilot

Tôi chạy `chay_pilot.sh` trên bản chép. Kết quả trùng từng byte với `H_B/ra_*`:
- 266/257, 266/257, 267/259 và 266/257 khối trên 268;
- sha256 của 6 PDF đều đúng.

**Số đúng, nhưng có ba chỗ yếu:**
1. **Không ghim phiên bản `vb.js`.** Pilot chạy với `vb.js` đang sửa dở, chưa commit (mtime 08:08, sha256 `6091212f…`). `doi_chieu.json` không ghi phiên bản này.
2. **`dau_hieu` là chuỗi cố định, không phải số đo.** Ví dụ khối "Nơi nhận:" cỡ 14 ở 599 vẫn ghi `co_12`.
3. **"chac" có dùng chữ.** Docstring nói khối phải dựa vào chữ thì hạ xuống `vua`, nhưng `dieu` vẫn được `chac` nhờ `chu_Dieu`. Vì thế con số "268/268 chac" một phần là do cách đặt luật.

**Soát tay 12449 (CV) và 2353 (QĐ).**
- Vai hợp lý ở cả hai: Kính gửi, V/v, căn cứ nghiêng, các Điều, nơi nhận, khối ký.
- Có một chỗ đáng bàn: `- Lưu: VT, KGVX. LT` được gán `cuoi.nn` "chac", trong khi "LT" là ô 12.
- Cả bộ suy nhãn lẫn `vb.js` đều đồng ý với nhãn này. Đây đúng là kiểu **điểm mù chung** mà phép đối chiếu không bắt được.

**Thử ngoài mẫu (phát hiện chính).** Tôi lấy ngẫu nhiên (hạt giống 20261210) 9 PDF có lớp chữ, sinh từ Word, cấp tỉnh: 3 TB, 3 CV của Hưng Yên/Thái Bình và 3 QĐ của Thái Nguyên. Chạy trên đó `suy_nhan.py` đúng bản pilot (sha256 `133f2e85…`):
- 1/9 tệp **sập** (`KeyError 'tu'`, tn-80768).
- Có **≥ 21/345 nhãn "chac" sai rõ** (6,1%, đây là cận dưới):
  - số trang giữa trang thành `doan`;
  - "PHỤ LỤC" thành `cuoi.ky`;
  - ô bảng phụ lục ("Diện tích", "Ghi chú", "12.031,9") thành `cuoi.hoTen`;
  - dòng tràn của một mục Kính gửi bị tách thành mục riêng.
- Văn bản chờ ký số để trống số và ngày, nên "Số:" và "/UBND-…" bị tách thành hai khối.
- `vb.js` khớp vai 58,5%, nhưng gắn cờ `khong_nhan_ra_phan_dau` ở cả 8 văn bản, tức là có báo.

**Kết luận:** độ chính xác 100% trong mẫu là quá khớp, đúng như H_B tự cảnh báo. Ngoài mẫu, nhãn "chac" còn sai khoảng 6% trở lên. Bộ suy nhãn chưa đủ tư cách làm nhãn vàng.

**9 văn bản này nay đã bị nhìn thấy.** Chúng gia nhập tập phát triển cùng 6 văn bản pilot, và phải loại khỏi mọi tập kiểm.

## 2. Lỗ hổng của P5

**a. Tính vòng.** Bộ suy nhãn đọc phông và tọa độ, còn `vb.js` chỉ đọc chữ. Hai họ tín hiệu này khác nhau thật, đó là điểm mạnh. Nhưng vòng vẫn rò qua bốn đường:
1. Bộ vai lấy nguyên từ `vb.js`, kể cả việc không có vai tiểu mục hay khoản. Sai về phân loại thì hai bên sai giống nhau.
2. Chuỗi đầu vào do chính bộ suy nhãn dựng:
   - cột luôn cách nhau **≥ 3 dấu cách**, đúng ngưỡng tách cột mà `vb.js` dùng sau bản sửa B1;
   - ở kiểu nháp, **dòng trống được chèn đúng chỗ bộ suy nhãn mở đoạn** (x0 thụt 15–60 pt). Như vậy ranh giới vàng bị mớm thẳng cho `vb.js`.
3. Cùng một hệ AI viết cả hai, và H_B viết luật khi đã đọc `vb.js` theo từng số dòng.
4. Kiểu nháp tổng hợp không giống bản nháp thật trong m12:
   - bản nháp thật có kẻ "—————";
   - dòng trống chen giữa các mục nơi nhận;
   - "Nơi nhận: KT. …" nằm cùng dòng.

**Cách bẻ vòng:**
- **Đặc tả vai độc lập.** Dựng bộ vai từ các ô 1–14 của NĐ 30, Phụ lục I, Mục IV, không lấy từ `vb.js`. Sau đó ánh xạ sang vai của `vb.js` bằng một bảng công khai.
- **Bộ suy nhãn thứ hai.** Một tác tử mới, không được đọc `vb.js` lẫn `suy_nhan.py`, viết lại bộ suy nhãn từ đặc tả đó trên `pdftotext -bbox`. Khối nào hai bộ bất đồng thì gán `khong_ro`.
- **Vòng có đáp án biết trước.** Lấy cây khối đã biết, xuất bằng `xuat_docx.py`, chuyển sang PDF bằng soffice, rồi đưa qua bộ suy nhãn. Phép này đo đúng khả năng "định dạng → vai" của bộ suy nhãn mà không cần `vb.js`. Thêm biến thể lệch thật như nơi nhận cỡ 14 hay Điều đậm cả dòng.
- **Biến đổi sang kiểu nháp tách khỏi nhãn.** Tham số biến đổi lấy từ thống kê đo trên 153 bản nháp m12, không suy từ độ thụt. Có thêm biến thể đối kháng không có dòng trống.

**b. Rò rỉ tập kiểm.** Bộ 24 phải là văn bản mới:
- danh sách chọn bằng kịch bản có hạt giống, commit trước khi mở tệp;
- `suy_nhan.py`, `doi_chieu.js`, `vb.js` và kịch bản cổng đều ghim sha256 trước khi tải.

**c. Thiên lệch mẫu.**
- Pilot chỉ có VPCP/TTg tháng 11–12/2026.
- Kho dự án đã có sẵn 8.537 PDF kèm manifest sha256 (`/home/claude/vbhc/data/raw_pdf`), gồm 885 tệp có lớp chữ, của Hưng Yên, Thái Bình và Thái Nguyên. Phải phân tầng theo cấp ban hành.
- Bộ lọc "Creator Word" làm lệch mẫu, và PDF quét không được kiểm. Phải ghi rõ Bộ A chỉ kiểm đường có lớp chữ.

**d. Tiêu chí đạt.**
- Ngưỡng 98% cần nêu rõ là micro trên khối, kèm sàn theo văn bản và theo loại.
- Phải nói "không rõ" được tính thế nào.
- Phải có điều kiện "không kết luận được" khi "không rõ" quá nhiều.

**e. Bộ B.** Đây là vòng kín nhất: AI gắn nhãn cho bản nháp do AI viết, để chấm bộ dựng do AI viết.
- Mối quan hệ giữa hai tác tử cùng họ thì đã ghi ở QĐ-08 và QĐ-19.
- N2 đã soát tay 12 bản nháp m12 ở mức AI kiểm.
- **Bộ B làm sau, chỉ để chẩn đoán, không làm cổng.**

**f. Tên gọi.** QĐ-39 và mục 4′ ghi "nhãn văn thư". P5 không thay được nhãn đó. Phải có một QĐ mới ghi đạt ở mức "nhãn suy (AI kiểm)", và không bao giờ ghi "văn thư".

## 3. Rà soát H_A

1. **CV 1826/BNV-CVT&NN:** không tìm thấy, và ký hiệu lệch cách viết tắt năm 2026 (CVT&LTNN). Không viện dẫn ở bất cứ đâu, kể cả trong DECISIONS. Gỡ hẳn, không để ở dạng "chờ bản gốc".
2. **"15/16 xuống dòng":** 4 văn bản đánh dấu (W) đọc qua WebFetch, tức là một mô hình nhỏ tóm tắt lại, không có tọa độ. Số đo được là **11/12**. Mẫu cũng là mẫu thuận tiện, không ngẫu nhiên.
3. **"Xuống dòng" không mâu thuẫn mẫu chính thức.** Tôi đọc `nd30_pl.txt` trên VM: Phụ lục III, Mục II, **Mẫu 1.5 Công văn**, có "Kính gửi:" một dòng riêng, các "-" ở dòng dưới. Bảng ví dụ ô 8a của Phụ lục I cũng vậy. H_A ghi mẫu 1.5 trong mục Phụ lục I, phải sửa thành Phụ lục III.
4. **Mâu thuẫn thật nằm ở vị trí ngang của gạch.** Ba nguồn chính thức nói ba kiểu:
   - lời văn: "dưới dấu hai chấm";
   - bảng ví dụ: ngay sau dấu ":";
   - Mẫu 1.5: dưới chữ "gửi".

   H_A chọn "cuối dấu ':' + 1 dấu cách", tức lệch khoảng 3–7 pt. Mục 4′ lại đòi gạch "ngay dưới ':'" trong 1 px. **Theo khuyến nghị của H_A, cổng 4′ sẽ trượt.** Phải chốt bằng số trước khi đo: x_gạch nằm trong khoảng [x đầu dấu ":" − 1 px; x cuối dấu ":" + 4 pt].
5. **Khối "Kính gửi" canh giữa** là thói quen trình bày, NĐ 30 không quy định. Bộ kiểm thể thức chỉ được "nên xem", không được "phải sửa".
6. **Hiệu lực NĐ 30** mới dựa vào trang thứ cấp. Trước khi phát hành phải đối chiếu vbpl.vn hoặc Công báo.
7. **Tên Bộ KH&ĐT:** dùng bộ kiểm "tên bộ đã hợp nhất" sẵn có trong `kiem_trung_thuc`, không dựa vào hiểu biết chung.
8. **datafiles.chinhphu.vn:** H_A gặp 403, còn H_B tải được. Phải ghi đường mạng (container hay VM) vào manifest.

## 4. Phán quyết

**Chấp nhận P2 làm lõi, có sửa. Không làm Bộ B như một cổng. Không gọi bất kỳ kết quả nào là "nhãn văn thư".**

**Bước 0. QĐ mới (trước mọi việc)**
- Ghi nhận việc thay "nhãn văn thư" bằng "nhãn suy (AI kiểm)".
- Ghi 15 văn bản phát triển (6 pilot và 9 văn bản H_C).
- Gỡ CV 1826.
- Chốt dung sai gạch Kính gửi như mục 3.4.

**Bước 1. Sửa bộ suy nhãn thành v0.2, chỉ dùng 15 văn bản phát triển**
- Sửa lỗi sập và số trang giữa trang.
- Phụ lục và bảng gán `khong_ro`.
- Dòng tràn Kính gửi nối vào mục.
- `dau_hieu` ghi số đo thật.
- Khối nào dùng chữ thì không được `chac`.
- Bộ vai lấy theo đặc tả NĐ 30.
- Kiểu nháp dựng theo thống kê m12.

**Bước 2. Răng (đặt trước, phải đạt trước khi dùng)**
- `doi_chieu.js`: cài 200 lỗi giả (đổi vai, gộp hoặc tách khối) và phải bắt được **100%**.
- Vòng có đáp án biết trước (≥ 12 cây, gồm 3 biến thể lệch): nhãn `chac` khớp **≥ 99%**.
- Bộ suy nhãn độc lập thứ hai, trên 15 văn bản phát triển: đồng thuận với nhãn `chac` **≥ 97%**.

**Bước 3. Đóng băng**
- Commit kịch bản chọn mẫu, với hạt giống công bố trước.
- Ghi sha256 của cả bốn công cụ cùng phiên bản pdfplumber.

**Bước 4. Bộ A gồm 32 văn bản mới (24 cho cổng, 8 dự phòng cho bản quét hoặc tệp sập)**
- Mỗi loại CV, TB, QĐ, CĐ có 6 văn bản, trong đó ≥ 2 văn bản cấp tỉnh. CĐ cấp tỉnh tải mới nếu kho không có.
- Có ≥ 1 văn bản phụ lục chung tệp.
- Mỗi văn bản dựng 3 đầu vào: layout, nháp-m12, nháp không dòng trống.

**Bước 5. Cổng `vb.js` (đặt trước)**

Mẫu số là các khối `chac` mà hai bộ suy nhãn cùng đồng ý.

Kiểu nháp, đạt khi cả bốn điều sau cùng đúng:
- vai ≥ 98% (micro);
- không văn bản nào dưới 93%;
- không loại nào dưới 96%;
- ranh giới ≥ 95%.

Kiểu layout: 0 khối sai vai mà không có cờ.

"Không rõ":
- loại khỏi mẫu số nhưng báo riêng;
- nếu chiếm quá 10% số khối của bất kỳ loại nào thì kết luận là **KHÔNG KẾT LUẬN**, không phải ĐẠT;
- muốn sửa luật thì lên phiên bản mới và lấy văn bản mới.

**Bước 6. Khi có người thật nhận lời (QĐ-06)**
- Một cộng sự chấm mù 6 văn bản của Bộ A.
- Báo cáo độ đồng thuận. Chỉ sau bước này mới được ghi "đạt có người kiểm".

**Bước 7. Bộ B thu nhỏ, sau cùng, chỉ chẩn đoán**
- 12 bản nháp m12 mới, khác 12 bản N2 đã dùng.
- Hai tác tử gắn nhãn mù; chỗ bất đồng gán `khong_ro`.
- Báo cáo riêng theo `nguon_nhan`.

**Không làm**
- Không tính 15 văn bản phát triển vào điểm.
- Không sửa luật giữa lượt chạy.
- Không dùng nhãn AI làm cổng.
- Không phát lại PDF; chỉ lưu URL kèm sha256.
- Không chọn quyết định về một công dân.
- Không ép lint chặn vị trí khối Kính gửi.
- Không viện dẫn CV 1826.
