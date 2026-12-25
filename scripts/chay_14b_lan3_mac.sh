#!/bin/bash
# QĐ-73, QĐ-75 · Bản 14B lần 3 (B9): mục tiêu 1, đưa 14B tới mức tốt nhất. Học tiếp từ B4 trên dữ liệu m24 (m23 che thêm tên bài báo, xã huyện, công ty ngoài đầu vào).
# 30B lần 5 đã thử m23: hết gần như toàn bộ lỗi bịa số hiệu (71% → 2,6%), nên dữ liệu đáng để 14B học.
#   curl -fsSL https://raw.githubusercontent.com/nclamvn/vbhc-benchmark/main/scripts/chay_14b_lan3_mac.sh | bash            chạy tới khi xong (khoảng 17 giờ)
#   curl -fsSL https://raw.githubusercontent.com/nclamvn/vbhc-benchmark/main/scripts/chay_14b_lan3_mac.sh | bash -s 8       chạy khoảng 8 giờ rồi nghỉ ở ranh giới phần; hôm sau dán lại lệnh để làm tiếp
# Tự làm hết: học thử hai tốc độ học → 10 phần → 194 đề soạn thảo, 36 đề có ý chỉ đạo → so với B4 và bản 30B lần 4 nếu có.
# Bị ngắt thì dán lại đúng lệnh. ĐÓNG trợ lý, cắm đúng sạc, mở nắp, để máy yên. Đỉnh bộ nhớ khoảng 13 GB.
set -u
GIO="${1:-99}"; GOC="${GOC:-$HOME/Documents/vbhc-benchmark}"; R="${R:-$HOME/Documents/vbhc-ketqua}"; KQ="${KQ:-$R/m24_14b}"
MH="${MH:-mlx-community/Qwen3-14B-4bit}"; TU="${TU:-$R/qd62/tot_nhat_B4_14b_m17}"; SO_PHAN=${SO_PHAN:-10}; TEN=B9_14b_m24; LOP=${LOP:-16}; NGHI=${NGHI:-60}
if pgrep -f 'tro_ly/may_chu.py' >/dev/null 2>&1; then echo "=== CHƯA CHẠY: trợ lý đang mở và giữ 17 GB bộ nhớ. Đóng cửa sổ Terminal của trợ lý rồi dán lại lệnh."; exit 1; fi
if pgrep -f 'ban_tai/Qwen3-30B-A3B|_30b/nen|python3 - -c .*m2[34]_14b' >/dev/null 2>&1; then echo "=== CHƯA CHẠY: đã có một lượt huấn luyện đang chạy trên máy này. Đợi Terminal kia xong rồi dán lại lệnh."; exit 1; fi
mkdir -p "$KQ"; exec > >(tee -a "$KQ/nhat_ky.txt") 2>&1
echo "=== 14B LẦN 3 bắt đầu $(date '+%F %T')"
het_gio () { if [ "$SECONDS" -ge "$((GIO * 3600))" ]; then echo "=== NGHỈ Ở RANH GIỚI PHẦN $(date '+%F %T'): đã chạy đủ $GIO giờ. Không mất gì. Dán lại lệnh để làm tiếp."; exit 0; fi; }
dung () { echo "=== 14B LẦN 3 DỪNG VÌ LỖI $(date '+%F %T'): $1. Không xoá gì. Dán lại lệnh để làm tiếp, hoặc báo Claude."; exit 1; }
cd "$GOC" || dung "không thấy $GOC"
if [ -z "${THU:-}" ]; then
  # tệp số đo do lượt trước ghi vào thư mục này, nay bản chính thức đã có trên kho mã: cất sang vbhc-ketqua/cat_truoc_khi_pull rồi mới cập nhật (25/12 lệnh dừng vì chỗ này)
  git fetch -q origin main </dev/null || dung "không tải được bản mới từ GitHub, kiểm tra mạng"
  C="$R/cat_truoc_khi_pull/$(date '+%Y%m%d_%H%M%S')"
  { git -c core.quotepath=off diff --name-only HEAD; git -c core.quotepath=off ls-files --others --exclude-standard; } | grep -E '^(ket_qua|m[0-9]+)/' | sort -u | while IFS= read -r x; do
    git cat-file -e "origin/main:$x" 2>/dev/null || continue
    mkdir -p "$C/$(dirname "$x")"
    if git ls-files --error-unmatch "$x" >/dev/null 2>&1; then cp "$x" "$C/$x" && git checkout -q HEAD -- "$x"; else mv "$x" "$C/$x"; fi
    echo "đã cất bản trên máy của $x"
  done
  git pull -q --ff-only </dev/null || dung "git pull không được"
  source .venv/bin/activate || dung "thiếu .venv"
