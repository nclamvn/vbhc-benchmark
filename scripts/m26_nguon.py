"""QĐ-106 · Văn bản thật → các dòng của phiếu (tất định, không mô hình). Phiếu này là ĐÁP ÁN; lời giao việc viết ngược từ nó.
  python3 scripts/m26_nguon.py <toan_van.jsonl> <ra.jsonl> <giữ_riêng.json>     → mỗi dòng: {id, docid, loai, co_quan, so_ky_hieu, ngay, trich_yeu, phieu{gui, hop, du, boi_canh, cau_dan, viec, nhan, ky_chuc, ky_ten}}
Văn bản không tách chắc chắn thì bỏ. Văn bản đã làm đề kiểm và văn bản giữ riêng cho lần đo sau thì không bao giờ lấy."""
import collections, glob, json, os, re, sys, unicodedata
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [os.path.join(G, x) for x in ('tro_ly', 'ban_soan_thao')]
HOA = 'A-ZĐÀÁẢÃẠĂẰẮẲẴẶÂẦẤẨẪẬÈÉẺẼẸÊỀẾỂỄỆÌÍỈĨỊÒÓỎÕỌÔỒỐỔỖỘƠỜỚỞỠỢÙÚỦŨỤƯỪỨỬỮỰỲÝỶỸỴ'
nf = lambda s: unicodedata.normalize('NFC', s or ''); gon = lambda s: re.sub(r'\s+', ' ', s or '').strip()
_DAU = re.compile(r'^\s*(?:(\d{1,2}(?:\.\d{1,2})*)\s*[.)]\s+|([a-zđ])\s*\)\s+|([-–+•¬*])\s+|([IVX]{1,4})\s*[.)]\s+)')
_KET = re.compile(r'(?:Văn\s+phòng\s+Chính\s+phủ|Ủy\s+ban\s+nhân\s+dân|UBND|Sở)[^.]{0,80}\s+(?:xin\s+)?thông\s+báo\s+(?:để|tới|đến)|^Trân\s+trọng|^Trên\s+đây\s+là|^Yêu\s+cầu\s+các\s+(?:đồng\s+chí|bộ|cơ\s+quan)[^.]{0,120}nghiêm\s+túc\s+(?:thực\s+hiện|triển\s+khai)[^.]{0,60}\.?/?\.?$', re.I)
_AI = r'(?:(?:Phó\s+)?Thủ\s+tướng(?:\s+Thường\s+trực)?(?:\s+Chính\s+phủ)?|(?:Phó\s+)?Chủ\s+tịch\s+(?:Ủy\s+ban\s+nhân\s+dân|UBND)\s+tỉnh|Ủy\s+ban\s+nhân\s+dân\s+tỉnh|UBND\s+tỉnh|Văn\s+phòng\s+Chính\s+phủ|Giám\s+đốc\s+Sở|Sở\s+Y\s+tế|Bộ\s+trưởng,\s+Chủ\s+nhiệm\s+Văn\s+phòng\s+Chính\s+phủ)'
_DAN = re.compile(r'(?:^|(?<=[,.;]\s))(' + _AI + r'(?:(?!\.\s)[^:;]){0,220}?(?:như\s+sau|yêu\s+cầu|chỉ\s+đạo|có\s+ý\s+kiến|kết\s+luận|giao|đề\s+nghị))\s*:\s*$')


def doan(t):
    """Nối các dòng bị ngắt của bản quét thành đoạn."""
    ra = []
    for d in t.split('\n'):
        x = d.strip()
        if not x: ra.append(''); continue
        moi = not ra or ra[-1] == '' and (len(ra) < 2 or re.search(r'[.:;/!?]\W*$', ra[-2]) or _DAU.match(x)) or _DAU.match(x) and bool(re.search(r'[.:;,/]\W*$', ra[-1]) or ra[-1] == '')
        if ra and ra[-1] == '' and not moi: ra.pop(); ra[-1] += ' ' + x
        elif moi: ra.append(x)
        else: ra[-1] += ' ' + x
    return [gon(x) for x in ra if x.strip()]


LY = collections.Counter()
def ly(n): LY[n] += 1; return None


