#!/bin/bash
# v8 (QĐ-37, docs/v8_ke_hoach.md). Dán vào Terminal:  curl -fsSL <đường dẫn raw ghim commit> | bash
# Chạy lại cùng lệnh sẽ tiếp tục từ chỗ dừng (mỗi bước có dấu "XONG" trong nhật ký). Cắm sạc, mở nắp, tắt ứng dụng nặng.
#   A. Ghi chép ngược 2.088 bản bằng Qwen3-8B gốc                        ~10–12 giờ (qua đêm)
#   A2. Viết lại các bản trượt cổng (QĐ-38)                               ~2–2,5 giờ
#   B. Lọc tất định (cổng ghi chép)                                       1 phút
#   C. AI kiểm 50 ghi chép: lần 1 KHÔNG ĐẠT (QĐ-44) → B2 luật nghĩa, B3 hiệu chỉnh thẩm định, B4 thẩm định, B5 lượt 3 nếu thiếu, B6 gộp
#   C2. DỪNG chờ AI kiểm mẫu mới 50 bản (Claude ghi v8/kiem_ai_2.json vào repo)
#   D. Dựng tập v8                                                        ~5 phút
#   E. Nới v6 thành hạng 32 (36 và 24 khối), tự kiểm logits trùng v6     ~5 phút
#   F. Thử bộ nhớ và tốc độ, chọn số khối                                 ~30 phút
#   G. SFT từng phần 250 ví dụ, mỗi ví dụ học đúng một lần                ~12–16 giờ
#   H. Chọn checkpoint trên 60 ví dụ thẩm định cố định                     ~1 giờ
#   I. Đo v8 và v6 trên 30 việc K3, 50 việc m12 mới, 41 bài T1            ~4–5 giờ
set -u
GOC="$HOME/Documents/vbhc-benchmark"; R="$HOME/Documents/vbhc-ketqua"; KQ="$R/v8"; TAM="$HOME/.vbhc_tam/v8"; mkdir -p "$KQ" "$TAM"
exec > >(tee -a "$KQ/nhat_ky.txt") 2>&1
echo "=== v8 bắt đầu $(date '+%F %T')"
git -C "$GOC" pull -q --ff-only || { echo "LỖI: git pull"; exit 1; }
cd "$GOC" || exit 1; source .venv/bin/activate
QW="mlx-community/Qwen3-8B-4bit"; V6="$GOC/mo_hinh/vbhc_v1_8b"   # như loi.tim_adapter: bản v6 đi kèm kho, không có thì chỗ cũ
[ -f "$V6/adapters.safetensors" ] || V6="$R/m7b/tot_nhat_v6"
[ -f "$V6/adapters.safetensors" ] || { echo "LỖI: không tìm thấy adapter v6 (mo_hinh/vbhc_v1_8b hay $R/m7b/tot_nhat_v6)"; exit 1; }
(cd "$V6" && shasum -a 256 -c SHA256SUMS >/dev/null 2>&1) && echo "adapter v6: $V6 (khớp SHA256SUMS)" || echo "adapter v6: $V6"
xong() { grep -q "=== $1 XONG" "$KQ/nhat_ky.txt"; }
export MLX_MAX_OPS_PER_BUFFER=2 MLX_MAX_MB_PER_BUFFER=256   # M9: chia lệnh Metal nhỏ để macOS không ngắt GPU
N_VIEC=$(wc -l < v8/viec.jsonl | tr -d ' ')

# A. ghi chép ngược (chạy tiếp được; ghi ra ngoài Documents rồi chép vào)
if ! xong A; then
  for LAN in 1 2 3 4 5 6; do
    caffeinate -ims python3 scripts/v8/ghi_chep_nguoc.py chay --ra "$TAM/ghi_chep_tho.jsonl" --model "$QW" && break
    echo "lần $LAN lỗi, nghỉ 60 giây rồi tiếp"; sleep 60
  done
  N=$(wc -l < "$TAM/ghi_chep_tho.jsonl" | tr -d ' ')
  [ "$N" -ge "$N_VIEC" ] || { echo "LỖI: mới có $N/$N_VIEC ghi chép. Chạy lại lệnh để tiếp."; exit 1; }
  cp "$TAM/ghi_chep_tho.jsonl" "$KQ/"; echo "=== A XONG ($N ghi chép)"
