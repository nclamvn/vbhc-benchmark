#!/bin/bash
# QĐ-68 · Huấn luyện QLoRA Qwen3-30B-A3B-Instruct-2507 (4-bit) trên MacBook Pro M1 Max 32 GB: soạn thảo + hỏi đáp pháp luật + chủ quyền biển đảo.
#   curl -fsSL https://raw.githubusercontent.com/nclamvn/vbhc-benchmark/main/scripts/chay_30b_mac.sh | bash
# Một lệnh làm hết: dựng dữ liệu → huấn luyện 6 phần (mỗi dòng dữ liệu dùng đúng một lần) → chọn checkpoint → sinh đề kiểm → sinh 194 bài soạn thảo.
# Bị ngắt thì dán lại đúng lệnh này: phần nào xong được giữ, chỉ làm lại phần dở. Cắm sạc, mở nắp, chỉ mở Terminal và Claude, để máy yên.
set -u
GOC="${GOC:-$HOME/Documents/vbhc-benchmark}"; R="$HOME/Documents/vbhc-ketqua"; KQ="${KQ:-$R/m18_30b}"
MH="${MH:-$R/moe_hf/ban_tai/Qwen3-30B-A3B-Instruct-2507-4bit}"; SO_PHAN=6; TEN=B5_30b_m18
if pgrep -f 'ban_tai/Qwen3-30B-A3B' >/dev/null 2>&1; then echo "=== CHƯA CHẠY: đã có một lượt 30B đang chạy trên máy này. Đợi nó xong, đừng dán lệnh lần nữa."; exit 1; fi
mkdir -p "$KQ"; exec > >(tee -a "$KQ/nhat_ky.txt") 2>&1
echo "=== HUẤN LUYỆN 30B bắt đầu $(date '+%F %T')"
dung () { echo "=== 30B DỪNG VÌ LỖI $(date '+%F %T'): $1. Không xoá gì. Dán lại lệnh để làm tiếp, hoặc báo Claude."; exit 1; }
cd "$GOC" || dung "không thấy $GOC"
if [ -z "${THU:-}" ]; then
  git pull -q --ff-only </dev/null || dung "git pull không được"
  source .venv/bin/activate || dung "thiếu .venv"
  [ -f "$MH/config.json" ] || dung "thiếu mô hình 30B ở $MH"
fi
trong_gb () { df -g "$HOME" 2>/dev/null | awk 'NR==2{print $4}'; }; T=$(trong_gb); echo "ổ trống ${T:-?} GB"; [ "${T:-99}" -ge 6 ] || dung "ổ còn dưới 6 GB"
unset MLX_MAX_OPS_PER_BUFFER MLX_MAX_MB_PER_BUFFER

if [ -z "${THU:-}" ]; then
  bam () { shasum -a 256 "$1" 2>/dev/null | cut -c1-16; }
  if [ "$(bam m17/train.jsonl)" != "fc17c787e401762a" ]; then
    python3 scripts/m16_du_lieu_l13.py >/dev/null </dev/null && python3 scripts/m17_du_lieu.py >/dev/null </dev/null || dung "dựng m17"
  fi
  [ "$(bam m17/train.jsonl)" = "fc17c787e401762a" ] || dung "m17 khác bản đã kiểm"
  python3 scripts/m18_phap_luat.py --ghep </dev/null || dung "dựng m18"
  H=$(cat m18/phan_*/train.jsonl | shasum -a 256 | cut -c1-16); echo "dữ liệu m18: $H"
  [ "$H" = "ab26277455d9b7bb" ] || dung "dữ liệu m18 khác bản đã kiểm"
fi

cau_hinh () {  # LR toàn cục: khởi động 50 vòng rồi cosine 1e-5 → 1e-6 trên cả 6 phần; mỗi phần lấy đúng đoạn của mình
  python3 - "$1" "$KQ/phan_$1.yaml" m18 "$SO_PHAN" <<'PY'
import math, sys
p, ra, d, k = int(sys.argv[1]), sys.argv[2], sys.argv[3], int(sys.argv[4])
n = [sum(1 for _ in open(f'{d}/phan_{i}/train.jsonl', encoding='utf-8')) for i in range(1, k + 1)]
lr = lambda t: 1e-6 + 0.5 * (1e-5 - 1e-6) * (1 + math.cos(math.pi * t / sum(n)))
a = sum(n[:p - 1]); b = a + n[p - 1]; w = 50 if p == 1 else 10
open(ra, 'w').write('lora_parameters:\n  rank: 16\n  dropout: 0.05\n  scale: 20.0\n  keys: ["self_attn.q_proj", "self_attn.k_proj", "self_attn.v_proj", "self_attn.o_proj"]\n'
  f'lr_schedule:\n  name: cosine_decay\n  warmup: {w}\n  warmup_init: {1e-7 if p == 1 else lr(a) / 10:.3e}\n  arguments: [{lr(a):.4e}, {n[p - 1]}, {lr(b):.4e}]\n')
print(n[p - 1])
PY
}
swap () { sysctl -n vm.swapusage 2>/dev/null | sed -E 's/.*used = ([0-9.]+)M.*/\1/'; }
giu_may () { if command -v caffeinate >/dev/null; then caffeinate -ims "$@"; else "$@"; fi; }

