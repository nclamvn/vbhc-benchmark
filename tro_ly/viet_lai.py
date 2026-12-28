"""QĐ-87 · Bút phê viết cộc ("Tiền: BTC chủ trì", "Giữ chắc QP, AN.") mà mô hình soạn thảo thì chép sát đề, nên văn bản ra cũng cộc. Trước khi soạn, nhờ chính mô hình gốc (tắt phần huấn luyện) viết từng ý thành câu văn hành chính đủ chủ ngữ, vị ngữ.
Phần mềm soát từng câu: đủ mọi con số, tên riêng, chữ phủ định của ý gốc và không thêm số, tên nào; không đạt thì giữ nguyên ý gốc. Không gọi mạng, không dùng mô hình ngoài."""
import re
import chu_tat, do_phu, loi_dan
HOA = 'A-ZĐÀÁẢÃẠĂẰẮẲẴẶÂẦẤẨẪẬÈÉẺẼẸÊỀẾỂỄỆÌÍỈĨỊÒÓỎÕỌÔỒỐỔỖỘƠỜỚỞỠỢÙÚỦŨỤƯỪỨỬỮỰỲÝỶỸỴ'
_GACH = re.compile(r'^\s*(?:[-–+•*▪►●○]\s*|\d{1,2}[.)]\s+|[a-zđ][.)]\s+)?')      # QĐ-89: mọi dòng, không chỉ dòng gạch đầu dòng
_NHAN = re.compile(r'^\s*(?:\[([^\]\n]{1,40})\]|((?:KN|B|M|Ý|Việc|Mục|Phần|Bước|Kiến nghị|Khoản)\s?\d{1,2})(?=[\s,:–>-])|([^:>\n;.–]{2,40}?)(?=\s*[:>]\s|\s+[–-]\s))\s*[:>–,-]?\s*')
_BO_QUA = re.compile(r'^(?:kính\s+gửi|căn\s+cứ|theo\s+đề\s+nghị\s+tại|phụ\s+lục|hiệu\s+lực|thi\s+hành|họp\b|mục\s+\d|[^\n]*(?:cùng\s+đi|đi\s+cùng|dự(?:\s+họp)?|tham\s+dự|thành\s+phần)\s*:|xét\s+đề\s+nghị\s|(?:quy\s+chế|quy\s+định|điều\s+lệ|đề\s+án|kế\s+hoạch)[^:\n]{4,90}:\s*(?:ban\s+hành\s+)?kèm\s)', re.I)       # đã có phần mềm đặt đúng chỗ, hoặc là danh mục số liệu
HE_THONG = 'Bạn là chuyên viên văn phòng cơ quan nhà nước Việt Nam, viết văn bản hành chính chuẩn mực, ngắn gọn.'
LOI = '''Dưới đây là các ý ghi nhanh của lãnh đạo. Viết lại từng ý thành câu văn hành chính hoàn chỉnh để đưa thẳng vào {loai}{ve}.

Quy tắc bắt buộc:
- Giữ nguyên mọi con số, ngày tháng, số hiệu văn bản, tên cơ quan, tên người, tên dự án. Không đổi, không thêm, không bớt.
- Không thêm việc, thêm căn cứ, thêm nhận xét, thêm lời khen. Không bỏ việc nào. Giữ nguyên các chữ "không", "chưa", "trước", "trên", "khoảng".
- Nhãn đầu dòng như "Tiền:", "Chốt:", "Việc mới:", "[Vì sao]", "KN1,", "Chung –", "B2 – Đơn nói gì:" thì bỏ hẳn, diễn đạt thành câu. Nhãn là tên cơ quan ("Tỉnh:", "Bộ Y tế –") thì cơ quan ấy là chủ ngữ.
- Lời nói thường ("cái", "nhé", "xem rồi", "cứ thế mà làm", "lo", "soi", "vá") thì đổi sang văn hành chính, giữ đúng nghĩa.
- Dòng "(Đề mục: …)" cho biết các ý ngay dưới là việc của ai hoặc thuộc phần nào. Không chép dòng ấy, không đổi việc sang cơ quan khác. Dưới đề mục là tên cơ quan thì ý bắt đầu bằng động từ, không nhắc lại tên cơ quan.
- Ý nào đã là câu hành chính đủ rồi thì chép lại y nguyên.
- Ý nào chỉ là lời dặn người soạn (ai soạn, ai ký, gửi cho ai, cách trình bày, không ấn định hạn) thì viết đúng một chữ: BỎ
- Chữ nói tắt thì viết đủ: "rà" là "rà soát", "đốc" là "đôn đốc", "xử nghiêm" là "xử lý nghiêm", "báo" là "báo cáo", "gỡ" là "tháo gỡ".
- Việc giao cho cơ quan nào thì câu bắt đầu bằng tên cơ quan đó.
- Mỗi ý viết trên đúng một dòng, giữ đúng số thứ tự. Không viết gì ngoài các dòng đó.

Ví dụ:
Ý ghi nhanh:
1. Tiền: Sở Tài chính lo, Sở Y tế phối hợp; thiếu thì báo UBND tỉnh trước 15/3/2024.
2. Sở Xây dựng: rà lại 12 chung cư cũ, chỗ nào nguy hiểm thì di dời ngay, không để dân ở.
3. Đánh giá: làm chậm, còn đùn đẩy.
4. Anh Bình soạn giúp, trong văn bản chỉ cần nói gọn.
Viết lại:
1. Sở Tài chính chủ trì, phối hợp với Sở Y tế bố trí kinh phí thực hiện; trường hợp thiếu kinh phí thì báo cáo Ủy ban nhân dân tỉnh trước ngày 15/3/2024.
2. Sở Xây dựng rà soát lại 12 chung cư cũ; đối với những nơi nguy hiểm, thực hiện di dời ngay, không để người dân tiếp tục ở.
3. Việc triển khai thực hiện còn chậm, còn tình trạng đùn đẩy trách nhiệm.
4. BỎ

Ý ghi nhanh:
{y}
{goi_y}Viết lại:
'''
_SO = re.compile(r'\d+(?:[.,]\d+)*')
_so = lambda t: {re.sub(r'^0+(?=\d)', '', x) for x in _SO.findall(t)}
_CHO_THEM = set('Bộ Các Giao Yêu Đề Việc Trong Đối Trường Đồng Về Khi Nếu Riêng Căn Theo Trước Sau'.split())
_CUM_CHO = re.compile(r'Tổng\s+Liên\s+đoàn\s+Lao\s+động\s+Việt\s+Nam|Ngân\s+hàng\s+Nhà\s+nước\s+Việt\s+Nam|(?:Phó\s+)?Thủ\s+tướng\s+Chính\s+phủ|Ủy\s+ban\s+nhân\s+dân|Văn\s+phòng\s+Chính\s+phủ|Chính\s+phủ|Nhà\s+nước')      # viết đủ tên chung thì không phải thêm cơ quan
def _rieng(t):
    """Chữ viết hoa không đứng đầu câu: tên cơ quan, tên người, tên dự án."""
    return {m[0] for m in re.finditer(r'(?<=[\w,:(“"] )[' + HOA + r'][\wÀ-ỹ&-]*', re.sub(r'(?<=[.;:])\s+(?=[' + HOA + r'])', ' ', t))}