def tach(r):
    t = nf(r['text']); lo = r['loai_van_ban']; v = re.search(r'(?m)^[^\w\n]*N[ơo]i\s+nh[ậa]n\s*:?', t)
    if not v: return ly(1)
    than, cuoi = t[:v.start()], t[v.end():]; gui = ''
    if lo == 'Công văn':
        m = re.search(r'(?m)^[^\w\n]*K[íi]nh\s+g[ửừữ]i\s*:?[ \t]*', than)
        if not m: return ly(2)
        L = than[m.end():].split('\n'); K = []; i = 0
        while i < len(L):
            x = L[i].strip()
            if not x:
                if K and (i + 1 >= len(L) or not re.match(r'\s*[-–•]', next((y for y in L[i + 1:] if y.strip()), ''))): break
            elif re.match(r'[-–•]\s*', x): K.append(re.sub(r'^[-–•]\s*', '', x))
            elif K and not re.search(r'[.;]\W*$', K[-1]) and len(x) < 90 and not re.match(r'(?:Xét|Về|Theo|Căn|Ngày|Thực|Văn|Tại|Báo|Bộ\s\S+(?:\s\S+){0,8}\s+có)\s', x): K[-1] += ' ' + x
            elif not K: K.append(x)
            else: break
            i += 1
        gui = '; '.join(gon(x).strip(' .;,') for x in K if len(x.strip()) > 3); than = '\n'.join(L[i:])
        if not 5 < len(gui) < 420: return ly(3)
    elif lo == 'Thông báo':
        m = re.search(r'(?m)^[^\w\n]*TH[ÔO]NG\s+B[ÁẢA]O\b[^\n]*\n', than); 
        if not m: return ly(4)
        x = than[m.end():]; j = re.search(r'\n\s*\n', x); than = x[j.end():] if j else ''
    else:
        m = re.search(r'(?m)^[^\n]{0,60}\sđi[ệê]n\s*:', than, re.I)
        if not m: return ly(5)
        x = than[m.end():]; j = re.search(r'\n\s*\n(?!\s*[-–])', x)
        if not j: return ly(6)
        gui = '; '.join(gon(y).strip(' .;,-–') for y in re.split(r'\n\s*[-–]|;\s*\n', x[:j.start()]) if len(y.strip()) > 3); than = x[j.end():]
        if not 5 < len(gui) < 420: return ly(7)
    D = doan(than); D = [d for d in D if len(d) > 12]
    while D and _KET.search(D[-1]): D.pop()
    if not 1 <= len(D) <= 34: return ly(8)
    nen, viec, dan, hop, du = [], [], '', '', ''; i = 0
    for k, d in enumerate(D):                                                       # câu dẫn: đoạn kết bằng hai chấm, trước mục đánh số đầu tiên
        m = _DAN.search(d)
        if m and k <= 6 and not _DAU.match(d): dan = m[1]; truoc = d[:m.start(1)].strip(' ,;'); nen = D[:k] + ([truoc] if len(truoc) > 15 else []); i = k + 1; break
        if _DAU.match(d): nen = D[:k]; i = k; break
    else:
        if lo == 'Thông báo': return ly(9)
        nen, i = D[:1], 1                                                           # công văn ngắn: đoạn đầu là bối cảnh, phần còn lại là ý kiến
        c = re.search(r'(?:^|[.;,]\s+)(' + _AI + r'[^:]{0,60}?\s(?:có\s+ý\s+kiến|giao|yêu\s+cầu|đồng\s+ý|đề\s+nghị)\s[^\n]{20,})$', D[0]) if len(D) == 1 else None
        if c: nen, viec = [D[0][:c.start(1)].strip(' ,;')], [(0, c[1])]
        elif len(D) == 1: return ly(10)
    if not viec:
        co_so = any(re.match(r'\s*\d', d) for d in D[i:])
        for d in D[i:]:
            m = _DAU.match(d); x = d[m.end():] if m else d
            cap = 0 if not m else (1 if m[1] and '.' in m[1] else 0) if m[1] else 1 if m[2] and co_so else 1 if m[3] and viec else 0
            if viec and (not m and not re.search(r'[.;:]\W*$', viec[-1][1]) or re.search(r',\W*$', viec[-1][1]) or x[:1].islower() and not re.search(r'[:;]\W*$', viec[-1][1])): viec[-1] = (viec[-1][0], viec[-1][1] + ' ' + x); continue
            viec.append((cap, x))
    if lo == 'Thông báo' and nen and re.match(r'(?:(?:Sáng|Chiều|Tối|Trong\s+các|Trong)\s+)?[Nn]gày\s', nen[0]):
        C = re.split(r'(?<=\.)\s+(?=(?:Tham|Cùng|Dự|Tham\s+gia)\s)', nen[0], maxsplit=1); hop = C[0]; du = C[1] if len(C) > 1 else ''; nen = nen[1:]
        if nen and not du and (q := re.match(r'\W*((?:Tham\s+dự|Cùng\s+dự|Cùng\s+tham\s+dự|Dự)\s.*)$', nen[0])): du = q[1]; nen = nen[1:]
    nhan, ky_chuc, ky_ten = [], '', ''; L = [gon(x) for x in cuoi.split('\n') if x.strip()]
    for x in L:
        m = re.match(r'[-–•]\s*(.+)', x)
        if m and not re.search(r'[=<>|{}~]', x): y = re.split(r'\s+(?:KT|TM|TL|TUQ|Q)\.\s|\s{2,}|\s[' + HOA + r']{4,}\s', m[1])[0].strip(' ;.,'); y = re.split(r'[;]', y)[0].strip(); nhan += [y] if 3 < len(y) < 90 and not re.search(r'(?:KT|TM|TL|TUQ)\.|[' + HOA + r']{3,}\s+[' + HOA + r']{3,}|\s[IVl|]$', y) and not re.match(r'(?:Như|Lưu|VPCP|Các\s+Vụ|Trợ\s+lý)', y) else []
    c = re.search(r'(?:KT|TM|TL|TUQ)\.\s*[' + HOA + r'][' + HOA + r'\s,]{5,60}', gon(cuoi)); p = re.search(r'PHÓ\s+(?:THỦ\s+TƯỚNG|CHỦ\s+NHIỆM|CHỦ\s+TỊCH|GIÁM\s+ĐỐC|TRƯỞNG\s+BAN)', cuoi); ky_chuc = gon(p[0]) if p else 'THỦ TƯỚNG' if re.search(r'(?m)^\W*THỦ\s+TƯỚNG\W*$', cuoi) else 'CHỦ TỊCH' if re.search(r'(?m)CHỦ\s+TỊCH', cuoi) else ''
    T = [x for x in L if re.fullmatch(r'(?:[' + HOA + r'][a-zà-ỹ]+\s?){2,5}', x) and not re.search(r'Bộ|Sở|Cổng|Văn|Phó|Ban|Tỉnh|Chính|Công|Thủ', x)]; ky_ten = T[-1] if T else ''
    XAU = re.compile(r'[=<>|{}~#^_\\]|[a-zà-ỹ][A-Z]{2,}[a-z]')
    def ngan(x):                                                                    # dòng quá dài: giữ mấy câu đầu. Phiếu là đáp án tự dựng nên bớt nội dung không làm sai đáp án
        if len(x) <= 520: return x
        ra = ''
        for c in re.split(r'(?<=[.;])\s+(?=[' + HOA + r'])', x):
            if ra and len(ra) + len(c) > 520: break
            ra = (ra + ' ' + c).strip()
        return ra if len(ra) <= 640 else ''
    def rac(x): return bool(re.search(r'(?:Văn\s+phòng|VPCP|Sở|Ủy\s+ban)[^.]{0,60}thông\s+báo\s[^.]{0,200}(?:biết|thực\s+hiện)[^.]{0,30}\W*$', x) or re.match(r'\W*(?:KT|TM|TL|TUQ)\.|\W*G[ửưừ]i\s+(?:đến|các|kèm)\s', x) or re.search(r'BỘ\s+TRƯỞNG|CHỦ\s+NHIỆM|PHÓ\s+THỦ', x) or not re.match(r'["“(]?[' + HOA + r'0-9]', x) and not re.match(r'[a-zà-ỹđ]{2,}\s', x))
    def dau_rac(x):                                                                 # chữ rác của con dấu, bút phê dính vào đầu đoạn đầu tiên
        m = re.search(r'(?:Xét|Về\s+(?:việc|đề|kiến|báo|tình|vấn)|Theo|Căn\s+cứ|Ngày\s+\d|Báo\s+(?:điện|Lao|Tuổi|Thanh|Nhân|cáo)|(?:Phó\s+)?Thủ\s+tướng|Văn\s+phòng|Bộ\s+[' + HOA + r'][a-zà-ỹ]|Ủy\s+ban|Tại\s|Trước\s|Trong\s|Thực\s+hiện|Để\s|Vừa\s+qua|Hiện\s+nay|Thời\s+gian|Sau\s+khi|Từ\s)', x)
        return x[m.start():] if m and 0 < m.start() < 90 and (len(re.findall(r'[^\w\s,.;()-]|\d[a-z]|[a-z]\d|(?<![\wÀ-ỹ])[A-Z]{2,}(?![\wÀ-ỹ])', x[:m.start()])) >= 1 or m.start() < 25 and not re.match(r'[' + HOA + r'][a-zà-ỹ]+\s+[a-zà-ỹ]+\s', x)) else x
    nen = [dau_rac(x) if i == 0 else x for i, x in enumerate(nen)]; nen = [x for x in nen if not rac(x)]; viec = [(c, x) for c, x in viec if not rac(x)]
    viec = [(c, re.sub(r'^([^:]{8,70}:)\s+\S{1,6}(?:\s\S{1,6})?$', r'\1', x)) for c, x in viec]; viec = [(c, ngan(x)) for c, x in viec if not XAU.search(x)]; viec = [(c, x) for c, x in viec if len(x) >= 14][:22]; nen = [y for y in (ngan(x) for x in nen if not XAU.search(x)) if y][:5]
    if viec and viec[0][0]: viec[0] = (0, viec[0][1])
    if XAU.search(hop) or len(hop) > 700: hop = ''
    if XAU.search(du) or len(du) > 900: du = ''
    if XAU.search(dan) or len(dan) > 260: dan = ''
    ca = ' '.join([*nen, dan, hop, du, *(x for _, x in viec)])
    if not viec or viec[0][1][:1].islower(): return ly(11)
    CQ_ = r'(?:Các|Bộ|Ủy|UBND|Ban|Văn|Tòa|Viện|Hội|Tổng|Tập|Ngân|Thanh|Kiểm|Đài|Thông|Báo|Bảo|Công|Trung|Sở|Thành|Tỉnh|Chủ|Bí|Đồng|Cục|Liên|Hiệp|Mặt|Đại|Trường|Thủ|Giám|Học|Thường|Đoàn|Phòng|Ông|Bà|Quỹ|Trưởng|Lãnh|Thành viên)\s'
    if gui and (not all(re.match(CQ_, x) for x in gui.split('; ')) or re.search(r'(?:Ủy\s+ban|Chủ\s+tịch|Bộ|nhân\s+dân|các|và|tỉnh|,)$', gui) or re.search(r'[\u2044:“”"]|\s-\s*$', gui)): return ly(3)
    if XAU.search(gui) or not 160 <= len(ca) <= 6500: return ly(12)
    s = lambda x: gon(re.sub(r'\s*\.?/\.\s*$', '.', x))
    return {'gui': gui, 'hop': s(hop), 'du': s(du), 'boi_canh': [s(x) for x in nen if len(x) > 14], 'cau_dan': s(dan), 'viec': [{'c': c_, 't': s(x)} for c_, x in viec], 'nhan': nhan[:8], 'ky_chuc': ky_chuc, 'ky_ten': ky_ten}


