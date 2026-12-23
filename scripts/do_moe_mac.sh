#!/bin/bash
# QĐ-66 · Đo thử (A0) huấn luyện QLoRA mô hình MoE Qwen3-30B-A3B trên MacBook Pro M1 Max 32 GB. BẢN 2.
# Chạy:  curl -fsSL https://raw.githubusercontent.com/nclamvn/vbhc-benchmark/main/scripts/do_moe_mac.sh | bash
# Để máy RẢNH suốt lúc chạy (macOS ngắt GPU khi máy bị dùng việc khác). Cắm sạc, mở nắp.
#
# Bản 2 sửa theo bản thẩm định docs/tham_dinh_30b_macbook.md, TRƯỚC khi có phép đo nào:
#   - Dữ liệu đo là 30 bài DÀI NHẤT của tập huấn luyện: mọi vòng đều là trường hợp xấu về bộ nhớ.
#   - Khai rõ nơi gắn LoRA (bản 1 không khai, mlx-lm sẽ gắn vào mọi lớp kể cả 128 chuyên gia và bộ định tuyến):
#       A  hạng 16, chỉ attention (q,k,v,o)                      ~4,5 triệu tham số học
#       C  hạng 4, attention + chuyên gia, không bộ định tuyến    ~70 triệu
#       B  hạng 16, attention + chuyên gia, không bộ định tuyến   ~281 triệu (chỉ đo khi đỉnh A + 4,5 GB còn dưới trần)
#   - Trần = min(24 GB, giới hạn bộ nhớ ghim do máy báo). ĐẠT: đỉnh ≤ 90% trần. SÁT: đỉnh ≤ trần. Swap được tăng tối đa 256 MB.
#   - Ba nền, đo lần lượt (ổ máy chỉ còn ~22 GB nên mỗi lúc chỉ giữ một bản tải):
#       M1  mlx-community/Qwen3-30B-A3B-mixed-3-4bit           14,0 GB · 3,67 bit, bộ định tuyến 3 bit, không chưng cất
#       M3  mlx-community/Qwen3-30B-A3B-Instruct-2507-4bit     17,2 GB · 4 bit, bộ định tuyến 8 bit, bản Qwen3 tháng 7/2025
#       M2  mlx-community/Qwen3-30B-A3B-4bit-DWQ               17,2 GB · 4 bit chưng cất từ bản 6 bit, bộ định tuyến 4 bit
#   - Script CHỈ xoá bản tải của chính nó (trong moe_hf), và chỉ khi mô hình đó đã đo xong mà ổ không đủ chỗ cho nền kế tiếp.
#     Lượt nào (A, C, B hay A/2.048) gặp lỗi ngoài bộ nhớ hoặc thiếu kết quả thì script dừng ngay: không xoá gì,
#     không sang nền kế, không báo XONG. Nền được chọn sẽ tải lại khi huấn luyện.
set -u
LAI=0; [ "${1:-}" = "lai" ] && LAI=1   # bash -s lai: chỉ đo lại M3, một lần
GOC="$HOME/Documents/vbhc-benchmark"; KQ="$HOME/Documents/vbhc-ketqua/do_moe"; HF="$HOME/Documents/vbhc-ketqua/moe_hf"
if pgrep -f 'ban_tai/Qwen3-30B-A3B' >/dev/null 2>&1; then
  echo "=== CHƯA CHẠY: một lượt đo khác đang chạy trên máy này. Đợi nó xong rồi dán lại lệnh. Không có gì bị thay đổi."; exit 1
fi
mkdir -p "$KQ" "$HF"; exec > >(tee -a "$KQ/nhat_ky.txt") 2>&1
echo "=== DO MoE bản 2 bắt đầu $(date '+%F %T')"
cd "$GOC" || { echo "LỖI: không thấy $GOC"; exit 1; }
git pull -q --ff-only </dev/null 2>/dev/null || echo "(không pull được, dùng bản đang có)"
source .venv/bin/activate || { echo "LỖI: thiếu .venv"; exit 1; }
export HF_HOME="$HF"
python3 - <<'PY' | tee "$KQ/may.txt"
import mlx.core as mx, platform, importlib.metadata as m
d = mx.device_info(); g = 1e9
print('mlx', mx.__version__, '| mlx-lm', m.version('mlx-lm'), '| macOS', platform.mac_ver()[0],
      '| RAM %.1f GB' % (d.get('memory_size', 0) / g), '| GHIM_GB %.2f' % (d.get('max_recommended_working_set_size', 0) / g))
