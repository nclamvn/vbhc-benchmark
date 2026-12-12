# K3 mô phỏng (AI): năm người dùng thử là tác tử AI đóng vai

Ngày chạy 08/12/2026. **Đây không phải dùng thử với người thật.** Người dùng thử thật chưa có, nên năm tác tử AI đóng vai năm kiểu chuyên viên. Mỗi vai dùng giao diện thật của Bàn soạn thảo qua trình duyệt tự động. Khi tài liệu này nói "người dùng" thì đó là vai AI. Điểm K3 thật (QĐ-20) vẫn để trống và chờ người thật.

## Cách làm

- **Việc:** 30 đề của bộ m12 (giữ riêng, chưa dùng huấn luyện), mỗi vai 6 việc thuộc loại văn bản của vai mình. Một tác tử độc lập viết hồ sơ việc (`k3mp/ho_so/`). Hồ sơ là giấy tờ một chuyên viên thật sẽ cầm trên tay: trích yếu, ý chỉ đạo, số liệu, đầu mối. Tác tử viết hồ sơ không được chép văn bản thật: phép kiểm cho thấy không có đoạn 9 chữ nào trùng. Văn bản thật chỉ để ở chỗ riêng, vai không đọc được, và chỉ dùng để chấm.
- **Vai** (`k3mp/vai/`): N1 chuyên viên Vụ VPCP chuyên công văn; N2 chuyên viên Vụ Tổng hợp chuyên thông báo kết luận; N3 trực ban soạn công điện; N4 chuyên viên Văn phòng UBND tỉnh soạn quyết định cá biệt; N5 người mới vào nghề, dễ tin máy.
- **Máy:** chạy ở chế độ phát lại, tức là đưa ra đúng bản nháp mà mô hình VBHC v1 8B đã viết thật trên Mac cho đề đó (tệp `ket_qua/m12/p20_v6_m11.jsonl`). Ô "Từ văn bản cũ" chạy đúng mã của sản phẩm. Văn bản cũ lấy từ kho v4 công khai: cùng loại, cùng cơ quan, ban hành trước.
- **Chấm:** dùng phép tất định so với văn bản thật (`scripts/k3mp/cham.py`). Thời gian là số vai tự ước, không phải số đo.

## Kết quả (`ket_qua/k3mp/bang.md`)

| | Số |
|---|---|
| Phiên chốt | 30, mỗi việc đúng một phiên |
| Điểm bắt đầu vai chọn | Văn bản cũ 26, bản nháp máy 4 |
| 17 việc vai thử cả hai điểm bắt đầu: tỷ lệ từ của văn bản thật bị thiếu (trung vị) | bản nháp máy 0,863; văn bản cũ 0,767. Bản nháp tốt hơn ở 2/17 việc |
| Bản nháp máy hiện "Máy không thấy lỗi" trong lúc mô phỏng | 11/19 bản. Cả 11 bản đều có chỗ trống, bị cắt hoặc sai sự việc |
| Thời gian vai tự ước, cộng 30 việc | 1.310 phút khi có công cụ, 1.377 phút khi không có (−5%). Nhanh hơn 17 việc, bằng 7, chậm hơn 6 |
| Mục ghi về cờ trong nhật ký vai | 36 mục ghi cờ có ích, 77 mục ghi cờ vô ích hoặc báo nhầm |
| Bản cuối còn dữ kiện không có trong văn bản thật | 14/30 phiên. Thường do hồ sơ thiếu nên vai để "…" hoặc tự điền |

Có ba điều nên đọc trước.

Thứ nhất, kết quả này cùng chiều với số đo công ròng trên 153 đề (QĐ-24): bắt đầu từ văn bản cũ ít việc hơn bắt đầu từ bản nháp máy. Bốn trên năm vai nói không dùng tiếp ô Soạn nháp. Cả năm vai nói có thể dùng ô Từ văn bản cũ nếu ô này được sửa.

Thứ hai, mức tiết kiệm thời gian rất mỏng (−5%) và là số tự ước. Không được trích con số này như bằng chứng về năng suất.

Thứ ba, cả năm vai cùng nêu một lỗi nặng nhất: **máy báo "không thấy lỗi" trên bản sai nặng.** Bộ kiểm cũ chỉ xem thể thức và viện dẫn. Nó không biết bản còn chỗ trống, bị cắt giữa chừng, hay có ngày và số liệu do máy tự thêm. Dấu xanh "viện dẫn đã đối chiếu đúng" cũng bị hiểu là "viện dẫn hợp với việc này", trong khi máy chỉ kiểm được rằng văn bản đó có thật.

## Đã sửa ngay (có phép thử có răng)

