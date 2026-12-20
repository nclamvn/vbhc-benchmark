#!/bin/bash
# QĐ-66 · Đo thử huấn luyện QLoRA mô hình MoE cỡ 30B trên MacBook Pro M1 Max 32 GB (A0 cho mô hình 30B).
# Chạy:  curl -fsSL https://raw.githubusercontent.com/nclamvn/vbhc-benchmark/main/scripts/do_moe_mac.sh | bash
# Để máy RẢNH suốt lúc chạy (macOS ngắt GPU khi máy bị dùng việc khác). Cắm sạc, mở nắp.
#
#   M1  mlx-community/Qwen3-30B-A3B-mixed-3-4bit  (~14,0 GB)  → bản nén trộn 3/4-bit, rẻ nhất
#   M2  mlx-community/Qwen3-30B-A3B-4bit-DWQ      (~17,2 GB)  → 4-bit chưng cất
#   (Qwen3.6-35B-A3B 4-bit DWQ ~20,7 GB: chỉ thử khi THEM_36=1 và ổ còn đủ chỗ)
# Mỗi mô hình: 30 vòng LoRA, 16 lớp, độ dài 2048 rồi 3072 token, đo đỉnh bộ nhớ, swap, tốc độ.
# Mô hình tải vào thư mục riêng ~/Documents/vbhc-ketqua/moe_hf; đo xong mô hình nào KHÔNG đạt thì xoá chính thư mục tải của nó để lấy chỗ.
set -u
GOC="$HOME/Documents/vbhc-benchmark"; KQ="$HOME/Documents/vbhc-ketqua/do_moe"; HF="$HOME/Documents/vbhc-ketqua/moe_hf"
mkdir -p "$KQ" "$HF"; exec > >(tee -a "$KQ/nhat_ky.txt") 2>&1
echo "=== DO MoE bắt đầu $(date '+%F %T')"
cd "$GOC" || { echo "LỖI: không thấy $GOC"; exit 1; }
git pull -q --ff-only 2>/dev/null || echo "(không pull được, dùng bản đang có)"
source .venv/bin/activate || { echo "LỖI: thiếu .venv"; exit 1; }
python3 -c "import mlx.core as mx, importlib.metadata as m; print('mlx', mx.__version__, '| mlx-lm', m.version('mlx-lm'))"
export HF_HOME="$HF"
[ -f m7b/train.jsonl ] || xz -dkf m7b/train.jsonl.xz
DL="$KQ/du_lieu"; mkdir -p "$DL"; head -n 200 m16/train.jsonl > "$DL/train.jsonl" 2>/dev/null || head -n 200 m7b/train.jsonl > "$DL/train.jsonl"
head -n 20 m16/valid.jsonl > "$DL/valid.jsonl" 2>/dev/null || head -n 20 m7b/valid.jsonl > "$DL/valid.jsonl"
printf 'lora_parameters:\n  rank: 16\n  dropout: 0.05\n  scale: 20.0\n' > "$KQ/lora.yaml"

trong_gb () { df -g "$HOME" | awk 'NR==2{print $4}'; }

