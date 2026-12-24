"""M21 (QĐ-72) · dữ liệu CHỈ dạy soạn thảo cho bản 30B lần 4 (B8). Đích là văn bản thật của kho v4 công khai, không chữ nào do máy viết.

Vì sao cần: 24/12 soi lại thì 30B (B5–B7) chỉ học 377 văn bản soạn thảo khác nhau, còn 14B (B2→B4) học 671; Quyết định 9 so với 27, Thông báo 40 so với 115.
Cả hai chưa từng thấy bài nào có ý chỉ đạo, nên khi cán bộ giao hạn chót thì mô hình vẫn viết "ngày … tháng … năm …".

  python3 scripts/m21_du_lieu.py          → m21/train.jsonl, valid.jsonl, thong_ke.json, de_y.jsonl, dap_an_y.jsonl (tất định, không cần mô hình)

Mỗi văn bản đích phải: thuộc phần huấn luyện, ngoài mọi đề kiểm, độ tin nhận dạng ≥ 90, không có đoạn lặp; chữ quét sai được sửa bằng
thống kê của kho (scripts/sua_chu_quet.py), chữ hỏng còn lại phải ≤ 0,5%.
Phần đầu viết lại từ chỉ mục nên trùng khít số, ngày, trích yếu trong lời yêu cầu; phần cuối tách khỏi cột ký; bản dựng xong phải qua mọi luật thể thức.
Hai kiểu bài:
  Y  có khối ý chỉ đạo (đúng khuôn của sản phẩm): mỗi mục của thân bài rút thành một dòng ngắn bằng luật; hạn, số liệu, cơ quan của mục đó ghi đủ.
     Đích giữ nguyên các dữ kiện ấy → học "được giao gì thì viết đúng thế".
  N  chỉ có trích yếu: mọi dữ kiện ngoài đầu vào làm trống (luật của m16), bài còn cờ tên cơ quan hoặc tên người thì bỏ → học "không được giao thì để trống"."""
import collections, hashlib, json, os, random, re, sys, unicodedata
os.environ.update(VBHC_SOT_BAN='v1.1', VBHC_TRA_CUU='m11')   # khóa đúng khối bộ máy và bộ tra cứu mà sản phẩm và phép đo dùng, trước khi nạp mô-đun
for _k in ('VBHC_DVD', 'VBHC_CHIA_TAP_THEM', 'VBHC_TOAN_VAN'): os.environ.pop(_k, None)
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(G); sys.path[:0] = ['scripts', 'ban_soan_thao', 'scripts/v8', 'tro_ly']
import loi as L, van_ban_cu as VC, ghi_chep_nguoc as GN, m16_du_lieu_l13 as M16, m7_du_lieu_v5 as v5, m7b_du_lieu_v6 as v6, sua_chu_quet as SC, the_thuc_nd30_v2 as V2, tra_cuu
v5.TC = v6.TC = tra_cuu.tao()   # hai mô-đun cũ gắn cứng bộ tra cứu đời đầu
HE = 'Bạn là trợ lý soạn thảo và rà soát văn bản hành chính Việt Nam theo Nghị định 30/2020/NĐ-CP.'
SO_PHAN = 10; TOI_DA_TOKEN = 2940      # ước bằng so_token(); trần khi học là 3.072. Bài dài hơn trần bị cắt mất Nơi nhận, tức là dạy mô hình viết cụt
SO_BAN = {'Công văn': 2, 'Thông báo': 3, 'Quyết định (cá biệt)': 4, 'Công điện': 5}   # loại ít văn bản được xem nhiều lần hơn, mỗi lần một đầu vào khác

# --- chữ hỏng do nhận dạng: âm tiết không có trong tiếng Việt (SC.hong) ---
_BO_QUA = {'online', 'covid', 'internet', 'email', 'fax', 'website', 'web', 'km', 'kg', 'ha', 'kv', 'mw', 'mm', 'cm', 'ii', 'iii', 'iv', 'vi', 'vii', 'app', 'mobile', 'camera', 'logistics'}
def ty_le_hong(t):
    w = [x for x in re.findall(r'(?<![\w/\-.@])[^\W\d_]{2,8}(?![\w/\-.@])', t) if x.islower() and x not in _BO_QUA]
    return sum(map(SC.hong, w)) / max(1, len(w))
def so_token(t):
    """Ước số token Qwen3 không cần bộ tách từ (đo trên 1.236 bài m21: lệch trung bình 18, thật hơn ước nhiều nhất 99)."""
    return 1.178 * sum(c.isdigit() for c in t) + 1.176 * len(re.findall(r'[^\w\s]', t)) + 1.103 * len(re.findall(r'[^\W\d_]+', t)) + 0.189 * t.count('\n') + 40
def _dong(l): return re.sub(r'\s+', ' ', re.sub(r'^\s*(\d+(\.\d+)*|[a-zđ]|[-–+•*])\s*[.)]?\s+', '', l.strip()))
def co_lap(t):
    d = [_dong(l) for l in t.split('\n') if len(l.strip()) > 60]; return len(d) != len(set(d))
