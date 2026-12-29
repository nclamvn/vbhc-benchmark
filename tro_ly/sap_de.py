"""QĐ-96 · Đọc lời giao việc bằng cách để mô hình SẮP LẠI thành bản ghi có mục, phần mềm đối chiếu.

QĐ-94 cắt đề thành mẩu rồi hỏi từng mẩu là lời dặn hay việc giao. Cách ấy chỉ đúng khi mỗi mẩu tự nó đủ nghĩa. Người thật còn viết hỏi đáp,
ghi ngược từ dưới lên, dặn cách viết ngay trong nội dung ("chỗ ngang giá mở ngoặc nói rõ hai thứ: …"). Muốn sắp đúng phải đọc cả bài.
Ở đây mô hình gốc 14B đọc cả bài một lần, sắp vào các mục; phần mềm so bản sắp với lời giao việc: số, ngày, số hiệu, tên cơ quan không được thêm;
ý nào của đề chưa thấy ở mục nào thì hỏi lại riêng ý ấy; hỏng thì quay về cách đọc QĐ-94."""
import re, unicodedata
import chuan_yeu_cau as CY, do_phu, chu_tat

HOA = 'A-ZĐÀÁẢÃẠĂẰẮẲẴẶÂẦẤẨẪẬÈÉẺẼẸÊỀẾỂỄỆÌÍỈĨỊÒÓỎÕỌÔỒỐỔỖỘƠỜỚỞỠỢÙÚỦŨỤƯỪỨỬỮỰỲÝỶỸỴ'
_gon = lambda t: re.sub(r'\s+', ' ', str(t or '')).strip()
kd = lambda s: ''.join(c for c in unicodedata.normalize('NFD', str(s).lower().replace('đ', 'd')) if not unicodedata.combining(c))
MUC = [('GUI', 'GỬI'), ('NHAN', 'NƠI NHẬN'), ('KY', 'NGƯỜI KÝ'), ('YKIEN', 'NGƯỜI CHO Ý KIẾN'), ('HOP', 'CUỘC HỌP'), ('B', 'BỐI CẢNH'), ('X', 'NHẬN XÉT'), ('V', 'VIỆC GIAO'), ('D', 'LỜI DẶN NGƯỜI SOẠN')]

HE = 'Bạn là thư ký văn phòng của một cơ quan nhà nước Việt Nam. Bạn đọc lời giao việc ghi vội và sắp lại thành bản ghi có mục cho chuyên viên soạn văn bản. Bạn chỉ sắp lại những gì người giao đã nói, không thêm, không bớt.'

LUAT = '''Quy tắc:
1. Giữ chữ của người giao: số, ngày, số hiệu, tên cơ quan, tên người, điều kiện ("nếu có", "chỉ được", "ban đầu"), từ chỉ hậu quả ("chết", "bị thương") phải y như lời giao việc. Được bỏ lời nói chuyện, được nối câu cho trọn ý. Không thêm việc, không thêm cơ quan, không thêm hạn, không giải thích. Lời giao việc gõ không dấu thì viết lại có dấu.
2. Chữ viết tắt để nguyên như người giao viết, không tự mở ra, không đoán nghĩa.
3. BỐI CẢNH: tình hình, sự việc, tin báo, văn bản đến, việc đã làm rồi, lời chia buồn, mục đích, lý do. NHẬN XÉT: lời khen, lời phê bình, đánh giá của lãnh đạo. VIỆC GIAO: điều lãnh đạo yêu cầu, đồng ý, kết luận. Thông báo kết luận họp thì không dùng BỐI CẢNH: cuộc họp bàn gì, ai dự, ai báo cáo ghi ở CUỘC HỌP; tình hình và lý do lãnh đạo nói ghi ở NHẬN XÉT.
4. LỜI DẶN NGƯỜI SOẠN: mọi câu nói với người soạn về cách viết: dài ngắn, thứ tự, chữ tắt, chữ hoa, đừng ghi gì, không có hạn, chừa trống, bao giờ trình, ai xem. Các câu này không được nằm lẫn trong BỐI CẢNH, NHẬN XÉT hay VIỆC GIAO, kể cả khi đi liền sau một việc giao.
5. Nhưng khi lời dặn cho biết một nội dung phải có trong văn bản ("mở ngoặc nói rõ hai thứ: A, B"; "câu cuối báo để Bộ X thực hiện"; "mục 1 đến 3 đều có vế phối hợp với Bộ Y"; "bản mềm gửi vào địa chỉ này"; "gửi kèm phụ lục") thì đưa nội dung ấy vào đúng chỗ của nó, đúng những mục được nói đến.
6. Người giao dặn thứ tự (ghi ngược, tách theo cơ quan, cái gì để trước) thì sắp theo lời dặn ấy.
7. Mỗi cơ quan một số; một cơ quan có nhiều việc thì tách a), b), c). Việc không nói rõ ai làm thì chỉ ghi việc, không đoán.
8. Không bỏ sót ý nào. Mục nào lời giao việc không nói thì ghi "không": không nói ai ký thì NGƯỜI KÝ ghi "không", không nói nơi nhận thì NƠI NHẬN ghi "không".'''

VI_DU = [('Công văn', 'V/v bổ sung máy xét nghiệm cho tỉnh Kon Tum', '''Em làm giúp anh cái công văn gửi Bộ Y tế với tỉnh Kon Tum, chị Trần Thị Lan (PCN) ký thay. Chuyện là tỉnh có văn bản 215/UBND-KGVX ngày 03/02/2023 xin thêm máy xét nghiệm vì mùa mưa sốt xuất huyết tăng, câu đầu em ghi là xét đề nghị của tỉnh. PTTg Nguyễn Văn An đồng ý về chủ trương. Bộ Y tế cân đối máy, cấp cho tỉnh trước 20/3/2023, phần này nhớ mở ngoặc ghi rõ loại máy: máy ELISA, máy đếm tế bào. Tỉnh lo chỗ đặt máy, người vận hành, vượt khả năng thì báo Bộ, cái này không có hạn em đừng tự thêm. Nơi nhận thêm Bộ Tài chính. Một trang thôi, xong đưa anh xem.''',
'''[GỬI] Bộ Y tế; UBND tỉnh Kon Tum
[NƠI NHẬN] Bộ Tài chính
[NGƯỜI KÝ] PCN Trần Thị Lan
[NGƯỜI CHO Ý KIẾN] PTTg Nguyễn Văn An
[CUỘC HỌP] không
[BỐI CẢNH]
- Xét đề nghị của UBND tỉnh Kon Tum tại văn bản 215/UBND-KGVX ngày 03/02/2023 xin thêm máy xét nghiệm vì mùa mưa sốt xuất huyết tăng.
[NHẬN XÉT] không
[VIỆC GIAO]
1. Đồng ý về chủ trương.
2. Bộ Y tế: cân đối máy (máy ELISA, máy đếm tế bào), cấp cho tỉnh trước 20/3/2023.
3. UBND tỉnh Kon Tum: lo chỗ đặt máy, người vận hành; vượt khả năng thì báo Bộ.
[LỜI DẶN NGƯỜI SOẠN]
- Việc của tỉnh không có hạn, đừng tự thêm.
- Một trang, xong đưa anh xem.'''),
('Thông báo', 'Kết luận của Phó Thủ tướng Trần Văn Bình tại cuộc họp về nhà ở xã hội', '''Chép từ sổ, thứ tự lộn xộn, em xếp lại nhận xét trước, giao việc sau.
- BXD + BTC: rà định mức, trình TTg trong quý II/2024. Cuộc họp chưa chốt con số, không viết thành đã quyết.
- UBND các tỉnh có hai việc: báo cáo quỹ đất; công khai danh mục dự án, vướng gì báo BXD.
- Khen các bộ làm nhanh, tuy nhiên giải ngân còn chậm.
- Họp chiều 12/3/2024, trụ sở CP, PTTg Trần Văn Bình chủ trì. Có lãnh đạo BXD, BTC, đại diện UBND TP Hà Nội. BXD báo cáo.
Chữ tắt viết ra hết.''',
'''[GỬI] không
[NƠI NHẬN] không
[NGƯỜI KÝ] không
[NGƯỜI CHO Ý KIẾN] PTTg Trần Văn Bình
[CUỘC HỌP] Ngày: chiều 12/3/2024 | Nơi: trụ sở CP | Dự: lãnh đạo BXD, BTC; đại diện UBND TP Hà Nội | Báo cáo: BXD
[BỐI CẢNH] không
[NHẬN XÉT]
- Khen các bộ làm nhanh, tuy nhiên giải ngân còn chậm.
[VIỆC GIAO]
1. BXD, BTC: rà định mức, trình TTg trong quý II/2024.
2. UBND các tỉnh:
a) báo cáo quỹ đất;
b) công khai danh mục dự án, vướng gì báo BXD.
[LỜI DẶN NGƯỜI SOẠN]
- Xếp nhận xét trước, giao việc sau.
- Cuộc họp chưa chốt con số, không viết thành đã quyết.
- Chữ tắt viết ra hết.''')]


def _trai_bang(y):
    """Bảng "Chủ trì | Cùng làm | Việc" → mỗi hàng một dòng "A chủ trì, cùng B: việc": đọc bảng là việc của phần mềm, mô hình hay bỏ mất cột."""
    import doc_de as D
    L, ra, i = y.split('\n'), [], 0
    while i < len(L):
        j = i
        while j < len(L) and L[j].count('|') >= 1: j += 1
        P = D.cat('\n'.join(L[i:j])) if j - i >= 2 else []
        if P and all(p.get('bang') for p in P): ra += ['- ' + p['t'] for p in P]; i = j
        else: ra += L[i:max(j, i + 1)]; i = max(j, i + 1)
    return '\n'.join(ra)


# ---------- chuẩn lại hình thức của đề trước khi đọc: tin nhắn, thư trả lời xen, giấy nhớ, phiếu xử lý, bảng có cột dặn, danh mục tự kiểm, lời đọc không dấu chấm
_GIO = re.compile(r'^\s*[\[(]?\s*(?:\d{1,2}/\d{1,2}(?:/\d{2,4})?,?\s+)?\d{1,2}\s*[:hg]\s*\d{2}(?:[:]\d{2})?\s*[\])]?\s*[-–,]?\s*(?:([^\W\d_][^:\n\[\]]{0,30}?)\s*:\s+)?(?=\S)')
_VAI = re.compile(r'^\s*(?:Lãnh\s+đạo\s+(?:Văn\s+phòng|Vụ|Cục|Sở|phòng|đơn\s+vị)|(?:Đ/c\s+)?(?:Phó\s+)?(?:Vụ\s+trưởng|Trưởng\s+phòng|Cục\s+trưởng|Chánh\s+Văn\s+phòng|Giám\s+đốc)|(?:Phó\s+)?(?:TP|VT|CVP|GĐ)|Chuyên\s+viên|Văn\s+thư(?:\s+(?:Vụ|Cục|Sở))?|Thư\s+ký|Người\s+(?:giao|soạn|ghi))(?:\s*\([^)\n]{0,30}\))?\s*:\s+(?=\S)')
_NHAN_GIAY = re.compile(r'^\s*[\[(][^\])\n]{0,50}(?<![\wÀ-ỹ])(?:giấy|tờ|tập|kẹp|ghim|dán|lề|bìa|góc|trang\s+\d|mặt\s+(?:trước|sau)|note|ghi\s+âm|phút\s+\d+)(?![\wÀ-ỹ])[^\])\n]{0,50}[\])]\s*(?=\S)', re.I)
_COT_DAN = re.compile(r'^\W*(?:Lời\s+)?[Dd]ặn(?:\s+(?:riêng|thêm|dò|người\s+soạn))?\W*$')
def chuan_de(y):
    """→ (đề cho mô hình đọc, đề cho phần mềm đối chiếu, [lời dặn đã rõ]). Không thêm chữ nào; chỉ bỏ giờ, tên người nhắn, câu hỏi của người soạn, tách cột "Dặn"."""
    L = (y or '').split('\n'); dan = []; mh = None
    # bảng có cột "Dặn"
    i = 0; ra = []
    while i < len(L):
        o = [c.strip() for c in L[i].split('|')]
        if len(o) >= 3 and i + 1 < len(L) and L[i + 1].count('|') >= 1 and (k := next((k for k, c in enumerate(o) if _COT_DAN.match(c)), None)) is not None:
            j = i; con = []
            while j < len(L) and L[j].count('|') >= 1:
                q = [c.strip() for c in L[j].split('|')]; q += [''] * (len(o) - len(q))
                if j > i and q[k] and re.search(r'\w', q[k]): con.append(q[k])
                ra.append(' | '.join('' if j > i and re.fullmatch(r'\(\s*(?:không|chưa)[^)]*\)', c) else c for n, c in enumerate(q) if n != k)); j += 1
            if con: ra += ['', 'Dặn riêng người soạn: ' + '. '.join(c.rstrip(' .') for c in con) + '.']; dan += con
            mh = ra; i = j; continue
        ra.append(L[i]); i += 1
    L = ra; mh = '\n'.join(L) if mh is not None else y
    # danh mục tự kiểm: "[ ] Khoản 1: đã viết Bộ X làm việc với tỉnh Y chưa?"
    if sum(bool(re.match(r'\s*[-*]?\s*\[\s*[xX]?\s*\]\s.*\?', z)) for z in L) >= 3:
        ra = []
        for z in L:
            g = re.match(r'\s*[-*]?\s*\[\s*[xX]?\s*\]\s*(.*)$', z)
            if not g: ra.append(z); continue
            con = []
            for c in re.split(r'(?<=[.?!])\s+', g[1]):
                n = re.match(r'((?:Khoản|Mục|Ý|Đoạn)\s+\d+\s*:\s*)?(.*?)(?:\s*,?\s*(?:chưa|phải\s+không|không|chứ))?(\s*\([^)]*\))?\s*\?$', c, re.I)
                if not n: con.append(c); continue
                t = n[2]
                if h_ := re.match(r'Có\s+(?:đủ\s+)?(?:mấy\s+)?chữ\s+["“]?([^"”]{2,40}?)["”]?$', t): dan.append('Phải có chữ "' + h_[1] + '"' + (' (' + _gon(n[1]).rstrip(' :').lower() + ')' if n[1] else '') + '.'); continue
                if re.match(r'(?:em|bạn)\s+có\s|.*(?<![\wÀ-ỹ])(?:em|bạn)\s+có\s+(?:lỡ|viết|ghi|điền|quên)', t, re.I) or re.match(r'Có\s+(?:đoạn|câu|chỗ)\s+nào', t, re.I): con.append(c); continue
                t = re.sub(r'^(?:Câu\s+đầu\s+|Phần\s+đầu\s+)?(?:đã|có)\s+(?:viết|nói|ghi|nêu|nhắc|kể|gói)(?:\s+(?:rõ|đủ))?(?:\s+(?:là|rằng|đây\s+là))?\s+', '', t, flags=re.I); t = re.sub(r'^(?:đã|có)\s+(?=(?:giao|yêu\s+cầu|đề\s+nghị|ý|chữ|đủ)(?![\wÀ-ỹ]))', '', t, flags=re.I)
                t = re.sub(r'\s+(?:đã\s+)?(?:kể\s+|ghi\s+)?đủ\s+chưa\s*:', ':', t); t = re.sub(r'\s+(?:có\s+)?đúng\s+là\s+', ' là ', t); t = re.sub(r',?\s*(?:vẫn\s+)?(?:đang\s+)?để\s+trống$', ', để trống', t); t = re.sub(r'\s+chưa$', '', t)
                con.append((n[1] or '') + t[:1].upper() + t[1:] + (n[3] or '') + '.')
            ra.append('- ' + ' '.join(con))
        L = ra; mh = '\n'.join(L)
    pm = []; gio = sum(bool(_GIO.match(z)) for z in L) >= 4; trich = sum(z.lstrip().startswith('>') and z.rstrip().endswith('?') for z in L) >= 2 and sum(bool(z.strip()) and not z.lstrip().startswith('>') for z in L) >= 2; vai = sum(bool(_VAI.match(z)) for z in L) >= 3
    ngoac = sum(bool(_NHAN_GIAY.match(z)) for z in L) >= 2; hoi = ''
    for z in L:
        if re.match(r'\s*\[\s*(?:dặn|lưu\s+ý|note|chú\s+ý)\s*\]\s*\S', z, re.I): dan.append(_gon(re.sub(r'^\s*\[[^\]]*\]\s*', '', z))); continue      # sơ đồ: "[dặn] tên để trống"
        if gio and (g := _GIO.match(z)):
            nguoi = (g[1] or '').strip(); t = z[g.end():]
            if re.fullmatch(r'(?:Em|Mình|Tôi|Chuyên\s+viên|Người\s+soạn|CV)', nguoi, re.I): hoi = t; continue      # câu của người soạn hỏi lại
            if hoi and len(t.split()) <= 2: dan.append(_gon(hoi).rstrip(' ?.') + '? ' + _gon(t)); hoi = ''; continue      # "Có hạn không?", "Không"
            hoi = ''; pm.append(t); continue
        if trich and z.lstrip().startswith('>'): hoi = z.lstrip(' >'); continue
        if trich and hoi and re.match(r'\W*(?:Không|Có|Chưa|Ừ)(?:\s+\S+){0,3}\s*[.!]?\s*$', z.strip()): dan.append(_gon(hoi).rstrip(' ?.') + '? ' + _gon(z)); hoi = ''; continue
        if z.strip(): hoi = ''
        if vai: z = _VAI.sub('', z)
        if ngoac: z = _NHAN_GIAY.sub('', z)
        pm.append(z)
    return mh, '\n'.join(pm), dan


CHAM = """Đoạn dưới đây là lời người giao việc đọc cho máy ghi hoặc gõ vội. Chép lại y nguyên từng chữ, đúng thứ tự, không bỏ chữ nào, không thêm chữ nào, không đổi chữ nào. Chỉ làm ba việc: thêm dấu tiếng Việt nếu chữ gõ không dấu; thêm dấu chấm, dấu phẩy, dấu hai chấm, xuống dòng ở chỗ hết ý; viết hoa đầu câu và tên riêng.

Ví dụ:
Đoạn: thông báo kết luận họp về kho giống nhé chủ trì là anh bình phó giám đốc một là sở nông nghiệp kiểm kê kho xong báo cáo trước 15/9 hai là sở tài chính cấp vốn chưa có số thì để trống
Chép lại:
Thông báo kết luận họp về kho giống nhé. Chủ trì là anh Bình, Phó Giám đốc.
Một là: Sở Nông nghiệp kiểm kê kho, xong báo cáo trước 15/9.
Hai là: Sở Tài chính cấp vốn, chưa có số thì để trống.

Đoạn: Cv gui So Y te, y kien la So Y te ra lai thuoc, ko co han
Chép lại:
Cv gửi Sở Y tế, ý kiến là: Sở Y tế rà lại thuốc, ko có hạn."""
def hoi_cham(t): return [{'role': 'system', 'content': 'Bạn là chuyên viên văn thư, chép lại đúng từng chữ.'}, {'role': 'user', 'content': f'{CHAM}\n\nĐoạn: {t}\nChép lại:'}]
def _khop_chu(goc, m):
    """Bản mô hình chép lại, đã trả các chữ nó đổi về đúng chữ của đề; None nếu đổi nhiều. Viết đủ một chữ tắt (GTVT, ko) thì chấp nhận."""
    import difflib
    A = list(re.finditer(r'[\wÀ-ỹ]+', goc)); B = list(re.finditer(r'[\wÀ-ỹ]+', m)); a, b = [kd(z[0]) for z in A], [kd(z[0]) for z in B]
    if not a or not b: return None
    ra, vt, doi = [], 0, 0
    for k, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        dau = B[j1].start() if j1 < len(B) else len(m); cuoi = B[j2 - 1].end() if j2 > j1 else dau; ra.append(m[vt:dau])
        if k == 'equal': ra.append(m[dau:cuoi])
        else:
            x, z = goc[A[i1].start():A[i2 - 1].end()] if i2 > i1 else '', m[dau:cuoi]
            du = x and z and (kd(_mo(x)) == kd(z) or kd(chu_tat.THUONG.get(x.lower(), '')) == kd(z) or re.fullmatch(r'[A-ZĐ]{2,8}', x) and ''.join(w[0] for w in kd(z).split()).upper() == kd(x).upper())
            if du: ra.append(z)
            else: ra.append(x + (' ' if not z and x else '')); doi += max(i2 - i1, j2 - j1)
        vt = cuoi
    ra.append(m[vt:]); return None if doi > max(2, .08 * len(a)) else re.sub(r'(?m)[ \t]{2,}', ' ', ''.join(ra)).strip()
_SAI_DAU = [(re.compile(r'(?<![\wÀ-ỹ])dưới(?=\s+[A-ZĐ]{2,}[-/])'), 'đuôi'), (re.compile(r'(?<![\wÀ-ỹ])đề(?=\s+(?:trong|trống|"?\.{2,}|"?…))'), 'để'), (re.compile(r'(?<![\wÀ-ỹ])(để|đề)\s+trong(?=\W|$)'), 'để trống'), (re.compile(r'(?<![\wÀ-ỹ])cung(?=\s+để)'), 'cũng'), (re.compile(r'(?<![\wÀ-ỹ])điều\s+chỉnh\s+đầu(?=\W|$)'), 'điều chỉnh đâu')]


def cham_cau(sinh, y):
    """Lời đọc không dấu chấm, hoặc gõ không dấu: nhờ mô hình chấm câu, thêm dấu; phần mềm so từng chữ, lệch một chữ thì giữ đoạn cũ."""
    kdau = _khong_dau(y); ra = []; doi = 0
    if not kdau and not any(len(c.split()) > 45 and not re.search(r'[,;:]', c) for z in y.split('\n') for c in re.split(r'(?<=[.;!?])\s+', z)): return y
    for z in y.split('\n'):
        if len(z.split()) < (3 if kdau else 30) or not kdau and re.search(r'[,;:.]\s', z) and not any(len(c.split()) > 45 and not re.search(r'[,;:]', c) for c in re.split(r'(?<=[.;!?])\s+', z)): ra.append(z); continue
        m = _khop_chu(z, str(sinh(hoi_cham(_gon(z)), 60 + int(3.2 * len(z.split()))) or '').strip())
        if m is None and kdau: return y                                              # một đoạn không khớp thì giữ cả đề cũ, khỏi nửa có dấu nửa không
        if m is not None and kdau:
            for rx, w in _SAI_DAU: m = rx.sub(w, m)
        ra.append(m if m is not None else z); doi += m is not None
    y2 = '\n'.join(ra)
    return re.sub(r'(?<![\w/])(\d+)\s*[-–,]?\s*(?:gạch\s+ngang|gạch\s+nối|gạch)\s+([A-Za-zĐđ]{2,6})\s*(?:xuyệt|xuyệc|xẹt|xẹc|sẹc|gạch\s+chéo)\s+([A-Za-zĐđ]{2,6})(?![\wÀ-ỹ])', lambda g: g[1] + '-' + g[2].upper() + '/' + g[3].upper(), y2) if doi or 'gạch' in y2 else y2


def hoi_sap(y, loai, trich_yeu, cq=''):
    vd = '\n\n'.join(f'### Ví dụ {i}\nLoại văn bản: {l}\nTrích yếu: {t}\nLời giao việc:\n"""\n{d}\n"""\n\nBản ghi:\n{r}' for i, (l, t, d, r) in enumerate(VI_DU, 1))
    return [{'role': 'system', 'content': HE}, {'role': 'user', 'content': f'{LUAT}\n\n{vd}\n\n### Bài cần làm\nLoại văn bản: {loai}{" của " + cq if cq else ""}\nTrích yếu: {_gon(trich_yeu)}\nLời giao việc:\n"""\n{_trai_bang(y).strip()}\n"""\n\nBản ghi (đủ các mục theo đúng thứ tự như ví dụ, không viết gì ngoài bản ghi):'}]


def _hop(L):
    """Các dòng của mục CUỘC HỌP → {'NGAY', 'NOI', 'DU', 'BAO'}. Dòng lạ đứng sau "Dự:" là người dự."""
    h, nay = {}, ''; KH = (('NGAY', r'Ngày|Thời\s+gian'), ('NOI', r'Nơi|Địa\s+điểm'), ('DU', r'(?:Thành\s+phần\s+)?Dự(?:\s+họp)?|Thành\s+phần'), ('BAO', r'(?:Bên\s+|Cơ\s+quan\s+)?[Bb]áo\s+cáo'), ('', r'Hình\s+thức|Chủ\s+trì|[Cc]hủ\s+đề|Nội\s+dung|Bàn(?:\s+về)?|Tên'))
    for x in (z for d in L for z in re.split(r'\s+\|\s+', d)):
        x = _gon(x).strip(' ;'); m = next(((a, g) for a, b in KH if (g := re.match(r'(?:' + b + r')\s*:\s*(.*)$', x))), None)
        if m: nay, v = m[0], m[1][1]
        else: nay, v = 'DU', re.sub(r'^([^:]{2,60}?)\s*:\s*(?=\S)', lambda g: (g[1] if re.match(r'(?:Bộ|BT|TT|PTTg|BTCN|PCN|CT|Các\s+P|Phó)', g[1]) else g[1][:1].lower() + g[1][1:]) + ' ', re.sub(r'^Đại\s+diện\s+đầu\s+cầu[^:]{0,40}:\s*', '', x))
        if nay == 'NOI': v = re.sub(r'^(?:tại\s+|ở\s+)?bên\s+(?=\S)', '', v)
        if nay == 'NOI' and re.match(r'họp(?![\wÀ-ỹ])', v, re.I): v = ''
        if nay == 'DU': v = re.sub(r'(?:^|(?<=;))\s*[Cc]hủ\s+đề\s[^;]*;?\s*', '', v)
        if nay and v and not re.search(r'^\W*(?:không|chưa)(?:\s+(?:có|rõ|nêu|nói))?\W*$|không\s+nêu|chưa\s+rõ', v, re.I): h[nay] = h[nay] + '; ' + v.strip(' .;') if h.get(nay) else v.strip(' .;')
    return h


