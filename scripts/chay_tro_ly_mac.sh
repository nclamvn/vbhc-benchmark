#!/bin/bash
# QĐ-71 · Mở trợ lý nội bộ với bản 30B lần 3 trên Mac. Không cài gì thêm, không ghi nội dung hỏi đáp, không nối mạng.
#   curl -fsSL https://raw.githubusercontent.com/nclamvn/vbhc-benchmark/main/scripts/chay_tro_ly_mac.sh | bash
# Tắt: bấm Ctrl và C trong Terminal.
set -u
GOC="${GOC:-$HOME/Documents/vbhc-benchmark}"; R="${R:-$HOME/Documents/vbhc-ketqua}"; MH="${MH:-$R/m20_30b/nen}"; AD="${AD:-$R/m20_30b/tot_nhat}"; DOC="${DOC:-$R/m26_30b/tot_nhat}"; CONG="${CONG:-8770}"
dung () { echo "=== CHƯA MỞ ĐƯỢC: $1"; exit 1; }
cd "$GOC" || dung "không thấy $GOC"
pgrep -f 'mlx_lm.lora|scripts/chay_mlx.py|scripts/m20_do.py|m21_30b/nen' >/dev/null 2>&1 && dung "máy đang huấn luyện hoặc đang kiểm, đợi xong rồi mở"
if [ -z "${THU:-}" ]; then git pull -q --ff-only </dev/null || dung "git pull không được"; source .venv/bin/activate || dung "thiếu .venv"; fi
[ -f "$MH/config.json" ] || dung "thiếu mô hình ở $MH"
[ -f "$AD/adapters.safetensors" ] || dung "thiếu phần huấn luyện ở $AD"
echo "Đang nạp mô hình, chờ khoảng nửa phút. Trình duyệt sẽ tự mở http://127.0.0.1:$CONG"
( for _ in $(seq 1 180); do sleep 1; if curl -fs -o /dev/null --noproxy '*' "http://127.0.0.1:$CONG/api/trang_thai"; then command -v open >/dev/null && open "http://127.0.0.1:$CONG"; break; fi; done ) &
exec python3 tro_ly/may_chu.py --model "$MH" --adapter "$AD" --doc "$DOC" --cong "$CONG" </dev/null
