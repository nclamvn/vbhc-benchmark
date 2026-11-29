#!/bin/bash
# M10.0b: 5 đề T1, chạy đơn có và không có MLX_MAX_OPS_PER_BUFFER. Khoảng 10 đến 15 phút. Dán vào Terminal:
#   curl -fsSL https://raw.githubusercontent.com/nclamvn/vbhc-benchmark/main/scripts/chay_m10b_mac.sh | bash
set -u
GOC="$HOME/Documents/vbhc-benchmark"; R="$HOME/Documents/vbhc-ketqua"; KQ="$R/m10b"; mkdir -p "$KQ"
exec > >(tee -a "$KQ/nhat_ky.txt") 2>&1
echo "=== M10.0b bắt đầu $(date '+%F %T')"
git -C "$GOC" pull -q --ff-only || { echo "LỖI: git pull"; exit 1; }
cd "$GOC" || exit 1; source .venv/bin/activate
QW="mlx-community/Qwen3-8B-4bit"; V6="$R/m7b/tot_nhat_v6"
echo "--- có biến (như M10.0)"
MLX_MAX_OPS_PER_BUFFER=2 MLX_MAX_MB_PER_BUFFER=256 caffeinate -ims python3 scripts/m10_do.py chay don --model "$QW" --adapter "$V6" --ra "$KQ/co" --so-bai 5 || echo "=== lượt có biến lỗi"
echo "--- không biến (mặc định của MLX)"
env -u MLX_MAX_OPS_PER_BUFFER -u MLX_MAX_MB_PER_BUFFER caffeinate -ims python3 scripts/m10_do.py chay don --model "$QW" --adapter "$V6" --ra "$KQ/khong" --so-bai 5 || echo "=== lượt không biến lỗi (có thể là lỗi GPU của macOS: ghi lại, đó cũng là kết quả)"
python3 scripts/m10b_so.py "$KQ"
echo "=== M10.0b XONG $(date '+%F %T')"