for p in $(seq 1 $SO_PHAN); do
  AD="$KQ/phan_$p"; TRUOC="$KQ/phan_$((p - 1))/adapters.safetensors"
  if [ -f "$AD/xong" ]; then echo "--- phần $p/$SO_PHAN đã xong, bỏ qua"; continue; fi
  N=$(cau_hinh "$p") || dung "cấu hình phần $p"
  OK=0
  for lan in 1 2 3 4; do
    echo "--- phần $p/$SO_PHAN: $N vòng, lần $lan ($(date '+%T')), swap $(swap) MB"
    LOG="$KQ/phan_${p}_lan_$lan.log"
    # lần 2 trở đi: chia lệnh GPU nhỏ để macOS không ngắt (DECISIONS M9)
    if [ "$lan" -gt 1 ]; then export MLX_MAX_OPS_PER_BUFFER=2 MLX_MAX_MB_PER_BUFFER=256; sleep "${NGHI:-60}"; fi
    giu_may python3 - -c "$KQ/phan_$p.yaml" --model "$MH" --train --data "m18/phan_$p" --iters "$N" --batch-size 1 --num-layers 16 \
      --max-seq-length 3072 --grad-checkpoint --mask-prompt --steps-per-report 20 --steps-per-eval 100000 --val-batches 1 --save-every 100000 \
      --seed "$p" --adapter-path "$AD" $([ "$p" -gt 1 ] && echo --resume-adapter-file "$TRUOC") > "$LOG" 2>&1 <<'PY'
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
echo "=== HUẤN LUYỆN XONG $(date '+%F %T')"

# chọn checkpoint: mặc định phần 6; chỉ lấy phần 4 hoặc 5 khi loss trên đủ 111 bài kiểm định thấp hơn phần 6 quá 0,01
for p in 4 5 6; do
  F="$KQ/loss_$p.txt"; [ -s "$F" ] && continue
  echo "--- đo loss kiểm định phần $p ($(date '+%T'))"
  giu_may mlx_lm.lora --model "$MH" --adapter-path "$KQ/phan_$p" --data "m18/phan_$p" --test --test-batches "${TB:--1}" --batch-size 1 --max-seq-length 3072 --mask-prompt </dev/null > "$KQ/loss_$p.log" 2>&1 || dung "đo loss phần $p"
  python3 - "$KQ/loss_$p.log" > "$F" <<'PY' || { rm -f "$F"; dung "không đọc được loss phần $p"; }
import re, sys
s = re.sub(r'\x1b\[[0-9;]*m', '', open(sys.argv[1], encoding='utf-8', errors='ignore').read())
print(re.findall(r'[Tt]est\s+loss\s*[:\s]\s*([\d.]+)', s)[-1].rstrip('.'))
PY
done
CHON=$(python3 -c "
v={p:float(open('$KQ/loss_%d.txt'%p).read()) for p in (4,5,6)}; b=min(v,key=v.get); print(b if v[b]<v[6]-0.01 else 6)" </dev/null) || dung "chọn checkpoint"
echo "loss kiểm định: 4=$(cat "$KQ/loss_4.txt") 5=$(cat "$KQ/loss_5.txt") 6=$(cat "$KQ/loss_6.txt") → chọn phần $CHON"
AD="$KQ/tot_nhat"; mkdir -p "$AD"; cp "$KQ/phan_$CHON/adapters.safetensors" "$KQ/phan_$CHON/adapter_config.json" "$AD/" || dung "chép checkpoint"

echo "--- sinh đề kiểm chủ quyền, pháp luật, câu chung ($(date '+%T'))"
giu_may python3 scripts/m18_do.py sinh --model "$MH" --adapter "$AD" --ra "$KQ/kiem_m18.jsonl" ${TOI_DA:+--toi-da $TOI_DA} </dev/null || dung "sinh đề kiểm"
python3 scripts/m18_do.py cham "$KQ/kiem_m18.jsonl" </dev/null
if [ -z "${THU:-}" ]; then
  for B in m3:m3/test_de.jsonl m12:m12/de.jsonl; do
    echo "--- sinh bài soạn thảo ${B%%:*} ($(date '+%T'))"
    VBHC_SOT_BAN=v1.1 VBHC_TRA_CUU=m11 giu_may python3 scripts/chay_mlx.py --model "$MH" --adapter "$AD" --de "${B#*:}" --ra "$KQ/p20_${TEN}_${B%%:*}.jsonl" \
      --nhiem-vu T1 --phat-lap 1.1 --cua-so-lap 64 --chan-lap-khoi --tra-cuu </dev/null || dung "sinh bài ${B%%:*}"
  done
fi
echo "=== 30B XONG $(date '+%F %T'). Báo Claude: \"30b xong\"."
