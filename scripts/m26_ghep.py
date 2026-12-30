"""QĐ-106 · Ghép lời giao việc từ các dòng đã viết ngược, biết chắc từng khúc là nội dung, lời dặn hay nơi gửi, rồi dựng đáp án cho đúng năm câu hỏi mà trợ lý hỏi mô hình (doc_de.doc).
  python3 scripts/m26_ghep.py <nguồn.jsonl> <thô.jsonl> <ra_de.jsonl> <ra_cau.jsonl> [hạt]
ra_de: đề ghép + nhãn; ra_cau: từng cặp (lời hỏi, đáp án). Không mẩu nào mơ hồ: mẩu không định được nhãn thì bỏ cả đề."""
import collections, json, os, random, re, sys
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [os.path.join(G, x) for x in ('scripts', 'tro_ly', 'ban_soan_thao')]
import doc_de as D, chuan_yeu_cau as C, m26_viet as V, m26_loi_dan as L
gon = lambda s: re.sub(r'\s+', ' ', s or '').strip(); am = lambda t: re.findall(r'[\wÀ-ỹ]+', t.lower())
DAY = [(f'Bộ {v}', 'Bộ ' + k if k not in ('NG',) else 'BNG') for k, v in C.BO.items() if k not in ('TN&MT', 'KH&ĐT', 'KH&CN', 'TT&TT', 'LĐTB&XH', 'GD&ĐT', 'NN&PTNT', 'NN&MT', 'CT')] + [('Bộ Công Thương', 'BCT')]
TAT = [('Ủy ban nhân dân', 'UBND'), ('Ủy Ban nhân dân', 'UBND'), ('Văn phòng Chính phủ', 'VPCP'), ('Hội đồng nhân dân', 'HĐND'), ('Phó Thủ tướng Chính phủ', 'PTTg'), ('Phó Thủ tướng', 'PTTg'), ('Thủ tướng Chính phủ', 'TTg'), ('Thủ tướng', 'TTg'), ('Phó Chủ tịch', 'PCT'), ('Trung ương', 'TW'), ('thành phố trực thuộc', 'TP trực thuộc'), ('Mặt trận Tổ quốc Việt Nam', 'MTTQ VN'), ('doanh nghiệp', 'DN'), ('Ngân hàng Nhà nước Việt Nam', 'NHNN')]
def tat(t, rd, p=.8):
    """Viết tắt như cán bộ hay viết, bằng bảng, không nhờ mô hình."""
    for a, b in sorted(DAY, key=lambda x: -len(x[0])) + TAT:
        if a in t and rd.random() < p: t = re.sub(r'(?<![\wÀ-ỹ])' + re.escape(a) + r'(?![\wÀ-ỹ])', b, t)
    return t
def ngay_ngan(t, rd): return re.sub(r'(?:ngày\s+)?(\d{1,2})\s+tháng\s+(\d{1,2})(?:\s+năm\s+(\d{4}))?', lambda m: f"{int(m[1])}/{int(m[2])}" + (f'/{m[3]}' if m[3] else ''), t)


