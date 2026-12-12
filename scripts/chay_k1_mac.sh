#!/bin/bash
# K1 Bàn soạn thảo: kiểm đường sản phẩm trùng đường chấm, trên Mac. Khoảng 1 giờ. Dán vào Terminal (thay <mã> bằng mã commit được gửi kèm):
#   curl -fsSL https://raw.githubusercontent.com/nclamvn/vbhc-benchmark/<mã>/scripts/chay_k1_mac.sh | bash
# Chạy lại cùng lệnh sẽ tiếp tục. Cắm sạc, tắt ứng dụng nặng. Bước kiểm tự chặn mọi kết nối ra ngoài (cổng C), nên Wi-Fi bật hay tắt đều được.
set -u
GOC="$HOME/Documents/vbhc-benchmark"; R="$HOME/Documents/vbhc-ketqua"; KQ="$R/k1"; mkdir -p "$KQ"
exec > >(tee -a "$KQ/nhat_ky.txt") 2>&1
echo "=== K1 bắt đầu $(date '+%F %T')"
git -C "$GOC" pull -q --ff-only || { echo "LỖI: git pull"; exit 1; }
cd "$GOC" || exit 1; source .venv/bin/activate
python3 -c "import mlx_lm, mlx.core as mx; print('mlx_lm', mlx_lm.__version__, '· mlx', mx.__version__)"
python3 ban_soan_thao/kiem_k1.py may_chua || { echo "=== phần không mô hình KHÔNG ĐẠT, dừng"; exit 2; }
echo "--- chuẩn bị (có mạng): bảo đảm mô hình gốc đủ trong máy; nếu thiếu tệp trọng số sẽ tải lại khoảng 4,6 GB"
MH=$(python3 ban_soan_thao/chuan_bi.py | tail -1) || { echo "=== LỖI chuẩn bị mô hình, dừng"; exit 1; }
[ -d "$MH" ] || { echo "=== LỖI: không có thư mục mô hình ($MH)"; exit 1; }
echo "--- kiểm (chặn mọi kết nối ra ngoài), nạp mô hình từ $MH"
for LAN in 1 2 3; do
  env -u MLX_MAX_OPS_PER_BUFFER -u MLX_MAX_MB_PER_BUFFER caffeinate -ims python3 ban_soan_thao/kiem_k1.py mac --ra "$KQ" --model "$MH"; MA=$?
  [ $MA = 0 ] || [ $MA = 2 ] || [ $MA = 3 ] && break
  echo "=== lần $LAN dừng giữa chừng (mã $MA), nghỉ 60 giây rồi tiếp"; sleep 60
done
case $MA in
  0) echo "=== K1 XONG $(date '+%F %T'): ĐẠT. Kết quả: $KQ/bang_k1.json";;
  2) echo "=== K1 XONG $(date '+%F %T'): KHÔNG ĐẠT. Kết quả: $KQ/bang_k1.json";;
  *) echo "=== K1 CHƯA CHẠY XONG $(date '+%F %T') (mã $MA). Gửi nhật ký $KQ/nhat_ky.txt";;
esac
