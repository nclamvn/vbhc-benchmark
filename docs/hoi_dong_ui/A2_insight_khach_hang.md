# A2 · Insight khách hàng cho giao diện Bàn soạn thảo VBHC

Thành viên hội đồng: Nhà nghiên cứu insight khách hàng. Ngày 10/12/2026.

**Lưu ý trung thực.** Dự án **chưa có người dùng thật**. Mọi câu nói, lựa chọn, thời gian của "người dùng" dưới đây đều lấy từ K3 mô phỏng: năm tác tử AI đóng vai (QĐ-27, `docs/k3_mo_phong.md`). Báo cáo dùng bốn nhãn:

- **[Đo]**: số đo tất định trên bộ đề hoặc đọc từ mã (không có người).
- **[MP]**: mô phỏng (AI), gồm lựa chọn, lời kể, thời gian tự ước của vai.
- **[SL]**: suy luận của người viết từ hai loại trên.
- **[GT]**: giả thuyết, phải kiểm với người thật ở K3.

Nguồn ngoài có ghi **[Web]**.

---

## 1. Chân dung người dùng

Năm vai mô phỏng gồm: N1, N2, N3 ở Văn phòng Chính phủ; N4 ở Sở NN&MT; N5 là người mới ở VP UBND tỉnh. **Không vai nào là văn thư xã hay lãnh đạo phòng**, nên chân dung A và C dưới đây hoàn toàn là [GT].

### A. Văn thư kiêm chuyên viên UBND xã/phường (sau sắp xếp 01/7/2025) [GT]

