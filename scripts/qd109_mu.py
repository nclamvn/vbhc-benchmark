"""QĐ-109 · Mốc 4 của B11: gói phiếu của hai mô hình cho người chấm mù, rồi mở khóa và đếm lỗi.
  python3 scripts/qd109_mu.py goi <gói 30b> <gói b11> <hạt> <ra.jsonl> <khóa.json>
  python3 scripts/qd109_mu.py mo <khóa1.json> <chấm1.jsonl> <khóa2.json> <chấm2.jsonl> [ra.json]
Gói vào là đầu ra của qd99_phieu.py goi. Lỗi loại 1 (sai, bịa), 2 (thiếu nội dung), 3 (lời dặn lọt vào), 4 (sai ô) tính vào tổng; loại 5 (xếp chỗ) chỉ ghi."""
import collections, json, random, sys
doc = lambda f: [json.loads(l) for l in open(f, encoding='utf-8')]


def goi(a, b, hat, ra, khoa):
    A, B = ({v['id']: v for v in doc(f)} for f in (a, b)); R = random.Random(hat); I = sorted(A); assert I == sorted(B); K = {}; dao = [n < len(I) // 2 for n in range(len(I))]; R.shuffle(dao)
    with open(ra, 'w', encoding='utf-8') as f:
        for i, d in zip(I, dao):
            x, y = (B, A) if d else (A, B); K[i] = {'X': 'b11' if d else '30b', 'Y': '30b' if d else 'b11', 'giong_het': A[i]['phieu'] == B[i]['phieu']}; v = A[i]
            f.write(json.dumps({**{k: v[k] for k in ('id', 'loai', 'co_quan', 'trich_yeu', 'de')}, 'phieu_X': x[i]['phieu'], 'phieu_Y': y[i]['phieu']}, ensure_ascii=False) + '\n')
    json.dump(K, open(khoa, 'w'), ensure_ascii=False, indent=0); print(len(I), 'đề; hai phiếu giống hệt:', sum(k['giong_het'] for k in K.values()))


def mo(*x):
    ra = x[4] if len(x) > 4 else ''; KQ = {}; dat = []
    for n, (k, c) in enumerate(((x[0], x[1]), (x[2], x[3])), 1):
        K, C = json.load(open(k)), {r['id']: r for r in doc(c)}; assert set(K) == set(C), set(K) ^ set(C); L = {m: collections.Counter() for m in ('30b', 'b11')}; T = {}; hon = collections.Counter()
        for i, r in C.items():
            s = {K[i][b]: [int(e['loai']) for e in r['loi_' + b]] for b in 'XY'}; T[i] = {m: sum(e <= 4 for e in s[m]) for m in s}; hon[K[i].get(r['hon'], 'ngang')] += 1
            for m in s: L[m].update(s[m])
        tong = {m: sum(L[m][e] for e in (1, 2, 3, 4)) for m in L}; nang = {m: L[m][1] + L[m][2] for m in L}; a, b = tong['b11'] <= tong['30b'] * 2 / 3, nang['b11'] <= nang['30b']; dat.append(a and b)
        KQ[f'nguoi_{n}'] = {'tong': tong, 'nang': nang, 'theo_loai': {m: dict(sorted(L[m].items())) for m in L}, 'hon': dict(hon), 'sach': {m: sum(t[m] == 0 for t in T.values()) for m in L}, 'a': a, 'b': b, 'tung_de': T}; print(json.dumps({k: v for k, v in KQ[f'nguoi_{n}'].items() if k != 'tung_de'}, ensure_ascii=False))
    KQ['moc_4'] = all(dat); print('MỐC 4', 'ĐẠT' if all(dat) else 'KHÔNG ĐẠT')
    if ra: json.dump(KQ, open(ra, 'w'), ensure_ascii=False, indent=1)


if __name__ == '__main__': {'goi': goi, 'mo': mo}[sys.argv[1]](*sys.argv[2:])
