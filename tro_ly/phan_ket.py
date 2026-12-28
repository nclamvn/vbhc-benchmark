"""QĐ-80 · Quyết định bị bộ chặn lặp cắt giữa chừng thì còn thiếu điều nào.
khung(loai, van_ban) → None nếu không cần làm gì, hoặc (số điều cần viết, văn bản kèm khung "Điều n. " để mô hình viết tiếp).
Chỉ xét quyết định chưa có mục Nơi nhận. Không thêm nội dung nào ngoài chữ khung."""
import difflib, re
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
        if DIEU.match(x):   # cả điều chỉ có một câu dở: bỏ điều đó nếu phía trên còn điều khác
            tren = '\n'.join(d[:len(d) - 1 - k]).rstrip(); return tren if DIEU.search(tren) else t.rstrip()
    return t.rstrip()


def bo_do_cuoi_dieu(t):
    """Điều cuối viết dở câu (không phải dòng ký tên) thì lùi về câu trọn; lùi không được thì giữ nguyên."""
    x = t.rstrip()
    return t if not DIEU.search(t) or re.search(r'[.;/][”"]?$|\]$', x) else _bo_y_do(t)


def hop_le(them):
    """Chữ mô hình viết vào khung: quá ngắn, hoặc vào ngay phần Nơi nhận thì không phải là một điều."""
    return len(them.strip()) >= 20 and not re.search(r'N[ơo]i\s+nh[ậa]n\s*:', them[:60])


def khung(loai, t):
    if not loai.startswith('Quyết định') or NOI_NHAN.search(t): return None
    so = [int(x) for x in DIEU.findall(t)]
    if not so:
        d = _bo_dong_do(t)
        if not re.search(r'^[ \t]*Căn cứ\b', d, re.M): return None          # chưa có cả căn cứ: bài hỏng kiểu khác, không vá
        return 1, d + ('' if LENH.search(d) else '\n\nQUYẾT ĐỊNH:') + '\n\nĐiều 1.'
    t = bo_do_cuoi_dieu(t); so = [int(x) for x in DIEU.findall(t)]
    if THI_HANH.search(t[DIEU.search(t).start():]): return None
    return max(so) + 1, t.rstrip() + f'\n\nĐiều {max(so) + 1}.'


PHAN_XU = re.compile(r'khiếu\s+nại|tố\s+cáo|tranh\s+chấp|xử\s+phạt|vi\s+phạm\s+hành\s+chính|kỷ\s+luật|cưỡng\s+chế|thu\s+hồi\s+đất|bồi\s+thường', re.I)
def tu_quyet_ket_qua(loai, trich_yeu, y_chi_dao):
    """Lời cảnh báo khi người soạn chưa cho biết phần quyết định của việc, nên chữ trong bài là do máy tự nghĩ; '' nếu không thuộc diện này.
    Quyết định phân xử quyền lợi của người khác: "chấp thuận", "không công nhận", "xử phạt". Thông báo kết luận, ý kiến chỉ đạo: lời của một người cụ thể trong cuộc họp có thật."""
    if (y_chi_dao or '').strip(): return ''
    if loai.startswith('Quyết định') and PHAN_XU.search(trich_yeu): return 'đề chưa cho biết kết quả giải quyết, nên kết luận trong các điều là máy tự viết; ghi kết quả vào ô Yêu cầu thêm rồi soạn lại'
    if loai == 'Thông báo' and re.search(r'kết\s+luận|ý\s+kiến\s+(?:chỉ\s+đạo|của)', trich_yeu, re.I): return 'đề chưa có nội dung kết luận của cuộc họp, nên các ý giao việc trong bài là máy tự viết, không phải lời người chủ trì; ghi các kết luận vào ô Yêu cầu thêm rồi soạn lại'
    return ''


def cat_sau_ky(t):
    """Phần cuối do máy viết tiếp: đã tới chỗ ký tên mà còn viết thêm mục đánh số hoặc điều thì bỏ từ đó. Phụ lục sau chữ ký giữ nguyên."""
    m = NOI_NHAN.search(t); k = m and re.search(r'^[ \t]*\[Họ và tên\][ \t]*$', t[m.end():], re.M)
    if not k: return t
    a = m.end() + k.end(); d = re.match(r'\s*(?:\d+\.|Điều\s+\d+)\s', t[a:]); return t[:a] + '\n' if d else t


