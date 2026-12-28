#!/bin/bash
# QĐ-80 · Thử phần sửa "quyết định mất các điều" với mô hình thật: 13 đề quyết định, bản v1.1 (8B) rồi B9 (14B). Không huấn luyện gì.
#   curl -fsSL https://raw.githubusercontent.com/nclamvn/vbhc-benchmark/main/scripts/thu_phan_ket_mac.sh | bash
# Đóng trợ lý trước khi chạy. Ngắt giữa chừng thì dán lại lệnh để làm tiếp.
set -u
GOC="${GOC:-$HOME/Documents/vbhc-benchmark}"; R="${R:-$HOME/Documents/vbhc-ketqua}"; KQ="$R/qd80_lan2"
if pgrep -f 'tro_ly/may_chu.py|mlx_lm.*lora|train_lora|scripts/chay_mlx.py|m25_cham.py' >/dev/null 2>&1; then echo "=== CHƯA CHẠY: trợ lý hoặc một lượt chạy khác đang mở. Đóng lại rồi dán lại lệnh."; exit 1; fi
mkdir -p "$KQ"; exec > >(tee -a "$KQ/nhat_ky.txt") 2>&1; echo "=== THỬ PHẦN KẾT bắt đầu $(date '+%F %T')"
dung () { echo "=== DỪNG: $1. Không mất gì, dán lại lệnh để làm tiếp hoặc báo Claude."; exit 1; }
cd "$GOC" || dung "không thấy $GOC"
if [ -z "${THU:-}" ]; then
  git fetch -q origin main </dev/null || dung "không tải được bản mới từ GitHub, kiểm tra mạng"
  C="$R/cat_truoc_khi_pull/$(date '+%Y%m%d_%H%M%S')"
  { git -c core.quotepath=off diff --name-only HEAD; git -c core.quotepath=off ls-files --others --exclude-standard; } | grep -E '^(ket_qua|m[0-9]+)/' | sort -u | while IFS= read -r x; do
    git cat-file -e "origin/main:$x" 2>/dev/null || continue
    mkdir -p "$C/$(dirname "$x")"
    if git ls-files --error-unmatch "$x" >/dev/null 2>&1; then cp "$x" "$C/$x" && git checkout -q HEAD -- "$x"; else mv "$x" "$C/$x"; fi
  done
  git pull -q --ff-only </dev/null || dung "git pull không được"
  source .venv/bin/activate || dung "thiếu .venv"
fi
export HF_HUB_OFFLINE=1; CAF=""; command -v caffeinate >/dev/null && CAF="caffeinate -ims"
thu () { [ -f "$3/adapters.safetensors" ] || dung "thiếu phần huấn luyện ở $3"; echo "--- $1"; $CAF python3 scripts/thu_phan_ket.py --model "$2" --adapter "$3" --ra "$KQ/$1.jsonl" </dev/null || dung "lỗi khi chạy $1"; }
thu v1.1_8b "mlx-community/Qwen3-8B-4bit" "$R/qd62/tot_nhat_B1_8b_l13"
thu B9_14b "mlx-community/Qwen3-14B-4bit" "$R/m24_14b/tot_nhat"
echo "=== THỬ PHẦN KẾT XONG $(date '+%F %T'). Báo Claude: \"thử phần kết xong\"."
