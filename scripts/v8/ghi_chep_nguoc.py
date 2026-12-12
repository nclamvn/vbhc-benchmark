"""v8 bước A · Ghi chép ngược (reverse instructions, LongForm) cho văn bản thật của tập huấn luyện kho v4 công khai (QĐ-37, docs/v8_ke_hoach.md).

  python3 scripts/v8/ghi_chep_nguoc.py chon [số=3000]          → v8/viec.jsonl (văn bản đích sạch, 2 ghi chép mỗi văn bản ở 2 mức; máy nào cũng chạy được)
  python3 scripts/v8/ghi_chep_nguoc.py chay --ra <tệp tạm>     → ghi chép thô, Qwen3-8B GỐC (không bộ tinh chỉnh), chạy tiếp được (Mac)
  python3 scripts/v8/ghi_chep_nguoc.py loc <tệp tạm>           → v8/ghi_chep.jsonl + v8/loc.json (cổng tất định, cặp trượt bị bỏ, không sửa tay)

Cổng mỗi cặp: (1) mọi con số trong ghi chép có trong văn bản (gồm cả dạng ngày d/m suy từ "ngày d tháng m"); (2) không đoạn 9 chữ nào
trùng nguyên văn với văn bản; (3) mức "đủ": chứa ≥ nửa số cơ quan được giao của văn bản; (4) 40–400 chữ (mức "bút phê": 8–120 chữ)."""
import json, lzma, os, re, sys, random, time, argparse, collections
G = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); os.chdir(G); sys.path.insert(0, os.path.join(G, 'scripts'))
LOAI = ('Công văn', 'Thông báo', 'Quyết định (cá biệt)', 'Công điện')
def hai_muc(r):
    a = 'du' if r.random() < 0.5 else 'thieu'
    return [a, 'but_phe' if r.random() < 0.4 else ('thieu' if a == 'du' else 'du')]
HUONG = {
    'du': 'Ghi đủ các ý chính: việc gì, ai chủ trì hoặc chỉ đạo, cơ quan nào được giao việc gì, hạn khi nào, số liệu quan trọng.',
    'thieu': 'Chỉ ghi khoảng hai phần ba số ý chính, bỏ qua vài ý phụ hoặc vài cơ quan, như ghi vội trong cuộc họp.',
    'but_phe': 'Chỉ viết 1 đến 3 dòng bút phê ngắn của lãnh đạo giao việc, kiểu "Giao Vụ X dự thảo văn bản..., trình trước ngày...".'}
LOI = """Dưới đây là một văn bản hành chính đã ban hành. Hãy viết lại GHI CHÉP mà chuyên viên có trong tay TRƯỚC khi soạn văn bản này
(bút phê của lãnh đạo, ý kết luận cuộc họp, số liệu, cơ quan được giao, hạn).
Yêu cầu: viết tiếng Việt, gạch đầu dòng ngắn, văn ghi chép; tên cơ quan, tổ chức viết đủ, không viết tắt; KHÔNG chép nguyên câu của văn bản, KHÔNG viết phần đầu,
căn cứ, nơi nhận, chữ ký; chỉ dùng thông tin có trong văn bản, không thêm gì. {huong}

VĂN BẢN:
{van_ban}

GHI CHÉP:"""
# Lượt 2 (QĐ-38): cho các bản trượt cổng ở lượt 1. Gợi ý "trình trước ngày..." của lượt 1 làm máy tự đặt hạn (so_la); giờ cấm hẳn.
HUONG2 = dict(HUONG, but_phe='Chỉ viết 1 đến 3 dòng bút phê ngắn của lãnh đạo giao việc: giao cơ quan nào, làm việc gì. Chỉ ghi hạn nếu văn bản có nêu hạn.')
LOI2 = LOI.replace('chỉ dùng thông tin có trong văn bản, không thêm gì.',
    'chỉ dùng thông tin có trong văn bản, không thêm gì; ngày tháng và con số chỉ ghi khi văn bản có, chép đúng như văn bản. '
    'Diễn đạt bằng lời của chuyên viên, rút gọn; không lặp lại các cụm dài của văn bản.')

def kho():
    raw = lzma.decompress(b''.join(open(f'kho_v4/toan_van_v4.jsonl.xz.phan0{i}', 'rb').read() for i in range(3))).decode('utf-8')
    return [json.loads(l) for l in raw.split('\n') if l.strip()]
