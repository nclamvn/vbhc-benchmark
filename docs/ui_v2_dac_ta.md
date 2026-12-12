# Đặc tả giao diện Bàn soạn thảo VBHC · bản 2 (dự thảo v1)

Ngày 10/12/2026. Gộp từ 4 báo cáo hội đồng:
- A1: mẫu giao diện LLM;
- A2: insight khách hàng, nhãn [Đo]/[MP]/[SL]/[GT] giữ nguyên;
- A3: thể thức NĐ 30;
- A4: kiểm toán chức năng.

Mã các mục (G1…) dùng cho phản biện và nghiệm thu.

## 0. Nguyên tắc (không thương lượng)

- **N1 · Bàn làm việc, không phải chat.** Biểu mẫu vào, một tờ văn bản ra, một cột soát bên cạnh. Không có khung hỏi đáp tự do, menu đổi giọng, nhiều phương án, điểm tin cậy % hay nhân cách hoá (A1 §2, A2 K1).
- **N2 · Tờ văn bản là sản phẩm cuối.** Màn hình, bản in và .docx dùng chung một cây khối có vai trò, sinh từ một bộ luật duy nhất: bộ nhận diện bằng JS chạy trong trang. Tệp .docx dựng từ cây khối đó (A3 §4, §2). Không sửa chữ của mô hình khi dựng; khối nào không nhận ra thì hiện như đoạn thân và gắn cờ "chưa nhận ra thể thức".
- **N3 · Không bao giờ trấn an sai.** Không có trạng thái "sạch" hay "không thấy lỗi". Luôn nói máy đã kiểm gì và chưa kiểm gì. Không dùng xanh lá hay dấu tích cho thứ máy không kiểm được (A2 I3, I4, K3).
- **N4 · Mọi thay đổi hoàn tác được.** Không tự xoá chữ của người (A2 K2).
- **N5 · Chạy offline.** Không tải phông, ảnh hay thư viện từ mạng. Một tệp HTML, CSP `default-src 'self'`.
- **N6 · Hợp đồng API giữ nguyên.** Chỉ thêm, không đổi nghĩa: thêm huỷ việc, thêm phản hồi "Báo nhầm", cho .docx nhận cây khối, sửa lỗi tên tệp tiếng Việt (A4 C1).

## 1. Khung ứng dụng

- **G1 · Thanh trên cùng, cao 52 px, thay thanh bên đen.**
  - Bên trái là tên "Bàn soạn thảo".
  - Giữa là các tab (`role=tablist`), theo thứ tự:
    1. **Từ văn bản cũ** (mặc định ở lần đầu, A2 P0-1);
    2. **Soạn mới**;
    3. **Trích vào sổ**;
    4. **Nhật ký**.
  - Ô "Rà thể thức" bỏ khỏi tab; lời giải thích chuyển vào bảng Trợ giúp.
  - Bên phải gồm: đèn quyền riêng tư `● Trong máy · không mạng · Nhật ký tắt` (bấm thì mở bảng "Lưu gì, ở đâu"), nút sáng/tối, nút `?` mở bảng phím tắt và trợ giúp.
  - Lần sau trang mở tab đã dùng gần nhất (lưu trong localStorage, bọc try/catch).
- **G2 · Băng chế độ.** Ở chế độ `thu` hoặc `phat_lai`, có một băng mảnh màu hổ phách dưới thanh trên cùng: "Chế độ thử: chữ không do mô hình viết lúc này, thời gian là giả lập" (A4 C14, A2 I9).
- **G3 · Một bàn làm việc chung cho Từ văn bản cũ và Soạn mới.** Đường vào khác nhau, nhưng kết quả hiện ở cùng một bàn. Tiêu đề bàn luôn nói đúng nguồn: "Từ văn bản cũ · số 146/TB-UBND" hoặc "Máy soạn · …" (A2 I9).

## 2. Bàn làm việc: ba trạng thái bố cục

