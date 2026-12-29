# Viết lại lời giao việc cho 30 văn bản hành chính (AI viết, mô phỏng, không phải người)

`nguon.jsonl` có 30 văn bản thật đã công bố, mỗi dòng một văn bản: id, loai, co_quan, so_ky_hieu, ngay, trich_yeu, van_ban_that.

Với mỗi văn bản, hãy đóng vai một người ở cơ quan hành chính (trưởng phòng, vụ phó, thư ký lãnh đạo, chuyên viên chuyển việc…) và viết LỜI GIAO VIỆC mà người ấy gửi cho người soạn, trước khi văn bản được soạn ra. Người soạn chỉ có lời giao việc này cùng loại văn bản, cơ quan, số, ngày và trích yếu, và phải soạn được văn bản đúng nội dung.

Yêu cầu:
1. Đủ ý: mọi nội dung chính của văn bản (ai làm gì, hạn nào, số liệu, số hiệu văn bản dẫn chiếu, nhận xét, đồng ý hay không) đều có trong lời giao việc, bằng lời của người giao, KHÔNG chép nguyên câu của văn bản. Không thêm nội dung văn bản không có.
2. Giống thật: người ở cơ quan viết cho nhau thế nào thì viết thế. Có lời dặn dành riêng cho người soạn (ai ký, gửi ai, viết dài hay ngắn, không có hạn thì nói không có hạn, đừng ghi gì…) lẫn với nội dung phải đưa vào văn bản. Lời dặn có thể nằm đầu, giữa hoặc cuối. Có chữ viết tắt mà cán bộ hay dùng. Có đề ngắn, có đề dài.
3. Đa dạng: 30 đề phải do nhiều kiểu người viết khác nhau. Tự nghĩ ra ít nhất 15 kiểu trình bày và giọng khác nhau, càng khác nhau càng tốt, nhưng phải là kiểu có thật ngoài đời. Không dùng một kiểu quá 3 lần. Không dùng khuôn chung cho nhiều đề.
4. Thông tin cá nhân: số điện thoại, email, số nhà, mã số cá nhân thì thay bằng [SỐ ĐIỆN THOẠI], [EMAIL], [SỐ NHÀ], [MÃ SỐ]. Tên lãnh đạo ký văn bản, lãnh đạo cho ý kiến là thông tin công khai, giữ nguyên.
5. Nếu văn bản không có người ký hoặc không rõ nơi nhận thì lời giao việc không nhắc.

Ghi ra `de.jsonl`, mỗi dòng: {"id", "loai", "co_quan", "so_ky_hieu", "ngay", "trich_yeu", "y_chi_dao"} với y_chi_dao là lời giao việc. Các trường khác chép nguyên từ nguồn.
Ghi thêm `kieu.jsonl`, mỗi dòng: {"id", "kieu": "một câu tả người viết và kiểu trình bày"}.
