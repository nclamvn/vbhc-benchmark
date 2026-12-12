#!/bin/bash
# M9: huấn luyện v7 trên tập v7c rồi chấm. Dán vào Terminal:
#   curl -fsSL https://raw.githubusercontent.com/nclamvn/vbhc-benchmark/main/scripts/chay_m9_mac.sh | bash
# Chạy lại cùng lệnh sẽ tiếp tục từ chỗ dừng. Cắm sạc, mở nắp, tắt ứng dụng nặng.
#   A. Thử bộ nhớ: 20 vòng ở khung 6.144 token. Cổng: đỉnh dưới 28 GB, không thì dừng   ~10 phút
#   B. Tinh chỉnh v7 từ v6, 1.500 vòng (in ước tính thời gian sau bước A)
#   C. Chấm: v7 giao thức 2.0 khối bộ máy cũ (so thẳng với v6 đã công bố), v7 và v6 với khối bộ máy v1.1,
#      rồi v7 và v6 trên 20 văn bản mới nhất chưa từng huấn luyện                          ~2,5 giờ
set -u
GOC="$HOME/Documents/vbhc-benchmark"; R="$HOME/Documents/vbhc-ketqua"; KQ="$R/m9"; mkdir -p "$KQ"
exec > >(tee -a "$KQ/nhat_ky.txt") 2>&1
echo "=== M9 bắt đầu $(date '+%F %T')"
git -C "$GOC" pull -q --ff-only || { echo "LỖI: git pull"; exit 1; }
cd "$GOC" || exit 1; source .venv/bin/activate
[ -f m8c_6000/train.jsonl ] || xz -dkf m8c_6000/train.jsonl.xz
python3 -c "n=sum(1 for _ in open('m8c_6000/train.jsonl'));print('tệp huấn luyện v7c:',n,'ví dụ')"
QW="mlx-community/Qwen3-8B-4bit"; V6="$R/m7b/tot_nhat_v6"
[ -f "$V6/adapters.safetensors" ] || { echo "LỖI: thiếu adapter v6 ở $V6"; exit 1; }
export MLX_MAX_OPS_PER_BUFFER=${MLX_MAX_OPS_PER_BUFFER:-2} MLX_MAX_MB_PER_BUFFER=${MLX_MAX_MB_PER_BUFFER:-256}   # chia việc GPU thành lệnh ngắn: tránh macOS ngắt vì "Impacting Interactivity"
CHUNG="--batch-size 1 --num-layers 16 --max-seq-length 6144 --grad-checkpoint --mask-prompt"
# A. thử bộ nhớ
if ! grep -q "=== BỘ NHỚ ĐẠT" "$KQ/nhat_ky.txt"; then
  echo "=== THỬ BỘ NHỚ BẮT ĐẦU"; rm -rf "$KQ/thu_bo_nho"; echo "swap trước: $(sysctl -n vm.swapusage)"
  caffeinate -ims python3 scripts/m9_lora.py --model "$QW" --train --data m8c_6000 -c m8c_6000/qlora_qwen3_v7.yaml --resume-adapter-file "$V6/adapters.safetensors" \
    --iters 20 $CHUNG --steps-per-report 5 --steps-per-eval 1000 --val-batches 1 --save-every 1000 --adapter-path "$KQ/thu_bo_nho" \
  || { echo "LỖI khi thử bộ nhớ (có thể thiếu bộ nhớ). Gửi tệp $KQ/nhat_ky.txt"; exit 1; }
  echo "swap sau: $(sysctl -n vm.swapusage)"
  python3 - "$KQ/nhat_ky.txt" <<'PY' || exit 1
