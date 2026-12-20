# Kết luận Hội đồng mô phỏng QĐ-65, phiên 1

> **Hội đồng mô phỏng (AI đóng vai, không phải người thật).** Sáu vai cán bộ, hai phản biện và agent tổng hợp đều là AI. Không có người thật nào tham gia. Đây là bằng chứng mô phỏng để đầu mối nghiệm thu, không tự động đổi mô hình sản phẩm (QĐ-65).

Nguồn: `tong.json`, `phan_bien_1.json`, `phan_bien_2.json`, `tra_loi_P1..P6.json`, `khoa.json`. Mỗi vai làm 3 đề, mỗi đề có 2 bản, tổng 36 lượt chấm trên 13 đề.

## 1. Kết luận theo ngưỡng ghi trước

Ngưỡng và điểm giữ nguyên như đã ghi trong DECISIONS.md, mục QĐ-65.

| Ngưỡng | Số đo | Kết quả |
|---|---|---|
| **Mở rộng thử nghiệm**: c1 ≥ 4, c5 ≥ 4 **và** c2 ≤ 2 | c1 = 2,36; c5 = 2,5; c2 = 1,53 | **Không đạt** (c1 và c5 dưới 4) |
| **Sửa trước khi mở rộng**: c1 < 3 **hoặc** c5 < 3 **hoặc** có vai ước > 15 phút | c1 = 2,36; c5 = 2,5; phút lớn nhất = 90 | **Đạt**, cả ba vế đều thoả |
| **B4 ưu tiên**: ≥ 4/6 vai chọn B4 **và** c4(B4) ≥ c4(v1.1) − 0,5 | 3/6 vai chọn B4; c4: B4 1,78, v1.1 2,06 (chênh 0,28) | **Không đạt** (vế số vai không đủ) |

**Kết luận: sửa Bàn soạn thảo trước khi mở rộng; chưa ưu tiên B4, giữ v1.1.** c5 theo vai: P1, P2, P3 cho 3; P4, P5, P6 cho 2.

## 2. Mức tin của kết luận

**Những gì còn đứng được**

- **"Sửa trước" là kết luận vững nhất.** Riêng c5 = 2,5 đã đủ kích hoạt ngưỡng. c5 là điểm cho cả công cụ nên không bị lỗi thang của c1. Không vai nào cho c5 trên 3, và điểm giảm dần theo cấp duyệt. Phản biện 1 xác nhận các vai không khắt khe vô cớ, vì "các lời chê đều bám vào lỗi có thật".
- **"Không mở rộng" cũng đứng.** Kiểm độ nhạy (tổng hợp tự tính từ `tra_loi` và `khoa`, không thay số chính thức): chỉ tính 17 bản có cờ, trung bình c1 khoảng 3,1, vẫn dưới 4.
- **Các lỗi được nêu là có thật.** Phản biện 2 soát 36 lượt: 326 nhận xét đúng, 2 sai, 4 không kiểm được, tỷ lệ đúng 0,994. Cả 18 lựa chọn A/B đều đứng được trên sự kiện.

**Những gì không nên dựa vào**

- **Vế c1 < 3.** Ở các bản không có cờ, c1 được chấm tuỳ tiện từ 1 đến 4: có vai chấm theo lỗi thể thức, có vai chấm 1 vì không có cờ. P3 và P4 còn tự mâu thuẫn giữa các bản.
- **Vế "> 15 phút".** `uoc_phut` không có định nghĩa chung. P1 và P4 ghi 25–60 phút cho chính những bản họ trả lại. P6 ghi 90 phút là thời gian của chuyên viên, không phải của mình. Số 90 phút không so được giữa các vai.
- **Tỷ lệ phát hiện lỗi theo từng vai.** Thiên lệch lớn nhất là đọc quá kỹ: vai nào cũng nói "đọc lướt" nhưng danh sách lỗi chồng lấn nhiều, văn thư xã bắt cả lỗi nội dung. c6 và c7 phản ánh khả năng đọc của mô hình hơn là của người ở vị trí đó.
- **Mức "khớp với nghiên cứu".** Các vai được xem trước dự đoán hành vi (mục 4). P2 còn tự ghi "đúng như nghiên cứu dự đoán". Độ thật trung bình khoảng 3,5/5 (P3, P4, P5 được 4; P1, P2, P6 được 3).
- **Phân đề lệch cấp.** Cán bộ xã, sở, tỉnh nhận công điện và công văn của Thủ tướng, VPCP; pháp chế Bộ nhận quyết định cá biệt cấp tỉnh. Chỉ P2 nêu được việc này. Điểm c4 và c5 của nhóm cấp xã vì vậy kém đại diện.