- **G4 · Trước khi có kết quả** (≥1100 px): cột trái 380 px là biểu mẫu; cột phải là khung giấy.
  - Với Soạn mới, khung giấy có 3 thẻ ví dụ ("dữ liệu mẫu"): bấm vào thì điền sẵn biểu mẫu.
  - Với Từ văn bản cũ, khung giấy là ô dán văn bản cũ.
  - Có một dòng giới hạn: "4 loại: công văn, thông báo, quyết định cá biệt, công điện. Máy không kiểm sự việc."
- **G5 · Khi có kết quả:** biểu mẫu thu thành **dải tóm tắt** ở đầu bàn, gồm loại, số, ngày, trích yếu rút gọn và nút "Sửa đầu vào". Dưới dải là hai cột:
  - **tờ A4** chiếm phần còn lại, tối đa 880 px;
  - **cột Soát** 380 px, cuộn riêng, dính khi cuộn trang.
- **G6 · Dải tiến trình:** `Chờ lượt → Máy viết (n giây, thường 30–90) → Máy kiểm → Xong`.
  - Khi có hàng đợi thì hiện "Trước bạn còn n việc".
  - Trong lúc máy viết, nút chính đổi thành **Dừng (Esc)**.
  - Chữ hiện dần ngay trên tờ A4, chỉ đọc, màu phụ. Trang chỉ tự cuộn khi người dùng đang ở gần đáy.
  - Lúc máy viết, cột Soát ghi "Máy kiểm sau khi viết xong".
  - Mọi nút xuất và chốt bị khoá (A4 C2).
- **G7 · Màn hẹp:**
  - 900–1100 px: cột Soát 320 px.
  - Dưới 900 px: cột Soát thành ngăn kéo bên phải, mở bằng nút "Soát (n)".
  - Dưới 600 px: mọi thứ xếp một cột, tờ A4 co theo bề rộng bằng `zoom`, các tab cuộn ngang. Không cuộn ngang toàn trang (A4 §3.5).

## 3. Tờ văn bản A4 (theo A3)

- **G8 · Trang:** `210mm × 297mm`, đệm 20/15/20/30 mm, chữ đen trên nền trắng kể cả ở chủ đề tối (tuỳ chọn "giấy tối" để sau).
  - Co theo khung bằng `zoom = min(1, bề rộng khung / 793,7)`. Chữ không chảy lại theo khung.
  - Trên màn hình có đường báo ngắt trang ở mỗi 257 mm chiều cao vùng chữ.
- **G9 · Phông:** `"Times New Roman", Tinos, "Liberation Serif", serif`, chỉ dùng phông có sẵn trong máy. Chuẩn hoá chữ về NFC.
- **G10 · Bộ cỡ chữ 13** (A3 §2.3):
  - QH 12 đậm; TN 13 đậm, gạch dưới bằng bề rộng chữ;
  - tên cơ quan 12 (dòng chủ quản thường, dòng ban hành đậm); "ỦY BAN NHÂN DÂN/HĐND" cộng dòng "TỈNH/XÃ…" là một tên, đậm cả hai dòng;
  - kẻ dưới tên cơ quan dài 40% dòng chữ dài nhất;
  - số 13; địa danh 13 nghiêng; V/v 12, canh giữa dưới số, cách 6 pt;
  - tên loại và trích yếu 14 đậm, kẻ dưới trích yếu dài 40%;
  - thân 14, canh đều, lùi đầu dòng 1 cm, cách đoạn 6 pt, cao dòng 1,26;
  - căn cứ nghiêng; "Điều n." đậm; chủ thể ban hành và dòng "QUYẾT ĐỊNH:" đậm, canh giữa;
  - Kính gửi nhiều nơi: các dấu "-" thẳng hàng dưới dấu ":";
  - dòng "… điện:" của công điện canh giữa, không đậm (A3 ghi là chưa xác minh);
  - "Nơi nhận:" 12 nghiêng đậm, danh sách 11, dòng xuống được thụt treo;
  - quyền hạn và chức vụ 14 đậm, họ tên 14 đậm cách 22 mm;
  - khối cuối là lưới 45/55, `break-inside:avoid`.
  - Phần đầu là lưới 38/62, hai hàng, để "Số" và địa danh luôn cùng dòng.
