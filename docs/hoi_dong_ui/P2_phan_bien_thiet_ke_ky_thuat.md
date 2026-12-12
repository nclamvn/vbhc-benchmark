# P2 · Phản biện thiết kế và kỹ thuật: Đặc tả UI v1

P2 (thiết kế sản phẩm, kỹ thuật giao diện web), 10/12/2026. Đã đọc: đặc tả, A1–A4, `trang.html`, `may_chu.py`, `loi.py` (`_sinh`), `xuat_docx.py`, ảnh hiện trạng.

**Kết luận.** Hướng đúng. Đặc tả đánh giá thấp ba chỗ: G12 (sửa trên tờ, bộ gõ, hoàn tác), N5 (CSP trong một tệp), G26/G27 (huỷ, giới hạn thời gian). Đề nghị chia bản 2 làm hai đợt:
- **2a:** tờ chỉ đọc, cột Soát, Thay, Điền chỗ trống, sửa tự do bằng textarea. Mọi thao tác đi qua chuỗi nguồn, nên dựng xong ngăn xếp hoàn tác ngay ở đợt này.
- **2b:** sửa trực tiếp từng khối. Chỉ bật khi đã qua ma trận thử bộ gõ (R1).

## 0. Lỗi ở tầng nguyên tắc

- **N5 mâu thuẫn với "một tệp".** `default-src 'self'` thuần chặn mọi `<script>`/`<style>` nội tuyến, nên trang trắng. Máy chủ hiện gửi kèm `'unsafe-inline'`.
  - Sửa: lúc khởi động, máy chủ băm SHA-256 hai khối nội tuyến rồi gửi `script-src 'sha256-…'; style-src 'sha256-…'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'`.
  - Hệ quả: cấm `style="…"` trong HTML và trong chuỗi `innerHTML` (hiện có `style="margin-top:16px"`, CSP sẽ chặn im lặng). Kiểu động đặt qua `el.style.setProperty` hoặc lớp CSS.
  - Phép thử: Playwright đếm sự kiện `securitypolicyviolation`, phải bằng 0.
- **N2 và NFC.** Chuẩn hoá NFC **một lần** lúc chữ vào kho, không chuẩn hoá lúc vẽ, vì độ dài đổi làm lệch mọi `tu/den`. Máy chủ chuẩn hoá NFC cả hai phía trước khi tính `muc_sua`.

## 1. Ý kiến từng mục

Đồng ý, không cần đổi gì: G2, G4, G9 (không đóng gói woff2, vì trái với một tệp), G10, G16, G19–G21, G24 (nút suy ra từ máy trạng thái việc, sửa tận gốc C2), G29, G31, G33, G34 (chốt một giá trị bo góc ô nhập: A1 ghi 4, đặc tả ghi 6), G36, G39 (thêm "Error", "TypeError", "Failed" vào danh sách quét cấm).

