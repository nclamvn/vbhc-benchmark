"""QĐ-111 · Đo phần tô dòng nghi là lời dặn trên đề mới, và đo lại QĐ-110.
  python3 scripts/qd111_to.py cau <đề> <nhật ký 30b> <ra.jsonl>                         từng câu trên phiếu, cho người chấm xếp loại (không cho thấy chỗ nào được tô)
  python3 scripts/qd111_to.py dem <đề> <nhật ký 30b> <nhật ký b11> <nhãn1> <nhãn2> [ra.json]   mốc 1 đến 4
  python3 scripts/qd111_to.py cap <phiếu cũ> <phiếu mới> <hạt> <ra.jsonl> <khóa.json>       hai phiếu X, Y trộn ngẫu nhiên
  python3 scripts/qd111_to.py mo <khóa1> <chấm1> <khóa2> <chấm2> [ra.json]                  mốc 5
Nhãn của người chấm: dan (cả câu là lời nói riêng với người soạn), lan (nội dung có dính cụm lời dặn), nd (nội dung). Mốc ghi ở DECISIONS, QĐ-111."""
import collections, json, os, random, sys
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [G + '/tro_ly', G + '/ban_soan_thao', G + '/scripts']
doc = lambda f: [json.loads(l) for l in open(f, encoding='utf-8') if l.strip()]; ghi = lambda f, X: open(f, 'w', encoding='utf-8').write(''.join(json.dumps(x, ensure_ascii=False) + '\n' for x in X))


def doc_phieu(v, h, b11=None):
    """Phát lại đúng đường đi của trợ lý → (phiếu, chỗ tô)."""
    import bo_o, chuan_yeu_cau as C, doc_de as D, phieu as F, qd99_phieu as Q
    F.TO_THEM = True                                                                  # đo đúng cách tô của QĐ-111, trong trợ lý thì đang tắt
    y, lo = v['y_chi_dao'], v['loai']; k = D.doc(Q.phat_lai(h['hoi']), y, lo, v['trich_yeu'], v['co_quan']); yc = C.chuan(k[0] if k else y, lo); d = k[1] if k else {'hieu': [], 'ghi': []}; p = bo_o.bo(F.tu(yc, lo, d['hieu'], d['ghi']), y, lo, v['co_quan'], v['trich_yeu'], d.get('tho') or []); mau = d.get('mau') or []
    if b11: P = D.cat(y); T = [x['ra'] for x in b11['hoi']]; mau = [(*m, (n, c)) for m, n, c in zip(mau, D.doc_nhan(T[0], len(P)), D.doc_can(T[1], len(P)))] if len(T) > 1 else mau
    return p, F.soat(y, p, lo, v['trich_yeu'], mau)


def cac_cau(p):
    import phieu as F
    return [(o, c) for o in ('boi_canh', 'viec') for d in F.sach(p)[o] for c in F._cau(d['t'])]


def cau(de, nk, ra):
    H = {r['id']: r for r in doc(nk)}; X = []
    for v in doc(de): L = cac_cau(doc_phieu(v, H[v['id']])[0]); X.append({**{k: v[k] for k in ('id', 'loai', 'co_quan', 'trich_yeu')}, 'de': v['y_chi_dao'], 'cau': [{'k': n, 'o': o, 'c': c} for n, (o, c) in enumerate(L, 1)]})
    ghi(ra, X); print(len(X), 'đề,', sum(len(x['cau']) for x in X), 'câu')