def _ba_cap(V):
    """Ba cấp (1. / a) / -) → hai cấp mà khuôn sau dùng. Dòng 1 chỉ là tên nhóm: bỏ, đưa a) lên; dòng 1 là nơi làm việc: ghép vào từng điểm a)."""
    if not any(c == 3 for c, _ in V): return V
    ra = []; i = 0
    while i < len(V):
        j = i + 1
        while j < len(V) and V[j][0] != 0: j += 1
        G = V[i:j]; dau = re.sub(r'^(?:Gửi|Giao|Đối\s+với|Với)\s+(?=(?:các\s+)?(?:Bộ|B[A-ZĐ]|UBND|Ủy|Sở|Chủ))', '', G[0][1].rstrip(' :')); i = j; la_noi = lambda x: bool(re.match(r'(?:Gửi|Giao|Đối\s+với|Với)?\s*(?:các\s+)?(?:Bộ|B[A-ZĐ]{2,}|UBND|Ủy\s+ban|Sở|Chủ\s+tịch)(?![a-zà-ỹ])[^.;]{2,120}:\s*$', x)) and not re.search(r'(?<![\wÀ-ỹ])(?:chủ\s+trì|phối\s+hợp|phải|chỉ\s+đạo)(?![\wÀ-ỹ])', x)
        if G[0][0] == 0 and any(c == 3 for c, _ in G) and G[0][1].rstrip().endswith(':') and len(dau.split()) <= (24 if la_noi(G[0][1]) else 12) and not re.search(r'\d', dau):
            noi = re.match(r'(?:(?:Các|Hai|Ba|Những)\s+)?(?:[Bb]ộ|B[A-ZĐ]{2,}|[Ss]ở|UBND|Ủy\s+ban|Cục|Tổng\s+cục|Chủ\s+tịch|[Tt]ỉnh|[Tt]hành\s+phố|[Đđ]ịa\s+phương|[Cc]ơ\s+quan|[Đđ]ơn\s+vị|[Cc]hủ\s+đầu\s+tư|VPCP|Văn\s+phòng|NHNN|Ngân\s+hàng|[Tt]ập\s+đoàn|[Tt]ổng\s+công\s+ty|[Cc]ông\s+ty)(?![a-zà-ỹ])', dau) and not re.fullmatch(r'[Cc]ác\s+(?:cơ\s+quan|đơn\s+vị|nơi)(?:\s+(?:trên|này|sau))?', dau)
            ra += [(0 if c == 1 else 1, (re.sub(r'^(?:Gửi|Giao)\s+', '', x) if la_noi(x) else dau + (' – ' if x.rstrip().endswith(':') else ': ') + x[:1].lower() + x[1:]) if noi and c == 1 else x) for c, x in G[1:]]
        else: ra += [(min(c, 1) if c == 3 else c, x) for c, x in G]
    return ra


def doc_sap(ra):
    """Chữ mô hình trả về → {'GUI': [...], …, 'B': [dòng], 'X': [dòng], 'V': [(cấp, dòng)], 'D': [dòng]} hoặc None."""
    ten = {kd(t): k for k, t in MUC}; K = {k: [] for k, _ in MUC}; nay = None; nen_ = 0; chu_ = la_ma = False
    for d in re.sub(r'(?<![\w*])\*{1,2}([^*\n]{1,80})\*{1,2}(?![\w*])', r'\1', str(ra or '')).split('\n'):
        m = re.match(r'\s*\W{0,3}\[\s*([^\]]{2,30})\]\W{0,3}\s*:?\s*(.*)$', d)
        if m and kd(_gon(m[1])) in ten:
            nay = ten[kd(_gon(m[1]))]; d = m[2]
        if nay is None or not d.strip() or re.fullmatch(r'\W*(?:không|không có|chưa rõ|khong)\W*', d.strip(), re.I): continue
        if nay == 'V':
            g = re.match(r'\s*(?:(\d{1,2})[.)]\s+|((?:[a-zđ]|(?-i:[A-HĐ](?=\.\s)))(?:\)|(?<=[A-HĐa-hđ])\.))\s+|(\((?:i{1,3}|iv|v|vi{0,3}|\d)\))\s+|([-–+•*])\s+)?(.*)$', d); cap = 0 if g[1] else 1 if g[2] or g[3] or g[4] and K['V'] and (re.match(r'\s{2,}', d) or K['V'][-1][1].rstrip().endswith(':')) else (K['V'][-1][0] if K['V'] and K['V'][-1][0] == 1 and g[4] else 0)
            if g[3] and (not K['V'] or la_ma and not re.match(r'\s{2,}', d)): cap = nen_ = 0; chu_ = False; la_ma = True      # "(i) Bộ Y tế: / - …": số la mã là số mục
            elif g[3] or re.match(r'\s*(?:i{1,3}|iv|v|vi{0,3})\)\s', d) and (g := re.match(r'\s*()()(\w+\))\s+()(.*)$', d)): cap = min(2, nen_ + 1)
            elif g[4] and K['V'] and (K['V'][-1][0] == 3 or chu_ and K['V'][-1][0] == 1 and K['V'][-1][1].rstrip().endswith(':')): cap = 3      # "3. … / a) 01 giải nhất: / - [họ tên]": gạch đầu dòng nằm dưới điểm a)
            else: nen_ = cap; chu_ = bool(g[2])
            K['V'].append((cap, _gon(g[5])))
        else: K[nay].append(_gon(re.sub(r'^\s*(?:[-–+•*]|\d{1,2}[.)])\s+', '', d)))
    V_ = []; mat_dau = False
    for c, x in K['V']:                                                              # đề mục chỉ là "Mục 2:": bỏ, đưa việc bên dưới lên
        if c == 0: mat_dau = bool(re.fullmatch(r'\W*(?:Mục|Khoản|Phần|Ý|Điểm)\s+\d{1,2}\s*[:.]?', x))
        if not (c == 0 and mat_dau): V_.append((c - 1 if mat_dau and c in (1, 2) else 1 if mat_dau and c == 3 else c, x))
    K['V'] = _ba_cap(V_)
    if not K['V'] and not K['X']: return None
    for k in ('GUI', 'NHAN'): K[k] = [x for d in K[k] for x in map(lambda z: re.sub(r'^(?:Đồng\s+)?(?:[Kk]ính\s+)?[Gg]ửi\s*:?\s+', '', z.strip(' .')), re.split(r'\s*;\s*|(?<=[a-zà-ỹđ])\.\s+(?=[' + HOA + r'])', d)) if x]
    for k in ('KY', 'YKIEN'): K[k] = K[k][0].strip(' .') if K[k] else ''
    K['HOP'] = _hop(K['HOP'])
    if K['HOP'].get('DU'): K['HOP']['DU'] = re.sub(r'(?:^|\s*;)\s*(?:không|chưa)(?:\s+(?:có|rõ|nêu|nói))?(?:\s*\([^)]*\))?\s*(?=;|$)', '', K['HOP']['DU']).strip(' ;')      # "…; không (vì không có mục …)": mô hình tự giải thích
    return K


_SH = re.compile(r'(?<![\w/])\d+[a-z]?/(?:\d{4}/)?[A-ZĐ][\w&Đ-]*|(?<![\w/])\d+-[A-ZĐ]+/[A-ZĐ]+')
def so(t):
    """Số liệu, ngày, số hiệu trong một câu, đã bỏ số 0 đứng đầu."""
    t = str(t); ra = {kd(x) for x in _SH.findall(t)}; t = _SH.sub(' ', t); t = re.sub(r'(?<=\d)[.](?=\d{3}(?!\d))', '', t)
    for x in re.findall(r'\d+(?:[.,]\d+)?', t): ra.add(x.lstrip('0').replace('.', ',') or '0')
    return ra
def tieng(t): return {kd(x) for x in do_phu._tieng(CY.mo_viet_tat(_gon(t))) if not x.isdigit() and len(x) > 1}


# ---------- đối chiếu bản sắp với đề
_mo = lambda s: CY.mo_viet_tat(_gon(s))
_BO = re.compile(r'(?<![\wÀ-ỹ])Bộ\s+(' + CY._TB + r')(?![\wÀ-ỹ])')
_TAT = re.compile(r'(?<![\wÀ-ỹ&/-])[A-ZĐ]{2,}(?:&[A-ZĐ]{2,})?(?![\wÀ-ỹ&/-])')
_VB_TAT = {'CV': 'công văn', 'VB': 'văn bản', 'TB': 'thông báo', 'KL': 'kết luận', 'NQ': 'nghị quyết', 'DA': 'dự án', 'ĐA': 'đề án', 'BC': 'báo cáo', 'KH': 'kế hoạch', 'CĐ': 'công điện', 'QĐ': 'quyết định', 'CT': 'chỉ thị', 'BT': 'bộ trưởng', 'HN': 'hà nội'}
def cac_bo(s): return {kd(m) for m in _BO.findall(_mo(s))}
def _ve(t):
    """Một mẩu của đề → các vế đủ dài để đối chiếu (câu dài thì chẻ theo dấu phẩy, chấm phẩy)."""
    if len(t.split()) <= 28: return [t]
    ra, nay = [], ''
    for x in re.split(r'(?<=[;,:])\s+', t):
        nay = (nay + ' ' + x).strip()
        if len(nay.split()) >= 9: ra.append(nay); nay = ''
    if nay: ra = ra[:-1] + [ra[-1] + ' ' + nay] if ra and len(nay.split()) < 6 else ra + [nay]
    return ra
_HANH_VI = [re.compile(r'(?<![\wÀ-ỹ])(?:' + x + r')(?![\wÀ-ỹ])', re.I) for x in (r'chia\s+buồn', r'khen|biểu\s+dương|hoan\s+nghênh|ghi\s+nhận|đánh\s+giá\s+cao', r'phê\s+bình|nhắc\s+nhở|rút\s+kinh\s+nghiệm|kiểm\s+điểm', r'đồng\s+ý|chấp\s+thuận|nhất\s+trí|thống\s+nhất')]
def _nhom(V):
    N = []
    for c, x in V: N = N[:-1] + [N[-1] + [x]] if c and N else N + [[x]]
    return N
def _phu(w, D): return max((len(w & x) for x in D), default=0) / max(1, len(w))


def doi_chieu(K, y, trich_yeu=''):
    """→ {'them_so': [(mục, dòng, số lạ)], 'them_chu': [(mục, dòng, tỉ lệ lạ)], 'them_bo': [(mục, dòng, bộ lạ)], 'thieu': [phần của đề chưa thấy ở dòng nào], 'thieu_so': [...]}"""
    import doc_de as D
    goc = y + ' ' + trich_yeu; ra = {'them_so': [], 'them_chu': [], 'them_bo': [], 'thieu': [], 'thieu_so': []}
    W = tieng(goc) | {kd(x) for x in re.findall(r'[\wÀ-ỹ]+', goc)}; S, B = so(goc), cac_bo(goc) | {kd(m) for m in re.findall(CY._TB, _mo(goc))}
    chu_so = {'hai': '2', 'ba': '3', 'bốn': '4', 'năm': '5', 'sáu': '6', 'bảy': '7', 'tám': '8', 'chín': '9', 'mười': '10', 'một': '1', 'rưỡi': '30'}; S |= {v for k, v in chu_so.items() if re.search(r'(?<![\wÀ-ỹ])' + k + r'(?![\wÀ-ỹ])', goc, re.I)}
    dong = [('B', x) for x in K['B']] + [('X', x) for x in K['X']] + [('V', x) for _, x in K['V']]
    for m, x in dong:
        la = {s for s in so(x) - S if not (s.isdigit() and any(s in z for z in S))}
        if la: ra['them_so'].append((m, x, sorted(la)))
        w = tieng(x); l = {z for z in w if z not in W}
        if len(w) >= 4 and len(l) > .34 * len(w): ra['them_chu'].append((m, x, round(len(l) / len(w), 2)))
        if b := cac_bo(x) - B: ra['them_bo'].append((m, x, sorted(b)))
    dau = ' '.join([*K['GUI'], *K['NHAN'], K['KY'], K['YKIEN'], *K['HOP'].values(), trich_yeu]); V = [x for _, x in K['V']]
    khoi = [x for _, x in dong] + [dau, *K['HOP'].values(), *K['D']] + [V[i] + ' ' + V[i + 1] for i in range(len(V) - 1)] + [K['B'][i] + ' ' + K['B'][i + 1] for i in range(len(K['B']) - 1)] + [' '.join(n) for n in _nhom(K['V']) if len(n) > 2] + [' '.join(K['D'])]      # gộp hai dòng liền nhau: đề mục và việc dưới đề mục
    KW = [tieng(x) | {kd(z) for z in re.findall(r'[\wÀ-ỹ]+', x)} for x in khoi]; S2 = so(' '.join(khoi)) | so(trich_yeu)
    CA = set().union(*KW) if KW else set(); VE = [(p, _ve(p['t'])) for p in D.cat(y)]; dem = {}
    for _, vv in VE:
        for v in vv:
            for z in tieng(v): dem[z] = dem.get(z, 0) + 1
    def sot(v):                                                                      # phần lớn chữ chưa thấy ở dòng nào, hoặc chữ chỉ có riêng ở vế này ("chia buồn") mất gần hết
        w = tieng(v); rieng = {z for z in w if dem[z] == 1}; return len(w) >= 4 and (_phu(w, KW) < .55 or len(rieng) >= 3 and len(rieng - CA) >= .6 * len(rieng))
    doi_ = lambda s: (w := [z.lower() for z in re.findall(r'[\wÀ-ỹ]+', _mo(s))]) and list(zip(w, w[1:])); T2 = set(doi_(' | '.join([*khoi, trich_yeu]))); kd_ = _khong_dau(y)
    def sot2(v):                                                                     # chữ rời thì trùng nhiều nơi nhưng hầu như không cặp chữ liền nhau nào có trong bản sắp: "quán triệt tới từng đơn vị, từng cán bộ"
        if re.match(r'\W*(?:Điều|Ý|Phần|Mục|Câu|Đoạn|Vế|Việc|Chỗ)\s+(?:sau|này|ấy|đó|dưới|trên|đầu|cuối|thứ\s+\S+|một|hai|ba|bốn|năm|\d+)(?![\wÀ-ỹ])[^:]{0,40}(?:là|:)', v, re.I): return False      # "Điều sau mới là giao việc: …": lời dẫn của người giao
        q = doi_(v) or []; return not kd_ and len(q) >= 6 and sum(z in T2 for z in q) <= .15 * len(q) and not la_dan(v) and not D._GIAO_SOAN.search(v)
    for p, vv in VE:
        L = [v for v in vv if sot(v) or sot2(v)]; gop = []
        for v in L: gop = gop[:-1] + [gop[-1] + ' ' + v] if gop and gop[-1] + ' ' + v in _gon(p['t']) else gop + [v]
        if gop and len(vv) > 1 and len(p['t'].split()) <= 45 and sum(len(g.split()) for g in gop) >= .4 * len(p['t'].split()): gop = [_gon(p['t'])]      # mất gần nửa câu thì hỏi cả câu, khỏi thành mảnh cụt
        ra['thieu'] += gop
        for h in _HANH_VI:                                                           # lời chia buồn, khen, phê bình, đồng ý: có trong đề mà không dòng nào có thì là sót, dù các chữ khác đều đã thấy
            if h.search(p['t']) and not any(h.search(x) for _, x in dong) and not any(h.search(x) for x in ra['thieu'] if not la_dan(x) and not D._GIAO_SOAN.search(x)): ra['thieu'].append(next(v for v in re.split(r'\s*[,;]\s+(?!(?:với|tới|đến|cùng)\s)', _gon(p['t'])) if h.search(v)) if len(p['t'].split()) > 40 else _gon(p['t']))
        if not gop and (mat := {s for s in so(re.sub(r'^\W*(?:\(?\d{1,2}[.)/]|\[\d+h\d+\])\s*', '', p['t'])) - S2 if len(s) > 1 or '/' in s}) and not (D._CAU_DAN.search(p['t']) or D._GIAO_SOAN.search(p['t'])): ra['thieu_so'].append((p['t'], sorted(mat)))
    return ra


def hoi_thieu(L, loai):
    return [{'role': 'system', 'content': HE}, {'role': 'user', 'content': f"""Các câu dưới đây nằm trong lời giao việc soạn một {loai.lower()} nhưng chưa được đưa vào bản ghi. Mỗi câu thuộc loại nào?
B = tình hình, sự việc, lời chia buồn, nhận xét, việc đã làm: người NHẬN văn bản cần đọc.
V = việc lãnh đạo giao, điều lãnh đạo đồng ý, kết luận: người NHẬN văn bản cần đọc.
H = chuyện diễn ra trong cuộc họp: ai chủ trì, ai có mặt, ai nói trước, họp bàn mấy việc.
D = lời nói với người soạn hoặc nói về chính bản đang soạn: cách viết, độ dài, thứ tự mục, ai ký, ai xem, gửi đâu, lời chào.

Ví dụ:
1. Sản phẩm: thông báo kết luận họp về đê điều = D
2. Em xếp lại cho đúng: 1 khen, 2 giao việc, 3 hạn = D
3. Tỉnh X đã bỏ ngân sách sửa 12 km đê = B
4. Chủ tịch nói trước, các sở góp ý, cuối cùng chốt ba điều = H
5. Sở Y kiểm tra lại kho giống = V
6. Tiếp theo là lời chia buồn với gia đình người bị nạn = B
7. Ý thứ hai dài, em viết kỹ = D
8. Chê là khảo sát làm ẩu, số liệu sai = B

Các câu cần xếp loại:
""" + '\n'.join(f'{i}. {x}' for i, x in enumerate(L, 1)) + f'\n\nTrả lời đúng {len(L)} dòng, mỗi dòng dạng "số=chữ cái".'}]


# ---------- gọt lời dặn còn lẫn trong nội dung
# Dấu hiệu để HỎI, không phải để cắt: câu có một trong các chữ này thì đưa mô hình đọc lại.
_NGHI = re.compile(r'(?<![\wÀ-ỹ])(?:em|anh|chị|tôi|mình|nhé|nha|ạ|đừng|nhớ|kẻo|chữ|câu|vế|đoạn|cụm|chừa|trống|điền|viết|ghi(?!\s+(?:nhận|công|danh|hình|âm|nợ))|nêu|tóm|viện\s+dẫn|in\s+đậm|ngoặc|gõ|mục\s+\d|mở\s+(?:đầu|bằng)|kết\s+bằng|tiếp\s+(?:đến|theo)|rồi\s+(?:là|đến|chuyển)|cần\s+nói|phải\s+nói|nói\s+rõ|chiều\s+thứ|bản\s+gốc|(?:chỗ|vế|đoạn|phần)\s+này|giữ\s+mức|làm\s+nhẹ|không\s+(?:đoán|phải|có\s+hạn|ấn\s+định))(?![\wÀ-ỹ])', re.I)
_VE_BAN = re.compile(r'(?<![\wÀ-ỹ])(?:câu\s+(?:mở|kết)|để\s+dấu|kết\s+bằng|sửa\s+đủ|bản\s+(?:chụp|gốc|chị\s+cầm|anh\s+cầm)\s+(?:bị\s+)?mất|mất\s+(?:mấy\s+|một\s+)?(?:chữ|dòng|đoạn)|mở\s+đầu\s+bằng\s+chữ|cộng\s+không\s+khớp|(?:viết|nói)\s+(?:thẳng|nhẹ|mềm|chắc)|(?:đừng|không)\s+(?:nặng|gay\s+gắt)\s*(?:lời)?|câu\s+chữ|(?:một|hai|\d)\s+đoạn(?:\s+ngắn)?|người\s+đọc|(?:một|hai|nửa|\d)\s+(?:trang|tờ)(?:\s+(?:rưỡi|thôi|là))?|đánh\s+số|gạch\s+đầu\s+dòng|xuống\s+dòng|mở\s+ngoặc|trong\s+ngoặc|in\s+đậm|viết\s+hoa|chữ\s+tắt|viết\s+tắt|chừa\s+(?:chỗ\s+)?trống|để\s+trống|câu\s+(?:đầu|cuối|này|dẫn)|đoạn\s+(?:đầu|cuối|này|mở|dẫn)|cả\s+bản|viết\s+(?:là|thành|rõ|gọn|ngắn|dài|đủ|chặt|sao|cho)|ghi\s+(?:là|rõ|đủ|ngắn|gọn|y|nguyên|thêm)|(?:phải\s+)?dùng\s+chữ(?!\s+ký)|đừng\s+(?:viết|ghi|thêm|nêu|kể|bê|đặt|dùng|tự|vẽ|để|gắn|đoán)|không\s+(?:viết|ghi)\s+thành|trình\s+ký|(?:không|đừng)\s+(?:rút|đổi|sửa|làm\s+tròn)\s+(?:thành|gọn)|^ghi(?=\s)(?!\s+(?:nhận|công|danh|hình|âm|nợ))|(?:không|k|ko)\s+(?:có\s+|ấn\s+định\s+|đặt\s+)?(?:hạn|mốc|ngày)(?!\s+(?:chế|mức))|(?:có|đúng|thành|chia)\s+(?:\d|hai|ba|bốn|năm|sáu|bảy)\s+(?:mục|đoạn|phần)|để\s+ở\s+(?:trên|dưới|cuối|đầu)|(?<=em\s)(?:(?:phải|nhớ|cứ|chỉ|chỉ\s+cần)\s+)?(?:viết|ghi|nêu|để|làm|bỏ|thêm|chừa|điền|gắn|xếp|soạn|lên)|(?:cho|đưa|để)\s+(?:anh|chị|tôi|mình)\s+(?:xem|duyệt|đọc)|em|anh|chị|tôi|mình|nhé|ạ)(?![\wÀ-ỹ])', re.I)
_KHONG_DAN = re.compile(r'(?<![\wÀ-ỹ])(?:VPCP|Văn\s+phòng|Cục|Sở|Bộ|tỉnh|cơ\s+quan|bên)\s+(?:mình|tôi)(?![\wÀ-ỹ])|(?<![\wÀ-ỹ])(?:trẻ|anh|chị|các|đàn|cho|những)\s+em(?![\wÀ-ỹ])|(?<![\wÀ-ỹ])của\s+(?:mình|chữ)(?![\wÀ-ỹ])|(?<![\wÀ-ỹ])em\s+(?:nào|học|bé)', re.I)
def la_dan(x):
    """Dòng này nói với người soạn chứ không phải nội dung?"""
    import doc_de as D
    if re.match(r'\W*(?:Không|Đừng|Khỏi|Ko|K)\s+(?:cần\s+|phải\s+)?(?:nêu|ghi|kể|viết|nhắc|đưa|đặt|thêm|tự)(?![\wÀ-ỹ])[^.;]{0,60}\W*$', _gon(x), re.I): return True
    if re.match(r'\W*Mỗi\s+(?:dòng|hàng|ô|cột)\s+(?:ghi|gồm|có|nêu)\s', _gon(x)): return False      # chú giải của danh sách, không phải lời dặn
    x = _KHONG_DAN.sub(' ', _gon(x)); n = len({m[0].lower() for m in _VE_BAN.finditer(re.sub(r'"[^"]*"|“[^”]*”', ' ', x))}); return n >= 2 or n == 1 and (bool(D._CAU_DAN.search(x)) or len(x.split()) <= 12)


GOT = '''Các câu dưới đây lấy từ lời người giao việc. Có câu là nội dung phải đưa vào văn bản hành chính, có câu chỉ là lời nói riêng với người soạn (cách viết, chỗ để trống, lời nhắc, lời giải thích vì sao phải viết thế), có câu lẫn cả hai. Với từng câu:
- cả câu là lời nói riêng: ghi "(bỏ)";
- lẫn cả hai: bỏ phần nói riêng, chép lại nguyên chữ phần nội dung;
- cả câu là nội dung: chép lại nguyên câu.
Không thêm ý, không viết lại, không bỏ nội dung nào.

Ví dụ:
1. Sở X hỗ trợ giống lúa cho dân, vế này đừng quên nhé.
2. Số tấn chưa có, em để trống.
3. Nhưng phải ghi luôn là tiến độ còn chậm, nhất là khâu đấu thầu.
4. Khen mà bỏ chỗ kia là hỏng.
5. Tiếp theo nêu vì sao phải gấp: mùa mưa đã tới, đê chưa xong.
6. Ghi "12,50", không viết gọn.
7. Nông trường Y báo cáo trước 15/9/2023 (hạn này viết đủ ngày tháng).
8. Sở Z mở lớp tập huấn, chỉ được mở sau khi có giáo trình.
9. Nói rõ là theo kết quả đo của Trạm Q.
10. Đây là điều kiện, phải dùng chữ "chỉ được".
11. Ngày của báo cáo ấy xem lại ở hồ sơ, chưa thấy thì thôi.
Trả lời:
1. Sở X hỗ trợ giống lúa cho dân.
2. (bỏ)
3. Nhưng tiến độ còn chậm, nhất là khâu đấu thầu.
4. (bỏ)
5. Mùa mưa đã tới, đê chưa xong.
6. (bỏ)
7. Nông trường Y báo cáo trước 15/9/2023.
8. Sở Z mở lớp tập huấn, chỉ được mở sau khi có giáo trình.
9. Theo kết quả đo của Trạm Q.
10. (bỏ)
11. (bỏ)'''
def hoi_got(L): return [{'role': 'system', 'content': HE}, {'role': 'user', 'content': GOT + '\n\nBài cần làm:\n' + '\n'.join(f'{i}. {x}' for i, x in enumerate(L, 1)) + f'\nTrả lời ({len(L)} dòng):'}]
_DAN_RO = lambda t: la_dan(t) or bool(_CD_().search(t)) or bool(_NGHI.search(t)) and not re.match(r'\W*(?:Bộ|UBND|Ủy|Sở|B[A-ZĐ]|Chủ\s+tịch)', t)
def _CD_():
    import doc_de as D
    return D._CAU_DAN
