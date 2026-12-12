# K3 · Dùng thử với văn thư thật: kế hoạch và tiêu chuẩn

Ngày lập: 06/12/2026. Trạng thái: đã chuẩn bị xong phần không cần người; chưa bắt đầu, chờ hai quyết định ở mục 7.

## 1. Mục tiêu

Trả lời bằng số đo ba câu hỏi mà bộ đề không trả lời được:

1. Bản nháp của máy có đỡ việc cho người soạn không, hay họ viết lại gần hết?
2. Ô trích thông tin có dùng được trên văn bản họ thật sự nhận không?
3. Trong các bản đã chốt, có lỗi nào máy báo sạch mà người thấy sai không?

K3 là mốc đo, không phải mốc thêm tính năng. Trong hai tuần dùng thử không đổi mô hình, không đổi lời yêu cầu, không thêm ô.

## 2. Số mốc, đo trước trên dữ liệu thật

Chạy `python3 ban_soan_thao/k3_tong_hop.py moc`, kết quả ở `ban_soan_thao/ket_qua_k3_moc.json`.

| Mốc | Giá trị | Nghĩa |
|---|---|---|
| Bản nháp của máy → đúng văn bản thật (40 đề) | mức sửa trung vị 0,715 | Phải viết lại bấy nhiêu để ra văn bản cơ quan đã ban hành |
| Bản nháp của máy → một văn bản thật khác cùng loại | 0,861 | Tương đương lấy một văn bản cũ cùng loại ra sửa, cách làm quen thuộc hiện nay |
| Theo loại, bản nháp so với văn bản cũ | Quyết định 0,591 so với 0,778 · Công văn 0,655 so với 0,836 · Công điện 0,817 so với 0,878 · Thông báo 0,860 so với 0,907 | Bản nháp hơn văn bản cũ rõ ở quyết định và công văn (khoảng 0,18), ít ở công điện và thông báo (khoảng 0,05) |
| Trích: cả bốn trường trùng đáp án (150 đề) | 69,3% | Số ký hiệu, ngày, loại đúng 150/150; trích yếu trùng nguyên văn 104/150 |

Mức sửa = 1 − tỷ lệ giống nhau theo từ giữa bản nháp và bản chốt. 0 là giữ nguyên, 1 là viết lại hết.

Điều rút ra trước khi có người dùng: với năm trường đầu vào, bản nháp gần văn bản thật hơn một văn bản cũ cùng loại, nhưng khoảng cách không lớn (0,715 so với 0,861) và người soạn vẫn phải viết lại phần lớn. Văn bản thật dài gấp đôi bản nháp (899 so với 486 từ) và chứa các dữ kiện mà trích yếu không có. Vì vậy cần dự liệu kết quả K3 rơi vào vùng "giữ, chưa mở rộng", và hướng sửa khi đó là thêm đầu vào (ý chính, căn cứ do người chọn) chứ không phải làm giao diện.

Giới hạn của mốc: văn bản thật trong bộ đề là chữ qua OCR nên có nhiễu, làm mức sửa cao hơn thực. Mốc đo "viết lại để ra đúng văn bản đã ban hành", còn người dùng thử có thể chấp nhận một bản khác miễn dùng được. Hai con số này là mốc so, không phải dự báo.

## 3. Tiêu chuẩn nghiệm thu K3

| # | Đo gì | Cách đo | Luật |
|---|---|---|---|
| F | Đủ dữ liệu | Bản số từ từng máy | Ít nhất 3 người, mỗi người từ 5 phiên soạn đã chốt, tổng từ 30 phiên soạn đã chốt; trích từ 30 phiên đã chốt. Thiếu thì không kết luận |
| G | Soạn nháp có đỡ việc | Mức sửa trung vị trên các phiên soạn đã chốt | Dưới 0,715: tiếp. Từ 0,715 đến dưới 0,861: giữ, chưa mở rộng. Từ 0,861: dừng ô soạn ở dạng hiện tại |
| H | Trích dùng được | Tỷ lệ phiên trích chốt mà không sửa trường nào | Từ 52,5% (mốc 69,3% trừ hai sai số chuẩn ở 30 phiên): tiếp. Dưới: xem lại |
| I | Lỗi lọt bộ kiểm | Agent AI độc lập (QĐ-19) chấm 20 phiên đã chốt theo phiếu, sau khi qua phép thử răng, cột "viện dẫn sai mà máy không báo" | 0 trên 20: được mở rộng. Từ 1: sửa bộ kiểm trước mọi việc khác |
| J | Thông tin cá nhân trong kho v7 | Agent AI độc lập (QĐ-19) kiểm 100 mẫu, sau khi đo tỷ lệ bắt được thông tin cá nhân cài sẵn, theo phiếu đợt B và C đã có (`ket_qua/dot_cao/`) | 0 chỗ sót mới được công bố kho. Đến giờ mới có lượt của chuyên gia mô phỏng (AI) |

Luật G và H do máy tính, lệnh `bao_cao` in ra kết luận kèm lý do. Khi khoảng 90% của trung vị chứa một biên thì máy báo "sát biên", kết luận coi là chưa chắc và kéo dài thêm một tuần.