import re, sys
log = re.sub(r'\x1b\[[0-9;]*m', '', open(sys.argv[1], encoding='utf-8', errors='ignore').read().replace('\r', '\n'))
log = log[log.rindex('=== THỬ BỘ NHỚ BẮT ĐẦU'):]
mem = [float(x) for x in re.findall(r'Peak mem ([\d.]+) GB', log)]
dong = [(int(a), float(b), float(c)) for a, b, c in re.findall(r'^\s*(\d+)\s+[\d.]+\s+\S+\s+([\d.]+)\s+([\d.]+)k\s*$', log, re.M)]   # vòng, tok/s, nghìn token đã học
if not mem: sys.exit('LỖI: không đọc được bộ nhớ đỉnh. Gửi nhật ký.')
dinh = max(mem); gio = None
if dong:
    tb_tok = dong[-1][2] * 1000 / dong[-1][0]; toc = sum(x[1] for x in dong) / len(dong); gio = 1500 * tb_tok / toc / 3600
    print(f'trung bình {tb_tok:.0f} token mỗi vòng, {toc:.0f} token/giây')
sw = re.findall(r'swap (trước|sau): total = [\d.]+M\s+used = ([\d.]+)M', log)
tang = float(sw[-1][1]) - float(sw[-2][1]) if len(sw) >= 2 else 0
print(f'bộ nhớ đỉnh {dinh:.1f} GB, swap tăng {tang:.0f} MB' + (f', ước tính 1.500 vòng khoảng {gio:.1f} giờ (chưa tính đánh giá)' if gio else ''))
dau = float(sw[-2][1]) if len(sw) >= 2 else 0
if tang > 500: print(f'CẢNH BÁO: swap tăng {tang:.0f} MB, máy đang dùng sẵn {dau / 1024:.1f} GB swap trước khi chạy. Bộ nhớ đỉnh của huấn luyện chỉ {dinh:.1f} GB, nên swap đến từ ứng dụng khác. Tắt bớt ứng dụng để chạy nhanh hơn.')
if re.search(r'longer than 6144', log): print('CẢNH BÁO: có ví dụ dài hơn 6.144 token, sẽ bị cắt')
if dinh >= 28: sys.exit('=== BỘ NHỚ KHÔNG ĐẠT (≥ 28 GB). Dừng. Gửi nhật ký để dựng lại tập ở khung 4.500 token.')
print('=== BỘ NHỚ ĐẠT')
PY
fi
# B. tinh chỉnh v7 (tiếp từ checkpoint gần nhất nếu bị ngắt)
AD="$KQ/adapter_v7"
if ! grep -q "=== V7 HUẤN LUYỆN XONG" "$KQ/nhat_ky.txt"; then
 for LAN in 1 2 3 4 5 6; do
  # tìm checkpoint mới nhất trong mọi phần đã chạy (phần k: số vòng trong tệp + k = vòng toàn cục), dựng lịch LR cho phần còn lại
  read DA TIEP LR <<< "$(python3 - "$AD" "$V6/adapters.safetensors" <<'PY'
import glob, math, os, re, sys
ad, v6 = sys.argv[1], sys.argv[2]; tot = (0, v6)
for d in glob.glob(ad + '.phan_*'):
    k = int(d.rsplit('_', 1)[1])
    for f in glob.glob(d + '/0*_adapters.safetensors'):
        n = k + int(os.path.basename(f).split('_')[0])
        if n > tot[0]: tot = (n, f)
