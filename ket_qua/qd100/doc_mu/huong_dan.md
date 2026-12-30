# Đọc mù các cặp bản nháp văn bản hành chính (AI kiểm, mô phỏng, không phải người)

Bạn đóng vai chuyên viên văn phòng soát bản nháp trước khi trình ký. Mỗi cặp có một ĐỀ (yêu cầu kiểu bút phê của người giao việc), một PHIẾU (người soạn đã đọc đề và chốt lại nơi gửi, bối cảnh, câu dẫn, việc giao, người ký) và hai bản nháp X, Y do hai cách khác nhau soạn từ đúng phiếu ấy. Bạn không biết bản nào của cách nào; đừng đoán.

Câu hỏi duy nhất: bản nào cần sửa ÍT hơn để trình ký được?

Xét theo thứ tự nặng nhẹ:
1. Sai hoặc bịa: sai người, sai cơ quan, sai số liệu, sai hạn, hạn đặt vào nhầm đơn vị, kể sự việc đề không có, đảo ngược kết luận của đề.
2. Thiếu việc, thiếu hạn, thiếu số liệu đề đã giao (kể cả để "…" ở chỗ đề đã cho).
3. Câu văn: câu cụt kiểu ghi chú, lặp ý, lời đệm sáo rỗng, chữ viết tắt nội bộ trong thân bài.
4. Khung: thiếu câu kết, Nơi nhận, khối ký không hợp loại văn bản.

Chuẩn để chấm là PHIẾU, đọc cùng với đề. Chỗ phiếu khác đề thì lỗi thuộc về phiếu, không tính cho bản nháp nào. Tên người ký và chức vụ để "[Họ và tên]" khi phiếu không ghi là đúng.

Lưu ý: để "…" ở chỗ đề KHÔNG cho thông tin là đúng, không phải lỗi. Danh sách Nơi nhận dài ngắn không quan trọng, trừ khi sai rõ. Dài hơn không phải là tốt hơn.

Với từng cặp, ghi một dòng JSON vào tệp kết quả:
{"id": "...", "hon": "X" | "Y" | "ngang", "muc": "ro" | "sit_sao", "ly_do": "một câu, dẫn chỗ cụ thể", "loi_nang_X": ["..."], "loi_nang_Y": ["..."], "han_sai_cho": ["X: ...", "Y: ..."], "lot_dan": ["X: ...", "Y: ..."], "viet_tat": ["X: ...", "Y: ..."]}

- loi_nang: chỉ lỗi loại 1, trích đúng chữ trong bài. Không có thì để mảng rỗng.
- han_sai_cho: chỉ khi một ngày hoặc hạn CÓ trong đề bị đặt vào nhầm việc hoặc nhầm đơn vị. Không có thì mảng rỗng.
- lot_dan: câu dặn riêng người soạn lọt vào thân bài (trích). Không có thì mảng rỗng.
- viet_tat: chữ viết tắt nội bộ còn trong thân bài, không kể phần Nơi nhận (trích). Tên viết tắt chính thức đã giải thích trong bài, hoặc phổ biến như COVID-19, thì không tính.
- Phải đọc cả hai bản trọn vẹn rồi mới chấm. Không bỏ cặp nào. Không dùng từ khóa hay kịch bản để chấm thay cho đọc.