fi
[ -f "$TU/adapters.safetensors" ] || dung "thiếu bản B4 ở $TU"
T=$(df -g "$HOME" 2>/dev/null | awk 'NR==2{print $4}'); echo "ổ trống ${T:-?} GB"; [ "${T:-99}" -ge 5 ] || dung "ổ còn dưới 5 GB"
unset MLX_MAX_OPS_PER_BUFFER MLX_MAX_MB_PER_BUFFER
giu_may () { if command -v caffeinate >/dev/null; then caffeinate -ims "$@"; else "$@"; fi; }
# 24/12 15:09 máy sập nguồn giữa phần 4: kiểm sạc và pin trước mỗi chặng, pin thấp thì nghỉ chờ sạc
pin () { pmset -g batt 2>/dev/null | grep -Eo '[0-9]+%' | head -1 | tr -d '%'; }
nguon () {
  command -v pmset >/dev/null || return 0
  P=$(pin); [ -n "$P" ] || return 0
  if pmset -g batt | head -1 | grep -q "Battery Power"; then dung "máy đang chạy bằng pin (còn $P%). Cắm sạc rồi dán lại lệnh"; fi
  echo "nguồn: đang cắm sạc, pin $P%"
  if [ "$P" -lt "${PIN_THAP:-30}" ]; then
    echo "pin dưới ${PIN_THAP:-30}%: nghỉ chờ sạc tới ${PIN_DU:-60}% ($(date '+%T'))"
    while [ "$(pin)" -lt "${PIN_DU:-60}" ]; do
      if pmset -g batt | head -1 | grep -q "Battery Power"; then dung "sạc bị rút khi pin còn $(pin)%"; fi
      giu_may sleep "${PIN_NHIP:-60}"
    done
    echo "pin $(pin)%, chạy tiếp ($(date '+%T'))"
  fi
}
swap () { sysctl -n vm.swapusage 2>/dev/null | sed -E 's/.*used = ([0-9.]+)M.*/\1/'; }

# mô hình 14B: dùng bản đã có; chưa có thì tải 8,3 GB
if [ -z "${THU:-}" ] && ! HF_HUB_OFFLINE=1 python3 -c "from mlx_lm.utils import hf_repo_to_path as h; h('$MH')" </dev/null >/dev/null 2>&1; then
  T=$(df -g "$HOME" | awk 'NR==2{print $4}'); [ "$T" -ge 13 ] || dung "mô hình 14B không còn trên máy và ổ chỉ còn $T GB, cần 13 GB để tải lại"
  echo "--- mô hình 14B không còn trên máy, đang tải lại 8,3 GB ($(date '+%T'))"; python3 -c "from mlx_lm.utils import _download as t; t('$MH')" </dev/null || dung "tải mô hình 14B"
fi
[ -n "${THU:-}" ] || export HF_HUB_OFFLINE=1

if [ -z "${THU:-}" ] && [ ! -f "$KQ/du_lieu_xong" ]; then
  if [ "$(shasum -a 256 m21/de_y.jsonl 2>/dev/null | cut -c1-16)" != "29fa0de9de697b95" ]; then
    echo "--- dựng 36 đề có ý chỉ đạo ($(date '+%T'), khoảng 5 phút)"; python3 scripts/m21_du_lieu.py </dev/null > "$KQ/m21.txt" 2>&1 || { tail -5 "$KQ/m21.txt"; dung "dựng m21"; }
  fi
  [ "$(shasum -a 256 m21/de_y.jsonl | cut -c1-16)" = "29fa0de9de697b95" ] || dung "đề có ý chỉ đạo khác bản đã kiểm"
  echo "--- dựng dữ liệu m24 ($(date '+%T'), khoảng 5 phút)"
  python3 scripts/m24_du_lieu.py </dev/null > "$KQ/m24.txt" 2>&1 || { tail -5 "$KQ/m24.txt"; dung "dựng m24"; }
  [ "$(shasum -a 256 m24/train.jsonl | cut -c1-16)" = "67f2df4c3eb24465" ] || dung "dữ liệu m24 khác bản đã kiểm"
  touch "$KQ/du_lieu_xong"
