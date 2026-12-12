# H_E: bộ suy nhãn độc lập `doc_lap_v1` (kỹ sư E)

**Script:** `/home/claude/vbhc-benchmark/scripts/bo_nhan/suy_doc_lap.py`, chưa commit. Tệp dài 1244 dòng, sha256 `fd1fb4ec…f476e7a079`, bản v2.2 (vòng 2, xem mục 6).

**Lệnh chạy** (đứng ở `/home/claude/vbhc-benchmark`):

```
python3 scripts/bo_nhan/suy_doc_lap.py <pdf> <thu_muc_ra> <loai> [--in]
```

- `<loai>` nhận `cong_van`, `quyet_dinh`, `thong_bao`, `cong_dien` hoặc `khac`. Script cũng nhận nhãn tiếng Việt như "Công văn" hay "Quyết định (cá biệt)".
- `--in` in từng khối kèm vai, độ tin và các số đo, dùng để soát tay.
- Đầu ra là `<thu_muc_ra>/<docid>.nhan.json` theo đúng `docs/bo_nhan/luoc_do.md`, với `"nguon_nhan": "doc_lap_v1"`. `docid` là tên tệp PDF bỏ đuôi.
- Script chỉ cần `pdfplumber`. Thời gian chạy khoảng 0,25 s cho 3 trang và 2,1 s cho 37 trang. Kết quả tất định: chạy lại cho cùng md5.

**Quy tắc độc lập:** tôi không đọc `ban_soan_thao/vb.js`, `hoi_dong/H_B/` (trừ các PDF trong `tai_ve/`), `scripts/bo_nhan/suy_nhan.py` hay `docs/hoi_dong_ui/H_B_du_lieu.md`. `mau_kiem.json` chỉ được đọc để lấy danh sách docid/sha256 cần tránh. Đối chiếu cả docid, số ký hiệu và sha256 thì không PDF phát triển nào trùng mẫu kiểm.

**Văn bản phát triển:** 18 tệp (15 ban đầu và 3 công điện thêm ở v2). Chi tiết ở mục 5.

---

## 1. Phương pháp: hình học và kiểu chữ trước, chữ sau

1. **Lớp chữ.** Script dùng `pdfplumber`, chạy `dedupe_chars()` để bỏ glyph in đè. Tên phông được chuẩn hoá về mã kiểu R/B/I/BI và cỡ chữ làm tròn 0,1, nhờ vậy từ chỉ bị tách khi kiểu chữ đổi thật, không bị tách khi tiền tố phông nhúng đổi (`AH+`, `BB+`…). Từ được gom thành dòng theo độ chồng lấn dọc.
2. **Số đo toàn văn bản**, ghi ở `so_do_van_ban` trong tệp nhãn:
   - `co_than`: cỡ chữ chiếm nhiều ký tự nhất.
   - `L0`: lề trái thân, tức cụm x0 trái nhất có từ 12% số dòng dài trở lên. Cách này tránh lấy nhầm lề của dòng đầu đoạn thụt vào.
   - `R0`: lề phải, lấy phân vị 90 của x1.
   - `C0`: tâm vùng chữ.
   - `buoc`: trung vị bước dòng.
   - `thut_dau`: mốt của thụt đầu dòng.
   - Trang khác khổ (phụ lục khổ ngang) có lề riêng.
3. **Vùng đầu trang 1, hai cột.**
   - Đường chia cột là khoảng trống lớn nhất nằm giữa 0,25W và 0,65W ở các dòng đầu.
   - Mỗi dòng được cắt thành mảnh tại khoảng trống lớn hơn 6 pt, rồi gán sang cột trái hoặc phải theo tâm mảnh.
   - Vùng đầu kết thúc khi gặp một trong các dấu hiệu sau:
     - một mảnh vắt qua đường chia mà tâm gần `C0`, tức khối canh giữa trang;
     - một mảnh lệch tâm cột quá 45 pt và không nối sát dòng trên;
     - sau khi đã có ô số hoặc dòng ngày, xuất hiện khoảng trống lớn hơn 1,3 lần cỡ chữ.
   - Đường kẻ vẽ (`lines` và `rects` dày dưới 2 pt) và đường kẻ bằng ký tự `___` đều được dùng làm mốc.
