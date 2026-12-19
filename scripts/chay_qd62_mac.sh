#!/bin/bash
# QĐ-62 · dữ liệu "làm trống" (luật 13) + thí nghiệm 8B, 14B trên MacBook M1 Max 32 GB. Ba đêm, mỗi đêm một lệnh:
#   curl -fsSL https://raw.githubusercontent.com/nclamvn/vbhc-benchmark/main/scripts/chay_qd62_mac.sh | bash -s 1     (đêm 1, ~6–7 giờ)
#   curl -fsSL https://raw.githubusercontent.com/nclamvn/vbhc-benchmark/main/scripts/chay_qd62_mac.sh | bash -s 2     (đêm 2, ~9–11 giờ)
#   curl -fsSL https://raw.githubusercontent.com/nclamvn/vbhc-benchmark/main/scripts/chay_qd62_mac.sh | bash -s 3     (đêm 3, ~5–6 giờ)
# Đêm 1: A0 đo bộ nhớ, tốc độ 14B (do_14b_mac.sh) + B1 8B-L13 (tiếp từ v6) + sinh 194 bài.
# Đêm 2: B2 14B-L13 (từ gốc) + sinh 194 bài; chỉ chạy khi A0 đạt cổng (đỉnh T1 ≤ 20 GB, không hết bộ nhớ).
# Đêm 3: B3 8B-L13 từ gốc (đối chứng công bằng với B2) + sinh 194 bài. (19/12: đầu mối bỏ B3.)
# Đêm 4 (QĐ-64): B4 14B tiếp từ B2 trên m17 + sinh 194 bài, ~7 giờ:  … | bash -s 4
# Chạy lại cùng lệnh sẽ tiếp tục: bước đã xong bỏ qua; sinh bài tiếp từ đề còn thiếu; huấn luyện bị ngắt thì chạy lại từ đầu nhánh đó.
# Cắm sạc, mở nắp, tắt ứng dụng nặng. Không đụng mô hình v6 đang dùng; mọi kết quả ở ~/Documents/vbhc-ketqua/qd62/.
# Xong mỗi đêm, báo Claude: "qd62 đêm <n> xong" (Claude đọc kết quả qua thư mục Documents, anh không cần gửi tệp).
set -u
DEM="${1:-1}"
GOC="$HOME/Documents/vbhc-benchmark"; R="$HOME/Documents/vbhc-ketqua"; KQ="$R/qd62"; mkdir -p "$KQ"
exec > >(tee -a "$KQ/nhat_ky.txt") 2>&1
echo "=== QĐ-62 đêm $DEM bắt đầu $(date '+%F %T')"
cd "$GOC" || { echo "LỖI: không thấy $GOC"; exit 1; }
git pull -q --ff-only || { echo "LỖI: git pull không được (có tệp sửa dở trong repo?). Chạy: cd $GOC && git status"; exit 1; }
source .venv/bin/activate || { echo "LỖI: thiếu .venv"; exit 1; }
python3 -c "import mlx.core as mx, importlib.metadata as m; print('mlx', mx.__version__, '| mlx-lm', m.version('mlx-lm'))"
DF=$(df -g "$HOME" | awk 'NR==2{print $4}'); echo "ổ đĩa còn trống: ${DF} GB"
[ "$DF" -ge 12 ] || { echo "LỖI: ổ đĩa còn dưới 12 GB, dọn bớt rồi chạy lại"; exit 1; }

# dữ liệu m16 (tất định; mã băm phải trùng bản dựng trên máy chứa)
python3 scripts/m16_du_lieu_l13.py --rang > /dev/null || { echo "LỖI: răng dữ liệu m16 không cắn"; exit 1; }
python3 scripts/m16_du_lieu_l13.py > "$KQ/thong_ke_m16.json" || { echo "LỖI: dựng m16"; exit 1; }
H=$(shasum -a 256 m16/train.jsonl | cut -c1-16); echo "m16/train.jsonl: $H"
[ "$H" = "fd6802f82613ae08" ] || { echo "LỖI: dữ liệu m16 khác bản đã kiểm (fd6802f82613ae08)"; exit 1; }

V6="$GOC/mo_hinh/vbhc_v1_8b"; ( cd "$V6" && shasum -a 256 -c SHA256SUMS > /dev/null ) || { echo "LỖI: bộ tinh chỉnh v6 không khớp mã băm"; exit 1; }
Q8="mlx-community/Qwen3-8B-4bit"; Q14="mlx-community/Qwen3-14B-4bit"
P="--nhiem-vu T1 --phat-lap 1.1 --cua-so-lap 64 --chan-lap-khoi --tra-cuu"