def dem(de, n30, n11, a, b, ra=''):
    import phieu as F
    H, B = ({r['id']: r for r in doc(f)} for f in (n30, n11)); A = [{r['id']: {int(k): z for k, z in r['nhan'].items()} for r in doc(f)} for f in (a, b)]; KQ = {t: collections.Counter() for t in ('cu', 'moi', 'moi_b11')}; M = collections.Counter(); CT = []; De = doc(de)
    for v in De:
        i = v['id']; p, s = doc_phieu(v, H[i]); q, s2 = doc_phieu(v, H[i], B[i]); L = cac_cau(p); to = {t: {(o, g[0]) for o in ('boi_canh', 'viec') for d in z[o] for g in d} for t, z in (('moi', s), ('moi_b11', s2))}; to['cu'] = {(o, c) for o, c in L if F.kieu_nghi(c)}
        assert all(set(x[i]) == set(range(1, len(L) + 1)) for x in A), (i, len(L))
        for n, oc in enumerate(L, 1):
            z = sorted((A[0][i][n], A[1][i][n])); assert set(z) <= {'dan', 'lan', 'nd'}; loai = 'dan' if z == ['dan', 'dan'] else 'lan' if 'nd' not in z else 'nd' if z == ['nd', 'nd'] else 'khac'; M[loai] += 1
            for t in KQ: KQ[t][loai] += oc in to[t]
            CT.append({'id': i, 'k': n, 'loai': loai, 'to': [t for t in KQ if oc in to[t]]})
    N = len(De); r = {'so_de': N, 'cau_theo_nhan': dict(M)}
    for t, c in KQ.items(): tong = sum(c.values()); r[t] = {'bat_dan': [c['dan'], M['dan'], round(c['dan'] / max(1, M['dan']), 3)], 'bat_lan': [c['lan'], M['lan'], round(c['lan'] / max(1, M['lan']), 3)], 'to_nham': c['nd'], 'to_nham_moi_phieu': round(c['nd'] / N, 2), 'to_nham_ti_le': round(c['nd'] / max(1, tong), 3), 'to_tong': tong, 'hai_nguoi_khac_y': c['khac']}
    m, mb = r['moi'], r['moi_b11']; r['moc'] = {'1': m['bat_dan'][2] >= .8, '2': m['bat_lan'][2] >= .5, '3': m['to_nham_moi_phieu'] <= 1 and m['to_nham_ti_le'] <= .25, '4_b11': mb['bat_dan'][2] - m['bat_dan'][2] >= .1 and mb['to_nham_moi_phieu'] - m['to_nham_moi_phieu'] <= .5}; r['chi_tiet'] = CT
    print(json.dumps({k: z for k, z in r.items() if k != 'chi_tiet'}, ensure_ascii=False, indent=1))
    if ra: json.dump(r, open(ra, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)


def cap(a, b, hat, ra, khoa):
    A, B = ({v['id']: v for v in doc(f)} for f in (a, b)); R = random.Random(hat); I = sorted(A); assert I == sorted(B); K, X = {}, []; dao = [n < len(I) // 2 for n in range(len(I))]; R.shuffle(dao)
    for i, d in zip(I, dao): x, y = (B, A) if d else (A, B); K[i] = {'X': 'moi' if d else 'cu', 'Y': 'cu' if d else 'moi'}; v = A[i]; X.append({**{k: v[k] for k in ('id', 'loai', 'co_quan', 'trich_yeu', 'de')}, 'phieu_X': x[i]['phieu'], 'phieu_Y': y[i]['phieu']})
    ghi(ra, X); json.dump(K, open(khoa, 'w'), ensure_ascii=False, indent=0); print(len(I), 'đề; hai phiếu giống hệt:', sum(A[i]['phieu'] == B[i]['phieu'] for i in I))


def mo(*x):
    KQ = {}; dat = []
    for n, (k, c) in enumerate(((x[0], x[1]), (x[2], x[3])), 1):
        K, C = json.load(open(k)), {r['id']: r for r in doc(c)}; assert set(K) == set(C); L = {m: collections.Counter() for m in ('cu', 'moi')}; T = {}; hon = collections.Counter()
        for i, r in C.items():
            s = {K[i][b]: [int(e['loai']) for e in r['loi_' + b]] for b in 'XY'}; T[i] = {m: sum(e <= 4 for e in s[m]) for m in s}; hon[K[i].get(r['hon'], 'ngang')] += 1
            for m in s: L[m].update(s[m])
        tong = {m: sum(L[m][e] for e in (1, 2, 3, 4)) for m in L}; nang = {m: L[m][1] + L[m][2] for m in L}; ok = tong['moi'] <= .8 * tong['cu'] and nang['moi'] <= nang['cu']; dat.append(ok); KQ[f'nguoi_{n}'] = {'tong': tong, 'nang': nang, 'theo_loai': {m: dict(sorted(L[m].items())) for m in L}, 'hon': dict(hon), 'dat': ok, 'tung_de': T}; print(json.dumps({k: v for k, v in KQ[f'nguoi_{n}'].items() if k != 'tung_de'}, ensure_ascii=False))
    KQ['moc_5'] = all(dat); print('MỐC 5', 'ĐẠT' if all(dat) else 'KHÔNG ĐẠT')
    if len(x) > 4: json.dump(KQ, open(x[4], 'w'), ensure_ascii=False, indent=1)


if __name__ == '__main__': {'cau': cau, 'dem': dem, 'cap': cap, 'mo': mo}[sys.argv[1]](*sys.argv[2:])
