# A1 — Mẫu giao diện LLM và cách áp vào Bàn soạn thảo VBHC

*Nhà nghiên cứu mẫu giao diện LLM · 10/12/2026 · Nguồn đánh số [n] ở cuối.*

## 0. Hiện trạng `trang.html` (đọc mã)

Đã có, nên giữ: biểu mẫu 5 trường + ý chỉ đạo; bản nháp sửa trực tiếp; chữ hiện dần chỉ tự cuộn khi người dùng đang ở gần đáy; thẻ cờ có "Tới chỗ đó" và "Thay bằng…" (hoàn tác được bằng Cmd+Z); phần đầu văn bản bày hai khối như mẫu; dòng "Không dùng mạng" ở chân thanh bên; Chốt / Sao chép / .docx.

Thiếu hoặc lỗi:
- Không có nút **Dừng** trong 30–90 giây máy viết.
- Không có lịch sử phiên bản hay so sánh bản máy viết với bản đã sửa.
- Trạng thái trống chỉ có một câu chữ, không có ví dụ.
- Không có phím tắt.
- Không có chủ đề tối.
- Lỗi hiện thẳng `String(x)` ra màn hình.
- Phông `Inter` / `Noto Serif` không cài sẵn trên Windows và macOS, nên mỗi máy rơi về một phông khác nhau.
- Độ tương phản trượt WCAG: chữ `#8a8a8a` trên nền trắng chỉ đạt **3,45:1**, dưới mức 4,5:1 [16]. Viền ô nhập `#d9d9d9` trên trắng chỉ đạt **1,41:1**, dưới mức 3:1 cho thành phần giao diện [17].

## 1. Hai mươi hai mẫu cốt lõi

Mức = mức phù hợp với Bàn soạn thảo.