huan_luyen () {  # $1 tên nhánh, $2 mô hình, $3 adapter tiếp từ (rỗng = từ gốc), $4 thư mục dữ liệu (mặc định m16), $5 "bo_vong_1" = không chọn điểm xuất phát
  local TEN=$1 MH=$2 TU=$3 AD="$KQ/ad_$1" DL="${4:-m16}" TU_CHON="$3"; [ "${5:-}" = "bo_vong_1" ] && TU_CHON=""
  if grep -q "=== $TEN HUẤN LUYỆN XONG" "$KQ/nhat_ky.txt"; then echo "--- $TEN đã huấn luyện xong, bỏ qua"; else
    echo "=== $TEN HUẤN LUYỆN BẮT ĐẦU $(date '+%T') ($MH${TU:+, tiếp từ $TU})"
    caffeinate -ims mlx_lm.lora --model "$MH" --train --data "$DL" -c m7b/qlora_qwen3_v6.yaml ${TU:+--resume-adapter-file "$TU/adapters.safetensors"} \
      --iters 800 --batch-size 1 --num-layers 16 --max-seq-length 3072 --grad-checkpoint --mask-prompt \
      --steps-per-report 50 --steps-per-eval 200 --val-batches ${VAL_BATCHES:-60} --save-every 200 --adapter-path "$AD" \
    || { echo "LỖI khi huấn luyện $TEN (xem nhật ký: hết bộ nhớ?)"; return 1; }
    echo "=== $TEN HUẤN LUYỆN XONG $(date '+%T')"
  fi
  python3 - "$KQ" "$TEN" "$TU_CHON" <<'PY'
import re, sys, shutil, os, json, math
kq, ten, tu = sys.argv[1:4]; ad = f'{kq}/ad_{ten}'
log = re.sub(r'\x1b\[[0-9;]*m', '', open(f'{kq}/nhat_ky.txt', encoding='utf-8', errors='ignore').read().replace('\r', '\n'))
log = log[log.rindex(f'=== {ten} HUẤN LUYỆN BẮT ĐẦU'):log.index(f'=== {ten} HUẤN LUYỆN XONG', log.rindex(f'=== {ten} HUẤN LUYỆN BẮT ĐẦU'))]
v = {int(i): float(x) for i, x in re.findall(r'^\s*(?:Iter\s+)?(\d+)[:\s]+[Vv]al\s+loss\s+([\d.]+|nan)', log, re.M)}
v.update({int(i): float(x) for i, x in re.findall(r'^\s*(\d+)\s+val\s+([\d.]+|nan)', log, re.M)})
tep = {i: (f'{tu}/adapters.safetensors' if i == 1 and tu else f'{ad}/{i:07d}_adapters.safetensors') for i in v}
co = {i: x for i, x in v.items() if not math.isnan(x) and os.path.exists(tep[i])}
if not co: sys.exit('LỖI: không có checkpoint hữu hạn')
best = min(co, key=co.get); os.makedirs(f'{kq}/tot_nhat_{ten}', exist_ok=True)
shutil.copy(tep[best], f'{kq}/tot_nhat_{ten}/adapters.safetensors'); shutil.copy(f'{ad}/adapter_config.json', f'{kq}/tot_nhat_{ten}/adapter_config.json')
tps = [float(m.group(1)) for m in re.finditer(r'^\s*\d+\s+[\d.]+\s*[▲▼]?\s+([\d.]+)\s+[\d.]+k?\s*$', log, re.M)] or [float(x) for x in re.findall(r'Tokens/sec\s+([\d.]+)', log)]; pk = re.findall(r'Peak mem\s+([\d.]+)\s*GB', log)
json.dump({'val_loss': v, 'chon_vong': best, 'tok_s_tb': round(sum(tps) / len(tps), 1) if tps else None, 'dinh_GB': max(map(float, pk)) if pk else None},
          open(f'{kq}/chon_{ten}.json', 'w'), indent=1)
print(f'{ten}: val loss {v} → chọn vòng {best}; tốc độ TB {round(sum(tps)/len(tps),1) if tps else "?"} tok/s; đỉnh {max(map(float, pk)) if pk else "?"} GB')
PY
}
sinh () {  # $1 tên nhánh, $2 mô hình
  local TEN=$1 MH=$2 AD="$KQ/tot_nhat_$1"
  [ -f "$AD/adapters.safetensors" ] || { echo "LỖI: thiếu $AD"; return 1; }
  for B in m3:m3/test_de.jsonl:41 m12:m12/de.jsonl:153; do
    IFS=: read -r BO DE N <<< "$B"; RA="$KQ/p20_${TEN}_${BO}.jsonl"
    if [ -s "$RA" ] && [ "$(wc -l < "$RA")" -ge "$N" ]; then echo "--- $TEN $BO đã sinh đủ $N bài"; continue; fi
    echo "--- $TEN sinh bài $BO ($N đề) $(date '+%T')"
    caffeinate -ims env -u MLX_MAX_OPS_PER_BUFFER -u MLX_MAX_MB_PER_BUFFER VBHC_SOT_BAN=v1.1 VBHC_TRA_CUU=m11 \
      python3 scripts/chay_mlx.py --model "$MH" --adapter "$AD" --de "$DE" --ra "$RA" $P || { echo "LỖI khi sinh $TEN $BO"; return 1; }
  done
  echo "=== $TEN SINH BÀI XONG $(date '+%T')"
}
cong_14b () {  # cổng A0 (DECISIONS QĐ-62): T1 (14B, cấu hình v6) đỉnh ≤ 20 GB, swap không tăng, không hết bộ nhớ, mã thoát 0. $1 = tệp tong.txt
  python3 - "${1:-$R/do_14b/tong.txt}" <<'PY'
import re, sys
try: d = open(sys.argv[1]).read()
except OSError: sys.exit('A0 chưa chạy')
m = re.search(r'^KQ T1_14b_v6 (.*)$', d, re.M)
if not m: sys.exit('A0 chưa có kết quả T1')
g = lambda k: (re.search(k + r'=(\S+)', m.group(1)) or [None, None])[1]
sw = re.search(r'swap_MB=([\d.]+)->([\d.]+)', m.group(1))
ok = g('ma_thoat') == '0' and g('het_bo_nho') == 'False' and g('dinh_GB') not in (None, '?') and float(g('dinh_GB')) <= 20 \
     and sw is not None and float(sw.group(2)) <= float(sw.group(1))
print('cổng A0 (14B cấu hình v6):', 'ĐẠT' if ok else 'KHÔNG ĐẠT', m.group(1)); sys.exit(0 if ok else 3)
PY
}

