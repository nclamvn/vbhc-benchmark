#!/bin/sh
# Chạy lại toàn bộ trên TẬP PHÁT TRIỂN (18 văn bản trong tap_phat_trien.json; không bao giờ mở mẫu kiểm):
#   suy_nhan v0.2 -> 3 đầu vào -> doi_chieu (3 kiểu) -> răng 1, 2, 3.
# Dùng: sh scripts/bo_nhan/chay_phat_trien.sh <thư_mục_ra> [<thư_mục nhãn doc_lap_v1>]
# Mã thoát ≠ 0 nếu một răng HỎNG.
set -e
D="$(cd "$(dirname "$0")" && pwd)"
RA="${1:?thư mục ra}"; N2="${2:-}"
mkdir -p "$RA/nhan" "$RA/dau_vao" "$RA/vong"
python3 -I -c "import json,sys; [print(x['duong_dan']+'\t'+x['loai']+'\t'+x['docid']) for x in json.load(open(sys.argv[1]))['van_ban']]" "$D/tap_phat_trien.json" > "$RA/ds.tsv"
while IFS="$(printf '\t')" read -r p l d; do
  python3 -I "$D/suy_nhan.py" "$p" "$RA/nhan" "$l" --docid "$d"
  python3 -I "$D/dung_dau_vao.py" "$p" "$RA/dau_vao" --docid "$d" > /dev/null
done < "$RA/ds.tsv"
for k in layout nhap_m12 nhap_khong_trong; do
  if [ -n "$N2" ]; then node "$D/doi_chieu.js" --nhan "$RA/nhan" --nhan2 "$N2" --dau-vao "$RA/dau_vao" --kieu $k --ra "$RA/doi_chieu_$k.json" --tap phat_trien | head -1
  else node "$D/doi_chieu.js" --nhan "$RA/nhan" --dau-vao "$RA/dau_vao" --kieu $k --ra "$RA/doi_chieu_$k.json" --tap phat_trien | head -1; fi
done
LOI=0
node "$D/rang_doi_chieu.js" --nhan "$RA/nhan" --dau-vao "$RA/dau_vao" --ra "$RA/rang_doi_chieu.json" || LOI=1
python3 -I "$D/rang_vong_biet_truoc.py" "$RA/vong" --ra "$RA/rang_vong_biet_truoc.json" || LOI=1
if [ -n "$N2" ]; then node "$D/rang_dong_thuan.js" --nhan "$RA/nhan" --nhan2 "$N2" --dau-vao "$RA/dau_vao" --ra "$RA/rang_dong_thuan.json" || LOI=1
else echo "rang_dong_thuan: bỏ qua (chưa cho thư mục nhãn doc_lap_v1)"; fi
exit $LOI