- **G11 · Bộ nhận diện:** 22 luật của A3 §4. Hai việc phải làm trước khi gắn vai trò:
  - gộp dòng ngắt cứng (luật 22);
  - tách chức vụ dính sau dòng "Nơi nhận" (luật 14, 15).

  Mỗi khối giữ khoảng ký tự gốc (`tu`, `den`). "[Họ và tên]" ở chỗ địa danh hoặc họ tên hiện thành **chỗ trống** có viền chấm.
- **G12 · Sửa ngay trên tờ.** Mỗi khối là `contenteditable="plaintext-only"`. Khi rời khối, chữ của khối thay vào đúng khoảng gốc trong chuỗi nguồn, rồi dựng lại.
  - Nguồn sự thật là **chuỗi văn bản**; cây khối chỉ là hình chiếu của nó.
  - Hoàn tác (⌘Z) theo từng lần sửa khối, có ngăn xếp hoàn tác riêng.
  - Nút "Sửa dạng chữ thuần" mở textarea toàn văn cho người quen kiểu cũ.
- **G13 · Dấu trên tờ:**
  - Chỗ có cờ: nền hổ phách nhạt, số cờ ① ở lề trái tờ.
  - Viện dẫn gạch chân theo ba kiểu: **liền mực** = có trong chỉ mục; **đứt xám** = máy không kiểm được; **lượn đỏ** = có cờ.
  - Bấm vào viện dẫn thì hiện thẻ nổi: số, ngày, trích yếu, kèm câu "máy không kiểm có hợp việc này không".
  - Màu không bao giờ là tín hiệu duy nhất.
- **G14 · Lớp nguồn chữ** (bật/tắt, A2 P0-4). Tô ba màu, mỗi màu kèm chú giải:
  - **còn của văn bản cũ**: so từng chữ với văn bản cũ, chỉ ở đường Từ văn bản cũ;
  - **máy viết**;
  - **người đã sửa**: so với bản đầu tiên.

  Bộ đếm: "còn n đoạn của văn bản cũ chưa đụng tới".
- **G15 · Phiên bản:** dải dưới tờ gồm `Bản máy viết · Bản hiện tại · Bản đã chốt (giờ)`. Nút **So sánh** tô chữ thêm (gạch chân xanh mực) và bớt (gạch ngang) so với bản máy viết.

## 4. Cột Soát

- **G16 · Đầu cột, luôn hiện:**
  - "Máy đã kiểm: thể thức (15 luật), viện dẫn, ngày, số liệu, chỗ trống, bộ máy 2025. **Chưa kiểm:** sự việc, nơi nhận, người ký có đúng không."
  - Bộ đếm "n cờ · đã xử lý m".
- **G17 · Cờ chia ba tầng**, mỗi tầng gộp theo nhóm:
  - **Phải sửa** (đỏ): viện dẫn sai, máy tự thêm, chưa xong, hết hiệu lực hoặc có luật mới, bộ máy và thời điểm, lặp, vai;
  - **Cần soát** (hổ phách): bỏ sót ý, ngày cũ, việc cũ, số cũ, phần đầu;
  - **Thể thức** (mực).

  Chỗ trống **không** là một cờ cảnh báo chung, mà là mục "Điền chỗ trống (n)" ở G19 (A2 K4). Bỏ đếm trùng giữa "chưa xong" và "thiếu nơi nhận" (A4 C10).
- **G18 · Thẻ cờ** gồm:
  - số ①;
  - nhãn tầng bằng chữ;
  - đối tượng;
  - một câu lý do bằng lời thường, không có mã thô (A4 C11);
  - gợi ý;
  - các nút: **Tới chỗ đó** (cuộn và nháy chỗ trên tờ), **Thay…** (hộp xem trước `cũ → mới (n chỗ)` với Thay và Bỏ qua), **Đã xử lý**, và link nhỏ **Báo nhầm** (ghi nhật ký nếu bật; nếu tắt thì chỉ ẩn cờ ở phiên này).
  - Thẻ đã xử lý thu lại một dòng, không làm mờ chữ dưới mức tương phản.