def noi_dong(t):
    """Nối dòng bị ngắt giữa câu do bản quét. Chỉ đổi dấu xuống dòng thành dấu cách; phần đầu và phần Nơi nhận giữ nguyên."""
    dau = (L.tach_phan_dau(t) or {}).get('dau_tho', ''); dau = dau if t.startswith(dau) else ''; than = t[len(dau):]
    k = re.search(r'\n[^\n]*N[ơo]i\s+nh[ậa]n', than); cuoi = than[k.start():] if k else ''; than = than[:k.start()] if k else than
    than = _noi(than)
    return dau + than + cuoi
def _noi(than):
    ra = []
    for l in than.split('\n'):
        tr = ra[-1].rstrip() if ra else ''; x = l.strip()
        do = len(tr) >= 45 and not re.search(r'[.;:!?…]\s*(/\.)?\s*$', tr) and x and not re.match(r'(\d+(\.\d+)*|[a-zđ])[.)]\s|[-–+•*]\s|Điều \d|Nơi nhận|Kính gửi|Căn cứ', x)
        if do and (x[:1].islower() or x[:1] in '(0123456789' or (len(tr) >= 60 and not x.isupper())): ra[-1] = tr + ' ' + x
        else: ra.append(l)
    return '\n'.join(ra)

def co_quan(c): return c.get('co_quan_ten') or {'VPCP': 'Văn phòng Chính phủ', 'TTg': 'Thủ tướng Chính phủ'}.get(c['co_quan_ky_hieu'], c['co_quan_ky_hieu'])
def de_T1(c):
    y, m, d = c['ngay_ban_hanh'].split('-')
    return (f'Soạn hoàn chỉnh một văn bản loại "{c["loai_van_ban"]}" đúng thể thức Nghị định 30/2020/NĐ-CP với thông tin sau:\n- Cơ quan ban hành: {co_quan(c)}\n- Số, ký hiệu: {c["so_ky_hieu_chuan"]}\n'
            f'- Ngày ban hành: ngày {d} tháng {m if int(m) < 3 else int(m)} năm {y}\n- Trích yếu nội dung: {c["trich_yeu"]}\nViết đủ các thành phần thể thức và phần nội dung phù hợp với trích yếu. Chỉ trả về văn bản.')
def bo_co_quan(t):
    d = t.split('\n'); k = [i for i, x in enumerate(d[:4]) if re.match(r'\s*C[ơo] quan\s*:', x)]; return '\n'.join(x for i, x in enumerate(d) if i not in k)

CHUC = r'(?:PCN|CN|BTCN|PTTg|TTg|TTgCP|Bộ trưởng|Thứ trưởng|Chủ nhiệm|Phó Chủ nhiệm|Chủ tịch|Phó Chủ tịch|PCT|CT|Giám đốc|Phó Giám đốc|Chánh Văn phòng|Phó Thủ tướng(?: Thường trực)?|Thủ tướng|đồng chí|Đồng chí|ông|bà|Ông|Bà)'
HO = '|'.join(sorted(set(L.HO_VIET), key=len, reverse=True))
RE_TEN = re.compile(r'(' + CHUC + r'(?:[ \t]+Chính phủ)?[ \t\n]+)((?:' + HO + r')(?:[ \t\n]+[' + L.HOA_VIET + '][' + L.THUONG_VIET + r']+){1,3})(?![' + L.THUONG_VIET + '])')
RE_TEN_4 = re.compile(r'(?<![\wÀ-ỹ])(?:' + HO + r')(?:[ \t]+[' + L.HOA_VIET + '][' + L.THUONG_VIET + r']+){2,3}(?![' + L.THUONG_VIET + '])')
RE_LA = re.compile(r'[^\w\s.,;:()/\-–—"“”\'’‘%…+&\[\]°²³*=]|[_¬]')
KY = re.compile(r'(?:(KT|TM|TL|TUQ|Q)\s*\.\s*)?(ỦY BAN NHÂN DÂN|BỘ TRƯỞNG,?\s*CHỦ NHIỆM|PHÓ CHỦ NHIỆM|PHÓ CHỦ TỊCH|PHÓ THỦ TƯỚNG|CHỦ NHIỆM|CHỦ TỊCH|THỦ TƯỚNG|BỘ TRƯỞNG|THỨ TRƯỞNG|CHÁNH VĂN PHÒNG|PHÓ CHÁNH VĂN PHÒNG|TỔNG THƯ KÝ|VỤ TRƯỞNG|GIÁM ĐỐC|PHÓ GIÁM ĐỐC)')
def sach_doan(p):
    """Bỏ ký tự rác. Trả (đoạn, số chữ không cứu được)."""
    ra, hong = [], 0
    for x in p.split(' '):
        if not x: continue
        if not re.search(r'\w', x):
            if x in ('-', '–', '+', '*', '…', '&', './.', '%'): ra.append(x)
            continue
        y = RE_LA.sub('', x)
        if y != x and (not y or (y.isalpha() and y.islower() and len(y) > 1 and SC.hong(y)) or re.search(r'\d[A-Za-zà-ỹ]|[a-zà-ỹ]\d', y)): hong += 1
        ra.append(y)
    s = re.sub(r'\s+([,;.:])', r'\1', ' '.join(ra)); s = re.sub(r'(?<=[a-zà-ỹ]),(?=[a-zà-ỹ])', ', ', s)
    s = re.sub(r'(?<=ngày )[lIÌ1]\s?(?=\d tháng)', '1', s); s = re.sub(r'(?<=tháng )[lI1][lI1](?= năm)', '11', s)
    return s.strip(), hong