def loai_tru():
    """docid không được dùng: mọi tập đo (m3 test/valid, m12, K3, các bộ cài)"""
    bo = set()
    for f in ('m3/test_dap_an.jsonl', 'm12/dap_an.jsonl'):
        for l in open(f, encoding='utf-8'): bo.add(json.loads(l).get('docid'))
    for ds in json.load(open('k3mp/viec.json', encoding='utf-8')).values():   # văn bản cũ của 30 việc K3
        for v in ds: bo.add((v.get('van_ban_cu') or {}).get('docid'))
    return bo - {None}
def dich_tot(t):
    """văn bản đích phải trọn: có Quốc hiệu, Nơi nhận, dấu kết thúc; không quá dài cho khung 4.096 token (cả lời yêu cầu)"""
    return (800 <= len(t) <= 10000 and 'Độc lập' in t[:1500] and re.search(r'N[ơo]i\s+nh[ậa]n\s*:', t) and './.' in t
            and re.search(r'S[ốô]\s*:', t[:2000]))
RE_DAU_CONG = re.compile(r'C[ỔÔO0Ỏ]NG\s+TH[ÔỎO]NG\s+TIN|THỘNG|THỎNG', re.I)   # dấu "Cổng TTĐT Chính phủ ĐẾN" lẫn vào bản quét
def dich_sach(c):
    """văn bản đích sạch như tập T1 của v3–v6 (m3_dung_bo.sach): trọn, OCR ≥ 90, không lẫn dấu đến, qua MỌI luật thể thức (gồm L11 chức vụ người ký).
    Đích sai thể thức dạy mô hình sai thể thức (QĐ-37: chất lượng hơn số lượng)."""
    import the_thuc_nd30_v2 as v2
    return (dich_tot(c['text']) and (c.get('do_tin_ocr') or 100) >= 90 and not RE_DAU_CONG.search(c['text'])
            and not any(v2.kiem(c).values()))
def chon(n):
    SP = dict(json.load(open('m3/chia_tap.json', encoding='utf-8'))['chia_tap'])
    for p in ('m8/chia_tap_dot_b.json', 'm8/chia_tap_dot_c.json'): SP.update(json.load(open(p, encoding='utf-8')))
    bo = loai_tru(); r = random.Random(20261209)
    ds = [c for c in kho() if SP.get(c['docid']) == 'train' and c['loai_van_ban'] in LOAI and c['docid'] not in bo and dich_sach(c)]
    r.shuffle(ds); ds = ds[:n]; os.makedirs('v8', exist_ok=True)
    with open('v8/viec.jsonl', 'w', encoding='utf-8') as o:
        for c in ds:   # hai ghi chép mỗi văn bản, hai mức khác nhau: cùng đích, đầu vào giàu nghèo khác nhau
            for muc in hai_muc(r):
                o.write(json.dumps({'ma': c['docid'] + ':' + muc, 'docid': c['docid'], 'loai': c['loai_van_ban'], 'muc': muc}, ensure_ascii=False) + '\n')
    print(len(ds), 'văn bản sạch (2 ghi chép mỗi văn bản);', collections.Counter(c['loai_van_ban'] for c in ds))

def than(t):
    """bỏ phần đầu (tới dòng ngày tháng) và phần cuối (từ Nơi nhận), cắt 6.000 ký tự: đưa mô hình phần nội dung"""
    D = t.split('\n'); k = next((i for i, d in enumerate(D[:20]) if re.search(r'ngày\s*\S{1,3}\s*tháng\s*\S{1,3}\s*năm', d)), -1)
    if k < 0: k = next((i for i, d in enumerate(D[:25]) if re.match(r'\s*S[ốô]\s*:', d)), -1)   # dòng ngày OCR hỏng: cắt sau dòng Số
    s = '\n'.join(D[k + 1:]); s = re.split(r'\n\s*N[ơo]i\s+nh[ậa]n\s*:', s)[0]
    return s.strip()[:6000]
