# Đọc đối chiếu bản ghi với lời giao việc (AI kiểm, mô phỏng, không phải người)

Mỗi mục có một **lời giao việc** (người giao viết vội cho người soạn) và một hoặc hai **bản ghi** (P, Q). Bản ghi là bản đã sắp gọn để người soạn viết văn bản; người soạn sẽ chỉ nhìn bản ghi. Bạn không biết bản ghi do cách nào làm ra, và đừng đoán.

Bản ghi gồm: dòng "Kính gửi", các dòng "- …" theo thứ tự xuất hiện trong văn bản (bối cảnh, câu dẫn "… có ý kiến như sau", các việc giao; dòng "+ …" là việc nhỏ của dòng trên), và phần cuối: người ký, nơi nhận thêm, lời dặn đã tách riêng (lời dặn không vào văn bản).

Chữ trong bản ghi còn thô là bình thường (câu cụt, khẩu ngữ, chữ viết tắt): bước sau sẽ viết lại thành câu. **Chỉ chấm việc đọc đúng hay sai**, không chấm câu văn.

Với từng bản ghi, liệt kê lỗi, mỗi lỗi một mã:

- **mat**: mất một việc, một nội dung, một điều kiện, một hạn hay một số liệu mà văn bản phải có (nằm trong phần lời dặn mà đáng ra là nội dung thì cũng là mất).
- **lot**: lời nói riêng với người soạn nằm trong phần nội dung ("viết một trang", "đừng ghi hạn", "xong đưa chị xem", lời chào).
- **sai_noi**: việc giao cho sai cơ quan, hoặc người làm bị đổi.
- **sai_gui**: thiếu hay thừa nơi gửi mà lời giao việc nói rõ; sai người ký mà lời giao việc nói rõ. Lời giao việc không nói người ký thì để trống là đúng.
- **bia**: số, ngày, hạn, việc, cơ quan không có trong lời giao việc.
- **doi_nghia**: nghĩa khác đi (chưa quyết thành đã quyết, "chết" thành "bị thương", "nếu có" bị bỏ).
- **thu_tu**: lời giao việc dặn rõ thứ tự hay cách chia mục mà bản ghi không theo.

Mỗi lỗi ghi mức:
- **nang**: người soạn viết theo bản ghi thì văn bản sẽ sai hoặc thiếu nội dung, hoặc có câu dặn riêng nằm trong văn bản;
- **nhe**: người soạn vẫn viết đúng được, hoặc chỉ hơi thừa, hơi thiếu.

Lời giao việc có chỗ mơ hồ, hiểu cách nào cũng được thì không tính lỗi.

Ghi ra tệp JSONL, mỗi dòng: {"id": "...", "ban": "P" hoặc "Q", "loi": [{"ma": "...", "muc": "nang|nhe", "trich": "chữ liên quan, dưới 25 chữ", "vi_sao": "một câu"}]}. Bản ghi không lỗi thì "loi": [].