def cuoi_bai(t, tw):
    """Nơi nhận và khối ký, tách khỏi cột lẫn của bản quét. None nếu không đọc chắc được."""
    k = [m.start() for m in re.finditer(r'N[ơo]i\s+nh[ậa]n\s*:', t)]
    if not k: return None
    x = t[k[-1]:]; ky = []
    for m in KY.finditer(x):
        ky.append(((m.group(1) + '. ') if m.group(1) else '') + re.sub(r'\s+', ' ', m.group(2)).replace('TRƯỞNG CHỦ', 'TRƯỞNG, CHỦ'))
    ky = list(dict.fromkeys(ky))[:3]
    if not ky: return None
    x = KY.sub(' ', re.sub(r'^N[ơo]i\s+nh[ậa]n\s*:', '', x)); muc = []
    for l in x.split('\n'):
        l, r = sach_doan(l)
        if not l or r: 
            if l and muc and re.search(r'Lưu', muc[-1]): break
            continue
        if re.match(r'[-–+*~]\s*\S', l): muc.append('- ' + re.sub(r'^[-–+*~]\s*', '', l))
        elif muc and not re.search(r'[;.]$', muc[-1]) and len(l) < 90 and 'Lưu' not in muc[-1] and not RE_TEN_4.fullmatch(l): muc[-1] += ' ' + l
        elif re.match(r'(Lưu|Như trên|Các Vụ|Trợ lý)', l): muc.append('- ' + l)
    i = next((i for i, l in enumerate(muc) if 'Lưu' in l), None)
    if i is None or not 2 <= i + 1 <= 14: return None
    luu = re.match(r'- Lưu\s*:?\s*(VT(?:\s*,\s*[A-ZĐ&]{2,6})*)(?:\s*(\(\d{1,2}b?\)))?', muc[i])
    muc = [re.sub(r'[\s;.,]+$', '', re.sub(r';\s*\S{1,3}\s*[;.,]*$', '', l)) + ';' for l in muc[:i]] + ['- Lưu: ' + (re.sub(r'\s*,\s*', ', ', luu.group(1)) + (' ' + luu.group(2) if luu.group(2) else '') if luu else 'VT') + '.']
    if any(ty_le_hong(l) > 0.1 or len(l) > 260 for l in muc): return None
    return 'Nơi nhận:\n' + '\n'.join(muc) + '\n\n' + '\n'.join(ky) + '\n\n[Họ và tên]'
