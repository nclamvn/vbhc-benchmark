#!/bin/bash
# M10.0: đo suy luận v6 (nạp prompt, sinh) và so chạy đơn với chạy theo lô 4, lô 8. Khoảng 1 đến 1,5 giờ. Dán vào Terminal:
#   curl -fsSL https://raw.githubusercontent.com/nclamvn/vbhc-benchmark/main/scripts/chay_m10_mac.sh | bash
# Chạy lại cùng lệnh sẽ tiếp tục. Cắm sạc, tắt ứng dụng nặng.
set -u
GOC="$HOME/Documents/vbhc-benchmark"; R="$HOME/Documents/vbhc-ketqua"; KQ="$R/m10"; mkdir -p "$KQ"
exec > >(tee -a "$KQ/nhat_ky.txt") 2>&1
echo "=== M10.0 bắt đầu $(date '+%F %T')"
git -C "$GOC" pull -q --ff-only || { echo "LỖI: git pull"; exit 1; }
cd "$GOC" || exit 1; source .venv/bin/activate
export MLX_MAX_OPS_PER_BUFFER=${MLX_MAX_OPS_PER_BUFFER:-2} MLX_MAX_MB_PER_BUFFER=${MLX_MAX_MB_PER_BUFFER:-256}
QW="mlx-community/Qwen3-8B-4bit"; V6="$R/m7b/tot_nhat_v6"
for CD in don lo4 lo8; do
  for LAN in 1 2 3; do
    caffeinate -ims python3 scripts/m10_do.py chay $CD --model "$QW" --adapter "$V6" --ra "$KQ" && break
    echo "=== $CD lần $LAN lỗi, nghỉ 60 giây rồi tiếp"; sleep 60
    [ $LAN = 3 ] && echo "=== $CD lỗi 3 lần, bỏ qua chế độ này"
  done
done
python3 scripts/m10_do.py so "$KQ"
echo "=== M10.0 XONG $(date '+%F %T'). Kết quả ở $KQ"