4. **Thân bài.**
   - Mỗi dòng được gán kiểu canh lề: `giua`, `deu`, `trai`, `thut`, `phai`.
   - Dòng được xem là canh giữa khi hai lề đối xứng. Nếu lề trái rơi vào dải thụt đầu dòng thì phải đối xứng trong 6 pt, dòng phải đậm, và lề trái không được trùng khít `thut_dau` (lệch hơn 1,5 pt).
   - Dòng được gom thành đoạn theo các dấu hiệu sau:
     - thụt đầu dòng;
     - khoảng cách dòng lớn hơn 1,45 lần `buoc`;
     - dòng trước kết thúc sớm (x1 < R0 − 25);
     - đổi kiểu đậm, nghiêng hoặc cỡ chữ;
     - đổi kiểu canh lề.
   - Có một ngoại lệ: nếu dòng trước chạm lề phải và dòng này về đúng `L0` thì luôn nối đoạn, kể cả khi đổi kiểu chữ giữa đoạn.
   - Đoạn sang trang mới kế thừa vai của khối trước, có cờ `noi_trang`.
5. **Vùng ký và nơi nhận.** Vùng này bắt đầu ở dòng đầu tiên sau thân có một trong hai dấu hiệu:
   - một mảnh đậm nằm ở nửa phải, không canh giữa trang;
   - một mảnh ở lề trái, cỡ chữ nhỏ hơn thân ít nhất 1,5 pt, vừa đậm vừa nghiêng.

   Từ dòng đó tới hết trang, các dòng được tách trái/phải theo khoảng trống lớn hơn 3 lần cỡ chữ.
6. **Sau trang ký** là phụ lục hoặc văn bản kèm. Bảng lấy từ `find_tables()` và phải qua bước lọc: 2 đến 14 cột, và không quá 5% số từ bị ranh cột cắt ngang. Bước lọc này loại được lưới giả do nền chữ tạo ra (gặp ở 591).

7. **Lớp chữ OCR** (bổ sung ở v2).
   - Một trang được coi là OCR khi có một ảnh phủ từ 85% diện tích trang và toàn bộ ký tự chỉ một kiểu phông, không có đậm hay nghiêng. Cả 3 công điện phát triển đều là bản scan PaperStream có lớp chữ ArialMT, cỡ chữ OCR dao động 9–23 pt.
   - Ở chế độ OCR:
     - Vùng đầu gán theo thứ tự và hàng: cột phải lần lượt là quốc hiệu, tiêu ngữ, địa danh-ngày; ô số là dòng cột trái cùng hàng với dòng ngày (lệch ≤ 8 pt); trên nó là cơ quan; dưới nó là V/v.
     - Gom đoạn bỏ điều kiện đổi kiểu và cỡ chữ. Lề trái/phải lấy cục bộ từ các dòng dài lân cận (±120 pt) vì trang scan bị nghiêng.
     - Mảnh rác OCR (dưới 3 chữ cái hoặc chữ cái dưới 50%, thường do con dấu hay chữ ký) được tách thành `khac`/`khong_ro` với cờ `rac_ocr`, để không cắt đoạn.
     - Vùng ký nhận ra nhờ nhãn "Nơi nhận" ở lề trái, tức là dựa vào chữ.
     - Họ tên người ký là dòng cột phải đứng sau khoảng trống lớn nhất.
   - **Trần độ tin là `vua`.** Mọi khối OCR có `do_tin` tối đa `vua`, kèm `dau_hieu.lop_chu_ocr = true`. Tệp nhãn có thêm trường `"lop_chu": "ocr" | "so"`.
8. **Trường `phan`** (bổ sung ở v2, theo quyết định điều phối). Khối có `phan = "chinh"` nếu nằm từ đầu văn bản tới hết vùng ký/nơi nhận, tức tới đáy dòng thấp nhất của vùng ký trên trang ký. Mọi khối sau mốc đó có `phan = "phu_luc"`, gồm phụ lục, bảng kèm theo và số trang của các trang sau. Nếu không tìm thấy vùng ký thì toàn bộ là `chinh`, và tệp có `"co_vung_ky": false`.

## 2. Dấu hiệu cho từng vai

Ở cột "Dấu hiệu phụ (chữ)": nếu ô này là dấu hiệu quyết định thì khối không bao giờ được ghi `chac`.