def dung_lai(c, t):
    """Phần đầu viết lại từ chỉ mục (cơ quan, số, ngày, trích yếu: trùng khít lời yêu cầu); thân bài là chữ của văn bản gốc; phần cuối tách cột. None nếu không chắc."""
    loai = c['loai_van_ban']; cq = co_quan(c); tw = cq in ('Văn phòng Chính phủ', 'Thủ tướng Chính phủ', 'Chính phủ') or cq.startswith('Bộ ')
    tinh = re.search(r'(?:tỉnh|thành phố)\s+(' + '|'.join(map(re.escape, M16.TINH)) + ')', cq + ' ' + c['trich_yeu'] if not tw else ''); y, m, d = c['ngay_ban_hanh'].split('-')
    noi = 'Hà Nội' if tw else tinh.group(1) if tinh else '…'
    dau = f'{cq.upper()} CỘNG HOÀ XÃ HỘI CHỦ NGHĨA VIỆT NAM\n————— Độc lập - Tự do - Hạnh phúc\n\nSố: {c["so_ky_hieu_chuan"]} {noi}, ngày {d} tháng {m if int(m) < 3 else int(m)} năm {y}\n'
    P = [x for x in than_bai(t, c['trich_yeu']) if x.strip()]; ty = c['trich_yeu'].strip().rstrip('.')
    moc = {'Công văn': r'\W*K[íi]nh g[ửứừưu]i', 'Quyết định (cá biệt)': r'\W*Căn cứ'}.get(loai)
    if moc:
        i = next((i for i, x in enumerate(P[:14]) if re.match(moc, x)), None)
        if i is None: return None, 'mo_dau'
        P = P[i:]
    if loai == 'Công văn': dau += (ty if ty.startswith('V/v') else 'V/v ' + ty) + '\n\n'
    else:
        dau += '\n' + {'Thông báo': 'THÔNG BÁO', 'Công điện': 'CÔNG ĐIỆN', 'Quyết định (cá biệt)': 'QUYẾT ĐỊNH'}[loai] + '\n' + ty + '\n\n'
        if loai.startswith('Quyết'):
            q = re.search(r'(?m)^\W*((?:CHỦ TỊCH )?(?:THỦ TƯỚNG CHÍNH PHỦ|ỦY BAN NHÂN DÂN(?: TỈNH| THÀNH PHỐ)?[^\n]{0,30}|CHÍNH PHỦ))\s*$', t[:3000]); q = [x.group(1).strip() for x in re.finditer(r'(?m)^\W*((?:CHỦ TỊCH )?(?:THỦ TƯỚNG CHÍNH PHỦ|(?:ỦY BAN NHÂN DÂN|UBND)[^\n]{0,30}))\s*$', t[:3000])]
            dau += (q[-1] if q else cq.upper()) + '\n\n'
    ra, rac = [], 0
    for i, x in enumerate(P):
        s, r = sach_doan(x)
        if i < 6 and len(s) < 60 and (r or ty_le_hong(s) > 0.08): continue   # vết dấu "Cổng TTĐT … ĐẾN" ở đầu trang
        rac += min(r, 2)
        if not s or (len(s) < 4 and not s.isalpha()) or re.fullmatch(r'[\d\s.,/-]+', s): continue
        if re.match(r'\W*(ĐẾN\b|CỔNG TH|C[ỔÔ]NG TT|Ngày\s*\.\.|Chuyển\s*:)', s) or (len(s) < 40 and s.isupper() and 'ĐIỆN' not in s and 'QUY' not in s) or (len(s) < 40 and not re.search(r'[.;:,]$', s) and sum(ch.isupper() for ch in s) > 0.35 * len(s) and 'QUY' not in s and 'ĐIỆN' not in s): continue
        if len(s) < 40 and not re.search(r'[.;:,]$', s) and not re.match(r'(Điều|[IVX]+\.|\d+\.|[a-zđ]\)|QUY|Kính)', s) and (re.search(r'\d', s) or ty_le_hong(s) > 0.2): continue
        if len(s) > 25 and ty_le_hong(s) > 0.08: rac += 1; continue
        if re.match(r'(?!\d|[a-zđ]\))\w{1,3}\s?\)', s) or re.match(r'\w [a-zđ]\)', s): rac += 1
        if ra and s[:1].islower() and not re.match(r'[a-zđ][.)]', s) and not re.search(r'[.;:!?]$', ra[-1]): ra[-1] += ' ' + s; continue
        if s[:1].islower() and not re.match(r'[a-zđ][.)]', s): rac += 1
        ra.append(s)
    if rac > 1 or not ra: return None, 'rac'
    if re.match(r'\W*\d', ra[0]) or ra[0][:1].islower(): return None, 'mo_dau'
    if sum(not re.search(r'[.;:!?…”")\]/]$', x) and len(x) > 40 for x in ra) > 1 or any(re.search(r'ngày [a-zà-ỹA-ZĐ]{1,3} tháng|tháng [a-zA-Z]{1,3} năm', x) for x in ra): return None, 'dut_doan'
    than = '\n\n'.join(ra); than = re.sub(r'(?m)^QUY[ẾÉE]T Đ[ỊI]NH\s*:?\s*\.?$', 'QUYẾT ĐỊNH:', than); than = re.sub(r'(?<=[;:.])\n\n(?=- )', '\n', than); than = re.sub(r'[\s./;,`\']+$', '', than) + './.'
    if len(than) < 350 or ty_le_hong(than) > 0.005: return None, 'than_ngan_hoac_hong'
    k = cuoi_bai(t, tw)
    if k is None: return None, 'cuoi'
    return dau + than + '\n\n' + k, None

KHUON = re.compile(r'^(Văn phòng Chính phủ (xin )?(thông báo|kính)|Xét (đề nghị|báo cáo)|Căn cứ|Về (đề nghị|kiến nghị|việc)|Kính gửi|Theo (đề nghị|báo cáo)|Quyết định này|Các Bộ trưởng|Tham dự|Dự (cuộc )?họp|Cùng dự|Sau khi nghe|Tại cuộc họp|Tại buổi|Số\s*:|[IVX]+\.)')
CO_QUAN_KHAC = ['Bộ Chính trị', 'Bộ Tổng Tham mưu', 'Tổng cục Thống kê', 'Tổng cục Hải quan', 'Tổng cục Thuế', 'Tổng cục Đường bộ Việt Nam', 'Tổng cục Phòng, chống thiên tai', 'Ngân hàng Phát triển châu Á',
    'Ngân hàng Phát triển Châu Á', 'Ngân hàng Thế giới', 'Ngân hàng Phát triển Việt Nam', 'Ngân hàng Chính sách xã hội', 'Viện Kiểm sát nhân dân tối cao', 'Viện kiểm sát nhân dân tối cao', 'Kiểm toán Nhà nước',
    'Tập đoàn Điện lực Việt Nam', 'Tập đoàn Dầu khí Việt Nam', 'Tập đoàn Công nghiệp Than - Khoáng sản Việt Nam', 'Tập đoàn Xăng dầu Việt Nam', 'Tập đoàn Hóa chất Việt Nam', 'Tập đoàn Bưu chính Viễn thông Việt Nam',
    'Tập đoàn Công nghiệp - Viễn thông Quân đội', 'Tổng công ty Cảng hàng không Việt Nam', 'Tổng công ty Đường sắt Việt Nam', 'Tổng công ty Quản lý bay Việt Nam', 'Tổng công ty Hàng không Việt Nam',
    'Viện Hàn lâm Khoa học và Công nghệ Việt Nam', 'Viện Hàn lâm Khoa học xã hội Việt Nam']
