#!/usr/bin/env bash
# Kiểm nhanh mọi thứ không cần mô hình: cú pháp, lỗi tĩnh, răng của bộ dựng, .docx, K1, K2 (mô hình giả), nghiệm thu tờ xem trước, bảng, PDF, hình.
# Chạy từ gốc kho:  bash scripts/kiem_nhanh.sh      → in ĐẠT/HỎNG từng mục, mã thoát 0 khi tất cả đạt.
# Phép kiểm cần MLX (Mac) hoặc kho v7 riêng thì ghi "BỎ QUA" kèm lý do, không tính là hỏng.
set -u
cd "$(dirname "$0")/.." || exit 1
HONG=0; CONG=${CONG:-8799}
muc() {   # muc "tên" lệnh...
  local ten="$1"; shift
  if "$@" > /tmp/vbhc_kiem.log 2>&1; then echo "ĐẠT     $ten"; else echo "HỎNG    $ten"; tail -5 /tmp/vbhc_kiem.log | sed 's/^/        /'; HONG=1; fi
}
bo() { echo "BỎ QUA  $1 · $2"; }

muc "cú pháp Python (compileall)" python3 -m compileall -q $(git ls-files '*.py')
muc "cú pháp JavaScript (vb.js, trang.html)" node -e "
const fs=require('fs'); require('./ban_soan_thao/vb.js');
const h=fs.readFileSync('ban_soan_thao/trang.html','utf8'); for (const m of h.matchAll(/<script>([\s\S]*?)<\/script>/g)) new Function(m[1]);"
if command -v ruff >/dev/null; then
  # scripts/bo_nhan và bản mã đã đo của QĐ-47 bị đóng băng bằng mã băm (docs/bo_nhan/dong_bang*.json): không sửa, không kiểm
  muc "lỗi tĩnh Python (ruff F, E9)" ruff check --select F,E9 --ignore F403 --no-cache $(git ls-files '*.py' | grep -v '^scripts/bo_nhan/' | grep -v qd47_van_ban_cu_vong2)
else bo "lỗi tĩnh Python" "chưa cài ruff (pip install ruff)"; fi
muc "răng bộ dựng thể thức vb.js" python3 scripts/thu/thu_rang_vb.py
muc "răng tệp .docx" python3 scripts/thu/thu_rang_docx.py
muc "răng kiểm nội dung" python3 scripts/thu/thu_rang_kiem_noi_dung.py
muc "răng bắt tên người, tên cơ quan máy tự thêm (QĐ-61)" python3 scripts/thu/thu_rang_tu_them.py
muc "răng K3 (QĐ-32)" python3 scripts/thu/thu_rang_k3mp.py
muc "răng v8" python3 scripts/thu/thu_rang_v8.py
muc "K1 phần máy chứa" python3 ban_soan_thao/kiem_k1.py may_chua
CO_TRINH_DUYET=0
if python3 -c "import playwright" 2>/dev/null; then
  python3 -c "from playwright.sync_api import sync_playwright as s; p=s().start(); p.chromium.launch().close(); p.stop()" >/dev/null 2>&1 && CO_TRINH_DUYET=1
fi
if [ "$CO_TRINH_DUYET" = 0 ] && python3 -c "import playwright" 2>/dev/null; then bo "K2 và nghiệm thu giao diện" "Playwright chưa có trình duyệt: chạy python3 -m playwright install chromium"
elif python3 -c "import playwright" 2>/dev/null; then
  muc "K2 với mô hình giả" python3 ban_soan_thao/kiem_k2.py gia
  python3 ban_soan_thao/may_chu.py --gia --cong "$CONG" > /tmp/vbhc_may_chu.log 2>&1 & PID=$!
  for _ in $(seq 30); do curl -s "http://127.0.0.1:$CONG/" >/dev/null 2>&1 && break; sleep 0.3; done
  muc "nghiệm thu tờ xem trước (QĐ-51)" python3 scripts/thu/nghiem_thu_xem_truoc.py "$CONG"
  muc "nghiệm thu chỗ trống gạch chân (QĐ-59)" python3 scripts/thu/nghiem_thu_cho_trong.py "$CONG"
  muc "nghiệm thu nút Để trống chỗ máy tự thêm (QĐ-60)" python3 scripts/thu/nghiem_thu_de_trong.py "$CONG"
  if ! python3 -c "import docx" 2>/dev/null; then bo "nghiệm thu bảng và hình (QĐ-56)" "chưa cài python-docx (pip install -r requirements.txt)"
  elif command -v soffice >/dev/null || command -v libreoffice >/dev/null; then
    muc "nghiệm thu bảng, PDF, phụ lục ngang (QĐ-56)" python3 scripts/thu/nghiem_thu_bang.py "$CONG"
    muc "nghiệm thu chèn hình (QĐ-56)" python3 scripts/thu/nghiem_thu_hinh.py "$CONG"
  else bo "nghiệm thu bảng và hình (QĐ-56)" "cần LibreOffice để dựng PDF từ tệp Word"; fi
  kill "$PID" 2>/dev/null
else bo "K2 và nghiệm thu giao diện" "chưa cài playwright"; fi
if python3 -c "import mlx" 2>/dev/null; then muc "răng chỉ mục mở rộng (cần MLX)" python3 scripts/thu/thu_rang_mo_rong.py
else bo "răng chỉ mục mở rộng" "cần MLX trên Mac"; fi
if [ -f data/stage4_v7/corpus.jsonl ]; then muc "quét trước khi chia sẻ (QĐ-49)" python3 scripts/quet_cong_bo.py
else bo "quét trước khi chia sẻ" "cần kho v7 cục bộ (data/stage4_v7)"; fi
echo; if [ "$HONG" = 0 ]; then echo "KẾT QUẢ: ĐẠT"; else echo "KẾT QUẢ: CÓ MỤC HỎNG"; fi
exit $HONG
