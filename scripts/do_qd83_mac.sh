#!/bin/bash
# QĐ-83 · Đo lần cuối đường soạn, bản đã chuẩn hóa yêu cầu: 30 đề có yêu cầu kiểu bút phê (B9 rồi v1.1), sau đó các đề bị cắt của v1.1 và B9. Chỉ soạn thử, không huấn luyện gì.
#   curl -fsSL https://raw.githubusercontent.com/nclamvn/vbhc-benchmark/main/scripts/do_qd83_mac.sh | bash
# Đóng trợ lý trước khi chạy. Ngắt giữa chừng thì dán lại lệnh để làm tiếp.
set -u
GOC="${GOC:-$HOME/Documents/vbhc-benchmark}"; R="${R:-$HOME/Documents/vbhc-ketqua}"; KQ="$R/qd83"
if pgrep -f 'tro_ly/may_chu.py|mlx_lm.*lora|train_lora|scripts/chay_mlx.py|m25_cham.py|thu_phan_ket.py|qd81_do.py' >/dev/null 2>&1; then echo "=== CHƯA CHẠY: trợ lý hoặc một lượt chạy khác đang mở. Đóng lại rồi dán lại lệnh."; exit 1; fi
mkdir -p "$KQ"; exec > >(tee -a "$KQ/nhat_ky.txt") 2>&1; echo "=== THỬ QĐ-83 bắt đầu $(date '+%F %T')"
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
thu () { # tên, mô hình gốc, phần huấn luyện, việc và tham số
  [ -f "$3/adapters.safetensors" ] || dung "thiếu phần huấn luyện ở $3"; local T="$1" M="$2" A="$3"; shift 3; echo "--- $T $(date '+%T')"
  $CAF python3 scripts/qd81_do.py "$@" --model "$M" --adapter "$A" --ra "$KQ/$T.jsonl" </dev/null || dung "lỗi khi chạy $T"; }
V11="$R/qd62/tot_nhat_B1_8b_l13"; Q8="mlx-community/Qwen3-8B-4bit"
thu B9_y "mlx-community/Qwen3-14B-4bit" "$R/m24_14b/tot_nhat" y
thu v1.1_y "$Q8" "$V11" y
thu v1.1_ket "$Q8" "$V11" ket --ten B1_8b_l13 --cach A
thu B9_ket "mlx-community/Qwen3-14B-4bit" "$R/m24_14b/tot_nhat" ket --ten B9_14b_m24 --cach A
echo "=== THỬ QĐ-83 XONG $(date '+%F %T'). Báo Claude: \"thử QĐ-83 xong\"."