## 3. Việc sửa sản phẩm, xếp theo ưu tiên

Ký hiệu: **PB2✓** là phản biện 2 đã xác nhận sự kiện trong bản nháp.

1. **Không báo "không lỗi thể thức" khi còn lỗi. Thêm kiểm tự động sự khớp nhau giữa cơ quan ban hành, ký hiệu, dòng thẩm quyền và khối chữ ký** (TM. chỉ dùng cho tập thể; Sở dùng GIÁM ĐỐC hoặc KT. GIÁM ĐỐC). Cả 6 vai đều nêu việc máy im lặng hoặc thiếu báo; P4 và P5 coi "báo sạch sai còn tệ hơn báo nhầm". PB2✓ ở 8 bản báo sạch mà vẫn sai: T1-0009 B, T1-0019 A, T1-0028 B, T1-0012 A/B, T1-0010 A/B, T1-0018 B.
2. **Gắn cờ "Máy tự thêm" cho mọi thông tin không có trong đề**: số liệu, địa danh, cơ quan, văn bản chỉ đạo, câu "văn bản này thay thế…", kết luận hay nhận định tự viết. Tên lặp nhiều chỗ thì cờ ở mọi chỗ. Cả 6 vai nêu. PB2✓: mọi chỗ vai tố máy bịa đều đúng là thông tin không có trong đề (ví dụ "thứ 2 thế giới", "Đồng ý với đề xuất", mười mục chỉ đạo ở T1-0026 A).
3. **Phần căn cứ chỉ lấy từ tư liệu**, có liên kết tới văn bản gốc và tình trạng hiệu lực. Văn bản đã có trong tư liệu thì phải điền, không để "…". P5, P4, P1, P6 nêu; P3 muốn có chỗ bấm để đối chiếu. PB2✓: căn cứ bịa "QĐ 08/2022/QĐ-UBND" (T1-0009 B); NĐ 08/2022 và Luật Đất đai 31/2024 có trong tư liệu mà bị để trống.
4. **Dùng bộ máy và địa danh đúng thời điểm ban hành**: tỉnh sau sáp nhập, bộ đã nhập, địa danh không phải "Hà Nội" mặc định. Cả 6 vai nêu. PB2✓ (T1-0035, T1-0025 B, T1-0008 A, T1-0009 A, T1-0019 B).
5. **Điền thông tin đề đã cho**, như tên Thủ tướng hay ngày ở trích yếu. P2, P3, P6 nêu; P4 nêu với phần căn cứ. PB2✓ (T1-0012 A, T1-0018 A/B).
6. **Văn bản phải đủ khối cuối** (Nơi nhận, Lưu, chữ ký, "./."), không cụt, không lặp đoạn. Nơi nhận phải theo cấp ban hành, không chép mẫu của VPCP. Nêu bởi P1, P4, P6 (lặp tám lần), P3. PB2✓ (T1-0028 A, T1-0005 A, T1-0041, T1-0009 A, T1-0026 B).
7. **Sửa cờ sai loại, cờ khoanh lệch, và lỗi báo nhầm "thiếu Căn cứ ban hành" cho chỉ thị.** P2, P3, P6 nêu cờ "tên người" cắm vào Thái Lan, Thái Thụy, Vũ Thư; P1 nêu cờ dính tên Công ty; P4 nêu lỗi báo ở chỉ thị. PB2✓, kể cả việc máy không báo lỗi đó ở bản chỉ thị kia.
8. **Lọc chính tả và ký tự rác** ("thâm quyền", "TGĐÐ", "@). 4", "Hanhnh/…"). 5 vai nêu. PB2✓. Lỗi là thật, dù phản biện 1 cho rằng người thật ở cấp xã khó bắt được.
9. **Tệp Word đúng mẫu** (phần đầu kẻ bảng hai cột, khối ký có TL. và KT., phông, lề), **nút xoá hết dấu cờ trước khi trình**, và xem được trên điện thoại. P1, P2, P3, P4 nêu. *Chưa kiểm được*, vì bản nháp là văn bản thô.
10. **Điều kiện triển khai** (không phải sửa văn bản): máy chạy ở đâu, có thuộc danh mục nền tảng được chọn không, nhật ký ai soạn, ai sửa, ai duyệt, phân quyền, không nhập CCCD hay tài liệu mật. Cả 6 vai nêu ở c9. P2 cần thêm mẫu văn bản của xã.