def da_dung():
    """Số ký hiệu của mọi văn bản đã làm đề kiểm (kể cả bộ chưa đo xong)."""
    S = set()
    for f in glob.glob(f'{G}/k3mp*/de*.jsonl') + glob.glob(f'{G}/ket_qua/*/de*.jsonl') + glob.glob(f'{G}/v8/de*.jsonl') + glob.glob('/home/claude/qd1*/de*.jsonl') + glob.glob('/home/claude/viet*/de*.jsonl') + glob.glob('/home/claude/qd1*/v[ab]/nguon.jsonl'):
        for l in open(f, encoding='utf-8'): S.add(re.sub(r'\s', '', json.loads(l).get('so_ky_hieu') or ''))
    for f in (f'{G}/m12/de.jsonl', f'{G}/m3/test_dap_an.jsonl'):
        S |= {'docid:' + str(json.loads(l).get('docid')) for l in open(f, encoding='utf-8')}
    return S


def main(nguon, ra, giu, chi_giu=''):
    """chi_giu='kiem': ngược lại, chỉ lấy văn bản giữ riêng, để làm đề kiểm chấm máy."""
    R = [json.loads(l) for l in open(nguon, encoding='utf-8')]; D = da_dung(); chu = lambda t: [w for w in re.findall(r'(?<![\w/.-])[A-Za-zÀ-ỹĐđ]+(?![\w/-])', nf(t))]; TS = collections.Counter(w.lower() for r in R for w in set(chu(r['text']))); la = lambda t: (lambda W: sum(TS[w.lower()] < 12 for w in W) > .04 * len(W) + .5)(chu(t))      # chữ hiếm gặp trong cả kho: lỗi của máy quét
    H = set(json.load(open(giu))) if os.path.exists(giu) else set(); dem = collections.Counter(); n = 0
    with open(ra, 'w', encoding='utf-8') as f:
        for r in R:
            if r['loai_van_ban'] not in ('Công văn', 'Thông báo', 'Công điện'): continue
            dem['xét'] += 1; so = re.sub(r'\s', '', r['so_ky_hieu'] or '')
            if so in D or 'docid:' + str(r['docid']) in D: dem['đã làm đề kiểm'] += 1; continue
            if (str(r['docid']) in H) != (chi_giu == 'kiem'): dem['giữ riêng' if not chi_giu else 'không giữ riêng'] += 1; continue
            try: tin = float(r['do_tin_ocr'] or 95)
            except (ValueError, TypeError): tin = 95
            if tin < 88: dem['quét kém'] += 1; continue
            p = tach(r)
            if not p: dem['không tách được'] += 1; continue
            p['boi_canh'] = [x for x in p['boi_canh'] if not la(x) and len(x.split()) >= 7]; p['viec'] = [x for x in p['viec'] if not la(x['t']) and (len(x['t'].split()) >= 5 or x['t'].rstrip().endswith(':'))]; p['hop'] = '' if la(p['hop']) else p['hop']; p['du'] = '' if la(p['du']) else p['du']
            if p['viec'] and p['viec'][0]['c']: p['viec'][0]['c'] = 0
            if not p['viec']: dem['hết ý sau khi lọc chữ rác'] += 1; continue
            cq = {'VPCP': 'Văn phòng Chính phủ', 'TTg': 'Thủ tướng Chính phủ'}.get(r['co_quan_ky_hieu']) or ('Thủ tướng Chính phủ' if 'TTg' in so else 'Văn phòng Chính phủ' if r['cap'] == 'Trung ương' else {'SYT': 'Sở Y tế', 'SKHĐT': 'Sở Kế hoạch và Đầu tư'}.get(r['co_quan_ky_hieu'], 'Ủy ban nhân dân') + ' tỉnh ' + ('Thái Bình' if 'THÁI BÌNH' in nf(r['text'])[:600].upper() else 'Thái Nguyên' if r['nguon'].startswith('thai') else 'Hưng Yên'))
            f.write(json.dumps({'id': f'm26-{r["docid"]}', 'docid': r['docid'], 'loai': r['loai_van_ban'], 'co_quan': cq, 'so_ky_hieu': r['so_ky_hieu'], 'ngay': r['ngay_ban_hanh'], 'trich_yeu': gon(nf(r['trich_yeu'])), 'phieu': p}, ensure_ascii=False) + '\n'); n += 1; dem['lấy ' + r['cap'] + ' ' + r['loai_van_ban']] += 1
    print(n, dict(dem))


if __name__ == '__main__': main(*sys.argv[1:5])