def _dat_got(x, m):
    """Bản gọt chỉ được bớt, và chỗ bớt phải có dấu hiệu lời dặn."""
    a, b = [kd(z) for z in re.findall(r'[\wÀ-ỹ]+', x)], [kd(z) for z in re.findall(r'[\wÀ-ỹ]+', m)]; i, le = 0, 0
    for z in b:                                                                      # đúng thứ tự chữ của dòng cũ
        j = next((j for j in range(i, len(a)) if a[j] == z), None)
        if j is None: le += 1
        else: i = j + 1
    if le > 1 or not b: return False
    con = {kd(z) for z in re.findall(r'[\wÀ-ỹ]+', m)}
    for c in re.split(r'(?<=[.;!?])\s+', x):
        w = [kd(z) for z in re.findall(r'[\wÀ-ỹ]+', c)]
        if c.strip() != x.strip() and _NGHI.search(c) and sum(z not in con for z in w) >= .5 * len(w): continue         # cả câu là lời dặn: bỏ cả câu
        for v in re.split(r'(?<=:)\s+|,\s+(?![^(]*\))|\s*[()]\s*', c):
            w = [kd(z) for z in re.findall(r'[\wÀ-ỹ]+', v)]; mat = [z for z in w if z not in con]
            if len(mat) >= 2 and len(mat) > .4 * len(w) and not _NGHI.search(v): return False
    return True
_NGHE = re.compile(r'^\W*(?:(?:Số\s+liệu|Thông\s+tin|Tin)\s+)?(?:anh|chị|em|mình|tôi)\s+(?:đọc|ghi|chép|nghe|xem|lấy)\s+(?=theo\s)', re.I)
_VB_KHAC = re.compile(r'\W*(?:Dự\s+thảo(?:\s+\S+)?|NĐ|TTr|QĐ|Nghị\s+định|Thông\s+tư|Tờ\s+trình|Đề\s+án|Quy\s+chế|Hồ\s+sơ|Luật)\s*:?\s+(?:chỉ\s+|phải\s+|cần\s+)?(?:có|nêu|viết|ghi|bổ\s+sung|làm\s+rõ)(?![\wÀ-ỹ])')      # "Nghị định chỉ nêu nguyên tắc": yêu cầu về một văn bản khác, không phải lời dặn về bản đang soạn
_GIAO_VB = re.compile(r'\W*(?:(?:Đề\s+nghị|Nhờ|Giao)\s+[^,.;]{0,40}?\s+)?(?:(?:Vụ|Cục|Phòng|Ban)\s+[^,.;:]{2,40}?\s+)?(?:[Dd]ự\s+thảo|[Ss]oạn|[Ll]àm|[Vv]iết|[Tt]hảo|[Ll]ên)\s+(?:một\s+|cái\s+|luôn\s+)?(?:công\s+văn|CV|thông\s+báo\s+(?:kết\s+luận|KL)|TBKL|công\s+điện)(?![\wÀ-ỹ])'
                      r'|\W*(?:Văn\s+bản|Thông\s+báo|Công\s+văn|Công\s+điện)\s+(?:này\s+)?gửi\s|\W*(?:Công\s+văn\s+(?:này\s+)?(?:của\s+(?:VPCP|Văn\s+phòng\s+Chính\s+phủ)\s+)?)?[Tt]ruyền\s+đạt\s+(?:lại\s+)?(?:nội\s+dung|ý\s+kiến)\s'
                      r'|\W*(?:[Ss]oạn|[Dd]ự\s+thảo|[Vv]iết|[Tt]hảo)\s+thông\s+báo\s+(?:của|công\s+bố|về)\s|\W*(?:Kết\s*:\s*)?(?:VPCP|Văn\s+phòng\s+Chính\s+phủ)\s+(?:xin\s+)?(?:thông\s+)?báo\s+(?:để\s+)?[^.;]{0,80}?(?<![\wÀ-ỹ])biết(?![\wÀ-ỹ])')      # lời giao soạn, câu nói gửi ai, câu kết theo mẫu: không phải việc giao
_MO_DAN = re.compile(r'^(\W*(?:Nhưng|Tuy\s+nhiên|Và)?,?\s*)(?:(?:vẫn\s+)?(?:phải|cần|nhớ|nên)\s+)?(?:ghi(?!\s+(?:nhận|công|danh))|nêu|nói|viết)(?:\s+(?:luôn|rõ|thêm|ngay))*\s+(?:là|rằng)\s+(?=\S)|^()(?:(?:Cần|Phải|Nhớ|Nên)\s+)?(?:nêu|nói|ghi(?!\s+(?:nhận|công|danh))|giải\s+thích)\s+[^:.;]{0,45}:\s*(?=\S)', re.I)
_DUOI = re.compile(r'\s*[,;]\s*(?:thông\s+báo|công\s+văn|công\s+điện|văn\s+bản)\s+(?:này\s+)?(?:không|khỏi|đừng)\s+(?:ghi|nêu|đặt)(?:\s+(?:thay|hộ))?(?=[.;,:]|$)|\s*[,;]\s*(?:phần\s+)?(?:mở\s+đầu|câu|đoạn|phần|vế|chỗ|ý|mục)(?:\s+(?:này|ấy|đó|đầu|cuối))?\s+(?:\S+\s+){0,3}?(?:nêu|ghi|viết|để|nhớ|đừng|kết|gọi|viện\s+dẫn)(?![\wÀ-ỹ])[^,;.]{0,60}(?=[.;,:]|$)|\s*,\s*(?:không|đừng|khỏi)\s+(?:cần\s+)?(?:ghi|nêu|đặt|kể)\s+(?:rõ\s+)?(?:ngày|hạn|tên|số)[^,;.:]{0,40}(?=[.;,:]|$)', re.I)      # "…, mở đầu nêu chừng đó thôi"
_DAN_Y = re.compile(r'^\W*(?:Cuối|Sau)\s+cùng\s+là\s+|^\W*(?:Xong|Rồi|Tiếp\s+đó|Tiếp\s+theo|Sau\s+đó|Còn)\s+(?:thì\s+)?(?:nói|ghi|nêu|viết)\s+(?:thẳng\s+|luôn\s+|rõ\s+)*(?:là\s+|rằng\s+)?(?=\S)|^\W*(?:(?:Rồi|Tiếp\s+theo|Sau\s+đó|Tiếp)\s+)?(?:là\s+)?(?:chuyển\s+ý|câu\s+nối|câu\s+dẫn|tóm\s+(?:lại|tắt|\d[^:]{0,12}câu))\s*:\s*|^\W*(?:Chiều|Vế|Ý|Điểm)\s+(?:thứ\s+(?:nhất|hai|ba|tư)|đầu|sau)\s*:\s*|^\W*(?:Rồi|Tiếp\s+(?:theo|đến)|Sau\s+đó|Tiếp)\s+(?:là\s+|đến\s+)?lời\s+(?=(?:của\s+)?(?:PTTg|TTg|(?:Phó\s+)?Thủ\s+tướng))', re.I)
def got(sinh, K, them=()):
    """Tách từng câu của bản sắp, hỏi lại câu nghi còn lẫn lời dặn, thay bằng câu đã gọt nếu chỉ bớt đi. → [(cũ, mới)]"""
    import doc_de as D
    NGOAC = lambda x: re.sub(r'\s*\(([^()]*)\)', lambda g: '' if la_dan(g[1]) or re.search(r'(?<![\wÀ-ỹ])(?:câu|điều|đoạn|số|tên|hạn|chỗ|mục)\s+(?:kiện\s+)?(?:này|ấy|đó)|để\s+trống|bắt\s+buộc\s+ghi|(?:không|đừng|khỏi)\s+(?:cần\s+)?(?:nêu|ghi|kể|viết)', g[1]) else g[0], x)
    DUOI = lambda x: _DUOI.sub('', x) if len(_DUOI.sub('', x).split()) >= 3 else x
    def sach(x):                                                                     # còn vế không có dấu hiệu lời dặn và đủ dài: không được bỏ cả câu
        n = [len(v.split()) for v in re.split(r'(?<=:)\s+|,\s+(?![^(]*\))|\s*[()]\s*', x) if not _NGHI.search(v)]; return max(n, default=0) >= 7 or sum(n) >= 12
    cau = lambda x: [c for c in re.split(r'(?<=[.;!?])\s+(?=[' + HOA + r'"“(])', x) if c.strip()]
    DONG = [(k, j, cau(DUOI(NGOAC(_NGHE.sub('', _DAN_Y.sub('', x)))))) for k, L in (('B', K['B']), ('X', K['X']), ('V', [x for _, x in K['V']])) for j, x in enumerate(L)]
    for z in DONG:                                                                   # "Dự thảo công văn gửi tất cả các Bộ, kèm bản 5394": lời giao soạn, không phải việc giao
        for b, c in enumerate(z[2]):
            z[2][b] = c = re.sub(r'^(\W*Mỗi\s+(?:dòng|hàng))\s+(?:ghi|nêu)\s', r'\1 gồm ', c)      # chú giải các cột của danh sách
            if re.search(r'(?:bản|file|tệp)\s+(?:chụp|gốc|photo|scan|(?:chị|anh|tôi|em)\s+cầm)[^.]{0,20}?\s+mất|(?<![\wÀ-ỹ])mất\s+(?:mấy\s+|một\s+|vài\s+)?(?:chữ|dòng)(?![\wÀ-ỹ])', c):      # "bản chụp mất dòng giữa, chỉ còn …": lời dặn; trong nội dung để dấu … kèm chữ còn đọc được
                Q_ = re.findall(r'["“]([^"”]{2,60})["”]', c); K['D'].append(c.strip(' ()')); z[2][b] = ''
                if b and Q_ and z[2][b - 1]: z[2][b - 1] = z[2][b - 1].rstrip(' .;,') + (' ' if len(Q_) > 1 else ' … ') + ' … '.join(Q_) + '.'
                continue
            if re.match(r'\W*(?:Có\s+ở\s+(?:tên|câu)|Nhóm\s+nào\s+cũng\s+kết|(?:Mục|Phần|Nhóm|Đoạn)\s+nào\s+cũng)', c) and la_dan(c): K['D'].append(c); z[2][b] = ''; continue
            if _GIAO_VB.match(c): K['D'].append(c); z[2][b] = ''
    HOI = [(a, b) for a, (k, j, C) in enumerate(DONG) for b, c in enumerate(C) if c.strip() and not re.match(r'\W*Mỗi\s+(?:dòng|hàng)\s+gồm\s', c) and not _VB_KHAC.match(c) and (_NGHI.search(_KHONG_DAN.sub(' ', re.sub(r'"[^"]*"|“[^”]*”', ' ', c))) or la_dan(c) or any(_gon(c)[:30] in t for t in them))][:20]; doi = []
    if HOI:
        L = [_gon(DONG[a][2][b]) for a, b in HOI]; tr = sinh(hoi_got(L), 40 + int(2.4 * sum(len(x.split()) for x in L))); M = {}
        for a, b in re.findall(r'(?m)^\W*(\d{1,2})[.)]\s+(.+)$', tr): M.setdefault(int(a), _gon(b))      # trả lời lặp thì lấy lần đầu
        if len(L) == 1 and not M and tr.strip(): M = {1: _gon(tr.strip().split('\n')[0])}      # một câu thì mô hình hay quên số
        for i, ((a, b), x) in enumerate(zip(HOI, L), 1):
            m = M.get(i, '')
            if m and [kd(z) for z in re.findall(r'[\wÀ-ỹ]+', m)] == [kd(z) for z in re.findall(r'[\wÀ-ỹ]+', x)] and not la_dan(x) and DONG[a][0] == 'V': continue      # mô hình chép lại nguyên câu: là nội dung
            bo_ = bool(re.fullmatch(r'\W*(?:bỏ|không\s+có)\W*', m, re.I)) or not m and la_dan(x); giong_ = la_dan(x) and bool(re.match(r'\W*(?:[^:.]{3,60}:\s*)?(?:Viết|Nói|Giọng|Câu\s+chữ|Lời\s+lẽ)\s[^.]{3,60}\W*$', x))
            if giong_ or bo_ and not sach(x) and (la_dan(x) or not any(h.search(re.sub(r'(?:[Cc]hỉ|[Đđ]ừng|[Kk]hông\s+cần|[Kk]hỏi|[Mm]à)\s+\S+', ' ', x)) for h in _HANH_VI)): DONG[a][2][b] = ''; doi.append((x, '')); K['D'].append(x)
            elif m and not bo_ and m != x and _dat_got(x, m): DONG[a][2][b] = '' if (la_dan(m) or _NGHI.search(m)) and not sach(m) else m; doi.append((x, DONG[a][2][b])); K['D'] += [x] if not DONG[a][2][b] else []
            elif m and not bo_ and m != x and la_dan(x) and len(m.split()) <= 4 and so(m) <= so(' '.join(c for a_, z in enumerate(DONG) for b_, c in enumerate(z[2]) if (a_, b_) != (a, b))): DONG[a][2][b] = ''; doi.append((x, '')); K['D'].append(x)      # "Ghi "14,80", không rút thành 14,8": mô hình chỉ giữ lại mẩu 'Ghi "14,80"', số ấy câu trước đã có
            elif _DUOI.search(x) and len(_DUOI.sub('', x).split()) >= 3: DONG[a][2][b] = _DUOI.sub('', x); doi.append((x, DONG[a][2][b]))
            elif _MO_DAN.match(x): m = _MO_DAN.sub(lambda g: g[1] or '', x); DONG[a][2][b] = m[:1].upper() + m[1:]; doi.append((x, DONG[a][2][b]))
    B, X, V = [], [], []; mo = False; nay_ = set()
    for k, j, C in DONG:
        x = _gon(' '.join(c for c in C if c))
        if k == 'V' and K['V'][j][0] == 0: mo = not x                                # đề mục bị bỏ thì việc dưới nó đứng riêng, không nhập vào mục trước
        if k == 'V' and mo and K['V'][j][0] == 1: K['V'][j] = (0, K['V'][j][1])
        if not x or not re.search(r'\w', x) or re.fullmatch(r'\W*[^:]{0,30}?(?<![\wÀ-ỹ])(?:nói|viết|chia)\s+(?:thành\s+)?(?:\d|hai|ba|mấy)\s+(?:chiều|ý|phần|đoạn|vế)\s*:?', x, re.I): continue
        if k == 'V': V.append((K['V'][j][0], x))
        else: (B if k == 'B' else X).append(x)
        if (K[k][j] if k != 'V' else K['V'][j][1]) in them: nay_.add(x)
    K['B'], K['X'], K['V'] = B, X, V
    for k in ('B', 'X', 'V'):                                                        # ý hỏi lại mà gọt xong thì trùng với dòng đã có
        for i in range(len(K[k]) - 1, -1, -1):
            x = K[k][i] if k != 'V' else K[k][i][1]
            if x in nay_ and tieng(x) and _phu(tieng(x), [tieng(z if q != 'V' else z[1]) for q in ('B', 'X', 'V') for j, z in enumerate(K[q]) if (q, j) != (k, i)]) >= .75: K[k].pop(i); doi.append((x, ''))
    return doi


# ---------- vớt nội dung nằm trong lời dặn
VOT = '''Dưới đây là các câu người giao dặn người soạn. Phần lớn chỉ để người soạn biết. Nhưng có câu cho biết một nội dung mà người NHẬN văn bản phải đọc được. Với từng câu: nếu có nội dung như thế thì viết nội dung ấy thành một câu ngắn, giữ nguyên chữ và số của người giao; nếu không thì ghi "không".

Ví dụ:
1. Viết một trang, chữ tắt viết ra hết.
2. Bản mềm gửi vào [EMAIL], để trong ngoặc cuối mục 3.
3. Không có hạn, đừng tự thêm.
4. Sở X để ở nơi nhận, anh Nam ký thay.
5. Có kèm danh sách hộ nghèo, danh sách có người làm rồi.
6. Cuộc họp chưa chốt số tiền, không viết thành đã quyết.
7. Nhớ nói rõ trạm bơm là loại chạy điện.
8. Mục 1 và 2 đều có vế phối hợp với Sở Z.
9. Đừng viết như chỉ có một xã bị.
10. Câu cuối báo để Sở Z biết, hoàn thiện đề án.
Trả lời:
1. không
2. Bản mềm gửi vào [EMAIL].
3. không
4. không
5. Gửi kèm danh sách hộ nghèo.
6. không
7. Trạm bơm là loại chạy điện.
8. (mục 1, 2) Phối hợp với Sở Z.
9. không
10. Sở Z biết, hoàn thiện đề án.'''
_KHONG_VOT = re.compile(r'^\W*(?:(?:chữ|từ)\s+(?:viết\s+)?tắt|(?:viết|dài|độ\s+dài|cả)\s[^.]{0,30}(?:trang|gọn|chặt)|(?:khoảng\s+)?(?:một|hai|nửa|\d)\s+trang|(?:không|k|ko)\s+(?:có\s+)?(?:thời\s+)?hạn|không\s+(?:ghi|đặt)\s+hạn|(?:xong|trình|đưa)\s)[^.;]{0,60}$', re.I)
def hoi_vot(L): return [{'role': 'system', 'content': HE}, {'role': 'user', 'content': VOT + '\n\nBài cần làm:\n' + '\n'.join(f'{i}. {x}' for i, x in enumerate(L, 1)) + f'\nTrả lời ({len(L)} dòng):'}]
_CO_VOT = re.compile(r'(?<![\wÀ-ỹ])kèm(?![\wÀ-ỹ])|\[(?:EMAIL|SỐ\s+ĐIỆN\s+THOẠI)\]|bản\s+mềm|(?<![\wÀ-ỹ])(?:mục\s+đích|mục\s+tiêu|nhằm)(?![\wÀ-ỹ])|(?:đều|cùng)\s+có\s+vế|(?:nói|ghi|viết)\s+rõ\s+(?:là|thuộc|theo)', re.I)
_CHIA_BUON = re.compile(r'(?:lời\s+)?(?:của\s+)?((?:PTTg|TTg|(?:Phó\s+)?Thủ\s+tướng)(?:\s+(?:Chính\s+phủ|CP))?(?:\s+(?:[' + HOA + r'][a-zà-ỹ]+\s*){2,4})?)?\s*(?:gửi\s+(?:lời\s+)?|có\s+lời\s+)?chia\s+buồn\s+((?:với|tới|đến|cùng)\s+[^,.;:\n]{4,80}?)(?=\s+(?:rồi|trước|xong|sau\s+đó|và\s+(?:khen|giao))(?![\wÀ-ỹ])|[,.;:\n]|$)')
def chia_buon(K, y):
    "\"phải có lời Thủ tướng chia buồn với thân nhân rồi mới giao việc\": câu dặn, nhưng lời chia buồn phải có trong văn bản."
    g = _CHIA_BUON.search(y)
    if not g or _HANH_VI[0].search(' '.join([*K['B'], *K['X'], *(x for _, x in K['V'])])): return []
    if h := re.search(r'((?:PTTg|Phó\s+Thủ\s+tướng)(?:\s+(?:Chính\s+phủ|CP))?(?:\s+[' + HOA + r'][a-zà-ỹđ]+){2,4})\s+(thay\s+mặt\s+[^.;:\n]{2,50}?)\s*,?\s+(?:gửi\s+)?(?:lời\s+)?chia\s+buồn\s+((?:với|tới|đến|cùng)\s+[^.;:\n]{4,120})', y): v = 'T' + _gon(h[2])[1:] + ', ' + _gon(h[1]) + ' gửi lời chia buồn ' + _gon(h[3]) + '.'; K['X' if K['X'] else 'B'].append(v); return [(_gon(h[0]), v, [])]
    v = (_gon(g[1]) + ' gửi' if g[1] else 'Gửi') + ' lời chia buồn ' + _gon(g[2]) + '.'; K['X' if K['X'] else 'B'].append(v); return [(_gon(g[0]), v, [])]
def vot(sinh, K, y, P):
    """→ [(lời dặn, nội dung vớt được, mục)]; nội dung phải dùng chữ của lời dặn và chưa có trong bản ghi."""
    import doc_de as D
    ND = ' '.join([*K['B'], *K['X'], *(x for _, x in K['V'])]); L = [c for x in dict.fromkeys(K['D']) for c in re.split(r'(?<=[.;])\s+(?=[' + HOA + r'])', x) if len(c.split()) >= 4 and (_CO_VOT.search(c) or _HANH_VI[0].search(c) and not _HANH_VI[0].search(ND))][:10]
    ra = []
    for x in list(L):                                                                # câu tự nó là nội dung ("Mục đích: …", "Lời Thủ tướng chia buồn …"): lấy nguyên, khỏi hỏi
        if (re.match(r'\W*(?:Mục\s+đích|Mục\s+tiêu)\s*:', x, re.I) or _HANH_VI[0].search(x)) and (not _NGHI.search(x) or re.match(r'\W*Mục\s+(?:đích|tiêu)\s*:', x, re.I)) and not la_dan(x): v = re.sub(r'^\W*Lời\s+(?:của\s+)?(?=(?:PTTg|TTg|(?:Phó\s+)?Thủ\s+tướng))', '', x); L.remove(x); ra.append((x, v, [])); K['X' if K['X'] else 'B'].append(v)
    if not L: return ra      # noqa
    M = {int(a): _gon(b) for a, b in re.findall(r'(?m)^\W*(\d{1,2})[.)]\s+(.+)$', sinh(hoi_vot(L), 30 + int(2.2 * sum(len(x.split()) for x in L))))}
    for i, x in enumerate(L, 1):
        m = M.get(i, ''); g = re.match(r'\(\s*mục\s+([\d,\s]+(?:(?:và|đến|-|–)\s*\d+)?)\s*\)\s*(.+)$', m, re.I); v = _gon(g[2] if g else m)
        if not v or re.match(r'\W*không\W*$', v, re.I) or la_dan(v) or _NGHI.search(re.sub(r'"[^"]*"|“[^”]*”', ' ', v)) or re.search(r'kính\s+gửi|nơi\s+nhận|(?<![\wÀ-ỹ])công\s+văn\s+(?:đề|gồm|viết)|trích\s+yếu', v, re.I): continue
        a, b = {kd(z) for z in re.findall(r'[\wÀ-ỹ]+', x)}, [kd(z) for z in re.findall(r'[\wÀ-ỹ]+', v)]; co = [tieng(z) for z in [*K['B'], *K['X'], *(z for _, z in K['V'])]]
        if len(b) < 3 or sum(z not in a for z in b) > max(1, .2 * len(b)) or so(v) - so(x): continue
        if _GIAO_VB.match(v):                                                        # "Dự thảo công văn gửi …, kèm bản 5394": chỉ phần gửi kèm là nội dung
            g2 = re.search(r'(?<![\wÀ-ỹ])kèm\s+(?:theo\s+)?([^.;]{3,80})', v)
            if not g2: continue
            v = 'Gửi kèm ' + g2[1].strip() + '.'
        so_muc = sorted({int(z) for z in re.findall(r'\d+', g[1])}) if g else []; so_muc = list(range(so_muc[0], so_muc[-1] + 1)) if g and re.search(r'đến|-|–', g[1]) and len(so_muc) == 2 else so_muc
        dau = [j for j, (c, _) in enumerate(K['V']) if c == 0]
        if so_muc and max(so_muc) <= len(dau):
            for n in so_muc:
                j = dau[n - 1]
                if _phu(tieng(v), [tieng(K['V'][j][1])]) < .8 and not (re.search(r'phối\s+hợp', v) and re.search(r'phối\s+hợp', K['V'][j][1])): K['V'][j] = (0, K['V'][j][1].rstrip(' .;') + '; ' + v[:1].lower() + v[1:].rstrip(' .') + '.')
            if re.match(r'\W*Mục\s+\d', x):                                          # "Mục 1, 3, 4, 5 viết rõ là xử lý kiến nghị …": mục 2 không được có câu ấy
                for n, j in enumerate(dau, 1):
                    c_ = re.split(r'(?<=[.;])\s+', K['V'][j][1])
                    if n not in so_muc and len(c_) > 1 and any(_gon(z).strip(' .;').lower() == v.strip(' .;').lower() for z in c_): K['V'][j] = (0, ' '.join(z for z in c_ if _gon(z).strip(' .;').lower() != v.strip(' .;').lower()))
            ra.append((x, v, so_muc)); continue
        if '[EMAIL]' in v and '[SỐ ĐIỆN THOẠI]' in y and '[SỐ ĐIỆN THOẠI]' not in v and (g2 := re.search(r'((?:[^.?!\n]|\.(?=\w))*\[EMAIL\][^.!\n]*\[SỐ ĐIỆN THOẠI\])', y)): v = ('' if re.search(r'bản\s+mềm|tệp|file', g2[1], re.I) and re.search(r'bản\s+mềm', g2[1], re.I) else 'Bản mềm: ') + re.sub(r'(?<![\wÀ-ỹ])[Ff]ile(?![\wÀ-ỹ])', 'tệp', _gon(g2[1]).lstrip('- ')) + '.'
        if _phu(tieng(v), co) >= .75: continue
        if _HANH_VI[0].search(v) or re.match(r'(?:Mục\s+(?:đích|tiêu)|Nhằm|Tình\s+hình)', v, re.I): K['X' if K['X'] else 'B'].append(v)
        else: K['V'].append((0, v))
        ra.append((x, v, []))
    return ra


