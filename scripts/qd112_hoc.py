"""QĐ-112 · Học bộ trọng số của tro_ly/do_chac.json từ đề đã có nhãn (L, N). Hồi quy logistic, 14 số đo mỗi câu. Kiểm chéo theo đề rồi mới học trên cả hai bộ.
  python3 scripts/qd112_hoc.py <việc.jsonl> <ra của qd112_thu.jsonl> <nhãn.json {"id|k": "dan|lan|nd"}> <nhật ký b11 …>"""
import collections, json, os, random, sys
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [G + '/tro_ly', G + '/ban_soan_thao', G + '/scripts']
import numpy as np, do_chac as H, doc_de as D, sap_de as S
from sklearn.linear_model import LogisticRegression
doc = lambda f: [json.loads(l) for l in open(f, encoding='utf-8')]


def main(viec, thu, nhan, *b11):
    V = {v['id']: v for v in doc(viec)}; R = collections.defaultdict(dict); NH = json.load(open(nhan)); B = {r['id']: r for f in b11 for r in doc(f)}; Y = []
    for r in doc(thu): R[r['viec']][r['id']] = r
    for i, v in V.items():
        P = D.cat(v['y']); W = [set(S.tieng(p['t'])) for p in P]; t = [x['ra'] for x in B[i]['hoi']]; nb, cb = D.doc_nhan(t[0], len(P)), D.doc_can(t[1], len(P)); ab = R['ab'][i]
        for n, (o, c, d) in enumerate(zip(v['o'], v['cau'], R['cau'][i]['diem']), 1):
            g = NH.get(f'{i}|{n}')
            if o == 'dan' or g not in ('dan', 'lan', 'nd'): continue
            k = H.khop_mau(c, W); Y.append({'id': i, 'g': g, 'f': H.dac_trung(c, d, ab['nhan'][k] if k is not None else None, ab['can'][k] if k is not None else None), 'b': [1. * (k is not None and nb[k] == 'D'), 1. * (k is not None and cb[k] == 'K'), 1. * (k is not None and cb[k] == 'L')]})
    def hoc(Z, co_b): X = np.array([y['f'] + (y['b'] if co_b else []) for y in Z]); m, s = X.mean(0), X.std(0) + 1e-9; l = LogisticRegression(C=.3, max_iter=3000).fit((X - m) / s, [y['g'] != 'nd' for y in Z]); return {'tb': m.round(5).tolist(), 'do_lech': s.round(5).tolist(), 'he_so': l.coef_[0].round(5).tolist(), 'chan': round(float(l.intercept_[0]), 5)}
    I = sorted(V); ra = {}
    for ten, co_b in (('goc', 0), ('b11', 1)):
        s = collections.defaultdict(list)
        for hat in range(6):                                                         # kiểm chéo 8 phần, 6 lần chia khác nhau, lấy trung bình
            J = I[:]; random.Random(hat).shuffle(J)
            for k in range(8): T = set(J[k::8]); H._T[ten] = hoc([y for y in Y if y['id'] not in T], co_b); [s[n].append(H.xac_suat(y['f'] + (y['b'] if co_b else []), ten)) for n, y in enumerate(Y) if y['id'] in T]
        q = [sum(s[n]) / len(s[n]) for n in range(len(Y))]; nd = sorted((a for a, y in zip(q, Y) if y['g'] == 'nd'), reverse=True); ng = nd[int(.8 * len(I))]; h = lambda g: sum(a > ng for a, y in zip(q, Y) if y['g'] == g); tong = collections.Counter(y['g'] for y in Y)
        print(f"{ten}: {len(Y)} câu, kiểm chéo ở mức nhầm {h('nd') / len(I):.2f} câu/phiếu ({h('nd') / (h('nd') + h('dan') + h('lan')):.0%} số câu tô): bắt lời dặn {h('dan')}/{tong['dan']} = {h('dan') / tong['dan']:.0%}, câu lẫn {h('lan')}/{tong['lan']} = {h('lan') / tong['lan']:.0%}; ngưỡng {ng:.3f}")
        ra[ten] = {**hoc(Y, co_b), 'nguong': round(ng, 4)}
    json.dump({'_': 'QĐ-112: trọng số học từ 48 đề L, N; ngưỡng chọn ở mức nhầm 0,8 câu mỗi phiếu khi kiểm chéo', **ra}, open(G + '/tro_ly/do_chac.json', 'w'), ensure_ascii=False, indent=1)


if __name__ == '__main__': main(*sys.argv[1:])
