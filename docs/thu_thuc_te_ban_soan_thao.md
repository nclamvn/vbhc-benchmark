# Thử thực tế Bàn soạn thảo bản 2 (mô hình thật, trên Mac)

## Mở
```
cd ~/Documents/vbhc-benchmark && git pull -q --ff-only && bash scripts/mo_ban_soan_thao.sh --nhat-ky
```
- Trình duyệt tự mở http://127.0.0.1:8765. Mọi thứ chạy trong máy, không gửi ra ngoài.
- Dừng bằng Ctrl+C trong Terminal.
- `--nhat-ky` ghi lại phiên làm việc (đầu vào, bản nháp, các cờ, bản chốt, mức sửa) vào `~/Library/Application Support/VBHC/ban_soan_thao/nhat_ky.jsonl`. Bỏ `--nhat-ky` thì không ghi gì.
- Không nên chạy song song với huấn luyện v8: cả hai cùng dùng GPU, nên cả hai sẽ chậm.

## Ba việc nên thử (lấy việc thật đang có trên bàn)
1. **Sửa từ văn bản cũ.**
   - Dán một văn bản cũ cùng loại, nhập số, ngày và trích yếu mới, rồi bấm "Làm trống phần thân, giữ khung" và viết nội dung mới.
   - Soát: phần đầu, Kính gửi, nơi nhận và khối ký có đúng thể thức không; tệp Word tải về có phải sửa lại gì không.
2. **Máy soạn bản nháp.**
   - Chọn loại (công văn, thông báo, quyết định cá biệt, công điện), nhập trích yếu và ý chỉ đạo như ghi chép thật.
   - Soát cột "Việc cần soát": cờ "Phải sửa" có đúng chỗ không, có chỗ sai nào mà máy không cờ không.
3. **Lấy thông tin vào sổ.** Dán một văn bản đến; kiểm số, ngày, loại và trích yếu máy điền.

## Ghi lại sau mỗi việc (một dòng là đủ)
- **Thời gian:** máy chạy hết bao lâu; anh sửa hết bao lâu.
- **Tệp Word:**
  - dùng được ngay;
  - phải sửa thể thức (ghi chỗ nào);
  - phải sửa nội dung.
- **Cờ báo nhầm:** cờ nào là báo nhầm. Bấm "Không phải lỗi" trên cờ đó, nhật ký sẽ ghi lại.
- **Lỗi máy không cờ:** chỗ sai mà máy không cờ. Đây là thông tin quý nhất.

Gửi lại tệp nhật ký, hoặc mấy dòng ghi chú này, cho Claude để tổng hợp.
Ghi chú: nhật ký có thể chứa nội dung văn bản thật, nên che thông tin nhạy cảm trước khi gửi nếu cần.