# ---------- sắp lại theo lời dặn về thứ tự
_THU_TU_DAN = re.compile(r'(?<![\wÀ-ỹ])(?:ghi\s+ngược|từ\s+dưới\s+lên|(?:xếp|sắp|lắp|chia|tách)\s+(?:lại|ra)|đảo\s+(?:lại|thứ\s+tự)|theo\s+(?:từng\s+)?cơ\s+quan|thứ\s+tự\s+(?:lộn|sau|như|là|mục)|(?:để|đưa|cho)\s+[^.;]{2,60}?(?:lên\s+(?:đầu|trước)|(?:ở|vào)\s+(?:mục\s+)?(?:đầu|cuối|sau\s+cùng)))(?![\wÀ-ỹ])', re.I)
def hoi_thuoc_phan(ph, L): return [{'role': 'system', 'content': HE}, {'role': 'user', 'content': 'Văn bản sẽ có các phần theo thứ tự sau:\n' + '\n'.join(f'{i}. {x}' for i, x in enumerate(ph, 1)) + '\n\nMỗi ý dưới đây thuộc phần nào?\n' + '\n'.join(f'ý {i}: {x}' for i, x in enumerate(L, 1)) + f'\n\nTrả lời đúng {len(L)} dòng, mỗi dòng dạng "ý=phần", ví dụ "1=2".'}]
def hoi_ai_lam(CQ, L): return [{'role': 'system', 'content': HE}, {'role': 'user', 'content': 'Các nơi nhận việc:\n' + '\n'.join(f'{chr(65 + i)}. {x}' for i, x in enumerate(CQ)) + '\n\nMỗi việc dưới đây giao cho nơi nào làm? Việc nói "tỉnh", "Bộ" là gọi tắt một nơi ở trên. Hai nơi cùng làm thì ghi cả hai chữ, ví dụ "3=B,C".\n' + '\n'.join(f'{i}. {x}' for i, x in enumerate(L, 1)) + f'\n\nTrả lời đúng {len(L)} dòng, mỗi dòng dạng "số=chữ".'}]
def xep_lai(sinh, K, y, loai):
    """Người giao dặn thứ tự hoặc cách chia mục. Mô hình chỉ trả lời ý nào thuộc phần nào, ai làm; phần mềm xếp, không chữ nào bị viết lại."""
    import doc_de as D
    P = [_gon(p['t']) for p in D.cat(y)]; dan = [p for p in P if _THU_TU_DAN.search(p) and (D._CAU_DAN.search(p) or re.search(r'(?<![\wÀ-ỹ])(?:em|mình|anh|chị|thứ\s+tự|(?:khi|lúc)\s+viết|cho\s+đúng|ghi\s+ngược|mục\s+(?:đầu|cuối))(?![\wÀ-ỹ])', p, re.I))][:3]
    if not dan or len(K['V']) + len(K['X']) < 2: return False
    dau = [(0, x) for x in K['X']] if loai == 'Thông báo' else []; cu = dau + K['V']; nhom = []; dan_ = ' '.join(dan)
    for c, x in cu:
        if c == 0 or not nhom: nhom.append([(c, x)])
        else: nhom[-1].append((c, x))
    NX = [tieng(x) for x in K['X']] if dau else []
    def nhan(moi): K['V'] = moi; K['X_'] = [x for _, x in moi if NX and _phu(tieng(x), NX) >= .8]; K['X'] = [] if dau else K['X']; return True
    tom = lambda n: ' '.join(' '.join(x for _, x in n).split()[:40])
    ph = [m for m in re.findall(r'(?<![\d/.,])(\d)\s*[.:)]?\s+([a-zà-ỹđ][^,;.\d]{2,45}?)\s*(?=[,;.]|$)', dan_)]; ph = [x for i, (n, x) in enumerate(ph, 1) if int(n) == i]
    SO_ = [(int(g[1]), z) for z in y.split('\n') if (g := re.match(r'\s*\(?(\d)[).]\s+\S', z))]
    if len(ph) >= 2 and sorted(n for n, _ in SO_) == list(range(1, len(ph) + 1)) and [n for n, _ in SO_] != sorted(n for n, _ in SO_):      # người giao tự đánh số từng phần rồi ghi ngược: lấy số của chính đoạn chứa ý ấy
        L = y.split('\n'); nay = 0; ND = {}; cap_ = lambda s: (lambda w: set(zip(w, w[1:])))([z.lower() for z in re.findall(r'[\wÀ-ỹ]+', _mo(s))])
        for z in L:
            g = re.match(r'\s*\(?(\d)[).]\s+\S', z)
            if g: nay = int(g[1])
            elif not z.strip(): nay = 0 if nay and ND.get(nay) and not any(re.match(r'\s*[-+•*]', q) for q in L[L.index(z) + 1:L.index(z) + 2]) else nay
            if nay: ND[nay] = ND.get(nay, set()) | cap_(z)
        M = {i: max(ND, key=lambda q: len(ND[q] & cap_(tom(n)))) for i, n in enumerate(nhom, 1)}
        f_ = _vi_tri(y); vt_ = {i: f_(tom(n)) or 0 for i, n in enumerate(nhom, 1)}; moi = [z for _, n in sorted(enumerate(nhom, 1), key=lambda z: (M[z[0]], vt_[z[0]], z[0])) for z in n]; return moi != cu and nhan(moi)
    if len(ph) >= 2:
        M = {int(a): int(b) for a, b in re.findall(r'(?m)^\W*(?:ý\s*)?(\d{1,2})\s*[=:.)]\s*(?:phần\s*)?(\d)(?!\d)', sinh(hoi_thuoc_phan(ph, [tom(n) for n in nhom]), 8 * len(nhom) + 20))}
        if len(M) < len(nhom) or len(set(M.values())) < 2 or not all(1 <= v <= len(ph) for v in M.values()): return False
        moi = [z for _, n in sorted(enumerate(nhom, 1), key=lambda z: (M[z[0]], z[0])) for z in n]; return moi != cu and nhan(moi)
    if re.search(r'ghi\s+ngược|từ\s+dưới\s+lên', dan_, re.I):
        L = y.split('\n'); vt = lambda n: max(range(len(L)), key=lambda i: len(tieng(L[i]) & tieng(n[0][1])) / max(1, len(tieng(n[0][1]))))
        moi = [z for _, n in sorted(enumerate(nhom), key=lambda z: (-vt(z[1]), z[0])) for z in n]; return moi != cu and nhan(moi)
    if not re.search(r'cơ\s+quan|theo\s+(?:từng\s+)?(?:bộ|đơn\s+vị|nơi)', dan_, re.I): return False
    CQ = list(dict.fromkeys(K['GUI']))[:20]; LA = [(n[0][1] if len(n) > 1 else '', x) for n in nhom for i, (c, x) in enumerate(n) if len(n) == 1 or i]
    if len(CQ) < 2 or len(LA) < 2: return False
    M = {int(a): [ord(z) - 65 for z in re.findall(r'[A-Z]', b)] for a, b in re.findall(r'(?m)^\W*(\d{1,2})\s*[=:.)]\s*([A-Z](?:\s*[,và]+\s*[A-Z])*)(?![\wÀ-ỹ])', sinh(hoi_ai_lam(CQ, [(f'({d.rstrip(" :")}) ' if d else '') + x for d, x in LA]), 9 * len(LA) + 20))}
    if any(not M.get(i) or max(M[i]) >= len(CQ) for i in range(1, len(LA) + 1)): return False
    def co_ten(k, x): ten = _mo(CQ[k]); return bool(cac_bo(ten)) and cac_bo(ten) <= cac_bo(x) or not cac_bo(ten) and len(tieng(ten) & tieng(_mo(x))) >= .7 * len(tieng(ten)) or bool(re.search(r'tỉnh|thành\s+phố|TP', ten)) and bool(re.match(r'(?:UBND\s+)?(?:Tỉnh|Thành\s+phố)(?![\wÀ-ỹ])', x))
    for i, (d, x) in enumerate(LA, 1):                                               # mô hình hay kể thừa nơi được nhắc tới: chỉ giữ nơi có tên trong việc ấy hoặc trong đề mục
        if len(M[i]) > 1: M[i] = [k for k in M[i] if co_ten(k, x) or co_ten(k, d)] or M[i][:1]
    G = {}
    for i, (d, x) in enumerate(LA, 1): G.setdefault(tuple(sorted(set(M[i]))), []).append((d, x))
    g = re.search(r'(?:để|đưa|cho|xếp)\s+(.{3,60}?)\s+(?:ở|lên|vào)\s+(?:mục\s+)?(?:đầu|trước)', dan_, re.I); uu = tieng(_mo(g[1])) if g else set()
    thu = sorted(G, key=lambda k: (-(len(tieng(_mo(CQ[k[0]])) & uu) >= .6 * max(1, len(uu)) and len(k) == 1) if uu else 0, list(G).index(k))); moi = []
    for k in thu:
        ten = [re.sub(r'^(?:Bộ\s+trưởng|BT)\s+(?=Bộ)', '', CQ[i]) for i in k]; dai = ', '.join(ten); co = lambda x: all(cac_bo(z) <= cac_bo(x) if cac_bo(z) else tieng(_mo(z)) <= tieng(_mo(x)) for z in ten)
        if len(G[k]) == 1:
            d, x = G[k][0]; moi.append((0, x if co(x) else f'{dai}: {x[:1].lower() + x[1:] if not re.match("[A-ZĐ]{2}", x) else x}')); continue
        moi.append((0, dai + ':'))
        for d, x in G[k]:
            bien = [re.escape(z) for t_ in ten for z in (t_, _mo(t_))] + ([r'(?:UBND\s+)?(?:[Tt]ỉnh|[Tt]hành\s+phố)'] if len(k) == 1 and re.search(r'tỉnh|thành\s+phố|TP', ten[0]) else [])
            x2 = re.sub(r'^(?:' + '|'.join(sorted(bien, key=len, reverse=True)) + r')\s*[:,]?\s+(?=[a-zà-ỹđ])', '', x); moi.append((1, x2[:1].upper() + x2[1:]))
    return moi != cu and nhan(moi)


_AM = re.compile(r'(?<![\wÀ-ỹ])(?:đừng|chưa|không\s+(?:ấn\s+định|gắn|ghi|viết|đặt|có|phải|nêu)|trình\s+(?:ký|anh|chị|sếp|đ/c)|ký\s+(?:trước|trong|ngay)|(?:gửi|đưa|cho|chuyển)\s+(?:lại\s+)?(?:anh|chị|em|mình|tôi)|xem\s+(?:trước|lại)|nháp|bản\s+thảo)(?![\wÀ-ỹ])', re.I)
def dan_co_viec(K, loai, cq=''):
    """Lời dặn mà có hạn, số hiệu văn bản chưa thấy ở phần nội dung: mô hình xếp nhầm. "Hạn chung: các Bộ báo cáo TTg trước 30/7/2025", "xét 2 báo cáo của BXD: 410/BC-BXD …"."""
    ra = []; D2 = []
    for x in K['D']:
        con = []; nho = False
        for c in re.split(r'(?<=[.;])\s+(?=[' + HOA + r'])', x):
            nd = ' '.join([*K['B'], *K['X'], *(z for _, z in K['V'])]); S = so(nd); sh = {kd(z) for z in _SH.findall(c)} - S
            NG = so(' '.join(re.findall(r'\d{1,2}/\d{1,2}(?:/\d{4})?|quý\s+\S+|tháng\s+\d+', c))) - S
            g = re.match(r'\W*(?:Hạn|Thời\s+hạn)\s+(?:của\s+)?(?:việc|ý|mục|phần)\s+(?:thứ\s+)?(nhất|một|hai|ba|tư|bốn|năm|sáu|bảy|\d)\s*:\s*(.+)$', c, re.I)
            if g and NG and not _AM.search(g[2]):                                    # "Hạn việc thứ hai: trình Chính phủ ngay trong ngày 11/3/2023"
                n = {'nhất': 1, 'một': 1, 'hai': 2, 'ba': 3, 'tư': 4, 'bốn': 4, 'năm': 5, 'sáu': 6, 'bảy': 7}.get(g[1].lower()) or int(g[1]); dau = [j for j, (q, _) in enumerate(K['V']) if q == 0]; h = g[2].strip(' .;')
                if n <= len(dau):
                    j = dau[n - 1]; e = j + 1
                    while e < len(K['V']) and K['V'][e][0]: e += 1
                    if e > j + 1: K['V'].insert(e, (1, h[:1].upper() + h[1:] + '.'))
                    else: K['V'][j] = (0, K['V'][j][1].rstrip(' .;') + '; ' + (h if re.match(r'(?:trình|báo\s+cáo|gửi|xong|hoàn\s+thành|trước|trong)', h, re.I) else 'hạn ' + h) + '.')
                else: K['V'].append((0, c))
                ra.append((c, h)); continue
            if re.search(r'(?:hạn|trước|chậm\s+nhất|xong|hoàn\s+thành|ngay\s+trong|trong\s+(?:ngày|tháng|quý))\D{0,40}\d', c, re.I) and not re.search(r'trình\s+ký|(?<![\wÀ-ỹ])(?:em|anh|chị|mình|tôi|dự\s+thảo)(?![\wÀ-ỹ])', c, re.I) and so(' '.join(re.findall(r'\d{1,2}/\d{1,2}(?:/\d{4})?|quý\s+\S+|tháng\s+\d+', c))) - S and not _AM.search(c): v = re.sub(r'^\W*Hạn\s+chung\s*:\s*(?=\S+[^:]*(?:báo\s+cáo|gửi|trình))', '', c); K['V'].append((0, v)); ra.append((c, v)); continue
            if sh and loai != 'Thông báo':
                L = re.split(r',\s+(?![^(]*\))', c); i = next((i for i, v in enumerate(L) if sh & {kd(z) for z in _SH.findall(v)}), None)
                if i is not None: v = ', '.join(L[i:i + 1] + [z for z in L[i + 1:] if sh & {kd(q) for q in _SH.findall(z)} or re.search(r'kèm', z)]); v = re.sub(r'^(?:CV|Công\s+văn)\s+(?=(?:triển\s+khai|thực\s+hiện)\s)', '', v); v = v if re.match(r'(?:xét|căn\s+cứ|theo|triển\s+khai|thực\s+hiện)(?![\wÀ-ỹ])', v, re.I) else 'Xét ' + v; K['B'].insert(0, v[:1].upper() + v[1:]); ra.append((c, v)); con.append(c); continue
            g = re.search(r'gửi\s+(?:về\s+)?(?:cho\s+)?(?:VPCP|Văn\s+phòng\s+Chính\s+phủ)(?:\s+(?:1|01|một)\s+bản)?(?:\s+để\s+(?:mình\s+|còn\s+|anh\s+|chị\s+|ta\s+)*[^.;,]{4,60})?', c) if 'Văn phòng Chính phủ' in cq else None
            if g and not re.search(r'gửi\s+[^.;]{0,20}(?:VPCP|Văn\s+phòng\s+Chính\s+phủ)|(?:VPCP|Văn\s+phòng\s+Chính\s+phủ)\s+(?:một|1|01)\s+bản', nd): 
                v = re.sub(r'(?<=để )(?:(?:mình|còn|anh|chị|ta)\s+)+', '', g[0]); j = next((j for j in range(len(K['V']) - 1, -1, -1) if re.search(r'trả\s+lời|báo\s+cáo|bằng\s+văn\s+bản', K['V'][j][1])), len(K['V']) - 1); ra.append((c, v))
                if j >= 0 and not K['V'][j][1].endswith(':'): K['V'][j] = (K['V'][j][0], K['V'][j][1].rstrip(' .;') + '; ' + v[:1].lower() + v[1:] + '.'); continue      # "gửi VPCP 1 bản để mình còn báo cáo": việc của nơi nhận
            if re.match(r'\W*' + (r'(?:(?:Nhờ|Đề\s+nghị|Yêu\s+cầu)\s+)?' if nho else r'(?:Nhờ|Đề\s+nghị|Yêu\s+cầu)\s+') + r'(?:các\s+)?(?:Hiệp\s+hội|Hội|Báo|Đài|Sở|Bộ|B[A-ZĐ]{2,}|UBND|Ủy\s+ban|Tổng\s+cục|Ngân\s+hàng|Công\s+ty|Tập\s+đoàn|Tỉnh)(?![a-zà-ỹ])', c) and not _GIAO_VB.match(c) and not _NGHI.search(c) and not re.search(r'trình\s+ký|xem\s+lại|rà\s+lại|duyệt|dự\s+thảo|cho\s+ý\s+kiến|góp\s+ý', c) and _phu(tieng(c), [tieng(nd)]) < .8:
                nho = True; v = re.sub(r'^\W*(?:Nhờ\s+)?(?!(?:Đề|Yêu)\s)', 'Đề nghị ', c); K['V'].append((0, v)); ra.append((c, v)); continue      # "Nhờ Hiệp hội doanh nghiệp, Báo, Đài tuyên truyền; Sở … đăng Cổng": việc giao cho cơ quan ngoài
            g = re.match(r'\W*(?:Câu|Đoạn|Ý)\s+(?:chốt|cuối|kết)(?:\s+cùng)?\s*(?::|thì|là)?\s*(?:báo|thông\s+báo|đề\s+nghị|giao|yêu\s+cầu)\s+(?:để\s+|cho\s+)?((?:Bộ\s|B[A-ZĐ&]{2,}|UBND|Ủy\s+ban|Sở\s|[Cc]ác\s)[^.]{2,80}?\s(?:tiếp\s+thu|hoàn\s+thiện|thực\s+hiện|triển\s+khai|chỉnh\s+lý|rà\s+soát)[^.]*)', c)
            if g and _phu(tieng(g[1]), [tieng(z) for _, z in K['V']]) < .8: K['V'].append((0, g[1].strip())); ra.append((c, g[1])); continue      # "Câu cuối: báo để Bộ Tài chính tiếp thu, hoàn thiện dự thảo"
            g = re.match(r'\W*(?:(?:Câu|Đoạn|Ý)\s+(?:chốt|cuối|kết)(?:\s+cùng)?\s*:\s*)?((?:UBND|Ủy\s+ban|Bộ|B[A-ZĐ]{2,}|Các\s+[Bb]ộ|Sở|Tỉnh|[Hh]ai\s+tỉnh)(?![a-zà-ỹ])[^:]{0,60}?\s(?:có|chịu)\s+trách\s+nhiệm\s.+)$', c)
            if g and not _NGHI.search(g[1]): K['V'].append((0, g[1])); ra.append((c, g[1])); continue      # "Câu chốt: UBND 2 tỉnh có trách nhiệm quán triệt …"
            con.append(c)
        if con: D2.append(' '.join(con))
    K['D'] = D2; return ra


_DIEU_KIEN = re.compile(r'(?:dựa\s+(?:vào|trên)|trên\s+cơ\s+sở|căn\s+cứ|theo|sau\s+khi|khi|nếu|trừ|với\s+điều\s+kiện|trong\s+(?:phạm\s+vi|thẩm\s+quyền)|từ\s+kết\s+quả)(?![\wÀ-ỹ])', re.I)
_THUOC_TINH = re.compile(r'(?:hình\s+thức|phương\s+thức|quy\s+mô|giai\s+đoạn|chiều\s+dài|công\s+suất|tổng\s+mức|tổng\s+vốn)(?![\wÀ-ỹ])', re.I)
def giu_ve(K, y):
    """Mô hình hay lược mất vế ngắn đứng trước việc giao ("dựa vào kết quả ấy Bộ XD cùng Khánh Hòa triển khai …") và thuộc tính của dự án nằm trong câu giao soạn ("…, hình thức PPP"). So từng cặp chữ liền nhau rồi ghép lại đúng chỗ."""
    import doc_de as D
    if _khong_dau(y): return []
    chu = lambda s: [z.lower() for z in re.findall(r'[\wÀ-ỹ]+', _mo(s))]; ra = []; w = chu(' | '.join([*K['GUI'], *K['NHAN'], *K['HOP'].values(), *K['B'], *K['X'], *(x for _, x in K['V']), *K['D']])); T = set(zip(w, w[1:])); DV = [chu(x) for _, x in K['V']]
    for p in D.cat(y):
        for c in re.split(r'(?<=[.;])\s+|\s*(?=\(\d\)\s)', p['t']):
            c = re.sub(r'^\W*(?:\(?\d{1,2}[.)]\s*)?', '', c); g = _DIEU_KIEN.match(c); q = chu(c); n = next((i for i in range(len(q) - 1) if (q[i], q[i + 1]) in T), 0)
            if g and 3 <= n <= 8 and len(q) - n >= 4 and not _NGHI.search(' '.join(q[:n])):
                J = [j for j, v in enumerate(DV) if v[:3] == q[n:n + 3]]
                if len(J) == 1:
                    r = list(re.finditer(r'[\wÀ-ỹ]+', c)); e = next((i for i in range(1, len(r)) if len(chu(c[:r[i].start()])) == n), None)
                    if e: v = _gon(c[:r[e].start()]).strip(' ,'); x = K['V'][J[0]][1]; K['V'][J[0]] = (K['V'][J[0]][0], v[:1].upper() + v[1:] + ', ' + x); ra.append(v)
        g = re.search(r'((?:[Cc]ác\s+)?(?:[Bb]ộ|B[A-ZĐ]{1,4})(?![a-zà-ỹ])[^.;:\n]{0,80}?),?\s+mỗi\s+(?:bộ|cơ\s+quan|đơn\s+vị|nơi|bên)\s+theo\s+(chức\s+năng|nhiệm\s+vụ|phần\s+việc)', p['t'])
        if g and not any(re.search(r'theo\s+(?:chức\s+năng|nhiệm\s+vụ|phần)', x) for _, x in K['V'] if cac_bo(x) >= cac_bo(g[1])):      # "Bộ Nội vụ, Tư pháp, Tài chính, mỗi bộ theo chức năng của mình, tiếp tục …"
            j = next((j for j, (_, x) in enumerate(K['V']) if cac_bo(g[1]) and cac_bo(x.split(':')[0]) >= cac_bo(g[1]) and ':' in x), None)
            if j is not None: c, x = K['V'][j]; a_, b_ = x.split(':', 1); K['V'][j] = (c, a_ + ': theo ' + _gon(g[2]) + ' của mình' + (', ' + b_.strip()[:1].lower() + b_.strip()[1:] if b_.strip() else ':')); ra.append(g[0])
        g = re.search(r'((?:Bộ\s+[' + HOA + r'][^,.;:()]{2,40}?|B[A-ZĐ&]{2,7}|Sở\s+[^,.;:()]{2,30}?|UBND\s+[^,.;:()]{2,30}?))\s*(?:thì\s+)?(?:làm|là|lo|đứng|giữ\s+vai)\s+chính(?![\wÀ-ỹ]|\s+(?:sách|quyền|phủ|thức|xác|trị|đáng))', p['t'])
        if g and cac_bo(g[1]):                                                       # "Bộ Tài chính làm chính …: cùng UBND …" là chủ trì
            j = next((j for j, (_, x) in enumerate(K['V']) if cac_bo(g[1]) == cac_bo(re.split(r'[:(,]', x)[0]) and not re.search(r'chủ\s+trì|làm\s+chính|đầu\s+mối', x)), None)
            if j is not None:
                c, x = K['V'][j]; a_, b_ = x.split(':', 1) if ':' in x else (x, ''); ra.append(g[0])
                if b_.strip(): K['V'][j] = (c, a_ + ': chủ trì, ' + b_.strip()[:1].lower() + b_.strip()[1:])
        if D._GIAO_SOAN.search(p['t']):
            for c in re.split(r'\s*[,;(]\s+|\)\s*', p['t']):
                q = chu(c)
                if _THUOC_TINH.match(_gon(c)) and 2 <= len(q) <= 14 and not any(z in T for z in zip(q, q[1:])): v = _gon(c).strip(' .'); K['B'].insert(0, 'Dự án có ' + v[:1].lower() + v[1:] + '.'); ra.append(v)
    wy = chu(y); TT_ = {tuple(wy[i:i + 3]) for i in range(2, len(wy) - 2) if wy[i - 2:i] == ['tiếp', 'tục']}
    for j, (c, x) in enumerate(K['V']):                                              # "tiếp tục làm nghiêm …": rơi chữ "tiếp tục" là thành việc mới
        a_, s_, b_ = x.partition(':') if ':' in x[:120] and x[:120].split(':', 1)[1].strip() else ('', '', x); q = chu(b_)
        if len(q) >= 3 and tuple(q[:3]) in TT_ and 'tiếp tục' not in x.lower(): b_ = b_.strip(); K['V'][j] = (c, (a_ + ': ' if s_ else '') + ('tiếp tục ' if s_ else 'Tiếp tục ') + b_[:1].lower() + b_[1:]); ra.append('tiếp tục')
    if g := re.search(r'[Ss]ố\s+liệu\s+(?:\S+\s+){0,4}?theo\s+(báo\s+cáo|số\s+liệu|thống\s+kê)\s+của\s+([^:.;,()\n]{4,90})', y):      # nguồn của số liệu
        ng = _gon(g[1] + ' của ' + g[2]); nd = _mo(' '.join([*K['B'], *K['X']]))
        if ng and _mo(g[2]) not in nd:
            j = next((j for j, x in enumerate(K['B']) if re.search(r'\d', x)), None)
            if j is not None: x = K['B'][j]; K['B'][j] = 'Theo ' + ng + ', ' + (x[:1].lower() + x[1:] if re.match(r'(?:Sáng|Chiều|Tối|Đêm|Ngày|Trong|Lúc|Khoảng|Vụ|Tính|Đến|Có)\s', x) else x); ra.append(ng)
    if re.search(r'một\s+(?:PTTg|Phó\s+Thủ\s+tướng)[^.\n]{0,90}?tên\s+(?:để\s+trống|chừa|chưa\s+có)', y): K['V'] = [(c, re.sub(r'(?<![\wÀ-ỹ])một\s+(PTTg|Phó\s+Thủ\s+tướng(?:\s+Chính\s+phủ)?)', r'\1 …', x)) for c, x in K['V']]      # "Giao một PTTg chỉ đạo … (tên để trống, anh điền)"
    return ra