| Lỗi vai gặp | Sửa | Phép thử |
|---|---|---|
| Tệp .docx của thông báo, công điện, quyết định: cả thân bài in đậm, căn giữa (cả 11 tệp vai tải về) | Trích yếu chỉ gồm tối đa hai đoạn ngắn. Dòng "THỦ TƯỚNG CHÍNH PHỦ điện:" in riêng. Phụ lục sau khối ký sang trang riêng | `scripts/thu/thu_rang_docx.py`: trượt trên bản cũ, đạt trên bản mới. Xuất lại 30 bản cuối của vai: không mất chữ nào |
| "Máy không thấy lỗi" trên bản còn chỗ trống, bị cắt, có dữ kiện tự thêm | Thêm ba cờ tất định: **Chỗ trống** ([Họ và tên], "…"), **Chưa xong** (thiếu nơi nhận, người ký), **Máy tự thêm** (ngày tháng và số liệu không có trong đầu vào và không đứng cạnh số hiệu một căn cứ) | `scripts/thu/thu_rang_k3mp.py`. Phát lại 19 bản nháp trong mô phỏng: trước có 11 bản báo sạch, sau còn 0 |
| Dấu xanh "Viện dẫn đã đối chiếu đúng" | Đổi nhãn thành "Viện dẫn có trong chỉ mục", kèm câu "máy không kiểm có hợp với việc này không". Ở chế độ văn bản cũ, nhãn ghi rõ "có thể là viện dẫn của việc cũ: xem có phải xoá không" | Đọc giao diện |
| Thông báo sạch nói quá | Thay bằng "Máy không bắt được chỗ nào. Máy chỉ kiểm thể thức, viện dẫn, chỗ trống, ngày và số liệu lạ; không kiểm nội dung có đúng sự việc không" | |
| Thay trích yếu công văn làm mất "Kính gửi:" khi chữ này dính cuối dòng V/v (bản quét hai cột) | Giữ phần từ "Kính gửi" trở đi | `thu_rang_k3mp.py` |
| Cờ thời điểm hiện mã thô "cap_huyen" | Thêm tên đọc được | |

Đo cờ mới trên 153 bản nháp m12 của mô hình:

- **Máy tự thêm:** 164 cờ, trong đó 147 cờ (90%) gắn vào dữ kiện không có trong văn bản thật, 17 cờ gắn vào dữ kiện có trong văn bản thật (đúng nhưng đầu vào không có).
- **Chỗ trống:** gắn cho 152/153 bản. Bản nháp của mô hình gần như luôn để "…" ở chỗ không biết. Cờ này đúng, nhưng nó cho thấy bản nháp hiếm khi dùng được ngay.

Chạy cùng hai cờ Chỗ trống và Chưa xong trên chính 153 văn bản thật, máy báo nhầm 29 lần Chỗ trống (rác OCR dạng "......", và tên đã che [HỌ TÊN] trong kho) và 14 lần Chưa xong (văn bản thật mất phần cuối do OCR).

`sach` trong nhật ký vẫn chỉ tính bốn nhóm cờ của bộ kiểm trung thực, để trùng đường chấm VBHC-Bench (K1). Trường mới `sach_ca_noi_dung` tính cả ba cờ mới. Các kiểm K1 (phần máy chứa), K2 (mô hình giả) và K3 (bộ tổng hợp) đều đạt sau khi sửa.

## Chưa sửa ở QĐ-27 (mục 1–4 đã làm ở QĐ-28, xem DECISIONS.md)

1. **Ô Từ văn bản cũ không đọc được bản quét.** Rác OCR làm hỏng dòng số và ngày (§, Š, Ï), nên máy không thay được phần đầu ở khoảng một nửa số việc của N1, N3, N4. Cần một bước dọn OCR trước khi thay.
2. **Cờ ngày cũ vừa sót vừa nhiễu.** Cờ bắt cả ngày ban hành của luật và ngày đã có trong trích yếu mới, nhưng lại sót ngày viết méo. Cờ chưa bắt được tên doanh nghiệp, diện tích, người chủ trì, số thứ tự phiên họp của việc cũ còn sót trong thân bài.
3. **Cơ quan và địa danh đã đổi sau sắp xếp 2025** (N4 nêu): Sở TN&MT, Sở TT&TT, Cục Thuế, thành phố Thái Nguyên. Sổ bộ máy (`sot/bo_may.json`) mới có cấp bộ và tỉnh. Cũng chưa có cờ luật hết hiệu lực cho luật cấp Quốc hội ngoài chỉ mục.
4. **Ô Soạn nháp chỉ có năm trường, không có chỗ gõ ý chỉ đạo hay dán ghi chép cuộc họp.** Hai vai nói đây là điều kiện để họ quay lại dùng Soạn nháp. Đây là nhánh đầu vào "ý chỉ đạo" trong phương án QĐ-20, chưa làm.
5. Khối "Kính gửi" nhiều nơi nhận trong .docx còn dàn sai. Ghi chú của người soạn đặt sau khối ký bị đẩy sang cột người ký.

## Giới hạn

- Năm vai, người viết hồ sơ và bộ chấm đều là mô hình AI cùng họ với tác tử điều phối. Chúng không độc lập theo nghĩa người dùng thật. Vai có thể kỹ hơn hoặc dễ dãi hơn người thật, và không mệt.
- Thời gian là số vai tự ước. Mức sửa và "thiếu so với văn bản thật" là số đo tất định, nhưng văn bản thật có văn phong riêng mà hồ sơ không chứa đủ. Vì vậy "thiếu" không thể về 0 kể cả khi vai làm đúng.
- Máy chạy ở chế độ phát lại, không chạy mô hình trực tiếp. Bản nháp trùng từng byte với bản mô hình đã viết trên Mac, nhưng thời gian chờ là thời gian giả lập.
- 30 việc là cỡ mẫu nhỏ. Các tỷ lệ ở đây dùng để tìm lỗi, không dùng để ước hiệu quả.

## Tệp

- `k3mp/`: hồ sơ việc, vai, văn bản cũ, nhật ký máy (bản cuối, các bản nháp, cờ).
- `k3mp/phien/N1..N5/`: bản cuối từng việc, tệp .docx, `nhat_ky_vai.jsonl`, `tra_loi.md` (câu trả lời phỏng vấn của vai). Ảnh chụp và PDF không đưa lên kho.
- `ket_qua/k3mp/bang.{json,md}`: bảng số.
- Văn bản thật dùng để chấm không có trong kho. Có thể dựng lại từ `m12/dap_an.jsonl` theo mã việc.
