#!/bin/bash
# M11: VBHC v1 8B (bộ tinh chỉnh v6 đã công bố) với chỉ mục viện dẫn mở rộng, trên 41 đề soạn và 20 văn bản mới nhất. Khoảng 40 phút.
# Dán vào Terminal (thay <mã> bằng mã commit được gửi):
#   curl -fsSL https://raw.githubusercontent.com/nclamvn/vbhc-benchmark/<mã>/scripts/chay_m11_mac.sh | bash
# Chạy lại cùng lệnh sẽ tiếp tục từ chỗ dừng. Cắm sạc, mở nắp, tắt ứng dụng nặng (Google Drive, sao lưu Time Machine nếu được).
# Mốc so sánh đã có sẵn trong kho (ket_qua/m9/p20_v6_sot11.jsonl, moi_v6.jsonl): cùng mô hình, cùng khối bộ máy v1.1, chỉ khác bộ tra cứu.
set -u
GOC="$HOME/Documents/vbhc-benchmark"; R="$HOME/Documents/vbhc-ketqua"; KQ="$R/m11"; mkdir -p "$KQ"
exec > >(tee -a "$KQ/nhat_ky.txt") 2>&1
echo "=== M11 bắt đầu $(date '+%F %T')"
git -C "$GOC" pull -q --ff-only || { echo "LỖI: git pull"; exit 1; }
cd "$GOC" || exit 1; source .venv/bin/activate
AD="$GOC/mo_hinh/vbhc_v1_8b"; QW="mlx-community/Qwen3-8B-4bit"
( cd "$AD" && shasum -a 256 -c SHA256SUMS ) || { echo "LỖI: bộ tinh chỉnh không khớp mã băm"; exit 1; }
python3 -c "import sys;sys.path.insert(0,'scripts');import tra_cuu as t,os;os.environ['VBHC_TRA_CUU']='m11';tc=t.tao();print('chỉ mục mở rộng:',len(tc.I2),'văn bản')" || { echo "LỖI: không nạp được chỉ mục mở rộng"; exit 1; }
P="--nhiem-vu T1 --phat-lap 1.1 --cua-so-lap 64 --chan-lap-khoi --tra-cuu"
chay() { [ -s "$KQ/$1" ] && [ "$(wc -l < "$KQ/$1")" -ge "$2" ] && { echo "đã có $1"; return; }; shift 2; caffeinate -ims env -u MLX_MAX_OPS_PER_BUFFER -u MLX_MAX_MB_PER_BUFFER "$@"; }
chay p20_v6_m11.jsonl 41 VBHC_SOT_BAN=v1.1 VBHC_TRA_CUU=m11 python3 scripts/chay_mlx.py --model "$QW" --adapter "$AD" --ra "$KQ/p20_v6_m11.jsonl" $P
chay moi_v6_m11.jsonl 20 VBHC_SOT_BAN=v1.1 VBHC_TRA_CUU=m11 python3 scripts/chay_mlx.py --model "$QW" --adapter "$AD" --de m9/de_moi.jsonl --ra "$KQ/moi_v6_m11.jsonl" $P
mkdir -p "$GOC/ket_qua/m11" && cp "$KQ"/p20_v6_m11.jsonl "$KQ"/moi_v6_m11.jsonl "$KQ/nhat_ky.txt" "$GOC/ket_qua/m11/"
echo "=== M11 XONG $(date '+%F %T'). Kết quả đã chép vào ket_qua/m11 trong thư mục repo. Báo Claude: \"m11 xong\"."