def chay(a):
    from mlx_lm import load, generate
    from mlx_lm.sample_utils import make_logits_processors
    K = {c['docid']: c for c in kho()}; V = [json.loads(l) for l in open('v8/viec.jsonl', encoding='utf-8')]
    model, tok = load(a.model); phat = make_logits_processors(repetition_penalty=1.1, repetition_context_size=64)
    if a.lai:   # lượt 2: chỉ viết lại những bản lượt 1 trượt cổng, lời yêu cầu LOI2, lấy mẫu nhiệt độ 0,7 (hạt giống cố định)
        from mlx_lm.sample_utils import make_sampler
        import mlx.core as mx
        truot = {r['ma'] for r in (json.loads(l) for l in open(a.lai, encoding='utf-8')) if kiem(lam_gon(r['ghi_chep']), K[r['docid']]['text'], r['muc'])}
        V = [v for v in V if v['ma'] in truot]; mx.random.seed(20261210); sm = make_sampler(0.7, top_p=0.9)
    da = {json.loads(l)['ma'] for l in open(a.ra, encoding='utf-8')} if os.path.exists(a.ra) else set()
    print('ghi vào', os.path.abspath(a.ra), '| đã có', len(da), '/', len(V), flush=True)
    with open(a.ra, 'a', encoding='utf-8') as o:
        for i, v in enumerate(V):
            if v['ma'] in da: continue
            t0 = time.time(); u = (LOI2 if a.lai else LOI).format(huong=(HUONG2 if a.lai else HUONG)[v['muc']], van_ban=than(K[v['docid']]['text']))
            p = tok.apply_chat_template([{'role': 'user', 'content': u}], add_generation_prompt=True, tokenize=False, enable_thinking=False)
            g = generate(model, tok, p, max_tokens=500 if v['muc'] != 'but_phe' else 160, logits_processors=phat, verbose=False, **({'sampler': sm} if a.lai else {}))
            o.write(json.dumps(dict(v, ghi_chep=g.strip(), giay=round(time.time() - t0, 1)), ensure_ascii=False) + '\n'); o.flush(); os.fsync(o.fileno())
            if i % 25 == 0: print(f'{i}/{len(V)} {time.time() - t0:.0f}s/bản', flush=True)

TU = lambda s: re.findall(r'\S+', s or '')
RE_CQ = re.compile(r'(?<!\w)((?:Bộ|Ủy ban nhân dân|UBND|Sở|Cục|Tổng cục|Ban|Tập đoàn|Tổng công ty|Ngân hàng)\s+(?:[A-ZĐÀ-Ỹ][\wÀ-ỹ&]*[ \t]*){1,4}|Văn phòng Chính phủ|Ngân hàng Nhà nước)')
def so_trong(t):
    """các con số của văn bản, cộng dạng d/m, d/m/yyyy suy từ "ngày d tháng m năm y" (cả "Ngày" viết hoa, mọi cách thêm số 0: QĐ-38)"""
    s = set(re.findall(r'\d+(?:[.,/]\d+)*', t))
    dm = lambda d, m: {f'{a}/{b}' for a in {str(int(d)), f'{int(d):02d}'} for b in {str(int(m)), f'{int(m):02d}'}}
    for m in re.finditer(r'ngày\s*(\d{1,2})\s*tháng\s*(\d{1,2})(?:\s*năm\s*(\d{4}))?', t, re.I):
        d, th, y = m.groups(); x = dm(d, th); s |= x
        if y: s |= {f'{a}/{y}' for a in x}
    for m in re.finditer(r'tháng\s*(\d{1,2})\s*năm\s*(\d{4})', t, re.I): s |= {f'{a}/{m.group(2)}' for a in {str(int(m.group(1))), f'{int(m.group(1)):02d}'}}
    return s
BO = ('Tài chính', 'Kế hoạch và Đầu tư', 'Giao thông vận tải', 'Xây dựng', 'Nông nghiệp và Phát triển nông thôn', 'Nông nghiệp và Môi trường', 'Tư pháp',
      'Ngoại giao', 'Quốc phòng', 'Công an', 'Y tế', 'Giáo dục và Đào tạo', 'Nội vụ', 'Lao động - Thương binh và Xã hội', 'Văn hóa, Thể thao và Du lịch',
      'Khoa học và Công nghệ', 'Thông tin và Truyền thông', 'Tài nguyên và Môi trường', 'Công Thương', 'Dân tộc và Tôn giáo')
RE_TEN = re.compile(r'(?:Bộ|Ủy ban|Ban|Sở)\s+(?:' + '|'.join(re.escape(b) for b in sorted(BO, key=len, reverse=True)) + r')|' + RE_CQ.pattern)
def ngram(t, n=9):
    """tên cơ quan thay bằng một dấu: liệt kê đủ tên cơ quan là việc ghi chép phải làm, không tính là chép câu"""
    w = [x.lower() for x in TU(RE_TEN.sub(' §CQ ', t))]; return {' '.join(w[i:i + n]) for i in range(len(w) - n + 1)}
NGUONG_CHEP = 0.3
def ty_le_chep(gc, van_ban, n=9):
    """phần chữ của ghi chép nằm trong một đoạn 9 chữ trùng nguyên văn với văn bản (tên cơ quan thay bằng một dấu).
    QĐ-38: cấm mọi đoạn 9 chữ trùng thì loại 78% bản, vì văn hành chính có nhiều cụm cố định ("khẩn trương điều tra, xác minh và xử lý");
    ghi chép bị coi là chép khi quá 30% chữ nằm trong các đoạn trùng."""
    w = [x.lower() for x in TU(RE_TEN.sub(' §CQ ', gc))]; S = ngram(van_ban, n); c = [0] * len(w)
    for i in range(len(w) - n + 1):
        if ' '.join(w[i:i + n]) in S: c[i:i + n] = [1] * n
    return sum(c) / max(1, len(w))
