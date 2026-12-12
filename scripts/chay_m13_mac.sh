#!/bin/bash
# M13 (QĐ-28) trên Mac, khoảng 40 phút. Dán vào Terminal (thay <mã> bằng mã commit được gửi):
#   curl -fsSL https://raw.githubusercontent.com/nclamvn/vbhc-benchmark/<mã>/scripts/chay_m13_mac.sh | bash
# Chạy lại cùng lệnh sẽ tiếp tục từ chỗ dừng. Cắm sạc, mở nắp.
#   1. K2 không mô hình (kiểm bàn soạn thảo sau các sửa QĐ-28)                         ~1 phút
#   2. VBHC v1 8B soạn 30 việc K3, mỗi việc hai lần: không và có ý chỉ đạo             ~40 phút
#   3. Chấm theo cổng đặt trước, tự đẩy kết quả lên kho
set -u
GOC="$HOME/Documents/vbhc-benchmark"; R="$HOME/Documents/vbhc-ketqua"; KQ="$R/m13"; mkdir -p "$KQ"
exec > >(tee -a "$KQ/nhat_ky.txt") 2>&1
echo "=== M13 bắt đầu $(date '+%F %T')"
cd "$GOC" || exit 1
git pull -q --rebase --autostash || { echo "LỖI: git pull"; exit 1; }
source .venv/bin/activate
AD="$GOC/mo_hinh/vbhc_v1_8b"; QW="mlx-community/Qwen3-8B-4bit"
( cd "$AD" && shasum -a 256 -c SHA256SUMS >/dev/null ) || { echo "LỖI: bộ tinh chỉnh không khớp mã băm"; exit 1; }
echo "--- 1. K2 không mô hình"
python3 ban_soan_thao/kiem_k2.py gia || { echo "=== K2 không mô hình KHÔNG ĐẠT, dừng"; exit 2; }
python3 scripts/thu/thu_rang_k3mp.py || { echo "=== phép thử QĐ-27/28 KHÔNG ĐẠT, dừng"; exit 2; }
echo "--- 2. Soạn 30 việc, không và có ý chỉ đạo"
mkdir -p ket_qua/m13
[ -s ket_qua/m13/y_chi_dao_v6.jsonl ] || cp "$KQ/y_chi_dao_v6.jsonl" ket_qua/m13/ 2>/dev/null
caffeinate -ims env -u MLX_MAX_OPS_PER_BUFFER -u MLX_MAX_MB_PER_BUFFER VBHC_SOT_BAN=v1.1 VBHC_TRA_CUU=m11 \
  python3 scripts/m13_y_chi_dao.py chay --model "$QW" --adapter "$AD"
cp ket_qua/m13/y_chi_dao_v6.jsonl "$KQ/" 2>/dev/null
echo "--- 3. Chấm và đẩy kết quả"
python3 scripts/m13_y_chi_dao.py cham
cp "$KQ/nhat_ky.txt" ket_qua/m13/nhat_ky_mac.txt
git add ket_qua/m13/y_chi_dao_v6.jsonl ket_qua/m13/bang.json ket_qua/m13/bang.md ket_qua/m13/nhat_ky_mac.txt 2>/dev/null
if git diff --cached --quiet; then echo "không có gì mới để đẩy"
else
  git commit -q -m "Kết quả Mac M13: ô ý chỉ đạo trên 30 việc K3 mô phỏng

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01Wgm7gTAxD8TjLXNDhpDtjq" && git pull -q --rebase --autostash && git push -q && echo "đã đẩy kết quả lên kho" \
  || echo "CHƯA ĐẨY ĐƯỢC. Kết quả vẫn nằm trong $GOC/ket_qua/m13. Báo Claude: \"M13 xong, chưa đẩy được\"."
fi
echo "=== M13 XONG $(date '+%F %T'). Báo Claude: \"M13 xong\"."