RE_CQ = re.compile('(?:' + M16.RE_TU_DIEN.pattern + ')|(?<!\\w)(?:' + '|'.join(r'\s+'.join(map(re.escape, x.split())) for x in sorted(CO_QUAN_KHAC, key=len, reverse=True)) + r')(?!\w)')
_TEN_CHUAN = {}   # khung không dấu → tên đúng, để chữa tên cơ quan, tên tỉnh bị quét sai dấu ("Kê hoạch và Đâu tư")
for _x in [b for b in M16.BO if len(b.split()) > 1] + CO_QUAN_KHAC + M16.TINH: _TEN_CHUAN.setdefault(re.sub(r'\s+', ' ', SC.bo_dau(_x).lower()), _x)
RE_CHUAN = re.compile(r'(?:(?<=\bbo\s)|(?<=\btinh\s)|(?<=\bpho\s))(?:' + '|'.join(r'\s+'.join(re.escape(y) for y in x.split()) for x in sorted(_TEN_CHUAN, key=len, reverse=True)) + r')(?!\w)|(?<!\w)(?:' + '|'.join(r'\s+'.join(re.escape(y) for y in SC.bo_dau(x).lower().split()) for x in CO_QUAN_KHAC) + r')(?!\w)')
def chuan_ten(t):
    k = ''.join(SC.bo_dau(ch).lower() if len(SC.bo_dau(ch)) == 1 else ch for ch in unicodedata.normalize('NFC', t)); t = unicodedata.normalize('NFC', t)
    if len(k) != len(t): return t
    ra, i = [], 0
    for m in RE_CHUAN.finditer(k):
        cu = t[m.start():m.end()]; moi = _TEN_CHUAN[re.sub(r'\s+', ' ', m.group(0))]
        if not cu[:1].isupper() or cu.isupper() or re.sub(r'\s+', ' ', cu) == moi: continue
        ra += [t[i:m.start()], moi]; i = m.end()
    return ''.join(ra) + t[i:]
def than_bai(t, trich_yeu=''):
    """Thân bài: bỏ phần đầu (tới hết dòng ngày, tên loại, trích yếu) và từ Nơi nhận trở đi."""
    k = [m.end() for m in re.finditer(r'(?m)^.*(Độc lập|CỘNG H[OÒ]|S[ốô]\s*:|, ngày .{1,30}năm|^\s*(THÔNG BÁO|CÔNG ĐIỆN|QUYẾT ĐỊNH)\s*$).*$', t[:1600])]
    t = t[k[-1]:] if k else t; c = re.search(r'\n[^\n]*N[ơo]i\s+nh[ậa]n', t); t = t[:c.start()] if c else t
    ty = set(re.findall(r'\w+', trich_yeu.lower())); ra = []
    for i, p in enumerate(re.split(r'\n+', t)):
        w = re.findall(r'\w+', p.lower())
        if i < 8 and w and sum(x in ty for x in w) / len(w) >= 0.7: continue
        ra.append(p)
    return ra
def _vien_dan(than, i):
    truoc = than[max(0, i - 70):i]; dong = than[than.rfind('\n', 0, i) + 1:i]
    return bool(L.KT.RE_KH.search(truoc) or re.search(r'\bsố\s+\S*\d\S*\s*$|\d+[-/][A-ZĐ][\w/-]*\s*$|\bLuật\b|Bộ luật|Pháp lệnh|Hiến pháp', truoc) or dong.lstrip().startswith('Căn cứ'))