| # | Mẫu | Ai làm · vì sao hiệu quả | Mức | Áp dụng cụ thể |
|---|---|---|---|---|
| 1 | **Bề mặt có cấu trúc thay ô chat** | Canvas, Artifacts, Projects là các phòng thí nghiệm "làm lại" giao diện ngoài chat; ô chọn ngày, thanh trượt diễn đạt ý định rõ hơn văn xuôi [15]. Nút điều khiển trong lời nhắc giúp người dùng *thấy* máy làm được gì [11]. | Cao | Giữ biểu mẫu làm trung tâm. Mỗi trường có ví dụ định dạng ngay dưới nhãn (vd "145/TB-UBND"), kiểm định dạng ngay khi rời ô. |
| 2 | **Vùng soạn yêu cầu (composer)** | Mẫu "Templates" (khuôn có sẵn để điền) và "Suggestions" (gợi ý cách nhắc) [12]; Apple khuyên đưa ví dụ đầu vào định sẵn [7]. | Cao | Ô *Ý chỉ đạo* tự giãn chiều cao, có bộ đếm "1.240/3.000". Thêm hàng "chip" chèn khung: `Cơ quan được giao:` `Hạn:` `Số liệu:`. Nút Soạn ghi rõ phím **Ctrl/⌘+Enter**. |
| 3 | **Trạng thái trống có ví dụ** | "Example gallery" và "Initial CTA" giải bài toán trang trắng [12]; Apple: báo trước giới hạn và cách để có kết quả tốt [7]. | Cao | Khi chưa có bản nháp, khung giấy hiện 3 thẻ: *Thông báo kết luận cuộc họp*, *Công văn đôn đốc*, *Quyết định cử cán bộ*. Bấm vào thì điền sẵn đầu vào mẫu, có nhãn "dữ liệu mẫu". Kèm một dòng giới hạn: "4 loại văn bản; máy không kiểm nội dung sự việc". |
| 4 | **Báo tiến trình cụ thể** | Apple: viết "đang làm gì" thay cho "Processing…", để người dùng thấy chờ có mục đích [7]. | Cao | Thay chuỗi "Đang viết… 23 giây" bằng thanh bước: `Chờ lượt → Máy viết (23 giây / thường 30–90) → Máy kiểm cờ → Xong`. Khi có hàng đợi: "Trước bạn còn 2 việc". |
| 5 | **Nút Dừng và Viết lại** | Nút dừng phải dọn sạch trạng thái, đánh dấu bản "chưa xong" và có nút thử lại để khỏi nhập lại [14]. Apple: cho người dùng bỏ, hoàn nguyên, thử lại [7]. | Cao | Trong lúc máy viết, nút *Soạn nháp* biến thành **Dừng (Esc)**. Phần chữ đã viết vẫn giữ, gắn nhãn "Chưa xong — máy dừng giữa chừng". Có nút *Viết lại* dùng nguyên đầu vào. Cần thêm API hủy việc ở `may_chu.py`. |
| 6 | **Chữ hiện dần ổn định** | Không giật cuộn khi người dùng đã cuộn lên; gom cập nhật theo khung hình; vùng `aria-live`; với `prefers-reduced-motion` thì hiện cả khối một lần [14][18]. | Cao | Giữ ngưỡng "gần đáy" sẵn có. Chuyển từ hỏi lại mỗi 700 ms sang cập nhật mượt hơn nếu máy chủ cho phép. `aria-live` chỉ đọc mốc trạng thái, không đọc từng chữ. Chữ đang viết màu phụ, đổi sang màu chính khi xong. |
| 7 | **Khung tài liệu là trung tâm, sửa trực tiếp** | Canvas mở cửa sổ riêng cạnh hội thoại vì chat bó tay khi cần sửa nhiều vòng [1]. Artifacts mở "trong cửa sổ riêng bên cạnh" [2]. NN/g: người dùng cần sửa trực tiếp, không phải nhắc lại [10]. | Cao | Bản nháp hiện như **tờ giấy**: nền trắng, lề rộng, phông Times New Roman, rộng tối đa 760 px. Ô nhập thu thành một dải tóm tắt sau khi soạn (đã làm bằng `details`). |
| 8 | **Lịch sử phiên bản và so sánh** | Canvas có nút quay lại bản trước [1]. Artifacts lưu bản mới sau mỗi lần sửa và có "Undo" [2]. Notion đặt bản AI cạnh bản gốc để so [4]. | Cao | Dải phiên bản dưới tờ giấy: `Bản máy viết · Sau khi thay cờ (3) · Bản chốt`. Nút **So sánh** tô chữ thêm/bớt so với bản máy viết. Việc này cũng làm rõ "mức sửa" mà Nhật ký đang đo. |
| 9 | **Gợi ý sửa có xem trước, Nhận/Bỏ** | Notion cho so hai bản nháp trước khi thay [4]. Cursor sửa ngay trên vùng chọn [5]. Apple: báo rõ khi lệnh sửa đã có hiệu lực [7]. | Cao | Nút "Thay bằng…" mở hộp nhỏ `cũ → mới (3 chỗ)` với hai nút *Thay* / *Bỏ qua*. Sau khi thay: thẻ cờ mờ đi, kèm dòng "Đã thay 3 chỗ · Hoàn tác". |
| 10 | **Hành động trên đoạn chọn** | Canvas cho bôi đoạn rồi yêu cầu [1]; Gemini cho bôi đoạn để viết gọn hoặc trang trọng hơn [3]; Cursor có Cmd+K [5]. | Trung | Chỉ dùng **hành động tất định, xong ngay**: *Tra viện dẫn này*, *Đánh dấu chỗ trống*, *Viết hoa đúng tên cơ quan*. "Viết lại đoạn này" bằng mô hình 8B mất 30–90 giây và có nguy cơ bịa, nên để sau thí điểm. |
| 11 | **Bằng chứng nội dòng** | Perplexity đặt bằng chứng ngay trong luồng đọc và cho kiểm sâu dần: chip → thẻ nổi → bảng nguồn [6]. | Cao | Gạch chân mọi viện dẫn trong tờ giấy: **liền xanh** = có trong chỉ mục, **đứt xám** = người tự soát, **lượn đỏ** = sai. Bấm vào thì hiện thẻ nổi số, ngày, trích yếu. Bảng "Căn cứ máy đã đưa" đóng vai bảng nguồn. Kỹ thuật: lớp tô nằm sau `textarea`, dùng lại khối gương `#guong`. |
| 12 | **Cờ neo vào văn bản** | "Footprints": cho người dùng lần theo các bước máy làm [13]. PAIR: giải thích gắn với hành động của người dùng [8]. | Cao | Mỗi cờ có số ①②… hiện cả trên lề tờ giấy lẫn trong cột cờ, bấm bên nào cũng nhảy sang bên kia. Phím **F8 / Shift+F8** sang cờ kế / cờ trước (quen tay người dùng Word). Đầu cột cờ có bộ đếm "6 cờ · đã xử lý 2". |
| 13 | **Nhãn tin cậy bằng chữ, không dùng %** | PAIR: % dễ gây hiểu lầm; độ tin cậy cao sai lệch khiến người dùng chấp nhận mù quáng; nên chọn cách hiển thị gắn với việc người dùng phải làm [8]. | Cao | Chỉ ba nhãn hành động: **Sai — phải sửa** / **Cần soát** / **Đã khớp chỉ mục**. Thường trực câu "Máy chỉ kiểm thể thức, viện dẫn, chỗ trống, ngày, số liệu lạ; không kiểm sự việc". Câu này đã có, nên đưa lên đầu cột cờ. |
| 14 | **Công bố nội dung do máy viết** | "Disclosure" và "Caveat" [13]; Apple: nói rõ chỗ nào dùng AI và rằng nội dung AI có thể sai ngày, sai chi tiết [7]. | Cao | Băng mảnh trên tờ giấy: "Bản nháp do máy viết — người soát và ký". Băng đổi thành "Đã chốt lúc 14:32" sau khi chốt. Không dùng biểu tượng lấp lánh hay "trợ lý". |
| 15 | **Thông báo lỗi tử tế** | PAIR: nói cụ thể giới hạn, vì sao không ra kết quả, đưa lối đi khác; giọng khiêm tốn; trả quyền cho người dùng [9]. Apple: nói việc đã xảy ra bằng lời thường kèm bước tiếp theo [7]. | Cao | Khuôn 3 dòng: **Việc gì** ("Máy chưa viết xong") · **Vì sao** ("mô hình dừng sau 120 giây") · **Làm gì tiếp** (nút *Viết lại*, *Bắt đầu từ văn bản cũ*). Đầu vào luôn được giữ. Chi tiết kỹ thuật thu vào mục "Chi tiết cho kỹ thuật". |
| 16 | **Lối thoát không dùng AI** | Apple: nên có đường làm việc không cần AI [7]; PAIR: khi máy hỏng thì giúp người dùng làm tiếp dễ dàng [9]. | Cao | Ô *Từ văn bản cũ* (không dùng mô hình) là lối thoát. Gợi ý nó trong mọi lỗi mô hình và trong trạng thái trống. |
| 17 | **Báo cờ sai (phản hồi một chạm)** | Apple: phản hồi tự nguyện, đặt ở chỗ không cắt ngang việc [7]. PAIR: cho người dùng báo kết quả tồi [9]. | Cao | Mỗi thẻ cờ có link nhỏ "Cờ này sai". Ghi vào Nhật ký khi Nhật ký bật. Đây chính là số đo độ đúng của cờ mà ô *Rà thể thức* đang chờ. |
| 18 | **Quyền riêng tư hiển thị rõ** | Apple: mô hình chạy trong máy giữ dữ liệu tại chỗ; nói rõ lưu gì, dùng gì [7]. "Data ownership" [13]. PAIR: giải thích nguồn dữ liệu [8]. | Cao | Đưa đèn trạng thái lên thanh trên cùng: `● Không mạng · 0 kết nối ra ngoài · Nhật ký tắt`. Bấm vào thì mở bảng "Lưu gì, ở đâu, xoá thế nào". |
| 19 | **Phím tắt** | Cmd+K của Cursor [5]; Canvas có menu phím tắt cho thao tác hay dùng [1]. | Trung | Ctrl/⌘+Enter soạn · Esc dừng · F8/Shift+F8 sang cờ · Ctrl/⌘+Shift+C chốt và chép · Ctrl/⌘+/ mở bảng phím. Phím hiện trong chú thích nút. Mọi việc vẫn làm được bằng chuột. |
| 20 | **Bố cục lưới và nhịp chữ** | Dấu tiếng Việt chồng lên nhau (chữ hoa có dấu, dấu đôi) làm chật khoảng cách dòng và dễ va chữ bên cạnh [21]. | Cao | Mỗi dòng 60–75 ký tự. `line-height` ≥ 1,5 cho chữ giao diện, 1,6 cho tờ giấy, ≥ 1,3 cả với tiêu đề. Không đặt `height` cố định kèm `overflow:hidden` cho dòng chữ, vì sẽ cắt mất dấu. |
| 21 | **Chuyển động tiết chế** | Tôn trọng thiết lập giảm chuyển động [18]; khi đang sinh chữ thì bỏ hiệu ứng [14]. | Cao | Chỉ dùng 120–200 ms, `ease-out`, cho mở thẻ, nhảy tới cờ, đổi trạng thái nút. Không có con trỏ nhấp nháy giả gõ phím. Trong `@media (prefers-reduced-motion)` thì tắt hết, cả `scroll-behavior:smooth`. |
| 22 | **Cho người không rành công nghệ** | NN/g: biểu tượng phải đi kèm nhãn chữ, đặt tên tính năng mô tả đúng việc, nhóm theo chức năng, theo quy ước quen thuộc [11]. | Cao | Mỗi màn chỉ một nút chính đậm. Dùng từ của văn thư ("Chốt", "Trích yếu"), không dùng "prompt / token / model" ngoài chỗ ghi tên mô hình. Chữ cơ sở 15 px, vùng bấm cao ≥ 36 px. Tiến trình hiện dạng bước (mẫu 4). |

