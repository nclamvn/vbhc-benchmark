#!/bin/bash
# QĐ-79 · Đo 14B gốc (chưa huấn luyện) trên 600 đề thừa kế có gài. Chỉ đo, không huấn luyện. Chạy SAU khi B9 xong.
#   curl -fsSL https://raw.githubusercontent.com/nclamvn/vbhc-benchmark/main/scripts/do_m25_mac.sh | bash
# Đóng trợ lý trước khi chạy. Ngắt giữa chừng thì dán lại lệnh để làm tiếp.
set -u
GOC="${GOC:-$HOME/Documents/vbhc-benchmark}"; KQ="$HOME/Documents/vbhc-ketqua/m25"; MH="${MH:-mlx-community/Qwen3-14B-4bit}"
if pgrep -f 'tro_ly/may_chu.py|chay_14b_lan3|mlx_lm.*lora|train_lora' >/dev/null 2>&1; then echo "=== CHƯA CHẠY: trợ lý hoặc một lượt huấn luyện đang mở. Đợi xong hoặc đóng lại rồi dán lại lệnh."; exit 1; fi
mkdir -p "$KQ"; exec > >(tee -a "$KQ/nhat_ky.txt") 2>&1; echo "=== ĐO M25 bắt đầu $(date '+%F %T')"
dung () { echo "=== DỪNG: $1. Không mất gì, dán lại lệnh để làm tiếp hoặc báo Claude."; exit 1; }
cd "$GOC" || dung "không thấy $GOC"
# tệp số đo do lượt trước ghi trên máy này, nay bản chính thức đã có trên kho mã: cất sang vbhc-ketqua/cat_truoc_khi_pull rồi mới cập nhật
git fetch -q origin main </dev/null || dung "không tải được bản mới từ GitHub, kiểm tra mạng"
C="$HOME/Documents/vbhc-ketqua/cat_truoc_khi_pull/$(date '+%Y%m%d_%H%M%S')"
{ git -c core.quotepath=off diff --name-only HEAD; git -c core.quotepath=off ls-files --others --exclude-standard; } | grep -E '^(ket_qua|m[0-9]+)/' | sort -u | while IFS= read -r x; do
  git cat-file -e "origin/main:$x" 2>/dev/null || continue
  mkdir -p "$C/$(dirname "$x")"
  if git ls-files --error-unmatch "$x" >/dev/null 2>&1; then cp "$x" "$C/$x" && git checkout -q HEAD -- "$x"; else mv "$x" "$C/$x"; fi
  echo "đã cất bản trên máy của $x"
done
git pull -q --ff-only </dev/null || dung "git pull không được"
source .venv/bin/activate || dung "thiếu .venv"
if command -v pmset >/dev/null && pmset -g batt | head -1 | grep -q "Battery Power"; then dung "máy đang chạy bằng pin, cắm sạc rồi dán lại lệnh"; fi
HF_HUB_OFFLINE=1 python3 -c "from mlx_lm.utils import hf_repo_to_path as h; h('$MH')" </dev/null >/dev/null 2>&1 && export HF_HUB_OFFLINE=1
python3 scripts/m25_du_lieu.py >/dev/null && python3 scripts/m25_kiem.py | tail -1; [ "${PIPESTATUS[0]}" = 0 ] || dung "bộ đề dựng lại không khớp"
caffeinate -ims python3 scripts/m25_cham.py mlx "$MH" "$KQ/14b_goc.jsonl" || dung "lỗi khi hỏi mô hình"
for p in giau hoc kiem; do python3 scripts/m25_cham.py cham "m25/$p.jsonl" "$KQ/14b_goc.jsonl" "$KQ/14b_goc_$p.json" >/dev/null; done
python3 -c "import json;[print(p, json.load(open('$KQ/14b_goc_'+p+'.json'))['cap_dat']) for p in ('giau','hoc','kiem')]"; echo "=== ĐO M25 XONG $(date '+%F %T'). Báo Claude: \"đo m25 xong\"."