lam_gon = lambda g: re.sub(r'^\s*(GHI CHÉP|Ghi chép)\s*:?\s*', '', g).strip()
def kiem(gc, van_ban, muc):
    loi = []
    ss = so_trong(van_ban); la = [x for x in re.findall(r'\d+(?:[.,/]\d+)*', gc) if x not in ss and x.strip('.,') not in ss]
    if la: loi.append('so_la:' + ','.join(la[:3]))
    tl = ty_le_chep(gc, van_ban)
    if tl > NGUONG_CHEP: loi.append(f'chep:{tl:.2f}')
    n = len(TU(gc))
    if not ((8 <= n <= 120) if muc == 'but_phe' else (40 <= n <= 400)): loi.append(f'do_dai:{n}')
    if muc == 'du':
        cq = {re.sub(r'\s+', ' ', m.group(1)).strip() for m in RE_CQ.finditer(than(van_ban))}
        co = lambda x: re.search(re.escape(' '.join(x.split()[:2])) + r'\b', gc) or re.search(re.escape(x.split()[0]) + r'\s+' + re.escape(x.split()[-1]), gc)
        if cq and sum(1 for x in cq if co(x)) < len(cq) / 2: loi.append('thieu_co_quan')
    return loi
# ---- cổng v2 (QĐ-45): bắt các kiểu bịa về nghĩa mà AI kiểm bước C thấy (QĐ-44); mỗi luật có răng trong thu_rang_v8.py
RE_NGAY = re.compile(r'ngày\s*(\d{1,2})\s*tháng\s*(\d{1,2})(?:\s*năm\s*(\d{4}))?|(\d{1,2})/(\d{1,2})(?:/(\d{4}))?', re.I)
def ngay_trong(t):
    """[(ngày, tháng, năm|None, vị trí)]"""
    out = []
    for m in RE_NGAY.finditer(t):
        g = m.groups(); d, th, y = (g[0], g[1], g[2]) if g[0] else (g[3], g[4], g[5])
        if 1 <= int(d) <= 31 and 1 <= int(th) <= 12: out.append((int(d), int(th), y, m.start()))
    return out
RE_TRICH = re.compile(r'(Văn bản|văn bản|Công văn|công văn|Quyết định|quyết định|Thông báo|thông báo|Tờ trình|tờ trình|Báo cáo|báo cáo|Nghị quyết|nghị quyết|Kế hoạch|kế hoạch|Chỉ thị|chỉ thị|Công điện|công điện|Nghị định|Thông tư|Kết luận|kết luận|Luật)\s+(số\s*)?[\w/.\-–]*\s*(ngày\s*)?$')
def han_trich_dan(gc, van_ban):
    """dòng "Hạn"/"trước" mang một ngày mà trong văn bản ngày đó chỉ là ngày của văn bản được viện dẫn (QĐ-44: "Hạn: trước 01/10/2025")"""
    V = ngay_trong(van_ban)
    for dong in gc.splitlines():
        if not re.search(r'\b(Hạn|hạn|trước|chậm nhất)\b', dong): continue
        for d, th, y, _ in ngay_trong(dong):
            cung = [p for (d2, t2, y2, p) in V if d2 == d and t2 == th and (not y or not y2 or y2 == y)]
            if cung and all(RE_TRICH.search(van_ban[max(0, p - 70):p]) for p in cung): return True
    return False