## 2. Mẫu KHÔNG nên bê nguyên

- **Chat tự do nhiều lượt.** Mỗi lượt mất 30–90 giây trên mô hình 8B. Chat mở cửa cho câu hỏi ngoài phạm vi, nơi mô hình nhỏ dễ bịa, và phá tính đo đếm được của biểu mẫu. Người dùng sẽ rơi vào vòng "làm dài / làm ngắn" (accordion editing) và "nhặt táo" (lấy lại ý từ các lượt trước) [10]. Chat là thứ "ra mắt nhanh", không phải mô hình giao diện [15].
- **Menu đổi giọng, độ dài, cấp độ đọc** kiểu Canvas/Gemini [1][3]. Văn phong hành chính đã cố định theo Nghị định 30, nên menu này chỉ thêm biến số và thêm cờ.
- **Sinh nhiều phương án để chọn** (Apple gợi ý cho ảnh [7]). Với 30–90 giây mỗi bản thì quá đắt; chỉ cần một nút *Viết lại*.
- **Điểm tin cậy dạng %** [8].
- **Thanh lịch sử hội thoại kiểu ChatGPT.** Đã có *Nhật ký*, chỉ hiện khi người dùng bật.
- **Chữ ma tự gợi ý khi gõ (autocomplete) chạy ngầm.** Tốn máy, gây nhiễu, khó kiểm.
- **Nhân cách hoá** ("Tôi nghĩ…", ảnh đại diện trợ lý, hiệu ứng lấp lánh, nền chuyển màu "AI"). Không hợp cơ quan nhà nước; nhãn công bố (mẫu 14) là đủ.
- **Phông, biểu tượng, thư viện tải từ CDN.** Ứng dụng phải chạy không mạng.