- **G19 · Điền chỗ trống:** liệt kê mọi "[…]", "…" và chỗ thiếu số. Mỗi chỗ có ô nhập; điền xong thì thay đúng chỗ đó, hoàn tác được. Áp dụng cả cho "[Họ và tên]" người ký và địa danh.
- **G20 · Viện dẫn và căn cứ:**
  - Hai danh sách: "Có trong chỉ mục" (màu mực, không xanh lá) và "Máy không kiểm được".
  - Văn bản đã bị cờ hết hiệu lực thì không nằm trong danh sách "có trong chỉ mục" (A2 P0-6).
  - Mục "Căn cứ máy đã đưa (n/m có trong bản)" mở sẵn; mỗi dòng có nút "Chép".
- **G21 · Lưu ý chung** (`canh_bao`) hiện ở đầu cột, đặt trước các cờ.

## 5. Xuất và chốt

- **G22 · Nút chính là "Tải .docx"**, kèm dòng "bản cuối, đúng thể thức".
  - Các nút phụ: **In**, **Sao chép**, **Chốt**.
  - Sao chép kèm ghi chú "để lấy chữ; muốn giữ thể thức hãy tải .docx".
  - In dùng `@page` A4, số trang từ trang 2. Có ghi chú "tắt Đầu trang và chân trang trong hộp in".
  - Mọi lối xuất đều chốt phiên, như hiện nay.
  - Phím tắt: ⌘/Ctrl+S tải .docx, ⌘/Ctrl+P in.
- **G23 · .docx dựng từ cây khối** (N2): trang gửi `khoi[]` (vai trò + chữ). Máy chủ `xuat_docx` thêm đường dựng theo khối, đồng thời sửa các chênh lệch A3 §3.1: số trang, đậm hai dòng UBND, đường kẻ theo bề rộng chữ, địa danh 13, bảng hai hàng 38/62, V/v cách 6 pt, căn cứ nghiêng, Kính gửi thẳng hàng, nơi nhận thụt treo, khối ký không tách trang. Đường cũ (chỉ có `van_ban`) giữ nguyên để không vỡ phép thử. Tên tệp tiếng Việt dùng `filename*=UTF-8''` (A4 C1).
- **G24 · Không có lối xuất nào bấm được** khi máy đang viết hoặc chưa có kết quả.

## 6. Trạng thái và lỗi

- **G25 · Lỗi theo khuôn ba dòng:** việc gì; vì sao; làm gì tiếp, gồm nút **Viết lại** và **Bắt đầu từ văn bản cũ**.
  - Chi tiết kỹ thuật thu vào "Chi tiết cho kỹ thuật".
  - Không bao giờ hiện chữ tiếng Anh thô.
  - `role="alert"`.
  - Đầu vào luôn được giữ.
- **G26 · Dừng:** gọi API huỷ mới. Phần chữ đã viết vẫn giữ, gắn nhãn "Chưa xong · máy dừng giữa chừng", có nút Viết lại.
- **G27 · Vòng hỏi việc** có giới hạn 300 giây. Nếu gặp 404 hoặc mất mạng thì báo lỗi theo G25, không treo (A4 C3).
- **G28 · Loại chưa hỗ trợ:**
  - Lý do hiện ngay trong ô chọn loại.
  - Không viết "đã ghi nhật ký" khi nhật ký đang tắt (A4 C5).
  - Câu gợi ý: "loại này hãy dùng Từ văn bản cũ".
- **G29 · Từ văn bản cũ** có try/catch và khoá nút khi đang chạy (A4 C4). Báo "đã dọn n dòng rác bản quét".

## 7. Trích vào sổ và Nhật ký

- **G30 · Trích vào sổ:**
  - Bốn trường, có cảnh báo khi một trường rỗng hoặc ngày sai dạng (A4 C9).
  - Ngày hiện dạng dd/mm/yyyy.
  - Nút **Sao chép dòng sổ** chép 4 trường cách nhau bằng tab, để dán vào phần mềm quản lý văn bản (A2 P1-17).
