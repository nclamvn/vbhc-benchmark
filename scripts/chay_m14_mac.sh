#!/bin/bash
# M14 (QĐ-30) trên Mac, khoảng 3 giờ 30 phút. Dán vào Terminal (thay <mã> bằng mã commit được gửi):
#   curl -fsSL https://raw.githubusercontent.com/nclamvn/vbhc-benchmark/<mã>/scripts/chay_m14_mac.sh | bash
# Chạy lại cùng lệnh sẽ tiếp tục từ chỗ dừng. Cắm sạc, mở nắp. Có thể chạy qua đêm.
#   1. K2 không mô hình và phép thử                                                              ~1 phút
#   2. K2 mô hình thật: bản nháp mặc định vẫn trùng từng ký tự lượt M11 sau khi tách hàm sinh     ~6 phút
#   3. Tập chọn (77 đề m12): viết tiếp phần cuối, văn bản mẫu, ba ứng viên                       ~2 giờ 15 phút
#   4. 30 việc có ý chỉ đạo: cùng ba cách                                                         ~1 giờ
#   5. Chấm theo cổng đặt trước, tự đẩy kết quả lên kho
set -u
GOC="$HOME/Documents/vbhc-benchmark"; R="$HOME/Documents/vbhc-ketqua"; KQ="$R/m14"; mkdir -p "$KQ"
exec > >(tee -a "$KQ/nhat_ky.txt") 2>&1
echo "=== M14 bắt đầu $(date '+%F %T')"
cd "$GOC" || exit 1
git pull -q --rebase --autostash || { echo "LỖI: git pull"; exit 1; }
source .venv/bin/activate
AD="$GOC/mo_hinh/vbhc_v1_8b"; QW="mlx-community/Qwen3-8B-4bit"
( cd "$AD" && shasum -a 256 -c SHA256SUMS >/dev/null ) || { echo "LỖI: bộ tinh chỉnh không khớp mã băm"; exit 1; }
echo "--- 1. K2 không mô hình và phép thử"
python3 ban_soan_thao/kiem_k2.py gia || { echo "=== K2 không mô hình KHÔNG ĐẠT, dừng"; exit 2; }
python3 scripts/thu/thu_rang_k3mp.py || { echo "=== phép thử KHÔNG ĐẠT, dừng"; exit 2; }
echo "--- 2. K2 mô hình thật"
if ! grep -q "=== K2 trên Mac: ĐẠT" "$KQ/nhat_ky.txt" 2>/dev/null; then
  MH=$(python3 ban_soan_thao/chuan_bi.py | tail -1) || { echo "=== LỖI chuẩn bị mô hình"; exit 1; }
  env -u MLX_MAX_OPS_PER_BUFFER -u MLX_MAX_MB_PER_BUFFER caffeinate -ims python3 ban_soan_thao/kiem_k2.py mac --model "$MH" --ra "$KQ/k2" --doi-chieu m11 \
    || { echo "=== K2 trên Mac KHÔNG ĐẠT: bản nháp mặc định đã đổi sau khi tách hàm sinh. Dừng, báo Claude."; exit 2; }
fi
mkdir -p ket_qua/m14
[ -s ket_qua/m14/suy_luan_v6.jsonl ] || cp "$KQ/suy_luan_v6.jsonl" ket_qua/m14/ 2>/dev/null
for T in chon ycd; do
  echo "--- tập $T"
  caffeinate -ims env -u MLX_MAX_OPS_PER_BUFFER -u MLX_MAX_MB_PER_BUFFER VBHC_SOT_BAN=v1.1 VBHC_TRA_CUU=m11 \
    python3 scripts/m14_suy_luan.py chay --tap $T --cach kt,vd,n3 --model "$QW" --adapter "$AD"
  cp ket_qua/m14/suy_luan_v6.jsonl "$KQ/" 2>/dev/null
done
echo "--- 5. Chấm và đẩy kết quả"
python3 scripts/m14_suy_luan.py cham
[ -f "$KQ/k2/bang_k2.json" ] && cp "$KQ/k2/bang_k2.json" ket_qua/m14/k2_mac.json
cp "$KQ/nhat_ky.txt" ket_qua/m14/nhat_ky_mac.txt
git add ket_qua/m14 2>/dev/null
if git diff --cached --quiet; then echo "không có gì mới để đẩy"
else
  git commit -q -m "Kết quả Mac M14: suy luận v6 không học thêm (tập chọn và 30 việc có ý chỉ đạo)

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01Wgm7gTAxD8TjLXNDhpDtjq" && git pull -q --rebase --autostash && git push -q && echo "đã đẩy kết quả lên kho" \
  || echo "CHƯA ĐẨY ĐƯỢC. Kết quả vẫn nằm trong $GOC/ket_qua/m14. Báo Claude: \"M14 xong, chưa đẩy được\"."
fi
echo "=== M14 XONG $(date '+%F %T'). Báo Claude: \"M14 xong\"."
