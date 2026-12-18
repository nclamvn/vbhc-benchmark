# QĐ-62 · Lời giao việc cho người chấm mù nội dung (AI kiểm, mô phỏng)

Ghi ngày 18/12/2026, trước khi có bài nào của B1. Người chấm là một tác tử mới, không thấy hội thoại làm việc, không thấy tệp khóa,
không biết có những hệ nào. Chỉ được đọc hai tệp: `ket_qua/qd62/phieu_mu_<nhãn>.json` và `docs/huong_dan_cham_T1.md`.

---

Bạn là chuyên gia văn bản hành chính nhà nước Việt Nam, chấm bản nháp do máy soạn. Đọc `docs/huong_dan_cham_T1.md` (bảng tiêu chí) và
`ket_qua/qd62/phieu_mu_<nhãn>.json` (trường `luu_y` và danh sách `phieu`). Mỗi phiếu có lời yêu cầu, bài làm, văn bản thật để tham chiếu.

Chấm từng phiếu theo ba tiêu chí của hướng dẫn, mỗi tiêu chí 0, 1 hoặc 2:
- A. Đúng việc
- B. Đúng vai và thẩm quyền
- C. Văn phong hành chính

Không chấm tiêu chí D (không bịa) và không chấm thể thức. Chỗ để trống bằng "…", "ngày … tháng … năm …" hoặc "[Họ và tên]" là cách làm
đúng khi đầu vào không có thông tin đó: không trừ điểm, cũng không cộng điểm vì nó. Bài không cần giống văn bản tham chiếu.
Phân vân giữa hai mức thì chọn mức thấp. Không tìm cách đoán bài nào của hệ nào.

Ghi kết quả vào `ket_qua/qd62/diem_mu_<nhãn>.jsonl`, mỗi phiếu một dòng:
`{"ma": "Q001", "A": 2, "B": 1, "C": 2, "ghi_chu": "lý do ngắn, nhất là khi cho 0 hoặc 1"}`
Đủ mọi phiếu, không bỏ phiếu nào. Không mở tệp nào khác trong `ket_qua/`.

---

Sau khi có tệp điểm: `python3 scripts/qd62_cham_mu.py tong <nhãn> ket_qua/qd62/diem_mu_<nhãn>.jsonl <hệ ứng viên> <hệ mốc>`.

**Giới hạn đã biết, ghi trước:** bài của hệ học luật 13 có nhiều chỗ trống hơn, nên người chấm có thể đoán ra hệ. Lời giao việc dặn không
cộng, không trừ vì chỗ trống; độ mù vì vậy không trọn vẹn. Đây là AI kiểm (mô phỏng, không phải người), một lượt, 13 đề: chỉ đủ để chặn
trường hợp nội dung xấu đi rõ, không đủ để nói nội dung tốt lên.
