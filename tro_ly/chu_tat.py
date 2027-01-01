"""QĐ-89 · Đoán chữ viết tắt CHƯA có trong bảng bằng từ viễn cụm từ rút từ văn bản thật (cum_tu.json.xz): chữ cái đầu khớp, rồi chọn theo chữ đứng trước, đứng sau và chữ đã viết đủ ở chỗ khác trong yêu cầu.
mo(yêu cầu, nền) → (yêu cầu đã viết đủ, [(chữ tắt, hiểu là, chắc hay không)]). Tất định, không gọi mạng; chỗ không chắc thì báo người soạn."""
import array, functools, json, lzma, math, os, re, unicodedata, zlib
HOA = 'A-ZĐÀÁẢÃẠĂẰẮẲẴẶÂẦẤẨẪẬÈÉẺẼẸÊỀẾỂỄỆÌÍỈĨỊÒÓỎÕỌÔỒỐỔỖỘƠỜỚỞỠỢÙÚỦŨỤƯỪỨỬỮỰỲÝỶỸỴ'
@functools.lru_cache(1)
def _D():
    with lzma.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cum_tu.json.xz'), 'rt', encoding='utf-8') as f: D = json.load(f)
    I = {}
    for g in D['cum']: I.setdefault(''.join(map(_dau, g.split())), []).append(g)
    return D['cum'], I, D['doi']
_dau = lambda x: 'Đ' if x[0] == 'đ' else unicodedata.normalize('NFD', x[0])[0].upper()
GIU = set('PGS THS EVN PVN PVC VNPT VNPAY HIV AIDS GDP CPI AI PPP VAT WHO COVAX STT MW GW KV FDI ODA WTO USD VND EUR OCOP ISO QCVN TCVN COVID ICAO IAEA UNESCO APEC TNHH BOT BTO BT VCCI TTXVN VTV VOV IUU ASEAN EU VNA PC QR SMS SIM LNG KWH ATM CEO ID IT PDF UAV ACV VEC PCI PAPI VNEID DTI OK SEA HDI IMF WB ADB JICA QH14 QH15 VARSI BOO HACCP SOS HCM KN CK NGO LED CCTV GPS GIS BIM IOC VNR SCIC SAWACO EVNHANOI BIDV MB'.split())
THUONG = {'ttg': 'Thủ tướng Chính phủ', 'pttg': 'Phó Thủ tướng Chính phủ', 'ko': 'không', 'k': 'không', 'kg': 'không', 'dc': 'được', 'đc': 'được', 'đx': 'đã', 'vs': 'với', 'ntn': 'như thế nào', 'cq': 'cơ quan', 'nv': 'nhiệm vụ', 'đv': 'đơn vị'}
_GACH2 = {'b/c': 'báo cáo', 'tr/chứng': 'triệu chứng', 't/kỳ': 'thường kỳ', 't/thần': 'tinh thần', 'đ/c': 'đồng chí', 'đ/b': 'đặc biệt', 't/h': 'thực hiện', 'c/đ': 'chỉ đạo', 'đ/n': 'đề nghị', 'y/c': 'yêu cầu', 'p/h': 'phối hợp', 'k/t': 'kiểm tra', 'x/l': 'xử lý', 'g/q': 'giải quyết', 'q/l': 'quản lý', 'n/v': 'nhiệm vụ', 'n/vụ': 'nhiệm vụ', 'đ/phương': 'địa phương', 'đ/vị': 'đơn vị', 'ch/trình': 'chương trình', 'c/b': 'chuẩn bị', 'h/d': 'hướng dẫn', 'k/n': 'kiến nghị', 'c/s': 'chính sách', 'đ/v': 'đối với', 'v/v': 'về việc', 'đ/k': 'điều kiện'}
_tieng = lambda t: re.findall(r'[\wÀ-ỹ]+|[^\s\w]', t)
def _diem(g, c, tr, sa, nen):
    n, T, S = c; f = lambda B, x, m: (B.get(x, 0) + 0.02 * m) / m if x else 0.02
    tong = max(1, sum(T.values())), max(1, sum(S.values()))
    return math.log(n) * 0.6 + math.log(f(T, tr, tong[0])) + math.log(f(S, sa, tong[1])) + (2.5 if g in nen else 0)
