"""QĐ-100 · Mở khóa và tính mốc: cách viết lại mới ("moi") so với cách cũ ("cu") trên cùng mô hình. python3 scripts/qd100_cong.py <thư mục có khoa1/2.json, nguoi1/2.jsonl> [<ra.json>]
Mốc viết trước khi đo: cả hai người đọc: bài có lỗi nặng của cách mới không quá 1/12 (QĐ-101: 1/20) và không nhiều hơn cách cũ; cách mới không thua quá 5/12 (QĐ-101: 8/20)."""
import collections, json, sys
G = sys.argv[1]; kq = {}; hon = {}
for n in (1, 2):
    K = json.load(open(f'{G}/khoa{n}.json')); R = [json.loads(l) for l in open(f'{G}/nguoi{n}.jsonl', encoding='utf-8') if l.strip()]; c = collections.Counter(); loi = {'moi': [], 'cu': []}; khac = {'moi': [], 'cu': []}
    if {r['id'] for r in R} != set(K) or len(R) != len(K): raise SystemExit(f'người {n}: thiếu hoặc thừa cặp')
    for r in R:
        m = dict(zip('XY', K[r['id']])); h = hon[n, r['id']] = m.get(r['hon'], 'ngang'); c[h] += 1; c[h + ' rõ'] += r['muc'] == 'ro'
        for x in 'XY': loi[m[x]] += [[r['id'], z] for z in r.get('loi_nang_' + x) or []]
        for f in ('han_sai_cho', 'lot_dan', 'viet_tat'):
            for z in r.get(f) or []: khac[m.get(z.strip()[:1], 'moi')].append([r['id'], f, z])
    kq[f'nguoi{n}'] = {'cap': len(R), 'hon': dict(c), 'bai_co_loi_nang': {b: len({i for i, _ in L}) for b, L in loi.items()}, 'loi_nang': loi, 'khac': khac}
N = [kq['nguoi1'], kq['nguoi2']]; I = {i for _, i in hon}; kq['hai_nguoi_trung_nhau'] = sum(hon[1, i] == hon[2, i] for i in I)
kq['cong'] = {'1. lỗi nặng cách mới không quá 1 bài': all(x['bai_co_loi_nang']['moi'] <= 1 for x in N), '2. không nhiều hơn cách cũ': all(x['bai_co_loi_nang']['moi'] <= x['bai_co_loi_nang']['cu'] for x in N), '3. cách mới thua không quá 5/12': all(x['hon'].get('cu', 0) <= 5 * x['cap'] / 12 for x in N)}
kq['DAT'] = all(kq['cong'].values()); print(json.dumps(kq, ensure_ascii=False, indent=1))
if len(sys.argv) > 2: json.dump(kq, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