## 3. Hệ thống thị giác

### 3.1 Bảng màu (đã tính tỉ lệ tương phản theo WCAG)

| Vai | Sáng | Tỉ lệ (trên giấy / nền) | Tối | Tỉ lệ (trên mặt `#211F1D`) |
|---|---|---|---|---|
| Nền ứng dụng | `#F5F4F0` | — | `#161514` | — |
| Giấy / mặt thẻ | `#FFFFFF` | — | `#211F1D` | — |
| Chữ chính | `#1C1B19` | 17,2 / 15,6 | `#ECE9E3` | 13,6 |
| Chữ phụ | `#56524C` | 7,8 / 7,1 | `#ABA59C` | 6,7 |
| Chữ nhạt (gợi ý trong ô) | `#716C65` | 5,2 / 4,7 | `#8E887F` | 4,7 |
| Viền ô nhập (cần ≥ 3:1) | `#8C877F` | 3,6 / 3,2 | `#77726A` | 3,4 |
| Viền trang trí (không mang nghĩa) | `#E2DFD8` | (miễn) | `#34312D` | (miễn) |
| Nhấn chính (mực xanh) | `#1F4E79` (chữ trắng 8,7) | 8,7 | `#8DB8E6` (chữ `#161514` 8,8) | 7,9 |
| Cờ sai — đỏ | `#B42318` · nền `#FDECEA` (5,8) | 6,6 | `#F4877B` | 6,7 |
| Cần soát — hổ phách | `#8A5300` · nền `#FFF5DB` (5,8) | 6,3 | `#E9B65C` | 8,9 |
| Đã khớp — xanh lá | `#1E6B47` | 6,5 | `#6CC79C` | 8,1 |
| Tô chỗ cờ trong giấy | nền `#FBE3B8`, chữ chính 13,8 | — | nền `#4A3A1C`, chữ chính | (cần đo lại khi dựng) |