def _ten_noi(L):
    """"Tổng cục (TC), Quân đội (QP)": mô hình tự mở sai rồi ghi chữ gốc trong ngoặc: tin chữ gốc. "Bộ X (Bộ X)": bỏ phần lặp."""
    ra = []
    for x in L:
        for z in (re.split(r'\s*,\s*(?=[^()]*\([A-ZĐ&]{2,10}\))', x) if re.search(r'\([A-ZĐ&]{2,10}\)\s*,|,[^,]*\([A-ZĐ&]{2,10}\)', x) else [x]):
            g = re.fullmatch(r'(.+?)\s*\(\s*((?:Bộ\s+)?[A-ZĐ&]{2,10})\s*\)', z)
            if g: w = _mo(g[2]); goc_ = w if w != g[2] else 'Bộ ' + CY.BO[g[2]] if g[2] in CY.BO else ''; z = g[1] if not goc_ or tieng(goc_) <= tieng(_mo(g[1])) else goc_
            ra.append('Bộ ' + CY.BO[z] if z in CY.BO and z not in ('TTCP',) else z)
    return ra


def thanh_mau(K, loai, y=''):
    """K → (mẩu, nhãn, ô) đúng dạng doc_de.lap nhận."""
    P, N, dong = [], [], 0; HN = lambda x: re.sub(r'(?<![\w&/.-])HN(?![\w&/-])', 'Hà Nội', x)
    BOx = lambda x: re.sub(r'^(' + '|'.join(sorted((re.escape(z) for z in CY.BO if len(z) > 2), key=len, reverse=True)) + r')(?=\s*(?:[,:+]|và\s))', r'Bộ \1', x)      # "KHĐT, các bộ: …"
    def them(n, t, cap=0, kieu='1'):
        nonlocal dong; P.append({'t': BOx(HN(t)), 'dong': dong, 'cap': cap, 'dau': True, 'kieu': kieu}); N.append(n); dong += 1
    if loai == 'Thông báo' and K['HOP'].get('BAO'): them('H', re.sub(r'\s*,\s*', ', ', K['HOP']['BAO']) + ' báo cáo')
    if loai == 'Thông báo' and K['HOP'].get('DU'): them('H', 'Dự: ' + K['HOP']['DU'])
    for x in K['D']:
        them('D', x)
        if x in (K.get('DAN') or ()): P[-1]['chac'] = True                            # người giao đã ghi rõ là lời dặn
    for z in y.split('\n'):                                                          # "các Vụ KTTH, V.I, TH": mã vụ chép thẳng từ đề, không theo chữ mô hình tự mở
        z = next((c for c in re.split(r'(?<=[.!?])\s+(?=[' + HOA + r'])', z) if re.search(r'(?:nhận|thêm|gửi)(?![\wÀ-ỹ])', c, re.I) and re.search(r'(?<![\wÀ-ỹ])Vụ\s+[A-ZĐ]', c)), '')
        if (g := re.search(r'(?:nhận|thêm|gửi|Gửi)(?![\wÀ-ỹ]).*', z)) and re.search(r'(?<![\wÀ-ỹ])Vụ\s+[A-ZĐ]', g[0]) and not re.search(r'(?<![\wÀ-ỹ])Vụ\s+[^,.;:]{2,40}?\s+(?:soạn|làm|viết|thảo|dự\s+thảo|lên|lo|chuẩn\s+bị)(?![\wÀ-ỹ])', g[0]): P.append({'t': _gon(z), 'dong': dong, 'cap': 0, 'dau': True, 'kieu': '1'}); N.append('G'); dong += 1
    if loai == 'Công văn' and K['YKIEN']: K['B'] = [z for x in K['B'] for z in [re.sub(r'\s*,?\s*(?:nên\s+|và\s+)?(?:PTTg|TTg|(?:Phó\s+)?Thủ\s+tướng)(?:\s+Chính\s+phủ|\s+CP)?(?:\s+[' + HOA + r'][a-zà-ỹ]+){0,4}\s+(?:đã\s+)?(?:cho|có)\s+ý\s+kiến\W*$', '', x)] if len(z.split()) >= 3]      # "…, Phó Thủ tướng có ý kiến.": câu dẫn đã có
    for x in K['B']:                                                                 # thông báo: "Cuộc họp bàn hai đề án …" là lời dẫn, không phải kết luận
        them('D' if loai == 'Thông báo' and (re.match(r'(?:Chủ\s+đề|Nội\s+dung\s+họp|Về\s+việc|V/v)\s*:', x) or K['HOP'].get('NGAY') and re.search(r'(?<![\wÀ-ỹ])(?:họp|kiểm\s+tra|chủ\s+trì|làm\s+việc)(?![\wÀ-ỹ])', x) and (z := re.findall(r'\d{1,2}/\d{1,2}(?:/\d{4})?', K['HOP']['NGAY'])) and z[0] in x and re.match(r'(?:PTTg|TTg|(?:Phó\s+)?Thủ\s+tướng|Thường\s+trực)', x)) else 'D' if loai == 'Thông báo' and re.match(r'(?:Kết\s+luận\s+(?:của\s+)?)?(?:Cuộc\s+)?[Hh]ọp(?![\wÀ-ỹ])|(?:Hội\s+nghị|Phiên\s+họp|Buổi\s+làm\s+việc)\s[^.;]*chủ\s+trì|(?:Thường\s+trực|TT)\s+C[PH]\S*(?:\s+phủ)?\s+họp', x) and not re.search(r'(?<![\wÀ-ỹ])(?:phải|chưa|yêu\s+cầu|còn)(?![\wÀ-ỹ])', x) else 'B', x)
    if loai != 'Thông báo' and K['X'] and K['B'] and len(P) and not re.search(r'ghi\s+ngược|từ\s+dưới\s+lên|đảo\s+(?:lại|thứ)', y, re.I):      # "chia buồn, khen" rồi mới "chuyển ý: mưa lũ còn phức tạp": nhận xét đứng đúng chỗ của nó giữa các câu bối cảnh
        f = _vi_tri(y); i0 = next((i for i, n in enumerate(N) if n == 'B'), None); G = [] if i0 is None else [i for i, n in enumerate(N) if n == 'B']
        XB = [x for x in K['X'] if loai != 'Công văn' or _HANH_VI[0].search(x)]; con_ = [x for x in K['X'] if x not in XB]
        for x in XB:
            a = f(x); j = next((k for k in G if a is not None and (b := f(P[k]['t'])) is not None and b > a), None)
            if j is None: them('B', x); G.append(len(P) - 1)
            else: P.insert(j, {'t': BOx(HN(x)), 'dong': 0, 'cap': 0, 'dau': True, 'kieu': '1'}); N.insert(j, 'B'); G = [k + 1 if k >= j else k for k in G]; G = sorted(G + [j])
        for i, p in enumerate(P): p['dong'] = i
        dong = len(P); K = dict(K, X=con_)
    for x in K['X']: them('B' if loai != 'Công văn' or _HANH_VI[0].search(x) else 'V', x)
    V = []
    for c, x in K['V']:                                                              # "b) … phải làm rõ:" rồi (i), (ii): khuôn sau chỉ có hai cấp nên nối vào dòng trên
        if c == 2 and V and V[-1][0] >= 1: n = V[-1][2] + 1; V[-1] = (V[-1][0], V[-1][1].rstrip(' ;.') + (' ' if n == 1 else '; ') + ['', '(i)', '(ii)', '(iii)', '(iv)', '(v)', '(vi)', '(vii)', '(viii)', '(ix)', '(x)'][min(n, 10)] + ' ' + x.rstrip(' ;.'), n)
        else: V.append((min(c, 1), x, 0))
    nx = K.get('X_') or []
    for i, (c, x, _) in enumerate(V):
        con = i + 1 < len(V) and V[i + 1][0] > c
        them('M' if con and x.endswith(':') and c == 0 else 'B' if x in nx else 'V', x, c, '1' if c == 0 else 'a')
    F = {'GUI': list(K['GUI']), 'NHAN': list(K['NHAN']), 'KY': K['KY'], 'YKIEN': K['YKIEN'], **{a: HN(K['HOP'].get(a, '')) for a in ('NGAY', 'NOI', 'DU')}}
    return P, N, F


def _co_o_de(x, y):
    """Tên người, chức danh, cơ quan do mô hình điền có thật trong đề không."""
    import doc_de as D
    return bool(_gon(x)) and (D._co_that(x, y) or tieng(x) <= tieng(y) | {kd(z) for z in re.findall(r'[\wÀ-ỹ]+', y)})


def _khong_dau(y): return sum(ord(c) > 127 for c in y) < .02 * max(1, len(y))
def _nguoi_ky(K, y):
    import doc_de as D
    L = [_gon(p['t']) for p in D.cat(y) if re.search(r'(?<![\wÀ-ỹ])ký(?![\wÀ-ỹ])', p['t'], re.I) and not re.search(r'(?<![\wÀ-ỹ])ký\s+(?:ban\s+hành|kết|hợp\s+đồng)', p['t'])]
    if re.search(r'ký\s+TL\.?\s*Chủ\s+tịch[^.;\n]{0,10}(?:KT\.?\s*)?[^;\n]{0,20}Phó\s+(?:Chánh\s+(?:VP|Văn\s+phòng)|CVP)', y): return 'Phó Chánh Văn phòng'
    if (g := re.search(r'(?:(?<![\wÀ-ỹ.])KT\.?\s*|(?<![\wÀ-ỹ])ký\s+thay\s+)(?:BTCN|BT\s?[-,]\s?CN|Bộ\s+trưởng\s*,?\s*Chủ\s+nhiệm)', y, re.I)) and not re.search(r'(?:PCN|Phó\s+Chủ\s+nhiệm|đ/c|đồng\s+chí|anh|chị)\s[^.;\n]{0,40}$', y[:g.start()] + ' ', re.I) and not re.search(r'(?:PCN|Phó\s+Chủ\s+nhiệm)\s+(?:' + '[' + HOA + r'][a-zà-ỹđ]+\s+){1,3}\S+\s+ký|(?:PCN|Phó\s+Chủ\s+nhiệm)\s+ký', y): return 'PCN'      # "Ký KT. BTCN": cấp phó ký thay, chưa rõ ai
    if _khong_dau(y):                         # gõ không dấu
        x = re.sub(r'\s*\(.*$', '', K['KY']); return x if x and re.search(r'(?<!\w)ky(?!\w)', y) and kd(x) in kd(y) else ''
    ky = re.sub(r'\s*,?\s+ký(?:\s+thay.*)?$|,\s+ký\s+thay.*$', '', D.ky_theo_cau(L))
    if len(ky.split()) > 8: ky = '' if K['KY'] and _co_o_de(re.sub(r'\s*\(.*$', '', K['KY']), ' '.join(L)) else re.sub(r'^.*,\s*', '', ky)      # câu dài, mẫu câu lấy cả đoạn trước: tin ô mô hình điền
    if not ky and L and K['KY'] and _co_o_de(re.sub(r'\s*\(.*$', '', K['KY']), ' '.join(L)): ky = re.sub(r'\s*\(.*$', '', K['KY'])
    return ky


def _vi_tri(y):
    """→ hàm cho biết một dòng của bản sắp nằm ở chữ thứ mấy trong đề (cửa sổ có nhiều cặp chữ liền nhau trùng nhất), None nếu không rõ."""
    chu = lambda s: [z.lower() for z in re.findall(r'[\wÀ-ỹ]+', _mo(s))]; w = chu(y); Y = {}
    for i, c in enumerate(zip(w, w[1:])): Y.setdefault(c, []).append(i)
    def f(x):
        q = chu(x); C = {c for c in zip(q, q[1:])}; vt = sorted(i for c in C for i in Y.get(c, [])); L = len(q) + 6
        if not vt: return None
        dem = [(sum(a <= j <= a + L for j in vt), -a) for a in vt]; n, a = max(dem); return -a if n >= max(1, .25 * len(C)) else None
    return f


def D_CO_VIEC(t):
    import doc_de as D
    return bool(D._CO_VIEC.search(t)) or any(h.search(t) for h in _HANH_VI) or bool(re.match(r'\W*(?:(?:Các\s+)?[Bb]ộ|B[A-ZĐ]{2,}|UBND|Ủy|Sở|Chủ\s+tịch|Tỉnh|VPCP|Văn\s+phòng|Cả\s+hệ|Toàn)(?![a-zà-ỹ])', t))
def _them_gan(K, muc, t, P):
    """Đặt ý bị sót cạnh ý đứng ngay trước nó trong đề."""
    if muc == 'V' and re.match(r'\W*(?:Cuối|Sau)\s+cùng(?![\wÀ-ỹ])', t, re.I): K['V'].append((0, t)); return      # "cuối cùng là quán triệt …": việc chung, đứng riêng ở cuối
    if not _THU_TU_DAN.search(' '.join(P)):                                          # đề không dặn đảo thứ tự: đặt theo đúng chỗ của nó trong đề
        f = _vi_tri(' '.join(P)); a = f(t); L = [(f(x[1] if muc == 'V' else x)) for x in K[muc]]; co = [z for z in L if z is not None]
        if a is not None and len(co) >= 1 and len(co) >= .7 * len(L) and sum(p > q for p, q in zip(co, co[1:])) <= .2 * len(co):
            i = max((j for j, z in enumerate(L) if z is not None and z <= a), key=lambda j: L[j], default=-1)
            if muc != 'V': K[muc].insert(i + 1, t); return
            for j, (c, x) in enumerate(K['V']):                                      # câu sót chính là đề mục đã có, nhưng đủ ý hơn
                if c == 0 and x.endswith(':') and len(tieng(x)) >= 4 and _phu(tieng(x), [tieng(t)]) >= .75: K['V'][j] = (0, t.rstrip(' .;:') + ':'); return
            if i < 0 and not D_CO_VIEC(t): K['B'].append(t); return                  # đứng trước mọi việc giao và không phải việc: là bối cảnh
            if i < 0: K['V'].insert(0, (0, t)); return
            c, x = K['V'][i]; ke = K['V'][i + 1][0] if i + 1 < len(K['V']) else 0
            if c == 0 and x.endswith(':') and ke:                                    # nằm giữa đề mục và việc đầu tiên của nó
                if _phu(tieng(x), [tieng(t)]) >= .75: K['V'][i] = (0, t.rstrip(' .;:') + ':'); return
                K['V'].insert(i + 1, (1, t)); return
            dau_ = re.match(r'\W*(?:(?:Các\s+)?[Bb]ộ|B[A-ZĐ]{2,}|UBND|Ủy\s+ban|Chủ\s+tịch|CT\s|Sở|Ngân\s+hàng|NHNN|VPCP|Văn\s+phòng)(?![a-zà-ỹ])[^,.;]{0,60}(?::|\s(?:chủ\s+trì|phối\s+hợp|báo\s+cáo|rà|kiểm|có\s+trách|phải|sớm|khẩn))', t)
            K['V'].insert(i + 1, (0 if dau_ and not ke else c, t)); return
    tr = _gon(' '.join(P)); vt = tr.find(_gon(t)[:40]); truoc = tr[max(0, vt - 160):vt] if vt > 0 else ''; w = tieng(truoc); L = [x for _, x in K['V']] if muc == 'V' else K[muc]
    i = max(range(len(L)), key=lambda i: len(tieng(L[i]) & w) / max(1, len(tieng(L[i]))), default=-1) if w else -1; i = i if i >= 0 and len(tieng(L[i]) & w) >= .3 * min(len(w), len(tieng(L[i]))) else len(L) - 1
    if vt <= 0: i = len(L) - 1
    elif i == len(L) - 1 and L and len(tieng(L[i]) & w) < .3 * min(len(w) or 1, len(tieng(L[i])) or 1):      # câu trước nó là lời dặn: đặt ngay trước dòng ứng với câu đứng sau nó
        s = tieng(tr[vt + len(_gon(t)):vt + len(_gon(t)) + 160]); j = max(range(len(L)), key=lambda j: len(tieng(L[j]) & s) / max(1, len(tieng(L[j]))))
        if len(tieng(L[j]) & s) >= .4 * min(len(s) or 1, len(tieng(L[j])) or 1): i = j - 1
    if muc == 'V':
        c = K['V'][i][0] if i >= 0 else 0
        if i >= 0 and c == 0 and K['V'][i][1].endswith(':'):                          # khớp với đề mục: đặt sau cả nhóm, không chen vào giữa đề mục và việc dưới nó
            if _phu(tieng(K['V'][i][1]), [tieng(t)]) >= .75: K['V'][i] = (0, t.rstrip(' .;:') + ':'); return      # câu sót chính là đề mục ấy, nhưng đủ ý hơn
            while i + 1 < len(K['V']) and K['V'][i + 1][0]: i += 1
        K['V'].insert(i + 1, (c, t))
    else: K[muc].insert(i + 1, t)


_BO_CUC = re.compile(r'\W*(?:Cả\s+)?(?:Khoản|Mục|Phần|Đoạn|Ý|Câu|Ngăn|Gạch|Điểm|K)\s*(?:thứ\s+)?(?:\d{1,2}|[a-zđ]|nhất|một|hai|ba|bốn|năm|đầu|cuối|này)(?![\wÀ-ỹ])', re.I)
def thua(t, K):
    """Câu "sót" mà không có gì mới cho người nhận: nhắc lại nơi gửi, nói về bố cục bản đang soạn ("Khoản 1 giao cả ba nơi"), tên người trong phòng giao việc."""
    w = tieng(t); GN = tieng(' '.join([*K['GUI'], *K['NHAN']])) | {'kinh', 'gui', 'dien', 'cho', 'noi', 'nhan', 'them', 'bo', 'truong', 'chu', 'tich', 'cac', 'va', 'cung', 'tat', 'ca', 've', 'thong', 'nhat', 'co', 'biet', 'thuc', 'hien', 'tinh', 'thanh', 'pho'}
    if K['GUI'] + K['NHAN'] and len(w & GN) >= .8 * len(w) and not so(t) and (re.search(r'(?<![\wÀ-ỹ])(?:gửi|điện|nơi\s+nhận)(?![\wÀ-ỹ])', t, re.I) or len(w & tieng(' '.join([*K['GUI'], *K['NHAN']]))) >= .6 * len(w)): return True
    if _BO_CUC.match(t) and (len(t.split()) <= 9 or len(t.split()) <= 14 and re.search(r'(?<![\wÀ-ỹ])(?:chỉ\s+giao|giao\s+(?:cho\s+)?(?:cả|hai|ba|một)|dành\s+cho|không\s+có|chia)(?![\wÀ-ỹ])', t)) and not so(re.sub(r'^\W*\S+\s*(?:thứ\s+)?\S+', '', t)): return True
    if re.match(r'\W*(?:Không\s+phải|Đâu\s+phải)\s[^.;]{0,40}$', t): return True
    return bool(re.match(r'\W*(?:(?:Chuyển|Giao)\s+)?(?:Vụ|Phòng|[Cc]huyên\s+viên|(?:đ/c|đồng\s+chí)\s+(?:chuyên\s+viên|Phó\s+Vụ))\s[^.;]{0,60}(?:soạn|dự\s+thảo|thảo|làm\s+công\s+văn)', t)) or bool(re.match(r'\W*(?:(?:Phó\s+)?(?:Vụ|Trưởng|Cục)\s+(?:trưởng|phòng)|Văn\s+thư)\s*:', t))


def don(K, y, loai, cq):
    """Việc nội bộ của cơ quan soạn lẫn vào phần giao việc; câu bối cảnh lặp lại việc giao; lời chia buồn đứng sau câu "yêu cầu"; hạn còn để trống nằm ở lời dặn."""
    import doc_de as D
    ra = []
    if 'Văn phòng Chính phủ' in cq:                                                  # "1. Vụ ĐMDN: a) Dự thảo công văn …": việc trong nhà
        V = []; bo = False
        for c, x in K['V']:
            if c == 0: bo = bool(re.match(r'\W*(?:Vụ|Phòng|Cục)\s+[A-ZĐ]{2,8}(?:\s*[:,]|\s+(?:soạn|dự\s+thảo|làm|trình|theo\s+dõi))|\W*(?:Trưởng\s+phòng|(?:Phó\s+)?Vụ\s+trưởng|Chuyên\s+viên)(?![\wÀ-ỹ])', x))
            if bo: K['D'].append(x); ra.append(('noi_bo', x))
            else: V.append((c, x))
        K['V'] = V; K['B'] = [z for x in K['B'] if (z := re.sub(r'^\W*Chuyển\s+(?:Vụ|Phòng|Cục)\s+[^.;]{2,30}[.;]\s*', '', x)).strip()]
    TV = [tieng(' '.join(n)) for n in _nhom(K['V'])]
    for x in list(K['B']):                                                           # "TTg yêu cầu Chủ tịch tỉnh …: kiểm tra, xác minh" đã nằm ở phần giao việc
        if re.match(r'\W*(?:TTg|PTTg|(?:Phó\s+)?Thủ\s+tướng(?:\s+Chính\s+phủ)?)\s+(?:yêu\s+cầu|giao|chỉ\s+đạo|đề\s+nghị)\s', x) and _phu(tieng(re.sub(r'^\W*(?:TTg|PTTg|(?:Phó\s+)?Thủ\s+tướng(?:\s+Chính\s+phủ)?)\s+\S+\s+\S+', '', x)), TV) >= .6: K['B'].remove(x); ra.append(('lap', x)); K['YKIEN'] = K['YKIEN'] or re.match(r'\W*(TTg|PTTg|(?:Phó\s+)?Thủ\s+tướng(?:\s+Chính\s+phủ)?)', x)[1]
    if loai == 'Công điện':                                                          # lời thăm hỏi của Thủ tướng đứng trước câu "yêu cầu"
        for j, (c, x) in enumerate(list(K['V'])[:2]):
            if c == 0 and _HANH_VI[0].search(x) and re.match(r'\W*(?:Một\s+|1\s+)?(?:TTg|PTTg|(?:Phó\s+)?Thủ\s+tướng|Thay\s+mặt)', x) and not (j + 1 < len(K['V']) and K['V'][j + 1][0] and x.endswith(':')): K['V'].remove((c, x)); K['B'].append(x); ra.append(('chia_buon', x)); break
    KC = lambda x: re.sub(r'\s*,?\s*(?:nhưng\s+|mà\s+)?(?:phải\s+|nhớ\s+|cần\s+)?(?:kèm|thêm|có)\s+(?:mấy\s+|cụm\s+|đủ\s+)?(?:chữ|từ|cụm\s+từ)\s+["“]?((?:nếu|trong|theo|khi|sau)[^"”.;,]{3,40})["”]?', r', \1', x); K['V'] = [(c, KC(x)) for c, x in K['V']]
    HT = re.compile(r'(?:báo\s+cáo|trình|gửi|hoàn\s+thành|xong|ban\s+hành)(?![\wÀ-ỹ])[^.;:\n]{0,70}?(?:trước|chậm\s+nhất|muộn\s+nhất)\s+(?:là\s+)?(?:\d{1,2}\s*(?:giờ|h)\s+)?(?:ngày\s+)?(?:…|\.{2,})[./…]*', re.I); nd = ' '.join([*K['B'], *K['X'], *(x for _, x in K['V'])]); DS = [_gon(p['t']) for p in D.cat(y)]
    if not re.search(r'(?:trước|chậm\s+nhất|muộn\s+nhất)\s+(?:là\s+)?(?:\d{1,2}\s*(?:giờ|h)\s+)?(?:ngày\s+)?(?:…|\.{2,})', nd):
        for t in DS:                                                                 # "Hạn: trình CP trước ngày …/…/…": chưa có ngày nhưng việc và hạn vẫn phải có
            if (g := HT.search(t)) and not re.match(r'\W*(?:Không|Chưa)\s+có\s+hạn', t, re.I):
                v = _gon(g[0]).rstrip(' .…/') + ' …'; v = re.sub(r'^gửi\s+(?=báo\s+cáo)', '', v); _them_gan(K, 'V', v[:1].upper() + v[1:] + ' (chưa có ngày).', DS); K['D'] = [z for z in K['D'] if _gon(z) != t]; ra.append(('han', v)); break
    KP = [x for k in ('B', 'X') for x in K[k]] + [x for _, x in K['V']]
    for i in range(len(K['V']) - 1, -1, -1):                                         # "Nhắc lại việc tuyên truyền ấy trong một đoạn ngắn, để người đọc biết …": lời dặn, ý thì câu khác đã có
        c, x = K['V'][i]; loi = re.split(r'\s*,?\s+(?:trong|bằng)\s+(?:một|\d)\s+(?:đoạn|câu)(?![\wÀ-ỹ])|\s*,?\s+để\s+người\s+đọc(?![\wÀ-ỹ])', x)[0]
        if loi != x and not (i + 1 < len(K['V']) and K['V'][i + 1][0] > c):
            if _phu(tieng(re.sub(r'^\W*(?:Nhắc|Nêu|Nói)\s+lại\s+', '', loi)), [set().union(*(tieng(z) for z in KP if z != x))]) >= .6 and not so(loi) - so(' '.join(z for z in KP if z != x)): K['V'].pop(i); K['D'].append(x)
            else: K['V'][i] = (c, loi.rstrip(' .;,') + '.')
            ra.append(('dan', x))
    if g := re.search(r'(?:…|\.{2,})\s*/\s*(?:…|\.{2,})\s*/\s*(?:…|\.{2,})', y): K['V'] = [(c, re.sub(r'(?<![\wÀ-ỹ])(ngày)\s+(?:trên|ấy|đó)(?![\wÀ-ỹ])', r'\1 …/…/…', x)) for c, x in K['V']]      # "muộn nhất là ngày trên", ngày ấy đề để trống
    minh = lambda x: (lambda x: re.sub(r'\s*,?\s*(?:nên\s+)?cộng\s+(?:lại\s+)?không\s+khớp[^.;,]*|\s*,\s*để\s+dấu\s+["“][.…]+["”][^.;]*', '', x))((lambda x: re.sub(r'(?<![\wÀ-ỹ])(VPCP|Văn\s+phòng(?:\s+Chính\s+phủ)?|Cục|Sở|Vụ|tỉnh|cơ\s+quan)\s+mình(?![\wÀ-ỹ])', r'\1', re.sub(r'\s*,?\s*(?:số\s+(?:(?:và|với|voi|,)\s*)?)?ngày\s+(?:thì\s+|(?:a|anh|chị|em|mình)\s+)?(?:để\s+(?:ba\s+chấm|trống|dấu\s+chấm)|chưa\s+(?:có|tra\s+được|rõ))(?=[);.,]|$)|\s*,?\s*(?:e|em|anh)\s+(?:để|chừa)\s+(?:(?:đó|trống|chỗ|lại|ra)(?![\wÀ-ỹ])|["“]?(?:\.{2,}|…)["”]?)(?=\W|$)', '', x)))(re.sub(r'\s*\(\s*(?:cũng\s+)?(?:số|ngày)\s*(?:,|và|với)\s*(?:số|ngày)(?![\wÀ-ỹ])[^)]*(?:trống|chấm|chưa|chừa)[^)]*\)', '', x)))
    K['HOP'] = {k: minh(x) for k, x in K['HOP'].items()}; K['B'], K['X'], K['V'] = [re.sub(r'(?<![\wÀ-ỹ])(?:đã\s+)?(?:ờ|à|ừm|ừ)\s+(?=[a-zà-ỹđ])', '', minh(x)) for x in K['B']], [minh(x) for x in K['X']], [(c, minh(x)) for c, x in K['V']]
    return ra