_PHU = re.compile(r'(?<![\wÀ-ỹ])(không|chưa|chẳng|cấm|tuyệt đối|chỉ)(?![\wÀ-ỹ])', re.I)
_CHU_SO = dict(zip('2 3 4 5 6 7 8 9 10'.split(), 'hai ba bốn năm sáu bảy tám chín mười'.split()))
_SH = re.compile(r'\d+[a-z]?/(?:\d{4}/)?[A-ZĐ][\w&Đ-]*(?: ngày \d{1,2}/\d{1,2}/\d{4})?')
_VIEC = [(re.compile(r'(?<![\wÀ-ỹ])(?:' + a + r')(?![\wÀ-ỹ])', re.I), re.compile(r'(?<![\wÀ-ỹ])(?:' + b + r')(?![\wÀ-ỹ])', re.I)) for a, b in [      # việc mới xuất hiện trong câu viết lại → chữ phải có ở ý gốc
    ('đạo đức', 'đạo đức'), ('chuẩn bị', 'chuẩn|soạn|sẵn sàng'), ('hồ sơ', 'hồ sơ|giấy tờ'), ('theo dõi', 'dõi|bám|nắm'), ('đôn đốc', 'đốc|thúc|nhắc'), ('chịu trách nhiệm', 'trách nhiệm|chịu|lo'), ('báo cáo', 'báo'), ('kiểm tra', 'kiểm|soát|rà|xem'),
    ('giám sát', 'giám|soát|sát'), ('tổng hợp', 'tổng hợp|gom|gộp|tập hợp'), ('ban hành', 'ban hành|ra|ký|sửa'), ('đề xuất', 'đề xuất|xin|nêu|kiến nghị|trình|đề nghị|tính|cách|phương án'), ('phê duyệt', 'duyệt|quyết'), ('thẩm định', 'thẩm'),
    ('thanh tra', 'thanh tra'), ('xử lý', 'xử|lý|gỡ|giải quyết|phạt'), ('công khai', 'công khai|công bố|minh bạch'), ('tuyên truyền', 'tuyên truyền|truyền thông|phổ biến|dân biết|vận động'), ('khen thưởng', 'khen|thưởng'), ('kỷ luật', 'kỷ luật'),
    ('định kỳ|hằng tháng|hàng tháng|hằng quý|hàng quý|hằng năm|hàng năm', 'định kỳ|tháng|quý|năm|tuần'), ('thường xuyên', 'thường xuyên|liên tục|đều'), ('thời gian thực hiện|tiến độ', 'thời gian|tiến độ|hạn|chậm|kịp|xong|quý|năm'), ('tạm dừng|chấm dứt|thu hồi', 'dừng|chấm dứt|thu hồi|thôi|bỏ|ngừng')]]