def doan(w, tr, sa, nen):
    """→ [(cụm, xác suất)] giảm dần."""
    cum, I, _ = _D(); L = [(g, _diem(g, cum[g], tr, sa, nen)) for g in I.get(w, []) if tr != g.split()[0]]
    if not L: return []
    m = max(x for _, x in L); Z = sum(math.exp(x - m) for _, x in L); return sorted(((g, math.exp(x - m) / Z) for g, x in L), key=lambda x: -x[1])
_TEN_VIET = {'VAT': r'(?:thuế\s+)?giá\s+trị\s+gia\s+tăng', 'AI': r'trí\s+tuệ\s+nhân\s+tạo', 'PPP': r'đối\s+tác\s+công\s*(?:-|–)?\s*tư', 'FDI': r'đầu\s+tư\s+trực\s+tiếp\s+nước\s+ngoài', 'ODA': r'hỗ\s+trợ\s+phát\s+triển\s+chính\s+thức', 'GDP': r'tổng\s+sản\s+phẩm\s+(?:quốc\s+nội|trong\s+nước)', 'CPI': r'chỉ\s+số\s+giá\s+tiêu\s+dùng', 'WHO': r'Tổ\s+chức\s+Y\s+tế\s+[Tt]hế\s+giới', 'WTO': r'Tổ\s+chức\s+Thương\s+mại\s+[Tt]hế\s+giới', 'IT': r'công\s+nghệ\s+thông\s+tin', 'LNG': r'khí\s+(?:tự\s+nhiên\s+)?hóa\s+lỏng'}
def da_mo(w, cau):
    """Chữ viết tắt w đã được viết đủ trong câu: có một cụm tiếng liền nhau mà chữ cái đầu ghép lại đúng là w."""
    w = w.replace('-', '')
    if w in _TEN_VIET and re.search(_TEN_VIET[w], cau, re.I): return True            # chữ tắt tiếng Anh viết bằng tiếng Việt
    if not re.fullmatch('[A-ZĐ]{2,7}', w): return False
    d = ''.join(_dau(x.lower()) if x[0].isalpha() else '' if x in '-–' else ' ' for x in re.findall(r'[^\W_]+|[^\w\s]', cau)); return w in d
def _ngan(m, t):
    """ "k/nghị", "m/tiêu": tiếng sau viết đủ thì tra đôi tiếng hay gặp."""
    a, b = m[1], m[2]; k = (a + '/' + b).lower()
    if k in _GACH2: r = _GACH2[k]
    else:
        _, _, doi = _D(); L = sorted(((c, g) for g, c in doi.items() if g.endswith(' ' + b.lower()) and g.startswith(a.lower()) and not (a.lower() in 'dgkntcp' and len(a) == 1 and g[:2] in ('gi', 'ng', 'nh', 'th', 'tr', 'ch', 'ph', 'kh') and any(x.endswith(' ' + b.lower()) and x[0] == a.lower() and x[:2] not in ('gi', 'ng', 'nh', 'th', 'tr', 'ch', 'ph', 'kh') and v * 3 > c for x, v in doi.items()))), reverse=True)
        if not L: return m[0]
        r = L[0][1]
    return r[0].upper() + r[1:] if a[0].isupper() else r
NGAN = re.compile(r'(?<![\wÀ-ỹ/])([A-Za-zĐđ]{1,2})/([a-zà-ỹđ]{1,6})(?![\wÀ-ỹ/])')
TAT = re.compile(r'(?<![\wÀ-ỹ/&.-])([A-ZĐ]{2,6})(?![\wÀ-ỹ/&]|-[A-ZĐ])')
# ---------- QĐ-112: hỏi mô hình nghĩa chữ tắt trong chính đề đang đọc; phần mềm chỉ nhận khi chữ cái đầu của các tiếng khớp
NGHIA = {}      # {chữ tắt: nghĩa đã kiểm, '' nếu mô hình nói không khớp} của đề đang đọc; máy chủ đặt lại ở mỗi đề
CHAT = [False]  # QĐ-113: đang dùng cách hỏi hai lần: chữ nào chưa chắc thì để nguyên, không đoán theo bảng
CHON = {}       # QĐ-113: {chữ tắt chưa chắc: [các nghĩa có thật để người soạn chọn]}
NGUONG_CHON = .6      # QĐ-113: khóa 01/01/2027 trên bộ L, N, P, trước khi mở bộ Q
_NHO = re.compile(r'(?<![\wÀ-ỹ/&.\[-])([bcdđghklmnpqrstvx]{2,5})(?![\wÀ-ỹ/&\]])')
_KHONG_HOI = set('ha km kg mm cm tr tp ng nh kh ph th ch gh vs vv TNHH'.split())
def con_tat(y):
    """Chữ tắt còn lại sau khi đã tra bảng: chỉ hỏi những chữ này."""
    import chuan_yeu_cau as C
    t = C.mo_viet_tat(y); L = []
    for w in [m[1] for m in TAT.finditer(t)] + [m[1] for m in _NHO.finditer(t)]:
        if w not in L and w not in GIU and w not in THUONG and w not in _KHONG_HOI and not re.fullmatch('[IVXLC]+', w): L.append(w)
    return L[:30]
