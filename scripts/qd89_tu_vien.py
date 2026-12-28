"""QĐ-89 · Từ viễn chữ viết tắt rút từ chính văn bản hành chính trong phần dạy (không lấy văn bản của các bộ đề): cụm từ hay gặp → chữ cái đầu, kèm chữ hay đứng trước, đứng sau.
Nhờ vậy phần mềm đoán được chữ viết tắt CHƯA từng có trong bảng ("vượt TQ" → "vượt thẩm quyền"), thay vì thêm tay từng chữ.
  python3 scripts/qd89_tu_vien.py <train.jsonl> …     → tro_ly/cum_tu.json.xz"""
import collections, json, lzma, math, re, sys, unicodedata
HU = set('của các có cho để theo trong và được đã về tại với là như này những từ do khi nếu sẽ một hoặc ra đến nhu vào trên dưới bằng bị đang còn mà thì ở đó nhiều mọi mỗi vì nên cùng cũng chỉ rất'.split())      # chữ nối: không mở đầu, không kết thúc một cụm được viết tắt
CHU = 'a-zà-ỹđ'; W = re.compile(r'[' + CHU + r']+|[A-ZĐÀ-Ỹ][\wÀ-ỹ]*|\d[\d./]*|[^\s\w]')
def van(f):
    for l in open(f, encoding='utf-8'):
        r = json.loads(l); yield [m['content'] for m in r['messages'] if m['role'] == 'assistant'][-1] if 'messages' in r else r.get('tra_loi') or r.get('dap_an') or ''
def main(tep):
    da = set(); n1 = collections.Counter(); nn = {k: collections.Counter() for k in (2, 3, 4)}; tr, sa = collections.defaultdict(collections.Counter), collections.defaultdict(collections.Counter); C = []
    for f in tep:
        for t in van(f):
            if t in da: continue
            da.add(t)
            for d in t.split('\n'):
                w = [x.lower() if x.isalpha() else x for x in W.findall(d)]
                if d.isupper() or len(w) < 4: continue
                C.append(w); n1.update(w)
    N = sum(n1.values()); la = lambda x: re.fullmatch('[' + CHU + ']+', x)
    for w in C:
        for k in (2, 3, 4):
            for i in range(len(w) - k + 1):
                g = w[i:i + k]
                if all(map(la, g)): nn[k][' '.join(g)] += 1
    giu = {g for k in nn for g, c in nn[k].items() if c >= (12 if k == 2 else 10)}
    for w in C:
        for k in (2, 3, 4):
            for i in range(len(w) - k + 1):
                g = ' '.join(w[i:i + k])
                if g in giu: tr[g][w[i - 1] if i else '^'] += 1; sa[g][w[i + k] if i + k < len(w) else '$'] += 1
    H = lambda c: -sum(v / sum(c.values()) * math.log2(v / sum(c.values())) for v in c.values())
    ra = {}
    for k in nn:
        for g in giu & set(nn[k]):
            p = g.split(); c = nn[k][g]; pmi = math.log2(c / N) - sum(math.log2(n1[x] / N) for x in p); a, b = H(tr[g]), H(sa[g])
            if p[0] in HU or p[-1] in HU or not all(re.search('[aeiouyà-ỹăâêôơư]', x) for x in p) or pmi < 4.5 * (k - 1) or min(a, b) < 1.5: continue                             # rời rạc, hoặc là một khúc của cụm dài hơn ("theo quy")
            if k > 2 and max(sa[g].most_common(1)[0][1] if sa[g].most_common(1)[0][0].isalpha() else 0, tr[g].most_common(1)[0][1] if tr[g].most_common(1)[0][0].isalpha() else 0) > 0.35 * c: continue      # "cơ chế tài" (chính)
            ra[g] = [c, dict(tr[g].most_common(40)), dict(sa[g].most_common(40))]
    tran = lambda g: unicodedata.normalize('NFD', g.replace('đ', '₫')).encode('ascii', 'ignore').decode() + str(g.count('đ')); nh = collections.defaultdict(list)
    for g in ra: nh[tran(g)].append(g)
    for L in nh.values():                                                                   # chữ quét sai dấu ("thâm quyền") thì bỏ
        m = max(ra[g][0] for g in L)
        for g in L:
            if ra[g][0] * 5 <= m: ra.pop(g)
    doi = collections.Counter()
    for g, c in nn[2].items():                                                              # "k/nghị", "đ/phương": tiếng sau viết đủ
        if c >= 4: doi[g] = c
    with lzma.open('tro_ly/cum_tu.json.xz', 'wt', encoding='utf-8') as f: json.dump({'cum': ra, 'doi': dict(doi)}, f, ensure_ascii=False, separators=(',', ':'))
    print(len(C), 'dòng', N, 'chữ', len(ra), 'cụm', len(doi), 'đôi')
main(sys.argv[1:])