| Vai | Dấu hiệu chính (hình học, kiểu chữ) | Dấu hiệu phụ (chữ) | `do_tin` |
|---|---|---|---|
| `quoc_hieu` | Dòng đầu cột phải, đậm, tỉ lệ hoa ≥ 0,9 | — | chac |
| `tieu_ngu` | Dòng đậm kế tiếp ở cột phải, tỉ lệ hoa < 0,6 | — | chac |
| `co_quan` | Các dòng in hoa đầu cột trái, đậm hoặc thường, chưa bị kẻ hay khoảng trống cắt; mỗi dòng một khối | — | chac nếu đậm hoặc là dòng đầu, còn lại vua |
| `so_ky_hieu` | Dòng thường đầu tiên ở cột trái nằm dưới kẻ hoặc sau khoảng trống > 0,9 cỡ chữ (`ke_tren`, `khoang_tren_pt`) | "Số" (`khop_chu_so`) | chac nếu cả hai khớp, vua nếu chỉ có hình học |
| `dia_danh_ngay` | Dòng nghiêng, không đậm, ở cột phải dưới tiêu ngữ | — | chac |
| `vv` | Các dòng liền dưới ô số ở cột trái, không đậm, cỡ ≤ thân (gộp một khối) | "V/v" (`khop_chu_vv`), chỉ ghi lại | chac với công văn |
| `do_khan` | Dòng ngắn (≤ 25 ký tự) ở góc trái trên: trên tên cơ quan, dưới ô số, hoặc đứng riêng trước tên loại; ở bản số phải đậm hoặc in hoa | Dạng chữ KHẨN, THƯỢNG KHẨN, HỎA TỐC (bắt buộc) | luôn vua (chưa gặp trong tập phát triển; ở bản scan, dấu khẩn thường là con dấu ảnh, không có trong lớp chữ) |
| `ten_loai` | Khối đầu tiên của thân: canh giữa, đậm, tỉ lệ hoa ≥ 0,85, cỡ ≥ thân | — | chac |
| `trich_yeu` | Các dòng đậm liền sau tên loại, tâm lệch `C0` ≤ 15 pt, tỉ lệ hoa < 0,85; không gộp dòng kẻ `___` | — | chac |
| `chu_the` / `dien` | QĐ (`chu_the`): canh giữa, đậm, in hoa, đứng sau trích yếu, khối kế tiếp nghiêng. CĐ (`dien`): khối ≤ 3 dòng, tâm lệch ≤ 25 pt, tỉ lệ hoa ≥ 0,6, liền sau trích yếu; gộp cả nhãn "Điện:" nếu nhãn xuống dòng riêng | CĐ: "… điện:" (`khop_chu_dien`), chỉ ghi lại | QĐ: chac. CĐ: chac nếu canh giữa và đậm (bản số), vua nếu OCR |
| `can_cu` | Đoạn nghiêng, thụt đầu dòng, nằm giữa `chu_the` và mệnh lệnh | "Căn cứ", "Xét"… (`khop_chu_cc`), chỉ ghi lại | chac khi đã có `chu_the` |
| `menh_lenh` | Canh giữa, đậm, in hoa, đứng sau dãy căn cứ nghiêng | ":" ở cuối | chac |
| `kinh_gui` | Khối trước thân, không đậm, thụt sâu (> 60 pt) hoặc canh giữa | "Kính gửi" (`khop_chu_kg`) | chac |
| `kinh_gui_muc` / `dien_muc` | CV (`kinh_gui_muc`): các dòng thụt sâu liền sau nhãn, x0 thẳng hàng sau dấu ":" (`x_muc_pt`). CĐ (`dien_muc`): các khối liền sau dòng "… điện:", bước dòng ≤ 1,5 lần `buoc`, dừng ở khoảng trống lớn trước đoạn thân đầu tiên (cờ `cong_dien`) | Gạch đầu dòng dùng để tách mục | CV: chac. CĐ: vua (cách tách mục dựa vào gạch đầu dòng) |
| `dieu` | Đoạn có chạy đậm ở đầu (`dam_dau` < 0,6), sau đó là chữ thường | "Điều n" (`khop_chu_dieu`) | chac nếu cả hai khớp. Dòng "Điều n. Tên" đậm trọn dòng chỉ được vua |
| `muc` | Đoạn đậm trọn và in hoa (canh giữa hoặc ở lề); hoặc đậm trọn kèm số La Mã | Số La Mã | chac / vua |
| `doan` | Đoạn thân còn lại, căn đều hoặc thụt lề, cỡ chữ thân | — | chac. Đoạn đậm trọn mà không in hoa (đề mục số Ả Rập) được vua, có cờ `dam_ca_doan` |
| `nn_tieu` | Dòng đầu cột trái vùng ký, đậm và nghiêng, cỡ < thân | "Nơi nhận" | chac; vua nếu cỡ bằng thân |
| `nn` | Các mục cột trái dưới `nn_tieu`, tách bằng thụt treo (`x_muc_pt`) hoặc gạch đầu dòng | — | chac |
| `o12` | Dòng sau mục "Lưu", cỡ chữ nhỏ hơn mục nơi nhận ≥ 1,5 pt (`co_muc_nn_pt`) | Phần chữ viết liền sau "Lưu: …" nằm sau từ cuối kết thúc bằng "." hoặc ")" | chac nếu cỡ nhỏ; vua nếu cùng dòng |
| `ky_chuc_vu` | Cột phải vùng ký, đậm, tỉ lệ hoa ≥ 0,7, đứng trên họ tên; mỗi dòng một khối | — | chac |
| `ky_ho_ten` | Dòng đậm cuối cùng ở cột phải, tỉ lệ hoa < 0,7, sau khoảng trống ký lớn hơn 1,5 lần `buoc` (`khoang_tren_pt`) | — | chac |
| `pl_tieu` | Trang sau vùng ký, khối canh giữa, đậm | "Phụ lục" | luôn khong_ro (theo lược đồ) |
| `khac` | Số trang (chỉ có số, sát mép, `cach_mep_pt`); dòng kẻ ký tự; ô bảng (`bang_hang`, `bang_cot`); khối canh giữa lạ trong thân; dòng không thuộc vai nào ở cột phải vùng ký | — | chac cho số trang và kẻ; khong_ro cho bảng và khối lạ |

