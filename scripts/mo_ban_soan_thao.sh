#!/bin/bash
# Mở Bàn soạn thảo trên Mac. Không cần mạng sau lần chuẩn bị đầu tiên.
#   bash scripts/mo_ban_soan_thao.sh          mô hình thật (VBHC v1 8B, bộ tinh chỉnh nằm ở mo_hinh/vbhc_v1_8b)
#   bash scripts/mo_ban_soan_thao.sh --gia    chỉ xem giao diện, không nạp mô hình
#   bash scripts/mo_ban_soan_thao.sh --nhat-ky   bật sổ nhật ký (đợt dùng thử K3). Mặc định không ghi gì xuống máy.
# Dừng bằng Ctrl+C. Sổ nhật ký (khi bật) ở ~/Library/Application Support/VBHC/ban_soan_thao/nhat_ky.jsonl
set -u
GOC="$(cd "$(dirname "$0")/.." && pwd)"; DL="$HOME/Documents/vbhc-ketqua/ban_soan_thao"; CONG=8765; mkdir -p "$DL"
cd "$GOC" || exit 1
if [ ! -f .venv/bin/activate ]; then
  echo "Chưa có môi trường Python. Chạy ba lệnh sau một lần (cần mạng) rồi mở lại:"
  echo "  cd $GOC && python3 -m venv .venv && source .venv/bin/activate"
  echo "  pip install \"mlx-lm==0.32.2\" \"mlx==0.32.4\""
  exit 1
fi
source .venv/bin/activate
NK=""; for x in "$@"; do [ "$x" = "--nhat-ky" ] && NK="--nhat-ky"; done
NKDL="$HOME/Library/Application Support/VBHC/ban_soan_thao"
if [ "${1:-}" = "--gia" ]; then THAM="--gia"; DL="$DL/thu_giao_dien"
else
  MH=$(cat "$DL/mo_hinh.txt" 2>/dev/null)
  if [ -z "$MH" ] || ! ls "$MH"/*.safetensors >/dev/null 2>&1; then
    echo "Chuẩn bị lần đầu (cần mạng, có thể tải khoảng 4,6 GB)"
    MH=$(python3 ban_soan_thao/chuan_bi.py | tail -1) || { echo "LỖI chuẩn bị mô hình"; exit 1; }
    echo "$MH" > "$DL/mo_hinh.txt"
  fi
  THAM="--model $MH"
fi
if lsof -iTCP:$CONG -sTCP:LISTEN >/dev/null 2>&1; then echo "Cổng $CONG đang có một bàn soạn thảo chạy. Mở http://127.0.0.1:$CONG"; open "http://127.0.0.1:$CONG"; exit 0; fi
( until curl -fs "http://127.0.0.1:$CONG/api/trang_thai" >/dev/null 2>&1; do sleep 1; done; open "http://127.0.0.1:$CONG" ) &
env -u MLX_MAX_OPS_PER_BUFFER -u MLX_MAX_MB_PER_BUFFER caffeinate -ims python3 ban_soan_thao/may_chu.py $THAM --cong $CONG --du-lieu "$NKDL" $NK
