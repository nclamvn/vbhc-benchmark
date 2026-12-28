#!/bin/bash
# QĐ-92 · Lượt xác nhận trên 30 đề mới chưa ai đọc. Một lệnh, không chờ gì giữa chừng, không huấn luyện:
#   lấy phần mềm mới nhất, đóng băng, soạn 30 đề bằng B9 (14B) rồi 30 đề bằng v1.1 (8B đang dùng).
#   curl -fsSL https://raw.githubusercontent.com/nclamvn/vbhc-benchmark/main/scripts/do_qd92_mac.sh | bash
# Đóng trợ lý trước khi chạy. Ngắt giữa chừng thì dán lại lệnh để làm tiếp, phần mềm vẫn là bản đã đóng băng.
set -u
GOC="${GOC:-$HOME/Documents/vbhc-benchmark}"; R="${R:-$HOME/Documents/vbhc-ketqua}"; KQ="$R/qd92"
if pgrep -f 'tro_ly/may_chu.py|mlx_lm.*lora|train_lora|scripts/chay_mlx.py|m25_cham.py|thu_phan_ket.py|qd81_do.py|qd89_viet.py' >/dev/null 2>&1; then echo "=== CHƯA CHẠY: trợ lý hoặc một lượt chạy khác đang mở. Đóng lại rồi dán lại lệnh."; exit 1; fi
mkdir -p "$KQ"; exec > >(tee -a "$KQ/nhat_ky.txt") 2>&1; echo "=== QĐ-92 bắt đầu $(date '+%F %T')"
dung () { echo "=== DỪNG: $1. Không mất gì, dán lại lệnh để làm tiếp hoặc báo Claude."; exit 1; }
cd "$GOC" || dung "không thấy $GOC"
bam () { if command -v shasum >/dev/null; then shasum -a 256 "$1"; else sha256sum "$1"; fi | cut -d' ' -f1; }
DE="$KQ/de.jsonl"; BAM="54d5b63553731389018862b73bc5467d45fee580d3c54483e3ecf0544d04bb36"
[ -s "$DE" ] || dung "thiếu bộ đề xác nhận"
[ "$(bam "$DE")" = "$BAM" ] || dung "bộ đề xác nhận khác bản đã khóa mã"
if [ ! -f "$KQ/da_dong_bang.txt" ]; then                                              # lấy phần mềm một lần, cất các tệp trùng tên trước
  if [ -z "${THU:-}" ]; then
    git fetch -q origin main </dev/null || dung "không tải được bản mới từ GitHub, kiểm tra mạng"
    C="$R/cat_truoc_khi_pull/$(date '+%Y%m%d_%H%M%S')"
    { git -c core.quotepath=off diff --name-only HEAD; git -c core.quotepath=off ls-files --others --exclude-standard; } | grep -E '^(ket_qua|m[0-9]+|k3mp_[a-z])/' | sort -u | while IFS= read -r x; do
      git cat-file -e "origin/main:$x" 2>/dev/null || continue
      mkdir -p "$C/$(dirname "$x")"
      if git ls-files --error-unmatch "$x" >/dev/null 2>&1; then cp "$x" "$C/$x" && git checkout -q HEAD -- "$x"; else mv "$x" "$C/$x"; fi
    done
    git pull -q --ff-only </dev/null || dung "git pull không được"
  fi
  git rev-parse HEAD > "$KQ/da_dong_bang.txt" 2>/dev/null || echo thu > "$KQ/da_dong_bang.txt"
elif [ -z "${THU:-}" ] && [ "$(git rev-parse HEAD)" != "$(cat "$KQ/da_dong_bang.txt")" ]; then dung "phần mềm trong kho đã đổi so với bản đóng băng $(cut -c1-7 "$KQ/da_dong_bang.txt")"; fi
echo "phần mềm đóng băng: $(cut -c1-7 "$KQ/da_dong_bang.txt")"
[ -n "${THU:-}" ] || source .venv/bin/activate || dung "thiếu .venv"
export HF_HUB_OFFLINE=1; CAF=""; command -v caffeinate >/dev/null && CAF="caffeinate -ims"
soan () { # tên, mô hình gốc, phần huấn luyện
  [ -f "$3/adapters.safetensors" ] || dung "thiếu phần huấn luyện ở $3"; echo "--- $1 $(date '+%T')"
  $CAF python3 scripts/qd81_do.py y --de "$DE" --model "$2" --adapter "$3" --ra "$KQ/$1.jsonl" </dev/null || dung "lỗi khi chạy $1"; }
soan B9_y "mlx-community/Qwen3-14B-4bit" "$R/m24_14b/tot_nhat"
soan v1.1_y "mlx-community/Qwen3-8B-4bit" "$R/qd62/tot_nhat_B1_8b_l13"
echo "=== QĐ-92 XONG $(date '+%F %T'). Báo Claude: \"QĐ-92 xong\"."
