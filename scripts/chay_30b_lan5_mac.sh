#!/bin/bash
# QĐ-74 · Bản 30B lần 5 (B10): như lần 4, chỉ đổi dữ liệu. m23 = m21 vá lỗ hổng dạy mô hình bịa số hiệu văn bản và nơi gửi. Học từ mô hình GỐC, không học tiếp từ B8.
#   curl -fsSL https://raw.githubusercontent.com/nclamvn/vbhc-benchmark/main/scripts/chay_30b_lan5_mac.sh | bash
# Tự làm hết, khoảng 5 giờ: dựng dữ liệu → 10 phần (cấu hình F đã chọn ở lần 4) → 194 đề soạn thảo + 36 đề có ý chỉ đạo → 14B làm 36 đề đó → so.
# Bị ngắt thì dán lại đúng lệnh này. ĐÓNG trợ lý trên máy trước khi chạy. Cắm đúng sạc, mở nắp, để máy yên.
set -u
GOC="${GOC:-$HOME/Documents/vbhc-benchmark}"; R="${R:-$HOME/Documents/vbhc-ketqua}"; KQ="${KQ:-$R/m23_30b}"
GOC_MH="${GOC_MH:-$R/moe_hf/ban_tai/Qwen3-30B-A3B-Instruct-2507-4bit}"; SO_PHAN=${SO_PHAN:-10}; TEN=B10_30b_m23; LOP=${LOP:-16}; NGHI=${NGHI:-60}
if pgrep -f 'tro_ly/may_chu.py' >/dev/null 2>&1; then echo "=== CHƯA CHẠY: trợ lý đang mở và giữ 17 GB bộ nhớ. Đóng cửa sổ Terminal của trợ lý rồi dán lại lệnh."; exit 1; fi
if pgrep -f 'ban_tai/Qwen3-30B-A3B|m2[013]_30b/nen|m2[13]_14b/' >/dev/null 2>&1; then echo "=== CHƯA CHẠY: đã có một lượt 30B đang chạy trên máy này. Đợi Terminal kia xong rồi dán lại lệnh."; exit 1; fi
mkdir -p "$KQ"; exec > >(tee -a "$KQ/nhat_ky.txt") 2>&1
echo "=== 30B LẦN 5 bắt đầu $(date '+%F %T')"
dung () { echo "=== 30B LẦN 5 DỪNG VÌ LỖI $(date '+%F %T'): $1. Không xoá gì. Dán lại lệnh để làm tiếp, hoặc báo Claude."; exit 1; }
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
[ -f "$GOC_MH/config.json" ] || dung "thiếu mô hình nền ở $GOC_MH"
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

# mẫu hội thoại của bản tải chèn thẻ <think> rỗng vào bài học, nên B5 từng học viết ra thẻ đó. Dùng thư mục liên kết với mẫu đã bỏ thẻ, không sửa bản tải.
MH="$KQ/nen"
python3 - "$GOC_MH" "$MH" <<'PY' || dung "dựng thư mục mô hình với mẫu hội thoại đã sửa"
import os, sys
g, d = sys.argv[1:3]; os.makedirs(d, exist_ok=True)
for f in os.listdir(g):
    p = f'{d}/{f}'
    if f == 'chat_template.jinja' or f.startswith('.') or f.endswith('.sha256') or os.path.lexists(p): continue
    os.symlink(os.path.realpath(f'{g}/{f}'), p)
if os.path.exists(f'{g}/chat_template.jinja'):
    s = open(f'{g}/chat_template.jinja', encoding='utf-8').read()
    cu = "'\\n<think>\\n' + reasoning_content.strip('\\n') + '\\n</think>\\n\\n' + content.lstrip('\\n')"
    if s.count(cu) != 1: sys.exit('mẫu hội thoại khác bản đã kiểm')
    open(f'{d}/chat_template.jinja', 'w', encoding='utf-8').write(s.replace(cu, "'\\n' + content.lstrip('\\n')"))
from mlx_lm.utils import load_tokenizer
from pathlib import Path
t = load_tokenizer(Path(d)).apply_chat_template([{'role': 'user', 'content': 'a'}, {'role': 'assistant', 'content': 'b'}], tokenize=False)
if 'think' in t: sys.exit('mẫu hội thoại vẫn còn thẻ think')
print('mẫu hội thoại: đã bỏ thẻ think')
PY