- **G31 · Nhật ký:**
  - 4 số lớn và bảng gần đây, giữ như cũ.
  - Thêm tách theo đường vào: soạn / cũ / trích.
  - Khi nhật ký tắt thì giữ lời giải thích hiện có.

## 8. Hệ thị giác (theo A1 §3)

- **G32 · Màu:**
  - **Sáng:** nền `#F5F4F0`, mặt thẻ `#FFFFFF`, chữ `#1C1B19`, chữ phụ `#56524C`, chữ nhạt `#716C65`, viền ô nhập `#8C877F`, viền trang trí `#E2DFD8`, nhấn mực `#1F4E79`, đỏ `#B42318`/`#FDECEA`, hổ phách `#8A5300`/`#FFF5DB`, tô chỗ cờ `#FBE3B8`.
  - **Tối:** theo A1 §3.1; tờ A4 vẫn trắng.
  - Mọi cặp chữ đạt từ 4,5:1, viền ô nhập từ 3:1.
- **G33 · Phông:**
  - giao diện: `-apple-system, BlinkMacSystemFont, "Segoe UI", "Helvetica Neue", Arial, sans-serif`, cơ sở 15 px, cao dòng 1,55;
  - nhãn không viết hoa toàn bộ bằng CSS;
  - số dùng `tabular-nums`.
- **G34 · Khoảng cách, bo góc, đổ bóng:**
  - khoảng cách theo bậc 4 px;
  - bo góc: ô nhập 6, thẻ 8, tờ 2;
  - chỉ tờ A4 và thẻ nổi có bóng.
- **G35 · Tiêu điểm và chuyển động:**
  - Vòng tiêu điểm 2 px màu mực, cách 2 px.
  - Chuyển động 120–200 ms; tắt hết khi `prefers-reduced-motion`.
  - Vùng bấm cao từ 36 px.
- **G36 · Biểu tượng:** SVG nội tuyến dạng `<symbol>`, luôn kèm nhãn chữ.
- **G37 · Phím tắt:**
  - ⌘/Ctrl+Enter: soạn hoặc bắt đầu;
  - Esc: dừng, đóng bảng;
  - F8 / Shift+F8: cờ kế, cờ trước;
  - ⌘/Ctrl+S: tải .docx;
  - ⌘/Ctrl+P: in;
  - `?`: bảng phím (không bật khi đang gõ).

## 9. Khả năng tiếp cận và thuật ngữ

- **G38 · Vai trò ARIA:**
  - tab dùng `role=tab` cùng `aria-controls`; đổi tab thì chuyển tiêu điểm;
  - trạng thái dùng `aria-live=polite`, chỉ đọc mốc, không đọc từng chữ;
  - mỗi ô sửa trên tờ có `aria-label` theo vai trò ("Tên cơ quan", "Số, ký hiệu"…);
  - mọi thứ bấm được đều là `button` hoặc `a`.
- **G39 · Thuật ngữ thống nhất:**
  - **cờ** cho mọi thứ máy báo;
  - **Phải sửa / Cần soát / Thể thức**;
  - **chỉ mục** thay cho chữ "đúng";
  - **Chốt** là một hành động.

  Không dùng: prompt, model, giao thức, MLX, phát lại (A2 K7).

## 10. Không làm ở bản này (để sau, có lý do)

- Kéo thả PDF/ảnh vào ô văn bản cũ: cần OCR, P2.
- Thư viện văn bản cũ: P2.
- Ô có cấu trúc Nơi nhận/Người ký **đưa vào mô hình**: làm đổi lời yêu cầu đã đo. Thay vào đó, G19 điền sau khi máy viết.
- Bỏ bắt buộc số ký hiệu: đổi đường đã đo; để thành câu hỏi người thật số 2 của A2.
- Thẻ cho người duyệt: P1, cần người thật.