so = lambda t: collections.Counter(x.lstrip('0') or '0' for x in re.findall(r'\d+', re.sub(r'(?<=\d)[. ](?=\d{3}(?!\d))', '', t)))
_LA_DAN = re.compile(r'(?<![\wÀ-ỹ])(?:soạn|viết\s+(?:gọn|ngắn|cho|lại)|cỡ\s+chữ|chính\s+tả|dự\s+thảo\s+(?:này|cho)|trình\s+ký|xem\s+lại\s+giúp|đánh\s+số|gạch\s+đầu|em\s+(?:ơi|nhé|nha))(?![\wÀ-ỹ])', re.I)
_NHAC = r'(?:coi\s+chừng|đừng\s+(?:để|quên|bỏ|có|làm)|tránh\s+(?:để|sai|nhầm|sót|rắc)|cho\s+(?:xong|kịp|chắc|kỹ|rõ|sâu)|nhé|nha|nghe|lo\s+(?:cho|trước|ngay|luôn)|lo$|(?:phải\s+)?(?:kiểm\s+tra|làm)\s+kỹ|không\s+(?:được\s+)?(?:chủ\s+quan|để\s+(?:sót|sai|chậm))|(?:phải|cần)\s+(?:nắm\s+)?rõ|nhớ\s|lưu\s+ý|để\s+khỏi|đúng\s+là)'
_DUOI = re.compile(r'\s*[,;.–-]\s*(?:(?:thì|mà|và|nhưng|vậy|rồi|nên)\s+)*(?:[^,;.]{0,30}(?<![\wÀ-ỹ]))?' + _NHAC + r'(?![\wÀ-ỹ])[^,;.]{0,70}\s*[.!]?\s*$', re.I)
def bo_duoi(g, c):
    """Mô hình hay buột thêm câu nhắc ở cuối ("coi chừng sót, cho xong nhé"). Đó là lời dặn nằm trong dòng nội dung, sẽ làm sai nhãn: cắt đi."""
    for _ in range(4):
        m = _DUOI.search(c)
        if not m or m.start() < .35 * len(c) or re.search(_NHAC, g, re.I) and re.search(_NHAC, m[0], re.I)[0].lower() in g.lower(): break
        c = c[:m.start()]
    return re.sub(r'\s+(?:nhé|nha|ạ|đó|đấy)\s*[.!]?$', '', c).strip()


def nhan_dong(g, c):
    """Dòng viết ngược có dùng được không. Không cần khớp số với văn bản gốc: đáp án là nhãn và chữ chép từ chính lời giao việc này. Chỉ cần dòng ấy thuần nội dung, đọc được. → lý do không dùng, hoặc ''."""
    if not c or len(c) < 12: return 'trống'
    if _LA_DAN.search(c) and not _LA_DAN.search(g) or re.search(r'(?<![\wÀ-ỹ])(?:' + _NHAC[3:-1] + r')(?![\wÀ-ỹ])', c, re.I) and not re.search(_NHAC, g, re.I): return 'lẫn lời dặn'
    if len(c) > 700: return 'dài'
    if len(B_ := am(c)) >= 8 and sum(bool(re.search(r'[à-ỹđ]', w)) for w in B_) < .45 * len(B_): return 'thiếu dấu'
    A, B = am(g), am(c)
    if len(A) > 12 and len(set(A) & set(B)) > .96 * len(set(A)) and len(B) > .95 * len(A): return 'chép nguyên'
    if re.search(r'[\u3400-\u9fff]|\*\*|^\W*$', c) or '|' in c or ' > ' in c: return 'chữ lạ'
    return ''


def doc_dong(t, n):
    K = {}
    for m in re.finditer(r'(?m)^\s*(\d{1,2})\s*[.)]\s*(.+?)\s*$', t or ''): K.setdefault(int(m[1]), gon(m[2]).strip('"“”'))
    return [K.get(i, '') for i in range(1, n + 1)]