**Lỗi cả vai lẫn máy bỏ sót** (phản biện 2 ghi 18 mục). Nên đưa vào bộ kiểm:

- *Nơi nhận phi lý*: gửi Thủ tướng "để b/c" trên công điện của chính Thủ tướng (T1-0028 B); Nơi nhận trùng Kính gửi (T1-0005 B); có "Như trên" mà không có Kính gửi (T1-0012 B); gửi Bộ Xây dựng mà không giao việc (T1-0025 B).
- *Lệch vai cơ quan*: một Sở vừa trình vừa thẩm tra (T1-0008 A); Thanh tra "thẩm tra" (T1-0019 B); giao làm PPP cho dự án không phải PPP (T1-0019 A).
- *Nội dung lệch trích yếu*: trích yếu bị cắt (T1-0018 A/B); kết luận không bàn nội dung trích yếu (T1-0012 A); dịch tả lợn mà ghi "gia súc, gia cầm" (T1-0041 B); không dẫn văn bản nào trong tư liệu (T1-0008 B).
- *Văn phong*: công điện viết theo lối công văn (T1-0035 A); VPCP dùng chữ "xin" (T1-0010 A).
- *Phải đối chiếu văn bản gốc trước khi dùng*: Luật Đất đai 2024 chưa có hiệu lực vào ngày ký (T1-0009 A, **"cần đối chiếu"**); số hiệu hai nghị quyết Quốc hội (T1-0026 B, **"cần đối chiếu"**); chức năng của bộ dẫn bằng QĐ-TTg (T1-0009 B); Đề án 06 phối hợp với Bộ KH&CN (T1-0026 A). Hai mục sau ghi "theo hiểu biết của phản biện". Phản biện 2 nói có năm mục dựa vào hiểu biết ngoài hồ sơ, nhưng tệp chỉ ghi nhãn rõ bốn mục; tổng hợp không đoán mục thứ năm.

## 4. So v1.1 với B4

| | v1.1 (8B) | B4 (14B) |
|---|---|---|
| c1 / c2 / c3 / c4 | 2,22 / 1,56 / 3,72 / **2,06** | **2,50** / 1,50 / **3,83** / 1,78 |
| Phút trung bình | 38,33 | 40,39 |
| Vai chọn | P1, P4, P6 | P2, P3, P5 |
| Đề được chọn | 9 | 8 (1 đề xếp ngang) |

Chênh lệch điểm giữa hai hệ đều nhỏ và nằm trong vùng thang kém tin, nên không đủ để phân định hơn kém.

**v1.1 mạnh** ở khung đầy đủ. Theo phiếu và PB2: T1-0005 và T1-0028 có Kính gửi, Nơi nhận, Lưu, "./."; T1-0019 A đúng khung quyết định; T1-0009 B có tên cơ quan hai tầng và các Điều. **v1.1 yếu** ở căn cứ bịa không cờ (QĐ 08/2022, T1-0009 B; Chỉ thị CT-TTg, T1-0020 B), bộ máy cũ (T1-0035 A, T1-0025 B), số liệu tự đưa (T1-0012 A), và "Cảng hải quan" kèm đoạn lặp (T1-0010 A).