PY
GHIM=$(sed -nE 's/.*GHIM_GB ([0-9.]+).*/\1/p' "$KQ/may.txt" | tail -n 1); GHIM=${GHIM:-24}; case "$GHIM" in 0|0.0|0.00) GHIM=24;; esac
TRAN=$(python3 -c "print('%.2f' % min(24.0, float('$GHIM')))" </dev/null)
echo "giới hạn ghim $GHIM GB → trần $TRAN GB (ĐẠT ≤ 90% trần; ghim chỉ có hiệu lực từ macOS 15)"

DL="$KQ/du_lieu"; mkdir -p "$DL"
NGUON=m17/train.jsonl; [ -f "$NGUON" ] || NGUON=m16/train.jsonl
[ -f "$NGUON" ] || { [ -f m7b/train.jsonl ] || xz -dkf m7b/train.jsonl.xz; NGUON=m7b/train.jsonl; }
python3 - "$NGUON" "$DL/train.jsonl" <<'PY'
import sys
d = sorted(open(sys.argv[1], encoding='utf-8'), key=len, reverse=True)[:30]
open(sys.argv[2], 'w', encoding='utf-8').writelines(d)
print('dữ liệu đo: 30 bài dài nhất của', sys.argv[1], '| ký tự mỗi dòng từ', len(d[-1]), 'đến', len(d[0]), '(với m17: 2.679–2.982 token)')
PY
V=m17/valid.jsonl; [ -f "$V" ] || V=m16/valid.jsonl; [ -f "$V" ] || V=m7b/valid.jsonl; head -n 20 "$V" > "$DL/valid.jsonl"
ATT='"self_attn.q_proj", "self_attn.k_proj", "self_attn.v_proj", "self_attn.o_proj"'
EXP='"mlp.switch_mlp.gate_proj", "mlp.switch_mlp.up_proj", "mlp.switch_mlp.down_proj"'
printf 'lora_parameters:\n  rank: 16\n  dropout: 0.05\n  scale: 20.0\n  keys: [%s]\n' "$ATT" > "$KQ/lora_A.yaml"
printf 'lora_parameters:\n  rank: 16\n  dropout: 0.05\n  scale: 20.0\n  keys: [%s, %s]\n' "$ATT" "$EXP" > "$KQ/lora_B.yaml"
printf 'lora_parameters:\n  rank: 4\n  dropout: 0.05\n  scale: 20.0\n  keys: [%s, %s]\n' "$ATT" "$EXP" > "$KQ/lora_C.yaml"

trong_gb () { df -g "$HOME" | awk 'NR==2{print $4}'; }
kq_cuoi () { grep "^KQ $1 " "$KQ/tong.txt" 2>/dev/null | tail -n 1; }
truong () { kq_cuoi "$1" | sed -nE "s/.* $2=([^ ]+).*/\1/p"; }   # $1 tên lượt, $2 tên trường
xong () { case "$(truong "$1" cong)" in DAT|SAT|KHONG_DAT) return 0;; *) return 1;; esac; }   # LOI thì được đo lại
qua () { case "$(truong "$1" cong)" in DAT|SAT) return 0;; *) return 1;; esac; }

