#!/bin/bash
# M14 đợt 2 (QĐ-31) trên Mac, khoảng 15 phút. Dán vào Terminal (thay <mã> bằng mã commit được gửi):
#   curl -fsSL https://raw.githubusercontent.com/nclamvn/vbhc-benchmark/<mã>/scripts/chay_m14b_mac.sh | bash
#   1. Phép thử không mô hình
#   2. Viết tiếp phần cuối có dấu "./." (kt2) trên tập chọn và 30 việc có ý chỉ đạo
#   3. Tập kiểm (76 đề chẵn, chưa dùng): kt và kt2, để xác nhận cổng
#   4. Chấm, tự đẩy kết quả lên kho
set -u
GOC="$HOME/Documents/vbhc-benchmark"; R="$HOME/Documents/vbhc-ketqua"; KQ="$R/m14"; mkdir -p "$KQ"
exec > >(tee -a "$KQ/nhat_ky_dot2.txt") 2>&1
echo "=== M14 đợt 2 bắt đầu $(date '+%F %T')"
cd "$GOC" || exit 1
git pull -q --rebase --autostash || { echo "LỖI: git pull"; exit 1; }
source .venv/bin/activate
AD="$GOC/mo_hinh/vbhc_v1_8b"; QW="mlx-community/Qwen3-8B-4bit"
( cd "$AD" && shasum -a 256 -c SHA256SUMS >/dev/null ) || { echo "LỖI: bộ tinh chỉnh không khớp mã băm"; exit 1; }
python3 ban_soan_thao/kiem_k2.py gia >/dev/null && python3 scripts/thu/thu_rang_k3mp.py || { echo "=== phép thử KHÔNG ĐẠT, dừng"; exit 2; }
for TC in "chon kt2" "ycd kt2" "kiem kt,kt2"; do
  set -- $TC; echo "--- tập $1: $2"
  caffeinate -ims env -u MLX_MAX_OPS_PER_BUFFER -u MLX_MAX_MB_PER_BUFFER VBHC_SOT_BAN=v1.1 VBHC_TRA_CUU=m11 \
    python3 scripts/m14_suy_luan.py chay --tap $1 --cach $2 --model "$QW" --adapter "$AD"
done
python3 scripts/m14_suy_luan.py cham
cp "$KQ/nhat_ky_dot2.txt" ket_qua/m14/nhat_ky_mac_dot2.txt
git add ket_qua/m14
if git diff --cached --quiet; then echo "không có gì mới để đẩy"
else
  git commit -q -m "Kết quả Mac M14 đợt 2: viết tiếp phần cuối trên tập kiểm

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01Wgm7gTAxD8TjLXNDhpDtjq" && git pull -q --rebase --autostash && git push -q && echo "đã đẩy kết quả lên kho" \
  || echo "CHƯA ĐẨY ĐƯỢC. Báo Claude: \"M14 đợt 2 xong, chưa đẩy được\"."
fi
echo "=== M14 đợt 2 XONG $(date '+%F %T'). Báo Claude: \"M14 đợt 2 xong\"."