t = tot[0]; lr = 1e-5 if t == 0 else 1e-6 + 0.5 * (1e-5 - 1e-6) * (1 + math.cos(math.pi * min(1, max(0, t - 50) / 1500)))
print(t, tot[1], f'{lr:.3e}')
PY
)"
  CON=$((1500 - DA)); CFG=m8c_6000/qlora_qwen3_v7.yaml
  # điều kiện dừng: đã 3 lần lỗi liền ở cùng checkpoint mà không lưu thêm được gì → coi checkpoint đó là điểm cuối, sang bước chọn và chấm
  SO_LAN=$(grep -c "=== V7 HUẤN LUYỆN BẮT ĐẦU (đã xong $DA)" "$KQ/nhat_ky.txt")
  if [ "$DA" -gt 0 ] && [ "$SO_LAN" -ge 4 ]; then echo "=== dừng huấn luyện ở vòng $DA: $((SO_LAN - 1)) lần lỗi GPU liền ở cùng chỗ, không lưu thêm được"; break; fi
  if [ "$DA" -gt 0 ]; then
    CFG="$KQ/qlora_v7_tiep_$DA.yaml"
    printf 'lora_parameters:\n  rank: 16\n  dropout: 0.05\n  scale: 20.0\nlr_schedule:\n  name: cosine_decay\n  arguments: [%s, %s, 1.0e-6]\n' "$LR" "$CON" > "$CFG"
    echo "tiếp từ vòng $DA ($TIEP), còn $CON vòng, LR bắt đầu $LR"
  fi
  echo "=== V7 HUẤN LUYỆN BẮT ĐẦU (đã xong $DA)"
  caffeinate -ims python3 scripts/m9_lora.py --model "$QW" --train --data m8c_6000 -c "$CFG" --resume-adapter-file "$TIEP" \
    --iters "$CON" $CHUNG --seed "$DA" --steps-per-report 50 --steps-per-eval 300 --val-batches 5 --save-every 150 --adapter-path "$AD.phan_$DA" \
  && break
  echo "=== lần $LAN lỗi, nghỉ 60 giây rồi tiếp từ checkpoint gần nhất"; sleep 60
  [ $LAN = 6 ] && { echo "LỖI: tinh chỉnh v7 lỗi 6 lần. Gửi nhật ký."; exit 1; }
 done
  mkdir -p "$AD"; cp "$AD.phan_0/adapter_config.json" "$AD/"
  for d in "$AD".phan_*; do k=${d##*_}
    for f in "$d"/0*_adapters.safetensors; do [ -f "$f" ] || continue; n=$(basename "$f" | sed 's/_adapters.safetensors//;s/^0*//'); cp "$f" "$AD/$(printf '%07d' $(( n + k )))_adapters.safetensors"; done
  done
  echo "=== V7 HUẤN LUYỆN XONG"
fi
# chọn checkpoint: đo mọi ứng viên trên cùng 60 ví dụ thẩm định (hạt giống cố định); val trong lúc huấn luyện bốc ngẫu nhiên nên không so được
if [ ! -f "$KQ/chon_checkpoint_v7.json" ]; then
  mkdir -p "$KQ/chon/du_lieu"; cp m8c_6000/valid.jsonl "$KQ/chon/du_lieu/test.jsonl"; cp m8c_6000/valid.jsonl "$KQ/chon/du_lieu/valid.jsonl"; head -1 m8c_6000/valid.jsonl > "$KQ/chon/du_lieu/train.jsonl"
  for V in 0 300 600 900 1200 1500; do
    [ -s "$KQ/chon/loss_$V.txt" ] && continue
    D="$KQ/chon/vong_$V"; mkdir -p "$D"; cp "$AD/adapter_config.json" "$D/"
    if [ $V = 0 ]; then cp "$V6/adapters.safetensors" "$D/"; else [ -f "$AD/$(printf '%07d' $V)_adapters.safetensors" ] || continue; cp "$AD/$(printf '%07d' $V)_adapters.safetensors" "$D/adapters.safetensors"; fi
    echo "đo vòng $V"
    for LAN in 1 2 3; do caffeinate -ims python3 scripts/m9_lora.py --model "$QW" --test --data "$KQ/chon/du_lieu" --adapter-path "$D" --batch-size 1 --max-seq-length 6144 --test-batches 60 --seed 0 > "$KQ/chon/log_$V.txt" 2>&1 && break; sleep 60; done
    grep -o "Test loss [0-9.]*" "$KQ/chon/log_$V.txt" | awk '{print $3}' > "$KQ/chon/loss_$V.txt"; echo "vòng $V: $(cat "$KQ/chon/loss_$V.txt")"
  done
  python3 - "$KQ" <<'PY' || exit 1
import glob, json, os, shutil, sys
kq = sys.argv[1]; L = {}
for f in glob.glob(f'{kq}/chon/loss_*.txt'):
    v = open(f).read().strip()
    if v: L[int(f.rsplit('_', 1)[1][:-4])] = float(v)
if not L: sys.exit('LỖI: không đo được checkpoint nào')
best = min(L, key=L.get); os.makedirs(f'{kq}/tot_nhat_v7', exist_ok=True)
for x in ('adapters.safetensors', 'adapter_config.json'): shutil.copy(f'{kq}/chon/vong_{best}/{x}', f'{kq}/tot_nhat_v7/{x}')
json.dump({'loss_60_vi_du_tham_dinh_co_dinh': dict(sorted(L.items())), 'chon_vong': best, 'ghi_chu': 'vòng 0 = v6; đo bằng mlx_lm.lora --test, seed 0, 60 ví dụ'}, open(f'{kq}/chon_checkpoint_v7.json', 'w'), indent=1)
print('loss theo vòng', dict(sorted(L.items())), '→ chọn vòng', best)
PY
fi
# C. chấm (mỗi tệp chạy xong thì bỏ qua khi chạy lại)
P="--nhiem-vu T1 --phat-lap 1.1 --cua-so-lap 64 --chan-lap-khoi --tra-cuu"
chay() { [ -s "$KQ/$1" ] && [ "$(wc -l < "$KQ/$1")" -ge "$2" ] && { echo "đã có $1"; return; }; shift 2; caffeinate -ims env -u MLX_MAX_OPS_PER_BUFFER -u MLX_MAX_MB_PER_BUFFER "$@"; }
chay p20_v7_sot0.jsonl 41 python3 scripts/chay_mlx.py --model "$QW" --adapter "$KQ/tot_nhat_v7" --ra "$KQ/p20_v7_sot0.jsonl" $P
chay p20_v7.jsonl 41 VBHC_SOT_BAN=v1.1 VBHC_DVD=m8/dong_vien_dan_c.json python3 scripts/chay_mlx.py --model "$QW" --adapter "$KQ/tot_nhat_v7" --ra "$KQ/p20_v7.jsonl" $P
chay p20_v6_sot11.jsonl 41 VBHC_SOT_BAN=v1.1 VBHC_DVD=m8/dong_vien_dan_c.json python3 scripts/chay_mlx.py --model "$QW" --adapter "$V6" --ra "$KQ/p20_v6_sot11.jsonl" $P
chay moi_v7.jsonl 20 VBHC_SOT_BAN=v1.1 VBHC_DVD=m8/dong_vien_dan_c.json python3 scripts/chay_mlx.py --model "$QW" --adapter "$KQ/tot_nhat_v7" --de m9/de_moi.jsonl --ra "$KQ/moi_v7.jsonl" $P
chay moi_v6.jsonl 20 VBHC_SOT_BAN=v1.1 VBHC_DVD=m8/dong_vien_dan_c.json python3 scripts/chay_mlx.py --model "$QW" --adapter "$V6" --de m9/de_moi.jsonl --ra "$KQ/moi_v6.jsonl" $P
mkdir -p "$GOC/ket_qua/m9" && cp "$KQ"/p20_*.jsonl "$KQ"/moi_*.jsonl "$KQ/chon_checkpoint_v7.json" "$GOC/ket_qua/m9/"
echo "=== M9 XONG $(date '+%F %T'). Kết quả ở $KQ và đã chép vào ket_qua/m9 trong thư mục repo."
echo "Gửi lại cho Claude: thư mục ket_qua/m9 (nén:  cd $GOC && cp $KQ/nhat_ky.txt ket_qua/m9/ && tar czf ~/Desktop/m9.tgz ket_qua/m9)"
