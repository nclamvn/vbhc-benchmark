"""QĐ-80 · Quyết định bị bộ chặn lặp cắt giữa chừng thì còn thiếu điều nào.
khung(loai, van_ban) → None nếu không cần làm gì, hoặc (số điều cần viết, văn bản kèm khung "Điều n. " để mô hình viết tiếp).
Chỉ xét quyết định chưa có mục Nơi nhận. Không thêm nội dung nào ngoài chữ khung."""
import re
NOI_NHAN = re.compile(r'^\s*N[ơo]i\s+nh[ậa]n\s*:', re.M)
DIEU = re.compile(r'^[ \t]*Điều\s+(\d+)\s*[.:]', re.M)
LENH = re.compile(r'^[ \t]*QUYẾT ĐỊNH\s*:\s*$', re.M)
THI_HANH = re.compile(r'chịu trách nhiệm\s+(tổ chức\s+)?(thi\s+hành|thực\s+hiện)|có hiệu lực(\s+thi\s+hành)?\s+(kể\s+)?từ|căn cứ\s+(vào\s+)?quyết định này\s+(để\s+)?(thi\s+hành|thực\s+hiện)', re.I)


def _bo_dong_do(t):
    """Bỏ căn cứ cuối nếu còn dở câu (không kết bằng ; . hoặc ,), lùi về căn cứ trọn vẹn liền trước."""
    t = t.rstrip()
    if t.endswith((';', '.', ',', ':')): return t
    vt = [m.start() for m in re.finditer(r'^[ \t]*(Căn cứ|Theo đề nghị|Xét)\b', t, re.M)]
    return t[:vt[-1]].rstrip() if vt and t[:vt[-1]].strip() else t


def khung(loai, t):
    if not loai.startswith('Quyết định') or NOI_NHAN.search(t): return None
    so = [int(x) for x in DIEU.findall(t)]
    if not so:
        d = _bo_dong_do(t)
        if not re.search(r'^[ \t]*Căn cứ\b', d, re.M): return None          # chưa có cả căn cứ: bài hỏng kiểu khác, không vá
        return 1, d + ('' if LENH.search(d) else '\n\nQUYẾT ĐỊNH:') + '\n\nĐiều 1. '
    if THI_HANH.search(t[DIEU.search(t).start():]): return None
    return max(so) + 1, t.rstrip() + f'\n\nĐiều {max(so) + 1}. '