Ngưỡng tham chiếu: chữ thường ≥ 4,5:1 [16]; viền và trạng thái của thành phần giao diện ≥ 3:1 [17]. Màu không bao giờ là tín hiệu duy nhất: cờ luôn có nhãn chữ và kiểu gạch chân khác nhau (liền / đứt / lượn).

Chủ đề tối: theo `prefers-color-scheme` của hệ thống, có nút chuyển. Tờ giấy trong chế độ tối dùng `#262421` với chữ `#E6E2DA` (12,0:1), kèm tuỳ chọn "giấy sáng" cho người cần đối chiếu với bản in. Chế độ tối dùng viền thay đổ bóng.

### 3.2 Phông chữ (chỉ dùng phông cài sẵn)

- **Giao diện:** `-apple-system, BlinkMacSystemFont, "Segoe UI", "Helvetica Neue", Arial, sans-serif`. Segoe UI hỗ trợ tiếng Việt (bảng mã 1258) và có sẵn từ Windows 7 đến 11 [19]. San Francisco của macOS hỗ trợ trên 150 ngôn ngữ chữ Latin [23].
- **Tài liệu (tờ giấy):** `"Times New Roman", Times, serif`. Nghị định 30 quy định phông Times New Roman, bộ mã Unicode TCVN 6909:2001 [22], nên màn hình trùng bản in và .docx. Times New Roman có trong danh sách phông của macOS [20] và có sẵn trên Windows.
- **Bỏ** `Inter` và `Noto Serif` khỏi đầu chuỗi phông. Máy nào có cài thì hiển thị khác máy không cài, mất tính nhất quán.
- Con số trong bộ đếm và Nhật ký dùng `font-variant-numeric: tabular-nums`.
- **Cần làm thật:** gõ thử chuỗi "Ỷ Ẫ Ặ ỗ ữ Đ" trên cả hai hệ điều hành ở cỡ 12–15 px để kiểm dấu không bị cắt hay va chữ [21].

### 3.3 Thang chữ, khoảng cách, bo góc, đổ bóng

- **Thang chữ giao diện (px / cao dòng):**
  - 12/1,5: nhãn phụ
  - 13/1,5: chú thích, thẻ cờ
  - **15/1,55: cơ sở**
  - 17/1,45: tiêu đề cột
  - 20/1,35: tiêu đề ô
  - 24/1,3: số lớn
- **Tờ giấy:** 17 px / 1,6, tương đương cỡ 13 pt khi in. Đầu văn bản 16 px.
- **Khoảng cách:** bậc 4 px — 4 · 8 · 12 · 16 · 24 · 32 · 48. Khe giữa các cột 24. Lề tờ giấy 48 ngang / 40 dọc.
- **Bo góc:**
  - nút, ô nhập: 4 px
  - thẻ cờ, thẻ nổi: 6 px
  - tờ giấy: 2 px
  - chip: 999 px
- **Đổ bóng:**
  - tờ giấy: `0 1px 2px rgb(0 0 0/.06), 0 4px 16px rgb(0 0 0/.05)`
  - thẻ nổi: `0 8px 24px rgb(0 0 0/.12)`
  - không chỗ nào khác dùng bóng