# ---------- QĐ-81: công văn, thông báo, công điện bị chặn lặp cắt giữa chừng
XONG_CAU = re.compile(r'(?:[.;]|\./\.)\s*["”’)]*$')
MO_MUC = re.compile(r'^\s*(?:\d+(?:\.\d+)*\s*[.)]|[a-zđ]\s*[.)]|\([ivx]+\)|[-–+•*]|Điều\s+\d+|[IVX]+\s*\.)\s*')
def cac_doan(t):
    """[(đầu, cuối, chữ)] theo đoạn thật: văn bản học từ bản quét hay xuống dòng giữa câu, nên dòng sau chỉ mở đoạn mới khi dòng trước đã trọn câu hoặc dòng sau có dấu mục."""
    ra, dau, vt = [], None, 0
    for d in t.split('\n'):
        a, b = vt, vt + len(d); vt = b + 1
        if not d.strip(): continue
        if ra and not XONG_CAU.search(ra[-1][2]) and not ra[-1][2].endswith(':') and not MO_MUC.match(d): ra[-1] = (ra[-1][0], b, ra[-1][2] + ' ' + d.strip())
        else: ra.append((a, b, d.strip()))
    return ra


_tu = lambda x: re.findall(r'\w+', MO_MUC.sub('', x).lower())
def gan_trung(a, b, nguong=0.9):
    a, b = _tu(a), _tu(b)
    if min(len(a), len(b)) < 15: return False
    m = difflib.SequenceMatcher(None, a, b, autojunk=False); return m.real_quick_ratio() >= nguong and m.quick_ratio() >= nguong and m.ratio() >= nguong


def chay_lan(t, giu=None):
    """Ba mục dài liền nhau gần như y hệt, chỉ đổi tên đơn vị ("Phối hợp với Sở … trong việc …"): mô hình đang chạy lan. → vị trí cuối mục đầu tiên của chuỗi, hoặc None. giu(mục) đúng thì là việc người soạn giao, không tính."""
    if not t.endswith('\n'): return None
    M = [d for d in cac_doan(t)[-8:]][-3:]
    if len(M) < 3 or not all(MO_MUC.match(d[2]) and XONG_CAU.search(d[2]) for d in M) or not (gan_trung(M[0][2], M[1][2]) and gan_trung(M[1][2], M[2][2])): return None
    return None if giu and giu(M[2][2]) else M[0][1]


def don_duoi(t, bo_gan_trung=True):
    """bo_gan_trung: đúng/sai, hoặc hàm(mục) → có được bỏ không.
    Bài bị cắt: bỏ các đoạn cuối viết dở, tiêu đề không còn ý nào bên dưới và mục cuối gần như chép lại mục trước. Trả (bài đã dọn, số đoạn đã bỏ).
    Không bao giờ bỏ câu mở đầu "… như sau:"; thân bài không còn gì thì trả nguyên bài (None)."""
    D = cac_doan(t); n = len(D)
    while D:
        x = D[-1][2]; mo = MO_MUC.match(x)
        if x.endswith(':') and not mo: return None, 0                                    # chỉ còn câu mở đầu
        if not XONG_CAU.search(x) or bo_gan_trung and mo and any(gan_trung(x, y[2]) for y in D[:-1]) and (bo_gan_trung is True or bo_gan_trung(x)): D.pop(); continue
        break
    if not D or not any(XONG_CAU.search(y[2]) for y in D): return None, 0
    return t[:D[-1][1]].rstrip(), n - len(D)


CO_KET = {'Thông báo': re.compile(r'thông\s+báo\s+(?:để|đến|tới|cho)|Trên\s+đây\s+là|trân\s+trọng\s+thông\s+báo', re.I),
          'Công văn': re.compile(r'thông\s+báo\s+(?:để|đến|tới|cho)|Trân\s+trọng|(?:đề\s+nghị|yêu\s+cầu|kính\s+đề\s+nghị)[^\n.]{0,220}(?:thực\s+hiện|báo\s+cáo|xem\s+xét|phối\s+hợp|triển\s+khai)|Nhận\s+(?:được\s+)?(?:Công\s+)?văn\s+(?:bản\s+)?này', re.I)}