`dau_hieu` của mọi khối là số đo thật lấy từ PDF:
- `co_pt`, `dam`, `nghieng` và các tỉ lệ `ti_le_dam`, `ti_le_nghieng`, `ti_le_hoa`;
- `can`, `thut_pt` (tính từ L0), `vung`, `so_dong`;
- `buoc_dong_pt`, `khoang_tren_pt`, `dam_dau`;
- các cờ khớp chữ, được ghi riêng để thấy vai nào có dựa vào chữ.

Ở vùng đầu, `can` mang giá trị `giua_cot` hoặc `lech_cot`, đo so với tâm cột. Ở vùng ký, `can` là `cot_trai` hoặc `cot_phai`.

## 3. Kết quả soát tay

Tôi in khối và vai bằng `--in`, đọc từng khối của 10 văn bản (483 khối), sau đó lướt 5 văn bản còn lại.

| Văn bản | Loại | Số khối | chac / vua / khong_ro | Sai thấy được |
|---|---|---|---|---|
| 2353_qdttg | QĐ TTg | 65 | 65/0/0 | 0 |
| 2367_qdttg | QĐ TTg | 44 | 41/3/0 | 0 |
| 12449_vpcp-kgvx | CV VPCP | 28 | 27/1/0 | 0 |
| 12394_vpcp-pl | CV VPCP | 36 | 35/1/0 | 0 |
| 599_tb-vpcp | TB VPCP | 74 | 73/1/0 | 1 lỗi ranh giới: "Lưu: VT, QHĐP (3)Th", ô 12 "Th" dính liền chữ nên không tách được, nằm trong khối `nn` chac |
| 591_tb-vpcp | TB VPCP | 41 | 41/0/0 | 0 |
| hy-121 | TB UBND | 37 | 35/2/0 | 0 |
| hy-5147 | CV UBND | 39 | 39/0/0 | 0 |
| tn-77711 | QĐ UBND | 56 | 56/0/0 | 0 |
| tn-81382 | QĐ UBND + PL | 63 | 53/0/10 | 1 vai bị gắn khong_ro: "(Có Phụ lục chi tiết kèm theo)" lẽ ra là `doan`, có cờ. 1 lỗi ranh giới trong phụ lục: dòng "(Kèm theo Quyết định…)" 2 dòng bị tách thành 2 khối, cả hai đều khong_ro |
| **Tổng** | | **483** | **465/8/10** | **0 khối `chac` sai vai; 1 lỗi ranh giới im lặng; 1 khối khong_ro; 1 lỗi ranh giới đã có cờ** |

Toàn bộ 15 văn bản có 1265 khối: 687 chac, 19 vua, 559 khong_ro. Trong số khong_ro có 531 khối là phụ lục 35 trang của tn-80768, phần còn lại là bảng của hy-14 và tn-81382.

Kiểm độ phủ: tổng ký tự (bỏ khoảng trắng) trong các khối bằng đúng số ký tự của PDF sau `dedupe_chars()`. Tôi đã kiểm trên 12394, 12449 và hy-5147: không mất chữ nào.