chay () {  # $1 tên, $2 mô hình, $3 độ dài, $4 cấu hình LoRA (A|B|C)
  local TEN=$1 MH=$2 DAI=$3 CH=$4 LOG="$KQ/$1.log"
  if xong "$TEN"; then echo "--- $TEN đã có kết quả ($(truong "$TEN" cong)), bỏ qua"; return; fi
  echo "--- $TEN: $MH, LoRA cấu hình $CH, 16 lớp, $DAI token, 30 vòng ($(date '+%T')), ổ trống $(trong_gb) GB"
  local SW0; SW0=$(sysctl -n vm.swapusage | sed -E 's/.*used = ([0-9.]+)M.*/\1/'); local T0; T0=$(date +%s)
  caffeinate -ims python3 - "$MH" "$DAI" "$DL" "$KQ/ad_$TEN" "$KQ/lora_$CH.yaml" > "$LOG" 2>&1 <<'PY'
import sys, runpy, mlx.core as mx
mh, dai, dl, ad, cfg = sys.argv[1:6]
sys.argv = ['mlx_lm.lora', '-c', cfg, '--model', mh, '--train', '--data', dl, '--iters', '30', '--batch-size', '1',
            '--num-layers', '16', '--max-seq-length', dai, '--grad-checkpoint', '--mask-prompt',
            '--learning-rate', '1e-5', '--steps-per-report', '5', '--steps-per-eval', '100000',
            '--val-batches', '1', '--save-every', '100000', '--adapter-path', ad]
try:
    runpy.run_module('mlx_lm.lora', run_name='__main__')
finally:
    print('PEAK_GB %.2f' % (mx.get_peak_memory() / 1e9), 'ACTIVE_GB %.2f' % (mx.get_active_memory() / 1e9),
          'CACHE_GB %.2f' % (mx.get_cache_memory() / 1e9), flush=True)
PY
  local MA=$? T1; T1=$(date +%s); local SW1; SW1=$(sysctl -n vm.swapusage | sed -E 's/.*used = ([0-9.]+)M.*/\1/')
  python3 - "$TEN" "$LOG" "$MA" "$((T1-T0))" "$SW0" "$SW1" "$TRAN" >> "$KQ/tong.txt" <<'PY'
import re, sys
ten, log, ma, giay, sw0, sw1, tran = sys.argv[1:8]
tran = float(tran)
try:
    s = re.sub(r'\x1b\[[0-9;]*m', '', open(log, encoding='utf-8', errors='ignore').read()).replace('\r', '\n')
    so = lambda x: float(x.replace(',', ''))
    tps = [so(m.group(1)) for m in re.finditer(r'^\s*\d+\s+[\d.]+\s*[▲▼]?\s+([\d.,]+)\s+[\d.,]+k?\s*$', s, re.M)] + [so(x) for x in re.findall(r'Tokens/sec ([\d.,]+)', s)]
    pk = re.findall(r'PEAK_GB ([\d.]+)', s)
    tr = re.findall(r'Trainable parameters: ([\d.]+)% \(([\d.]+)M', s)
    het = bool(re.search(r'out of memory|Insufficient Memory|OutOfMemory', s, re.I))
    ngat = bool(re.search(r'ImpactingInteractivity', s))
    tb = sum(tps[1:]) / len(tps[1:]) if len(tps) > 1 else (tps[0] if tps else 0)
    dinh = float(pk[-1]) if pk else None
    swap_ok = float(sw1) - float(sw0) <= 256
    if het: cong, ly = 'KHONG_DAT', 'bo_nho'
    elif ngat: cong, ly = 'LOI', 'gpu_bi_ngat'
    elif ma != '0' or dinh is None or not tr: cong, ly = 'LOI', 'loi_khac'
    elif dinh > tran: cong, ly = 'KHONG_DAT', 'bo_nho'
    elif re.search(r'^\s*\d+\s+nan\b', s, re.M): cong, ly = 'KHONG_DAT', 'loss_nan'
    elif not swap_ok: cong, ly = 'KHONG_DAT', 'swap'
    elif dinh <= 0.9 * tran: cong, ly = 'DAT', '-'
    else: cong, ly = 'SAT', '-'
    print(f'KQ {ten} ma_thoat={ma} giay_ca_tai={giay} tok_s_tb={tb:.1f} dinh_GB={dinh if dinh is not None else "?"} tran_GB={tran:.2f} '
          f'swap_MB={sw0}->{sw1} tham_so_hoc_M={tr[-1][1] if tr else "?"} cong={cong} ly_do={ly}')
except Exception as e:
    print(f'KQ {ten} ma_thoat={ma} cong=LOI ly_do=phan_tich:{type(e).__name__}')
PY
  kq_cuoi "$TEN"
}

noi_tai () { echo "$HF/ban_tai/${1##*/}"; }
da_tai_gb () { local G; G=$(du -sg "$(noi_tai "$1")" 2>/dev/null | cut -f1); echo "${G:-0}"; }

xoa_ban_tai () {  # chỉ xoá thư mục tải của chính script
  local D; D=$(noi_tai "$1")
  case "$D" in "$HOME/Documents/vbhc-ketqua/moe_hf/ban_tai/Qwen3-30B-A3B"*) echo "--- xoá bản tải $D để lấy chỗ cho nền kế tiếp"; rm -rf "$D";; esac
}

dung_loi () {  # $1 nhãn nền, $2 tên lượt: lượt không có kết quả đo hợp lệ → dừng, không xoá gì
  echo "=== DỪNG ở $1: lượt $2 không có kết quả đo hợp lệ (cong=$(truong "$2" cong), ly_do=$(truong "$2" ly_do)). Không xoá gì. Xem $KQ/$2.log rồi chạy lại."
}

