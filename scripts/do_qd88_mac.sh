#!/bin/bash
# QĐ-88 · Hai chặng trong một lệnh, chỉ soạn thử, không huấn luyện gì:
#   1. Thử phần mềm mới trên 8 đề (B9, khoảng 25 phút), rồi CHỜ Claude đọc kết quả.
#   2. Claude đọc xong ghi một chữ vào tệp qd88/lenh.txt: "chay" thì đo xác nhận 30 đề chưa ai đọc (B9 rồi v1.1, khoảng 2 giờ 15 phút); "thu_lai" thì lấy phần mềm mới và thử lại 8 đề; "dung" thì dừng.
#   Kịch bản chỉ hiểu đúng ba chữ ấy. Chờ quá 4 giờ thì tự dừng.
#   curl -fsSL https://raw.githubusercontent.com/nclamvn/vbhc-benchmark/main/scripts/do_qd88_mac.sh | bash
# Đóng trợ lý trước khi chạy. Ngắt giữa chừng thì dán lại lệnh để làm tiếp.
set -u
GOC="${GOC:-$HOME/Documents/vbhc-benchmark}"; R="${R:-$HOME/Documents/vbhc-ketqua}"; KQ="$R/qd88"
if pgrep -f 'tro_ly/may_chu.py|mlx_lm.*lora|train_lora|scripts/chay_mlx.py|m25_cham.py|thu_phan_ket.py|qd81_do.py' >/dev/null 2>&1; then echo "=== CHƯA CHẠY: trợ lý hoặc một lượt chạy khác đang mở. Đóng lại rồi dán lại lệnh."; exit 1; fi
mkdir -p "$KQ"; exec > >(tee -a "$KQ/nhat_ky.txt") 2>&1; echo "=== THỬ QĐ-88 bắt đầu $(date '+%F %T')"
dung () { echo "=== DỪNG: $1. Không mất gì, dán lại lệnh để làm tiếp hoặc báo Claude."; exit 1; }
cd "$GOC" || dung "không thấy $GOC"
keo_ve () { # lấy phần mềm mới nhất, cất các tệp trùng tên trước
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
echo "phần mềm: $(git rev-parse --short HEAD 2>/dev/null)"; }
if [ ! -f "$KQ/da_dong_bang.txt" ]; then keo_ve; elif [ -z "${THU:-}" ]; then source .venv/bin/activate || dung "thiếu .venv"; fi      # đã đóng băng thì không lấy bản mới nữa
export HF_HUB_OFFLINE=1; CAF=""; command -v caffeinate >/dev/null && CAF="caffeinate -ims"
thu () { # tên, mô hình gốc, phần huấn luyện, việc và tham số
  [ -f "$3/adapters.safetensors" ] || dung "thiếu phần huấn luyện ở $3"; local T="$1" M="$2" A="$3"; shift 3; echo "--- $T $(date '+%T')"
  $CAF python3 scripts/qd81_do.py "$@" --model "$M" --adapter "$A" --ra "$KQ/$T.jsonl" </dev/null || dung "lỗi khi chạy $T"; }
V11="$R/qd62/tot_nhat_B1_8b_l13"; Q8="mlx-community/Qwen3-8B-4bit"; B9="$R/m24_14b/tot_nhat"; Q14="mlx-community/Qwen3-14B-4bit"
DE="$KQ/de.jsonl"; BAM="fa23112068ee0110cc46fea7ae58b3c181e04db03805dcb5fd5eaede2275a180"; LENH="$KQ/lenh.txt"
[ -s k3mp_b/de_thu8.jsonl ] || dung "thiếu bộ đề thử"
bam () { if command -v shasum >/dev/null; then shasum -a 256 "$1"; else sha256sum "$1"; fi | cut -d' ' -f1; }
if [ ! -f "$KQ/da_dong_bang.txt" ]; then
  lan=1; while [ -s "$KQ/lenh_da_dung_$lan.txt" ]; do lan=$((lan + 1)); done
  while :; do
    [ -s "$KQ/xong_thu_$lan" ] || { thu "B9_thu_$lan" "$Q14" "$B9" y --de k3mp_b/de_thu8.jsonl; date > "$KQ/xong_thu_$lan"; }
    echo "=== XONG LƯỢT THỬ $lan $(date '+%F %T'). Đang chờ Claude đọc kết quả; cứ để máy mở, cắm sạc."
    n=0; while [ ! -s "$LENH" ]; do n=$((n + 1)); [ "$n" -le "${CHO:-720}" ] || dung "chờ quá 4 giờ chưa có lệnh đo tiếp"; $CAF sleep "${NGHI:-20}"; done
    chu="$(tr -cd 'a-z_' < "$LENH" | head -c 20)"; mv "$LENH" "$KQ/lenh_da_dung_$lan.txt"; echo "=== nhận lệnh: $chu $(date '+%T')"
    case "$chu" in
      chay) keo_ve; git rev-parse HEAD > "$KQ/da_dong_bang.txt" 2>/dev/null || echo thu > "$KQ/da_dong_bang.txt"; break;;
      thu_lai) keo_ve; lan=$((lan + 1));;
      *) dung "được yêu cầu dừng";;
    esac
  done
else echo "phần mềm đã đóng băng ở $(cut -c1-7 "$KQ/da_dong_bang.txt")"; fi
[ -s "$DE" ] || dung "thiếu bộ đề xác nhận"
[ "$(bam "$DE")" = "$BAM" ] || dung "bộ đề xác nhận khác bản đã khóa mã"
thu B9_y "$Q14" "$B9" y --de "$DE"
thu v1.1_y "$Q8" "$V11" y --de "$DE"
echo "=== THỬ QĐ-88 XONG $(date '+%F %T'). Báo Claude: \"QĐ-88 xong\"."
