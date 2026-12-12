#!/bin/sh
# CỔNG QĐ-40, VÒNG 2 (QĐ-41): chạy MỘT lần trên 24 văn bản "cong" của docs/bo_nhan/mau_kiem_v2.json (đường dẫn lấy từ trường
# duong_dan) với công cụ đóng băng trong docs/bo_nhan/dong_bang_v2.json (điều phối tạo và commit trước khi chạy).
# - suy_nhan.py / dung_dau_vao.py chỉ mở mẫu v2 khi VBHC_CHAY_CONG=2 và mọi sha256 trong dong_bang_v2.json khớp.
# - Công văn, thông báo, quyết định: văn bản dự phòng chỉ thay khi công cụ sập (luật đặt trước); mọi lần thay ghi vào ra/thay.tsv.
# - Công điện: KHÔNG có dự phòng. Công cụ sập thì văn bản đó tính 0% (ra/sap.tsv -> doi_chieu --sap), không thay.
# Dùng: VBHC_CHAY_CONG=2 sh scripts/bo_nhan/chay_cong_v2.sh <thư_mục_ra>
set -e
D="$(cd "$(dirname "$0")" && pwd)"; G="$D/../.."; RA="${1:?thư mục ra}"
[ "$VBHC_CHAY_CONG" = "2" ] || { echo "Cần VBHC_CHAY_CONG=2" >&2; exit 2; }
[ -f "$G/docs/bo_nhan/dong_bang_v2.json" ] || { echo "Thiếu docs/bo_nhan/dong_bang_v2.json (điều phối tạo)" >&2; exit 2; }
python3 -I -c "
import json,hashlib,os,sys
g=sys.argv[1]; db=json.load(open(os.path.join(g,'docs/bo_nhan/dong_bang_v2.json')))['sha256']
sai=[p for p,h in db.items() if not os.path.exists(os.path.join(g,p)) or hashlib.sha256(open(os.path.join(g,p),'rb').read()).hexdigest()!=h]
sys.exit('sha256 không khớp dong_bang_v2.json: '+', '.join(sai)) if sai else print('đóng băng v2: khớp', len(db), 'tệp')
" "$G"
mkdir -p "$RA/nhan" "$RA/nhan2" "$RA/dau_vao"; : > "$RA/thay.tsv"; : > "$RA/sap.tsv"; rm -f "$RA"/.dem_*
python3 -I -c "
import json,sys
m=json.load(open(sys.argv[1]))['mau']
L={'Công văn':'cong_van','Thông báo':'thong_bao','Quyết định (cá biệt)':'quyet_dinh','Công điện':'cong_dien'}
for loai in ['Công văn','Thông báo','Quyết định (cá biệt)','Công điện']:
    for x in [y for y in m if y['loai']==loai and y['vai_tro']=='cong']+[y for y in m if y['loai']==loai and y['vai_tro']=='du_phong']:
        print(x['duong_dan']+'\t'+L[loai]+'\t'+x['docid']+'\t'+x['vai_tro'])
" "$G/docs/bo_nhan/mau_kiem_v2.json" > "$RA/ds.tsv"
for loai in cong_van thong_bao quyet_dinh cong_dien; do
  grep "	$loai	" "$RA/ds.tsv" | while IFS="$(printf '\t')" read -r p l d v; do
    [ "$(cat "$RA/.dem_$l" 2>/dev/null || echo 0)" -ge 6 ] && break
    if python3 -I "$D/suy_nhan.py" "$p" "$RA/nhan" "$l" --docid "$d" > /dev/null 2>"$RA/loi_$d.txt" \
       && python3 -I "$D/suy_doc_lap.py" "$p" "$RA/nhan2" "$l" > /dev/null 2>>"$RA/loi_$d.txt" \
       && python3 -I "$D/dung_dau_vao.py" "$p" "$RA/dau_vao" --docid "$d" > /dev/null 2>>"$RA/loi_$d.txt"; then
      echo $(( $(cat "$RA/.dem_$l" 2>/dev/null || echo 0) + 1 )) > "$RA/.dem_$l"; rm -f "$RA/loi_$d.txt"
    elif [ "$l" = "cong_dien" ]; then
      printf '%s\t%s\t%s\n' "$l" "$d" "công cụ lỗi, không có dự phòng: tính 0%" >> "$RA/sap.tsv"
      echo $(( $(cat "$RA/.dem_$l" 2>/dev/null || echo 0) + 1 )) > "$RA/.dem_$l"
      rm -f "$RA/nhan/$d.nhan.json" "$RA/nhan2/$d.nhan.json" "$RA/dau_vao/$d."*
    else
      printf '%s\t%s\t%s\tcông cụ lỗi, thay bằng dự phòng kế tiếp\n' "$l" "$d" "$v" >> "$RA/thay.tsv"
      rm -f "$RA/nhan/$d.nhan.json" "$RA/nhan2/$d.nhan.json" "$RA/dau_vao/$d."*
    fi
  done
done
for k in nhap_m12 nhap_khong_trong layout; do
  node "$D/doi_chieu.js" --nhan "$RA/nhan" --nhan2 "$RA/nhan2" --dau-vao "$RA/dau_vao" --kieu $k --sap "$RA/sap.tsv" --ra "$RA/doi_chieu_$k.json" --tap kiem_v2 | head -1
done