**Các khối vua là chỗ định nghĩa vai còn mơ hồ, tôi không tính là sai:**
- Đề mục đậm đánh số Ả Rập trong thông báo và công văn, ví dụ "1. Các cuộc họp…" (hy-121 ×2, hy-145 ×2, hy-14 ×2, hy-3207 ×5). Theo bảng vai thì `muc` chỉ gồm đề mục in hoa hoặc số La Mã, nên các khối này được gán `doan`, ghi vua, có cờ `dam_ca_doan`. Nếu `suy_ban_hanh_v0.2` gọi chúng là `muc` thì đây sẽ là bất đồng có cờ.
- "Điều 2. Hiệu lực thi hành", đậm trọn dòng (2367 ×2, tn-80768 ×1), được gán `dieu`, ghi vua.
- Ô 12 viết liền cuối dòng "Lưu" được tách thành `o12` vua: "LT", "VĐ", "ĐTQ .", "(Giang)".

**Công điện (v2).** Tôi soát tay toàn bộ khối của 3 công điện phát triển, chọn theo hạt giống 20261212 trong `docs/bo_nhan/phat_trien_them.json`. Đối chiếu theo docid và sha256 thì cả ba đều không thuộc mẫu kiểm. Hai tệp có cùng số ký hiệu 03/CĐ-UBND với tệp mẫu kiểm hy-03_CĐ_UBND-21042025, nhưng là văn bản khác năm và khác tệp.

| Văn bản | Lớp chữ | Số khối | vua / khong_ro | `phan` chính / phụ lục | Sai thấy được |
|---|---|---|---|---|---|
| hy-08_CĐ_UBND-10092024 | OCR | 56 | 53/3 | 54/2 | 0 |
| hy-03_CĐ_UBND-13062023 | OCR | 59 | 57/2 | 59/0 | 0 |
| hy-03_CĐ_UBND-21062024 | OCR | 52 | 50/2 | 52/0 | 1 lỗi ranh giới: ô 12 "Tìạh" ở dòng dưới "Lưu" bị gộp vào mục `nn`, vì ở chế độ OCR không dùng được cỡ chữ để tách |
| **Tổng** | | **167** | **160/7** | | **0 sai vai; 1 lỗi ranh giới (khối vua)** |

Cả ba tệp đều nhận đúng các vai sau:
- `ten_loai` "CÔNG ĐIỆN" và trích yếu 2 dòng;
- `dien` "CHỦ TỊCH ỦY BAN NHÂN DÂN TỈNH điện:" (ở hy-03-2023 gộp cả dòng "Điên: _ _ , _ ," đứng riêng);
- nơi nhận: lần lượt 6, 6 và 3 mục `dien_muc`; có một mục 3 dòng được gộp đúng;
- đoạn thân đầu tiên tách đúng tại khoảng trống lớn;
- vùng ký và nơi nhận;
- đoạn nối trang.

Chữ OCR có lỗi nhận dạng ("NRẰÌị", "ừận", "Lmi:"). Tôi không tính đó là lỗi gán vai. Không công điện nào có dấu độ khẩn trong lớp chữ.

Sau khi sửa cho công điện, tôi chạy lại 15 văn bản cũ: kết quả (vai, độ tin, chữ, trang) trùng khít bản trước trên cả 15 tệp. Thay đổi duy nhất là thêm các trường `phan`, `lop_chu` và `co_vung_ky`.

**Cảnh báo: mọi kết quả ở đây là trong mẫu.** Các quy tắc được chỉnh ngay trên 15 văn bản này, nên "0 sai" không phải ước lượng độ đúng trên mẫu kiểm. Những lỗi đã tìm ra và sửa trong lúc soát:
- dòng kẻ `___` bị gộp vào trích yếu (2353, 2367);
- không nhận ra ô số khi ký hiệu viết hoa (591, 599, hy-*);
- dòng V/v dài vượt đường chia cột bị rơi khỏi vùng đầu (12394, hy-5147);
- dòng `___` in nghiêng bị coi là dòng ngày (599);
- lưới bảng giả do nền chữ (591);
- số trang ở mép dưới bị nhận thành `o12` (hy-121, hy-14);
- trích yếu dài gần hết bề ngang không được coi là canh giữa (tn-77711, tn-81382);
- đoạn đổi sang nghiêng giữa chừng bị cắt đôi (tn-77711).

## 4. Giới hạn