_CHUNG = re.compile(r'(?<![\wÀ-ỹ])(?:Hội đồng|Tổ công tác|Ban Chỉ đạo|Dự án|Đề án|Kế hoạch|Chương trình|Quyết định|Thông báo|Công điện|Nghị quyết|Quy chế)(?![\wÀ-ỹ])', re.I)
_NHAN_DAU = re.compile(r'^[^:;.]{2,32}:\s+')
def dat(goc, moi, nen=''):
    """→ '' nếu câu viết lại dùng được, ngược lại là lý do giữ câu gốc."""
    if not moi: return 'thiếu dòng'
    if re.fullmatch(r'BỎ[ .]*', moi): return '' if loi_dan.la_dan(goc) else 'máy định bỏ cả ý'
    n = _NHAN.match(goc); goc0 = goc
    if n and re.search(r'\d', n[0]) and not re.search(r'\d{3}|/', n[0]): goc = goc[n.end():] or goc      # "KN1, …", "Tỉnh, việc 2: …"
    a, b = len(goc.split()), len(moi.split())
    if b > 2.3 * a + 12: return 'dài quá'
    if b < 0.6 * a: return 'ngắn quá'
    m1 = _SH.sub(lambda m: ' ' if m[0].split(' ngày')[0] in nen and m[0].split(' ngày')[0] not in goc and re.search(r'nghị định|thông tư|quyết định|nghị quyết|công văn|văn bản|tờ trình', goc, re.I) else m[0], moi)      # "nghị định này" viết rõ thành số hiệu đề có cho
    lech = {x for x in _so(goc) - _so(moi) if not (x in _CHU_SO and re.search(r'(?<![\wÀ-ỹ])' + _CHU_SO[x] + r'(?![\wÀ-ỹ])', moi, re.I))} | (_so(m1) - _so(goc))
    if lech: return 'khác con số: ' + ', '.join(sorted(lech))[:60]
    G, M = goc.lower(), moi.lower(); mat = [x for x in _rieng(goc) if x.lower() not in M and not chu_tat.da_mo(x, moi)]
    if mat: return 'mất tên: ' + ', '.join(mat)[:60]
    nen = nen.lower(); m2 = _CHUNG.sub(lambda m: ' ' if m[0].lower() in nen else m[0], moi)      # "Hội đồng", "Dự án" mà cả bản giao việc đang nói tới thì không phải thêm tên
    co_tat = {w for w in chu_tat.TAT.findall(goc)}; duoc = lambda x: x.lower() in G or x in _CHO_THEM or (re.search(r'(?<![\wÀ-ỹ])(?:Tỉnh|tỉnh|Bộ|Công ty|Dự án|Đề án|Quy chế|Luật|Kế hoạch|Thành phố|địa phương)(?![\wÀ-ỹ])', goc0) and x.lower() in nen) or any(chu_tat._dau(x.lower()) in w for w in co_tat)
    them = [x for x in _rieng(_CUM_CHO.sub(' ', m2)) if not duoc(x)]
    dau = re.match(r'[' + HOA + r'][\wÀ-ỹ]*(?:\s+[' + HOA + r'][\wÀ-ỹ]*)+', moi); them += [x for x in (dau[0].split() if dau and not _CUM_CHO.match(moi) else []) if not duoc(x)]
    if them: return 'thêm tên: ' + ', '.join(them)[:60]
    g0 = _NHAN_DAU.sub('', goc) if re.match(r'(?:chưa|không)\s+(?:được|đạt|tốt|ổn)\b', goc, re.I) else goc      # nhãn "Chưa được:" bỏ đi thì chữ "chưa" đi theo
    if {x.lower() for x in _PHU.findall(g0)} - {'chỉ', 'tuyệt đối'} != {x.lower() for x in _PHU.findall(moi)} - {'chỉ', 'tuyệt đối'} and not (g0 != goc and {x.lower() for x in _PHU.findall(goc)} - {'chỉ', 'tuyệt đối'} >= {x.lower() for x in _PHU.findall(moi)} - {'chỉ', 'tuyệt đối'} >= {x.lower() for x in _PHU.findall(g0)} - {'chỉ', 'tuyệt đối'}): return 'khác chữ phủ định'
    if any(re.search(x, goc) and not re.search(z, moi) for x, z in do_phu._KQ): return 'mất kết luận'
    w = {x for x in do_phu._tieng(goc) if not x.isdigit()}
    if w and len(w & do_phu._tieng(moi)) < 0.55 * len(w): return 'đổi chữ nhiều quá'
    for c in re.split(r'(?<=[^\d.][^\d.])\.\s+|;\s+', goc):                              # từng vế: bỏ rơi hẳn một vế ("Thuế tỉnh: tính, thu tiền …") cũng là bỏ việc
        wc = {x for x in do_phu._tieng(c) if not x.isdigit()}
        if len(wc) >= 4 and len(wc & do_phu._tieng(moi)) < 0.34 * len(wc): return 'mất ý: ' + c.strip()[:60]
    muc = lambda t: {x.lower() for x in re.findall(r'(?<![\wÀ-ỹ])(trên|hơn|khoảng|gần|dưới|tối đa|tối thiểu|ít nhất|không quá|trước|sau|chậm nhất)\s+(?=(?:ngày\s+)?\d)', t, re.I)}
    if muc(goc) - muc(moi): return 'mất chữ: ' + ', '.join(muc(goc) - muc(moi))
    nhe = [a for a, b in (('cố', 'cố|phấn đấu'), ('phấn đấu', 'phấn đấu|cố gắng'), ('nên', 'nên|cần'), ('có thể', 'có thể'), ('dự kiến', 'dự kiến'), ('khuyến khích', 'khuyến khích'), ('đề nghị', 'đề nghị')) if re.search(r'(?<![\wÀ-ỹ])' + a + r'(?![\wÀ-ỹ])', G) and not re.search(r'(?<![\wÀ-ỹ])(?:' + b + r')(?![\wÀ-ỹ])', M) and not (a == 'cố' and re.search(r'sự cố|củng cố|cố tình|cố ý|cố vấn', G)) and not (a == 'nên' and re.search(r'nên\s+(?:phải|cần)|trở nên|,\s+nên', G))]
    if nhe: return 'mất mức độ: ' + ', '.join(nhe)      # "cố có ít nhất 02 dự án" không được thành "phải có"
    viec = [m[0] for a, b in _VIEC if (m := a.search(moi)) and not b.search(goc)]
    if viec: return 'thêm việc: ' + ', '.join(viec)[:60]
    if re.search(r'[\u3400-\u9fff]|```|\*\*', moi): return 'ký tự lạ'
    return ''