if [ -z "${THU:-}" ] && [ ! -f "$KQ/du_lieu_xong" ]; then
  if [ "$(shasum -a 256 m21/de_y.jsonl 2>/dev/null | cut -c1-16)" != "29fa0de9de697b95" ]; then
    echo "--- dựng 36 đề có ý chỉ đạo ($(date '+%T'), khoảng 5 phút)"; python3 scripts/m21_du_lieu.py </dev/null > "$KQ/m21.txt" 2>&1 || { tail -5 "$KQ/m21.txt"; dung "dựng m21"; }
  fi
  [ "$(shasum -a 256 m21/de_y.jsonl | cut -c1-16)" = "29fa0de9de697b95" ] || dung "đề có ý chỉ đạo khác bản đã kiểm"
  echo "--- dựng dữ liệu m23 ($(date '+%T'), khoảng 5 phút)"
  python3 scripts/m23_du_lieu.py </dev/null > "$KQ/m23.txt" 2>&1 || { tail -5 "$KQ/m23.txt"; dung "dựng m23"; }
  [ "$(shasum -a 256 m23/train.jsonl | cut -c1-16)" = "ed5a912176b09c9e" ] || dung "dữ liệu m23 khác bản đã kiểm"
  touch "$KQ/du_lieu_xong"
fi

# A = như B5–B7 (chỉ phần chú ý, 4,5 triệu tham số). E = thêm 128 chuyên gia, mỗi chuyên gia hạng 2 (39 triệu). F = như E, tốc độ học gấp ba.
ATT='"self_attn.q_proj", "self_attn.k_proj", "self_attn.v_proj", "self_attn.o_proj"'; CG='"mlp.switch_mlp.gate_proj", "mlp.switch_mlp.up_proj", "mlp.switch_mlp.down_proj"'
cau_hinh () {  # $1 cấu hình A|E|F, $2 phần, $3 tệp ra → in số vòng
  python3 - "$1" "$2" "$3" "$SO_PHAN" "$ATT" "$CG" <<'PY'
import math, sys
ch, p, ra, k, att, cg = sys.argv[1], int(sys.argv[2]), sys.argv[3], int(sys.argv[4]), sys.argv[5], sys.argv[6]
n = [sum(1 for _ in open(f'm23/phan_{i}/train.jsonl', encoding='utf-8')) for i in range(1, k + 1)]; tr, day = (3e-5, 3e-6) if ch == 'F' else (1e-5, 1e-6)
lr = lambda t: day + 0.5 * (tr - day) * (1 + math.cos(math.pi * t / sum(n))); a = sum(n[:p - 1]); b = a + n[p - 1]
open(ra, 'w').write('lora_parameters:\n  rank: 16\n' + ('' if ch == 'A' else '  rank_chuyen_gia: 2\n') + f'  dropout: 0.05\n  scale: 20.0\n  keys: [{att}{"" if ch == "A" else ", " + cg}]\n'
  f'lr_schedule:\n  name: cosine_decay\n  warmup: {20 if p == 1 else 10}\n  warmup_init: {lr(a) / 10:.3e}\n  arguments: [{lr(a):.4e}, {n[p - 1]}, {lr(b):.4e}]\n')
print(n[p - 1])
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
    mlx -c "$AD.yaml" --model "$MH" --train --data "m23/phan_$p" --iters "$N" --batch-size 1 --num-layers "$LOP" --max-seq-length 3072 --grad-checkpoint --mask-prompt \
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
  mlx --model "$MH" --adapter-path "$1" --data m23/phan_1 --test --test-batches -1 --batch-size 1 --max-seq-length 3072 --mask-prompt </dev/null > "$1.loss.log" 2>&1 || return 1
  python3 -c "import re,sys; s=re.sub(r'\x1b\[[0-9;]*m','',open(sys.argv[1],errors='ignore').read()); print(re.findall(r'[Tt]est loss\s+([\d.]+)',s)[-1])" "$1.loss.log" > "$1.loss" || { rm -f "$1.loss"; return 1; }
}