chay () {  # $1 tên, $2 mô hình, $3 độ dài
  local TEN=$1 MH=$2 DAI=$3 LOG="$KQ/$1.log"
  if grep -q "^KQ $TEN " "$KQ/tong.txt" 2>/dev/null; then echo "--- $TEN đã có, bỏ qua"; return; fi
  echo "--- $TEN: $MH, 16 lớp, $DAI token, 30 vòng ($(date '+%T')), ổ trống $(trong_gb) GB"
  local SW0; SW0=$(sysctl -n vm.swapusage | sed -E 's/.*used = ([0-9.]+)M.*/\1/'); local T0; T0=$(date +%s)
  caffeinate -ims python3 - "$MH" "$DAI" "$DL" "$KQ/ad_$TEN" "$KQ/lora.yaml" > "$LOG" 2>&1 <<'PY'
import sys, runpy, mlx.core as mx
mh, dai, dl, ad, cfg = sys.argv[1:6]
sys.argv = ['mlx_lm.lora', '-c', cfg, '--model', mh, '--train', '--data', dl, '--iters', '30', '--batch-size', '1',
            '--num-layers', '16', '--max-seq-length', dai, '--grad-checkpoint', '--mask-prompt',
            '--learning-rate', '1e-5', '--steps-per-report', '5', '--steps-per-eval', '100000',
            '--val-batches', '1', '--save-every', '100000', '--adapter-path', ad]
try:
    runpy.run_module('mlx_lm.lora', run_name='__main__')
finally:
    f = getattr(mx, 'get_peak_memory', None) or mx.metal.get_peak_memory
    print('PEAK_GB %.2f' % (f() / 1e9), flush=True)
PY
  local MA=$? T1; T1=$(date +%s); local SW1; SW1=$(sysctl -n vm.swapusage | sed -E 's/.*used = ([0-9.]+)M.*/\1/')
  python3 - "$TEN" "$LOG" "$MA" "$((T1-T0))" "$SW0" "$SW1" >> "$KQ/tong.txt" <<'PY'
import re, sys
ten, log, ma, giay, sw0, sw1 = sys.argv[1:7]
s = re.sub(r'\x1b\[[0-9;]*m', '', open(log, encoding='utf-8', errors='ignore').read()).replace('\r', '\n')
tps = [float(m.group(1)) for m in re.finditer(r'^\s*\d+\s+[\d.]+\s*[▲▼]?\s+([\d.]+)\s+[\d.]+k?\s*$', s, re.M)] + [float(x) for x in re.findall(r'Tokens/sec ([\d.]+)', s)]
pk = re.findall(r'PEAK_GB ([\d.]+)', s) or re.findall(r'Peak mem ([\d.]+) GB', s)
tr = re.findall(r'Trainable parameters: ([\d.]+)% \(([\d.]+)M', s)
loi = bool(re.search(r'out of memory|Insufficient Memory|OutOfMemory|ImpactingInteractivity|Traceback', s, re.I))
tb = sum(tps[1:]) / len(tps[1:]) if len(tps) > 1 else (tps[0] if tps else 0)
dat = ma == '0' and not loi and pk and float(pk[-1]) <= 24 and float(sw1) <= float(sw0)
print(f'KQ {ten} ma_thoat={ma} giay={giay} tok_s_tb={tb:.1f} dinh_GB={pk[-1] if pk else "?"} swap_MB={sw0}->{sw1} '
      f'loi={loi} tham_so_hoc_M={tr[-1][1] if tr else "?"} cong={"DAT" if dat else "KHONG_DAT"}')
PY
  tail -n 1 "$KQ/tong.txt"
}

do_mo_hinh () {  # $1 nhãn, $2 repo, $3 GB cần
  local N=$1 R=$2 CAN=$3
  [ "$(trong_gb)" -ge "$((CAN + 4))" ] || { echo "=== BỎ $N: ổ chỉ còn $(trong_gb) GB, cần ~$((CAN + 4)) GB"; return; }
  chay "${N}_2048" "$R" 2048
  chay "${N}_3072" "$R" 3072
  if ! grep -q "^KQ ${N}_2048 .*cong=DAT" "$KQ/tong.txt"; then
    local D="$HF/hub/models--${R//\//--}"; echo "--- $N không đạt ở 2048 token: xoá bản tải $D để lấy chỗ"; rm -rf "$D"
  fi
}

do_mo_hinh M1 mlx-community/Qwen3-30B-A3B-mixed-3-4bit 14
do_mo_hinh M2 mlx-community/Qwen3-30B-A3B-4bit-DWQ 17
[ "${THEM_36:-0}" = "1" ] && do_mo_hinh M3 mlx-community/Qwen3.6-35B-A3B-4bit-DWQ 21

echo "=== TÓM TẮT"; cat "$KQ/tong.txt"
echo "Cổng mỗi cấu hình: mã thoát 0, không lỗi GPU/hết bộ nhớ, đỉnh ≤ 24 GB, swap không tăng."
echo "=== DO MoE XONG $(date '+%F %T'). Báo Claude: \"moe xong\"."