case "$DEM" in
  1)
    echo "--- A0: đo bộ nhớ, tốc độ 14B (~1 giờ)"
    grep -q "^KQ T2_14b_40l " "$R/do_14b/tong.txt" 2>/dev/null || bash "$R/do_14b/do_14b_mac.sh"
    cong_14b || echo "(A0 không đạt: đêm 2 sẽ bỏ nhánh 14B)"
    huan_luyen B1_8b_l13 "$Q8" "$V6" && sinh B1_8b_l13 "$Q8" ;;
  2)
    # QĐ-62 ghi chú 18/12 17:10: A0 lần 1 swap tăng (2744→3524 MB) nên không đạt cổng đã đăng ký. Đo lại ĐÚNG MỘT lần,
    # chỉ T1, cùng cổng, mô hình đã có sẵn (không tải), trước khi huấn luyện. Lần đo lại quyết định; không đo lần thứ ba.
    if ! cong_14b; then
      L="$R/do_14b_lai"; mkdir -p "$L"
      if ! grep -q "^KQ T1_14b_v6 " "$L/tong.txt" 2>/dev/null; then
        echo "--- A0 đo lại một lần (chỉ T1). Hãy tắt trình duyệt và ứng dụng nặng khác trong ~15 phút này."
        sed -e 's#vbhc-ketqua/do_14b"#vbhc-ketqua/do_14b_lai"#' -e '/^chay T2_14b_40l/d' "$R/do_14b/do_14b_mac.sh" > "$L/do_lai.sh"
        BO_8B=1 bash "$L/do_lai.sh"
      fi
      cong_14b "$L/tong.txt" || { echo "=== Bỏ nhánh 14B vì A0 (cả lần đo lại) không đạt cổng. Báo Claude."; exit 3; }
    fi
    huan_luyen B2_14b_l13 "$Q14" "" && sinh B2_14b_l13 "$Q14" ;;
  3)
    huan_luyen B3_8b_l13_goc "$Q8" "" && sinh B3_8b_l13_goc "$Q8" ;;
  1b)
    # QĐ-62 ghi chú 18/12 19:10: chỉ dùng khi bộ chọn theo val loss của đêm 1 lấy vòng 1 (= chính v6). Khi đó B1 cố định là
    # checkpoint vòng 800 (hết lịch cosine, đúng "800 vòng như v6"), quyết định trước khi có bất kỳ số đo nào trên bộ đề; cổng giữ nguyên.
    until grep -q "=== QĐ-62 đêm 1 XONG" "$KQ/nhat_ky.txt" 2>/dev/null; do
      grep -q "LỖI" <(tail -n 3 "$KQ/nhat_ky.txt") && { echo "đêm 1 báo lỗi, dừng 1b"; exit 1; }
      echo "chờ đêm 1 xong… $(date '+%T')"; sleep 600; done
    CV=$(python3 -c "import json;print(json.load(open('$KQ/chon_B1_8b_l13.json'))['chon_vong'])")
    [ "$CV" = "1" ] || { echo "=== bộ chọn đêm 1 lấy vòng $CV (không phải v6): không cần 1b"; exit 0; }
    T="B1v800_8b_l13"; mkdir -p "$KQ/tot_nhat_$T"
    cp "$KQ/ad_B1_8b_l13/0000800_adapters.safetensors" "$KQ/tot_nhat_$T/adapters.safetensors" && cp "$KQ/ad_B1_8b_l13/adapter_config.json" "$KQ/tot_nhat_$T/" || { echo "LỖI: thiếu checkpoint vòng 800"; exit 1; }
    echo "=== $T: checkpoint vòng 800 của B1"; sinh "$T" "$Q8" ;;
  4)
    # QĐ-64 (19/12): đầu mối bỏ B3, dồn vào nâng 14B. B4 = 14B tiếp từ B2 trên m17 (m16 bỏ 294 bài T1 còn tên cơ quan ngoài đầu vào,
    # nhân đôi 377 bài T1 sạch). Cấu hình như v6. Chọn checkpoint theo val loss trong các vòng 200–800 (không chọn vòng 1 = chính B2).
    python3 scripts/m17_du_lieu.py > "$KQ/thong_ke_m17.json" || { echo "LỖI: dựng m17"; exit 1; }
    H=$(shasum -a 256 m17/train.jsonl | cut -c1-16); echo "m17/train.jsonl: $H"
    [ "$H" = "fc17c787e401762a" ] || { echo "LỖI: dữ liệu m17 khác bản đã kiểm (fc17c787e401762a)"; exit 1; }
    [ -f "$KQ/tot_nhat_B2_14b_l13/adapters.safetensors" ] || { echo "LỖI: thiếu B2"; exit 1; }
    huan_luyen B4_14b_m17 "$Q14" "$KQ/tot_nhat_B2_14b_l13" m17 bo_vong_1 && sinh B4_14b_m17 "$Q14" ;;
  4s)
    # QĐ-64 ghi chú 19/12 12:15: huấn luyện B4 dừng ở vòng 700–750 vì macOS ngắt GPU (kIOGPUCommandBufferCallbackErrorImpactingInteractivity,
    # máy đang được dùng). Checkpoint còn: 200, 400, 600 (val 0,979 / 1,025 / 0,894). Theo đúng quy tắc chọn đã ghi (val loss thấp nhất
    # trong các vòng đã có, không chọn vòng 1), B4 = vòng 600. Không huấn luyện lại; chỉ sinh bài.
    T="B4_14b_m17"; mkdir -p "$KQ/tot_nhat_$T"
    cp "$KQ/ad_$T/0000600_adapters.safetensors" "$KQ/tot_nhat_$T/adapters.safetensors" && cp "$KQ/ad_$T/adapter_config.json" "$KQ/tot_nhat_$T/" || { echo "LỖI: thiếu checkpoint vòng 600"; exit 1; }
    printf '{"val_loss": {"1": 0.993, "200": 0.979, "400": 1.025, "600": 0.894}, "chon_vong": 600, "ghi_chu": "huấn luyện dừng ở vòng 700-750 (macOS ngắt GPU); val loss là tập con ngẫu nhiên 60/111"}\n' > "$KQ/chon_$T.json"
    sinh "$T" "$Q14" ;;
  *) echo "Dùng: bash -s 1 | 1b | 2 | 3 | 4 | 4s"; exit 1 ;;
esac
RC=$?; [ "$RC" -eq 0 ] || { echo "=== QĐ-62 đêm $DEM DỪNG VÌ LỖI (mã $RC). Báo Claude."; exit "$RC"; }
echo "=== QĐ-62 đêm $DEM XONG $(date '+%F %T'). Báo Claude: \"qd62 đêm $DEM xong\"."