CHON=F; TRUOC=""
for p in $(seq 1 "$SO_PHAN"); do hoc "$CHON" "$p" "$KQ/phan_$p" "$TRUOC" || dung "phần $p không xong, xem $KQ/phan_$p.lan_*.log"; TRUOC="$KQ/phan_$p/adapters.safetensors"; done
AD="$KQ/tot_nhat"; mkdir -p "$AD"; cp "$TRUOC" "$AD/adapters.safetensors" && cp "$(dirname "$TRUOC")/adapter_config.json" "$AD/" || dung "chép bản cuối"
do_loss "$AD" && echo "loss kiểm định bản cuối: $(cat "$AD.loss")"
echo "=== HUẤN LUYỆN LẦN 5 XONG $(date '+%F %T')"

if [ -n "${THU:-}" ]; then echo "=== THỬ XONG"; exit 0; fi
sinh () {  # $1 mô hình, $2 phần huấn luyện, $3 đề, $4 tệp ra, $5… tham số thêm
  local M=$1 A=$2 D=$3 RA=$4; shift 4; nguon; echo "--- sinh $(basename "$RA") ($(date '+%T'))"
  VBHC_SOT_BAN=v1.1 VBHC_TRA_CUU=m11 giu_may python3 scripts/chay_mlx.py --model "$M" --adapter "$A" --de "$D" --ra "$RA" --nhiem-vu T1 --phat-lap 1.1 --cua-so-lap 64 --chan-lap-khoi "$@" </dev/null
}
sinh "$MH" "$AD" m21/de_y.jsonl "$KQ/y_$TEN.jsonl" || dung "sinh đề có ý chỉ đạo"
sinh "$MH" "$AD" m3/test_de.jsonl "$KQ/p20_${TEN}_m3.jsonl" --tra-cuu || dung "sinh m3"
sinh "$MH" "$AD" m12/de.jsonl "$KQ/p20_${TEN}_m12.jsonl" --tra-cuu || dung "sinh m12"
K8="$R/m21_30b"; if [ -s "$K8/hc_30b_goc.jsonl" ]; then echo "--- kiểm bậc 4: tắt phần huấn luyện thì có về đúng mô hình gốc không ($(date '+%T'))"; giu_may python3 scripts/kiem_bac4.py --model "$MH" --adapter "$AD" --goc "$K8/hc_30b_goc.jsonl" </dev/null || echo "(không kiểm được bậc 4)"; fi
# 14B làm cùng 36 đề có ý chỉ đạo. Lần 4 bỏ qua bước này vì phép kiểm "còn mô hình không" đòi cả tệp phụ không bao giờ được tải.
B4="$R/qd62/tot_nhat_B4_14b_m17"; Y4="$K8/y_B4_14b_m17.jsonl"; mkdir -p "$K8"
if [ -f "$B4/adapters.safetensors" ] && HF_HUB_OFFLINE=1 python3 -c "from mlx_lm.utils import hf_repo_to_path as h; h('mlx-community/Qwen3-14B-4bit')" >/dev/null 2>&1; then
  HF_HUB_OFFLINE=1 sinh mlx-community/Qwen3-14B-4bit "$B4" m21/de_y.jsonl "$Y4" || echo "(14B không làm được đề có ý chỉ đạo, bỏ qua)"
else echo "(mô hình 14B không còn trên máy: chưa so được 36 đề có ý chỉ đạo với 14B)"; fi
[ -s "$Y4" ] || Y4=""; Q=ket_qua/qd62
for x in qd72_do so_ngoai_de; do
  python3 scripts/$x.py do $TEN "$KQ/p20_${TEN}_m3.jsonl" "$KQ/p20_${TEN}_m12.jsonl" "$KQ/y_$TEN.jsonl" </dev/null
  python3 scripts/$x.py do B4_14b_m17 $Q/p20_B4_14b_m17_m3.jsonl $Q/p20_B4_14b_m17_m12.jsonl ${Y4:+"$Y4"} </dev/null
  python3 scripts/$x.py cong $TEN B4_14b_m17 </dev/null
done
echo "=== 30B LẦN 5 XONG $(date '+%F %T'). Báo Claude: \"30b lần 5 xong\"."