def hoi(y, loai, co_quan, trich_yeu, tat):
    return [{'role': 'system', 'content': 'Bạn là chuyên viên văn thư, quen mọi chữ viết tắt trong cơ quan nhà nước Việt Nam.'}, {'role': 'user', 'content': f'''Lời giao việc soạn một {loai.lower()} của {co_quan} ({(trich_yeu or '').strip()}):

{y.strip()}

Viết đầy đủ từng chữ viết tắt sau, theo đúng nghĩa của nó trong lời giao việc này: {', '.join(tat)}

Mỗi dòng một chữ, dạng "CHỮ TẮT = viết đầy đủ". Chữ cái của chữ tắt phải khớp chữ đầu của các tiếng. Tên riêng, ký hiệu, tiếng nước ngoài thì viết "CHỮ TẮT = giữ nguyên". Không chắc thì viết "CHỮ TẮT = ?".'''}]
_NOI = {'và', 'của', 'các', 'cho', 'về', 'với', 'trong', 'là'}
def khop(w, v):
    """"TNMT", "Bộ Tài nguyên và Môi trường" → "Tài nguyên và Môi trường"; chữ cái đầu không khớp thì ''."""
    W = ''.join('Đ' if c in 'đĐ' else c.upper() for c in re.sub(r'[&-]', '', w)); t = re.findall(r'[\wÀ-ỹ]+', v)
    for bo in (False, True):
        I = [k for k, x in enumerate(t) if not (bo and x.lower() in _NOI)]; i = ''.join(_dau(t[k]) for k in I).find(W)
        if i >= 0: return ' '.join(t[I[i]:I[i + len(W) - 1] + 1])
    return ''
# ---------- QĐ-113: nghĩa phải là cụm tiếng Việt có thật trong kho văn bản pháp luật, và mô hình phải chọn lại đúng nghĩa ấy khi đặt cạnh các nghĩa khác
K64 = (1 << 64) - 1; _BO = {'và', 'của', 'các', 'cho', 'về', 'với', 'trong', 'là'}
def _tr(a): a ^= a >> 31; a = a * 0x9E3779B97F4A7C15 & K64; return a ^ (a >> 29)
def _ma(x): return zlib.crc32(x.encode()) | zlib.adler32(x[::-1].encode()) << 32 or 2
@functools.lru_cache(1)
def _that():
    d = os.path.dirname(os.path.abspath(__file__)); return open(d + '/cum_that.bin', 'rb').read(), frozenset(array.array('I', open(d + '/cum_dut.bin', 'rb').read()))
def _co(h):
    B = _that()[0]; m = len(B) * 8
    for i in range(6):
        b = (h >> 11) % m
        if not B[b >> 3] >> (7 - (b & 7)) & 1: return False
        h = ((h ^ (h >> 31)) * 0x9E3779B97F4A7C15 + i + 1) & K64
    return True
@functools.lru_cache(4096)
def that(g):
    """Cụm g có thật không: mọi bộ ba tiếng liền nhau (hay cả bộ hai) đều gặp trong ít nhất 5 văn bản, và hai tiếng cuối không phải khúc đầu của một cụm dài hơn."""
    w = [_ma(x) for x in re.findall(r'[^\W\d_]+', unicodedata.normalize('NFC', g).lower()) if x not in _BO]
    if len(w) < 2: return False
    h2 = [_tr((_tr(a) + b * 3) & K64) for a, b in zip(w, w[1:])]; H = h2 if len(w) == 2 else [_tr((h + c * 7) & K64) for h, c in zip(h2, w[2:])]
    return all(map(_co, H)) and h2[-1] & 0xFFFFFFFF not in _that()[1]