def theo_so_ngoac(K, y):
    """"Xếp lại đúng số mục trong ngoặc vuông": mỗi ý trong đề mang sẵn số [1], [10b]. Phần mềm tìm số của từng việc rồi xếp, gắn tên nơi làm vào từng việc."""
    SO = []; chu_ = ''
    for z in y.split('\n'):
        g = re.match(r'\s*[-*]?\s*[\[(](\d{1,2})([a-zđ]?)[\])]\s*(\S.*)$', z)
        if g: SO.append((int(g[1]), g[2] or '', _gon(g[3]), chu_))
        elif z.strip(): chu_ = _gon(z).rstrip(' :') if len(z.split()) <= 7 and not re.search(r'[.;]\s*$', z) else ''
    if not SO:                                                                       # đề ghi rõ "Khoản 1: … Khoản 2: …" mà bản sắp gom theo cơ quan, đảo thứ tự khoản
        SO = [(int(g[1]), '', _gon(g[2]), '') for z in y.split('\n') if (g := re.match(r'\s*[-+•*]?\s*(?:Khoản|KHOẢN)\s+(\d)\s*[:.]\s*(\S.{20,})$', z))]
        if [z[0] for z in SO] != list(range(1, len(SO) + 1)) or len(SO) < 2: return False
        f_ = _vi_tri(y); vt_ = [p for _, x in K['V'] if not x.endswith(':') and (p := f_(x)) is not None]
        if vt_ == sorted(vt_): return False
    elif len(SO) < 4 or not re.search(r'(?:số\s+mục|số\s+trong\s+ngoặc|đúng\s+số|theo\s+số|đúng\s+thứ\s+tự\s+số)', y, re.I) or [z[:2] for z in SO] == sorted(z[:2] for z in SO): return False
    T = [tieng(z[2]) for z in SO]; ra = []; nhom = ''
    for k in ('X', 'V'):
        for c, x in ([(0, z) for z in K['X']] if k == 'X' else K['V']):
            if c == 0 and x.rstrip().endswith(':') and len(x.split()) <= 8: nhom = x.rstrip(' :'); continue
            if c == 0: nhom = ''
            w = tieng(x); i = max(range(len(SO)), key=lambda i: len(w & T[i]) / max(1, len(w | T[i])))
            if len(w & T[i]) < .5 * min(len(w), len(T[i])): return False
            if (h_ := re.search(r'(?:Deadline|[Hh]ạn(?:\s+(?:chót|cuối))?)\s*:?\s*((?:báo\s+cáo\s+[^.;]{2,30}\s*:\s*)?(?:trong|trước|chậm\s+nhất)\s[^.;\n]{3,40})', SO[i][2])) and so(h_[1]) - so(x): x = x.rstrip(' .') + '. Hạn: ' + _gon(h_[1]) + '.'
            x = re.sub(r'(?<![\wÀ-ỹ])[Dd]eadline(?![\wÀ-ỹ])', 'Hạn', x); nhom_ = SO[i][3] or (nhom if c else '')
            noi = nhom_ if re.match(r'(?:Các\s+)?(?:Bộ|B[A-ZĐ]{1,}|Ban|Sở|UBND|Ủy\s+ban|Cục|Hội|HĐ|VPCP|Văn\s+phòng|Ngân\s+hàng|NHNN)(?![a-zà-ỹ])', nhom_) and not tieng(nhom_) <= tieng(' '.join(x.split()[:14])) else ''
            ra.append((SO[i][0], SO[i][1], len(ra), (noi + ': ' + (x[:1].lower() + x[1:] if not re.match(r'[A-ZĐ]{2}|(?:Bộ|Ban|Chính\s+phủ)\s', x) else x)) if noi else x, k))
    if len({z[:2] for z in ra}) < .7 * len(SO): return False
    ra.sort(key=lambda z: z[:3]); X = []; V = []; dem = {}
    for z in ra: dem[z[0]] = dem.get(z[0], 0) + 1
    for n, a, _, x, k in ra: (X if k == 'X' and not V else V).append(x if k == 'X' and not V else (0, x))
    K['X'], K['V'] = X, V; return True


_DUOI_SO = re.compile(r'(?:đuôi|ký\s+hiệu|số\s+hiệu|số\s+đuôi)\s+(?:là\s+)?([A-ZĐ][A-Za-zĐđ&]*(?:[-/][A-ZĐ][\w&Đ.]*)+)')
def can_cu_duoi(K, y, loai):
    """Văn bản đến mà đề chỉ cho biết đuôi ký hiệu ("tờ trình của tỉnh (đuôi TTr-UBND)"), số chưa có: vẫn là căn cứ phải nêu, dù người giao ghi nó ở phần "chưa có"."""
    import doc_de as D
    if loai == 'Thông báo': return []
    nd = ' '.join([*K['B'], *K['X'], *(x for _, x in K['V'])]); ra = []
    for p in D.cat(y):
        for g in _DUOI_SO.finditer(p['t']):
            if g[1] in nd: continue
            c = _gon(p['t']); m = re.search(r'(?:[Cc]ông\s+văn|[Vv]ăn\s+bản|[Tt]ờ\s+trình|[Bb]áo\s+cáo|b/c)(?![\wÀ-ỹ])', c)
            if not m or re.search(r'(?:cũng|trước\s+rồi|VPCP\s+đã)', c): continue
            co = re.match(r'\W*((?:Bộ|B[A-ZĐ]{2,}|UBND|Tỉnh|Sở|Ủy\s+ban|Tập\s+đoàn|Tổng)(?![a-zà-ỹ])[^,;]{0,40}?\s+(?:có|gửi|trình)\s)', c); v = c if co else c[m.start():]
            v = re.sub(r'\s*[,;.]\s*(?:nên\s+)?(?:[Ss]ố|[Nn]gày)(?![\wÀ-ỹ])[^;()]{0,60}?(?:chưa|để|chừa|bỏ|trống)(?![\wÀ-ỹ]).*$', '', v).strip(' .;,'); v = re.sub(r'^b/c(?=\s)', 'báo cáo', v)
            if _phu(tieng(v), [tieng(x) for x in K['B']]) >= .8: continue
            v = v[:1].upper() + v[1:] + '.' if co else 'Xét ' + v[:1].lower() + v[1:] + '.'; f_ = _vi_tri(y); a_ = f_(c); j_ = next((j for j, z in enumerate(K['B']) if a_ is not None and (b_ := f_(z)) is not None and b_ > a_), len(K['B'])); K['B'].insert(j_, v); K['D'] = [z for z in K['D'] if _gon(z).strip(' .') != c.strip(' .')]; ra.append(v); nd += ' ' + v
    return ra


def sua_ten_bo(K, goc):
    """Mô hình mở nhầm "NNMT" thành Bộ Nông nghiệp và Phát triển nông thôn, "BTCN" thành Bộ Tài chính, tự bịa tên Vụ: đối chiếu tên bộ, tên vụ ở phần dự họp, nơi gửi, nơi nhận với đề."""
    gm = kd(_mo(goc)); TB = [z for z in CY._TB.replace('\\', '').split('|') if len(z.split()) >= 2 and re.fullmatch(r'[\wÀ-ỹ ,-]+', z)]; doi = {}
    ca = kd(_mo(' '.join([*K['GUI'], *K['NHAN'], *K['HOP'].values()]))); la = [z for z in TB if kd(z) in ca and kd(z) not in gm]; mat = [z for z in TB if kd(z) in gm and kd(z) not in ca]
    for z in la:
        ung = [q for q in mat if kd(q).split()[0] == kd(z).split()[0]]
        if len(ung) == 1: doi[z] = ung[0]
    def f(x):
        for a, b in doi.items(): x = re.sub(re.escape(a), b, x, flags=re.I)
        return x
    for k in ('GUI', 'NHAN'): K[k] = [f(x) for x in K[k]]
    K['HOP'] = {k: f(x) for k, x in K['HOP'].items()}
    if 'BTCN' in goc and not re.search(r'bo tai chinh', gm): K['NHAN'] = ['BTCN' if re.fullmatch(r'\W*Bộ\s+Tài\s+chính\W*', x) else x for x in K['NHAN']]
    if re.search(r'(?<![\wÀ-ỹ])Vụ\s+[A-ZĐ]{1,2}(?:\.\d)?(?![a-zà-ỹ])|(?<![\wÀ-ỹ])Vụ\s+[A-ZĐ]{2,}', goc):      # đề ghi mã vụ ("Vụ TH, CN"): tên vụ mô hình tự mở là đoán, bỏ; mã vụ đã chép thẳng từ đề
        def bo_vu(x):
            q = re.split(r'(\s*[,;]\s*)', x); ra = []; trong = bia = False
            for i in range(0, len(q), 2):
                z = q[i]; v = re.search(r'(?:các\s+)?Vụ\s*:?\s+([^()]+)', z); trong = bool(v) or trong and not re.search(r'(?:Cục|Cổng|TGĐ|Tổng\s+Giám|Trợ\s+lý|Lưu|Bộ|UBND)', z, re.I); ten = v[1] if v else z if trong else ''; bia = bia and trong and not v
                if bia and re.fullmatch(r'\W*[A-ZĐ][A-ZĐ.\d]{0,6}\W*', z): continue
                if ten and re.search(r'[a-zà-ỹ]{2}', ten) and 'vu ' + kd(ten.strip(' ).')) not in gm:
                    bia = True
                    if z.count('(') > z.count(')') or z.count(')') > z.count('('): ra.append(re.sub(r'(?:các\s+)?Vụ\s*:?\s+[^()]+', '', z))
                    continue
                ra.append(z)
            return ', '.join(ra)
        K['NHAN'] = [z for x in K['NHAN'] if (z := bo_vu(x)).strip(' ,;()')]


def noi_o_dan(K, y):
    """"Mục 3, 4 dòng, cho các bộ, ngành, địa phương. Dùng CNTT nhiều hơn …": nơi làm việc nằm ở câu dặn bố cục đứng ngay trước việc."""
    import doc_de as D
    P = [_gon(p['t']) for p in D.cat(y)]; ra = []
    for a, b in zip(P, P[1:]):
        g = re.match(r'\W*(?:Mục|Phần|Khoản|Đoạn|K)\s*\d{1,2}(?![\d/])[^:;]{0,30}?(?<![\wÀ-ỹ])(?:cho|giao)\s+((?:các\s+|hai\s+|ba\s+)?(?:bộ|cơ\s+quan|địa\s+phương|tỉnh|UBND|sở|Bộ\s|B[A-ZĐ]{2,})[^.;:]{0,60}?)(?:\s*,\s*chia\s[^.;:]*)?\s*[.:]?$', a, re.I)
        if not g: continue
        j = max(range(len(K['V'])), key=lambda j: _phu(tieng(b), [tieng(K['V'][j][1])]), default=None)
        if j is None or _phu(tieng(b), [tieng(K['V'][j][1])]) < .6 or re.match(r'\W*(?:(?:Các\s+|Hai\s+)?[Bb]ộ|B[A-ZĐ]{2,}|UBND|Ủy|Sở|Tỉnh|Hà\s+Nội|HN)(?![a-zà-ỹ])', K['V'][j][1]): continue
        if K['V'][j][0] and any(tieng(g[1]) <= tieng(K['V'][q][1]) for q in range(j)): continue
        c, x = K['V'][j]; v = _gon(g[1]); K['V'][j] = (c, v[:1].upper() + v[1:] + ': ' + (x if re.match(r'[A-ZĐ]{2}', x) else x[:1].lower() + x[1:])); ra.append(v)
    return ra


def ten_du(K, y):
    """"NQ 68 viết đủ là Nghị quyết số 68-NQ/TW": thay ngay trong nội dung, khỏi trông vào bước viết."""
    ra = []
    for g in re.finditer(r'((?:[A-ZĐ][\wĐ&]*|Nghị\s+quyết|Đề\s+án|Chỉ\s+thị|Kết\s+luận)(?:\s+\d{1,4})?)\s+(?:viết|ghi)\s+đủ\s+là\s+([^.;\n]{5,160})', y):
        a, b = _gon(g[1]), _gon(g[2]).strip(' "“”'); n = re.search(r'\d+$', a); dau = a[:n.start()].strip() if n else a; ten = _VB_TAT.get(dau) or _mo(dau)
        rx = r'(?<![\wÀ-ỹ])(?:' + '|'.join(re.escape(z).replace('\\ ', r'\s+') for z in {dau, ten, ten[:1].upper() + ten[1:]}) + ')' + (r'\s+(?:số\s+)?' + n[0] if n else '') + r'(?![\wÀ-ỹ/-])'
        f = lambda x: x if b in x else re.sub(rx, lambda m: b, x)
        K['B'], K['X'], K['V'] = [f(x) for x in K['B']], [f(x) for x in K['X']], [(c, f(x)) for c, x in K['V']]; ra.append((a, b))
    return ra


def du_theo_nhan(K, y):
    """"Lãnh đạo dự: …" và "Cử đại diện dự: …" là hai mức khác nhau; mô hình hay gộp."""
    ld = re.search(r'(?m)^\W*Lãnh\s+đạo\s+(?:các\s+[^:\n]{0,30}\s+)?(?:đến\s+|đi\s+)?dự(?:\s+họp)?\s*:\s*(.+)$', y); dd = re.search(r'(?m)^\W*(?:Cử\s+)?[Đđ]ại\s+diện\s+(?:dự(?:\s+họp)?)?\s*:\s*(.+)$', y)
    if ld and dd and not (re.search(r'lãnh\s+đạo', K['HOP'].get('DU', ''), re.I) and re.search(r'đại\s+diện', K['HOP'].get('DU', ''), re.I)): K['HOP']['DU'] = 'lãnh đạo ' + _gon(ld[1]).strip(' .;') + '; đại diện ' + _gon(dd[1]).strip(' .;')


def ten_muc(K, y):
    """"Khung là: câu mở; mục 1 hoạt động của lãnh đạo; mục 2 văn bản đã ban hành": đề mục "THAY MỤC 1:" lấy tên ở câu tả khung."""
    T = {g[1]: _gon(g[2]) for g in re.finditer(r'(?<![\wÀ-ỹ])mục\s+(\d)\s+(?:là\s+|nói\s+(?:về\s+)?|về\s+)?([a-zà-ỹđ][^;.:\n,]{5,70})(?=[;.\n]|$)', y)}
    if len(T) < 2: return
    for j, (c, x) in enumerate(K['V']):
        g = re.fullmatch(r'\W*(?:THAY\s+|Thay\s+)?(?:MỤC|Mục)\s+(\d)\W*', x)
        if g and g[1] in T: K['V'][j] = (c, T[g[1]][:1].upper() + T[g[1]][1:] + ':')


def khong_mat(K, y, trich_yeu):
    """Câu nào của đề mà không còn thấy ở đâu trong bản sắp thì để ở phần lời dặn cho người soạn đọc: không câu nào biến mất lặng lẽ."""
    import doc_de as D
    KW = [tieng(x) for x in [*K['B'], *K['X'], *(x for _, x in K['V']), *K['D'], ' '.join([*K['GUI'], *K['NHAN'], K['KY'], K['YKIEN'], *K['HOP'].values(), trich_yeu])]]; them = []; CAP = lambda s: (lambda z: set(zip(z, z[1:])))([kd(c) for c in re.findall(r'[\wÀ-ỹ]+', _mo(s))]); CA = CAP(' | '.join([*K['B'], *K['X'], *(x for _, x in K['V']), *K['D'], *K['GUI'], *K['NHAN'], *K['HOP'].values(), trich_yeu]))
    for p in D.cat(y):
        t = _gon(p['t']); w = tieng(t)
        q = CAP(t); lac = len(q) >= 5 and len(q & CA) <= .4 * len(q)
        if len(w) >= 4 and _phu(w, KW) < .5 and len(w & set().union(*KW)) < .8 * len(w) or lac and _phu(w, KW) < .8: them.append(t); KW.append(w); CA |= q
    K['D'] += them; return them


