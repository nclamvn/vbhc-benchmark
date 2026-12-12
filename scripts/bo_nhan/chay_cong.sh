#!/bin/sh
# CỔNG QĐ-40: chạy một lần trên 24 văn bản "cong" của docs/bo_nhan/mau_kiem.json với công cụ đã đóng băng (docs/bo_nhan/dong_bang.json).
# Văn bản dự phòng chỉ thay khi công cụ sập hoặc PDF không có lớp chữ (luật đặt trước); mọi lần thay được ghi vào ra/thay.tsv.
# Dùng: VBHC_CHAY_CONG=1 sh scripts/bo_nhan/chay_cong.sh <thư_mục_ra>
set -e
D="$(cd "$(dirname "$0")" && pwd)"; G="$D/../.."; RA="${1:?thư mục ra}"
mkdir -p "$RA/nhan" "$RA/nhan2" "$RA/dau_vao"; : > "$RA/thay.tsv"
python3 -I -c "
import json,sys
m=json.load(open(sys.argv[1]))['mau']
for loai in ['Công văn','Thông báo','Quyết định (cá biệt)','Công điện']:
    for x in [y for y in m if y['loai']==loai and y['vai_tro']=='cong']+[y for y in m if y['loai']==loai and y['vai_tro']=='du_phong']:
        print('/home/claude/vbhc/data/raw_pdf/'+x['docid']+'.pdf\t'+{'Công văn':'cong_van','Thông báo':'thong_bao','Quyết định (cá biệt)':'quyet_dinh','Công điện':'cong_dien'}[loai]+'\t'+x['docid']+'\t'+x['vai_tro'])
" "$G/docs/bo_nhan/mau_kiem.json" > "$RA/ds.tsv"
for loai in cong_van thong_bao quyet_dinh cong_dien; do
  n=0
  grep "	$loai	" "$RA/ds.tsv" | while IFS="$(printf '\t')" read -r p l d v; do
    [ "$(cat "$RA/.dem_$l" 2>/dev/null || echo 0)" -ge 6 ] && break
    if python3 -I "$D/suy_nhan.py" "$p" "$RA/nhan" "$l" --docid "$d" > /dev/null 2>"$RA/loi_$d.txt" \
       && python3 -I "$D/suy_doc_lap.py" "$p" "$RA/nhan2" "$l" > /dev/null 2>>"$RA/loi_$d.txt" \
       && python3 -I "$D/dung_dau_vao.py" "$p" "$RA/dau_vao" --docid "$d" > /dev/null 2>>"$RA/loi_$d.txt"; then
      echo $(( $(cat "$RA/.dem_$l" 2>/dev/null || echo 0) + 1 )) > "$RA/.dem_$l"; rm -f "$RA/loi_$d.txt"
    else printf '%s\t%s\t%s\tcông cụ lỗi, thay bằng dự phòng kế tiếp\n' "$l" "$d" "$v" >> "$RA/thay.tsv"; fi
  done
done
for k in nhap_m12 nhap_khong_trong layout; do
  node "$D/doi_chieu.js" --nhan "$RA/nhan" --nhan2 "$RA/nhan2" --dau-vao "$RA/dau_vao" --kieu $k --ra "$RA/doi_chieu_$k.json" --tap kiem | head -1
done
