#!/bin/bash
# QĐ-79 · Đo 14B gốc (chưa huấn luyện) trên 600 đề thừa kế có gài. Chỉ đo, không huấn luyện. Chạy SAU khi B9 xong.
#   curl -fsSL https://raw.githubusercontent.com/nclamvn/vbhc-benchmark/main/scripts/do_m25_mac.sh | bash
# Đóng trợ lý trước khi chạy. Ngắt giữa chừng thì dán lại lệnh để làm tiếp.
set -u
GOC="${GOC:-$HOME/Documents/vbhc-benchmark}"; KQ="$HOME/Documents/vbhc-ketqua/m25"; MH="${MH:-mlx-community/Qwen3-14B-4bit}"
if pgrep -f 'tro_ly/may_chu.py|chay_14b_lan3|mlx_lm.*lora|train_lora' >/dev/null 2>&1; then echo "=== CHƯA CHẠY: trợ lý hoặc một lượt huấn luyện đang mở. Đợi xong hoặc đóng lại rồi dán lại lệnh."; exit 1; fi
cd "$GOC" && git pull -q --ff-only </dev/null && source .venv/bin/activate || { echo "=== DỪNG: không cập nhật được $GOC"; exit 1; }
mkdir -p "$KQ"; exec > >(tee -a "$KQ/nhat_ky.txt") 2>&1; echo "=== ĐO M25 bắt đầu $(date '+%F %T')"
python3 scripts/m25_du_lieu.py >/dev/null && python3 scripts/m25_kiem.py | tail -1 || { echo "=== DỪNG: bộ đề dựng lại không khớp"; exit 1; }
caffeinate -i python3 scripts/m25_cham.py mlx "$MH" "$KQ/14b_goc.jsonl" || { echo "=== DỪNG VÌ LỖI. Dán lại lệnh để làm tiếp."; exit 1; }
for p in giau hoc kiem; do python3 scripts/m25_cham.py cham "m25/$p.jsonl" "$KQ/14b_goc.jsonl" "$KQ/14b_goc_$p.json" >/dev/null; done
python3 -c "import json;[print(p, json.load(open('$KQ/14b_goc_'+p+'.json'))['cap_dat']) for p in ('giau','hoc','kiem')]"; echo "=== ĐO M25 XONG $(date '+%F %T')"