fi
# A2. lượt 2 (QĐ-38): viết lại những bản lượt 1 trượt cổng, lời yêu cầu chặt hơn                ~2–2,5 giờ
if ! xong A2; then
  for LAN in 1 2 3 4; do
    caffeinate -ims python3 scripts/v8/ghi_chep_nguoc.py chay --lai "$TAM/ghi_chep_tho.jsonl" --ra "$TAM/ghi_chep_tho2.jsonl" --model "$QW" && break
    echo "lần $LAN lỗi, nghỉ 60 giây rồi tiếp"; sleep 60
    [ $LAN = 4 ] && { echo "LỖI: lượt 2 lỗi 4 lần. Chạy lại lệnh để tiếp."; exit 1; }
  done
  cp "$TAM/ghi_chep_tho2.jsonl" "$KQ/"; echo "=== A2 XONG ($(wc -l < "$TAM/ghi_chep_tho2.jsonl" | tr -d ' ') bản viết lại)"
fi
# B. lọc tất định (mỗi mã giữ bản đầu tiên qua cổng: lượt 1 rồi lượt 2)
if ! xong B; then
  python3 scripts/v8/ghi_chep_nguoc.py loc "$TAM/ghi_chep_tho.jsonl" "$TAM/ghi_chep_tho2.jsonl" || exit 1
  cp v8/ghi_chep.jsonl v8/loc.json "$KQ/"
  python3 -c "import json,sys; b=json.load(open('v8/loc.json')); sys.exit(0 if b['ty_le_giu']>=0.5 and b['giu']>=1200 else 1)" \
    || { echo "DỪNG: giữ được quá ít ghi chép (xem $KQ/loc.json). Gửi tệp này cho Claude."; exit 1; }
  echo "=== B XONG"
fi
# --- QĐ-44/45: bước C lần 1 KHÔNG ĐẠT (bịa 11/50). Thêm lọc nghĩa và lượt viết lại, rồi AI kiểm lại mẫu mới.
# B2. luật nghĩa tất định (hạn lấy ngày văn bản viện dẫn, bịa "cuộc họp", đổi "trong/trước", câu cụt, mức đủ thiếu việc)   1 phút
if ! xong B2; then
  python3 scripts/v8/tham_dinh.py loc2 "$KQ/ghi_chep.jsonl" || exit 1
  cp v8/ghi_chep_b2.jsonl v8/loc_b2.json "$KQ/"; echo "=== B2 XONG"
fi
# B3. hiệu chỉnh thẩm định (Qwen3-8B gốc hỏi CÓ/KHÔNG từng dòng) trên 50 bản AI đã chấm; ĐẠT: bắt ≥ 8/11 bịa, bỏ nhầm ≤ 10/39   ~20–40 phút
if ! xong B3; then
  caffeinate -ims python3 scripts/v8/tham_dinh.py hieu_chinh "$KQ/ghi_chep.jsonl" v8/kiem_ai.json --model "$QW" --cache "$TAM/tham_dinh_cache.jsonl"; RC=$?
  cp v8/hieu_chinh_tham_dinh.json "$KQ/" 2>/dev/null
  [ $RC = 0 ] || { echo "=== DỪNG ở B3: thẩm định chưa đủ tin (xem $KQ/hieu_chinh_tham_dinh.json). Báo Claude."; exit 0; }
  echo "=== B3 XONG"
fi
# B4. thẩm định toàn bộ bản qua B2                                                                       ~5–8 giờ
if ! xong B4; then
  for LAN in 1 2 3 4; do
    caffeinate -ims python3 scripts/v8/tham_dinh.py chay v8/ghi_chep_b2.jsonl "$TAM/ghi_chep_b4.jsonl" --model "$QW" --cache "$TAM/tham_dinh_cache.jsonl" && break
    echo "lần $LAN lỗi, nghỉ 60 giây rồi tiếp (bộ nhớ đệm giữ phần đã hỏi)"; sleep 60
    [ $LAN = 4 ] && { echo "LỖI: thẩm định lỗi 4 lần. Chạy lại lệnh để tiếp."; exit 1; }
  done
  cp "$TAM/ghi_chep_b4.jsonl" "$KQ/"; echo "=== B4 XONG ($(wc -l < "$TAM/ghi_chep_b4.jsonl" | tr -d ' ') bản)"