## 11. Tiêu chí nghiệm thu (chấm bằng ảnh chụp, phép thử tự động và đọc mã)

1. Đủ chức năng cũ: soạn, từ văn bản cũ, trích, chốt, sao chép, .docx, nhật ký. K1, K2 giả lập vẫn chạy (`kiem_k1.py`, `kiem_k2.py --gia`). Răng `thu_rang_k3mp.py` và `thu_rang_docx.py` vẫn đạt.
2. Sửa đủ các lỗi A4 C1–C14.
3. Ở 1440, 1024, 768, 390: không cuộn ngang toàn trang; thao tác chính không bị che (đo bằng Playwright).
4. Tờ A4: 10 văn bản m12 (3 công văn, 3 quyết định, 2 thông báo, 2 công điện) dựng đúng vai trò. Một tác tử độc lập chấm từng thành phần theo bảng A3 §1.2. Cả 10 phải dựng được "Số" và địa danh cùng một dòng.
5. Tương phản: mọi chữ đạt từ 4,5:1 (đo bằng tính toán trên bảng màu thực dùng).
6. Không có chữ "sạch", "không thấy lỗi" hay "đúng" cho viện dẫn ở bất cứ đâu (quét mã).
7. Lỗi mạng, 404, huỷ: có ảnh chụp từng trạng thái, không treo, không có chữ tiếng Anh thô.
8. Hoàn tác: thay cờ, điền chỗ trống, sửa khối, rồi ⌘Z đưa về đúng chuỗi gốc (phép thử tự động).
9. Bản .docx dựng từ cây khối khớp tờ màn hình về vai trò của từng khối. Một tác tử độc lập mở .docx bằng python-docx và kiểm cỡ, đậm, nghiêng.
10. Bản xem thử công khai (artifact) chạy được mà không cần máy chủ, nhờ một lớp API giả có dữ liệu chụp từ chế độ `thu`, và gắn nhãn rõ "bản xem thử".

---

# Bản v2 sau phản biện chéo (P1 người dùng, P2 thiết kế và kỹ thuật, P3 thể thức). Khi có chỗ khác với v1 ở trên thì mục này thắng.

