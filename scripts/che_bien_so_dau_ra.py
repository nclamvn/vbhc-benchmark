"""Che chuỗi dạng biển số xe trong đầu ra mô hình đã công bố (QĐ-63, đầu mối quyết 18/12/2026: "Che hết bằng [BIỂN SỐ]").
Dùng đúng luật BIEN_SO của scripts/che_bo_sung.py (QĐ-25). Không đụng ket_qua/thu_rang/ (bộ câu cài giả để thử bộ che).
  python3 scripts/che_bien_so_dau_ra.py [--ghi]      không --ghi: chỉ đếm."""
import re, subprocess, sys, json
from che_bo_sung import BIEN_SO
fs = [f for f in subprocess.run(['git', 'ls-files', 'ket_qua'], capture_output=True, text=True).stdout.split()
      if f.endswith(('.jsonl', '.json', '.md')) and not f.startswith('ket_qua/thu_rang/')]
fs += [f for f in sys.argv[1:] if not f.startswith('--')]
kq = {}
for f in fs:
    t = open(f, encoding='utf-8').read(); n = [0]
    def thay(m): n[0] += 1; return (m.group(1) or '') + '[BIỂN SỐ]'
    t2 = BIEN_SO.sub(thay, t)
    if n[0]:
        kq[f] = n[0]
        if '--ghi' in sys.argv: open(f, 'w', encoding='utf-8').write(t2)
print(json.dumps(kq, ensure_ascii=False, indent=1)); print('tổng', sum(kq.values()), 'chỗ trong', len(kq), 'tệp', '(đã ghi)' if '--ghi' in sys.argv else '(chỉ đếm)')