fi
# B5. nếu dưới 1.200 bản: lượt 3 viết lại các mã chưa giữ (lời yêu cầu cấm đặt hạn, cấm "cuộc họp" bịa), qua cả hai cổng và thẩm định   ~4–8 giờ
N4=$(wc -l < "$TAM/ghi_chep_b4.jsonl" | tr -d ' ')
if [ "$N4" -lt 1200 ] && ! xong B5; then
  for LAN in 1 2 3 4; do
    caffeinate -ims python3 scripts/v8/tham_dinh.py viet3 "$TAM/ghi_chep_b4.jsonl" --ra "$TAM/ghi_chep_tho3.jsonl" --model "$QW" && break
    echo "lần $LAN lỗi, nghỉ 60 giây rồi tiếp"; sleep 60
    [ $LAN = 4 ] && { echo "LỖI: lượt 3 lỗi 4 lần. Chạy lại lệnh để tiếp."; exit 1; }
  done
  python3 scripts/v8/tham_dinh.py loc3 "$TAM/ghi_chep_tho3.jsonl" "$TAM/ghi_chep_b5_td.jsonl" || exit 1
  caffeinate -ims python3 scripts/v8/tham_dinh.py chay "$TAM/ghi_chep_b5_td.jsonl" "$TAM/ghi_chep_b5.jsonl" --model "$QW" --cache "$TAM/tham_dinh_cache.jsonl" || exit 1
  cp "$TAM/ghi_chep_tho3.jsonl" "$TAM/ghi_chep_b5.jsonl" "$KQ/"; echo "=== B5 XONG"
fi
# B6. gộp, kiểm ngưỡng 1.200
if ! xong B6; then
  python3 scripts/v8/tham_dinh.py gop "$TAM/ghi_chep_b4.jsonl" "$TAM/ghi_chep_b5.jsonl" --ra "$KQ/ghi_chep_v2.jsonl" || exit 1
  cp v8/loc_v2.json "$KQ/"
  python3 -c "import json,sys; sys.exit(0 if json.load(open('v8/loc_v2.json'))['giu']>=1200 else 1)" \
    || { echo "=== DỪNG ở B6: dưới 1.200 bản sau lọc nghĩa (xem $KQ/loc_v2.json). Báo Claude."; exit 0; }
  echo "=== B6 XONG"
fi
# C2. AI kiểm độc lập mẫu 50 bản MỚI của tập v2 (Claude đọc $KQ/ghi_chep_v2.jsonl, ghi v8/kiem_ai_2.json vào repo)
python3 -c "import json,sys; sys.exit(0 if json.load(open('v8/kiem_ai_2.json')).get('dat') is True else 1)" 2>/dev/null \
  || { echo "=== DỪNG ở C2: chờ Claude kiểm mẫu mới (đọc $KQ/ghi_chep_v2.jsonl). Khi Claude báo đã ghi v8/kiem_ai_2.json, chạy lại lệnh này."; exit 0; }
# D. dựng tập v8
if ! xong D; then
  VBHC_TOKENIZER="$QW" python3 scripts/v8/du_lieu_v8.py --vao "$KQ/ghi_chep_v2.jsonl" || exit 1
  cp v8/thong_ke.json "$KQ/thong_ke_tap_v8.json"; echo "=== D XONG"
fi
# E. nới v6 (tự kiểm: logits trùng v6, không trùng thì thoát mã 2)
for N in 36 24; do
  [ -f "$KQ/v6_mo_rong_$N/adapters.safetensors" ] && continue
  python3 scripts/v8/mo_rong_adapter.py "$V6" "$KQ/v6_mo_rong_$N" --rank 32 --num-layers $N --model "$QW" || { echo "LỖI: nới v6 ($N khối) không đạt"; exit 1; }