def rut_y(t, rng, trich_yeu=''):
    """Ý chỉ đạo rút từ thân bài bằng luật: mỗi mục một dòng, lấy phần đầu của mục, cộng hạn, số liệu, cơ quan nêu trong mục."""
    ra = []
    P = than_bai(t, trich_yeu); g = next((i for i, x in enumerate(P[:4]) if re.match(r'\W*Kính g', x)), None)
    if g is not None:   # nơi nhận chính gộp một dòng, như người giao việc ghi
        ds = [re.sub(r'^\W*Kính g[ửưứừu]i\s*:?\s*', '', P[g])]; j = g + 1
        while j < len(P) and re.match(r'\s*[-–]', P[j]): ds.append(_dong(P[j])); j += 1
        ds = [x.strip(' .;,') for x in ds if x.strip(' .;,')]; P = P[:g] + P[j:]
        if ds: ra.append('- Gửi: ' + '; '.join(ds))
    for p in P:
        s = _dong(re.sub(r'^\s*Điều \d+\s*\.\s*', '', p)); w = s.split()
        if len(w) < 9 or KHUON.match(s): continue
        cau = re.split(r'(?<=[.;])\s', s)[0].rstrip(' .;,/'); cw = cau.split(); n = rng.choice((14, 18, 24, 30)); ngan = ' '.join(cw[:n]).rstrip(' ,;:(')
        if ngan.count('(') > ngan.count(')'): ngan = ngan[:ngan.rfind('(')].rstrip(' ,;:')
        them = []
        for m in L.RE_NGAY_ND.finditer(s):
            if not _vien_dan(s, m.start()) and '…' not in m.group(0) and m.group(0) not in ngan:
                tr = re.search(r'(trước|chậm nhất|xong|đến|từ|trong)\s*(?:là\s*)?$', s[:m.start()]); them.append((tr.group(1) + ' ' if tr else '') + m.group(0))
        for m in L.RE_SO_LIEU.finditer(s):
            if m.group(0) not in ngan and m.group(0) not in ' '.join(them): them.append(m.group(0))
        cq = []
        for m in RE_CQ.finditer(s):
            x = re.sub(r'\s+', ' ', m.group(0))
            if x not in ngan and x not in cq: cq.append(x)
        ra.append('- ' + ngan + (('; ' + ', '.join(dict.fromkeys(them))) if them else '') + (('; cơ quan: ' + ', '.join(cq)) if cq else ''))
    return ra[:8]
RE_CQ_TEN = re.compile('((?:' + RE_CQ.pattern + r')[ \t]+)((?:' + HO + r')(?:[ \t]+[' + L.HOA_VIET + '][' + L.THUONG_VIET + r']+){1,3})(?![' + L.THUONG_VIET + '])')
def che_ten(t, giu):
    """Che họ tên sau chức danh (phải mở đầu bằng một họ của người Việt, nên không che nhầm "Bộ trưởng Bộ Giao thông vận tải" như v5) và trong phần Nơi nhận."""
    k = t.find('\n', t.find(', ngày ')); dau, t = t[:k], t[k:]   # dòng "…-CN Hà Nội, ngày" không phải chức danh và họ tên
    t = RE_TEN.sub(lambda m: m.group(0) if m.group(2).startswith('Hà Nội') or re.sub(r'\s+', ' ', m.group(2)) in giu else m.group(1) + '[Họ và tên]', t); k = t.find('Nơi nhận')
    if k >= 0: t = t[:k] + RE_TEN_4.sub(lambda m: m.group(0) if m.group(0) in giu or m.group(0).startswith(('Hồ Chí Minh', 'Hà Nội')) else '[Họ và tên]', t[k:])
    t = RE_CQ_TEN.sub(lambda m: m.group(0) if m.group(2) in giu or m.group(2).startswith(('Hà ', 'Cao Bằng', 'Lâm Đồng')) else m.group(1) + '[Họ và tên]', t)
    return dau + t.replace('Công TTĐT', 'Cổng TTĐT')
def con_lai(t, u, ngay):
    """Tên cơ quan, tên người trong bài mà đầu vào không có: ([tên cơ quan nhận ra được], [chuỗi khác]). Bộ bắt hay ăn lố chữ sau ("Bộ Tài chính điều"): so theo tên trong sổ bộ máy."""
    uc = M16.chuan(re.sub(r'\s+', ' ', u)); a, b = [], []
    for c in L.kiem_noi_dung(t, u, ngay, soan=True):
        if c['nhom'] != 'khong_co_trong_dau_vao' or c['ma'] not in ('ten_nguoi_tu_them', 'don_vi_tu_them'): continue
        x = re.sub(r'\s+', ' ', c['doi_tuong']); m = RE_CQ.match(x)
        if c['ma'] == 'ten_nguoi_tu_them' or not m: b.append(x); continue
        duoi = x[m.end():]
        if re.search(r'(?:^|\s)(?:' + HO + r')(?:\s|$)', duoi): b.append(x); continue
        if M16.chuan(M16.loi_ten(m.group(0))) not in uc and M16.chuan(m.group(0)) not in uc: a.append(re.sub(r'\s+', ' ', m.group(0)))
    return list(dict.fromkeys(a)), b