KY_THAY = re.compile(r"(?:KT|TL|TM|TUQ)(?:\.\s*|\s+)(?=(?:PHÓ |Phó )?(?:BỘ TRƯỞNG|Bộ trưởng|BT(?!\w)|BTCN|CHỦ TỊCH|Chủ tịch|CT(?!\w)|CHÁNH|Chánh|CVP|TRƯỞNG|Trưởng|GIÁM ĐỐC|Giám đốc|GĐ|THỦ T|Thủ t|TTg|TỔNG|Tổng|CỤC|Cục trưởng|VỤ|Vụ trưởng|UBND|ỦY BAN|Ủy ban|CHÍNH PHỦ|Chính phủ|BAN |Ban ))")
def cho_dau(w, y):
    """Câu có chữ tắt w lần đầu, cắt gọn quanh chữ ấy; kèm chữ đứng trước, đứng sau."""
    m = next((m for p in (r'(?<![\wÀ-ỹ/&.\[-])' + re.escape(w) + r'(?![\wÀ-ỹ/&\]])', r'(?<![\wÀ-ỹ])' + re.escape(w) + r'(?![\wÀ-ỹ])') for m in re.finditer(p, y) if not KY_THAY.match(y[m.start():m.start() + 40])), None)
    if not m: return '', '^', '$'
    a = max(y.rfind('\n', 0, m.start()) + 1, m.start() - 110); b = y.find('\n', m.end()); b = min(len(y) if b < 0 else b, m.end() + 90)
    while a > 0 and y[a - 1] not in ' \n': a += 1
    while b < len(y) and y[b] not in ' \n': b -= 1
    T, S = _tieng(y[a:m.start()]), _tieng(y[m.end():b]); return re.sub(r'\s+', ' ', y[a:max(b, m.end())]).strip(), T[-1].lower() if T else '^', S[0].lower() if S else '$'
@functools.lru_cache(1)
def _hay():
    with lzma.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cum_hay.json.xz'), 'rt', encoding='utf-8') as f: return json.load(f)
def _khoa(g):
    "bỏ khác biệt chỗ đặt dấu thanh: \"khoẻ\" và \"khỏe\" là một"
    return ' '.join(''.join(c for c in d if c not in THANH) + ''.join(c for c in d if c in THANH) for d in (unicodedata.normalize('NFD', x) for x in g.lower().split()))
THANH = '\u0300\u0301\u0303\u0309\u0323'
def lua_chon(y, nen, nghia, tat, toi_da=5):
    """→ [(chữ tắt, câu, [các nghĩa có thật có thể hiểu])]: nghĩa mô hình vừa viết, rồi các cụm hay gặp có cùng chữ cái đầu, cụm nào đi được với chữ đứng cạnh thì xếp trước. Chữ không có nghĩa nào có thật thì bỏ."""
    nho = (y + ' ' + nen).lower(); Q = []
    for w in tat:
        cau, tr, sa = cho_dau(w, y); g = nghia.get(w) or ''
        if not cau: continue
        W = re.sub('[&-]', '', w).upper().replace('đ', 'Đ'); L = [g] if g and that(g) else []; U = []
        for x in [x for x, _ in doan(W, tr, sa, nho)[:3]] + _hay().get(W, []):
            if x not in U and that(x): U.append(x)
        canh = lambda x: (len(x.split()) == 2) * ((tr.isalpha() and _ba(tr, x)) + (sa.isalpha() and _ba(x, sa))) + 2 * (x in nho)
        for x in sorted(U, key=lambda x: -canh(x)):
            if len(L) < toi_da and _khoa(x) not in [_khoa(z) for z in L]: L.append(x)
        if L: Q.append((w, cau, L))
    return Q
def _ba(a, b):
    "ba tiếng liền nhau a + b có trong kho văn bản không"
    w = [_ma(x) for x in re.findall(r'[^\W\d_]+', unicodedata.normalize('NFC', a + ' ' + b).lower()) if x not in _BO]
    return len(w) == 3 and _co(_tr((_tr((_tr(w[0]) + w[1] * 3) & K64) + w[2] * 7) & K64))