| Mục | Quyết định v2 | Theo |
|---|---|---|
| G1 | Tab: **Sửa từ văn bản cũ · Máy soạn bản nháp · Lấy thông tin vào sổ**. Nhật ký chuyển vào bảng "Lưu gì, ở đâu". Đèn ghi "Chạy trong máy · không gửi ra ngoài". Trên điện thoại dùng nhãn ngắn. | P1 |
| G2 | Băng chạy thử ghi: "không phải máy viết cho việc này · thời gian là giả lập · không dùng để trình ký". | P1 |
| G3, G4 | Ô số **để trống được**. Trang gửi số tạm 9999 cho máy chủ, rồi thay ngay bằng "…" trước khi hiện. Số tạm không bao giờ lên tờ, tệp Word hay nhật ký chốt. Ngày nhập dạng dd/mm/yyyy, mặc định hôm nay. Ô cơ quan nhớ lần trước. Có ô **độ khẩn**, chỉ dùng để trình bày, không đưa vào mô hình. Đường văn bản cũ có nút **Làm trống phần thân, giữ khung** và nói rõ chưa nhận bản quét. | P1, P3 |
| G12 | **Không dùng `contenteditable`.** Bấm đúp một đoạn thì đoạn đó thành ô chữ cùng phông, cùng chỗ. Ô chữ gốc của trình duyệt an toàn với bộ gõ Telex/VNI. Ctrl+↵ là xong, Esc là bỏ. Có thêm nút **Sửa cả bài trong một khung**. Mọi sửa là ghép chuỗi nguồn, có ngăn hoàn tác riêng. | P2 R1, P1 |
| G13 | Trên tờ chỉ đánh dấu chỗ cần chú ý: lượn đỏ là phải sửa, đứt hổ phách là nên xem lại, đứt xám là văn bản dẫn không tra thấy, viền chấm là chỗ trống. Văn bản dẫn tra thấy không gạch. Số cờ vẽ bằng CSS, mỗi tầng một hình. Vạch lề chỉ có ở khối thân. | P1, P2 |
| G14 | Lớp nguồn chữ **tắt mặc định** và chỉ một màu. | P1 |
| G15 | Bỏ So sánh khỏi bản này; giữ **Quay về bản ban đầu**. | P1 |
| G16, G21 | Phạm vi kiểm gộp còn một đoạn. Lưu ý về năm 2026 gộp vào đoạn này, không còn là thẻ cảnh báo thường trực. | P1 |
| G17, G18 | Mặc định chỉ mở **Phải sửa** và **Điền chỗ trống**; các mục khác gập lại, có số đếm. Thẻ có **Thay…** (xem trước chỗ cũ → chỗ mới), **Đã sửa** và link **Không phải lỗi**; link này gộp "báo nhầm" với "bỏ qua" và ghi nhật ký nếu đang bật. Ngày đi ngay sau văn bản dẫn đã tra thấy, hoặc sau tên luật, được hạ từ "Phải sửa" xuống "Nên xem lại". Thêm cờ **nghi là rác bản quét** cho các dòng trong thân. | P1 |
| G20 | Gọi là "Tra thấy / Không tra thấy", kèm câu "tra thấy không có nghĩa là hợp việc". | P1 |
| G22 | Nút chính **Tải về Word (.docx)**. Bỏ nút Chốt: mọi lối xuất đều chốt. Nếu còn chỗ phải sửa thì hiện dải "Còn n chỗ phải sửa · Vẫn tải / Quay lại soát", không chặn. Bỏ chữ "bản cuối". | P1, P3 |
| G23 | Máy chủ kiểm **bất biến chữ**: cây khối phải khớp văn bản nguồn, lệch thì từ chối dựng. Có răng `thu_rang_vb.py`. | P2 |
| G27 | Bỏ giới hạn tổng thời gian; báo lỗi khi máy **đứng yên 120 giây** (lúc chờ lượt thì không tính). | P2 |
| G37 | Esc đóng lớp trên cùng trước, chỉ dừng viết khi không còn gì để đóng. Có nút **Chỗ trước / Chỗ sau**; F8 chỉ là phím phụ. | P2, P1 |
| Huỷ | Dùng `/api/huy`. Máy chủ ném lỗi ở nhịp chữ kế tiếp, ngay trong luồng mô hình, nên không gọi viết tiếp phần cuối. Giao diện có trạng thái **Đang dừng…**. | P2 |
| Thể thức | Phần đầu chia 40/60: cột 38% làm tên cơ quan dài phải tự xuống dòng. Kẻ dưới **tên cơ quan ban hành** (dòng đậm), không theo dòng chủ quản. Tiêu đề Điều và mục La Mã in đậm. Ô 12 (ký hiệu người soạn) cỡ 11, không nối vào nơi nhận. "Lưu: VT, TCCB." không còn bị tách thành chức vụ. Bỏ lớp `[A-ZĐÀ-Ỹ]`, vì nó khớp cả chữ thường có dấu. Căn cứ chỉ in nghiêng ở loại có căn cứ ban hành. | P3 |
| CSP | Giữ CSP hiện có của máy chủ (`'self' 'unsafe-inline'`). Mọi chữ của mô hình đều được thoát ký tự trước khi đưa vào HTML. Băm SHA-256 cho từng khối nội tuyến để sau. | P2 R4 |

**Để sau, có lý do:**
- So sánh hai bản: P1 cho là ít dùng hằng ngày.
- Danh sách "việc hôm nay" đầy đủ: hiện chỉ có ô chọn việc trong phiên và cảnh báo khi đóng trang.
- Tự huỷ việc không ai hỏi: cần đo trên Mac.
- Bộ thử 24 văn bản có nhãn vai trò do văn thư gắn (tiêu chí 4′ của P3): cần người thật.
- Kiểm xem Nghị định 30 đã có bản sửa đổi chưa: tra lại trước khi phát hành (P3 mục 5).
