#!/bin/bash
# Đợt 2 (QĐ-23) trên Mac, khoảng 2 giờ. Dán vào Terminal (thay <mã> bằng mã commit được gửi):
#   curl -fsSL https://raw.githubusercontent.com/nclamvn/vbhc-benchmark/<mã>/scripts/chay_m12_mac.sh | bash
# Chạy lại cùng lệnh sẽ tiếp tục từ chỗ dừng. Cắm sạc, mở nắp, tắt ứng dụng nặng (Google Drive, sao lưu Time Machine nếu được).
#   1. K2 không mô hình: nhật ký tắt mặc định, chỉ mục mở rộng, chữ hiện dần, văn bản cũ, xuất .docx            ~1 phút
#   2. K2 mô hình thật qua HTTP với cấu hình mới: 5 bản nháp trùng từng ký tự lượt M11, chữ hiện dần, 5 lần trích   ~6 phút
#   3. VBHC v1 8B trên bộ đề mở rộng 153 đề (m12), chỉ mục mở rộng                                                ~1 giờ 45 phút
#   4. Tự đẩy kết quả lên kho Git (gồm cả tệp đầu ra M11 còn nằm trên máy)
set -u
GOC="$HOME/Documents/vbhc-benchmark"; R="$HOME/Documents/vbhc-ketqua"; KQ="$R/m12"; mkdir -p "$KQ"
exec > >(tee -a "$KQ/nhat_ky.txt") 2>&1
echo "=== Đợt 2 bắt đầu $(date '+%F %T')"
cd "$GOC" || exit 1
git pull -q --rebase --autostash || { echo "LỖI: git pull"; exit 1; }
source .venv/bin/activate
AD="$GOC/mo_hinh/vbhc_v1_8b"; QW="mlx-community/Qwen3-8B-4bit"
( cd "$AD" && shasum -a 256 -c SHA256SUMS >/dev/null ) || { echo "LỖI: bộ tinh chỉnh không khớp mã băm"; exit 1; }
mkdir -p ket_qua/m11 ket_qua/m12
for f in p20_v6_m11.jsonl moi_v6_m11.jsonl; do [ -s "ket_qua/m11/$f" ] || cp "$R/m11/$f" "ket_qua/m11/$f" 2>/dev/null; done
[ -s ket_qua/m11/p20_v6_m11.jsonl ] || { echo "LỖI: thiếu ket_qua/m11/p20_v6_m11.jsonl (lượt M11)"; exit 1; }
echo "--- 1. K2 không mô hình"
python3 ban_soan_thao/kiem_k2.py gia || { echo "=== K2 không mô hình KHÔNG ĐẠT, dừng"; exit 2; }
echo "--- 2. K2 mô hình thật, cấu hình mới"
MH=$(python3 ban_soan_thao/chuan_bi.py | tail -1) || { echo "=== LỖI chuẩn bị mô hình"; exit 1; }
if ! grep -q "=== K2 trên Mac: ĐẠT" "$KQ/nhat_ky.txt" 2>/dev/null; then
  env -u MLX_MAX_OPS_PER_BUFFER -u MLX_MAX_MB_PER_BUFFER caffeinate -ims python3 ban_soan_thao/kiem_k2.py mac --model "$MH" --ra "$KQ/k2" --doi-chieu m11
  MA=$?; [ $MA -eq 0 ] || { echo "=== K2 trên Mac KHÔNG ĐẠT (mã $MA). Vẫn chạy tiếp bước 3; kết quả K2 ở $KQ/k2/bang_k2.json"; }
fi
echo "--- 3. Bộ đề mở rộng 153 đề"
P="--nhiem-vu T1 --phat-lap 1.1 --cua-so-lap 64 --chan-lap-khoi --tra-cuu"
N=$(wc -l < m12/de.jsonl)
if [ ! -s ket_qua/m12/p20_v6_m11.jsonl ] || [ "$(wc -l < ket_qua/m12/p20_v6_m11.jsonl)" -lt "$N" ]; then
  [ -s ket_qua/m12/p20_v6_m11.jsonl ] || cp "$KQ/p20_v6_m11.jsonl" ket_qua/m12/ 2>/dev/null
  caffeinate -ims env -u MLX_MAX_OPS_PER_BUFFER -u MLX_MAX_MB_PER_BUFFER VBHC_SOT_BAN=v1.1 VBHC_TRA_CUU=m11 \
    python3 scripts/chay_mlx.py --model "$QW" --adapter "$AD" --de m12/de.jsonl --ra ket_qua/m12/p20_v6_m11.jsonl $P
fi
cp ket_qua/m12/p20_v6_m11.jsonl "$KQ/" 2>/dev/null
echo "--- 4. Đẩy kết quả lên kho"
[ -f "$KQ/k2/bang_k2.json" ] && cp "$KQ/k2/bang_k2.json" ban_soan_thao/ket_qua_k2_mac_m11.json
cp "$KQ/nhat_ky.txt" ket_qua/m12/nhat_ky_mac.txt
git add ket_qua/m11/p20_v6_m11.jsonl ket_qua/m11/moi_v6_m11.jsonl ket_qua/m12/p20_v6_m11.jsonl ket_qua/m12/nhat_ky_mac.txt ban_soan_thao/ket_qua_k2_mac_m11.json 2>/dev/null
if git diff --cached --quiet; then echo "không có gì mới để đẩy"
else
  git commit -q -m "Kết quả Mac đợt 2: K2 cấu hình mới, M11 và M12 (tệp đầu ra)

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01Wgm7gTAxD8TjLXNDhpDtjq" && git pull -q --rebase --autostash && git push -q && echo "đã đẩy kết quả lên kho" \
  || echo "CHƯA ĐẨY ĐƯỢC. Kết quả vẫn nằm trong $GOC/ket_qua. Báo Claude: \"đợt 2 xong, chưa đẩy được\"."
fi
echo "=== Đợt 2 XONG $(date '+%F %T'). Báo Claude: \"đợt 2 xong\"."