- **Vòng tiêu điểm:** `outline: 2px solid` màu nhấn, `outline-offset: 2px`. Không dùng `outline:none` mà thiếu thứ thay thế (hiện ô nhập chỉ đổi viền 1 px).

### 3.4 Biểu tượng

SVG nội tuyến, gom thành một khối `<svg hidden><symbol id="i-…">` đặt trong trang, gọi bằng `<use href="#i-co"/>`. Quy cách: `viewBox="0 0 24 24"`, nét 1,5, `stroke="currentColor"`, hiển thị 16 hoặc 20 px. Luôn có nhãn chữ đi kèm [11].

Bộ tối thiểu 14 biểu tượng:
- soạn (bút), dừng (ô vuông), viết lại (mũi tên vòng), chốt (dấu tích), sao chép, tải xuống
- cờ, tới (mũi tên), hoàn tác, phiên bản (đồng hồ), so sánh (hai cột)
- không mạng (sóng gạch chéo), sáng/tối (mặt trời/trăng), thông tin (i)

## 4. Bố cục màn hình chính

**Thay đổi chính:** chuyển thanh bên đen 192 px thành **thanh tab trên cùng**, để dành bề ngang cho tờ giấy và cột cờ. Đèn quyền riêng tư nằm ở góc phải thanh này.

**≥ 1280 px — sau khi soạn (ô nhập đã thu thành dải tóm tắt):**

```
┌────────────────────────────────────────────────────────────────────────────────┐
│ Bàn soạn thảo VBHC  [Soạn nháp] Từ văn bản cũ  Trích thông tin  Nhật ký        │
│                                   ● Không mạng · Nhật ký tắt   ☀/☾   ⌘/ phím  │
├────────────────────────────────────────────────────────────────────────────────┤
│ Thông báo · 145/TB-UBND · 09/12/2026 · "Kết luận họp giao ban…"   [Sửa đầu vào]│
│ ① Nhập ── ② Máy viết ✓ ── ③ Soát cờ (đang) ── ④ Chốt                          │
├──────────────────────────────────────────────────────┬─────────────────────────┤
│  ┌──────────── tờ giấy, tối đa 760 px ─────────────┐ │ CỜ CẦN SOÁT  6 · xong 2 │
│  │ Bản nháp do máy viết — người soát và ký         │ │ Máy không kiểm sự việc  │
│  │ UBND TỈNH X          CỘNG HOÀ XÃ HỘI CHỦ NGHĨA… │ │ ┌ ① SAI · Viện dẫn ───┐ │
│  │ VĂN PHÒNG            Độc lập - Tự do - Hạnh phúc│ │ │ NĐ 34/2016 hết h.lực│ │
│  │ Số: 145/TB-UBND      X, ngày 09 tháng 12…       │ │ │ [Tới] [Thay…] Cờ sai│ │
│  │                                                 │ │ └─────────────────────┘ │
│ ①│ Căn cứ Nghị định số 34/2016/NĐ-CP… (lượn đỏ)    │ │ ┌ ② CẦN SOÁT · Trống ─┐ │
│ ②│ …giao Sở … thực hiện trước ngày …               │ │ └─────────────────────┘ │
│  └─────────────────────────────────────────────────┘ │ ▸ Thể thức (2)          │
│  Phiên bản: Máy viết ▸ Đã thay 3 ▸ [So sánh]         │ ▸ Viện dẫn đã khớp (4)  │
│  [■ Chốt bản này] [Chốt và sao chép] [Tải .docx]     │ ▸ Căn cứ máy đã đưa 3/5 │
└──────────────────────────────────────────────────────┴─────────────────────────┘
   cột giấy: phần còn lại (~860 px)                     cột cờ: 360 px, cuộn riêng
```

**Trước khi soạn:** bên trái là biểu mẫu (360 px); bên phải là khung giấy với 3 thẻ ví dụ (mẫu 3). **Trong khi máy viết:** nút *Soạn* thành **[■ Dừng · Esc]**; cột cờ hiện "Máy kiểm sau khi viết xong"; dải bước chạy giây.

**1024 px:**

