"""QĐ-80 · Quyết định bị bộ chặn lặp cắt giữa chừng thì còn thiếu điều nào.
khung(loai, van_ban) → None nếu không cần làm gì, hoặc (số điều cần viết, văn bản kèm khung "Điều n. " để mô hình viết tiếp).
Chỉ xét quyết định chưa có mục Nơi nhận. Không thêm nội dung nào ngoài chữ khung."""
import re
NOI_NHAN = re.compile(r'^\s*N[ơo]i\s+nh[ậa]n\s*:', re.M)
DIEU = re.compile(r'^[ \t]*Điều\s+(\d+)\s*[.:]', re.M)
LENH = re.compile(r'^[ \t]*QUYẾT ĐỊNH\s*:\s*$', re.M)
THI_HANH = re.compile(r'chịu trách nhiệm\s+(tổ chức\s+)?(thi\s+hành|thực\s+hiện)|có hiệu lực(\s+thi\s+hành)?\s+(kể\s+)?từ|căn cứ\s+(vào\s+)?quyết định này\s+(để\s+)?(thi\s+hành|thực\s+hiện)', re.I)


def _bo_dong_do(t):
    """Bỏ căn cứ cuối nếu còn dở câu (không kết bằng ; hoặc .), lùi về căn cứ trọn vẹn liền trước."""
    t = t.rstrip()
    if t.endswith((';', '.')): return t
    vt = [m.start() for m in re.finditer(r'^[ \t]*(Căn cứ|Theo đề nghị|Xét)\b', t, re.M)]
    return t[:vt[-1]].rstrip() if vt and t[:vt[-1]].strip() else t


def _bo_y_do(t):
    """Điều đang viết dở câu thì bỏ các dòng cuối tới hết câu trọn gần nhất, không vượt quá dòng "Điều n." và không quá 8 dòng."""
    d = t.rstrip().split('\n')
    for k in range(min(9, len(d))):
        x = d[len(d) - 1 - k].rstrip()
        if re.search(r'[.;/][”"]?$', x): return '\n'.join(d[:len(d) - k])
        if DIEU.match(x): break
    return t.rstrip()


def hop_le(them):
    """Chữ mô hình viết vào khung: quá ngắn, hoặc vào ngay phần Nơi nhận thì không phải là một điều."""
    return len(them.strip()) >= 20 and not re.search(r'N[ơo]i\s+nh[ậa]n\s*:', them[:60])


def khung(loai, t):
    if not loai.startswith('Quyết định') or NOI_NHAN.search(t): return None
    so = [int(x) for x in DIEU.findall(t)]
    if not so:
        d = _bo_dong_do(t)
        if not re.search(r'^[ \t]*Căn cứ\b', d, re.M): return None          # chưa có cả căn cứ: bài hỏng kiểu khác, không vá
        return 1, d + ('' if LENH.search(d) else '\n\nQUYẾT ĐỊNH:') + '\n\nĐiều 1. '
    if THI_HANH.search(t[DIEU.search(t).start():]): return None
    return max(so) + 1, _bo_y_do(t) + f'\n\nĐiều {max(so) + 1}. '


PHAN_XU = re.compile(r'khiếu\s+nại|tố\s+cáo|tranh\s+chấp|xử\s+phạt|vi\s+phạm\s+hành\s+chính|kỷ\s+luật|cưỡng\s+chế|thu\s+hồi\s+đất|bồi\s+thường', re.I)
def tu_quyet_ket_qua(loai, trich_yeu, y_chi_dao):
    """Quyết định phân xử quyền lợi của người khác mà người soạn chưa cho biết kết quả: chữ "chấp thuận", "không công nhận", "xử phạt" trong bài là do máy tự nghĩ."""
    return loai.startswith('Quyết định') and bool(PHAN_XU.search(trich_yeu)) and not (y_chi_dao or '').strip()


def cat_sau_ky(t):
    """Phần cuối do máy viết tiếp: đã tới chỗ ký tên mà còn viết thêm mục đánh số hoặc điều thì bỏ từ đó. Phụ lục sau chữ ký giữ nguyên."""
    m = NOI_NHAN.search(t); k = m and re.search(r'^[ \t]*\[Họ và tên\][ \t]*$', t[m.end():], re.M)
    if not k: return t
    a = m.end() + k.end(); d = re.match(r'\s*(?:\d+\.|Điều\s+\d+)\s', t[a:]); return t[:a] + '\n' if d else t
