#!/bin/bash
# QĐ-70 · Bản 30B lần 3 (B7): học tiếp từ B6 trên dữ liệu m20: câu trả lời chủ quyền ba phần, không nhớ số hiệu bằng trí nhớ, câu thường không dẫn luật.
#   curl -fsSL https://raw.githubusercontent.com/nclamvn/vbhc-benchmark/main/scripts/chay_30b_lan3_mac.sh | bash
# Tự làm hết: mô hình nền trả lời câu hỏi thường → ghép dữ liệu → học 5 phần → ba đề kiểm → 194 bài soạn thảo.
# Bị ngắt thì dán lại đúng lệnh này. Cắm sạc, mở nắp, chỉ mở Terminal và Claude, để máy yên.
set -u
GOC="${GOC:-$HOME/Documents/vbhc-benchmark}"; R="${R:-$HOME/Documents/vbhc-ketqua}"; KQ="${KQ:-$R/m20_30b}"
GOC_MH="${GOC_MH:-$R/moe_hf/ban_tai/Qwen3-30B-A3B-Instruct-2507-4bit}"; TU="${TU:-$R/m19_30b/tot_nhat}"; SO_PHAN=5; TEN=B7_30b_m20
if pgrep -f 'ban_tai/Qwen3-30B-A3B|m19_30b/nen|m20_30b/nen' >/dev/null 2>&1; then echo "=== CHƯA CHẠY: đã có một lượt 30B đang chạy trên máy này. Đợi Terminal kia hiện \"30B XONG\" rồi dán lại lệnh."; exit 1; fi
mkdir -p "$KQ"; exec > >(tee -a "$KQ/nhat_ky.txt") 2>&1
echo "=== 30B LẦN 3 bắt đầu $(date '+%F %T')"
dung () { echo "=== 30B LẦN 3 DỪNG VÌ LỖI $(date '+%F %T'): $1. Không xoá gì. Dán lại lệnh để làm tiếp, hoặc báo Claude."; exit 1; }
cd "$GOC" || dung "không thấy $GOC"
if [ -z "${THU:-}" ]; then
  git pull -q --ff-only </dev/null || dung "git pull không được"
  source .venv/bin/activate || dung "thiếu .venv"
fi
[ -f "$GOC_MH/config.json" ] || dung "thiếu mô hình nền ở $GOC_MH"
[ -f "$TU/adapters.safetensors" ] || dung "thiếu bản B6 ở $TU"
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

if [ -z "${THU:-}" ]; then
  bam () { shasum -a 256 "$1" 2>/dev/null | cut -c1-16; }
  [ "$(bam m17/train.jsonl)" = "fc17c787e401762a" ] || dung "m17 khác bản đã kiểm"
  python3 scripts/m20_du_lieu.py </dev/null || dung "dựng m20"
  [ "$(bam m20/phap_luat_train.jsonl)" = "038fa5937b033c14" ] || dung "dữ liệu m20 khác bản đã kiểm"
fi
if [ ! -f "$KQ/ghep_xong" ]; then
  echo "--- mô hình nền trả lời câu hỏi thường ($(date '+%T'))"
  giu_may python3 scripts/m20_du_lieu.py nen --model "$MH" --ra "$KQ/tra_loi_nen.jsonl" ${THU_NEN:-} </dev/null || dung "mô hình nền trả lời"
  python3 scripts/m20_du_lieu.py ghep "$KQ/tra_loi_nen.jsonl" </dev/null || dung "ghép dữ liệu"
  rm -f "$KQ"/phan_*/xong; touch "$KQ/ghep_xong"
fi
[ -f m20/phan_5/train.jsonl ] || { python3 scripts/m20_du_lieu.py ghep "$KQ/tra_loi_nen.jsonl" </dev/null || dung "ghép lại dữ liệu"; }

