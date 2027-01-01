"""QĐ-112 · Gói bài cho người chấm mù và đếm theo mốc đã ghi.
  python3 scripts/qd112_cham.py goi <đề> <ra của qd112_do> <cau.jsonl> <tat.jsonl> <khóa.json>
  python3 scripts/qd112_cham.py dem <đề> <ra của qd112_do> <nhãn1> <nhãn2> <tắt1> <tắt2> <khóa.json> [ra.json]
Nhãn câu: dan, lan, nd (như QĐ-111). Chữ tắt: dung, sai."""
import collections, json, os, random, sys
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [G + '/tro_ly', G + '/ban_soan_thao', G + '/scripts']
doc = lambda f: [json.loads(l) for l in open(f, encoding='utf-8') if l.strip()]; ghi = lambda f, X: open(f, 'w', encoding='utf-8').write(''.join(json.dumps(x, ensure_ascii=False) + '\n' for x in X))


def hai_cach(y, nghia):
    """→ ({chữ tắt: nghĩa} của cách đoán cũ, của cách hỏi mô hình): chỉ những chữ bảng cố định không có."""
    import chu_tat as T, chuan_yeu_cau as C
    con = T.con_tat(y); y1 = C.mo_viet_tat(y); T.NGHIA.clear(); cu = {w: g for w, g in T.mo(y1, '', ep=True)[1] if w in con}; T.NGHIA.update(nghia); moi = {w: g for w, g in T.mo(y1, '', ep=True)[1] if w in con}; T.NGHIA.clear(); return cu, moi, con


def goi(de, ra, fc, ft, fk):
    from qd111_to import cac_cau
    R = {r['id']: r for r in doc(ra)}; A, B, K = [], [], {}; rd = random.Random(112)
    for v in doc(de):
        i = v['id']; r = R[i]; dau = {k: v[k] for k in ('id', 'loai', 'co_quan', 'trich_yeu')}; A.append({**dau, 'de': v['y_chi_dao'], 'cau': [{'k': n, 'o': o, 'c': c} for n, (o, c) in enumerate(cac_cau(r['phieu']), 1)]})
        cu, moi, _ = hai_cach(v['y_chi_dao'], r['nghia']); L = sorted({(w, g.lower()) for d in (cu, moi) for w, g in d.items()}); rd.shuffle(L); K[i] = {str(n): {'tat': w, 'nghia': g, 'cu': cu.get(w, '').lower() == g, 'moi': moi.get(w, '').lower() == g} for n, (w, g) in enumerate(L, 1)}; B.append({**dau, 'de': v['y_chi_dao'], 'chu_tat': [{'k': n, 'tat': w, 'nghia': g} for n, (w, g) in enumerate(L, 1)]})
    ghi(fc, A); ghi(ft, B); json.dump(K, open(fk, 'w'), ensure_ascii=False, indent=0); print(len(A), 'đề,', sum(len(x['cau']) for x in A), 'câu,', sum(len(x['chu_tat']) for x in B), 'chữ tắt')


def dem(de, ra, a, b, ta, tb, fk, out=''):
    import do_chac as H, doc_de as D, phieu as F
    from qd111_to import cac_cau
    R = {r['id']: r for r in doc(ra)}; A = [{r['id']: {int(k): z for k, z in r['nhan'].items()} for r in doc(f)} for f in (a, b)]; De = doc(de); N = len(De); KQ = {t: collections.Counter() for t in ('cu', 'phu', 'chinh')}; M = collections.Counter(); CT = []
    for v in De:
        i = v['id']; r = R[i]; L = cac_cau(r['phieu']); y = v['y_chi_dao']; P = D.cat(y); d = r['diem']; assert [c for _, c in L] == d['cau'], i; c_ = [c for _, c in L]
        p0 = H.tinh(y, c_, d['diem'], d['nhan'], d['can']); p1 = H.tinh(y, c_, d['diem'], d['nhan'], d['can'], r['b11']); W = H.trong_so(); assert all(set(x[i]) == set(range(1, len(L) + 1)) for x in A), i
        for n, c in enumerate(c_, 1):
            z = sorted((A[0][i][n], A[1][i][n])); assert set(z) <= {'dan', 'lan', 'nd'}; loai = 'dan' if z == ['dan', 'dan'] else 'lan' if 'nd' not in z else 'nd' if z == ['nd', 'nd'] else 'khac'; M[loai] += 1; to = {'cu': bool(F.kieu_nghi(c)), 'phu': p0[n - 1] > W['goc']['nguong'], 'chinh': p1[n - 1] > W['b11']['nguong']}
            for k in KQ: KQ[k][loai] += to[k]
            CT.append({'id': i, 'k': n, 'loai': loai, 'phu': p0[n - 1], 'chinh': p1[n - 1]})
    kq = {'so_de': N, 'cau_theo_nhan': dict(M)}
    for k, c in KQ.items(): tong = sum(c.values()); x = {'bat_dan': [c['dan'], M['dan'], round(c['dan'] / max(1, M['dan']), 3)], 'bat_lan': [c['lan'], M['lan'], round(c['lan'] / max(1, M['lan']), 3)], 'to_nham': c['nd'], 'to_nham_moi_phieu': round(c['nd'] / N, 2), 'to_nham_ti_le': round(c['nd'] / max(1, tong), 3), 'to_tong': tong}; x['dat'] = x['bat_dan'][2] >= .8 and x['bat_lan'][2] >= .5 and x['to_nham_moi_phieu'] <= 1 and x['to_nham_ti_le'] <= .25; kq[k] = x
    K = json.load(open(fk)); T = [{r['id']: r['cham'] for r in doc(f)} for f in (ta, tb)]; tat = {}
    for k in ('cu', 'moi'): X = [(i, n) for i in K for n, z in K[i].items() if z[k]]; s = [sum(t[i][n] == 'sai' for i, n in X) for t in T]; tat[k] = {'viet_du': len(X), 'sai': s, 'sai_moi_de': [round(x / N, 2) for x in s]}
    tat['dat'] = all(m <= c / 2 and m <= .5 * N for c, m in zip(tat['cu']['sai'], tat['moi']['sai'])); tat['cho_sai'] = [[i, K[i][n]['tat'], K[i][n]['nghia'], [k for k in ('cu', 'moi') if K[i][n][k]]] for i in K for n in K[i] if any(t[i][n] == 'sai' for t in T)]; kq['chu_tat'] = tat; print(json.dumps(kq, ensure_ascii=False, indent=1))
    if out: json.dump({**kq, 'chi_tiet': CT}, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)


if __name__ == '__main__': {'goi': goi, 'dem': dem}[sys.argv[1]](*sys.argv[2:])