1. **Công điện.**
   - **Mới kiểm trên bản scan.** 3 công điện phát triển đều là bản scan có lớp chữ OCR, nên mọi khối của chúng chỉ ở mức `vua` và không vào mẫu số của cổng (mẫu số chỉ gồm các khối `chac`). Nếu các công điện UBND trong mẫu kiểm cũng là bản scan, loại Công điện ở cổng sẽ chỉ được chấm trên các công điện TTg.
   - **Bản số chưa được kiểm.** Quy tắc cho công điện TTg dạng PDF số được viết chung, chưa thử trên công điện số nào.
   - **Khối không khớp quy tắc.** Khối nào trước thân mà không khớp quy tắc công điện vẫn ghi `khac`/`khong_ro`, cờ `cong_dien_chua_kiem`.
   - **Vai riêng cho công điện (v2.1).** Theo lược đồ bổ sung của điều phối, dòng "… điện:" nay là `dien` (ô 9a) và mỗi mục "- …" dưới nó là `dien_muc` (ô 9a), thay cho `chu_the`/`kinh_gui_muc` ở v2.
2. **Phụ lục.** Theo quyết định của điều phối, cổng chỉ chấm các khối có `phan = "chinh"`. Ví dụ tn-80768 có 39 khối chính và 566 khối phụ lục. Trường `phan` phụ thuộc vào việc nhận ra vùng ký; văn bản không có vùng ký sẽ có toàn bộ khối là `chinh`.
3. **Chưa gặp `do_khan`.** Kể cả 3 công điện, không văn bản phát triển nào có chữ độ khẩn trong lớp chữ, nên quy tắc cho vai này chưa được thử. Ở bản scan, dấu HỎA TỐC/KHẨN thường là con dấu ảnh, OCR có thể không đọc ra được.
4. **Bold giả và PDF scan.**
   - Script giả định độ đậm và nghiêng nằm trong tên phông. PDF làm đậm bằng nét viền (render mode) hoặc in đè sẽ mất dấu hiệu này, vì `dedupe_chars` bỏ bản in đè.
   - PDF scan không có lớp chữ: script dừng và báo "PDF không có lớp chữ".
5. **Một số ô 12 không tách được.** Khi ô 12 dính liền trong cùng một từ (ví dụ "(3)Th"), script không tách, vì tách trong một từ thì không còn bbox đo thật cho phần tách ra.
6. **Độ tin còn hào phóng.** Một văn bản bố cục chuẩn cho gần như 100% `chac`. Ngoài mẫu, khi gặp bố cục lạ (cơ quan ba dòng, chữ ký số chèn chữ, nơi nhận tràn sang trang), các quy tắc theo vị trí có thể sai mà vẫn ghi `chac`. Đây là rủi ro chính cho cổng "kiểu layout: không khối nào sai vai mà không có cờ".
7. **Vùng ký chỉ nằm gọn trên một trang.** Nơi nhận hoặc chữ ký tràn sang trang sau sẽ bị xem là phụ lục.
8. **Bảng trong thân chính** (không phải phụ lục) được tách thành từng dòng, mỗi dòng một khối `khac`/`khong_ro`, không theo từng ô.

## 5. Tệp và dữ liệu thử

- **Đầu ra 18 văn bản phát triển:** nhãn ở `/tmp/e_dev/out/*.nhan.json`, bản in soát tay ở `/tmp/e_dev/*.txt`, script chạy cả lô ở `/tmp/e_dev/run.sh`.
- **Văn bản phát triển đã dùng:**
  - 6 PDF trong `H_B/tai_ve`: 12394_vpcp-pl, 12449_vpcp-kgvx, 2353_qdttg, 2367_qdttg, 591_tb-vpcp, 599_tb-vpcp. Thư mục `H_B/tai_ve` thực có 10 PDF; 4 tệp không mở là 2385_qdttg, 597_tb-vpcp, 601_tb-vpcp, 615_tb-vpcp.
  - 9 PDF trong `pick.json`: hy-121, hy-14, hy-145, hy-5147, hy-4869, hy-3207, tn-77711, tn-80768, tn-81382.
  - Thêm 3 công điện (v2) từ `docs/bo_nhan/phat_trien_them.json`: hy-08_CĐ_UBND-10092024, hy-03_CĐ_UBND-13062023, hy-03_CĐ_UBND-21062024. Tổng cộng 18 văn bản phát triển.
- `/tmp/e_dev/run.sh` chạy cả 18 văn bản. `/tmp/e_dev/base/` giữ nhãn v1 để đối chiếu hồi quy.


## 6. Vòng 2 (v2.2)