do_mo_hinh () {  # $1 nhãn, $2 repo, $3 GB cần, $4 GB nền kế tiếp cần (0 nếu là nền cuối)
  local N=$1 R=$2 CAN=$3 KE=$4 A="${1}_A_3072"
  if [ -f "$KQ/$N.hoan_tat" ]; then echo "--- $N đã đo xong mọi lượt, bỏ qua"; return 0; fi
  if ! xong "$A" && [ "$(( $(trong_gb) + $(da_tai_gb "$R") ))" -lt "$((CAN + 4))" ]; then echo "=== DỪNG ở $N: ổ chỉ còn $(trong_gb) GB, cần ~$((CAN + 4)) GB"; return 1; fi
  local RR=$R; R=$(noi_tai "$RR")
  echo "--- $N: tải và kiểm mã băm $RR ($(date '+%T'))"
  caffeinate -ims python3 scripts/tai_mo_hinh.py "$RR" "$R" "$HF" </dev/null || { echo "=== DỪNG ở $N: tải chưa trọn. Không xoá gì. Chạy lại lệnh, phần đã tải được giữ."; return 1; }
  chay "$A" "$R" 3072 A
  if qua "$A"; then
    chay "${N}_C_3072" "$R" 3072 C
    xong "${N}_C_3072" || { dung_loi "$N" "${N}_C_3072"; return 1; }
    if python3 -c "import sys; sys.exit(0 if float('$(truong "$A" dinh_GB)') + 4.5 <= float('$TRAN') else 1)" </dev/null; then
      chay "${N}_B_3072" "$R" 3072 B
      xong "${N}_B_3072" || { dung_loi "$N" "${N}_B_3072"; return 1; }
    else echo "--- ${N}_B_3072: bỏ, vì đỉnh A + 4,5 GB vượt trần $TRAN GB"; fi
  elif [ "$(truong "$A" cong)" = "KHONG_DAT" ]; then
    if [ "$LAI" = "1" ]; then echo "--- $N: đo lại vẫn không đạt ($(truong "$A" ly_do)). Kết luận chốt, không đo thêm."; date '+%F %T' > "$KQ/$N.hoan_tat"; return 0; fi
    chay "${N}_A_2048" "$R" 2048 A
    xong "${N}_A_2048" || { dung_loi "$N" "${N}_A_2048"; return 1; }
  else
    dung_loi "$N" "$A"; return 1
  fi
  # Tới đây mọi lượt của nền này đều có kết quả đo hợp lệ (DAT, SAT hoặc KHONG_DAT). Chỉ khi đó mới được dọn bản tải.
  date '+%F %T' > "$KQ/$N.hoan_tat"
  if [ "$KE" -gt 0 ] && [ "$(trong_gb)" -lt "$((KE + 4))" ]; then xoa_ban_tai "$RR"; fi
  return 0
}

if [ "$LAI" = "1" ]; then
  # Đo lại ĐÚNG MỘT LẦN nền M3 sau khi khởi động lại máy, ngưỡng giữ nguyên (DECISIONS QĐ-66, ghi trước khi đo).
  # Kèm M2R_C: đo lại cấu hình C của nền DWQ, vì lượt M2_C bị lệnh thứ hai chạy chồng lên lúc 19:44.
  HET=1; D2=$(noi_tai mlx-community/Qwen3-30B-A3B-4bit-DWQ)
  if [ -f "$D2/config.json" ]; then chay M2R_C_3072 "$D2" 3072 C; xong M2R_C_3072 || { dung_loi M2R M2R_C_3072; HET=0; }
  else echo "--- M2R: không thấy bản tải DWQ, bỏ qua"; fi
  if [ "$HET" = "1" ]; then do_mo_hinh M3L mlx-community/Qwen3-30B-A3B-Instruct-2507-4bit 17 0 || HET=0; fi
elif do_mo_hinh M1 mlx-community/Qwen3-30B-A3B-mixed-3-4bit 14 17 &&
   do_mo_hinh M3 mlx-community/Qwen3-30B-A3B-Instruct-2507-4bit 17 17 &&
   do_mo_hinh M2 mlx-community/Qwen3-30B-A3B-4bit-DWQ 17 0; then HET=1; else HET=0; fi

echo "=== TÓM TẮT (trần $TRAN GB)"; grep "^KQ " "$KQ/tong.txt" 2>/dev/null
echo "Cổng: mã thoát 0, không lỗi GPU/hết bộ nhớ, swap tăng không quá 256 MB; ĐẠT khi đỉnh ≤ 90% trần, SÁT khi đỉnh ≤ trần."
if [ "$HET" = "1" ]; then echo "=== DO MoE XONG $(date '+%F %T'). Báo Claude: \"moe xong\"."
else echo "=== DO MoE DỪNG GIỮA CHỪNG $(date '+%F %T'): chưa đo hết, không xoá thêm gì. Báo Claude: \"moe dừng\"."; exit 1; fi