fi

# T1, T3 = tiếp từ B4, LoRA mọi lớp tuyến tính của 16 lớp cuối (25,7 triệu tham số), tốc độ học 1e-5 hoặc 3e-5
cau_hinh () {  # $1 cấu hình T1|T3, $2 phần (0 = học thử 60 bài), $3 tệp ra → in số vòng
  python3 - "$1" "$2" "$3" "$SO_PHAN" <<'PY'
import math, os, sys
ch, p, ra, k = sys.argv[1], int(sys.argv[2]), sys.argv[3], int(sys.argv[4]); tr, day = (3e-5, 3e-6) if ch == 'T3' else (1e-5, 1e-6)
if p == 0:
    x = open('m24/phan_1/train.jsonl', encoding='utf-8').read().splitlines(True)[:60]; os.makedirs('m24/phan_0', exist_ok=True); open('m24/phan_0/train.jsonl', 'w', encoding='utf-8').writelines(x)
    for f in ('valid', 'test'): open(f'm24/phan_0/{f}.jsonl', 'w', encoding='utf-8').write(open('m24/phan_1/valid.jsonl', encoding='utf-8').read())
    a, b, N, w = tr, tr * .9, len(x), 10
else:
    n = [sum(1 for _ in open(f'm24/phan_{i}/train.jsonl', encoding='utf-8')) for i in range(1, k + 1)]; lr = lambda t: day + 0.5 * (tr - day) * (1 + math.cos(math.pi * t / sum(n))); A = sum(n[:p - 1]); N = n[p - 1]; a, b, w = lr(A), lr(A + N), 20 if p == 1 else 10
open(ra, 'w').write(f'lora_parameters:\n  rank: 16\n  dropout: 0.05\n  scale: 20.0\nlr_schedule:\n  name: cosine_decay\n  warmup: {w}\n  warmup_init: {a / 10:.3e}\n  arguments: [{a:.4e}, {N}, {b:.4e}]\n')
print(N)
PY
}
mlx () { giu_may python3 - "$@" <<'PY'
import runpy, sys, mlx.core as mx
sys.path.insert(0, 'scripts'); import lora_moe; lora_moe.bat()
sys.argv = ['mlx_lm.lora'] + sys.argv[1:]
try: runpy.run_module('mlx_lm.lora', run_name='__main__')
finally: print('PEAK_GB %.2f' % (mx.get_peak_memory() / 1e9), flush=True)
PY
}
hoc () {  # $1 cấu hình, $2 phần, $3 thư mục ra, $4 bản học tiếp từ (rỗng = từ mô hình gốc)
  local CH=$1 p=$2 AD=$3 TRUOC=$4 N lan LOG MA TT
  if [ -f "$AD/xong" ]; then echo "--- $CH phần $p đã xong, bỏ qua"; return 0; fi
  N=$(cau_hinh "$CH" "$p" "$AD.yaml") || return 1
  nguon
  for lan in 1 2 3; do
    echo "--- $CH phần $p/$SO_PHAN: $N vòng, lần $lan ($(date '+%T')), swap $(swap) MB"; LOG="$AD.lan_$lan.log"
    if [ "$lan" -gt 1 ]; then export MLX_MAX_OPS_PER_BUFFER=2 MLX_MAX_MB_PER_BUFFER=256; sleep "$NGHI"; fi
    mlx -c "$AD.yaml" --model "$MH" --train --data "m24/phan_$p" --iters "$N" --batch-size 1 --num-layers "$LOP" --max-seq-length 3072 --grad-checkpoint --mask-prompt \
      --steps-per-report 20 --steps-per-eval 100000 --val-batches 1 --save-every 100000 --seed "$((40 + p))" --adapter-path "$AD" ${TRUOC:+--resume-adapter-file "$TRUOC"} > "$LOG" 2>&1
    MA=$?; unset MLX_MAX_OPS_PER_BUFFER MLX_MAX_MB_PER_BUFFER
    TT=$(python3 - "$LOG" "$AD/adapters.safetensors" "$MA" <<'PY'
import os, re, sys
s = re.sub(r'\x1b\[[0-9;]*m', '', open(sys.argv[1], encoding='utf-8', errors='ignore').read()).replace('\r', '\n')
l = re.findall(r'^\s*(\d+)\s+([\d.]+|nan)\s*[▲▼=]?\s+([\d.,]+)\s+[\d.,]+k?\s*$', s, re.M) or re.findall(r'Iter (\d+): Train loss ([\d.]+|nan).*?Tokens/sec ([\d.,]+)', s); pk = re.findall(r'PEAK_GB ([\d.]+)', s)
loi = 'nan' if any(x[1] == 'nan' for x in l) else 'bo_nho' if re.search(r'out of memory|Insufficient Memory', s, re.I) else 'gpu_bi_ngat' if 'ImpactingInteractivity' in s else 'ma_thoat_' + sys.argv[3] if sys.argv[3] != '0' else 'thieu_so_do' if not l or not os.path.exists(sys.argv[2]) else ''
print(loi or 'OK', '| loss', ' '.join(x[1] for x in l), '| tok/s', l[-1][2] if l else '?', '| đỉnh', pk[-1] if pk else '?', 'GB')
PY
)
    echo "KQ $CH phần $p: $TT (swap $(swap) MB, $(date '+%T'))"
    case "$TT" in OK*) touch "$AD/xong"; return 0;; nan*|bo_nho*) return 1;; esac
  done
  return 1
}
do_loss () {  # $1 thư mục phần huấn luyện → tệp loss
  [ -s "$1.loss" ] && return 0
  mlx --model "$MH" --adapter-path "$1" --data m24/phan_1 --test --test-batches -1 --batch-size 1 --max-seq-length 3072 --mask-prompt </dev/null > "$1.loss.log" 2>&1 || return 1
  python3 -c "import re,sys; s=re.sub(r'\x1b\[[0-9;]*m','',open(sys.argv[1],errors='ignore').read()); print(re.findall(r'[Tt]est loss\s+([\d.]+)',s)[-1])" "$1.loss.log" > "$1.loss" || { rm -f "$1.loss"; return 1; }
}