**Bối cảnh.** Cổng vòng 1 ra KHÔNG KẾT LUẬN. Tập phát triển được mở rộng thành 42 văn bản: 18 văn bản cũ cộng 24 văn bản `vai_tro = "cong"` của mẫu vòng 1, đọc thẳng từ `raw_pdf`. Tôi không đọc nhãn của bộ suy kia (`/tmp/bo_nhan_vong1_day_du/nhan/`), các tệp `doi_chieu_*` hay `dau_vao/`. Cũng như trước, tôi không đọc `vb.js`, `suy_nhan.py`, `H_B/` (ngoài PDF) hay `H_D*`.

### 6.1 Chặn mẫu kiểm vòng 2
Hàm `kiem_cam_mo()` chạy trước khi pdfplumber mở tệp:
- Nếu docid (tên tệp) thuộc `docs/bo_nhan/mau_kiem_v2.json`, hoặc sha256 byte của tệp trùng một sha256 trong đó, thì script dừng với thông báo `TỪ CHỐI`.
- Chỉ cho chạy khi `VBHC_CHAY_CONG=2` **và** mọi đường dẫn trong `docs/bo_nhan/dong_bang_v2.json` → trường `"sha256"` (đường dẫn tương đối tính từ gốc repo) có sha256 khớp tệp thật.
- Thiếu `dong_bang_v2.json`, hoặc tệp không có trường `sha256`, cũng bị từ chối.

Đã thử bằng một bản sao PDF phát triển đặt trùng tên docid 219116 của mẫu v2: không đặt biến thì bị từ chối; `VBHC_CHAY_CONG=2` mà chưa có tệp đóng băng thì cũng bị từ chối. PDF phát triển thường vẫn chạy bình thường. Nhánh "sha256 khớp" chưa thử được, vì `dong_bang_v2.json` chưa tồn tại.

### 6.2 Lỗi tìm thấy khi soát tay 24 văn bản vòng 1 và cách sửa
Nhãn `nhan2` của vòng 1 trùng khít khi chạy lại bằng v2.1, nên đó đúng là đầu ra của bộ suy này.

| Lỗi | Văn bản | Sửa |
|---|---|---|
| Bảng dàn trang (ô đầu trang 1, khối ký + nơi nhận đặt trong bảng) bị coi là bảng dữ liệu: ô số, `nn_tieu`, 16 mục `nn`, chức vụ và họ tên người ký thành `khac`/`khong_ro` | 219026 | Loại bảng nằm ở 30% trên của trang 1 và bảng có ô chứa "Nơi nhận" |
| Lưới giả do nền tô từng dòng chữ (mỗi hàng chỉ một ô có chữ) cắt đoạn thân thành từng dòng `khac` | 219856, 219206, tn-87218 | Bảng chỉ được nhận khi ít nhất 50% số hàng có từ 2 ô có chữ |
| Bảng dữ liệu thật bị loại vì 6,7% số từ chạm ranh cột (ô lồng nhau), nên vùng ký bắt đầu nhầm trong bảng | tn-77699 | Nâng ngưỡng từ bị cắt lên 15%. Mảnh phải mở đầu vùng ký phải có tỉ lệ hoa ≥ 0,6 |
| Ô "Số:" nằm dưới hàng ngày vì tên cơ quan dài 4 dòng, nên bị đẩy ra khỏi vùng đầu | 219026 | Nhận dòng thường đầu tiên ở cột trái, đúng tâm cột, nằm dưới hàng ngày, khi cột trái chưa có dòng nào cùng hàng ngày |
| Ô số in đậm cùng hàng với dòng ngày bị gắn `khac` | 219206 | Dòng cột trái cùng hàng dòng ngày (±6 pt) là ô số |
| Họ tên người ký bị hạ xuống `vua` vì văn bản ký số không chừa khoảng trống chữ ký | 219026 | Dòng đậm, chữ thường, cuối cột phải là `ky_ho_ten` `chac`; khoảng trên chỉ ghi lại |
| Thẩm quyền ban hành hai dòng (dòng đầu gần kín bề ngang) bị tách thành `doan` và `muc` | 219026 | Gộp các dòng đậm, in hoa, có tâm trùng tâm vùng chữ, rồi gán `chu_the` |
| Lề phải đo sai vì lẫn trang phụ lục khổ ngang, khiến căn cứ bị cắt từng dòng, tên loại và trích yếu không canh giữa | tn-87218 | Chỉ đo lề trên các trang cùng khổ với trang 1 |
| Quyết định mang nhãn loại "Công văn" nên không ra tên loại, điều hay căn cứ | tn-83272 | Tên loại được nhận ở mọi loại văn bản. Chữ tên loại ("QUYẾT ĐỊNH", "THÔNG BÁO", "CÔNG ĐIỆN") đổi khung suy phần thân, ghi lại ở trường `loai_suy_tu_ten_loai` |
| "PHIẾU CHUYỂN" thành `muc`, "Kính gửi" thành `doan` | hy-1194 | Như dòng trên; cho phép `kinh_gui` ngay sau tên loại |
| Trích yếu lệch tâm 18 pt bị bỏ sót | 220030 | Nới dung sai tâm trích yếu lên 22 pt |
| Mục công điện chỉ ghi `vua` | 219206, 219340, 220271 | Đầu mục là dòng có x0 trùng dòng đầu tiên; ghi `chac` khi cách tách theo hàng khớp cách tách theo gạch đầu dòng (bản số) |
| Chú thích chân trang thành `doan` hoặc `o12` | 218955, 220205 | Dòng nhỏ hơn cỡ thân ≥ 2,5 pt, ở 1/4 dưới trang, mở đầu bằng số tham chiếu, được gán `khac` có cờ `chu_thich_chan_trang` |
| Căn cứ của quyết định không có `chu_the` chỉ ghi `vua` | tn-83272 | Ghi `chac` khi vị trí và kiểu chữ được chữ đầu đoạn ("Căn cứ", "Xét", "Theo đề nghị") xác nhận |
| Định dạng rõ mà vẫn chỉ ghi `vua` | thông báo, công văn | Đoạn đậm trọn (không in hoa, không số La Mã) và đoạn có chạy đậm đầu đoạn ngoài quyết định đều là `doan` `chac`. Ô 12 viết liền dòng "Lưu" mà nhỏ hơn mục nơi nhận ≥ 1,5 pt cũng được `chac` |