Điều kiện dừng:
- Sau ba tuần vẫn chưa đủ dữ liệu theo F thì dừng đợt. "Không ai dùng" là kết quả, khi đó việc kế tiếp là hỏi lý do, không kéo dài thêm.
- G ra "dừng" thì ngừng đầu tư ô soạn ở dạng năm trường, chuyển sang thử nghiệm thêm đầu vào trên bộ đề trước khi quay lại người dùng.
- I có lỗi lọt thì không mở rộng số người dùng cho tới khi bộ kiểm bắt được lỗi đó trên bộ đề.

Số đo phụ, ghi lại nhưng không đặt cổng: tỷ lệ phiên được chốt, thời gian máy viết, thời gian từ lúc có bản nháp đến lúc chốt, cờ theo mã, số lần chọn loại chưa hỗ trợ (nhu cầu thật cho từng loại), sáu câu hỏi cuối đợt.

Về ngưỡng: G neo vào hai mốc đo trên 40 đề, H neo vào mốc 150 đề. Chưa ngưỡng nào được thử trên người dùng thật, vì K3 chính là lần đầu có người dùng thật. Ngưỡng ghi trước khi thu dữ liệu và không sửa sau khi thấy số.

## 4. Dữ liệu và quyền riêng tư

- Sổ nhật ký tắt mặc định từ 08/12/2026; đợt dùng thử bật bằng `bash scripts/mo_ban_soan_thao.sh --nhat-ky`. Sổ nằm ở thư mục dữ liệu ứng dụng (macOS: `~/Library/Application Support/VBHC/ban_soan_thao/nhat_ky.jsonl`), không ở Documents vì Documents hay được iCloud đồng bộ; máy chủ cảnh báo nếu thư mục nằm trong vùng đồng bộ. Sổ gồm cả nội dung họ gõ và bản nháp. Ứng dụng không gửi gì ra ngoài (đã đo: 0 kết nối).
- Thứ rời khỏi máy họ là **bản số**: `python3 ban_soan_thao/k3_tong_hop.py xuat_so`. Tệp chỉ có số đếm, ngày, nhãn loại trong danh sách cố định và mã cờ. Không có chữ nào của văn bản. Phép thử `kiem_k3.py` cài chuỗi đánh dấu vào mọi trường chữ rồi kiểm tệp xuất không chứa chuỗi đó.
- Phiếu chấm nội dung (cổng I) có văn bản của cơ quan nên làm và giữ trong cơ quan. Chỉ bảng điểm rời đi.
- Không ghi tên người dùng. Báo cáo gọi N1, N2, N3 theo thứ tự tệp.
- Lần bị từ chối ở cửa chỉ ghi loại và nhóm lý do.

## 5. Ba điểm con người trong K3

| Điểm | Ai | Việc |
|---|---|---|
| Mục tiêu | Đầu mối dự án | Chọn 3 đến 5 người dùng thử, xác nhận máy của họ, chốt ngày bắt đầu |
| Tiêu chuẩn | Đầu mối dự án cùng AI | Duyệt bảng ở mục 3 trước ngày bắt đầu. Sau đó không sửa |
| Nghiệm thu | Đầu mối dự án | Đọc báo cáo (gồm kết quả cổng I, J do AI chấm và số đo răng của hai cổng) và quyết hướng theo luật |

AI làm phần còn lại: cài đặt, gộp bản số, tính số đo, viết báo cáo. Theo QĐ-19 (08/12), cổng I và J do agent AI độc lập đảm nhiệm, với điều kiện đã qua phép thử răng; kết quả ghi rõ là AI chấm.

## 6. Lịch

| Ngày | Việc |
|---|---|
| Trước ngày 1 | Cài máy, chạy tự kiểm trên từng máy (bản nháp trùng tệp đã công bố), đưa tờ hướng dẫn |
| Ngày 1 đến 10 làm việc | Dùng thử trong việc thật. Ngày 3 thu bản số lần đầu để biết sổ có ghi đúng không |
| Ngày 11 | Thu bản số, chạy `bao_cao`. Sát biên hoặc thiếu dữ liệu thì thêm tối đa 5 ngày |
| Sau đó | Người thật chấm 20 phiếu, sáu câu hỏi cuối đợt, báo cáo K3 |

## 7. Cần quyết trước khi bắt đầu

1. **Người dùng thử và máy của họ.** Bản 1 chỉ chạy trên Mac Apple Silicon. Mới đo trên M1 Max 32 GB; máy 16 GB chưa đo. Nếu họ dùng Windows thì việc đầu tiên là đo lại đường suy luận trên llama.cpp (cổng A của K1), chưa dùng thử được ngay.
2. ~~Người thật cho cổng I và J.~~ Không còn cần: theo QĐ-19, hai cổng này do AI đảm nhiệm.

Việc chỉ làm sau khi có quyết định 1: gói cài đặt cho máy người dùng thử (môi trường Python, mô hình gốc 4,6 GB, bộ tinh chỉnh v6 chuyển riêng, tự kiểm). Chưa làm vì chưa biết máy.

## 8. Không làm trong K3

Thêm loại văn bản, nhập PDF hoặc ảnh quét, xuất .docx, hiện chữ dần, chọn căn cứ trước khi viết, nhiều người dùng chung một máy chủ. Mỗi việc này chỉ mở khi số đo K3 chỉ ra nó là nút thắt.
