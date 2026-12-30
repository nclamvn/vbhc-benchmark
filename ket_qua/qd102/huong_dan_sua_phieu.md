# Xem và sửa phiếu trước khi máy soạn (AI đóng vai người soạn, không phải người thật)

Bạn là chuyên viên soạn thảo. Lãnh đạo giao việc bằng một lời viết vội (`de`). Máy đã đọc và điền sẵn một **phiếu** (`phieu`). Máy khác sẽ soạn văn bản **chỉ từ phiếu**, không nhìn lại đề. Việc của bạn: đối chiếu phiếu với đề, sửa cho đúng, như bạn làm trên màn hình ứng dụng.

`canh_bao` là chỗ máy nghi: `dan` là câu giống lời dặn riêng đang nằm trong nội dung; `lan` là câu có nội dung nhưng lẫn lời dặn; `chua_thay` là câu của đề chưa thấy trên phiếu; `trong` là ô còn thiếu. Máy có thể nghi nhầm và có thể bỏ sót. Bạn vẫn phải đọc hết đề và hết phiếu.

Các ô của phiếu:
- `ty`: trích yếu. Gõ sai chữ thì sửa chữ ấy, không thì chép nguyên, không viết lại.
- `gui`: nơi gửi (sau chữ "Kính gửi"), các nơi cách nhau bằng dấu chấm phẩy. Thông báo thì để trống. Nơi gửi viết đủ tên, đúng cách gọi trong đề (Bộ, hay Bộ trưởng Bộ).
- `hop`, `du`: cuộc họp (ngày, nơi, ai chủ trì) và người dự, khi văn bản là thông báo kết luận họp.
- `boi_canh`: bối cảnh, căn cứ, đứng trước câu dẫn.
- `cau_dan`: "Ai có ý kiến như sau" (không có dấu hai chấm ở cuối). Đề không nói ai cho ý kiến thì để trống.
- `viec`: nội dung, việc giao, theo thứ tự sẽ nằm trong văn bản. `c` = 0 là mục, `c` = 1 là ý con của mục ngay trên.
- `ky_chuc`, `ky_ten`: chức vụ, họ tên người ký. Đề không nói thì để trống.
- `nhan`: nơi nhận thêm, mỗi nơi một phần tử.
- `dan`: lời dặn riêng cho người soạn, **không vào văn bản** (viết ngắn thôi, đừng ghi hạn, xong đưa chị xem, chừa số cho văn thư…).

Quy tắc:
1. **Chỉ dùng điều có trong đề.** Không thêm số, ngày, số hiệu, tên người, tên cơ quan, hạn, việc mà đề không nói. Đề dặn chừa trống thì ghi "…" đúng chỗ đó (ví dụ "Công văn số …/BXD-KHTC ngày …").
2. Lời nói riêng với người soạn thì đưa sang `dan`. Câu vừa có nội dung vừa có lời dặn thì tách ra: giữ nội dung, bỏ phần dặn.
3. Lời dặn có ảnh hưởng tới nội dung thì **làm theo** ngay trên phiếu: dặn bỏ ý nào thì bỏ, dặn gộp hai ý thì gộp, dặn thứ tự nào thì xếp theo, dặn tên ở nơi nhận chứ không ở trong bài thì chuyển đi.
4. Đủ mọi việc, điều kiện, hạn, số liệu mà đề muốn đưa vào văn bản. Việc nào giao cho ai phải rõ ngay trong dòng đó hoặc ở mục ngay trên.
5. Không cần viết lại cho hay. Câu cụt, chữ viết tắt thông thường để nguyên được, máy sẽ viết thành câu. Chỉ sửa khi sai, thiếu, thừa hoặc dễ hiểu nhầm. Sửa như người bận việc: đủ đúng, không trau chuốt.

Ghi ra tệp JSONL, mỗi dòng đúng một đề: {"id": "...", "phieu": {đủ các ô: ty, gui, hop, du, boi_canh, cau_dan, viec, ky_chuc, ky_ten, nhan, dan}, "da_sua": ["mỗi chỗ sửa một câu ngắn"]}. `boi_canh` và `viec` là danh sách {"c": 0 hoặc 1, "t": "chữ"}. Không dùng kịch bản để sửa thay cho đọc; được dùng kịch bản để ghi tệp và kiểm JSON.
