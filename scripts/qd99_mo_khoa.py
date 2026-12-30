"""QĐ-99 · Mở khóa tên X/Y của hai người đọc mù và tính cổng 4a, 4b, 5, 6. python3 scripts/qd99_mo_khoa.py <thư mục có khoa1.json, khoa2.json, nguoi1.jsonl, nguoi2.jsonl> [<ra.json>]"""
import collections, json, sys
G = sys.argv[1]; kq = {}; hon = {}
for n in (1, 2):
    K = json.load(open(f'{G}/khoa{n}.json')); R = [json.loads(l) for l in open(f'{G}/nguoi{n}.jsonl', encoding='utf-8') if l.strip()]
    c, bai, so, C = collections.Counter(), collections.Counter(), collections.Counter(), collections.defaultdict(list); loi = collections.defaultdict(list)
    for r in R:
        m = dict(zip('XY', K[r['id']])); h = m.get(r['hon'], 'ngang'); hon[n, r['id']] = h; c[h] += 1; c[h + ' rõ'] += r['muc'] == 'ro'
        for x in 'XY':
            L = r.get('loi_nang_' + x) or []; bai[m[x]] += bool(L); so[m[x]] += len(L); loi[m[x]] += [[r['id'], z] for z in L]
        for f in ('han_sai_cho', 'lot_dan', 'viet_tat'):
            for z in r.get(f) or []: C[f, m.get(z.strip()[:1], '?')].append([r['id'], z])
    kq[f'nguoi{n}'] = {'cap': len(R), 'hon': dict(c), 'bai_co_loi_nang': dict(bai), 'tong_loi_nang': dict(so), **{f'{f} {b}': len({i for i, _ in v}) for (f, b), v in C.items()}, 'chi_tiet': {f'{f} {b}': v for (f, b), v in C.items()}, 'loi_nang': dict(loi)}
I = {i for _, i in hon}; kq['hai_nguoi_trung_nhau'] = sum(hon[1, i] == hon[2, i] for i in I); kq['ca_hai_chon'] = dict(collections.Counter(hon[1, i] for i in I if hon[1, i] == hon[2, i]))
kq['cong'] = {'4a. X hơn từ 60% ở cả hai người': all(kq[f'nguoi{n}']['hon'].get('14b', 0) >= .6 * kq[f'nguoi{n}']['cap'] for n in (1, 2)), '4b. X không ngày, hạn, số sai chỗ': all(not kq[f'nguoi{n}'].get('han_sai_cho 14b') for n in (1, 2)), '5. lọt dặn, viết tắt của X mỗi loại không quá 1': all(kq[f'nguoi{n}'].get(f + ' 14b', 0) <= 1 for n in (1, 2) for f in ('lot_dan', 'viet_tat')), '6. bài X có lỗi nặng không quá 10': all(kq[f'nguoi{n}']['bai_co_loi_nang'].get('14b', 0) <= 10 for n in (1, 2))}
print(json.dumps(kq, ensure_ascii=False, indent=1))
if len(sys.argv) > 2: json.dump(kq, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