done
# F. thử bộ nhớ, tốc độ trên 30 ví dụ dài nhất
cau_hinh() {   # $1 tệp, $2 LR đầu, $3 số vòng giảm, $4 LR cuối, $5 khởi động
  { printf 'lora_parameters:\n  rank: 32\n  dropout: 0.05\n  scale: 20.0\nlr_schedule:\n  name: cosine_decay\n'
    [ "$5" -gt 0 ] && printf '  warmup: %s\n  warmup_init: 1.0e-7\n' "$5"
    printf '  arguments: [%s, %s, %s]\n' "$2" "$3" "$4"; } > "$1"; }
if [ ! -f "$KQ/chon_cau_hinh.json" ]; then
  D="$TAM/bo_nho"; mkdir -p "$D"
  python3 - "$D" <<'PY'
import json, sys
R = [l for l in open('v8/train.jsonl', encoding='utf-8')]; R.sort(key=len, reverse=True)
open(f'{sys.argv[1]}/train.jsonl', 'w').writelines(R[:30]); open(f'{sys.argv[1]}/valid.jsonl', 'w').writelines(R[:2])
PY
  cau_hinh "$D/cfg.yaml" 1.0e-6 20 1.0e-6 0
  for N in 36 24; do
    T0=$(date +%s)
    caffeinate -ims python3 scripts/m9_lora.py --model "$QW" --train --data "$D" -c "$D/cfg.yaml" --resume-adapter-file "$KQ/v6_mo_rong_$N/adapters.safetensors" \
      --iters 20 --batch-size 1 --num-layers $N --max-seq-length 4096 --grad-checkpoint --mask-prompt --seed 0 --steps-per-report 10 --steps-per-eval 1000 \
      --val-batches 1 --save-every 1000 --adapter-path "$D/ad_$N" > "$D/log_$N.txt" 2>&1
    echo "$N $(( $(date +%s) - T0 )) $(grep -o 'Peak mem [0-9.]*' "$D/log_$N.txt" | tail -1 | awk '{print $3}')" >> "$D/do.txt"; tail -1 "$D/do.txt"
  done
  python3 - "$D" "$KQ" <<'PY' || exit 1
import json, sys
D, KQ = sys.argv[1:]; do = {}
for l in open(f'{D}/do.txt'):
    p = l.split()
    if len(p) == 3: do[int(p[0])] = {'giay_moi_vong': round(int(p[1]) / 20, 1), 'dinh_GB': float(p[2])}
chon = 36 if 36 in do and do[36]['dinh_GB'] <= 22 and do[36]['giay_moi_vong'] <= 40 else (24 if 24 in do and do[24]['dinh_GB'] <= 22 else None)
json.dump({'do_30_vi_du_dai_nhat': do, 'chon_so_khoi': chon, 'luat': '36 nếu đỉnh ≤ 22 GB và ≤ 40 giây/vòng; không thì 24 nếu đỉnh ≤ 22 GB'}, open(f'{KQ}/chon_cau_hinh.json', 'w'), indent=1, ensure_ascii=False)
print(do, '→ số khối', chon)
if chon is None: sys.exit('DỪNG: không cấu hình nào vừa bộ nhớ (gửi chon_cau_hinh.json cho Claude)')
PY
fi
NL=$(python3 -c "import json;print(json.load(open('$KQ/chon_cau_hinh.json'))['chon_so_khoi'])")
# G. SFT từng phần: mỗi phần 250 ví dụ, số vòng = số ví dụ (lô 1) nên mỗi ví dụ học đúng một lần; lỗi GPU thì chạy lại phần đó
python3 - "$TAM/phan" <<'PY'
import json, math, os, sys
O = sys.argv[1]; R = open('v8/train.jsonl', encoding='utf-8').readlines(); V = open('v8/valid.jsonl', encoding='utf-8').readlines()[:20]
T = len(R); lr = lambda t: 1e-7 + (1e-5 - 1e-7) * t / 50 if t < 50 else 1e-6 + 0.5 * (1e-5 - 1e-6) * (1 + math.cos(math.pi * (t - 50) / (T - 50)))
P = []
for i, s in enumerate(range(0, T, 250)):
    d = f'{O}/{i:02d}'; os.makedirs(d, exist_ok=True); X = R[s:s + 250]
    open(f'{d}/train.jsonl', 'w').writelines(X); open(f'{d}/valid.jsonl', 'w').writelines(V)
    P.append({'phan': i, 'tu': s, 'so_vi_du': len(X), 'lr_dau': '%.4e' % lr(max(s, 50)), 'lr_cuoi': '%.4e' % lr(s + len(X))})   # luôn có dấu chấm: YAML 1.1 đọc "1e-06" thành chuỗi
