"""QĐ-87 · Bút phê viết cộc ("Tiền: BTC chủ trì", "Giữ chắc QP, AN.") mà mô hình soạn thảo thì chép sát đề, nên văn bản ra cũng cộc. Trước khi soạn, nhờ chính mô hình gốc (tắt phần huấn luyện) viết từng ý thành câu văn hành chính đủ chủ ngữ, vị ngữ.
Phần mềm soát từng câu: đủ mọi con số, tên riêng, chữ phủ định của ý gốc và không thêm số, tên nào; không đạt thì giữ nguyên ý gốc. Không gọi mạng, không dùng mô hình ngoài."""
import re
import do_phu
HOA = 'A-ZĐÀÁẢÃẠĂẰẮẲẴẶÂẦẤẨẪẬÈÉẺẼẸÊỀẾỂỄỆÌÍỈĨỊÒÓỎÕỌÔỒỐỔỖỘƠỜỚỞỠỢÙÚỦŨỤƯỪỨỬỮỰỲÝỶỸỴ'
_GACH = re.compile(r'^\s*[-–+•*]\s*')
_BO_QUA = re.compile(r'^(?:kính\s+gửi|căn\s+cứ|theo\s+đề\s+nghị\s+tại|phụ\s+lục|hiệu\s+lực|thi\s+hành|họp\b|mục\s+\d|[^\n]*(?:cùng\s+đi|đi\s+cùng|dự(?:\s+họp)?|tham\s+dự|thành\s+phần)\s*:|xét\s+đề\s+nghị\s|(?:quy\s+chế|quy\s+định|điều\s+lệ|đề\s+án|kế\s+hoạch)[^:\n]{4,90}:\s*(?:ban\s+hành\s+)?kèm\s)', re.I)       # đã có phần mềm đặt đúng chỗ, hoặc là danh mục số liệu
HE_THONG = 'Bạn là chuyên viên văn phòng cơ quan nhà nước Việt Nam, viết văn bản hành chính chuẩn mực, ngắn gọn.'
LOI = '''Dưới đây là các ý ghi nhanh của lãnh đạo. Viết lại từng ý thành câu văn hành chính hoàn chỉnh để đưa thẳng vào {loai}.

Quy tắc bắt buộc:
- Giữ nguyên mọi con số, ngày tháng, số hiệu văn bản, tên cơ quan, tên người, tên dự án. Không đổi, không thêm, không bớt.
- Không thêm việc, thêm căn cứ, thêm nhận xét, thêm lời khen. Không bỏ việc nào. Giữ nguyên các chữ "không", "chưa", "trước", "trên", "khoảng".
- Nhãn đầu dòng như "Tiền:", "Chốt:", "Việc mới:" thì bỏ, diễn đạt thành câu.
- Chữ nói tắt thì viết đủ: "rà" là "rà soát", "đốc" là "đôn đốc", "xử nghiêm" là "xử lý nghiêm", "báo" là "báo cáo", "gỡ" là "tháo gỡ".
- Việc giao cho cơ quan nào thì câu bắt đầu bằng tên cơ quan đó.
- Mỗi ý viết trên đúng một dòng, giữ đúng số thứ tự. Không viết gì ngoài các dòng đó.

Ví dụ:
Ý ghi nhanh:
1. Tiền: Sở Tài chính lo, Sở Y tế phối hợp; thiếu thì báo UBND tỉnh trước 15/3/2024.
2. Sở Xây dựng: rà lại 12 chung cư cũ, chỗ nào nguy hiểm thì di dời ngay, không để dân ở.
3. Đánh giá: làm chậm, còn đùn đẩy.
Viết lại:
1. Sở Tài chính chủ trì, phối hợp với Sở Y tế bố trí kinh phí thực hiện; trường hợp thiếu kinh phí thì báo cáo Ủy ban nhân dân tỉnh trước ngày 15/3/2024.
2. Sở Xây dựng rà soát lại 12 chung cư cũ; đối với những nơi nguy hiểm, thực hiện di dời ngay, không để người dân tiếp tục ở.
3. Việc triển khai thực hiện còn chậm, còn tình trạng đùn đẩy trách nhiệm.

Ý ghi nhanh:
{y}
Viết lại:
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
    a, b = len(goc.split()), len(moi.split())
    if b > 2.3 * a + 12: return 'dài quá'
    if b < 0.6 * a: return 'ngắn quá'
    m1 = _SH.sub(lambda m: ' ' if m[0].split(' ngày')[0] in nen and m[0].split(' ngày')[0] not in goc and re.search(r'nghị định|thông tư|quyết định|nghị quyết|công văn|văn bản|tờ trình', goc, re.I) else m[0], moi)      # "nghị định này" viết rõ thành số hiệu đề có cho
    lech = {x for x in _so(goc) - _so(moi) if not (x in _CHU_SO and re.search(r'(?<![\wÀ-ỹ])' + _CHU_SO[x] + r'(?![\wÀ-ỹ])', moi, re.I))} | (_so(m1) - _so(goc))
    if lech: return 'khác con số: ' + ', '.join(sorted(lech))[:60]
    G, M = goc.lower(), moi.lower(); mat = [x for x in _rieng(goc) if x.lower() not in M]
    if mat: return 'mất tên: ' + ', '.join(mat)[:60]
    nen = nen.lower(); m2 = _CHUNG.sub(lambda m: ' ' if m[0].lower() in nen else m[0], moi)      # "Hội đồng", "Dự án" mà cả bản giao việc đang nói tới thì không phải thêm tên
    them = [x for x in _rieng(_CUM_CHO.sub(' ', m2)) if x.lower() not in G and x not in _CHO_THEM]
    dau = re.match(r'[' + HOA + r'][\wÀ-ỹ]*(?:\s+[' + HOA + r'][\wÀ-ỹ]*)+', moi); them += [x for x in (dau[0].split() if dau and not _CUM_CHO.match(moi) else []) if x.lower() not in G and x not in _CHO_THEM]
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


def viet_lai(sinh, y, loai, toi_da=2900):
    """sinh(tin nhắn, số mã tối đa) → chữ. Trả (yêu cầu đã viết lại, [{'goc','moi','giu'}])."""
    D = y.split('\n'); chon = [i for i, d in enumerate(D) if _GACH.match(d) and not _BO_QUA.match(_GACH.sub('', d)) and len(d.split()) >= 5]
    if not chon: return y, []
    goc = [_GACH.sub('', D[i]).strip() for i in chon]; de = '\n'.join(f'{k}. {g}' for k, g in enumerate(goc, 1))
    hoi = lambda de, them='': [{'role': 'system', 'content': HE_THONG}, {'role': 'user', 'content': LOI.format(loai=loai.lower().split(' (')[0], y=de) + them}]
    def bot(g, c):                                                                       # "Bộ Xây dựng: dứt điểm bản vẽ" không được thành "Bộ Xây dựng chủ trì, dứt điểm": đề không giao vai chủ trì
        if re.search(r'chủ\s+trì|đứng\s+ra|đầu\s+mối|thường\s+trực|(?<![\wÀ-ỹ])(?:lo|cùng|phối\s+hợp|với)(?![\wÀ-ỹ])', g, re.I): return c
        c = re.sub(r'^([^,;.]{3,70}?)\s+chủ\s+trì,\s+phối\s+hợp\s+với\s+các\s+(?:cơ\s+quan|đơn\s+vị|bộ|ngành)[^,;.]{0,30}?(?:liên\s+quan)\s+(?=[a-zà-ỹđ])', r'\1 ', c); return re.sub(r'^([^,;.]{3,70}?)\s+chủ\s+trì(?:,\s+|\s+)(?!phối\s+hợp)(?=[a-zà-ỹđ])', r'\1 ', c)
    gon = lambda c: re.sub(r'^(?:Nhận định|Nhìn nhận|Đánh giá)\s+chung\s+là\s+(?=[^,;.]{3,40}?\slà\s)([a-zà-ỹđ])', lambda m: m[1].upper(), re.sub(r'\s+', ' ', c).strip())
    doc = lambda ra: {int(m[1]): gon(m[2]) for m in re.finditer(r'^\s*(\d+)\s*[.)]\s*(.+)$', ra, re.M)}; doc0 = doc; doc = lambda ra: {k: bot(goc[k - 1], c) if 0 < k <= len(goc) else c for k, c in doc0(ra).items()}
    L = doc(sinh(hoi(de), int(len(de) * 0.9) + 300)); LY = {k: dat(g, L.get(k, ''), y) for k, g in enumerate(goc, 1)}; hong = [k for k in LY if LY[k]]
    if hong:                                                                             # câu bị giữ gốc: nhờ viết lại riêng những câu ấy một lần nữa, nói rõ sai gì
        de2 = '\n'.join(f'{k}. {goc[k - 1]}' for k in hong); ly = '; '.join(f'ý {k} lần trước {LY[k]}' for k in hong)
        L2 = doc(sinh(hoi(de2, f'(Lưu ý, lần viết trước bị trả lại: {ly}. Bám sát từng chữ của ý gốc hơn, chỉ sửa cho thành câu.)\nViết lại:\n'), int(len(de2) * 0.9) + 300))
        for k in hong:
            l2 = dat(goc[k - 1], L2.get(k, ''), y)
            if not l2: L[k], LY[k] = L2[k], ''
    nk = []
    for k, i in enumerate(chon, 1):
        nk.append({'goc': goc[k - 1], 'moi': L.get(k, ''), 'giu': LY[k]})
        if not LY[k]: D[i] = '- ' + L[k]
    while len('\n'.join(D)) > toi_da:                                                    # đường soạn nhận tối đa 3.000 ký tự: trả câu dài thêm nhiều nhất về nguyên gốc
        X = [(len(D[i]) - len(g) - 2, k) for k, (i, g) in enumerate(zip(chon, goc)) if not nk[k]['giu']]
        if not X or max(X)[0] <= 0: break
        k = max(X)[1]; D[chon[k]] = '- ' + goc[k]; nk[k]['giu'] = 'quá độ dài'
    return '\n'.join(D), nk


def ap(y, nk):
    """Áp lại nhật ký viết lại đã có lên yêu cầu (tính lại không cần mô hình)."""
    T = {x['goc']: x['moi'] for x in nk if x['goc'] and not x['giu']}
    return '\n'.join('- ' + T[g] if (g := _GACH.sub('', d).strip()) in T else d for d in y.split('\n'))