def hoi_chon(w, cau, L): return f'Chữ viết tắt "{w}" trong câu "{cau}" nghĩa là gì?\n' + ''.join(f'{c} = {x}\n' for c, x in zip('ABCDEF', L + ['nghĩa khác, không có ở trên'])) + 'Trả lời đúng một chữ cái.'
def chot(Q, diem, nguong):
    """diem[i]: xác suất của từng nghĩa trong Q[i] (phần còn lại là "nghĩa khác") → ({chữ tắt: nghĩa chắc}, {chữ tắt: [các nghĩa để người soạn chọn]})"""
    N, O = {}, {}
    for (w, _, L), p in zip(Q, diem):
        j = max(range(len(L)), key=lambda j: p[j])
        if p[j] >= nguong: N[w] = L[j]
        else: N[w] = ''; O[w] = [L[j] for j in sorted(range(len(L)), key=lambda j: -p[j])]
    return N, O
def da_hieu(p):
    """Cho người soạn thấy trên phiếu: máy đã viết đủ chữ tắt nào thành gì, chữ nào còn để nguyên vì chưa chắc. → {'tat': [[chữ, nghĩa]], 'tat_chua': [[chữ, [nghĩa]]]}"""
    if not CHAT[0]: return {}
    t = json.dumps(p, ensure_ascii=False); co = lambda w: re.search(r'(?<![\wÀ-ỹ])' + re.escape(w) + r'(?![\wÀ-ỹ])', t)
    return {'tat': [[w, g] for w, g in NGHIA.items() if g and g.lower() in t.lower()], 'tat_chua': [[w, L] for w, L in CHON.items() if co(w)]}
def doc_nghia(ra, tat):
    """Câu trả lời của mô hình → {chữ tắt: nghĩa}. Viết thường chữ đầu, trừ tên riêng (từ tiếng thứ hai vẫn viết hoa)."""
    K = {}
    for m in re.finditer(r'(?m)^\W*([\wĐđ&]+)\s*=\s*(.+?)\s*$', ra or ''):
        if m[1] not in tat or m[1] in K: continue
        g = khop(m[1], m[2]) if not re.match(r'\W*(?:giữ\s+nguyên|\?|không)', m[2], re.I) else ''; t = g.split()
        if g and len(t) > 1 and not any(x[0].isupper() for x in t[1:]): g = g[0].lower() + g[1:]
        K[m[1]] = g if len(t) > 1 else ''
    return K