_CHUC = {'PHÓ CHỦ NHIỆM': ('PCN', 'Phó Chủ nhiệm'), 'PHÓ THỦ TƯỚNG': ('PTTg', 'Phó Thủ tướng'), 'THỦ TƯỚNG': ('TTg', 'Thủ tướng'), 'PHÓ CHỦ TỊCH': ('PCT', 'Phó Chủ tịch'), 'CHỦ TỊCH': ('Chủ tịch',), 'PHÓ GIÁM ĐỐC': ('PGĐ', 'Phó Giám đốc'), 'PHÓ TRƯỞNG BAN': ('Phó Trưởng ban',)}
_AI = re.compile(r'((?:Phó\s+Thủ\s+tướng|Thủ\s+tướng)(?:\s+Thường\s+trực)?(?:\s+Chính\s+phủ)?|(?:Phó\s+)?Chủ\s+tịch(?:\s+Ủy\s+ban\s+nhân\s+dân)?(?:\s+tỉnh)?)((?:\s+[' + D.HOA + r'][a-zà-ỹđ]+){2,4})?')
def ghep(r, tho, hat):
    """→ {'y': lời giao việc, 'khuc': [(dòng, đầu, cuối, nhãn)], 'o': đáp án các ô} hoặc lý do bỏ."""
    rd = random.Random(f'ghep-{hat}-{r["id"]}'); ng, H, DV = V.chuan_bi(r, tho['hat']); kieu = ng[1]; p = r['phieu']; Y = doc_dong(tho['y'], len(H)); X = doc_dong(tho['d'], len(DV)); hong = collections.Counter(); O = {}
    dan = []
    for (nhom, ma, ta, du), x in zip(DV, X):
        if not x or not 2 <= len(x.split()) <= 30 or re.search(r'\d{2,}/|(?<![\wÀ-ỹ])(?:Bộ|Sở|UBND)\s+[A-ZĐ]', x) and not ma.startswith('g_') or (nhom == 've' and len(x.split()) > 9) or re.search(r'[\u3400-\u9fff]|\*\*', x): x = rd.choice(du); hong['lời dặn dùng câu dự phòng'] += 1
        dan.append((nhom, ma, x.strip()))
    kc = rd.random() < .55                                                              # viết hoa đầu dòng hay không
    hoa = lambda t: (t[:1].upper() if kc else t[:1].lower() if not re.match(r'[' + D.HOA + r']{2}|\S+\s+[' + D.HOA + r']', t) else t[:1]) + t[1:]
    B = []                                                                             # mỗi phần tử: danh sách khúc (chữ, nhãn) của một dòng, kèm kiểu dòng
    ND = []; Y = [bo_duoi(g, c) for (_, g), c in zip(H, Y)]; co_con = [k + 1 < len(H) and H[k][0] == 'viec0' and H[k + 1][0] == 'viec1' for k in range(len(H))]
    for k, ((loai, g), c) in enumerate(zip(H, Y)):
        if loai in ('hop', 'du'): continue
        dau = co_con[k] and len(g) < 130 and re.search(r':\s*$', g)
        ly = nhan_dong(g, c)
        if not ly and not dau and kieu in ('tin', 'so', 'but', 'gach', 'o') and rd.random() < .75: c = tat(c, rd, .7)
        if ly or dau: hong['dòng ' + (ly or 'tiêu đề')] += bool(ly); c = ngay_ngan(tat(g, rd), rd).strip(' .;')
        if dau: c = c.rstrip(' :;.,') + ':'
        ND.append((loai, 'B' if loai == 'nen' else 'M' if dau else 'V', c.strip()))
    if sum(nhan_dong(g, c) not in ('', 'chép nguyên') for (l, g), c in zip(H, Y) if l not in ('hop', 'du')) > .5 * max(1, len(ND)): return 'quá nửa số dòng viết ngược hỏng'
    if p['hop']:
        m = re.search(r'[Nn]gày\s+(\d{1,2})\s+tháng\s+(\d{1,2})\s+năm\s+(\d{4})', p['hop']); n = re.search(r'tại\s+((?:[Tt]rụ\s+sở|[Tt]ỉnh|[Tt]hành\s+phố|[Hh]ội\s+trường|Văn\s+phòng)[^,.;]{2,60}?)(?=,|\.|;)', p['hop']); a = _AI.search(p['hop'])
        ng_ = f'{int(m[1])}/{int(m[2])}/{m[3]}' if m else ''; no = n[1] if n else ''; ai = tat(a[0], rd) if a else ''
        chu_tri = ai; t = rd.choice(('họp {ng} ở {no}, {ai} chủ trì', 'ngày {ng} tại {no}, {ai} chủ trì họp', 'cuộc họp ngày {ng}, {ai} chủ trì, ở {no}')) if ng_ and no and ai else 'họp ngày {ng}, {ai} chủ trì' if ng_ and ai else 'họp ngày {ng}' if ng_ else ''
        if t: B.append([(hoa(t.format(ng=ng_, no=no, ai=ai)), 'H')]); O['NGAY'] = ng_; O['NOI'] = no if '{no}' in t else ''; O['CHU_TRI'] = ai if '{ai}' in t else ''
        if p['du'] and rd.random() < .7:
            x = re.sub(r'^\W*(?:Tham\s+dự|Cùng\s+(?:tham\s+)?dự|Dự)\s+(?:cuộc\s+họp|buổi\s+làm\s+việc|[^:;,]{0,30}?)\s*(?:có|gồm)\s*:?\s*', '', p['du']); x = re.split(r',?\s*(?:Sau\s+khi\s+)?nghe\s|\.\s+(?:Sau|Trước|Tại|Kết)\s', x)[0].strip(' .,;'); x = tat(re.sub(r'^(?:các\s+)?đồng\s+chí\s*:?\s*', '', x), rd)
            if 10 < len(x) < 420 and not re.match(r'(?:Tham|Cùng|Dự)', x): x = re.sub(r'\.\s+', ', ', x); B.append([(rd.choice(('dự có ', 'thành phần dự: ', 'có mặt: ')) + x, 'H')]); O['DU'] = x
    a = _AI.search(p['cau_dan']); ai = ''
    if a and (a[2] or 'Chủ tịch' in a[0] or 'ủ tướng' in a[0]) and rd.random() < .85: ai = tat(re.sub(r'\s+Chính\s+phủ', '', a[0]), rd); O['YKIEN'] = ai
    if O.pop('CHU_TRI', '') and not O.get('YKIEN'): O['YKIEN'] = chu_tri                    # chỉ nói ai chủ trì: người ấy là người kết luận
    than = [x for x in ND if x[1] == 'B'], [x for x in ND if x[1] != 'B']; N = B; C_ = []
    muc = lambda: [(rd.choice(L.NHAN_MUC[:6]), 'D')] if rd.random() < .22 and kieu in ('o', 'so', 'gach', 'thu') else None
    ve = [x[2] for x in dan if x[0] == 've']
    def dong(x):
        nonlocal ve
        loai, nh, c = x; c = c.rstrip(' .;,') if nh != 'M' else c
        K = [(hoa(c), nh)]
        if ve and nh != 'M' and len(c) > 25 and not c.endswith(':') and rd.random() < .45: v = ve.pop().strip(' .,()'); K += [(f' ({v[:1].lower() + v[1:]})', 'D')] if rd.random() < .5 else [(f', {v[:1].lower() + v[1:]}', 'D')]
        return loai, K
    TH = [dong(x) for x in than[0]] + ([('dan', [(hoa(rd.choice(('{ai} có ý kiến như sau', '{ai} cho ý kiến rồi, cụ thể', 'ý {ai} thế này', '{ai} chỉ đạo')).format(ai=ai)) + ':', 'B')])] if ai else []) + [dong(x) for x in than[1]]
    # nơi gửi, nơi nhận, người ký
    G_ = []; gui = ''
    if p['gui']:
        gui = [tat(x, rd) for x in p['gui'].split('; ')]; O['GUI'] = '; '.join(gui); G_.append([(rd.choice(('Gửi ', 'gửi: ', 'Kính gửi: ', 'cv này gửi ' if r['loai'] == 'Công văn' else 'điện cho ', 'nơi gửi: ')) + ', '.join(gui), 'G')])
    if p['nhan'] and rd.random() < .4: n = [tat(x, rd) for x in p['nhan'][:rd.choice((1, 2, 3))] if not re.search(r'[()]', x) and all(len(y.split()) >= 2 or y.strip() in ('TTg', 'HĐND', 'UBND') for y in re.split(r'[;,]', x))]; O['NHAN'] = '; '.join(n); G_ += [[(rd.choice(('Nơi nhận thêm: ', 'sao gửi ', 'gửi thêm ')) + ', '.join(n), 'G')]] if n else []
    if p['ky_chuc'] in _CHUC and len(p['ky_ten'].split()) >= 3 and rd.random() < .75: k = rd.choice(_CHUC[p['ky_chuc']]); O['KY'] = f"{k} {p['ky_ten']}"; G_.append([(rd.choice(('{k} ký', 'người ký: {k}', 'để {k} ký thay', 'trình {k} ký')).format(k=O['KY']), 'D')])
    mo = [[(x[2], 'D')] for x in dan if x[0] == 'mo']; ket = [[(x[2], 'D')] for x in dan if x[0] == 'ket']; gi = [[(x[2], 'D')] for x in dan if x[0] == 'dan']
    dau_, cuoi_ = ([], G_) if rd.random() < .45 else (G_, [])
    if rd.random() < .3: rd.shuffle(cuoi_)
    N = [('', x) for x in mo + dau_] + [('', x) for x in B]
    if (m_ := muc()): N.append(('', m_))
    for loai, K in TH: N.append((loai, K))
    N += [('', x) for x in cuoi_ + ket]
    cho = [i for i in range(len(mo), len(N) + 1) if not (0 < i < len(N) and N[i][0] == 'viec1')]      # không chen lời dặn vào giữa một nhóm việc của một cơ quan
    for x in gi: i = rd.choice(cho); N.insert(i, ('', x)); cho = [j + (j >= i) for j in cho] + [i]
    # dàn thành dòng
    dau_dong = {'tin': '', 'so': '- ', 'thu': '', 'but': '', 'noi': '', 'gach': rd.choice(('- ', '+ ', '• ')), 'o': '- ', 'doan': ''}[kieu]; D_, KH = [], []; dem = 0; gop = {'doan': .8, 'noi': .45, 'thu': .4, 'but': .5}.get(kieu, 0); so_ = kieu == 'gach' and rd.random() < .4
    for i, (loai, K) in enumerate(N):
        chu = ''.join(t for t, _ in K); noi = D_ and rd.random() < gop and not D_[-1].endswith(':') and not chu.endswith(':') and loai != 'viec1' and len(D_[-1]) + len(chu) < 700
        if noi: s = '' if re.search(r'[.!?…:]$', D_[-1]) else '.'; K = [(s + ' ', None)] + [(K[0][0][:1].upper() + K[0][0][1:], K[0][1])] + K[1:]; bd = len(D_[-1]); D_[-1] += ''.join(t for t, _ in K); n = len(D_) - 1
        else:
            la = loai == 'viec1'; d_ = '' if K[0][1] in 'DG' and rd.random() < .6 and not la else ('  + ' if la else '')
            if not la and K[0][1] not in 'DG': dem += loai == 'viec0'; d_ = f'{dem}. ' if so_ and loai == 'viec0' else dau_dong
            bd = len(d_); D_.append(d_ + ''.join(t for t, _ in K)); n = len(D_) - 1
        for t, nh in K:
            if nh: KH.append((n, bd, bd + len(t), nh))
            bd += len(t)
    return {'y': '\n'.join(D_), 'khuc': KH, 'o': O, 'kieu': ng, 'hong': dict(hong)}