RE_HOP = re.compile(r'cuộc họp|phiên họp|hội nghị|buổi làm việc|tại cuộc', re.I)
RE_KHUON = re.compile(r'trong văn bản|văn bản (chưa|không) (nêu|ghi)|chưa nêu cụ thể|chưa xác định cụ thể|để\s.{0,60}biết,?\s*(và\s*)?thực hiện|\./\.', re.I)
RE_CUT = re.compile(r'(,|:|;\s*-?|\bvà|\bcác|\bcủa|\bcơ|\bcho|\bvới|\bđể|\btại|\btheo|\bvề|\btrong|\bnhững)\s*$')
RE_MOC = re.compile(r'\b(trước|trong|sau|từ|đến|chậm nhất)\s+(?:ngày\s+|tháng\s+)?(\d{1,2}(?:/\d{1,2}(?:/\d{4})?)?)', re.I)
def doi_moc(gc, van_ban):
    """"trong tháng 7" thành "trước tháng 7": giới từ mốc thời gian phải giống văn bản"""
    vb = re.sub(r'\s+', ' ', van_ban)
    for m in RE_MOC.finditer(gc):
        gt, so = m.group(1).lower(), m.group(2); so_ = so.split('/'); a = str(int(so_[0]))
        mau = re.escape(gt) + r'\s+(?:ngày\s+|tháng\s+)?0?' + re.escape(a) + (r'(?:\s*tháng\s*0?' + str(int(so_[1])) + r'|/0?' + str(int(so_[1])) + r')' if len(so_) > 1 else r'\b')
        if re.search(r'\b' + mau, vb, re.I): continue
        if any(x[0] == int(so_[0]) and (len(so_) == 1 or x[1] == int(so_[1])) for x in ngay_trong(van_ban)) or (len(so_) == 1 and re.search(r'tháng\s+0?' + a + r'\b', vb)): return True
    return False
def kiem2(gc, van_ban, muc):
    loi = []
    if han_trich_dan(gc, van_ban): loi.append('han_trich_dan')
    if RE_HOP.search(gc) and not re.search(r'họp|hội nghị|làm việc', van_ban, re.I): loi.append('hop_bia')
    # 'khuon' (dòng khuôn "trong văn bản", "để… biết, thực hiện") chỉ đếm, không loại: lỗi giọng, không phải bịa; lượt 3 cấm trong lời yêu cầu
    cuoi = [x for x in gc.strip().splitlines() if x.strip()]
    if cuoi and RE_CUT.search(cuoi[-1].strip()): loi.append('cut')
    if doi_moc(gc, van_ban): loi.append('doi_moc')
    if muc == 'du':
        muc_vb = len(re.findall(r'(?m)^\s*(?:\d{1,2}[.)]|[a-đ]\))\s+\S', than(van_ban)))
        y = len([x for x in gc.splitlines() if x.strip().startswith(('-', '•', '+')) or re.match(r'\s*\d+[.)]', x)])
        if muc_vb >= 4 and y < 0.4 * min(muc_vb, 12): loi.append('thieu_viec')
    return loi

def loc(*ps):
    """nhiều tệp (lượt 1, lượt 2): mỗi mã giữ bản ĐẦU TIÊN qua cổng; lý do bỏ đếm theo lượt"""
    K = {c['docid']: c for c in kho()}; giu, ly_do, da = [], collections.Counter(), set(); R = []
    for luot, p in enumerate(ps, 1):
        for r in (json.loads(l) for l in open(p, encoding='utf-8')):
            if r['ma'] in da: continue
            R.append(r); gc = lam_gon(r['ghi_chep']); l = kiem(gc, K[r['docid']]['text'], r['muc'])
            for x in l: ly_do[f'luot{luot}_' + x.split(':')[0]] += 1
            if not l: giu.append(dict(r, ghi_chep=gc, luot=luot)); da.add(r['ma'])
    R = list({r['ma']: r for r in R}.values())
    with open('v8/ghi_chep.jsonl', 'w', encoding='utf-8') as o:
        for r in giu: o.write(json.dumps(r, ensure_ascii=False) + '\n')
    B = {'tho': len(R), 'giu': len(giu), 'ty_le_giu': round(len(giu) / max(1, len(R)), 3), 'ly_do_bo': dict(ly_do), 'theo_muc': dict(collections.Counter(r['muc'] for r in giu)),
         'theo_loai': dict(collections.Counter(r['loai'] for r in giu)),
         'theo_luot': dict(collections.Counter(r['luot'] for r in giu)), 'so_van_ban': len({r['docid'] for r in giu}), 'nguong_chep': NGUONG_CHEP}
    json.dump(B, open('v8/loc.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print(json.dumps(B, ensure_ascii=False, indent=1))

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('lenh', choices=['chon', 'chay', 'loc']); ap.add_argument('arg', nargs='*')
    ap.add_argument('--ra', default=os.path.expanduser('~/.vbhc_tam/v8/ghi_chep_tho.jsonl')); ap.add_argument('--model', default='mlx-community/Qwen3-8B-4bit')
    ap.add_argument('--lai', help='lượt 2: tệp lượt 1; chỉ viết lại các bản trượt cổng')
    a = ap.parse_args()
    if a.lenh == 'chon': chon(int(a.arg[0]) if a.arg else 3000)
    elif a.lenh == 'chay': os.makedirs(os.path.dirname(a.ra), exist_ok=True); chay(a)
    else: loc(*(a.arg or [a.ra]))
