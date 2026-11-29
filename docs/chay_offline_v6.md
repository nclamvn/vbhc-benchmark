# Chạy mô hình pilot v6 offline trên Mac

Mô hình: Qwen3-8B 4-bit + bộ tinh chỉnh v6, giao thức 2.1 (tra cứu căn cứ trong máy, điền số và ngày tất định). Không gửi văn bản ra ngoài.

## Cần có

- Mac Apple Silicon, từ 16 GB bộ nhớ (đo được đỉnh 6 GB khi chạy), khoảng 6 GB trống trên ổ đĩa.
- Thư mục bộ tinh chỉnh `tot_nhat_v6` (gồm `adapters.safetensors` và `adapter_config.json`). Tệp này chia sẻ riêng qua Drive, không có trong repo.

## Cài một lần (cần mạng)

```bash
git clone https://github.com/nclamvn/vbhc-benchmark && cd vbhc-benchmark
python3 -m venv .venv && source .venv/bin/activate
pip install -U "mlx-lm[train]"
python3 -c "from mlx_lm import load; load('mlx-community/Qwen3-8B-4bit')"   # tải mô hình gốc về máy, khoảng 4,6 GB
```

Đặt `tot_nhat_v6` vào `~/Documents/vbhc-ketqua/m7b/tot_nhat_v6`, hoặc trỏ tới chỗ khác bằng `--adapter`.

## Chạy (không cần mạng)

```bash
cd vbhc-benchmark && source .venv/bin/activate
export HF_HUB_OFFLINE=1
python3 scripts/thu_v6.py              # 3 đề mẫu có sẵn
python3 scripts/thu_v6.py --tu-nhap    # tự nhập loại văn bản, cơ quan, số ký hiệu, ngày, trích yếu
```

Kết quả lưu ở `~/Documents/vbhc-ketqua/thu_v6/`. Mỗi bài khoảng 30–60 giây.

Không đặt `MLX_MAX_OPS_PER_BUFFER` khi chạy: đo ở M10.0b, bỏ biến này nhanh hơn 1,37 lần và đầu ra không đổi.

## Dùng vào việc gì

- Soạn nháp văn bản đúng thể thức (85,4% bài sạch, 0,05 viện dẫn sai mỗi bài trên bộ đề). Người có thẩm quyền vẫn duyệt và ký.
- Trích số, ngày, cơ quan, trích yếu (99,5 điểm).
- Không dùng để tìm lỗi thể thức: luật viết tay `scripts/` làm tốt hơn (95,7 so với 31,9).