json.dump({'tong_vi_du': T, 'phan': P}, open(f'{O}/ke_hoach.json', 'w'), indent=1); print(T, 'ví dụ,', len(P), 'phần')
PY
SO_PHAN=$(python3 -c "import json;print(len(json.load(open('$TAM/phan/ke_hoach.json'))['phan']))")
TRUOC="$KQ/v6_mo_rong_$NL/adapters.safetensors"
for ((i = 0; i < SO_PHAN; i++)); do
  P=$(printf '%02d' $i); AD="$KQ/sft/$P"
  if xong "PHẦN $P"; then TRUOC="$AD/adapters.safetensors"; continue; fi
  read N LD LC < <(python3 -c "import json;p=json.load(open('$TAM/phan/ke_hoach.json'))['phan'][$i];print(p['so_vi_du'],p['lr_dau'],p['lr_cuoi'])")
  if [ $i = 0 ]; then cau_hinh "$TAM/phan/$P/cfg.yaml" 1.0e-5 $((N - 50)) "$LC" 50; else cau_hinh "$TAM/phan/$P/cfg.yaml" "$LD" "$N" "$LC" 0; fi
  for LAN in 1 2 3; do
    echo "=== PHẦN $P BẮT ĐẦU (lần $LAN, $N ví dụ, LR $LD → $LC, tiếp từ $TRUOC)"
    caffeinate -ims python3 scripts/m9_lora.py --model "$QW" --train --data "$TAM/phan/$P" -c "$TAM/phan/$P/cfg.yaml" --resume-adapter-file "$TRUOC" \
      --iters "$N" --batch-size 1 --num-layers "$NL" --max-seq-length 4096 --grad-checkpoint --mask-prompt --seed 0 --steps-per-report 25 \
      --steps-per-eval 100000 --val-batches 10 --save-every 100000 --adapter-path "$AD" && [ -f "$AD/adapters.safetensors" ] && break
    echo "lần $LAN lỗi, nghỉ 60 giây"; sleep 60
    [ $LAN = 3 ] && { echo "LỖI: phần $P lỗi 3 lần. Gửi nhật ký cho Claude."; exit 1; }
  done
  echo "=== PHẦN $P XONG"; TRUOC="$AD/adapters.safetensors"
done
python3 -c "
import json; k=json.load(open('$TAM/phan/ke_hoach.json')); json.dump({'tong_vi_du_khac_nhau': k['tong_vi_du'], 'moi_vi_du_hoc': 1, 'phan': k['phan']}, open('$KQ/phu_du_lieu.json','w'), indent=1)"
echo "=== G XONG"
# H. chọn checkpoint: loss trên cùng 60 ví dụ thẩm định v8 (hạt giống 0), ứng viên là cuối các phần lẻ và phần cuối
if [ ! -f "$KQ/chon_checkpoint_v8.json" ]; then
  C="$KQ/chon"; mkdir -p "$C/du_lieu"; head -60 v8/valid.jsonl > "$C/du_lieu/test.jsonl"; cp "$C/du_lieu/test.jsonl" "$C/du_lieu/valid.jsonl"; head -1 v8/valid.jsonl > "$C/du_lieu/train.jsonl"
  UV="v6"; for ((i = 1; i < SO_PHAN; i += 2)); do UV="$UV $(printf '%02d' $i)"; done; UV="$UV $(printf '%02d' $((SO_PHAN - 1)))"
  for V in $UV; do
    [ -s "$C/loss_$V.txt" ] && continue
    D="$C/vong_$V"; mkdir -p "$D"
    if [ "$V" = v6 ]; then cp "$KQ/v6_mo_rong_$NL/"* "$D/"; else cp "$KQ/sft/$V/adapters.safetensors" "$KQ/sft/$V/adapter_config.json" "$D/"; fi
    for LAN in 1 2 3; do caffeinate -ims python3 scripts/m9_lora.py --model "$QW" --test --data "$C/du_lieu" --adapter-path "$D" --batch-size 1 --max-seq-length 4096 --test-batches 60 --seed 0 > "$C/log_$V.txt" 2>&1 && break; sleep 60; done
    grep -o "Test loss [0-9.]*" "$C/log_$V.txt" | awk '{print $3}' > "$C/loss_$V.txt"; echo "phần $V: $(cat "$C/loss_$V.txt")"
  done
  python3 - "$KQ" <<'PY' || exit 1