def sap(sinh, y, loai, trich_yeu, cq='', y_mh=None, dan=()):
    """→ (K, đối chiếu) hoặc None. Bản sắp của mô hình sau khi phần mềm đối chiếu, hỏi lại chỗ sót, gọt lời dặn còn lẫn, sắp lại theo lời dặn thứ tự."""
    import doc_de as D
    K = doc_sap(sinh(hoi_sap(y_mh or y, loai, trich_yeu, cq), min(2400, 400 + int(len(y) * .9))))
    if not K: return None
    dan = [x for x in dan if _phu(tieng(x), [tieng(z) for z in K['D']]) < .8]
    P = [p['t'] for p in D.cat(y)]; goc = _gon(y + ' ' + trich_yeu); bo = []
    d0 = doi_chieu(K, y, trich_yeu); la = sorted({b for _, _, L in d0['them_bo'] for b in L})
    if la and len(la) == 1:                                                          # "BN" (Bắc Ninh) bị mở nhầm thành tên một bộ: trả lại chữ viết tắt của đề
        tat = ' '.join([*K['GUI'], *K['NHAN'], *K['HOP'].values(), *K['B'], *K['X'], *(x for _, x in K['V'])]); dau_ = ('b' + ''.join(z[0] for z in la[0].split())).upper(); mat = [w for w in dict.fromkeys(_TAT.findall(y)) if w not in _TAT.findall(tat) and dau_.startswith(kd(w).upper())]
        for k in ('GUI', 'NHAN', 'B', 'X', 'D', 'V'):                                 # "Bộ Nông nghiệp … (BN)": mô hình tự mở rồi ghi chữ gốc trong ngoặc
            g_ = lambda x: re.sub(r'Bộ\s+(?:' + CY._TB + r')\s*\(([A-ZĐ&]{2,8})\)', lambda m: m[1] if cac_bo(m[0]) & set(la) else m[0], x); n_ = [g_(x if k != 'V' else x[1]) for x in K[k]]
            if any(m_ != (x if k != 'V' else x[1]) for m_, x in zip(n_, K[k])): w_ = {w for a_, b_ in zip(n_, K[k]) for w in _TAT.findall(a_) if w not in _TAT.findall(re.sub(r'\([^)]*\)', '', b_ if k != 'V' else b_[1]))}; mat = sorted({w for w in w_ if dau_.startswith(kd(w).upper())}) or mat; K[k] = n_ if k != 'V' else [(c, x) for (c, _), x in zip(K[k], n_)]      # noqa
        if len(mat) == 1:
            TI = [z for z in D._tinh_that() if ''.join(w[0] for w in kd(z).split()).upper() == mat[0]]; mat = [TI[0] if len(TI) == 1 else mat[0]]
            f = lambda x: _BO.sub(lambda m: mat[0] if kd(m[1]) == la[0] else m[0], x) if kd(la[0]) in kd(x) else x
            for k in ('GUI', 'NHAN', 'B', 'X', 'D'): K[k] = [f(x) for x in K[k]]
            K['V'] = [(c, f(x)) for c, x in K['V']]; bo.append(('*', la[0], mat[0]))
            if TI and len(TI) == 1:
                f3 = lambda x: re.sub(r'(?<![\w&/-])' + ''.join(w[0] for w in kd(TI[0]).split()).upper() + r'(?![\w&/-])', TI[0], x)
                for k in ('GUI', 'NHAN', 'B', 'X'): K[k] = [f3(x) for x in K[k]]
                K['V'] = [(c, f3(x)) for c, x in K['V']]
    def gan(x, ngan=False):
        w = tieng(x); V = [v for p in P for v in [p] + (_ve(p) if len(_ve(p)) > 1 else [])]; t = max(V, key=lambda p: (len(w & tieng(p)) / max(1, len(w | tieng(p)))), default=''); return t if t and len(w & tieng(t)) >= .5 * (min(len(w), len(tieng(t))) if ngan else len(w)) else ''
    def thay(m, x, t):
        bo.append((m, x, t))
        if m == 'V': K['V'] = [(c, t if z == x else z) for c, z in K['V'] if z != x or t]
        else: K[m] = [t if z == x else z for z in K[m] if z != x or t]
    tat_K = _TAT.findall(' '.join([*K['B'], *K['X'], *(x for _, x in K['V']), *K['GUI'], *K['NHAN']])); dau_chu = lambda s: ''.join(z[0] for z in kd(s).split()).upper()
    ca_K = ' '.join([*K['B'], *K['X'], *(x for _, x in K['V']), *K['GUI'], *K['NHAN']]); cum_K = dau_chu(re.sub(r'[^\wÀ-ỹ\s]', ' ', _mo(ca_K)))
    XC = re.compile(r'(?<![\w/])[a-zđ]{1,3}/[a-zà-ỹđ]{2,}(?![\w/])')
    def chep(x):
        """Một câu của bản sắp: chữ viết tắt trong câu gốc bị mở sai thì trả lại câu gốc."""
        p = gan(x, True); xm = _mo(x)
        if not p: return x
        cum = dau_chu(re.sub(r'[^\wÀ-ỹ\s]', ' ', xm)); cum2 = dau_chu(re.sub(r'[^\wÀ-ỹ\s]|(?<![\wÀ-ỹ])(?:và|về|của|các)(?![\wÀ-ỹ])', ' ', xm))
        p_ = _mo(_TAT.sub('|', p)); cp1 = dau_chu(re.sub(r'[^\wÀ-ỹ\s]', ' ', p_)); cp2 = dau_chu(re.sub(r'[^\wÀ-ỹ\s]|(?<![\wÀ-ỹ])(?:và|về|của|các)(?![\wÀ-ỹ])', ' ', p_)); cv = lambda w: kd(w).replace('&', '').upper()
        mat = [w for w in _TAT.findall(p) if w not in x and w not in tat_K and not (w in _VB_TAT and tieng(_VB_TAT[w]) <= tieng(xm)) and not tieng(_mo(w)) <= tieng(xm) and not any(z.count(cv(w)) > q.count(cv(w)) for z, q in ((cum, cp1), (cum2, cp2)))]
        mat += [w for w in XC.findall(p) if w not in x and (e := chu_tat.mo(w)[0]) != w and '/' not in e and kd(e) not in kd(xm)]
        mat = [w for w in mat if not (w in CY.BO and tieng(CY.BO[w]) <= tieng(ca_K) or len(w) >= 3 and cv(w) in cum_K)]
        return p if mat and (len(tieng(x)) >= 6 or len(tieng(p) & tieng(x)) >= 3) and len(tieng(x)) <= 1.8 * len(tieng(p)) + 2 and len(tieng(p)) <= 1.6 * len(tieng(x)) + 2 and len(tieng(p) & tieng(x)) >= .5 * len(tieng(p)) else x
    for m, x in [(m, x) for m in ('B', 'X') for x in list(K[m])] + [('V', x) for _, x in list(K['V'])]:      # "đội TMĐT" bị viết thành "đội giá": chữ viết tắt không còn và cũng không có cụm nào ứng với nó → lấy lại câu của đề
        C_ = re.split(r'(?<=[.;])\s+(?=[' + HOA + r'])(?![^()]*\))', x); moi_x = [chep(c) for c in C_]
        if len(C_) > 1 and (nguyen := chep(x)) != x and len(tieng(x)) <= 1.3 * len(tieng(nguyen)): moi_x = [nguyen]
        if moi_x != C_: thay(m, x, ' '.join(moi_x))
    W = tieng(goc) | {kd(x) for x in re.findall(r'[\wÀ-ỹ]+', goc)}
    for m, x in [(m, x) for m in ('B', 'X') for x in list(K[m])] + [('V', x) for _, x in list(K['V'])]:      # "gây thiệt hại 4 người" cho "chết 4 người": vế có số mà quá nửa là chữ lạ thì lấy lại vế của đề có cùng số
        moi = x
        for v in re.split(r'(?<=[,;.])\s+', x):
            w = [kd(z) for z in re.findall(r'[^\W\d]+', v)]; s = so(v)
            if s and 2 <= len(w) <= 9 and sum(z not in W for z in w) >= max(2, .5 * len(w)):
                G = [g for p in P for g in re.split(r'\s*[,;.]\s+|[.;,]$', p) if g and s <= so(g) and len(g.split()) <= 14 and set(w) & {kd(z) for z in re.findall(r'[^\W\d]+', g)}]
                if len(G) == 1: moi = moi.replace(v, G[0].strip(' ,;.') + (v[-1] if v[-1] in ',;.' else ''))
        if moi != x: thay(m, x, moi)
    d = doi_chieu(K, y, trich_yeu)
    for m, x, _ in d['them_so'] + d['them_bo'] + [z for z in d['them_chu'] if z[2] > .5]: thay(m, x, gan(x))
    d = doi_chieu(K, y, trich_yeu) if bo else d
    tr_ = _gon(' '.join(P)); L = sorted((t for t in d['thieu'] + [t for t, _ in d['thieu_so']] if not la_dan(t) and not D._GIAO_SOAN.search(t) and not (loai == 'Thông báo' and re.search(r'chủ\s+trì|(?<![\wÀ-ỹ])(?:dự|có\s+mặt|họp)(?![\wÀ-ỹ])', t) and not re.search(r'phải|giao|yêu\s+cầu|đồng\s+ý', t) and so(t) <= so(' '.join(K['HOP'].values()) + ' ' + trich_yeu))), key=lambda t: tr_.find(_gon(t)[:40]))[:14]; d['hoi_lai'] = []; d['thua'] = [t for t in L if thua(t, K)]
    if sum(len(t.split()) for t in L) > max(60, .45 * len(y.split())): return None                                     # bản sắp bỏ quá nhiều: không tin
    if L:
        N = {int(a): b.upper() for a, b in re.findall(r'(?m)^\W*(\d{1,2})\s*[=:.)]\s*\W?([BVDHbvdh])(?![\wÀ-ỹ])', sinh(hoi_thieu(L, loai), 6 * len(L) + 20))}
        for i, t in enumerate(L, 1):
            n = N.get(i, 'D' if _DAN_RO(t) else 'V' if D._CO_VIEC.search(t) else 'B'); n = 'B' if n == 'V' and re.search(r'(?:đã\s+)?(?:cho|có)\s+ý\s+kiến\W*$', t) else n; d['hoi_lai'].append((n, t)); t = re.sub(r'\s*[;,]\s*(?:và\s+)?(?:chỉ\s+đạo|yêu\s+cầu|giao)$', '', re.sub(r'^\W*(?:\d+h\d+\]\s*)?', '', t).rstrip(' ,;:'))
            if n == 'D' and len(t.split()) >= 6 and not _NGHI.search(t) and not _DAN_RO(t) and not D._GIAO_SOAN.search(t) and loai != 'Thông báo' and any(p.get('cap') and _gon(p['t']) == t for p in D.cat(y)): n = 'B'; d['hoi_lai'][-1] = ('B*', t)      # nhánh con của sơ đồ
            if n == 'D' and len(t.split()) >= 8 and not _NGHI.search(t) and not _DAN_RO(t) and (_SH.search(t) or cac_bo(t) or D._CO_VIEC.search(t) or re.search(r'Quốc\s+hội|Chính\s+phủ|Thủ\s+tướng|UBND|(?<![\wÀ-ỹ])\d+/', t)): n = 'B'; d['hoi_lai'][-1] = ('B*', t)
            if n in 'BVH' and thua(t, K):
                d['hoi_lai'][-1] = ('thừa', t)
                if re.search(r'(?<![\wÀ-ỹ])(?:biết|thực\s+hiện|làm)(?![\wÀ-ỹ])', t): K['D'].append(t)      # câu kết: vẫn cho người soạn thấy
            elif n == 'V': _them_gan(K, 'V', t, P)
            elif n == 'B': _them_gan(K, 'X' if loai == 'Thông báo' else 'B', t, P)
            elif n == 'D' and (g := re.match(r'\W*(?:Làm\s+cùng|Cùng\s+làm|Phối\s+hợp|Nơi\s+phối\s+hợp|Bên\s+phối\s+hợp)\s*:\s*(.{4,})$', t, re.I)) and K['V']: K['V'].insert(1 if K['V'][0][0] == 0 and not K['V'][0][1].endswith(':') else 0, (0, 'Phối hợp với ' + g[1].strip(' .') + '.')); d['hoi_lai'][-1] = ('V*', t)      # đề có nhãn: "Làm cùng > Hiệp hội …"
            elif n == 'D' and not _NGHI.search(t) and not _DAN_RO(t) and re.match(r'\W*(?:(?:Cuối\s+cùng|Sau\s+cùng|Ngoài\s+ra|Rồi|Tiếp\s+theo)\s*,?\s*(?:là\s+|thì\s+)?)?(?:quán\s+triệt|phổ\s+biến|rà\s+soát|kiểm\s+tra|xử\s+lý|tổ\s+chức|báo\s+cáo|phối\s+hợp|tăng\s+cường|đôn\s+đốc|hướng\s+dẫn|bố\s+trí|thực\s+hiện|triển\s+khai|khắc\s+phục|hoàn\s+thiện|tuyên\s+truyền|bảo\s+đảm|chủ\s+động)\s', t, re.I): _them_gan(K, 'V', t, P); d['hoi_lai'][-1] = ('V*', t)      # "cuối cùng là quán triệt tới từng đơn vị": mở đầu bằng việc phải làm, không có dấu hiệu lời dặn
            elif n == 'D': K['D'].append(t)
        moi_ = {re.sub(r'^\W*(?:\d+h\d+\]\s*)?', '', t).rstrip(' ,;:') for t in L}
    for i in range(1, len(K['B'])):                                                  # "VPTW có Công văn 5394-CV/VPTW … Công văn này truyền đạt …": "này" là công văn vừa nêu, không phải bản đang soạn
        g = re.match(r'(Công\s+văn|Văn\s+bản|Tờ\s+trình|Báo\s+cáo|Thông\s+báo|Quyết\s+định)\s+(?:này|ấy|đó)(?=\s)', K['B'][i]); h = g and re.search(re.escape(g[1]) + r'\s+(?:số\s+)?(\d[\w/&.-]*)', K['B'][i - 1], re.I)
        if h: K['B'][i] = g[1] + ' ' + h[1] + K['B'][i][g.end():]
    n1 = lambda x: re.sub(r'(?<![\wÀ-ỹ])(sáng|trưa|chiều|tối|đêm)\s+nay\s*,?\s*(?=(?:ngày\s+)?\d{1,2}(?:/|\s+tháng))', r'\1 ', x)      # "chiều nay, 22 tháng 4"
    K['B'], K['X'], K['V'] = [n1(x) for x in K['B']], [n1(x) for x in K['X']], [(c, n1(x)) for c, x in K['V']]
    if g := re.search(r'(?:hôm\s+nay|(?:sáng|trưa|chiều|tối|đêm)\s+nay)\s*[(,]?\s*(?:ngày\s+)?(\d{1,2}/\d{1,2}/\d{4})', y, re.I):      # "Phát trong hôm nay 14/11/2020 … 7h sáng nay gần tâm cấp 14": ngày chỉ có ở lời dặn, nội dung nói "sáng nay"
        n_ = lambda x: re.sub(r'(?<![\wÀ-ỹ])(H|h)ôm\s+nay(?!\s*[(,]?\s*(?:ngày\s+)?\d)', lambda m: ('N' if m[1] == 'H' else 'n') + 'gày ' + g[1], re.sub(r'(?<![\wÀ-ỹ])(S|s|T|t|C|c|Đ|đ)(áng|rưa|hiều|ối|êm)\s+nay(?!\s*[(,]?\s*(?:ngày\s+)?\d)', lambda m: m[1] + m[2] + ' ' + g[1], re.sub(r'(?<![\wÀ-ỹ])[Hh]ôm\s+nay\s+(?=đến\s)', 'Từ ngày ' + g[1] + ' ', x)))
        K['B'], K['X'], K['V'] = [n_(x) for x in K['B']], [n_(x) for x in K['X']], [(c, n_(x)) for c, x in K['V']]
    f_ = lambda x: re.sub(r'^([^:;.]{3,60}?)\s*(?::|,|\s+thì)\s*(?:mình\s+)?dùng\s+chữ\s+["“]?đề\s+nghị["”]?\s*,?\s*(?=\S)', r'Đề nghị \1 ', x)      # "Tổng Liên đoàn Lao động: dùng chữ đề nghị, cùng Bộ …"
    K['V'] = [(c, f_(x)) for c, x in K['V']]; giu_ve(K, y)
    sua_ten_bo(K, goc); K['GUI'], K['NHAN'] = _ten_noi(K['GUI']), _ten_noi(K['NHAN'])
    K['NHAN'] = [z for x in K['NHAN'] if (z := re.sub(r'^(?:[Tt]rong\s+(?:nhà|VP|cơ\s+quan)|[Nn]ội\s+bộ|VPCP|Văn\s+phòng\s+Chính\s+phủ)\s*(?:thì|có|gồm|:)+\s*(?:có\s+)?', '', re.sub(r'(?<![\wÀ-ỹ])(?:một|1|hai|2)\s+(PTTg|Phó\s+Thủ\s+tướng(?:\s+Chính\s+phủ)?)(?:\s+khác)?(?:\s+dự\s+họp)?(?:\s*\(tên[^)]*\))?', r'\1', re.sub(r'((?:PTTg|Phó\s+Thủ\s+tướng)(?:\s+Chính\s+phủ)?)\s+cho\s+ý\s+kiến$', r'\1', x)))).strip()]
    K['GUI'] = [re.sub(r'^Chủ\s+tịch\s+(?=(?:tỉnh|thành\s+phố|TP\.?)\s)', 'Chủ tịch UBND ', x) if x not in goc or True else x for x in K['GUI']]; K['GUI'] = [re.sub(r'^Chủ\s+tịch\s+(.+)$', lambda g: 'Chủ tịch UBND ' + ('TP' if g[1].startswith('TP') else ('thành phố ' if g[1] in ('Hà Nội', 'Đà Nẵng', 'Hải Phòng', 'Cần Thơ', 'Huế') else 'tỉnh ') + g[1]) if g[1] in D._tinh_that() else g[0], x) for x in K['GUI']]
    if not K['GUI'] and loai != 'Thông báo' and K['NHAN']:                          # mô hình xếp nơi gửi chính vào nơi nhận: câu "gửi đến người đứng đầu: …" không phải câu nơi nhận
        for p in P:
            if re.search(r'(?:kính\s+gửi|gửi\s+(?:đến|tới|cho)|điện\s+(?:cho|tới))(?![\wÀ-ỹ])', p, re.I) and not re.search(r'nơi\s+nhận', p, re.I) and (GG := [x for x in K['NHAN'] if _phu(tieng(re.sub(r'\([^)]*\)', '', x)), [tieng(p)]) >= .8]) and len(GG) >= .6 * len(K['NHAN']): K['GUI'] = GG; K['NHAN'] = [x for x in K['NHAN'] if x not in GG]; break
    d['can_cu'] = can_cu_duoi(K, y, loai); d['dan_viec'] = dan_co_viec(K, loai, cq); d['don'] = don(K, y, loai, cq); d['noi_dan'] = noi_o_dan(K, y); ten_du(K, y); du_theo_nhan(K, y); ten_muc(K, y)
    d['got'] = got(sinh, K, moi_ if L else ()); d['vot'] = vot(sinh, K, y, P) + chia_buon(K, y); d['xep_lai'] = theo_so_ngoac(K, y) or xep_lai(sinh, K, y, loai)
    K['V'] = [(c, re.sub(r'^\W*(?:(?:BNV|Bộ\s+[^:;.]{2,30}?)\s+)?lập\s+bảng\s+(?:gửi\s+)?kèm\s+(?:theo\s+)?(?:CV|công\s+văn|thông\s+báo|TB)(?:\s+này)?\s*,?\s*(gồm\s+[^:]{2,40}?)?\s*:\s*$', lambda g: 'Bảng kèm theo công văn này' + (', ' + g[1] if g[1] else '') + ':', x, flags=re.I)) for c, x in K['V']]      # bảng là phần của bản đang soạn, không phải việc giao cho Bộ
    f = lambda x: _gon(re.sub(r'\s*!{1,}(?=\s|[.;,]|$)', '', re.sub(r'^Ý\s+(?=(?:phê\s+bình|khen|nhắc)\s*:)', '', re.sub(r'^(?:Mục|Ý|Phần)\s+(?:\d{1,2}|[a-zđ])\s*[:.,]\s*(?=\S)', '', re.sub(r'\s*\((?:mục|ý|phần)\s+\d{1,2}\)', '', x)))))
    for z in list(K['D']):                                                           # "Tên đủ của Đề án 06: "Phát triển …"": ghép vào chỗ nhắc đầu tiên
        g = re.search(r'Tên\s+(?:đầy\s+)?đủ\s+(?:của\s+)?([^:"“]{3,40}?)\s*(?::|là)\s*["“]([^"”]{10,250})["”]', z)
        if not g: continue
        dat = False
        for m_ in ('B', 'X', 'V'):
            for i, x in enumerate(K[m_]):
                x_ = x[1] if m_ == 'V' else x
                if dat or g[1] not in x_ or g[2] in x_: continue
                x_ = x_.replace(g[1], (re.match(r'\D*', g[1])[0].strip() + ' "' + g[2] + '" (' + g[1] + ')') if re.search(r'\d', g[1]) else g[1] + ' "' + g[2] + '"', 1); K[m_][i] = (x[0], x_) if m_ == 'V' else x_; dat = True
    KN = [i for i, (c, x) in enumerate(K['V']) if c == 0 and re.match(r'(?:KN|Kiến\s+nghị)\s*(?:số\s+)?\d+\s*[,:.–-]\s*\S', x) and not (i + 1 < len(K['V']) and K['V'][i + 1][0])]
    if len(KN) >= 2 and KN == list(range(KN[0], KN[0] + len(KN))):                   # "KN1, bệnh án điện tử: …": trả lời từng kiến nghị, gom dưới một đề mục
        tinh_ = re.search(r'(?<![\wÀ-ỹ])(tỉnh|thành\s+phố)\s+([' + HOA + r'][a-zà-ỹđ]+(?:\s+[' + HOA + r'][a-zà-ỹđ]+){0,2})', trich_yeu)
        K['V'] = K['V'][:KN[0]] + [(0, 'Về các kiến nghị' + (' của ' + tinh_[0] if tinh_ else '') + ':')] + [(1, K['V'][i][1]) for i in KN] + K['V'][KN[-1] + 1:]
    K['B'] = [re.sub(r'^(?:CV|Công\s+văn)\s+(triển\s+khai|thực\s+hiện)(?=\s)', lambda g: g[1][:1].upper() + g[1][1:], x) for x in K['B']]
    if re.search(r'(?<![\wÀ-ỹ])(?:mở\s+đầu|mở\s+bài|đầu\s+tiên|trước\s+hết)\s+nhắc(?![\wÀ-ỹ])', y, re.I): K['B'] = [re.sub(r'^Nhắc\s+(?:lại\s+)?(?:là\s+|rằng\s+)?(?=\S)', '', x) for x in K['B']]      # "Mở đầu nhắc Luật …"
    K['B'], K['X'] = [f(x) for x in K['B'] if f(x)], [f(x) for x in K['X'] if f(x)]; K['V'] = [(c, f(x)) for c, x in K['V'] if f(x)]
    f2 = lambda x: re.sub(r'(?<![\wÀ-ỹ])(?:(?:nêu|nói)\s+)?ở\s+\(\d\)', 'nêu trên', x); K['B'], K['X'], K['V'] = [f2(x) for x in K['B']], [f2(x) for x in K['X']], [(c, f2(x)) for c, x in K['V']]
    f2 = lambda x: re.sub(r'(?:đã\s+)?(?:nói|nêu)\s+ở\s+(?:điểm|mục|phần|ý)\s+(?:\d{1,2}|[a-zđ])(?![\wÀ-ỹ])\)?', 'nêu trên', x); K['B'], K['X'], K['V'] = [f2(x) for x in K['B']], [f2(x) for x in K['X']], [(c, f2(x)) for c, x in K['V']]
    while loai != 'Thông báo' and len(K['V']) > 1 and K['V'][0][0] == 0 and K['V'][1][0] == 0 and re.match(r'(?:Căn\s+cứ|Xét)(?:\s*:|\s+(?:đề\s+nghị|công\s+văn|văn\s+bản|tờ\s+trình|báo\s+cáo))', K['V'][0][1], re.I): K['B'].append(re.sub(r'^Căn\s+cứ\s*:\s*', '', K['V'].pop(0)[1]))
    for i in range(len(K['V']) - 1, 0, -1):                                          # "Phó Thủ tướng chốt ngay tại họp là trong ngày 09/01/2026": hạn của việc ngay trước
        g = re.fullmatch(r'(?:PTTg|TTg|(?:Phó\s+)?Thủ\s+tướng)(?:\s+[' + HOA + r'][a-zà-ỹ]+){0,4}\s+(?:chốt|ấn\s+định|cho\s+hạn|đặt\s+hạn)[^.;]{0,30}?((?:trong|trước|chậm\s+nhất|muộn\s+nhất)(?:\s+(?:là|ngày|tháng|vào|quý))*\s+[\d/IV]+)\W*', K['V'][i][1])
        if g and not K['V'][i - 1][1].endswith(':'): K['V'][i - 1] = (K['V'][i - 1][0], K['V'][i - 1][1].rstrip(' .;') + ' ' + g[1] + '.'); K['V'].pop(i)
    if K['V'] and K['V'][0][0] > 0: K['V'][0] = (0, K['V'][0][1])
    if not K['V'] and not K['X']: return None
    DM = [re.sub(r'^\W*(?:[A-ZĐ\d]{1,3}[.)/]\s*)?', '', z).strip(' :') for z in y.split('\n') if len(z.split()) <= 12 and re.search(r'(?:kiến\s+nghị|đề\s+xuất|đề\s+nghị|vướng\s+mắc|ý\s+kiến)\s+của\s', z, re.I)]
    for i, (c, x) in enumerate(K['V']):
        if c == 0 and x.endswith(':') and len(x.split()) <= 6 and i + 1 < len(K['V']) and K['V'][i + 1][0] and (z := [m for m in DM if tieng(x) and tieng(x) <= tieng(m)]): K['V'][i] = (0, z[0][:1].upper() + z[0][1:] + ':')
    K['KY'] = _nguoi_ky(K, y); K['YKIEN'] = K['YKIEN'] if _co_o_de(K['YKIEN'], goc) else ''
    if K['HOP'].get('BAO') and not _co_o_de(K['HOP']['BAO'], ' '.join(p for p in P if re.search(r'(?:báo\s+cáo|b/c)\s*:|(?<!nhất\strí\s)(?<!thống\snhất\s)(?:báo\s+cáo|b/c)(?!\s+(?:của|đã|này|số|\d|cho|lên|ngay|sớm|kết\s+quả|cấp|TTg|CP|Thủ\s+tướng|Chính\s+phủ|Đảng|Quốc\s+hội|lãnh\s+đạo|Bộ|PTTg))', p, re.I))): K['HOP'].pop('BAO')
    if K['HOP'].get('DU') and not re.search(r'(?<![\wÀ-ỹ])(?:[Dd]ự(?!\s+(?:phòng|địa|báo|án|thảo|trữ|toán|kiến|luật|nghị|đoán|tính))|[Tt]ham\s+dự|[Cc]ó\s+mặt|[Tt]hành\s+phần|[Dd]anh\s+sách\s+(?:họp|dự)|[Ll]ãnh\s+đạo\s+(?:dự|Bộ)|[Cc]ùng\s+đi|[Đđ]ầu\s+cầu|[Hh]ọp\s+với|[Cc]ó\s+(?:các\s+)?(?:lãnh\s+đạo|LĐ|đại\s+diện|Bộ\s+trưởng|BT|Thứ\s+trưởng|PTTg))(?![\wÀ-ỹ])', y) and not any(z in y and z not in K['YKIEN'] and not re.search(re.escape(z) + r'[^.;\n]{0,40}(?:chủ\s+trì|ký)', y) for z in re.findall(r'(?:[' + HOA + r'][a-zà-ỹđ]+\s+){2,3}[' + HOA + r'][a-zà-ỹđ]+', K['HOP']['DU']) if not re.match(r'(?:Bộ|Thủ|Phó|Ủy|Chủ|Văn|Ban)\s', z)): K['HOP'].pop('DU')      # đề không nói ai dự
    if K['HOP'].get('NGAY') and not re.search(r'\d{1,2}\s*(?:/|-|\.|\s+tháng\s+)\s*\d{1,2}', K['HOP']['NGAY']): K['HOP']['NGAY'] = ''      # "30/...": đề chỉ nói "hôm 30"
    if K['HOP'].get('DU'):                                                           # "TT Y tế Nguyễn Trường Sơn", "CT tỉnh Lê Ánh Dương"; "lãnh đạo Y tế, Tài chính" là hai bộ
        TB_ = '(?:' + CY._TB + ')'; z = re.sub(r'(?<![\wÀ-ỹ])TT\s+(?:Bộ\s+)?(' + TB_ + r')(?=\s+[' + HOA + r'])', r'Thứ trưởng Bộ \1', K['HOP']['DU']); z = re.sub(r'(?<![\wÀ-ỹ])BT\s+(?:Bộ\s+)?(' + TB_ + r')(?=\s+[' + HOA + r'])', r'Bộ trưởng Bộ \1', z); z = re.sub(r'(?<![\wÀ-ỹ])CT\s+(?=tỉnh(?:\s|$)|TP(?:\s|$)|thành\s+phố(?:\s|$))', 'Chủ tịch Ủy ban nhân dân ', z)
        K['HOP']['DU'] = re.sub(r'((?:^|[;,]\s*|\s)(?:đại\s+diện\s+)?(?:[Ll]ãnh\s+đạo|[Đđ]ại\s+diện|LĐ)\s+|[,;:]\s+|^)((?:' + TB_ + r')|[A-ZĐ&]{2,8})(?=\s*(?:[,;.)]|$|và\s))', lambda g: g[1] + 'Bộ ' + g[2] if re.fullmatch(r'Bộ\s+' + TB_, _mo('Bộ ' + g[2])) and not re.fullmatch(r'(?:V|U)[A-ZĐ]+P?', g[2] if g[2] in ('VPCP', 'VTV', 'VOV', 'UBND') else '') else g[0], z) if not re.search(r'(?<![\wÀ-ỹ])các\s+[Bb]ộ', z) else z
    if K['HOP'].get('DU'): K['HOP']['DU'] = re.sub(r'\s*\(((?:B|V|U|N)[A-ZĐ&]{2,8})\)', lambda g: g[0] if '(' + g[1] in y or not re.search(r'(?<![\wÀ-ỹ])' + re.escape(g[1]) + r'(?![\wÀ-ỹ])', y) else ', ' + g[1], K['HOP']['DU'])      # "VHTTDL với VPCP mình" bị chép thành "VHTTDL (VPCP)": hai cơ quan
    if K['HOP'].get('DU'):                                                           # người chủ trì không ghi lại ở phần dự
        q = [z for z in re.split(r'\s*[,;]\s*(?=(?:Phó\s+Thủ|PTTg|TTg|Thủ\s+tướng))|(?<=\))\s*[,;]\s*', K['HOP']['DU']) if z]; ct = lambda z: (n := re.search(r'(?:PTTg|TTg|Thủ\s+tướng(?:\s+Chính\s+phủ|\s+CP)?)\s+((?:[' + HOA + r'][a-zà-ỹđ]*\s*){2,4})', z)) and re.search(re.escape(n[1].strip()) + r'[^.;\n]{0,60}chủ\s+trì|chủ\s+trì[^.;\n]{0,40}' + re.escape(n[1].strip()), y)
        if len(q) > 1 and any(ct(z) for z in q): K['HOP']['DU'] = ', '.join(z for z in q if not ct(z))
    if K['HOP'].get('DU') and not K['HOP'].get('BAO'):
        g = re.search(r'(?:^|;\s*)([^;]{3,80}?)\s+(?:là\s+)?(?:(?:hai|ba)\s+bên\s+)?báo\s+cáo\s*$', K['HOP']['DU'])
        if g: K['HOP']['BAO'] = g[1]; K['HOP']['DU'] = K['HOP']['DU'][:g.start()].strip(' ;')
    TI_ = [z for z in list(D._tinh_that()) + ['Hồ Chí Minh']]; gm = _mo(goc) + ' ' + goc + (' Hà Nội' if re.search(r'(?<!\w)HN(?!\w)', goc) else '') + (' Hồ Chí Minh' if 'HCM' in goc else ''); la_tinh = lambda x: any(z in x and (kd(z) not in kd(gm) if _khong_dau(y) else z not in gm) and not re.search(r'(?<!\w)' + ''.join(w[0] for w in z.split()) + r'(?!\w)', goc) for z in TI_)      # tỉnh không có trong đề
    K['NHAN'], K['GUI'] = [x for x in K['NHAN'] if not la_tinh(x)], [x for x in K['GUI'] if not la_tinh(x)]
    K['NHAN'] = [x for x in K['NHAN'] if _co_o_de(re.sub(r'\s*\([^)]*\)', '', x), goc) or cac_bo(x) & cac_bo(goc) or len(tieng(_mo(x)) & (tieng(goc) | tieng(_mo(goc)))) >= .75 * len(tieng(_mo(x)))]
    if (g := re.search(r'(?:các|\d|hai|ba|bốn|năm|sáu|bảy|tám)\s+[Bb]ộ\s+(?:đã\s+)?dự(?:\s+họp)?(?![\wÀ-ỹ])', ' '.join(p for p in P if re.search(r'nơi\s+nhận|gửi', p, re.I)))): K['NHAN'] = [x for x in K['NHAN'] if not re.match(r'(?:Các\s+|\d\s+)?(?:Bộ|bộ|B[A-ZĐ]{2,})', x)] + [re.sub(r'\s+dự$', ' dự họp', _gon(g[0]))]
    if re.search(r'(?<![\wÀ-ỹ])[Bb]ộ\s+[^.;:\n]{0,60}?(?<![\wÀ-ỹ])TP(?=\s*(?:[,;.)]|và\s|$))', y, re.M): K['GUI'], K['NHAN'] = [['Bộ Tư pháp' if re.fullmatch(r'\W*(?:Thành\s+phố|TP)\W*', x) else x for x in K[k]] for k in ('GUI', 'NHAN')]      # "các Bộ TNMT, TP, TC"
    G = []
    for x in K['GUI']:                                                               # "Bộ trưởng 5 bộ (Tư pháp, Nội vụ)" → từng bộ
        g = re.fullmatch(r'((?:các\s+)?(?:Bộ\s+trưởng|BT)\s+)?(?:các\s+)?(?:\d+|hai|ba|bốn|năm|sáu|bảy)\s+[Bb]ộ\s*[(:]\s*(.+?)\)?', x, re.I); G += [(('Bộ trưởng ' if g[1] else '') + ('' if re.match(r'(?:Bộ|B[A-ZĐ]{2})', z) else 'Bộ ') + z) for z in re.split(r'\s*[,;]\s*(?!Thể\s+thao|Bản)', g[2]) if z] if g else [x]
    K['GUI'] = G; K['NHAN'] = [re.sub(r'^(tòa|toà)\s+soan(?![\wÀ-ỹ])', r'\1 soạn', x, flags=re.I) for x in K['NHAN']]; K['NHAN'] = [z for x in K['NHAN'] for z in (re.split(r'\s*,\s*(?=(?:[Đđ]ài|TTXVN|[Tt]hông\s+tấn|[Bb]áo|Bộ\s|UBND))', x))]
    if g := re.search(r'[Đđ]ồng\s+kính\s+gửi:?\s+([^.;(\n]{2,80}?)\s*[,(]?\s*(?:để\s+)?(?:báo\s+cáo|b/c)', y): z = _gon(g[1]); K['GUI'] = [q for q in K['GUI'] if kd(z) not in kd(q)] + [z + ' để báo cáo']; K['NHAN'] = [q for q in K['NHAN'] if kd(z) not in kd(q)]
    DG = ' '.join(_mo(re.sub(r'(?<![\wÀ-ỹ])BT\s+(?=(?:Bộ|B[A-ZĐ]{2,})(?![a-zà-ỹ]))', 'Bộ trưởng ', re.sub(r'(?<![\wÀ-ỹ])CT\s+(?=UBND)', 'Chủ tịch ', z))) for z in y.split('\n') if re.search(r'→|->|(?<![\wÀ-ỹ])(?:gửi|điện\s+tới|điện)(?![\wÀ-ỹ])', z, re.I) and not re.search(r'nơi\s+nhận', z, re.I))
    def chuc(x):                                                                     # "→ BT Bộ CA, CT UBND TP Hà Nội": mô hình bỏ mất chức danh người nhận
        z = _mo(x); g = re.fullmatch(r'(?:Bộ\s+(?:' + CY._TB + r')|(?:UBND|Ủy\s+ban\s+nhân\s+dân)\s+(?:tỉnh|thành\s+phố|TP)\s+.{3,30})', z)
        if not g or loai == 'Thông báo': return x
        c = 'Bộ trưởng' if z.startswith('Bộ') else 'Chủ tịch'; k = lambda s: re.sub(r'uy ban nhan dan', 'ubnd', re.sub(r'\btp\b', 'thanh pho', kd(s))); a, b = k(c + ' ' + z), k(DG); n = len(re.findall(re.escape(k(z)), b)); return c + ' ' + x if n and len(re.findall(re.escape(a), b)) == n else x
    if re.search(r'(?<![\wÀ-ỹ])BT\s*,\s*(?:Thủ\s+trưởng|TT)', y) and not re.search(r'(?<![\wÀ-ỹ])(?:BTC|TC|Tài\s+chính)(?![\wÀ-ỹ])', re.search(r'[^.\n]*(?<![\wÀ-ỹ])BT\s*,\s*(?:Thủ\s+trưởng|TT)[^.\n]*', y)[0]): K['GUI'] = ['Bộ trưởng' if _mo(x) in ('Bộ Tài chính', 'BT') else x for x in K['GUI']]      # "BT, Thủ trưởng CQ ngang bộ"
    K['GUI'] = [chuc(x) for x in K['GUI']]
    if loai != 'Thông báo' and re.search(r'(?:gửi|điện|→)[^.;\n]{0,40}(?:(?:Bộ\s+trưởng|(?<![\wÀ-ỹ])BT)\s+(?:các|\d+|hai|ba|bốn|năm|sáu|bảy|tám|những)\s+[Bb]ộ|(?:các|\d+|hai|ba|bốn|năm|sáu|bảy|tám|những)\s+(?:Bộ\s+trưởng|BT))(?![\wÀ-ỹ])', y, re.I): K['GUI'] = ['Bộ trưởng ' + x if re.fullmatch(r'Bộ\s+(?:' + CY._TB + ')', _mo(x)) else x for x in K['GUI']]      # "Kính gửi: Bộ trưởng 5 bộ và Chủ tịch …"
    if re.search(r'(?:nơi\s+nhận|gửi)[^\n.]{0,120}(?<![\wÀ-ỹ])hai\s+tỉnh(?![\wÀ-ỹ])', y, re.I):      # "Nơi nhận thêm … Tỉnh ủy và UBND hai tỉnh": mô hình chỉ ghi một tỉnh
        nd = ' '.join([*(x for _, x in K['V']), *K['B'], *K['X']]); T2_ = [z for z in D._tinh_that() if z not in ('Hà Nội', 'Đà Nẵng', 'Hải Phòng', 'Cần Thơ', 'Huế') and re.search(re.escape(z) + r'(?![\wÀ-ỹ])', nd)]
        def doi_tinh(x):
            co = [z for z in T2_ if z in x]; kh = [z for z in T2_ if z not in x]
            return x.replace(co[0], kh[0]) if len(co) == 1 == len(kh) else x
        if len(T2_) == 2: K['NHAN'] = list(dict.fromkeys(w for x in K['NHAN'] for w in (x, doi_tinh(x))))
    HB = [x for x in re.split(r'\s*[,;]\s*|\s+và\s+(?=Bộ|B[A-Z])', K['HOP'].get('BAO') or '') if re.fullmatch(r'Bộ\s+(?:' + CY._TB + ')', _mo(x))]; HB = HB if len(HB) == 2 else [x for x in K['GUI'] if re.fullmatch(r'Bộ\s+(?:' + CY._TB + ')', _mo(x))]
    if len(HB) == 2:                                                                 # "hoan nghênh hai bộ này": người đọc văn bản phải biết là hai bộ nào
        hb = lambda x: re.sub(r'(?<![\wÀ-ỹ])(?:cả\s+)?(?:hai|2)\s+[Bb]ộ(?:\s+(?:này|trên|nói\s+trên))?(?![\wÀ-ỹ]|\s*[:(]|\s+[' + HOA + r'])', lambda m: (', ' if re.match(r'\s+và\s', x[m.end():]) else ' và ').join(HB), x)
        K['B'], K['X'] = [hb(x) for x in K['B']], [hb(x) for x in K['X']]; K['V'] = [(c, hb(x)) for c, x in K['V']]
    if g := re.search(r'vẫn\s+(?:trong|thuộc|là)\s+(?:phần|mục)\s+(?:của\s+)?[^:.\n]{2,40}[:.]\s*([^\n]{10,})', y):      # "Xuống dòng thành đoạn riêng, vẫn trong phần của tỉnh: tiếp thu …"
        for j in range(1, len(K['V'])):
            c, x = K['V'][j]
            if c == 0 and not x.endswith(':') and not re.match(r'(?:Bộ|B[A-ZĐ]{2,}|UBND|Ủy|Các|Tỉnh|Sở|Chủ\s+tịch)(?![a-zà-ỹ])', x) and _phu(tieng(x), [tieng(g[1])]) >= .8 and K['V'][j - 1][0] == 1: K['V'][j] = (1, x); break
    for g in re.finditer(r'(?:^|[.\n])\s*[Vv]ẫn\s+(?:là\s+|ở\s+)?(?:K|[Kk]hoản|[Mm]ục|[Ýý]|[Pp]hần)\s*(\d)\s*[.:,]\s*([^\n]{10,})', y):      # "Vẫn K2. Kiểm tra, rà …": việc của khoản 2, mô hình tách thành mục riêng
        for j in range(1, len(K['V'])):
            c, x = K['V'][j]
            if c == 0 and not x.endswith(':') and _phu(tieng(x), [tieng(g[2])]) >= .8 and not re.match(r'(?:Bộ|B[A-ZĐ]{2,}|UBND|Ủy|Các|Tỉnh|Sở|Chủ\s+tịch)(?![a-zà-ỹ])', x) and (j + 1 >= len(K['V']) or K['V'][j + 1][0] == 0):
                if K['V'][j - 1][0] == 1: K['V'][j] = (1, x)
                elif ':' in K['V'][j - 1][1]: K['V'][j - 1] = (0, K['V'][j - 1][1].rstrip(' .;') + '; ' + x[:1].lower() + x[1:]); K['V'].pop(j)
                break
    if _khong_dau(y_mh or y): K['B'] = [re.sub(r'(?<![\wÀ-ỹ])trong(?=,\s+(?:phát\s+triển|chăm\s+sóc|bảo\s+vệ)\s+rừng)', 'trồng', x) for x in K['B']]
    if not K['KY']: K['D'] += [p.strip() for p in P if re.search(r'(?<![\wÀ-ỹ])(?:trình|để|do)\s+[^.;\n]{2,60}\s+ký(?![\wÀ-ỹ])', p) and len(p.split()) <= 40 and not any(re.search(r'(?<![\wÀ-ỹ])ký(?![\wÀ-ỹ])', x) for x in K['D'])][:1]      # "trình Lãnh đạo Chính phủ ký": chưa rõ ai thì vẫn nhắc người soạn
    K['D'] = list(dict.fromkeys(x if x in goc or not (t_ := gan(x, True)) or len(tieng(x) & tieng(t_)) < .75 * len(tieng(x)) else t_ for x in K['D'] if len(tieng(x) & W) >= .5 * len(tieng(x))))      # lời dặn hiện cho người soạn đúng chữ của người giao, không theo cách mô hình kể lại
    K['D'] += dan; K['DAN'] = dan; d['khong_mat'] = khong_mat(K, y, trich_yeu); d['thay'] = bo; return K, d