class Mo(Exception): pass
def nhan_mau(P, y, KH):
    """Từng mẩu do phần mềm cắt → (nhãn, CÓ/KHÔNG/LẪN, phần chép). Mẩu nằm trên nhiều khúc thì tính theo khúc."""
    D_ = y.split('\n'); ra, tu = [], {}
    for q in P:
        n = q['dong']; t = q['t']
        for n in (q['dong'], q['dong'] - 1):
            i = D_[n].find(t, tu.get(n, 0)) if 0 <= n < len(D_) else -1
            if i >= 0: break
        if i < 0: raise Mo('mẩu không tìm thấy trên dòng gốc: ' + t[:60])
        tu[n] = i + len(t); K = [(max(a, i), min(b, i + len(t)), nh) for m, a, b, nh in KH if m == n and min(b, i + len(t)) - max(a, i) > 0]; K = [(a, b, nh) for a, b, nh in K if len(am(D_[n][a:b]))]
        if not K: raise Mo('mẩu không thuộc khúc nào: ' + t[:60])
        nd = [x for x in K if x[2] in 'BVHM']; kh = [x for x in K if x[2] in 'DG']
        if not nd: ra.append(('G' if all(x[2] == 'G' for x in kh) else 'D', 'KHÔNG', 'KHÔNG')); continue
        nh = max(nd, key=lambda x: x[1] - x[0])[2]
        if not kh: ra.append((nh, 'CÓ', t)); continue
        a, b = min(x[0] for x in nd), max(x[1] for x in nd)
        if any(a < x[0] < b for x in kh): raise Mo('lời dặn nằm giữa nội dung')
        ra.append((nh, 'LẪN', D_[n][a:b].strip(' ,;.(')))
    return ra