- **Máy móc:** máy bàn Windows dùng chung, Word [GT]; phần mềm quản lý văn bản điều hành của tỉnh: xã/phường dùng chung một hệ thống liên thông để nhận, xử lý, ký số, phát hành [Web: [Báo Mới](https://baomoi.com/song-cong-t40333706.epi)]. Ví dụ VNPT iOffice, chỉ đọc tiêu đề nguồn [Web: [tham luận VNPT, An Giang](https://dti.angiang.gov.vn/sites/default/files/2025-02/TLHN/TL/Tham%20luan-trien%20khai%20he%20thong%20QLVB-iOffice%205.0-VNPT.pdf); [Viettimes](https://viettimes.vn/nguoi-vnpt-trang-dem-chay-dua-voi-thoi-gian-trien-khai-chinh-quyen-dia-phuong-2-cap-post187113.html)].
- **Áp lực:** khối lượng lớn, nhiều loại văn bản (kế hoạch, báo cáo, tờ trình). Văn bản đi phải phát hành trong ngày ký [Web: NĐ 30, Điều 18, [TVPL](https://thuvienphapluat.vn/van-ban/bo-may-hanh-chinh/Nghi-dinh-30-2020-ND-CP-cong-tac-van-thu-436532.aspx)].
- **Nỗi sợ:** tên cơ quan, địa danh cũ (huyện, sở cũ), sai thể thức bị trả bản.
- **Cần thấy:** văn bản cũ của chính xã mình làm khung; cờ "Bộ máy 2025"; tệp Word không phải sửa.

### B. Chuyên viên tổng hợp ở sở hoặc VP UBND (gộp N1, N2, N4) [MP]

- **Máy:** vai được mô tả dùng Windows và Word [MP]; bản 1 chỉ chạy trên Mac [Đo, kiến trúc §6].
- **Thói quen:** "không bao giờ soạn từ đầu, mở công văn cũ cùng loại rồi sửa"; 25–70 phút một văn bản [MP].
- **Nỗi sợ:**
  - viện dẫn bịa ("chỉ một lần bịa như 'Kiểm toán nhà nước' là tôi bỏ", N1);
  - căn cứ hết hiệu lực, cơ quan đã đổi tên ("lý do duy nhất để mở công cụ", N4);
  - phải sửa lại thể thức trong Word (N2) [MP].
- **Cần thấy:** phần nào máy đã thay, phần nào còn của việc cũ; căn cứ kèm hiệu lực; ô ý chỉ đạo, nơi nhận, người ký [MP].

### C. Lãnh đạo phòng/Vụ duyệt bản [GT, chưa mô phỏng]

- **Trách nhiệm:** người có thẩm quyền ký phải duyệt bản thảo. Người đứng đầu đơn vị soạn chịu trách nhiệm về nội dung. Người kiểm thể thức chịu trách nhiệm phần mình [Web: NĐ 30, Điều 11–12, TVPL].
- **Bối cảnh:** không mở công cụ; nhận bản qua hệ thống hoặc giấy, có thể duyệt trên điện thoại giữa các cuộc họp; áp lực ký trong ngày.
- **Cần thấy:** chỗ nào là chữ máy, chỗ nào người đã soát, còn cờ nào chưa xử lý.
- **Nỗi sợ:** ký vào số liệu do máy bịa. N3 nói: "công điện của Thủ tướng mà ra số bịa thì không gỡ được" [MP].

### D. Người mới vào nghề, kiêm văn thư (N5) [MP]

- **Đặc điểm:** rành công nghệ, quen ChatGPT, dễ tin máy; từng bị trả bản vì sai thể thức, tên cơ quan. Bỏ qua dòng chữ nhỏ, nhìn dấu xanh là "suýt tin", tự giữ một khối ký sai [MP].
- **Áp lực/nỗi sợ:** bị cấp trên trả bản nhiều lần [MP].
- **Cần thấy:** lời cảnh báo bằng chữ thường, có nút đưa tới đúng chỗ, có mẫu thể thức đúng để học theo.

---

## 2. Việc cần làm (JTBD) và hành trình một văn bản

**Việc chính:** "Khi được giao một việc qua bút phê, tôi muốn ra một bản đúng thể thức, đúng căn cứ, đúng bộ máy hiện hành để trình ký một lần là qua, mà không phải chịu trách nhiệm về thứ tôi không viết."

| # | Bước | Hiện nay (nguồn) | Sản phẩm chen vào | Chỗ rò thời gian |
|---|---|---|---|---|
| 1 | Nhận bút phê, ý chỉ đạo | Bút phê trên hệ thống, ghi chép họp [MP] | Ô ý chỉ đạo (thử nghiệm) | Chưa có cách đưa nơi nhận, người ký, hạn vào máy [MP: N2, N3, N5] |
| 2 | Tìm văn bản cũ cùng loại | Thư mục của Vụ/phòng, phần lớn là **bản quét** [MP: N1, N3, N4] | Ô Từ văn bản cũ (phải dán chữ) | Phải tự tìm rồi chép sang trình duyệt; chưa nhận PDF [Đo] |
| 3 | Soạn | Sửa văn bản cũ trong Word | Thay số, ngày, trích yếu; cờ việc cũ | **Thân bài**: 30/30 phiên ghi "sửa nhiều nhất" là thân bài, căn cứ, nơi nhận [MP]. Thay phần đầu gần như không đổi công ròng (0,714 → 0,712) [Đo] |
| 4 | Soát | Đọc lại, tra căn cứ | Bảng cờ | Vai thử cả hai ô ở 17/30 việc; N3 ghi mất thêm gần 10 phút một việc [MP]; cờ nhiễu (77 mục vô ích so với 36 có ích, trước sửa) [MP] |
| 5 | Trình | Lên hệ thống hoặc in | Không có | Bản trình mất dấu "chữ nào máy viết" [SL] |
| 6 | Chỉnh theo ý lãnh đạo | Sửa trong Word | Không có | Mọi lần chỉnh sau lúc chốt nằm ngoài sổ [SL] |
| 7 | Phát hành | Văn thư **cấp số sau khi ký** (giấy). Bản điện tử do hệ thống cấp [Web: NĐ 30, Điều 15] | Không có | **Form bắt nhập số ký hiệu dạng "145/TB-UBND" ngay từ đầu** (`loi.py` từ chối nếu thiếu) [Đo]. Người soạn thường chưa có số [SL→GT] |
| 8 | Vào sổ | Đăng ký bằng sổ hoặc hệ thống, in ra đóng sổ [Web: NĐ 30, Điều 16] | Ô Trích thông tin (4 trường) | Gõ lại vào phần mềm quản lý văn bản, chưa có đường xuất [SL] |

**Kết luận về chỗ rò.**

1. Sản phẩm đang tối ưu đúng phần rẻ nhất (phần đầu, thể thức). Thời gian thật nằm ở thân bài và căn cứ [Đo + MP].
2. Hai đầu chuỗi (bước 1–2 và 7–8) chưa nối. Người dùng phải gõ lại ở cả hai đầu [SL].

---

## 3. Khoảnh khắc quyết định và insight sâu

**I1 · Người dùng bắt đầu từ văn bản cũ, không từ trang trắng.** Vai chọn văn bản cũ 26/30 lần; 4/5 vai không dùng tiếp Soạn nháp [MP]. Số đo tất định cùng chiều: trên 153 đề, văn bản cũ có công ròng 0,676 so với mô hình 0,763, mô hình hơn ở 38/150 đề [Đo, QĐ-24]. Ở M15 không cách nào có mô hình thắng văn bản cũ (0,742 so với 0,758–0,786; trần 0,706); riêng quyết định cá biệt là 0,57 so với ≥0,73 [Đo trên việc mô phỏng, QĐ-36]. → Điểm vào mặc định phải là "Từ văn bản cũ" [SL].

**I2 · Soát bản máy chỉ đáng khi không phải soát lại toàn bộ.** Vai thử cả hai cách thì chậm hơn; N3: "thử hai lần là phí" [MP]. Thời gian tự ước chỉ giảm 5%, không dùng làm bằng chứng [MP]. Cờ "Chỗ trống" có ở 152/153 bản nháp [Đo]. → Thu hẹp vùng cần đọc: tô rõ đoạn nào còn của việc cũ, đoạn nào máy viết, đoạn nào người đã sửa [SL].

**I3 · Một lần "sạch" sai là mất niềm tin.** 5/5 vai nêu "Máy không thấy lỗi" trên bản sai nặng (11/19 bản) là lỗi nặng nhất [MP]; đã sửa còn 0/19 [Đo]. Rủi ro ngược chiều: cờ tăng từ 3,1 lên 4,9 mỗi bản [Đo]; N4: "cờ nhiễu nhiều quá thì tôi bỏ đọc luôn"; hai danh sách mâu thuẫn ("đúng" và "hết hiệu lực" cùng một nghị định) [MP: N2, N4]. → Niềm tin dựa vào độ chính xác từng nhóm cờ (ngày cũ 87%, việc cũ 88%, bộ máy 80%, hết hiệu lực 85% [Đo, QĐ-28]) và không bao giờ trấn an sai.

**I4 · "Đúng" bị đọc thành "đúng việc".** Dấu xanh bị hiểu là viện dẫn hợp việc [MP: N1, N3, N5]; nhãn đã đổi thành "có trong chỉ mục" [Đo], trong khi căn cứ đúng chỗ chỉ 44,6% [Đo]. → Không dùng màu "đạt" cho thứ máy không kiểm được.

**I5 · Ra khỏi máy phải đúng thể thức ngay.** N2, N3, N5 nói sẽ bỏ nếu .docx phải sửa; N5: "em thà tự gõ" [MP]. Lỗi in đậm thân bài đã sửa; khối "Kính gửi" nhiều nơi nhận còn lỗi [Đo].

**I6 · Bộ máy 2025 là lý do để mở công cụ.** N4 coi cờ cơ quan, địa danh đổi và luật hết hiệu lực là giá trị số một [MP]. Sổ chưa có tên xã/phường mới [Đo, QĐ-28]: với văn thư xã đây là lỗ hổng [SL→GT].

**I7 · Dữ kiện việc mới chỉ có thể đến từ người dùng.** Tin họp không thay được ghi chép [Đo, QĐ-34]. Ý chỉ đạo làm máy bịa ít hơn (cờ Máy tự thêm 29 → 14) nhưng không sát văn bản thật hơn bao nhiêu [Đo, QĐ-29]. Bốn vai muốn ô có cấu trúc: nơi nhận, người ký (KT./TL.), ngày họp, người chủ trì [MP].

**I8 · Nền tảng lệch máy người dùng** [GT, rủi ro triển khai lớn nhất]. 5/5 vai được mô tả dùng Windows; sản phẩm chỉ chạy Mac [Đo + MP]. Đặc điểm do người dựng vai đặt, chưa phải số đo.

**I9 · Lỗi định hướng nhỏ làm mất tin.** Kết quả ô Từ văn bản cũ hiện dưới tiêu đề và menu "Soạn nháp"; mã hiện tại vẫn vậy (`hien_ket_qua` gọi `mo('soan')`) [Đo; N1, N5 MP]. "Máy viết trong 1,2 giây" là thời gian giả của chế độ phát lại (`may_chu.py`), nhưng vai đọc thành con số sai rồi nghi cả các số khác [MP: N1, N4].

---

## 4. Hệ quả thiết kế: yêu cầu giao diện xếp hạng

### P0: thiếu thì người dùng thử bỏ

| # | Yêu cầu | Bằng chứng |
|---|---|---|
| 1 | Màn hình đầu là **"Bắt đầu từ văn bản cũ"**; Soạn nháp nằm ở vị trí phụ, ghi rõ hợp với loại nào | I1: 26/30 [MP]; 0,676 so với 0,763 [Đo]; quyết định cá biệt 0,57 so với ≥0,73 [Đo] |
| 2 | Một bàn làm việc chung cho cả hai đường vào. Tiêu đề, menu, nhãn luôn nói đúng chế độ, kèm dải "Nguồn: văn bản cũ số …" | I9 [Đo mã, MP] |
| 3 | **Không bao giờ** hiện trạng thái "sạch" hay "không thấy lỗi". Thay bằng phạm vi kiểm: "Máy đã kiểm: thể thức, viện dẫn, chỗ trống, số lạ. Chưa kiểm: sự việc, nơi nhận, người ký" | I3: 5/5 vai, 11/19 bản [MP] |
| 4 | Tô màu trong thân bài theo nguồn chữ: còn của việc cũ / máy viết / người sửa. Đếm "còn X đoạn của việc cũ chưa đụng tới" | I2, 30/30 phiên sửa nhiều nhất ở thân bài [MP]; cờ việc cũ 109/124 [Đo] |
| 5 | Mỗi cờ: một dòng lý do bằng lời thường, nút **Tới chỗ đó**, nút **Thay** (hoàn tác được), nút **Báo nhầm** | I3; mã thô "cap_huyen" [MP]; câu "CHƯA XÁC MINH…" N5 không hiểu [MP] |
| 6 | Cờ xếp theo mức nặng: đỏ (số lạ, chưa xong, bộ máy, hết hiệu lực) trước, xám (ngày cũ có thể đúng) sau, gộp theo loại. Không để hai danh sách mâu thuẫn: văn bản hết hiệu lực thì không bao giờ nằm trong mục "có trong chỉ mục" | I3: 4,9 cờ/bản [Đo]; N2, N4 [MP] |
| 7 | Viện dẫn: bỏ màu xanh "đạt". Ghi ba trạng thái: "có thật · còn hiệu lực/hết · chưa rõ có hợp việc không" | I4; căn cứ đúng chỗ 44,6% [Đo] |
| 8 | Xuất .docx đúng thể thức là đường chính (nơi nhận, Kính gửi nhiều dòng, khối ký). Xem trước trang in ngay trong bàn làm việc | I5 [MP]; lỗi Kính gửi còn mở [Đo] |
| 9 | **Số ký hiệu và ngày được để trống** ("Số: …/UBND-VP") lúc soạn. Văn thư điền sau khi ký | Điều 15 NĐ 30 [Web]; `loi.py` đang bắt buộc [Đo]; [GT] |
| 10 | Dán văn bản cũ là bản quét: báo đã dọn bao nhiêu dòng rác. Phần đầu luôn dựng lại từ các trường đã nhập, không giữ dòng méo | N1, N3, N4 [MP]; thay đủ phần đầu 23/30 [Đo] |

### P1: quyết định người dùng có quay lại không

| # | Yêu cầu | Bằng chứng |
|---|---|---|
| 11 | Ô có cấu trúc trước khi viết: **Nơi nhận, Người ký (KT./TL./TM.), Ngày họp/chủ trì**, ý chỉ đạo tự do. Máy kiểm khối ký khớp với ô người ký | I7 [MP: 4 vai]; M13: bịa giảm một nửa [Đo] |
| 12 | Cờ "Bỏ sót ý": danh sách việc có trong ý chỉ đạo mà chưa có trong bài, đánh dấu được từng việc | Trung vị 3 chỗ/bản [Đo, QĐ-29] |
| 13 | Ô "Bộ máy 2025" cho cả cấp xã: nhập tên đơn vị cũ, nhận đơn vị kế thừa có ghi "thường là" | I6 [MP]; sổ chưa có cấp xã [Đo] |
| 14 | Danh sách căn cứ hiện sẵn, không phải bấm mở. Có trạng thái hiệu lực và nút chép vào bài | N4 [MP] |
| 15 | Bản nháp hỏng (lặp, cụt) báo thẳng "bản nháp hỏng/chưa xong · Viết tiếp / Soạn lại", không quy thành lỗi thể thức | N2, N3, N4 [MP]; kt2: chưa xong 13 → 0 [Đo] |
| 16 | Thời gian hiển thị là thời gian thật. Ở chế độ phát lại hoặc thử thì ghi rõ "thời gian giả lập" | I9 [MP] |
| 17 | Ô Trích thông tin xuất được đúng các cột sổ đăng ký văn bản, để dán sang phần mềm quản lý văn bản | Bước 8 [SL, GT] |
| 18 | Thẻ "Cho người duyệt" in kèm bản trình hoặc ở trang cuối .docx nháp: số cờ đã xử lý/còn mở, các đoạn máy viết. Thẻ này không vào bản phát hành | Chân dung C [GT]; NĐ 30 Điều 11–12 [Web] |

### P2: sau khi có số đo người thật

| # | Yêu cầu | Bằng chứng |
|---|---|---|
| 19 | Kéo thả PDF hoặc ảnh quét vào ô văn bản cũ (OCR trong máy) | N1, N4 "thư mục toàn bản quét" [MP]; K3 kế hoạch §8 [Đo] |
| 20 | Thư viện văn bản cũ trong máy, tìm theo loại và cơ quan, thay cho việc tự đi tìm | Bước 2 [SL] |
| 21 | Lỗi thể thức kèm hình mẫu đúng theo Phụ lục NĐ 30, cho người mới | N5 [MP] |

### KHÔNG được làm

- **K1.** Không đặt khung chat hay ô "hỏi AI" làm trung tâm. Kiến trúc §1 đã chọn bàn làm việc; hỏi đáp chưa đo [Đo].
- **K2.** Không tự áp thay đổi hàng loạt mà không hoàn tác được, và không tự xoá chữ của người dùng. Lỗi "nuốt Kính gửi", "nuốt dòng THỦ TƯỚNG … điện" đều làm mất tin [MP].
- **K3.** Không dùng màu xanh, dấu tích hay chữ "đúng" cho thứ máy không kiểm được (I4).
- **K4.** Không để một cờ luôn bật trên mọi bản như một lời cảnh báo chung. Cờ "Chỗ trống" có ở 152/153 bản [Đo]: nên đếm thành số chỗ trống, đừng hiện như cảnh báo chung.
- **K5.** Không mở Rà thể thức cho văn bản dán từ ngoài. 13/15 cờ là báo nhầm [Đo].
- **K6.** Không gửi đo đạc ra ngoài, không ghi tên người dùng, không đặt sổ vào Documents hay iCloud (K3 §4) [Đo].
- **K7.** Không hiện mã nội bộ, chữ kỹ thuật ("phát lại", "giao thức 2.1", "MLX") trên màn hình người dùng.
- **K8.** Không quảng bá tiết kiệm thời gian bằng số mô phỏng (−5%).
- **K9.** Không bắt người dùng thử hai đường vào để so sánh (I2).

---

## 5. Thước đo thành công của giao diện

**Đã có trong sổ** (`nhat_ky.py`: `o`, `co`, `sach`, `thoi_gian`, `muc_sua`, `giay_sua`, `tu_choi`) [Đo]:

| Thước | Mục tiêu |
|---|---|
| Mức sửa trung vị, tính riêng theo đường vào (soan/cu) | Dưới 0,715 (cổng G) |
| `giay_sua`: thời gian từ lúc có bản nháp đến lúc chốt, trung vị theo loại | Thấp hơn thời gian khai ở câu hỏi 1 ít nhất 25% [GT] |
| Tỷ lệ phiên đã tạo được chốt | Từ 80% trở lên |
| Số lần từ chối theo loại văn bản | Xếp hạng nhu cầu cho P2 |

**Cần thêm** (không ghi chữ, chỉ mã và số):

| # | Sự kiện mới | Thước rút ra | Ngưỡng gợi ý |
|---|---|---|---|
| a | Bấm Tới chỗ đó, Thay, Báo nhầm cho từng cờ | Độ chính xác cờ do người xác nhận, theo nhóm | Từ 80%/nhóm; nhóm nào dưới 60% thì hạ xuống xám |
| b | Số cờ đỏ còn mở lúc chốt | Phiên chốt khi còn cờ đỏ | Dưới 10% |
| c | Phiên tạo mà không chốt (bỏ giữa chừng), kèm thời gian chờ | Tỷ lệ bỏ, bỏ khi chờ quá 45 giây | Theo dõi |
| d | Mã việc nối nhiều phiên (đổi từ soan sang cu) | Tỷ lệ "thử hai đường" | Dưới 10% (K9) |
| e | Tỷ lệ chữ còn của việc cũ lúc chốt (đếm từ việc tô nguồn chữ) | Phần việc cũ lọt vào bản trình | Trung vị 0 đoạn chưa xử lý |
| f | Xuất .docx so với sao chép | Kênh ra chính | .docx từ 50% trở lên |
| g | Câu hỏi cuối đợt mới: "Phải chỉnh gì trong Word sau khi tải?" | Lỗi thể thức sau xuất | 0 lỗi lặp lại ở hai người trở lên |
| h | Cổng I (QĐ-19): "máy báo phạm vi kiểm đủ mà người thấy sai" | Lỗi lọt | 0/20 |

**Kiểm với người thật trước mọi thứ khác** [GT]:

1. Máy ở cơ quan là Windows hay Mac.
2. Người soạn có số ký hiệu lúc soạn không.
3. Văn bản cũ của họ là bản quét hay Word.
4. Văn thư xã soạn những loại nào nhiều nhất.
5. Lãnh đạo duyệt trên giấy, trên hệ thống hay trên điện thoại.

---

*Nguồn trong kho: các tệp docs/ và ket_qua/ được giao, DECISIONS.md (QĐ-24, QĐ-27–38), mã ban_soan_thao/, k3mp/ (vai, phiên, tra_loi.md, nhat_ky_vai.jsonl).*

*Nguồn ngoài: Nghị định 30/2020/NĐ-CP, Điều 10–18 ([Thư viện Pháp luật](https://thuvienphapluat.vn/van-ban/bo-may-hanh-chinh/Nghi-dinh-30-2020-ND-CP-cong-tac-van-thu-436532.aspx)); [Báo Mới, hệ thống văn bản điện tử xã/phường](https://baomoi.com/song-cong-t40333706.epi); [tham luận VNPT iOffice 5.0, An Giang](https://dti.angiang.gov.vn/sites/default/files/2025-02/TLHN/TL/Tham%20luan-trien%20khai%20he%20thong%20QLVB-iOffice%205.0-VNPT.pdf); [Viettimes, VNPT triển khai chính quyền hai cấp](https://viettimes.vn/nguoi-vnpt-trang-dem-chay-dua-voi-thoi-gian-trien-khai-chinh-quyen-dia-phuong-2-cap-post187113.html). Nội dung Báo Mới và NĐ 30 là bản tóm tắt qua công cụ đọc trang, chưa đối chiếu nguyên văn.*