def _so_lieu(d):
    "Dòng danh mục số liệu (số hóa đơn, mã, ngày): không viết lại."
    w = d.split(); return sum(bool(re.search(r'\d', x)) for x in w) >= 0.3 * len(w) or bool(re.search(r':\s*(?:[\w/.-]*\d[\w/.-]*(?:,\s*|\.?\s*$)){2,}$', d))
def can_viet(d):
    "Dòng cần viết lại: có nội dung, không phải đề mục (kết thúc bằng dấu hai chấm), không phải dòng phần mềm đã đặt đúng chỗ hay danh mục số liệu."
    g = _GACH.sub('', d).strip(); return bool(g) and not g.endswith(':') and len(g.split()) >= 4 and not _BO_QUA.match(_NHAN.sub('', g) if g[:1] == '[' else g) and not _so_lieu(d)
def viet_lai(sinh, y, loai, toi_da=2900, nen='', ve='', ngo=None):
    """sinh(tin nhắn, số mã tối đa) → chữ. nen: trích yếu, câu dặn (tên có ở đó thì câu viết lại được dùng). ngo: chữ viết tắt chưa chắc và các nghĩa có thể. Trả (yêu cầu đã viết lại, [{'goc','moi','giu'}])."""
    D = y.split('\n'); chon = [i for i, d in enumerate(D) if can_viet(d)]
    if not chon: return y, []
    goc = [_GACH.sub('', D[i]).strip() for i in chon]; muc = {}; hien = ''                                       # đề mục đang đứng trên ("Bộ Xây dựng:"): cho mô hình biết việc của ai
    for i, d in enumerate(D):
        g = _GACH.sub('', d).strip()
        if g.endswith(':') and len(g.split()) <= 16: hien = g
        elif not _GACH.match(d)[0].strip() and not re.match(r'\s', d): hien = '' if i in chon and hien and not re.match(r'\s*[a-zà-ỹđ]', d) and any(_GACH.match(D[j])[0].strip() for j in chon if muc.get(j) == hien) else hien
        muc[i] = hien
    def ghep(K):
        ra, cu = [], ''
        for k in K:
            m = muc.get(chon[k - 1], '')
            if m != cu and m: ra.append(f'(Đề mục: {m})')
            cu = m; ra.append(f'{k}. {goc[k - 1]}')
        return '\n'.join(ra)
    de = ghep(range(1, len(goc) + 1))
    goi = ''.join(f'(Chữ viết tắt "{w}" ở đây có thể là: {", ".join(L)}. Chọn nghĩa hợp với cả câu, viết đủ chữ.)\n' for w, L in (ngo or {}).items() if re.search(r'(?<![\wÀ-ỹ])' + w + r'(?![\wÀ-ỹ])', de)); ve_ = (' ' + ve.strip().rstrip('.')) if ve.strip() else ''; nen_ = y + ' ' + nen
    hoi = lambda de, them='': [{'role': 'system', 'content': HE_THONG}, {'role': 'user', 'content': LOI.format(loai=loai.lower().split(' (')[0], y=de, ve=ve_, goi_y=goi) + them}]
    def bot(g, c):                                                                       # "Bộ Xây dựng: dứt điểm bản vẽ" không được thành "Bộ Xây dựng chủ trì, dứt điểm": đề không giao vai chủ trì
        if re.search(r'chủ\s+trì|đứng\s+ra|đầu\s+mối|thường\s+trực|(?<![\wÀ-ỹ])(?:lo|cùng|phối\s+hợp|với)(?![\wÀ-ỹ])', g, re.I): return c
        c = re.sub(r'^([^,;.]{3,70}?)\s+chủ\s+trì,\s+phối\s+hợp\s+với\s+các\s+(?:cơ\s+quan|đơn\s+vị|bộ|ngành)[^,;.]{0,30}?(?:liên\s+quan)\s+(?=[a-zà-ỹđ])', r'\1 ', c); return re.sub(r'^([^,;.]{3,70}?)\s+chủ\s+trì(?:,\s+|\s+)(?!phối\s+hợp)(?=[a-zà-ỹđ])', r'\1 ', c)
    gon = lambda c: re.sub(r'^(?:Nhận định|Nhìn nhận|Đánh giá)\s+chung\s+là\s+(?=[^,;.]{3,40}?\slà\s)([a-zà-ỹđ])', lambda m: m[1].upper(), re.sub(r'\s+', ' ', c).strip())
    doc = lambda ra: {int(m[1]): gon(m[2]) for m in re.finditer(r'^\s*(\d+)\s*[.)]\s*(.+)$', ra, re.M)}; doc0 = doc; doc = lambda ra: {k: bot(goc[k - 1], c) if 0 < k <= len(goc) else c for k, c in doc0(ra).items()}
    L = doc(sinh(hoi(de), int(len(de) * 0.9) + 300)); LY = {k: dat(g, L.get(k, ''), nen_) for k, g in enumerate(goc, 1)}; hong = [k for k in LY if LY[k]]
    if hong:                                                                             # câu bị giữ gốc: nhờ viết lại riêng những câu ấy một lần nữa, nói rõ sai gì
        de2 = ghep(hong); ly = '; '.join(f'ý {k} lần trước {LY[k]}' for k in hong)
        L2 = doc(sinh(hoi(de2, f'(Lưu ý, lần viết trước bị trả lại: {ly}. Bám sát từng chữ của ý gốc hơn, chỉ sửa cho thành câu.)\nViết lại:\n'), int(len(de2) * 0.9) + 300))
        for k in hong:
            l2 = dat(goc[k - 1], L2.get(k, ''), nen_)
            if not l2: L[k], LY[k] = L2[k], ''
        for k in [k for k in hong if LY[k]][:8]:                                          # lần cuối: từng câu một, không để câu khác làm nhiễu
            c = doc(sinh(hoi(ghep([k])), int(len(goc[k - 1]) * 0.9) + 120)).get(k, ''); l3 = dat(goc[k - 1], c, nen_)
            if not l3: L[k], LY[k] = c, ''
    nk = []
    for k, i in enumerate(chon, 1):
        nk.append({'goc': goc[k - 1], 'moi': L.get(k, ''), 'giu': LY[k]})
        dau = _GACH.match(D[i])[0] if _GACH.match(D[i])[0].strip() else '- '
        if not LY[k]: D[i] = '' if re.fullmatch(r'BỎ[ .]*', L[k]) else dau + L[k]
        elif goc[k - 1] in D[i] and not _GACH.match(D[i])[0].strip(): D[i] = '- ' + D[i].strip()
    while len('\n'.join(D)) > toi_da:                                                    # đường soạn nhận tối đa 3.000 ký tự: trả câu dài thêm nhiều nhất về nguyên gốc
        X = [(len(D[i]) - len(g) - 2, k) for k, (i, g) in enumerate(zip(chon, goc)) if not nk[k]['giu']]
        if not X or max(X)[0] <= 0: break
        k = max(X)[1]; D[chon[k]] = '- ' + goc[k]; nk[k]['giu'] = 'quá độ dài'
    return re.sub(r'\n{2,}', '\n', '\n'.join(D)).strip(), nk


def ap(y, nk):
    """Áp lại nhật ký viết lại đã có lên yêu cầu (tính lại không cần mô hình)."""
    T = {x['goc']: x['moi'] for x in nk if x['goc'] and not x['giu']}; T.update({chu_tat.mo(g)[0]: m for g, m in list(T.items())})
    ra = [((_GACH.match(d)[0] if _GACH.match(d)[0].strip() else '- ') + T[g] if not re.fullmatch(r'BỎ[ .]*', T[g]) else '') if (g := _GACH.sub('', d).strip()) in T else d for d in y.split('\n')]
    return '\n'.join(d for d in ra if d.strip())
