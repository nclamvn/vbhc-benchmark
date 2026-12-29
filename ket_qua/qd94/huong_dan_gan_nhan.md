# Gán nhãn chuẩn cho bản ghi nhanh giao soạn văn bản (AI gán, mô phỏng, không phải người)

Mỗi đề là một bản ghi nhanh của người giao việc, đã cắt thành các mẩu đánh số. Với mỗi mẩu, chọn đúng một nhãn, hiểu theo nghĩa của câu chứ không theo từ khóa:

- D: lời dặn riêng cho người soạn, không được xuất hiện trong văn bản: nhờ soạn, chào hỏi, dặn cách viết, nhắc không có hạn, nhắc đừng ghi gì, ai ký, xong trình ai. "Soạn công văn gửi A, B về việc C" cũng là D.
- G: văn bản này gửi cho ai, nơi nhận, sao gửi (khi câu chỉ nói điều đó).
- H: thông tin buổi họp hoặc chuyến đi: ngày, nơi, ai chủ trì, ai dự. "Thông báo kết luận họp X, ngày …, ông Y chủ trì" là H.
- B: bối cảnh, căn cứ: văn bản nào gửi đến, ai đã báo cáo, góp ý, sự việc gì đã xảy ra, tình hình.
- V: nội dung lãnh đạo muốn nói: nhận xét, khen chê, kết luận, đồng ý hay không, yêu cầu, giao việc, thời hạn của việc.
- M: chỉ là tiêu đề của một nhóm hoặc lời dẫn vào nhóm, bản thân chưa thành ý.
- L: lẫn: một mẩu vừa có lời dặn (D, G) vừa có nội dung phải vào văn bản (H, B, V) mà không nằm ở mẩu khác.

Rồi chép các thông tin sau ĐÚNG CHỮ trong bản ghi (không viết đủ chữ tắt, không sửa), không có thì để rỗng:
- GUI: danh sách nơi văn bản gửi tới (Kính gửi). Thông báo thường không có Kính gửi: nơi nhận nào ghi trong bản ghi thì để ở NHAN.
- NHAN: danh sách nơi nhận thêm.
- KY: tên người ký như bản ghi viết (kể cả khi chỉ có tên gọi).
- YKIEN: lãnh đạo cho ý kiến hoặc kết luận.
- NGAY, NOI, DU: ngày họp, nơi họp, thành phần dự (chỉ với thông báo).

Ghi mỗi đề một dòng JSON:
{"id": "M12-0000", "nhan": "DDBVVG", "GUI": ["..."], "NHAN": ["..."], "KY": "...", "YKIEN": "...", "NGAY": "...", "NOI": "...", "DU": "..."}
"nhan" là chuỗi nhãn liền nhau, mỗi mẩu một chữ, đúng số mẩu của đề.