def bai(c, kieu, rng):
    de = de_T1(c); kh = c['so_ky_hieu_chuan']; t = c['bai']
    u0, cho = v6.tu_lieu(de, t, kh, rng.random() < 0.7)
    giu = {x.strip() for x in re.findall(r'Thủ tướng Chính phủ: ([^.]+)\.', u0)} | {m.group(0) for m in RE_TEN_4.finditer(c['trich_yeu'])} | {re.sub(r'\s+', ' ', m.group(2)) for m in RE_TEN.finditer(c['trich_yeu'])}
    t, _ = v5.che_ngoai_danh_sach(t, cho, kh); t = che_ten(t, giu); u = u0
    if kieu == 'Y':
        y = rut_y(t, rng, c['trich_yeu'])
        if len(y) < 2: return None, 'it_y'
        a, b = con_lai(t, L.them_y_chi_dao(u0, '\n'.join(y)), c['ngay_ban_hanh']); a += [x for x in b if x.split()[-1][:1].isupper() and not re.search(r'(?:^|\s)(?:' + HO + r')(?:\s|$)', x) and len(x.split()) > 2]
        if a: y.append('- Cơ quan liên quan: ' + ', '.join(a))
        y = '\n'.join(y)
        if len(y) > L.Y_CHI_DAO_TOI_DA: return None, 'y_dai'
        u = L.them_y_chi_dao(u0, L.chuan_y_chi_dao(y))
    t, _ = M16.lam_trong(t, u); a, b = con_lai(t, u, c['ngay_ban_hanh'])
    if a or b: return None, 'con_co_ten'
    if not re.search(r'N[ơo]i\s+nh[ậa]n\s*:', t) or './.' not in t: return None, 'cut'
    if co_lap(t): return None, 'lap_sau_khi_che'
    while so_token(u + t) > TOI_DA_TOKEN:   # bỏ bớt văn bản nhiễu trong tư liệu (văn bản bài có dẫn thì giữ), không cắt bài
        nh = [l for l in re.findall(r'(?m)^- .+ của .+: .+$', u[u.find('Tư liệu tra cứu'):u.find('Bộ máy tại ngày')]) if not any(k in t for k in re.findall(r'\d+/\d{4}/[\w-]+', l)[:1])]
        if not nh: return None, 'dai'
        u = u.replace('\n' + nh[-1], '', 1)
    return {'messages': [{'role': 'system', 'content': HE}, {'role': 'user', 'content': u}, {'role': 'assistant', 'content': t}]}, None

def mot_van_ban(c, S, tk):
    """Sửa chữ quét, dựng lại; trả True nếu c['bai'] dùng được."""
    # số, quốc hiệu, dấu "./." viết lại từ chỉ mục nên bản quét thiếu cũng không sao; chỉ cần độ dài và Nơi nhận
    if not (800 <= len(c['text']) <= 10000 and re.search(r'N[ơo]i\s+nh[ậa]n\s*:', c['text'])): return False
    if (c.get('do_tin_ocr') or 100) < 90: tk['bo_do_tin'] += 1; return False
    c['text'], d = S.chua(c['text']); tk['cho_sua_chu'] += len(d); tk['bai_co_sua_chu'] += bool(d)
    t, l = dung_lai(c, chuan_ten(noi_dong(bo_co_quan(VC.don_rac(c['text'])[0].strip()))))
    if t is None: tk['bo_' + l] += 1; return False
    if co_lap(t): tk['bo_lap'] += 1; return False
    x = [k for k, v in V2.kiem(dict(c, text=t)).items() if v]
    if x: tk['bo_the_thuc'] += 1; tk['luat_' + x[0]] += 1; return False
    c['bai'] = t; tk['dung_lai_xong'] += 1; return True
def nguon():
    SP = dict(json.load(open('m3/chia_tap.json', encoding='utf-8'))['chia_tap'])
    for p in ('m8/chia_tap_dot_b.json', 'm8/chia_tap_dot_c.json'): SP.update(json.load(open(p, encoding='utf-8')))
    bo = GN.loai_tru(); tk = collections.Counter(); ra = []; K = GN.kho(); S = SC.Sua([c['text'] for c in K])
    for c in K:
        if SP.get(c['docid']) != 'train' or c['loai_van_ban'] not in GN.LOAI or c['docid'] in bo: continue
        tk['xet'] += 1
        if mot_van_ban(c, S, tk): ra.append(c)
    return ra, tk