**B4 mạnh** ở chỗ bám tư liệu: dẫn đúng NĐ 102/2024 và 226/2025 (T1-0008), không bịa căn cứ (T1-0009 A), đúng bộ máy 4/2025 (T1-0025 A), đúng tên cảng và cờ đặt đúng chỗ (T1-0010 B). **B4 yếu** ở thể thức và văn bản cụt (T1-0028 A, T1-0005 A; T1-0019 B ghi "THỦ TƯỚNG CHÍNHPHÙ", Hải Phòng là tỉnh, "huyện An Dương"). B4 cũng bịa cả nội dung trông hoàn chỉnh: mười mục chỉ đạo ở T1-0026 A, Tổ công tác và "100%" ở T1-0018 A, tự quyết "Đồng ý" ở T1-0005 A.

**Vì sao chia đôi.** Mỗi vai chọn theo trọng tâm trách nhiệm của mình, không theo hệ. Bốn vai chọn một hệ ở cả ba đề: P1 và P6 chọn v1.1, P2 và P5 chọn B4. Ba cặp vai chọn ngược nhau trên cùng bản nháp (T1-0008, T1-0009, T1-0012). Phản biện 2 kết luận cả ba là khác tiêu chí, không phải khác sự kiện. Người soát thể thức đầu và cuối (P1, P4) nghiêng về v1.1; người soát căn cứ (P5) nghiêng về B4. Hai lựa chọn yếu là P2 ở T1-0012 và P5 ở T1-0020. **Hệ quả:** chọn mô hình theo số phiếu là chưa đủ. Mỗi hệ mắc một kiểu lỗi nguy hiểm riêng: v1.1 bịa căn cứ, B4 bịa nội dung và làm cụt văn bản. Cả hai kiểu đều nằm trong việc sửa số 2, 3 và 6 ở trên.

## 5. Cải tiến phương pháp cho phiên 2

Mọi ngưỡng phải ghi vào DECISIONS trước khi chạy.

1. **Câu 1 có lựa chọn "không áp dụng"** khi bản không có cờ, và loại điểm đó khỏi trung bình. Tách riêng một câu chấm phần "báo lỗi thể thức".
2. **Định nghĩa lại phút**: "số phút chính tôi bỏ ra trước khi chuyển tiếp hoặc trả lại". Thêm trường "trả lại: có/không". Ngưỡng 15 phút chỉ tính bản không trả lại.
3. **Phân đề theo cấp ban hành mà vai thực sự xử lý**: xã nhận báo cáo, kế hoạch, giấy mời của xã; sở và tỉnh nhận văn bản cấp tỉnh; pháp chế Bộ nhận văn bản cấp Bộ.
4. **Giấu dự đoán hành vi (mục 4)** khỏi gói vai, chỉ đưa chân dung và tóm lược nguồn. Phản biện đối chiếu với dự đoán sau.
5. **Chống đọc quá kỹ**: giới hạn phần được xem theo vai (ví dụ văn thư thấy đầu, cuối và lướt thân), hoặc bắt vai ghi trước thứ tự đọc. Đo phát hiện lỗi theo vai chỉ khi đã có giới hạn này.
6. **So hệ theo tiêu chí, không chỉ đếm phiếu**: ngưỡng chọn mô hình nên tách theo trục thể thức, căn cứ và nội dung, kèm số lỗi "bịa không cờ" của mỗi hệ do phản biện 2 đếm.
7. **Đối chiếu văn bản gốc** cho các mục "cần đối chiếu" trước khi đưa vào bộ kiểm. Thêm 18 lỗi cả hai bỏ sót vào danh sách kiểm của phản biện.

*Hội đồng mô phỏng (AI đóng vai, không phải người thật). Đầu mối nghiệm thu.*
