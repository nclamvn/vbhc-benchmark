#!/bin/bash
# Kiểm tái lập pilot từ một bản clone sạch (M6 · đóng gói). Không cần GPU.
#   bash scripts/kiem_tai_lap.sh                  → bước 1–2 (chỉ cần Python 3)
#   VBHC_TOAN_VAN=<toan_van_v4.jsonl> bash scripts/kiem_tai_lap.sh   → thêm bước 3–4 (ghép toàn văn ở kho_v4/ trước, xem kho_v4/README.md; bước 4 cần transformers)
set -u; LOI=0
echo "1. Chấm lại mọi tệp trả lời, so với điểm đã công bố"
cp ket_qua/bang_xep_hang.json /tmp/bxh_cong_bo.json
python3 scripts/bang_xep_hang.py > /dev/null && if cmp -s ket_qua/bang_xep_hang.json /tmp/bxh_cong_bo.json; then echo "   KHỚP: bảng xếp hạng tính lại trùng từng byte"; else echo "   LỆCH: xem git diff ket_qua/bang_xep_hang.json"; LOI=1; fi
echo "2. Bộ kiểm trung thực chạy trên văn bản thật (mức báo nhầm)"
python3 scripts/kiem_trung_thuc.py m3/chi_muc_kiem_trung_thuc.csv.xz m3/test_dap_an.jsonl --tham-chieu
if [ -n "${VBHC_TOAN_VAN:-}" ]; then
  echo "3. Dựng lại bộ đánh giá M3, so từng byte"
  for f in test_de.jsonl test_dap_an.jsonl valid.jsonl chia_tap.json; do cp m3/$f /tmp/goc_$f; done
  python3 scripts/m3_dung_bo.py > /dev/null
  for f in test_de.jsonl test_dap_an.jsonl valid.jsonl chia_tap.json; do cmp -s m3/$f /tmp/goc_$f && echo "   KHỚP m3/$f" || { echo "   LỆCH m3/$f"; LOI=1; }; done
  echo "4. Dựng lại tập huấn luyện v2 và v4, so từng byte"
  cp m6/valid.jsonl /tmp/goc_m6_valid.jsonl; cp m6b/valid.jsonl /tmp/goc_m6b_valid.jsonl; xz -dc m6/train.jsonl.xz > /tmp/goc_m6_train.jsonl; xz -dc m6b/train.jsonl.xz > /tmp/goc_m6b_train.jsonl
  python3 scripts/m6_du_lieu_v2.py > /dev/null && python3 scripts/m6_du_lieu_v4.py > /dev/null
  for p in m6/train m6/valid m6b/train m6b/valid; do cmp -s $p.jsonl /tmp/goc_${p%%/*}_${p##*/}.jsonl && echo "   KHỚP $p.jsonl" || { echo "   LỆCH $p.jsonl"; LOI=1; }; done
  echo "5. Dựng lại bảng đồng viện dẫn và tập v5 (M7), so từng byte"
  cp m7/dong_vien_dan.json /tmp/goc_m7_dvd.json; cp m7/valid.jsonl /tmp/goc_m7_valid.jsonl; xz -dc m7/train.jsonl.xz > /tmp/goc_m7_train.jsonl
  python3 scripts/tra_cuu.py --dung > /dev/null && python3 scripts/m7_du_lieu_v5.py > /dev/null
  cmp -s m7/dong_vien_dan.json /tmp/goc_m7_dvd.json && echo "   KHỚP m7/dong_vien_dan.json" || { echo "   LỆCH m7/dong_vien_dan.json"; LOI=1; }
  for p in train valid; do cmp -s m7/$p.jsonl /tmp/goc_m7_$p.jsonl && echo "   KHỚP m7/$p.jsonl" || { echo "   LỆCH m7/$p.jsonl"; LOI=1; }; done
  echo "6. Dựng lại tập v6 (M7b), so từng byte"
  cp m7b/valid.jsonl /tmp/goc_m7b_valid.jsonl; xz -dc m7b/train.jsonl.xz > /tmp/goc_m7b_train.jsonl
  python3 scripts/m7b_du_lieu_v6.py > /dev/null
  for p in train valid; do cmp -s m7b/$p.jsonl /tmp/goc_m7b_$p.jsonl && echo "   KHỚP m7b/$p.jsonl" || { echo "   LỆCH m7b/$p.jsonl"; LOI=1; }; done
  if [ -d data/text_du_trang ]; then
    echo "7. Dựng lại kho v5 (bù trang) và tập v7 (M8.1), so từng byte"
    python3 scripts/m8_kho_v5.py > /dev/null
    for M in 3000 6000; do
      cp m8_$M/valid.jsonl /tmp/goc_m8_${M}_valid.jsonl; xz -dc m8_$M/train.jsonl.xz > /tmp/goc_m8_${M}_train.jsonl
      VBHC_TOAN_VAN=data/stage4_v5/corpus.jsonl VBHC_MAX_TOKEN=$M VBHC_RA=m8_$M python3 scripts/m8_du_lieu_v7.py > /dev/null 2>&1
      for p in train valid; do cmp -s m8_$M/$p.jsonl /tmp/goc_m8_${M}_$p.jsonl && echo "   KHỚP m8_$M/$p.jsonl" || { echo "   LỆCH m8_$M/$p.jsonl"; LOI=1; }; done
    done
  fi
  if [ -d data/dot_b/text ]; then
    echo "8. Dựng lại kho v6 (đợt cào B), bảng đồng viện dẫn M8 và tập v7b, so từng byte"
    cp m8/chia_tap_dot_b.json /tmp/goc_ctb.json; cp m8/dong_vien_dan.json /tmp/goc_dvd8.json; cp m8b_6000/valid.jsonl /tmp/goc_m8b_valid.jsonl; xz -dc m8b_6000/train.jsonl.xz > /tmp/goc_m8b_train.jsonl
    python3 scripts/m8_dot_b_xu_ly.py ghep > /dev/null
    VBHC_TOAN_VAN=data/stage4_v6/corpus.jsonl VBHC_CHIA_TAP_THEM=m8/chia_tap_dot_b.json VBHC_DVD_RA=m8/dong_vien_dan.json python3 scripts/tra_cuu.py --dung > /dev/null
    VBHC_DVD=m8/dong_vien_dan.json VBHC_TOAN_VAN=data/stage4_v6/corpus.jsonl VBHC_CHIA_TAP_THEM=m8/chia_tap_dot_b.json VBHC_MAX_TOKEN=6000 VBHC_RA=m8b_6000 python3 scripts/m8_du_lieu_v7.py > /dev/null 2>&1
    for p in "m8/chia_tap_dot_b.json /tmp/goc_ctb.json" "m8/dong_vien_dan.json /tmp/goc_dvd8.json" "m8b_6000/valid.jsonl /tmp/goc_m8b_valid.jsonl" "m8b_6000/train.jsonl /tmp/goc_m8b_train.jsonl"; do
      set -- $p; cmp -s $1 $2 && echo "   KHỚP $1" || { echo "   LỆCH $1"; LOI=1; }
    done
  fi
  if [ -d data/dot_c/qn/text ] && [ -d data/dot_c/lc/text ]; then
    echo "9. Dựng lại kho v7 (đợt cào C: Quảng Ninh, Lai Châu), bảng đồng viện dẫn và tập v7c, so từng byte"
    cp m8/chia_tap_dot_c.json /tmp/goc_ctc.json; cp m8/dong_vien_dan_c.json /tmp/goc_dvdc.json; cp m8c_6000/valid.jsonl /tmp/goc_m8c_valid.jsonl; xz -dc m8c_6000/train.jsonl.xz > /tmp/goc_m8c_train.jsonl
    python3 scripts/m8_dot_c_xu_ly.py ghep > /dev/null
    VBHC_TOAN_VAN=data/stage4_v7/corpus.jsonl VBHC_CHIA_TAP_THEM=m8/chia_tap_dot_c.json VBHC_DVD_RA=m8/dong_vien_dan_c.json python3 scripts/tra_cuu.py --dung > /dev/null
    VBHC_LOAI_THEM='Kế hoạch,Báo cáo' VBHC_DVD=m8/dong_vien_dan_c.json VBHC_TOAN_VAN=data/stage4_v7/corpus.jsonl VBHC_CHIA_TAP_THEM=m8/chia_tap_dot_c.json VBHC_MAX_TOKEN=6000 VBHC_RA=m8c_6000 python3 scripts/m8_du_lieu_v7.py > /dev/null 2>&1
    for p in "m8/chia_tap_dot_c.json /tmp/goc_ctc.json" "m8/dong_vien_dan_c.json /tmp/goc_dvdc.json" "m8c_6000/valid.jsonl /tmp/goc_m8c_valid.jsonl" "m8c_6000/train.jsonl /tmp/goc_m8c_train.jsonl"; do
      set -- $p; cmp -s $1 $2 && echo "   KHỚP $1" || { echo "   LỆCH $1"; LOI=1; }
    done
  fi
fi
echo "10. Bàn soạn thảo: phép thử không cần mô hình (lõi, máy chủ, bộ tổng hợp K3)"
for t in "kiem_k1.py may_chua" "kiem_k2.py gia" "kiem_k3.py"; do python3 ban_soan_thao/$t > /tmp/bst.txt 2>&1 && echo "   ĐẠT $t" || { echo "   LỆCH $t"; tail -5 /tmp/bst.txt; LOI=1; }; done
[ $LOI = 0 ] && echo "=== TÁI LẬP ĐẠT" || echo "=== CÓ BƯỚC LỆCH"
exit $LOI