for p in $(seq 1 $SO_PHAN); do
  AD="$KQ/phan_$p"; TRUOC="$KQ/phan_$((p - 1))/adapters.safetensors"; [ "$p" = 1 ] && TRUOC="$TU/adapters.safetensors"
  if [ -f "$AD/xong" ]; then echo "--- phần $p/$SO_PHAN đã xong, bỏ qua"; continue; fi
  N=$(python3 - "$p" "$KQ/phan_$p.yaml" "$SO_PHAN" <<'PY'
import math, sys
p, ra, k = int(sys.argv[1]), sys.argv[2], int(sys.argv[3])
n = [sum(1 for _ in open(f'm20/phan_{i}/train.jsonl', encoding='utf-8')) for i in range(1, k + 1)]
lr = lambda t: 1e-6 + 0.5 * (1e-5 - 1e-6) * (1 + math.cos(math.pi * t / sum(n)))
a = sum(n[:p - 1]); b = a + n[p - 1]
open(ra, 'w').write('lora_parameters:\n  rank: 16\n  dropout: 0.05\n  scale: 20.0\n  keys: ["self_attn.q_proj", "self_attn.k_proj", "self_attn.v_proj", "self_attn.o_proj"]\n'
  f'lr_schedule:\n  name: cosine_decay\n  warmup: {20 if p == 1 else 10}\n  warmup_init: {lr(a) / 10:.3e}\n  arguments: [{lr(a):.4e}, {n[p - 1]}, {lr(b):.4e}]\n')
print(n[p - 1])
PY
) || dung "cấu hình phần $p"
  nguon
  OK=0
  for lan in 1 2 3 4; do
    echo "--- phần $p/$SO_PHAN: $N vòng, lần $lan ($(date '+%T')), swap $(swap) MB"
    LOG="$KQ/phan_${p}_lan_$lan.log"
    if [ "$lan" -gt 1 ]; then export MLX_MAX_OPS_PER_BUFFER=2 MLX_MAX_MB_PER_BUFFER=256; sleep "${NGHI:-60}"; fi
    giu_may python3 - -c "$KQ/phan_$p.yaml" --model "$MH" --train --data "m20/phan_$p" --iters "$N" --batch-size 1 --num-layers 16 \
      --max-seq-length 3072 --grad-checkpoint --mask-prompt --steps-per-report 20 --steps-per-eval 100000 --val-batches 1 --save-every 100000 \
      --seed "$((30 + p))" --adapter-path "$AD" --resume-adapter-file "$TRUOC" > "$LOG" 2>&1 <<'PY'
import runpy, sys, mlx.core as mx
sys.argv = ['mlx_lm.lora'] + sys.argv[1:]
try: runpy.run_module('mlx_lm.lora', run_name='__main__')
finally: print('PEAK_GB %.2f' % (mx.get_peak_memory() / 1e9), flush=True)
PY
    MA=$?; unset MLX_MAX_OPS_PER_BUFFER MLX_MAX_MB_PER_BUFFER
    TT=$(python3 - "$LOG" "$AD/adapters.safetensors" "$MA" <<'PY'
import os, re, sys
s = re.sub(r'\x1b\[[0-9;]*m', '', open(sys.argv[1], encoding='utf-8', errors='ignore').read()).replace('\r', '\n')
l = re.findall(r'^\s*(\d+)\s+([\d.]+|nan)\s*[▲▼=]?\s+([\d.,]+)\s+[\d.,]+k?\s*$', s, re.M) or re.findall(r'Iter (\d+): Train loss ([\d.]+|nan).*?Tokens/sec ([\d.,]+)', s)
pk = re.findall(r'PEAK_GB ([\d.]+)', s)
loi = 'nan' if any(x[1] == 'nan' for x in l) else 'bo_nho' if re.search(r'out of memory|Insufficient Memory', s, re.I) else 'gpu_bi_ngat' if 'ImpactingInteractivity' in s else 'ma_thoat_' + sys.argv[3] if sys.argv[3] != '0' else 'thieu_so_do' if not l or not os.path.exists(sys.argv[2]) else ''
print(loi or 'OK', '| loss', ' '.join(x[1] for x in l), '| tok/s', l[-1][2] if l else '?', '| đỉnh', pk[-1] if pk else '?', 'GB')
PY
)
    echo "KQ phần $p: $TT (swap $(swap) MB, $(date '+%T'))"
    case "$TT" in OK*) OK=1; touch "$AD/xong"; break;; nan*) dung "loss nan ở phần $p";; esac
  done
  [ "$OK" = 1 ] || dung "phần $p không xong sau 4 lần, xem $LOG"
done
AD="$KQ/tot_nhat"; mkdir -p "$AD"; cp "$KQ/phan_$SO_PHAN/adapters.safetensors" "$KQ/phan_$SO_PHAN/adapter_config.json" "$AD/" || dung "chép bản cuối"
echo "=== HUẤN LUYỆN LẦN 3 XONG $(date '+%F %T')"

nguon
echo "--- sinh ba đề kiểm ($(date '+%T'))"
giu_may python3 scripts/m20_do.py sinh --model "$MH" --adapter "$AD" --ra "$KQ" ${TOI_DA:+--toi-da $TOI_DA} </dev/null || dung "sinh đề kiểm"
python3 scripts/m20_do.py cham "$KQ" </dev/null
if [ -z "${THU:-}" ]; then
  for B in m3:m3/test_de.jsonl m12:m12/de.jsonl; do
    nguon
    echo "--- sinh bài soạn thảo ${B%%:*} ($(date '+%T'))"
    VBHC_SOT_BAN=v1.1 VBHC_TRA_CUU=m11 giu_may python3 scripts/chay_mlx.py --model "$MH" --adapter "$AD" --de "${B#*:}" --ra "$KQ/p20_${TEN}_${B%%:*}.jsonl" \
      --nhiem-vu T1 --phat-lap 1.1 --cua-so-lap 64 --chan-lap-khoi --tra-cuu </dev/null || dung "sinh bài ${B%%:*}"
  done
fi
echo "=== 30B LẦN 3 XONG $(date '+%F %T'). Báo Claude: \"30b lần 3 xong\"."