def dap_an(P, N, o, y, loai):
    """Hàm đóng vai mô hình trả lời đúng hoàn toàn, ghi lại từng cặp hỏi và đáp."""
    CAP = []
    def sinh(tin, _n):
        q = tin[-1]['content']
        if 'Xếp mỗi mẩu vào đúng một loại' in q: a, v = 'nhan', '\n'.join(f'{k}={x[0]}' for k, x in enumerate(N, 1))
        elif 'người nhận văn bản có cần đọc được ý' in q: a, v = 'can', '\n'.join(f'{k}={x[1]}' for k, x in enumerate(N, 1))
        elif 'chép lại đúng từng chữ phần nội dung' in q:
            Q = [x for x in q.split('Các câu:\n')[1].split('\n\nTrả lời đúng')[0].split('\n')]; T = {re.sub(r'\s+', ' ', p['t']): x for p, x in zip(P, N)}; L_ = []
            for x in Q: m = re.match(r'(\d+)\. (.*)$', x); L_.append(f"{m[1]}={T[re.sub(chr(92) + 's+', ' ', m[2])][2]}")
            a, v = 'phan', '\n'.join(L_)
        elif 'Chép ra các mục sau' in q: a, v = 'o', '\n'.join(f'{k}: {o.get(k) or "KHÔNG"}' for k in (('YKIEN', 'NGAY', 'NOI', 'DU') if loai == 'Thông báo' else ('YKIEN',)))
        elif 'Chép ra ba mục' in q:
            z = D._gon(q.split('các câu sau:')[1].split('Chép ra ba mục')[0]); co = lambda k: o.get(k) and all(D._gon(x) in z for x in o[k].split('; ')); a, v = 'gui', '\n'.join(f'{k}: {o[k] if co(k) else "KHÔNG"}' for k in ('GUI', 'NHAN', 'KY'))
        else: a, v = 'noi', 'KHÔNG'
        CAP.append({'viec': a, 'messages': tin + [{'role': 'assistant', 'content': v}]}); return v
    return sinh, CAP