def du_noi_nhan(NHAN, GUI, y, loai):
    """Nơi nhận người giao kể ra thì phải đủ: đọc thẳng câu "Nơi nhận …" của đề, nơi nào chưa có trong danh sách của mô hình thì thêm."""
    import doc_de as D
    P = [_gon(p['t']) for p in D.cat(y)]; ra = list(NHAN); them = []; MA = []
    CAU = [t for t in P if re.search(r'(?<![\wÀ-ỹ])nơi\s+nhận(?![\wÀ-ỹ])|^\W*Gửi\s+(?:TTg|các|Thủ|PTTg)|ký\s+thay\s*,?\s+gửi\s+(?:TTg|các|Thủ|PTTg)|^\W*[Tt]rong\s+nhà\s+(?:thì|có)|^\W*[Tt]rợ\s+lý\s+(?:TTg|Thủ)', t, re.I)]
    LD = r'(?:các\s+)?(?:TTg|PTTg|BTCN|PCN)(?![\wÀ-ỹ])'
    CAU += [t for t in P if t not in CAU and len(re.findall(r'(?<![\wÀ-ỹ])(?:TTg|PTTg|BTCN|PCN|Vụ)(?![\wÀ-ỹ])', t)) >= 3 and re.match(r'\W*(?:(?:VPCP|Văn\s+phòng(?:\s+Chính\s+phủ)?|[Tt]rong\s+(?:nhà|VP))\s*(?:thì|có|gồm|:)?\s*)?' + LD, t) and t.count(',') + t.count(';') >= 3]      # câu trả lời xen: "TTg, PTTg cho ý kiến; các Bộ …; BTCN, một PCN …"
    dau_ = r'^(?:\W|(?:dưới\s+)?(?:phần\s+)?nơi\s+nhận|vẫn|nhớ|gồm|thêm|là|có|cả|rồi|thì|với|và|trong\s+(?:nhà|VP)|nội\s+bộ|gửi|còn|đủ|ngoài\s+hai\s+nơi\s+trên|xuống|mấy|(?:VPCP|Văn\s+phòng\s+Chính\s+phủ)\s*(?=:|có|gồm|thì))+(?=[\wÀ-ỹ])'
    co = kd(_mo(' ; '.join([*ra, *GUI]))); cot = ' ; '.join([*ra, *GUI])
    for t in CAU:
        t = re.sub(r'^.*?(?=(?:nơi\s+nhận))', '', t, flags=re.I) if re.search(r'nơi\s+nhận', t, re.I) else re.sub(r'^.*?ký\s+thay\s*,?\s+(?=gửi)', '', t); t = re.sub(r'\s*\((?:tên|theo|để|họ)[^)]*\)', '', t); vu = False
        for x in re.split(r'\s*[;,]\s*(?![^()]*\))', t):
            x = re.sub(dau_, '', x, flags=re.I).strip(' .:?'); x = re.sub(r'\s+(?:chưa|để\s+(?:b/c|biết|báo\s+cáo))$|\s+(?:dự\s+họp|cho\s+ý\s+kiến)$', '', x, flags=re.I); x = re.sub(r'^(?:một|1|hai|2)\s+(?=PCN|PTTg|Phó)', '', x, flags=re.I)
            if not x or len(x.split()) > 9 or la_dan(x) or re.search(r'(?<![\wÀ-ỹ])(?:ký|trang|đừng|không|như|trên|dưới|câu|lưu|báo\s+cho)(?![\wÀ-ỹ])', x, re.I): vu = False; continue
            g = re.match(r'(?:các\s+|mấy\s+)?Vụ\s+(.+)$', x, re.I); ma = re.fullmatch(r'[A-ZĐ][A-ZĐ]{0,6}|V\.[I\d]+', g[1] if g else x)
            if g: vu = True
            if ma and (g or vu):
                MA.append(ma[0]); continue
            if not g: vu = False
            z = kd(_mo(x)); 
            if x in ('BTCN', 'PCN', 'các PCN'):
                if not re.search(r'BTCN|Bộ\s+trưởng,?\s*(?:-\s*)?Chủ\s+nhiệm' if x == 'BTCN' else r'PCN|Phó\s+Chủ\s+nhiệm', cot): them.append('Bộ trưởng, Chủ nhiệm VPCP' if x == 'BTCN' else 'các Phó Chủ nhiệm' if 'các' in x else 'Phó Chủ nhiệm VPCP'); cot += ' ; ' + x
                continue
            x = 'Bộ ' + CY.BO[x] if x in CY.BO and x not in ('TTCP', 'TP') else x; z = kd(_mo(x)); w = tieng(_mo(x)); tinh_ = re.fullmatch(r'(?:UBND|Tỉnh\s+ủy|Thành\s+ủy)\s+(?:tỉnh\s+|TP\.?\s*|thành\s+phố\s+)?(.+)', x)
            chac_ = re.fullmatch(r'Bộ\s+(?:' + CY._TB + r')|(?:TGĐ\s+)?Cổng(?:\s+(?:TTĐT|Thông\s+tin\s+điện\s+tử))?(?:\s+(?:CP|Chính\s+phủ))?|trợ\s+lý(?:\s+TTg|\s+Thủ\s+tướng(?:\s+Chính\s+phủ)?)?|Cục\s+[A-ZĐ]{2,8}|CTTCP|(?:Đài|Báo)\s+[A-ZĐ][^.;]{2,40}|TTXVN|NHNN|VCCI', x if x.startswith('Bộ') else x, re.I) or tinh_ and tinh_[1] in D._tinh_that()
            if 'cổng' in x.lower() and re.search(r'cổng', cot, re.I): continue
            if chac_ and z not in co and w and len(w & tieng(co)) < len(w): them.append(x); co += ' ; ' + z; cot += ' ; ' + x      # chỉ thêm tên chắc chắn là một nơi
    if MA:                                                                           # mã vụ: danh sách trong đề là chuẩn
        MA = list(dict.fromkeys({'QHDP': 'QHĐP', 'DMDN': 'ĐMDN'}.get(x, x) for x in MA)); ra = [x for x in ra if not (re.fullmatch(r'(?:[Cc]ác\s+)?Vụ\s*:?\s+[A-ZĐV][A-ZĐ.\d]{0,6}(?:\s*,\s*(?:Vụ\s+)?[A-ZĐ][A-ZĐ.\d]{0,6})*', _gon(x)) or _gon(x) in MA)] + ['các Vụ ' + ', '.join(MA)]
    return ra + them


def doc(sinh, y, loai, trich_yeu, cq='', danh_ba=None, nhan_sua=''):
    """Cùng dạng với doc_de.doc: (bản ghi theo khuôn, thông tin) hoặc None để bên gọi quay về cách QĐ-94."""
    import json, doc_de as D
    if loai not in ('Công văn', 'Thông báo', 'Công điện') or not (y or '').strip(): return None
    y0 = cham_cau(sinh, y); y_mh, y1, dan = chuan_de(y0); y_mh = chuan_de(y)[0] if _khong_dau(y) else y_mh; y = y1; r = sap(sinh, y, loai, trich_yeu, cq, y_mh, dan); y = y if r else y0
    if not r: return None
    K, so_ = r; P, N, F = thanh_mau(K, loai, y)
    try: L = json.loads(nhan_sua or '')
    except ValueError: L = None
    if isinstance(L, list) and len(L) == len(P) and all(isinstance(x, list) and len(x) == 2 and x[0] in D.NHAN and isinstance(x[1], str) for x in L): P = [dict(p, t=x[1].strip() or p['t']) for p, x in zip(P, L)]; N = [x[0] for x in L]      # người soạn đã sửa cách hiểu
    if not F['NHAN']:                                                                # đề có câu "gửi cả …", "nơi nhận …" mà bản sắp để trống: hỏi riêng bằng câu hỏi của QĐ-94
        L = [_gon(p['t']) for p in D.cat(y) if re.search(r'(?<![\wÀ-ỹ])(?:gửi\s+(?:cả|thêm|đủ|kèm\s+cho)|nơi\s+nhận|đồng\s+gửi|sao\s+gửi)(?![\wÀ-ỹ])|^\W*Gửi\s+(?:TTg|các|Thủ|PTTg)|ký\s+thay\s*,?\s+gửi\s+(?:TTg|các|Thủ|PTTg)|^\W*[Tt]rong\s+nhà\s+(?:thì|có)|^\W*[Tt]rợ\s+lý\s+(?:TTg|Thủ)', p['t'], re.I) and not re.search(r'(?:báo\s+cáo|trình|trả\s+lời)[^.\n]{0,80}(?:đồng|sao)\s+gửi', p['t'], re.I)]
        if L: o = D.doc_o(sinh(D.hoi_gui(L, loai, trich_yeu), 300), '\n'.join(L), loai); F['NHAN'] = [x for x in (o.get('NHAN') or []) + (o.get('GUI') or []) if D._mo(x) not in {D._mo(z) for z in F['GUI']}]
    if len(F['GUI']) >= 2: F['NHAN'] = [x for x in F['NHAN'] if not re.fullmatch(r'(?:cả\s+)?(?:hai|ba|bốn|năm|sáu|\d+)\s+(?:trường|thành\s+phố|tỉnh|bộ|huyện|đơn\s+vị|cơ\s+quan)(?:\s+(?:trên|này|nói\s+trên))?', _gon(x), re.I)]      # "cả hai trường, hai thành phố": phần gửi đã ghi từng tên
    F['NHAN'] = du_noi_nhan(['Bộ trưởng, Chủ nhiệm VPCP' if x == 'BTCN' and 'Văn phòng Chính phủ' in cq else x for x in F['NHAN']], F['GUI'], y, loai)
    F['NHAN'] = [x for x in F['NHAN'] if not ('Văn phòng Chính phủ' in cq and re.fullmatch(r'(?:VPCP|Văn\s+phòng\s+Chính\s+phủ)', _gon(x)))]
    if loai != 'Thông báo': F['GUI'] = D.ro_noi(sinh, D._bo_noi_bo(F['GUI'], cq), y, F['NHAN'])
    s, tt = D.lap(P, N, F, y, loai, cq, danh_ba, trich_yeu); tt['sap'] = so_
    if loai == 'Thông báo':                                                          # người chủ trì, chủ đề hội nghị mà trích yếu không nêu thì phải có ở câu mở đầu
        ten = re.search(r'((?:[' + HOA + r'][a-zà-ỹđ]+\s+){1,3}[' + HOA + r'][a-zà-ỹđ]+)\s*$', K['YKIEN'] or ''); ten = re.sub(r'^(?:Phó\s+)?(?:Thủ\s+tướng|Thường\s+[Tt]rực|Chính\s+[Pp]hủ)\s+', '', _gon(ten[1])) if ten else ''; them_ = []
        if len(ten.split()) >= 2 and ten in y and ten not in trich_yeu and re.search(r'chủ\s+trì|(?:TTg|Thủ\s+tướng|KL|kết\s+luận)[^.;\n]{0,40}' + re.escape(ten), y, re.I): them_.append(_mo(K['YKIEN']) + ' chủ trì')
        tb = re.search(re.escape(ten) + r'\s*(?:,|\(|là)?\s*((?:Phó\s+)?(?:Trưởng\s+(?:[Bb]an(?:\s+[Cc]hỉ\s+đạo)?|BCĐ)|Chủ\s+tịch\s+(?:Ủy\s+ban|UB|Hội\s+đồng))(?![a-zà-ỹ])[^,.;()\n]{0,60}?)(?=\)|,|;|\.|\s+(?:chủ\s+trì|họp|làm\s+việc|đi)|$)', y, re.M) if len(ten.split()) >= 2 else None; di = len(ten.split()) >= 2 and re.search(r'(?:sau\s+khi|trước\s+khi\s+họp)\s+(?:đã\s+)?(?:đi\s+)?(kiểm\s+tra|khảo\s+sát)|(?:họp|chủ\s+trì)\s+và\s+(?:đi\s+)?(kiểm\s+tra|khảo\s+sát)|đi\s+(kiểm\s+tra|khảo\s+sát)\s+(?:và|rồi)\s+họp', y, re.I)
        if (tb and kd(_mo(tb[1])) not in kd(trich_yeu)) or (di and not re.search(r'kiểm\s+tra|khảo\s+sát', trich_yeu, re.I)): them_ = [_mo(K['YKIEN']) + (', ' + _mo(tb[1]) + ',' if tb else '') + ' chủ trì' + ('' if not di else ' sau khi đi ' + _gon(di[1]) if di[1] else ' và đi ' + _gon(di[2] or di[3]))]
        if (g := re.search(r'chủ\s+đề\s*:?\s*(["“][^"”\n]{3,120}["”])', y, re.I)) and _gon(g[1]).strip('"“”') not in s: them_.append('chủ đề ' + _gon(g[1]))
        if not re.search(r'(?m)^- Họp ', s) and re.search(r'(?<![\wÀ-ỹ])họp(?![\wÀ-ỹ])', trich_yeu + ' ' + y, re.I):      # đề ghi ngày họp không đủ ("hôm 30 vừa rồi"): vẫn phải còn ai chủ trì, ai báo cáo
            if not them_ and len(ten.split()) >= 2 and re.search(re.escape(ten) + r'[^.;\n]{0,40}chủ\s+trì', y): them_ = [_mo(K['YKIEN']) + ' chủ trì']
            if K['HOP'].get('BAO'): them_.append(re.sub(r'\s*,\s*', ', ', _mo(K['HOP']['BAO'])) + ' báo cáo')
            if them_:
                g = re.search(r'(?:họp|hội\s+nghị)[^.\n]{0,80}?(?:(sáng|chiều|tối)\s+)?(?:hôm|ngày|mùng)\s+(\d{1,2})(?!\s*[/\d]|\s+tháng)', y, re.I); h_ = '- Họp' + (f' {g[1].lower() + " " if g[1] else ""}ngày {g[2]}/…' if g else '') + (', tại ' + _mo(K['HOP']['NOI']) if K['HOP'].get('NOI') and not re.search(r'không|chưa', K['HOP']['NOI']) else '') + '; ' + '; '.join(them_) + '.\n'; m = re.search(r'(?m)^- ', s); s = s[:m.start()] + h_ + s[m.start():] if m else s + '\n' + h_; them_ = []
                if not re.search(r'\d{1,2}/\d{1,2}', K['HOP'].get('NGAY') or ''): tt['ghi'] = list(tt['ghi']) + ['lời giao việc không ghi đủ ngày họp, cần điền']
        if them_: s = re.sub(r'(?m)^(- Họp [^\n;]*?)\.?(?=;|$)', lambda m: m[1] + '; ' + '; '.join(them_) + ('' if s[m.end():m.end() + 1] == ';' else '.'), s, count=1) if re.search(r'(?m)^- Họp ', s) else s
    return s, tt