### 6.3 Số khối sai thấy được, trước và sau (phần chính)

| Tập | Trước (v2.1) | Sau (v2.2) |
|---|---|---|
| 24 văn bản vòng 1 | 39 khối sai vai: 13 nơi nhận thành `khac`, 10 căn cứ thành `doan`, 2 ô số thành `khac`, 3 tên loại thành `muc`/`doan`, 3 trích yếu bị sót, 2 chủ thể, 1 mệnh lệnh, 1 kính gửi… Khoảng 74 khối sai ranh giới, chủ yếu do bảng giả và đoạn căn cứ bị cắt theo từng dòng ở tn-87218 | 0 khối `chac` sai vai thấy được. 3 khối có cờ: "(có Phụ lục … kèm theo)" ở tn-87218 và tn-75274 là `khac`/`khong_ro`, lẽ ra là `doan`; câu "Ủy ban nhân dân tỉnh … ban hành Quyết định" ở tn-83272 là `can_cu` `vua`, vai còn mơ hồ |
| 3 công điện tỉnh vòng 1 (bản scan) | Toàn bộ `vua`/`khong_ro` | Không đổi. Bộ suy nhận đúng vai `dien` và `dien_muc`; ô 12 "Tìạh" vẫn bị dính vào mục nơi nhận |
| 18 văn bản phát triển cũ (hồi quy) | — | 0 khối phần chính đổi vai. 13 khối lên từ `vua` thành `chac`: 11 đề mục đậm đánh số Ả Rập (`doan`) và 2 ô 12 cỡ nhỏ viết liền dòng "Lưu". Ở tn-80768, một số khối bảng trong phụ lục đổi từ `khac` sang `doan` nhưng vẫn `khong_ro` và nằm ở `phu_luc` |

Độ tin phần chính trên 24 văn bản: các bản số đều chủ yếu `chac`; ví dụ 219026 đi từ 16 chac / 18 khong_ro / 7 vua lên 42 chac. Ba công điện scan vẫn chỉ có `vua`, theo trần độ tin cho lớp chữ OCR.

**Cảnh báo:** các con số này vẫn là trong mẫu. 24 văn bản vòng 1 nay đã thành tập phát triển, quy tắc được sửa trực tiếp trên chúng.

### 6.4 Lệnh
```
/tmp/e_dev/run.sh          # 18 văn bản cũ → /tmp/e_dev/out
/tmp/e_dev/v2/run24.sh     # 24 văn bản vòng 1 → /tmp/e_dev/v2/out (bản in soát tay ở /tmp/e_dev/v2/<docid>.txt)
```
Ảnh chụp đầu ra v2.2 của cả 42 văn bản: `/tmp/e_dev/v2/base_v22/`.