import glob, json, os, shutil, sys
kq = sys.argv[1]; L = {}
for f in glob.glob(f'{kq}/chon/loss_*.txt'):
    v = open(f).read().strip()
    if v: L[f.rsplit('_', 1)[1][:-4]] = float(v)
S = {k: v for k, v in L.items() if k != 'v6'}
if not S: sys.exit('LỖI: không đo được phần nào')
best = min(S, key=S.get); os.makedirs(f'{kq}/tot_nhat_v8', exist_ok=True)
for x in ('adapters.safetensors', 'adapter_config.json'): shutil.copy(f'{kq}/chon/vong_{best}/{x}', f'{kq}/tot_nhat_v8/{x}')
json.dump({'loss_60_vi_du_tham_dinh_v8': dict(sorted(L.items())), 'chon_phan': best, 'ghi_chu': 'v6 = v6 nới (chưa học v8), chỉ để so; đo bằng mlx_lm.lora --test, seed 0'}, open(f'{kq}/chon_checkpoint_v8.json', 'w'), indent=1)
print('loss', dict(sorted(L.items())), '→ chọn phần', best)
PY
fi
# I. đo (mỗi tệp đủ dòng thì bỏ qua)
export VBHC_V8_RA="$TAM/do"; mkdir -p "$TAM/do" "$KQ/do"
for H in v6 v8; do
  A="$V6"; [ $H = v8 ] && A="$KQ/tot_nhat_v8"
  for B in k3 m12moi; do
    CAN=30; [ $B = m12moi ] && CAN=50
    F="$TAM/do/soan_${H}_${B}.jsonl"; [ -s "$F" ] && [ "$(wc -l < "$F")" -ge $CAN ] && continue
    caffeinate -ims env -u MLX_MAX_OPS_PER_BUFFER -u MLX_MAX_MB_PER_BUFFER python3 scripts/v8/do_v8.py chay --adapter "$A" --nhan $H --bo $B --model "$QW" || exit 1
  done
  F="$KQ/do/p20_$H.jsonl"
  if ! { [ -s "$F" ] && [ "$(wc -l < "$F")" -ge 41 ]; }; then
    caffeinate -ims env -u MLX_MAX_OPS_PER_BUFFER -u MLX_MAX_MB_PER_BUFFER VBHC_SOT_BAN=v1.1 VBHC_DVD=m8/dong_vien_dan_c.json python3 scripts/chay_mlx.py --model "$QW" --adapter "$A" --ra "$F" \
      --nhiem-vu T1 --phat-lap 1.1 --cua-so-lap 64 --chan-lap-khoi --tra-cuu || exit 1
  fi
done
mkdir -p ket_qua/v8 && cp "$TAM"/do/soan_*.jsonl "$KQ"/do/p20_*.jsonl "$KQ"/chon_cau_hinh.json "$KQ"/chon_checkpoint_v8.json "$KQ"/phu_du_lieu.json "$KQ"/thong_ke_tap_v8.json "$KQ"/loc.json ket_qua/v8/
python3 scripts/v8/do_v8.py cham ket_qua/v8
cp "$KQ/nhat_ky.txt" ket_qua/v8/nhat_ky_mac.txt
git add ket_qua/v8 2>/dev/null
if git diff --cached --quiet; then echo "không có gì mới để đẩy"
else
  git commit -q -m "Kết quả Mac v8: đo v8 so với v6 (QĐ-37)

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01Wgm7gTAxD8TjLXNDhpDtjq" && git pull -q --rebase --autostash && git push -q && echo "đã đẩy kết quả lên kho" \
  || echo "CHƯA ĐẨY ĐƯỢC. Kết quả vẫn nằm trong $GOC/ket_qua/v8. Báo Claude: \"v8 xong, chưa đẩy được\"."
fi
echo "=== v8 XONG $(date '+%F %T'). Báo Claude: \"v8 xong\"."