| Mục | Sửa |
|---|---|
| G1 | Tab theo APG: mũi tên chuyển tab, Tab đi vào ô; không kéo tiêu điểm vào ô khi đổi tab. Ở 1024 px, đèn rút còn "● Trong máy", chấm màu mực, không xanh lá. |
| G3 | Chỉ có **một phiên mở**: hai tab cùng hiện bàn đó; đổi đường vào thì hỏi "Đóng bản đang làm (chưa chốt)?". |
| G5 | Ghi là "khung tờ ≤880 px, tờ 794 px". Cột Soát dùng `sticky; max-height:calc(100dvh - var(--dau))`, là vùng cuộn lồng duy nhất. `scroll-padding-top` bằng chiều cao thanh trên cộng dải tóm tắt (WCAG 2.4.11). |
| G6 | Thêm trạng thái **Đang dừng…** (pha nạp MLX không ngắt được). Nút giữ nguyên bề rộng. Cách vẽ: xem (d). |
| G7 | Dưới 600 px, `zoom` ≈ 0,45 làm chữ còn ~8 px. Mặc định dùng **chế độ đọc dòng chảy** (cùng cây khối, chữ 16 px), có nút "Xem như trang in". Ngăn kéo Soát không bẫy tiêu điểm. |
| G8 | Xem (b). Đường ngắt trang ghi "ước tính", vẽ ở lề ngoài tờ. |
| G11 | Mỗi khối giữ **bản đồ đoạn**, không chỉ `tu/den` (mục 2). Bộ nhận diện là hàm thuần, thử bằng `page.evaluate` trên 295 văn bản. |
| G12 | Sửa lớn: ghi vào chuỗi theo `input`, không đợi rời khối; không vẽ lại khối đang có tiêu điểm; tự quản hoàn tác. Làm ở đợt 2b. |
| G13 | Tô bằng **CSS Custom Highlight API**, không chèn `<span>` vào vùng đang sửa. Số cờ vẽ bằng CSS, không dùng ký tự ① (hết ở ⑳, mỗi phông vẽ một kiểu). Thẻ nổi dùng thuộc tính `popover`. |
| G14 | "Người đã sửa" lấy từ **theo dõi khoảng** qua từng lần ghép: chính xác, gần như không tốn. Chỉ "còn của văn bản cũ" cần so chữ, một lần lúc nạp. Thêm vạch lề liền/đứt/chấm để màu không là tín hiệu duy nhất (WCAG 1.4.1). |
| G15 | Khi đang So sánh thì tờ chỉ đọc. Cách so: xem (c). |
| G17 | Bảng nhóm → tầng và bước bỏ đếm trùng (C10) gom vào một hàm. |
| G18 | Hộp "Thay…" liệt kê từng chỗ kèm ngữ cảnh ±25 ký tự, mỗi chỗ một ô chọn. "Báo nhầm" cao ≥24 px (WCAG 2.5.8). |
| G22 | Dùng `beforeprint`/`afterprint` (người dùng có thể in từ menu). Ghi rõ: số trang chỉ có khi in bằng Chrome ≥131; .docx thì luôn có. |
| G23 | Xem (e). |
| G25 | Chỉ gắn `role=alert` khi lỗi mới xuất hiện, không gắn lại mỗi lần vẽ. |
| G26 | Xem (f). |
| G27 | Giới hạn tổng 300 giây sẽ báo oan: đứng thứ 4 trong hàng thì đợi ~360 giây. Đổi thành **giới hạn đứng yên**: báo lỗi khi 120 giây liền (trạng thái, số việc trước, độ dài chữ tạm) không đổi. Gặp 404 thì báo ngay. Lỗi mạng thì thử lại 3 lần, cách 1, 2, 4 giây. |
| G28 | `<option>` không chứa được lời giải thích: đặt dòng lý do dưới ô chọn, nối bằng `aria-describedby`. |
| G30 | Bỏ `type=date` ở **mọi** biểu mẫu (hiện theo khu vực hệ điều hành, ra `04/25/2026`). Dùng ô chữ `dd/mm/yyyy` có kiểm dạng, gửi lên máy chủ dạng ISO. |
| G32 | Ở chủ đề tối, màu tô cờ trên tờ vẫn dùng bảng sáng: đặt biến riêng trong phạm vi `.trang`. |
| G35 | Vòng tiêu điểm của khối: `outline-offset:3px`. Đặt `caret-color` màu mực. |
| G37 | Esc: đóng lớp trên cùng trước, hết lớp mới Dừng. Nếu không, đóng một thẻ nổi cũng huỷ luôn 60 giây máy viết. Trên Mac, F8 là phím Phát nhạc: thêm nút "Cờ trước / Cờ kế" có `aria-keyshortcuts`. Mọi phím tắt bỏ qua khi `isComposing` hoặc `keyCode 229`. |
| G38 | ~100 khối, mỗi khối một điểm dừng Tab thì không dùng nổi. Dùng **roving tabindex**: cả tờ một điểm dừng; ↑/↓ ở mép khối thì sang khối kề. Mỗi khối `role=textbox`, `aria-describedby` trỏ tới danh sách cờ của khối (Highlight API vô hình với trình đọc màn hình). |

## 2. Kiến trúc dựng

**Tệp gồm:**
- `<style>`, xếp theo lớp: token → nền → khung → thành phần → `.trang` (đơn vị pt) → `::highlight` → `print`.
- `<svg hidden>` chứa các `<symbol>`.
- Khung HTML tĩnh, có hai vùng thông báo (polite, assertive).
- Một `<script>`, chia mục:

| § | Mô-đun | Việc |
|---|---|---|
| 0 | `tien_ich` | esc, NFC, định dạng số và ngày kiểu Việt |
| 1 | `api` | `AbortController`, giới hạn thời gian, ánh xạ lỗi sang `{viec, vi_sao, tiep, chi_tiet}`, API giả cho bản xem thử |
| 2 | `kho` | trạng thái bất biến, `gui(hanh_dong)`, ngăn xếp hoàn tác |
| 3 | `nhan_dien` | hàm thuần: S → khối `{id, vai, tu, den, doan[]}` |
| 4 | `anh_xa` | ghép chuỗi, ánh xạ vị trí |
| 5 | `so_sanh` | so chữ, chia lát thời gian |
| 6 | `ve_to` | vẽ tờ theo khoá, `zoom` |
| 7 | `sua` | sự kiện sửa và bộ gõ |
| 8 | `to` | Highlight API, số cờ ở lề |
| 9–13 | `soat`, `viec` (máy trạng thái), `xuat`, `phim`, `khoi_dong` | |

Lộ `window.__vbhc` (chỉ đọc) cho Playwright.

**Một nguồn sự thật.**
- Trạng thái: `{S, ban_may, ban_cu?, nguon[], co[{tu,den,trang_thai}], chot?}`.
- Mọi thay đổi chỉ đi qua `ghep(tu, den, chen)`. Mọi khoảng được ánh xạ qua mỗi lần ghép, theo cách `mapPos` của CodeMirror.
- Cờ bị sửa đè lên thì ghi "đã đụng tới", nhưng **không** tự coi là đã xử lý.
- Cây khối là hình chiếu, nhận diện lại lúc rảnh.

**Bản đồ đoạn.** Chữ hiện trong khối khác `S.slice(tu,den)`, do gộp ngắt cứng, bỏ thụt đầu dòng, tách "Nơi nhận: KT. …". Vì vậy mỗi khối giữ `doan[] = {h, n, dai, loai:'giu'|'gop'}`. Khi khối đổi chữ:

```js
let a=0; while(a<cu.length&&a<moi.length&&cu[a]===moi[a])a++;
let b=0; while(b<cu.length-a&&b<moi.length-a&&cu[cu.length-1-b]===moi[moi.length-1-b])b++;
ghep(veNguon(k,a), veNguon(k,cu.length-b), moi.slice(a,moi.length-b));
```

Chỗ ngắt cứng nằm ngoài vùng sửa vẫn còn nguyên, nên `muc_sua` không bị đội lên.

**Hoàn tác.**
- Mỗi bước là một ảnh trạng thái (S ~30 KB, tối đa 200 bước), kèm vị trí con trỏ (khối, vị trí).
- Gõ liên tục trong một khối, nghỉ dưới 1 giây, thì gộp thành một bước. Thay, điền, dán, tách khối: mỗi lần một bước.
- **Chặn hoàn tác gốc** của trình duyệt: ngăn xếp gốc dùng chung cả trang và hỏng khi DOM vẽ lại. Bắt `beforeinput` `historyUndo`/`historyRedo` (cả lệnh từ menu) và ⌘/Ctrl+Z, ⇧⌘Z, Ctrl+Y ở pha bắt.

**Bộ gõ (Telex/VNI).**
1. Hai kiểu gõ khác nhau:
   - macOS dùng composition (chữ có gạch chân);
   - Unikey/EVKey **không** dùng composition, mà gửi chuỗi xoá lùi rồi chèn, đôi khi chọn ngược một ký tự rồi gõ đè.

   Vì vậy: không bao giờ dời con trỏ hay vẽ lại khối đang có tiêu điểm.
2. Bỏ qua `input` có `isComposing`. Safari gửi `compositionend` *trước* `input` cuối, Chrome gửi sau. Do đó ghi chữ ở `requestAnimationFrame` sau `compositionend`, và ở `input` khi không còn đang gõ.
3. Ghi vào kho sau 150 ms ngừng gõ, để chuỗi xoá lùi rồi chèn của Unikey thành một lần ghép.
4. Enter khi đang gõ chỉ chốt chữ đang gõ.
5. `spellcheck=false autocorrect=off`. Gạch đỏ chính tả trùng nghĩa với "lượn đỏ = cờ", và Safari tự sửa từ tiếng Việt.
6. Dán: lấy `text/plain`, chuẩn hoá NFC, đổi `\r\n` thành `\n`, rồi `ghep`. Chặn kéo thả chữ (`insertFromDrop`).
7. Enter tách khối. Backspace ở đầu khối thì gộp với khối trước. Chọn qua nhiều khối thì dùng textarea.
8. Firefox mới có `plaintext-only` từ bản 136: dò hỗ trợ, thiếu thì dùng `true` và chặn `format*`.

**Bất biến DOM.** Khối chỉ có các nút chữ, cùng lắm một `<b>` cho "Điều n.". Cờ, viện dẫn, chỗ trống đều vẽ bằng `::highlight` (chỗ trống: `underline dotted`). API này có ở Chrome 105, Safari 17.2, Firefox 140; trình duyệt cũ hơn thì chỉ hiện số cờ ở lề.