def main(nguon, tho, ra_de, ra_cau, hat='1'):
    R = {r['id']: r for r in map(json.loads, open(nguon, encoding='utf-8'))}; dem = collections.Counter(); hong = collections.Counter(); F, Q = open(ra_de, 'w', encoding='utf-8'), open(ra_cau, 'w', encoding='utf-8')
    for t in map(json.loads, open(tho, encoding='utf-8')):
        r = R[t['id']]; dem['đề'] += 1; g = ghep(r, t, hat)
        if isinstance(g, str): dem[g] += 1; continue
        P = D.cat(g['y'])
        try: N = nhan_mau(P, g['y'], g['khuc'])
        except Mo as e: dem['bỏ: ' + str(e)[:34]] += 1; continue
        if len(P) > 85: dem['quá 85 mẩu'] += 1; continue
        sinh, CAP = dap_an(P, N, g['o'], g['y'], r['loai'])
        try: k = D.doc(sinh, g['y'], r['loai'], r['trich_yeu'], r['co_quan'])
        except Exception as e: dem['lỗi dựng: ' + repr(e)[:60]] += 1; continue
        if not k: dem['phần mềm không nhận'] += 1; continue
        hong.update(g['hong']); dem['dùng được'] += 1
        F.write(json.dumps({'id': r['id'], 'loai': r['loai'], 'co_quan': r['co_quan'], 'so_ky_hieu': r['so_ky_hieu'], 'ngay': r['ngay'], 'trich_yeu': r['trich_yeu'], 'y_chi_dao': g['y'], 'kieu': g['kieu'][0], 'mau': [[p['t'], *x] for p, x in zip(P, N)], 'o': g['o'], 'phieu_goc': r['phieu'], 'ban_ghi': k[0]}, ensure_ascii=False) + '\n')
        for c in CAP: Q.write(json.dumps({'id': r['id'], **c}, ensure_ascii=False) + '\n')
    print(dict(dem)); print('dòng hỏng, đã thay bằng câu dự phòng:', dict(hong))


if __name__ == '__main__': main(*sys.argv[1:6])
