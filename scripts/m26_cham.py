"""QĐ-106 · Chấm máy khâu đọc đề trên đề ghép (biết chắc đáp án): so phiếu từ câu trả lời của mô hình với phiếu từ đáp án, đếm lỗi mỗi phiếu; kèm tỉ lệ đúng của từng câu hỏi.
  python3 scripts/m26_cham.py <đề ghép.jsonl> <tệp đọc của qd94_doc.jsonl> [in] [ra.json]
Lỗi gồm: ý nội dung mất khỏi phiếu, lời dặn lọt vào phiếu, ý đặt nhầm phần (bối cảnh/việc), và mỗi ô sai (ý kiến của ai, ngày họp, nơi họp, dự họp, nơi gửi, người ký)."""
import collections, json, os, re, statistics, sys
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [os.path.join(G, x) for x in ('scripts', 'tro_ly', 'ban_soan_thao')]
import doc_de as D, chuan_yeu_cau as C, phieu as F, m26_ghep as M, m26_kiem as K
O_ = ('hop', 'du', 'cau_dan', 'gui', 'nhan', 'ky_ten')


def phieu(sinh, r):
    k = D.doc(sinh, r['y_chi_dao'], r['loai'], r['trich_yeu'], r['co_quan'])
    return F.tu(C.chuan(k[0], r['loai']), r['loai'], k[1]['hieu'], k[1]['ghi']) if k else None


def loi(r, p, q):
    """p: phiếu theo mô hình; q: phiếu theo đáp án. → danh sách (loại lỗi, chữ)."""
    lan = lambda dong, d, ph: any(len(d & set(K.am(z))) >= .85 * len(d) and len(set(K.am(ph)) & set(K.am(z))) > .5 * len(set(K.am(ph))) for _, z in dong)
    X = []; dong = [(o, x['t']) for o in ('boi_canh', 'viec') for x in p[o]]; W = set(K.am(' '.join([p['hop'], p['du'], p['cau_dan'], *(t for _, t in dong)]))); Wq = set(K.am(' '.join([q['hop'], q['du'], q['cau_dan'], *(x['t'] for o in ('boi_canh', 'viec') for x in q[o])])))
    for t, nh, c, ph in r['mau']:
        a = set(K.am(t))
        if nh in 'BVHM' and c != 'KHÔNG':
            if not K.co(ph, W): X += [('mất ý', ph)] if K.co(ph, Wq) else []
            elif nh in 'BV' and len(set(K.am(ph))) > 4:
                b = set(K.am(ph)); o_ = lambda f: next((o for o in ('viec', 'boi_canh') if any(len(b & set(K.am(x['t']))) >= .7 * len(b) for x in f[o])), None); u, v = o_(p), o_(q)
                if u and v and u != v: X.append(('nhầm phần', ph))
        elif nh == 'D' and len(a := set(K.am(re.sub(r'["“][^"”]*["”]', ' ', t)))) >= 3 and any(len(a & set(K.am(d))) >= .85 * len(a) for _, d in dong) and not any(len(a & set(K.am(x['t']))) >= .85 * len(a) for o in ('boi_canh', 'viec') for x in q[o]): X.append(('lọt lời dặn', t))
    for t, nh, c, ph in r['mau']:                                                       # mẩu lẫn: phần dặn đi kèm có lọt vào phiếu không
        if c == 'LẪN' and ph in t: d = set(K.am(t.replace(ph, ' '))) - set(K.am(ph)); X += [('lọt lời dặn', t)] if len(d) >= 3 and lan(dong + [('hop', p['hop'])], d, ph) and not lan([(o, x['t']) for o in ('boi_canh', 'viec') for x in q[o]] + [('hop', q['hop'])], d, ph) else []
    ch = lambda v: sorted(set(K.am(' '.join(v) if isinstance(v, list) else str(v or ''))))
    for o in O_:
        if o in q and ch(p.get(o)) != ch(q.get(o)):
            a, b = set(ch(p.get(o))), set(ch(q.get(o)))
            if len(a ^ b) > .2 * max(1, len(a | b)): X.append(('ô ' + o, f'{p.get(o)} ≠ {q.get(o)}'))
    return X


def main(f_de, f_doc, in_='0', ra=''):
    R = {r['id']: r for r in map(json.loads, open(f_de, encoding='utf-8'))}; T = [json.loads(l) for l in open(f_doc, encoding='utf-8')]; dem = collections.Counter(); hoi = collections.defaultdict(lambda: [0, 0]); S = []; IN = []
    for t in T:
        r = R[t['id']]; P = D.cat(r['y_chi_dao']); N = [x[1:] for x in r['mau']]; vang, _ = M.dap_an(P, N, r['o'], r['y_chi_dao'], r['loai']); q = phieu(vang, r); L = {h['loi']: h['ra'] for h in t['hoi']}
        def sinh(tin, n):
            x = L.get(D.ma_loi(tin))
            if x is None: raise KeyError('không có câu trả lời trong nhật ký')
            v, z = vang(tin, n), tin[-1]['content']
            if 'Xếp mỗi mẩu vào đúng một loại' in z: a, b, k = D.doc_nhan(x, len(P)), D.doc_nhan(v, len(P)), 'nhãn'
            elif 'người nhận văn bản có cần đọc được ý' in z: a, b, k = D.doc_can(x, len(P)), D.doc_can(v, len(P)), 'cần/không'
            else: return x
            hoi[k][0] += sum(i == j for i, j in zip(a, b)); hoi[k][1] += len(b); [dem.update([f'{k}: {j}→{i}']) for i, j in zip(a, b) if i != j]; return x
        try: p = phieu(sinh, r)
        except KeyError as e: dem[str(e)] += 1; continue
        if not p: dem['không đọc được'] += 1; S.append((r['id'], None)); continue
        X = loi(r, p, q); S.append((r['id'], len(X))); dem.update('LỖI ' + a for a, _ in X); IN.append((r['id'], X))
    v = [n for _, n in S if n is not None]; kq = {'so_phieu': len(S), 'loi_moi_phieu': round(sum(v) / max(1, len(v)), 2), 'trung_vi': statistics.median(v) if v else None, 'phieu_khong_loi': sum(n == 0 for n in v), 'dung_tung_cau': {k: f'{a}/{b} ({a / b:.1%})' for k, (a, b) in hoi.items()}, 'dem': dict(sorted(dem.items(), key=lambda x: -x[1])), 'tung_phieu': S}
    print(json.dumps({k: x for k, x in kq.items() if k != 'tung_phieu'}, ensure_ascii=False, indent=1))
    for i, X in IN[:int(in_)]: print(i, *(f'\n   [{a}] {b[:170]}' for a, b in X))
    if ra: json.dump(kq, open(ra, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


if __name__ == '__main__': main(*sys.argv[1:5])