## 3. Rủi ro kỹ thuật theo từng điểm

**(b) `zoom`** đã chuẩn hoá ở Firefox 126 và Chrome 128; Safari vẫn dùng cách cài đặt cũ.
- Toạ độ số cờ phải tính trong hệ của tờ: `(rect.top - toRect.top)/k`.
- Làm tròn `k` tới 0,01 để `ResizeObserver` không tự lặp.
- Ở `k` < 1, chỗ ngắt dòng có thể lệch: thử 10 văn bản, so số dòng ở `k` = 1 và `k` = 0,8.
- Khi in: `zoom:1!important`, xoá highlight trong `beforeprint`.

**(c) So chữ.** Myers cổ điển với hai văn bản khác nhiều (cũ so với mới, ~6.000 chữ) tốn O(D²) bộ nhớ, có thể treo tab. Làm theo thứ tự:
1. bỏ phần đầu và đuôi trùng nhau;
2. so **cấp đoạn** (băm từng đoạn, ~100 phần tử);
3. so chữ (`Int32Array` mã token) chỉ trong các đoạn đã đổi;
4. chia lát 8 ms; quá 150 ms thì dừng ở cấp đoạn.

Không dùng Worker, vì CSP chặn `blob:`.

**(d) Chữ hiện dần.** `tam` không chỉ dài thêm: `chan_lap` có thể cắt, `viet_tiep_cuoi` chèn "./.", bản cuối điền căn cứ.
- Đối chiếu khối theo khoá; khối nằm trước dòng trống cuối thì **đóng băng**; khối đuôi luôn là đoạn thường.
- Vẽ trong `requestAnimationFrame`, bỏ qua khi tab ẩn.
- Khi xong: báo "Máy đã điền n căn cứ sau khi viết".
- Không gắn `aria-live` cho vùng chữ chạy.
- Safari không có `overflow-anchor`: tự giữ vị trí cuộn.
- Tuỳ chọn thêm vào API: `?tu=n` để chỉ lấy phần chữ mới.

**(e) .docx từ cây khối.**
1. **Bất biến chữ:** nối `khoi[].chu`, bỏ khoảng trắng, phải bằng `van_ban` bỏ khoảng trắng. Lệch thì trả 422. Đây là bằng chứng cho N2.
2. Đường kẻ 40%: máy chủ không có số đo phông, nên trang đo bằng `Range` rồi gửi `rong_mm`. Trong Word, vẽ bằng bảng một ô canh giữa, chỉ có viền dưới.
3. Thêm răng `thu_rang_vai_tro.py` so bảng vai trò giữa CSS và `xuat_docx`.
4. Tên tệp: `filename="QD_UBND_1138.docx"` kèm `filename*=UTF-8''…`.
5. Ghi nốt chữ của khối đang sửa trước mọi lối xuất.

**(f) Huỷ việc với MLX ở luồng chính.**

```python
# POST /api/huy {id} → v['huy']=True (gọi lại không sao). Việc còn trong hàng: chay_viec bỏ qua, ghi 'da_huy'.
for r in (g := stream_generate(...)):          # loi._sinh(..., dung=lambda: v.get('huy'))
    if dung and dung(): g.close(); break       # thoát gọn wired_limit và stream
```

- Đã huỷ thì **không** gọi `viet_tiep_cuoi` (tránh sinh thêm 260 token).
- Trả `tam` là chữ thật lúc dừng. `MayGia` cũng kiểm cờ huỷ.
- Pha nạp (2–5 giây) không ngắt được, nên giao diện cần "Đang dừng…".
- Việc bỏ rơi chặn cả hàng: khi trang đóng, gửi `pagehide` → `fetch(..., {keepalive:true})`; máy chủ tự huỷ việc không ai hỏi trong 60 giây.

## 4. Mười hai chi tiết "cao cấp" không phô trương