def khung_ket(loai, co_quan, trich_yeu, t):
    """Khung câu kết theo loại, rút từ 963 văn bản thật (thông báo 173/196, công văn của Văn phòng Chính phủ 528/628 kết bằng "… thông báo để …").
    None: đã có câu kết, hoặc loại không cần câu kết riêng (công điện, chỉ thị, công văn của Thủ tướng: kết bằng chính mục cuối)."""
    if loai not in CO_KET: return None
    D = cac_doan(t)
    if D and CO_KET[loai].search(D[-1][2]): return None
    cq = re.sub(r'\s+', ' ', co_quan).strip()
    if loai == 'Thông báo':
        if re.search(r'kết\s+quả\s+(?:công\s+tác\s+)?chỉ\s+đạo', trich_yeu, re.I): return 'Trên đây là kết quả chỉ đạo, điều hành'
        return ('Văn phòng Chính phủ' if cq in ('Thủ tướng Chính phủ', 'Chính phủ') else cq) + ' thông báo để'
    if cq in ('Thủ tướng Chính phủ', 'Chính phủ'): return None
    return cq + (' thông báo để' if cq == 'Văn phòng Chính phủ' else ' đề nghị')


def cau_ket_san(khung_, co_quan, trich_yeu):
    """Câu kết viết sẵn, chỉ dùng chữ của đề. Thông báo kết quả điều hành: nhắc lại đúng trích yếu như văn bản thật. Loại khác: dùng khi câu mô hình viết không đạt."""
    if khung_.startswith('Trên đây'):
        x = re.sub(r'^\s*(?:(?:V/v|Về việc)\s+)?(?:Thông báo\s+)?', '', re.sub(r'\s+', ' ', trich_yeu), flags=re.I).strip(' .;,'); return f'Trên đây là {x[:1].lower() + x[1:]}. {' '.join(co_quan.split())} trân trọng thông báo./.'
    return khung_ + (' các cơ quan, đơn vị liên quan biết, thực hiện./.' if khung_.endswith('thông báo để') else ' các cơ quan, đơn vị liên quan phối hợp thực hiện./.')


def muc_giong_nhau(t):
    """[(mục trước, mục sau)] các mục trong thân bài giống nhau từ 90%: không tự bỏ vì có thể cố ý giao cùng việc cho hai nơi, chỉ báo người soạn."""
    v = NOI_NHAN.search(t); M = [d[2] for d in cac_doan(t[:v.start()] if v else t) if MO_MUC.match(d[2]) and len(_tu(d[2])) >= 15 and not d[2].endswith(':')]; ra = []
    for j, x in enumerate(M):
        y = next((y for y in M[:j] if gan_trung(x, y)), None)
        if y: ra.append((' '.join(y.split()[:7]), ' '.join(x.split()[:7])))
    return ra


def cau_ket(khung_, them):
    """Lấy đúng một câu mô hình viết nối vào khung. Câu kết là câu khuôn mẫu: có chữ số, tên người để trống, xuống mục mới hoặc quá dài thì không nhận."""
    m = re.match(r'\s*(.{3,420}?)(?:\s*\./\.|\.(?=\s|$))', them, re.S)
    if not m: return None
    x = re.sub(r'\s+', ' ', m.group(1)).strip(' ,;')
    if '\n\n' in m.group(1).strip() or re.search(r'…|\[|Nơi nhận|:$', x) or re.search(r'\d', x) and not khung_.startswith('Trên đây'): return None
    return f'{khung_} {x}./.'


class ChongChep:
    """Bộ xử lý xác suất cho mlx_lm: cấm viết tiếp một chuỗi n mã đã có trong phần thân đã viết (n lớn để tên luật, tên dự án dài vẫn lặp được)."""
    def __init__(self, ma_cu, n=30):
        self.n, self.h, self.b, self.dau, self.so_lan = n, [], {}, True, 0
        for x in ma_cu: self._them(x)
    def _them(self, x):
        self.h.append(x)
        if len(self.h) >= self.n: self.b.setdefault(tuple(self.h[-self.n:-1]), set()).add(x)
    def cam(self): return self.b.get(tuple(self.h[-(self.n - 1):]), ()) if len(self.h) >= self.n - 1 else ()
    def __call__(self, tokens, logits):
        if self.dau: self.dau = False
        else: self._them(int(tokens[-1]))
        c = list(self.cam())
        if c:
            import mlx.core as mx; self.so_lan += 1; logits[:, mx.array(c)] = -float('inf')
        return logits
