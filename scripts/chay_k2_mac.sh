#!/bin/bash
# K2 Bàn soạn thảo: kiểm máy chủ trong máy, hàng đợi và nhật ký với mô hình thật, trên Mac. Khoảng 6 phút. Dán vào Terminal (thay <mã> bằng mã commit được gửi kèm):
#   curl -fsSL https://raw.githubusercontent.com/nclamvn/vbhc-benchmark/<mã>/scripts/chay_k2_mac.sh | bash
# Cắm sạc, tắt ứng dụng nặng. Bước kiểm tự chặn mọi kết nối ra ngoài.
set -u
GOC="$HOME/Documents/vbhc-benchmark"; R="$HOME/Documents/vbhc-ketqua"; KQ="$R/k2"; mkdir -p "$KQ" "$R/ban_soan_thao"
exec > >(tee -a "$KQ/nhat_ky.txt") 2>&1
echo "=== K2 bắt đầu $(date '+%F %T')"
git -C "$GOC" pull -q --ff-only || { echo "LỖI: git pull"; exit 1; }
cd "$GOC" || exit 1; source .venv/bin/activate
echo "--- phần không cần mô hình (máy chủ, hàng đợi, nhật ký, từ chối)"
python3 ban_soan_thao/kiem_k2.py gia || { echo "=== phần không mô hình KHÔNG ĐẠT, dừng"; exit 2; }
MH=$(python3 ban_soan_thao/chuan_bi.py | tail -1) || { echo "=== LỖI chuẩn bị mô hình, dừng"; exit 1; }
[ -d "$MH" ] || { echo "=== LỖI: không có thư mục mô hình ($MH)"; exit 1; }
echo "$MH" > "$R/ban_soan_thao/mo_hinh.txt"
echo "--- phần mô hình thật qua đường HTTP: 5 bản nháp và 5 lần trích, đối chiếu từng ký tự với tệp đã công bố"
env -u MLX_MAX_OPS_PER_BUFFER -u MLX_MAX_MB_PER_BUFFER caffeinate -ims python3 ban_soan_thao/kiem_k2.py mac --model "$MH" --ra "$KQ"; MA=$?
case $MA in
  0) echo "=== K2 XONG $(date '+%F %T'): ĐẠT. Kết quả: $KQ/bang_k2.json"
     echo "=== Mở bàn soạn thảo để dùng thử:  bash $GOC/scripts/mo_ban_soan_thao.sh";;
  2) echo "=== K2 XONG $(date '+%F %T'): KHÔNG ĐẠT. Kết quả: $KQ/bang_k2.json";;
  3) echo "=== K2 DỪNG $(date '+%F %T'): máy chủ báo lỗi khi chạy mô hình (dòng LỖI ở trên). Gửi nhật ký $KQ/nhat_ky.txt";;
  *) echo "=== K2 CHƯA CHẠY XONG $(date '+%F %T') (mã $MA). Gửi nhật ký $KQ/nhat_ky.txt";;
esac
