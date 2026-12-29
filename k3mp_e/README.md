# Bộ kiểm lại trước khi đóng băng (QĐ-94, bước đọc bài)

Ba tệp đầu ghép lại từ các bộ đã có; hai tệp sau là đề mới:

- `de_luot19.jsonl` (24 đề, lượt 19): 14 đề của `k3mp_b` chưa từng chạy với cách đọc đề bằng mô hình; 10 đề của `k3mp_c`, `k3mp_d` mà phần mềm sửa nhiều sau khi đọc bài.
- `de_luot20.jsonl` (18 đề, lượt 20): 10 đề còn lại của `k3mp_b` (công văn, thông báo, công điện); 8 đề của lượt 19 có lỗi nặng, chạy lại để xem lỗi đã hết chưa.
- `de_luot21.jsonl` (24 đề, lượt 21): công văn, thông báo, công điện của bộ đầu tiên `k3mp`, chưa từng chạy với cách đọc đề bằng mô hình.
- `de_luot22.jsonl` (24 đề F, lượt 22, 32): **đề mới**, một AI khác viết từ 24 văn bản thật của kho học m16 (không có trong m12), không mở kho này, không biết phần mềm. Người sửa phần mềm không đọc đề trước khi chạy. B9 đã học các văn bản nguồn, nên bộ này chỉ dùng để tìm lỗi phần mềm, không dùng để so mô hình. Người viết báo 13 văn bản nguồn mất chữ do quét (F-01, 07, 08, 09, 14, 15, 16, 18, 19, 20, 22, 23) hoặc che tên (F-21).
- `de_luot34.jsonl` (24 đề H, lượt 34, 35): **đề mới**, một AI khác viết từ 24 văn bản khác của kho học m16, kiểu ghi khác bộ F, không mở kho này, không biết phần mềm. Dùng để chỉnh cách đọc đề của QĐ-96. Nguồn che nhiều số, ngày và tên nên lời giao việc có nhiều chỗ để trống "…" hoặc nói rõ là để trống.
- `de.jsonl` (**12 đề G, lượt 38: bộ quyết định của QĐ-96 và QĐ-97**), một AI khác viết từ 12 văn bản khác của kho học m16. Người sửa phần mềm chưa đọc đề nào trước khi chạy. SHA-256 `7cc5f1a359c4da67204256e5bf9ff706b78b14902e138e0e173346f6193d8207`. Phần mềm đóng băng trước khi đưa đề lên kho.
- `ca_hai_cach`: có tệp này thì `scripts/qd94_doc.py` đọc mỗi đề bằng cả hai cách.

Trừ 12 đề G, chỉ dùng để tìm lỗi phần mềm trước khi đóng băng. Không dùng để tuyên bố kết quả, không dùng để huấn luyện.