def de_y():
    """Đề kiểm "có ý chỉ đạo": lấy văn bản thật của 194 đề soạn thảo (không bài nào trong tập học), dựng cùng cách với bài kiểu Y. → m21/de_y.jsonl, m21/dap_an_y.jsonl"""
    ID = {}
    for f in ('m3/test_dap_an.jsonl', 'm12/dap_an.jsonl'):
        for l in open(f, encoding='utf-8'):
            r = json.loads(l)
            if r.get('docid') and str(r['id']).startswith(('T1', 'M12')): ID[r['docid']] = r['id']
    K = GN.kho(); S = SC.Sua([c['text'] for c in K]); tk = collections.Counter(); ra = []
    for c in K:
        if c['docid'] not in ID or c['loai_van_ban'] not in GN.LOAI or not mot_van_ban(c, S, tk): continue
        rng = random.Random('dey' + c['docid']); v6.rng.seed('dey' + c['docid']); r, l = bai(c, 'Y', rng)
        if r is None: tk['Y:' + l] += 1; continue
        ra.append((ID[c['docid']], c['loai_van_ban'], r))
    hoc = {re.search(r'Số, ký hiệu: (.+)\n- Ngày ban hành: (.+)', json.loads(l)['messages'][1]['content']).groups() for l in open('m21/train.jsonl', encoding='utf-8')}
    ra = sorted(ra, key=lambda x: hashlib.sha1(('dey' + x[0]).encode()).hexdigest()); chon, dem = [], collections.Counter()
    for i, lo, r in ra:   # tối đa 12 mỗi loại, 40 đề
        if dem[lo] >= 12 or len(chon) >= 40: continue
        assert re.search(r'Số, ký hiệu: (.+)\n- Ngày ban hành: (.+)', r['messages'][1]['content']).groups() not in hoc
        dem[lo] += 1; chon.append((i, r))
    with open('m21/de_y.jsonl', 'w', encoding='utf-8') as f, open('m21/dap_an_y.jsonl', 'w', encoding='utf-8') as g:
        for i, r in chon:
            f.write(json.dumps({'id': 'Y-' + i, 'nhiem_vu': 'T1', 'he_thong': HE, 'de': r['messages'][1]['content']}, ensure_ascii=False) + '\n'); g.write(json.dumps({'id': 'Y-' + i, 'tra_loi': r['messages'][2]['content']}, ensure_ascii=False) + '\n')
    print(json.dumps({'de_y': len(chon), 'theo_loai': dict(dem), 'dung_duoc': len(ra), 'sha_de_y': hashlib.sha256(open('m21/de_y.jsonl', 'rb').read()).hexdigest()[:16]}, ensure_ascii=False))

def chia():
    """m21/phan_1..SO_PHAN cho script huấn luyện: mỗi dòng dùng đúng một lần; phần 1 cũng là đoạn học thử."""
    x = open('m21/train.jsonl', encoding='utf-8').read().splitlines(True)
    for p in range(SO_PHAN):
        os.makedirs(f'm21/phan_{p + 1}', exist_ok=True); open(f'm21/phan_{p + 1}/train.jsonl', 'w', encoding='utf-8').writelines(x[p::SO_PHAN])
        for f in ('valid', 'test'): open(f'm21/phan_{p + 1}/{f}.jsonl', 'w', encoding='utf-8').write(open('m21/valid.jsonl', encoding='utf-8').read())

def main():
    R, tk = nguon(); out = {'train': [], 'valid': []}; vb = {'train': set(), 'valid': set()}; loai = collections.Counter(); kieu_dem = collections.Counter(); ly = collections.Counter()
    for c in R:
        s = 'valid' if int(hashlib.sha1(c['docid'].encode()).hexdigest(), 16) % 100 < 4 else 'train'; n = SO_BAN[c['loai_van_ban']] if s == 'train' else 1; rng = random.Random('m21' + c['docid']); v6.rng.seed('m21' + c['docid'])
        kieu = (['Y', 'N'] if rng.random() < 0.6 else ['N', 'Y']) * 3; co = 0; da = set()
        for k in kieu:
            if co >= n: break
            r, l = bai(c, k, rng)
            if r is None: ly[k + ':' + l] += 1; continue
            khoa = r['messages'][1]['content']
            if khoa in da: continue
            da.add(khoa); co += 1; out[s].append(r); vb[s].add(c['docid']); kieu_dem[s + ':' + k] += 1; loai[s + ':' + c['loai_van_ban']] += 1
    assert not vb['train'] & vb['valid']
    for r in out['train'] + out['valid']:   # răng chạy ngay trên tập vừa dựng
        u, t = r['messages'][1]['content'], r['messages'][2]['content']; so = re.search(r'Số, ký hiệu: (.+)', u)[1]; ng = re.search(r'Ngày ban hành: (.+)', u)[1]
        assert re.search(r'Số: ' + re.escape(so) + r' (?!\[)[^\n,]{1,40}, ' + re.escape(ng), t), ('phần đầu lệch lời yêu cầu', t[:300])
        assert t.count('Nơi nhận:') == 1 and t.endswith('[Họ và tên]') and not co_lap(t), t[-300:]
        y = u.find('"…"):\n'); assert y < 0 or not L.kiem_bo_sot(t, u[y + 6:u.find('Viết đủ các thành phần')]), 'ý chỉ đạo có dữ kiện mà bài mẫu không có'
    os.makedirs('m21', exist_ok=True); random.Random(20261224).shuffle(out['train'])
    for s, x in out.items(): open(f'm21/{s}.jsonl', 'w', encoding='utf-8').write(''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in x))
    kq = {'nguon': dict(tk), 'van_ban': {s: len(x) for s, x in vb.items()}, 'dong': {s: len(x) for s, x in out.items()}, 'kieu': dict(kieu_dem), 'loai': dict(loai), 'bo': dict(ly),
          'sha_train': hashlib.sha256(open('m21/train.jsonl', 'rb').read()).hexdigest()[:16]}
    json.dump(kq, open('m21/thong_ke.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print(json.dumps(kq, ensure_ascii=False))
if __name__ == '__main__': main(); de_y(); chia()