do_loss_goc () { mkdir -p "$KQ/B4"; [ -f "$KQ/B4/adapters.safetensors" ] || cp "$TU/adapters.safetensors" "$TU/adapter_config.json" "$KQ/B4/"; do_loss "$KQ/B4"; }
if [ ! -s "$KQ/chon.txt" ]; then
  echo "=== HỌC THỬ: 60 bài, hai tốc độ học, so loss trên 31 bài kiểm định"
  do_loss_goc && echo "loss kiểm định của B4 trước khi học thêm: $(cat "$KQ/B4.loss")"
  for CH in T1 T3; do
    if hoc "$CH" 0 "$KQ/thu_$CH" "$TU/adapters.safetensors" && do_loss "$KQ/thu_$CH"; then echo "KQ học thử $CH: loss kiểm định $(cat "$KQ/thu_$CH.loss")"; else echo "KQ học thử $CH: KHÔNG CHẠY ĐƯỢC"; fi
  done
  python3 - "$KQ" <<'PY' > "$KQ/chon.txt" || { rm -f "$KQ/chon.txt"; dung "không cấu hình nào chạy được"; }
import os, sys
v = {c: float(open(f'{sys.argv[1]}/thu_{c}.loss').read()) for c in ('T1', 'T3') if os.path.exists(f'{sys.argv[1]}/thu_{c}.loss')}
if not v: sys.exit(1)
m = min(v.values()); print(next(c for c in ('T1', 'T3') if c in v and v[c] <= m + 0.005))   # chênh trong 0,005 thì giữ tốc độ học cũ
PY
fi
CHON=$(cat "$KQ/chon.txt"); echo "=== CHỌN $CHON (loss: B4 $(cat "$KQ/B4.loss" 2>/dev/null) | T1 $(cat "$KQ/thu_T1.loss" 2>/dev/null) | T3 $(cat "$KQ/thu_T3.loss" 2>/dev/null))"