```
┌──────────────────────────────────────────────────────────────┐
│ VBHC [Soạn] Văn bản cũ  Trích  Nhật ký      ● Không mạng  ☾  │
├──────────────────────────────────────────────────────────────┤
│ Thông báo · 145/TB-UBND · 09/12          [Sửa đầu vào]       │
│ ① Nhập ─ ② Viết ✓ ─ ③ Soát ─ ④ Chốt                          │
├─────────────────────────────────────────┬────────────────────┤
│ ┌───────── tờ giấy (linh hoạt) ───────┐ │ CỜ 6 · xong 2      │
│ │ đầu văn bản 2 khối                  │ │ ① SAI Viện dẫn     │
│ │ ①  thân văn bản…                    │ │   [Tới][Thay…]     │
│ │ ②                                   │ │ ② CẦN SOÁT Trống   │
│ └─────────────────────────────────────┘ │ ▸ Thể thức (2)     │
│ Phiên bản ▸ [So sánh]                   │ ▸ Viện dẫn (4)     │
│ [Chốt] [Chép] [.docx]                   │                    │
└─────────────────────────────────────────┴────────────────────┘
  giấy ≈ 650 px (lề giấy giảm còn 32)       cột cờ 300 px
```

Dưới 900 px, cột cờ chuyển thành ngăn kéo bên phải, mở bằng nút "Cờ (6)". Biểu mẫu trước khi soạn xếp một cột phía trên khung giấy.

## Nguồn

1. OpenAI, Introducing canvas — https://openai.com/index/introducing-canvas/
2. Anthropic, What are artifacts — https://support.claude.com/en/articles/9487310-what-are-artifacts-and-how-do-i-use-them
3. Google, Gemini Canvas — https://blog.google/products/gemini/gemini-collaboration-features/
4. Notion, Design thinking behind Notion AI — https://www.notion.com/blog/the-design-thinking-behind-notion-ai
5. Cursor, Inline edit — https://cursor.com/help/ai-features/inline-edit.md
6. Phân tích trích dẫn của Perplexity — https://ai-design-patterns.pages.dev/teardowns/perplexity/citations
7. Apple HIG, Generative AI (cập nhật 06/2026) — https://developer.apple.com/design/human-interface-guidelines/generative-ai
8. Google PAIR, Explainability + Trust — https://pair.withgoogle.com/chapter/explainability-trust/
9. Google PAIR, Errors + Graceful Failure — https://pair.withgoogle.com/chapter/errors-failing/
10. NN/g, Accordion editing & apple picking — https://www.nngroup.com/articles/accordion-editing-apple-picking/
11. NN/g, Prompt controls in GenAI — https://www.nngroup.com/articles/prompt-controls-genai/
12. Shape of AI, Wayfinders — https://www.shapeof.ai/pattern-types/wayfinders
13. Shape of AI, Trust builders — https://shapeof.ai/pattern-types/trust-builders
14. Smashing Magazine, Designing stable interfaces for streaming content (05/2026) — https://smashingmagazine.com/2026/05/designing-stable-interfaces-streaming-content/
15. UX Collective, The chat box isn't a UI paradigm — https://uxdesign.cc/the-chat-box-isnt-a-ui-paradigm-it-s-what-shipped-96e931d92769
16. W3C, WCAG 1.4.3 Contrast (Minimum) — https://www.w3.org/WAI/WCAG21/Understanding/contrast-minimum
17. W3C, WCAG 1.4.11 Non-text Contrast — https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast
18. MDN, prefers-reduced-motion — https://developer.mozilla.org/en-US/docs/Web/CSS/@media/prefers-reduced-motion
19. Microsoft, Segoe UI font family — https://learn.microsoft.com/en-us/typography/font-list/segoe-ui
20. Apple, Fonts included with macOS Tahoe — https://support.apple.com/122869
21. Vietnamese Typography, Design challenges — https://www.vietnamesetypography.com/design-challenges/
22. LuatVietnam, Thể thức văn bản theo Nghị định 30/2020 — https://luatvietnam.vn/hanh-chinh/cach-trinh-bay-van-ban-chuan-thong-tu-01-570-20126-article.html
23. Apple, Fonts for Apple platforms — https://developer.apple.com/fonts/