1. **Bóng giấy:** `0 0 0 1px rgb(0 0 0/.05), 0 1px 2px rgb(0 0 0/.06), 0 12px 32px -12px rgb(0 0 0/.14)`. Chủ đề tối dùng viền 1 px thay bóng.
2. **Chip số cờ ở lề:** 20 px, `tabular-nums`. Mỗi tầng **một hình**: tròn đặc đỏ; vuông viền hổ phách; viền mực. Chip trùng chỗ thì tự dời xuống.
3. **Liên kết hai chiều:** rê lên thẻ thì chỗ trên tờ đậm lên. "Tới chỗ đó" nháy hai nhịp trong 600 ms; khi giảm chuyển động thì chỉ giữ viền 2 giây.
4. **Nút không xô bố cục:** Soạn → Dừng → Đang dừng… dùng chung `min-width`, biểu tượng đổi chéo mờ 120 ms. Mỗi lúc chỉ một nút đặc.
5. **Tiến trình trung thực:** vạch mảnh biểu diễn khoảng "thường 30–90 giây", có dấu chạy theo giây thật. Không dùng %.
6. **Trạng thái trống:** thẻ ví dụ là ảnh thu nhỏ của chính tờ A4 (zoom 0,22), nhãn "dữ liệu mẫu". Ô văn bản cũ là tờ trống có bóng phần đầu mờ, kèm "Dán vào đây · ⌘V".
7. **Bộ đếm cờ:** thanh ba khúc theo tầng. Xử lý hết thì ghi "Đã xử lý hết 7 cờ. Máy chưa kiểm: sự việc, nơi nhận, người ký".
8. **Thẻ đã xử lý thu lại** bằng `grid-template-rows: 1fr → 0fr` trong 160 ms; còn một dòng "② Đã thay 3 chỗ · Hoàn tác"; không dùng `opacity`.
9. **Xem trước khi Thay** kiểu thay thế của trình soạn mã: chữ cũ gạch ngang → chữ mới gạch chân mực, mỗi chỗ một dòng.
10. **Xác nhận tại chỗ, không toast:** dải phiên bản đổi thành "Bản đã chốt · 14:32", sáng một nhịp.
11. **Tờ sạch:** rê lên khối chỉ hiện vạch mảnh ở lề ngoài tờ, không tô nền.
12. **Bóng cuộn cột Soát:** chỉ hiện khi còn nội dung, dò bằng `IntersectionObserver`. Không dùng hiệu ứng lấp lánh, không dùng khung xương nhấp nháy.

## 5. Năm rủi ro lớn nhất

| # | Rủi ro | Cách giảm |
|---|---|---|
| R1 | Sửa trên tờ hỏng với bộ gõ và hoàn tác: mất chữ, nhảy con trỏ, chuỗi lệch. Mất niềm tin ngay lần đầu (K2). | Làm ở đợt 2b. Áp đủ quy tắc mục 2. Ma trận thử tay: Unikey/EVKey (Telex, VNI) × Chrome/Edge Windows; Telex macOS × Safari/Chrome; Firefox. Thử tự động bằng CDP `Input.imeSetComposition`. Nút textarea và cờ `?sua=chu_thuan` luôn có. |
| R2 | Một nguồn sự thật bị trôi (ngắt cứng, NFC, tách nơi nhận): màn hình, bản chốt, .docx mỗi thứ một kiểu. | Bản đồ đoạn; NFC một lần lúc vào kho; bất biến chữ ở máy chủ; răng bảng vai trò. Phép thử khứ hồi trên 295 văn bản: sửa ngẫu nhiên rồi hoàn tác hết, S phải giống hệt. |
| R3 | Hàng đợi và huỷ: pha nạp không ngắt được, việc bỏ rơi chặn hàng, báo lỗi oan sau 300 giây. | Kiểm huỷ ở từng token, `close()` bộ sinh; huỷ kèm keepalive khi trang đóng; tự huỷ sau 60 giây không ai hỏi; giới hạn đứng yên; máy trạng thái quyết định mọi nút. |
| R4 | CSP và một tệp: CSP thuần thì trang trắng; `'unsafe-inline'` cộng chữ mô hình đưa qua `innerHTML` thành lỗ XSS. Tệp 3.000–4.000 dòng dễ thoái lui. | Băm SHA-256 lúc phục vụ; cấm `style=`; thử bằng sự kiện `securitypolicyviolation`. Đổ chữ bằng `textContent`. Hàm thuần có phép thử riêng qua `__vbhc`. |
| R5 | Khác biệt trình duyệt: quirk `zoom` của Safari, số trang chỉ có ở Chrome, chữ 8 px trên điện thoại, thiếu Highlight API. | Chế độ dòng chảy dưới 600 px; toạ độ trong hệ của tờ; ghi rõ ".docx là bản chuẩn"; dò hỗ trợ rồi lùi về số cờ ở lề; chụp ảnh nghiệm thu trên Chromium, WebKit, Firefox. |