TRUOC="$TU/adapters.safetensors"
for p in $(seq 1 "$SO_PHAN"); do
  [ -f "$KQ/phan_$p/xong" ] || het_gio
  hoc "$CHON" "$p" "$KQ/phan_$p" "$TRUOC" || dung "phần $p không xong, xem $KQ/phan_$p.lan_*.log"; TRUOC="$KQ/phan_$p/adapters.safetensors"
done
AD="$KQ/tot_nhat"; mkdir -p "$AD"; cp "$TRUOC" "$AD/adapters.safetensors" && cp "$(dirname "$TRUOC")/adapter_config.json" "$AD/" || dung "chép bản cuối"
do_loss "$AD" && echo "loss kiểm định bản cuối: $(cat "$AD.loss")"
[ -f "$KQ/hoc_xong" ] || { echo "=== HUẤN LUYỆN 14B LẦN 3 XONG $(date '+%F %T')"; touch "$KQ/hoc_xong"; }

if [ -n "${THU:-}" ]; then echo "=== THỬ XONG"; exit 0; fi
sinh () {  # $1 mô hình, $2 phần huấn luyện, $3 đề, $4 tệp ra, $5… tham số thêm
  local M=$1 A=$2 D=$3 RA=$4; shift 4; nguon; echo "--- sinh $(basename "$RA") ($(date '+%T'))"
  VBHC_SOT_BAN=v1.1 VBHC_TRA_CUU=m11 giu_may python3 scripts/chay_mlx.py --model "$M" --adapter "$A" --de "$D" --ra "$RA" --nhiem-vu T1 --phat-lap 1.1 --cua-so-lap 64 --chan-lap-khoi "$@" </dev/null
}
het_gio; sinh "$MH" "$AD" m21/de_y.jsonl "$KQ/y_$TEN.jsonl" || dung "sinh đề có ý chỉ đạo"
het_gio; sinh "$MH" "$AD" m3/test_de.jsonl "$KQ/p20_${TEN}_m3.jsonl" --tra-cuu || dung "sinh m3"
het_gio; sinh "$MH" "$AD" m12/de.jsonl "$KQ/p20_${TEN}_m12.jsonl" --tra-cuu || dung "sinh m12"
Y4="$R/m21_30b/y_B4_14b_m17.jsonl"; if [ ! -s "$Y4" ] || [ "$(wc -l < "$Y4")" -lt 36 ]; then Y4="$KQ/y_B4_14b_m17.jsonl"; sinh "$MH" "$TU" m21/de_y.jsonl "$Y4" || dung "B4 làm đề có ý chỉ đạo"; fi
Q=ket_qua/qd62; K10="$R/m23_30b"; T10=B10_30b_m23
for x in qd72_do so_ngoai_de; do
  python3 scripts/$x.py do $TEN "$KQ/p20_${TEN}_m3.jsonl" "$KQ/p20_${TEN}_m12.jsonl" "$KQ/y_$TEN.jsonl" </dev/null
  python3 scripts/$x.py do B4_14b_m17 $Q/p20_B4_14b_m17_m3.jsonl $Q/p20_B4_14b_m17_m12.jsonl "$Y4" </dev/null
  echo "=== 14B LẦN 3 SO VỚI B4 ($x)"; python3 scripts/$x.py cong $TEN B4_14b_m17 </dev/null
  if [ -s "$K10/p20_${T10}_m12.jsonl" ]; then python3 scripts/$x.py do $T10 "$K10/p20_${T10}_m3.jsonl" "$K10/p20_${T10}_m12.jsonl" "$K10/y_$T10.jsonl" </dev/null; echo "=== 30B LẦN 5 SO VỚI 14B LẦN 3, 30B học m23, 14B học m24 ($x)"; python3 scripts/$x.py cong $T10 $TEN </dev/null; fi
done
echo "=== 14B LẦN 3 XONG $(date '+%F %T'). Báo Claude: \"14b lần 3 xong\"."