def mo(y, nen='', loai_tru=(), ep=False):
    """nen: trích yếu, câu dặn… để biết cụm nào đã được viết đủ. ep: chỗ chưa chắc cũng viết đủ theo nghĩa hợp nhất.
    → (yêu cầu, [(chữ tắt, hiểu là)], {chữ tắt chưa chắc: [các nghĩa có thể]})"""
    nho = (y + ' ' + nen).lower(); da, ngo = {}, {}
    def ngan(m):
        r = _ngan(m, y)
        if r != m[0]: da[m[0]] = r.lower()
        return r
    ra = NGAN.sub(ngan, y)
    ra = re.sub(r'(?<![\wÀ-ỹ.])P\.\s?(?=(?:Kinh\s+tế|KT|VH|Văn\s+hóa|Nội\s+vụ|Tư\s+pháp|Tài\s+(?:chính|nguyên)|TN|TC|LĐ|Lao\s+động|Giáo\s+dục|GD|Y\s+tế|Hành\s+chính|HC|Tổ\s+chức|Kế\s+hoạch|KH|Quản\s+lý|QL|Nông\s+nghiệp|NN|Tổng\s+hợp|Thanh\s+tra|Dân\s+tộc)(?![a-zà-ỹđ]))', 'Phòng ', ra)      # QĐ-110: "P. Kinh tế" là phòng, không phải phường
    for a_, b_ in (('Q', 'quận'), ('P', 'phường'), ('H', 'huyện')): ra = re.sub(r'(?<![\wÀ-ỹ.])' + a_ + r'\.\s?(?=[A-ZĐÀ-Ỹ][a-zà-ỹđ]' + (r'|\d' if a_ == 'P' else '') + ')', b_ + ' ', ra)
    ra = re.sub(r'(?<![\w/.-])T(0?[1-9]|1[0-2])(?=(?:/20\d\d)?(?![\w/-]))', r'tháng \1', ra); ra = re.sub(r'(?<![\w/.-])(\d{1,2})T(?![\w/-])', r'\1 tháng', ra); ra = re.sub(r'(?<![\wÀ-ỹ.])Q\.?\s?(I{1,3}|IV)(?=(?:/20\d\d)?(?![\w]))', r'quý \1', ra)
    ra = re.sub(r'(?<![\wÀ-ỹ/&-])(' + '|'.join(sorted(map(re.escape, THUONG), key=len, reverse=True)) + r')(?![\wÀ-ỹ/&-])', lambda m: THUONG[m[1]] if not re.search(r'\d\s*$', ra[:m.start()]) else m[1], ra)
    ra = re.sub(r'(?<![\wÀ-ỹ/&-])Ko(?![\wÀ-ỹ/&-])', 'Không', ra)
    def tat(m):
        w = m[1]
        if w in GIU or w in loai_tru or re.fullmatch('[IVXLC]+', w): return w
        d = ra[:m.start()].split('\n')[-1]; s = ra[m.end():].split('\n')[0]
        if re.search(r'[' + HOA + r']{2,}\s+$', d) or re.match(r'\s+[' + HOA + r']{3,}', s) or re.search(r'[(“"]\s*$', d) and re.match(r'\s*[)”"]', s): return w      # dòng chữ hoa, hoặc tên tắt tự đặt trong ngoặc
        if re.search(r'(?:Vụ|Phòng|Cục|Ban|Ông|Bà|ông|bà|đồng chí|công ty|Công ty|Tập đoàn|Trường|Dự án|dự án|Tổ|mã|số|mẫu|loại)\s+(?:[A-ZĐ]{2,6},\s*)*$', d): return w                 # tên đơn vị, tên riêng, mã
        if CHAT[0] and KY_THAY.match(w + ra[m.end():m.end() + 30]): return w      # "KT. Bộ trưởng", "TL. Chủ tịch": thể thức ký, không phải chữ viết tắt cần mở
        if NGHIA.get(w): g = NGHIA[w]; da[w] = g; return g[0].upper() + g[1:] if not d.strip(' -–+•*') or re.search(r'[.!?:]\s*$', d) else g      # QĐ-112
        T, S = _tieng(d), _tieng(s); so = lambda x: '1' if x.isdigit() else x.lower(); L = doan(w, so(T[-1]) if T else '^', so(S[0]) if S else '$', nho)
        if not L:
            if CHON.get(w): ngo.setdefault(w, CHON[w])
            return w
        g, p = L[0]; cum = _D()[0]; tr, sa = (so(T[-1]) if T else '^'), (so(S[0]) if S else '$'); chung = lambda x, B: x[:1].isalpha() and B.get(x, 0) >= max(2, 0.015 * sum(B.values())); thay = chung(tr, cum[g][1]) or chung(sa, cum[g][2]) or len(re.findall(r'(?<![\wÀ-ỹ])' + g + r'(?!\s+[' + HOA + r'])', y + ' ' + nen))      # có bằng chứng: chữ đứng cạnh vẫn hay đi với cụm ấy, hoặc cụm ấy đã viết đủ ở chỗ khác
        chac = p >= 0.85 and (thay or len(w) >= 3 or len(L) == 1 or p >= 0.9 and tr[:1].isalpha() and cum[g][1].get(tr, 0) >= 3)
        if w in NGHIA and (CHAT[0] or not chac): ngo.setdefault(w, CHON.get(w) or [x for x, _ in L[:5]]); return w      # mô hình cũng không giải được: để nguyên, không đoán
        if not chac and not ep: ngo.setdefault(w, []); ngo[w] += [x for x, q in L[:5] if x not in ngo[w] and q > 0.004]; return w
        if not chac and not (p >= 0.7 and thay): ngo.setdefault(w, [x for x, _ in L[:5]]); return w      # ép mà không có bằng chứng thì để nguyên và báo, viết sai nghĩa còn hại hơn
        da[w] = g; dau_cau = not d.strip(' -–+•*') or re.search(r'[.!?:]\s*$', d); return g[0].upper() + g[1:] if dau_cau else g
    for w, g in NGHIA.items():
        if not g and w.islower() and CHON.get(w): ngo.setdefault(w, CHON[w])
        if g and w.islower() and w not in loai_tru: ra, n = re.subn(r'(?<![\wÀ-ỹ/&.-])' + re.escape(w) + r'(?![\wÀ-ỹ/&])', g, ra); da.update({w: g} if n else {})
    return TAT.sub(tat, ra), list(da.items()), {k: v[:5] for k, v in ngo.items()}
