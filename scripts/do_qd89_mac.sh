#!/bin/bash
# QĐ-89, QĐ-94, QĐ-99 · Chỉ đọc đề và soạn thử, không huấn luyện gì, không gửi gì ra ngoài.
# Bộ e là bộ đo của QĐ-99: k3mp_e/thay_de.json chỉ sang tệp đề nằm trong máy (~/Documents/vbhc-ketqua/qd95) kèm mã khóa; "soan e" soạn bằng 14B rồi bằng bản 8B đang dùng.
# Kịch bản chờ Claude ghi một dòng vào tệp qd89/lenh.txt, làm đúng việc đó, rồi chờ tiếp. Chỉ hiểu mấy việc:
#   doc <bộ>    mô hình gốc 14B đọc và xếp loại lời giao việc (khoảng 15 phút); docnho <bộ> là mô hình gốc 8B
#   dochet d    đọc cả hai bộ d, c bằng 14B rồi 8B (khoảng 1 giờ rưỡi)
#   viet <bộ>   viết lại lời giao việc thành câu đủ bằng mô hình gốc 14B (vài phút)
#   soan <bộ>   soạn cả bài bằng B9 (khoảng 40 phút cho 30 đề)
#   dung        dừng hẳn
# <bộ> chỉ là một trong: a, b, c, d, e, thu. Chữ khác thì bỏ qua. Trước mỗi việc lấy phần mềm mới nhất từ kho của anh.
# Chờ quá 10 giờ không có việc thì tự dừng. Muốn dừng sớm: bấm Control + C.
#   curl -fsSL https://raw.githubusercontent.com/nclamvn/vbhc-benchmark/main/scripts/do_qd89_mac.sh | bash
set -u
GOC="${GOC:-$HOME/Documents/vbhc-benchmark}"; R="${R:-$HOME/Documents/vbhc-ketqua}"; KQ="$R/qd89"; LENH="$KQ/lenh.txt"
if pgrep -f 'tro_ly/may_chu.py|mlx_lm.*lora|train_lora|scripts/chay_mlx.py|m25_cham.py|thu_phan_ket.py|qd81_do.py|qd89_viet.py|qd94_doc.py' >/dev/null 2>&1; then echo "=== CHƯA CHẠY: trợ lý hoặc một lượt chạy khác đang mở. Đóng lại rồi dán lại lệnh."; exit 1; fi
mkdir -p "$KQ"; exec > >(tee -a "$KQ/nhat_ky.txt") 2>&1; echo "=== QĐ-89 bắt đầu $(date '+%F %T')"
dung () { echo "=== DỪNG: $1. Không mất gì, dán lại lệnh để làm tiếp hoặc báo Claude."; exit 1; }
cd "$GOC" || dung "không thấy $GOC"
keo_ve () { # lấy phần mềm mới nhất, cất các tệp trùng tên trước
if [ -z "${THU:-}" ]; then
  # Mạng rớt giữa chừng thì git treo mãi: đặt giới hạn, quá 30 giây không có dữ liệu là bỏ và thử lại. Chỉ gọi mạng một lần (fetch), gộp thì làm trong máy.
  L=0; until git -c http.lowSpeedLimit=500 -c http.lowSpeedTime=30 fetch -q origin main </dev/null; do L=$((L + 1)); [ "$L" -lt 30 ] || { echo "không tải được bản mới sau 30 lần"; return 1; }; echo "mạng chưa thông, thử lại lần $L $(date '+%T')"; $CAF sleep "${NGHI:-20}"; done
  C="$R/cat_truoc_khi_pull/$(date '+%Y%m%d_%H%M%S')"
  { git -c core.quotepath=off diff --name-only HEAD; git -c core.quotepath=off ls-files --others --exclude-standard; } | grep -E '^(ket_qua|m[0-9]+|k3mp_[a-z])/' | sort -u | while IFS= read -r x; do
    git cat-file -e "origin/main:$x" 2>/dev/null || continue
    mkdir -p "$C/$(dirname "$x")"
    if git ls-files --error-unmatch "$x" >/dev/null 2>&1; then cp "$x" "$C/$x" && git checkout -q HEAD -- "$x"; else mv "$x" "$C/$x"; fi
  done
  git merge -q --ff-only origin/main </dev/null || { echo "không gộp được bản mới"; return 1; }
fi
echo "phần mềm: $(git rev-parse --short HEAD 2>/dev/null)"; }
CAF=""; command -v caffeinate >/dev/null && CAF="caffeinate -ims"
keo_ve || dung "chưa có bản phần mềm mới"; [ -n "${THU:-}" ] || source .venv/bin/activate || dung "thiếu .venv"
export HF_HUB_OFFLINE=1
B9="$R/m24_14b/tot_nhat"; Q14="mlx-community/Qwen3-14B-4bit"; Q8="mlx-community/Qwen3-8B-4bit"; [ -f "$B9/adapters.safetensors" ] || dung "thiếu phần huấn luyện ở $B9"
lan=1; while [ -s "$KQ/lenh_da_dung_$lan.txt" ]; do lan=$((lan + 1)); done
echo "=== SẴN SÀNG. Cứ để máy mở, cắm sạc, ứng dụng Claude mở; anh không phải làm gì thêm."
while :; do
  n=0; while [ ! -s "$LENH" ]; do n=$((n + 1)); [ "$n" -le "${CHO:-1800}" ] || dung "chờ quá 10 giờ không có việc"; $CAF sleep "${NGHI:-20}"; done
  viec="$(head -1 "$LENH" | tr -cd 'a-z ' | cut -d' ' -f1 | head -c 10)"; bo="$(head -1 "$LENH" | tr -cd 'a-z ' | cut -d' ' -f2 | head -c 5)"; CON="$(tail -n +2 "$LENH")"; mv "$LENH" "$KQ/lenh_da_dung_$lan.txt"; [ -z "$CON" ] || printf '%s\n' "$CON" > "$LENH"      # nhiều dòng: làm lần lượt từng dòng
  echo "=== việc $lan: $viec $bo $(date '+%F %T')"
  case "$bo" in a) DE="k3mp/de.jsonl";; d) DE="k3mp_d/de.jsonl";; e) DE="k3mp_e/de.jsonl";; b) DE="k3mp_b/de.jsonl";; c) DE="k3mp_c/de.jsonl";; thu) DE="k3mp_c/de_thu.jsonl";; *) DE="";; esac
  case "$viec" in dung) echo "=== QĐ-89 XONG $(date '+%F %T')"; exit 0;; viet|soan|doc|docnho|dochet) ;; *) echo "không hiểu, bỏ qua"; lan=$((lan + 1)); continue;; esac
  keo_ve || { echo "=== việc $lan LỖI: chưa lấy được bản phần mềm mới, bỏ việc này"; lan=$((lan + 1)); continue; }; [ -n "$DE" ] && [ -s "$DE" ] || { echo "không có bộ đề '$bo', bỏ qua"; lan=$((lan + 1)); continue; }
  RA="$KQ/${lan}_${viec}_${bo}.jsonl"
  if [ "$viec" = dochet ]; then ( set -e; for m in 14 8; do for b in d c; do [ "$m" = 14 ] && M="$Q14" || M="$Q8"; echo "--- đọc bộ $b bằng gốc ${m}B $(date '+%T')"; $CAF python3 scripts/qd94_doc.py --de "k3mp_$b/de.jsonl" --model "$M" --ra "$KQ/${lan}_doc_${m}b_${b}.jsonl" </dev/null; done; done ); elif [ "$viec" = doc ]; then $CAF python3 scripts/qd94_doc.py --de "$DE" --model "$Q14" --ra "$RA" </dev/null; elif [ "$viec" = docnho ]; then $CAF python3 scripts/qd94_doc.py --de "$DE" --model "$Q8" --ra "$RA" </dev/null; elif [ "$viec" = viet ]; then $CAF python3 scripts/qd89_viet.py --de "$DE" --model "$Q14" --ra "$RA" </dev/null; else $CAF python3 scripts/qd81_do.py y --de "$DE" --model "$Q14" --adapter "$B9" --ra "$RA" </dev/null; fi && echo "=== xong việc $lan $(date '+%F %T')" || echo "=== việc $lan LỖI $(date '+%F %T')"
  date > "$KQ/xong_$lan"; lan=$((lan + 1))
done
