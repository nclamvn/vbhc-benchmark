"""Chặn lặp cho đường soạn văn bản của trợ lý (QĐ-72). Bộ chặn cũ (scripts/chan_lap.py, dùng trong giao thức đo nên không sửa) chỉ so các đoạn
cách nhau bằng dòng trống; thử thật 24/12 cho thấy bản 30B còn lặp theo hai kiểu nó không thấy:
  1. danh sách mỗi ý một dòng (Thông báo 330: 47 dòng trùng)      2. một cụm chép đi chép lại trong cùng một dòng (Thông báo 648: hơn 20 lần).
cat(van_ban) trả về chữ đã bỏ phần lặp, hoặc None nếu chưa lặp. Chỉ bỏ chữ mô hình vừa lặp, không thêm chữ nào."""
import re
TOI_THIEU = 40        # dòng ngắn hơn (tên cơ quan, "Như trên;") được phép trùng nhau
CUM = 14              # số chữ của một cụm để coi là lặp trong dòng
SO_LAN = 3


def _chuan(x): return re.sub(r'\s+', ' ', re.sub(r'^\s*(\d+(\.\d+)*|[a-zđ]|[-–+•*])\s*[.)]?\s+', '', x.strip().lower())).rstrip(' .;,:/')


def lap_dong(t):
    """Dòng trọn câu (kết bằng . hoặc ;, từ 60 chữ cái) trùng một dòng trước đó, hoặc hai dòng liền nhau cùng trùng → vị trí đầu chỗ trùng.
    Văn bản quét có dòng ngắt giữa câu nên một dòng dở câu trùng nhau chưa phải là lặp."""
    if not t.endswith('\n'): return None
    d = t[:-1].split('\n'); i = [k for k, x in enumerate(d) if x.strip()]
    if len(i) < 3 or i[-1] != len(d) - 1: return None
    c = [_chuan(d[k]) for k in i]; dau = lambda k: len('\n'.join(d[:k])) + (1 if k else 0)
    if len(c[-1]) >= 60 and re.search(r'[.;]\s*(/\.)?\s*$', d[-1]) and c[-1] in c[:-1]: return dau(i[-1])
    if len(c[-1]) >= TOI_THIEU and len(c[-2]) >= TOI_THIEU and any(c[k:k + 2] == c[-2:] for k in range(len(c) - 3)): return dau(i[-2])
    return None


def lap_cum(t):
    """Cụm 14 chữ cuối xuất hiện từ 3 lần, cách đều nhau, trong dòng đang viết → vị trí ngay trước lần lặp thứ hai."""
    dau = t.rfind('\n') + 1; w = [(m.start(), m.group(0).lower()) for m in re.finditer(r'\S+', t[dau:])]
    if len(w) < CUM * SO_LAN: return None
    chu = [x for _, x in w]; cum = chu[-CUM:]; vt = [i for i in range(len(chu) - CUM + 1) if chu[i:i + CUM] == cum]
    if len(vt) < SO_LAN: return None
    chu_ky = vt[-1] - vt[-2]
    if chu_ky < 4 or any(vt[-k] - vt[-k - 1] != chu_ky for k in range(1, SO_LAN)): return None
    bat = len(chu)   # lùi tới đầu chuỗi tuần hoàn
    while bat - chu_ky - 1 >= 0 and chu[bat - 1] == chu[bat - 1 - chu_ky]: bat -= 1
    return dau + w[min(bat, len(w) - 1)][0]


def cat(t):
    c = lap_dong(t)
    if c is not None: return t[:c].rstrip() + '\n'
    c = lap_cum(t)
    if c is None: return None
    s = t[:c].rstrip(); dau = s.rfind('\n') + 1; m = list(re.finditer(r'[.;](?=\s|$)', s[dau:]))
    if m: return s[:dau + m[-1].end()] + '\n'                 # lùi về hết câu trọn cuối cùng của dòng
    m = list(re.finditer(r',(?=\s)|\s\(\d+\)', s[dau:]))      # dòng chỉ có một câu dài: lùi về dấu phẩy cuối, khép câu
    return (s[:dau + m[-1].start()] if m else s).rstrip(' ,;:') + '.\n'
