#!/bin/bash
# M15 (QĐ-35) trên Mac, khoảng 45 phút. Dán vào Terminal (thay <mã> bằng mã commit được gửi):
#   curl -fsSL https://raw.githubusercontent.com/nclamvn/vbhc-benchmark/<mã>/scripts/chay_m15_mac.sh | bash
# Chạy lại cùng lệnh sẽ tiếp tục từ chỗ dừng. Cắm sạc, mở nắp. Có thể chạy qua đêm.
#   1. K2 không mô hình và phép thử                                                              ~1 phút
#   2. K2 mô hình thật: đường mặc định mới (viết tiếp phần cuối, QĐ-32) vẫn khớp tệp công bố       ~6 phút
#   3. M15: 25 việc có khung văn bản cũ × 2 cách (khung đầu; khung đầu + văn bản mẫu)              ~35 phút
#   4. Chấm theo cổng đặt trước, tự đẩy kết quả lên kho
set -u
GOC="$HOME/Documents/vbhc-benchmark"; R="$HOME/Documents/vbhc-ketqua"; KQ="$R/m15"; mkdir -p "$KQ"
exec > >(tee -a "$KQ/nhat_ky.txt") 2>&1
echo "=== M15 bắt đầu $(date '+%F %T')"
cd "$GOC" || exit 1
git pull -q --rebase --autostash || { echo "LỖI: git pull"; exit 1; }
source .venv/bin/activate
AD="$GOC/mo_hinh/vbhc_v1_8b"; QW="mlx-community/Qwen3-8B-4bit"
( cd "$AD" && shasum -a 256 -c SHA256SUMS >/dev/null ) || { echo "LỖI: bộ tinh chỉnh không khớp mã băm"; exit 1; }
echo "--- 1. K2 không mô hình và phép thử"
python3 ban_soan_thao/kiem_k2.py gia || { echo "=== K2 không mô hình KHÔNG ĐẠT, dừng"; exit 2; }
python3 scripts/thu/thu_rang_k3mp.py || { echo "=== phép thử KHÔNG ĐẠT, dừng"; exit 2; }
echo "--- 2. K2 mô hình thật"
if ! grep -q "=== K2 trên Mac: ĐẠT" "$KQ/nhat_ky.txt" 2>/dev/null; then   # lượt trước đã đạt thì bỏ qua
  MH=$(python3 ban_soan_thao/chuan_bi.py | tail -1) || { echo "=== LỖI chuẩn bị mô hình"; exit 1; }
  env -u MLX_MAX_OPS_PER_BUFFER -u MLX_MAX_MB_PER_BUFFER caffeinate -ims python3 ban_soan_thao/kiem_k2.py mac --model "$MH" --ra "$KQ/k2" --doi-chieu m11 \
    || { echo "=== K2 trên Mac KHÔNG ĐẠT: đường mặc định không khớp tệp công bố. Dừng, báo Claude."; exit 2; }
fi
mkdir -p ket_qua/m15 "$HOME/.vbhc_tam/m15"; T="$HOME/.vbhc_tam/m15/khung_v6.jsonl"
[ -s "$T" ] || { [ -s ket_qua/m15/khung_v6.jsonl ] && cp ket_qua/m15/khung_v6.jsonl "$T"; }
echo "--- 3. M15 (ghi tạm ngoài Documents: $T)"
caffeinate -ims env -u MLX_MAX_OPS_PER_BUFFER -u MLX_MAX_MB_PER_BUFFER VBHC_SOT_BAN=v1.1 VBHC_TRA_CUU=m11 VBHC_M15_RA="$T" \
  python3 scripts/m15_khung.py chay --model "$QW" --adapter "$AD" || { echo "=== M15 chạy lỗi, dừng. Báo Claude."; exit 2; }
cp "$T" ket_qua/m15/khung_v6.jsonl && cp "$T" "$KQ/" && echo "đã chép $(wc -l < ket_qua/m15/khung_v6.jsonl) dòng vào ket_qua/m15"
echo "--- 4. Chấm và đẩy kết quả"
python3 scripts/m15_khung.py cham
[ -f "$KQ/k2/bang_k2.json" ] && cp "$KQ/k2/bang_k2.json" ket_qua/m15/k2_mac.json
cp "$KQ/nhat_ky.txt" ket_qua/m15/nhat_ky_mac.txt
git add ket_qua/m15 2>/dev/null
if git diff --cached --quiet; then echo "không có gì mới để đẩy"
else
  git commit -q -m "Kết quả Mac M15: thân bài theo ý chỉ đạo trên khung văn bản cũ

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01Wgm7gTAxD8TjLXNDhpDtjq" && git pull -q --rebase --autostash && git push -q && echo "đã đẩy kết quả lên kho" \
  || echo "CHƯA ĐẨY ĐƯỢC. Kết quả vẫn nằm trong $GOC/ket_qua/m15. Báo Claude: \"M15 xong, chưa đẩy được\"."
fi
echo "=== M15 XONG $(date '+%F %T'). Báo Claude: \"M15 xong\"."
