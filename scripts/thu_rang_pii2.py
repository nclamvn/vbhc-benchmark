"""Thử răng cổng che thông tin cá nhân với một bộ cài bất kỳ (định dạng {"cai":[{nhom,dang,cau,bi_mat}], "doi_chung":[{dang,cau,phai_con?}]}),
đo ba tầng: bộ che của kho; thêm lớp luật bổ sung; thêm lớp mô hình (scripts/che_mo_hinh.py).
Mỗi câu được chèn vào giữa một văn bản thật của kho v4; cổng chạy trên khung ±3 dòng quanh chỗ chèn (lớp mô hình vốn cắt văn bản theo dòng).
  python3 scripts/thu_rang_pii2.py <bộ cài.json> <kết quả.json> [--khong-mo-hinh]"""
import json, sys, os, collections, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import thu_rang_pii as TR, che_bo_sung as BS
def wilson(k, n, z=1.96):
    if not n: return [None, None]
    p = k / n; m = (p + z * z / (2 * n)) / (1 + z * z / n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n); return [round(100 * (m - h), 1), round(100 * (m + h), 1)]
def main():
    vao, ra = sys.argv[1], sys.argv[2]; mh = '--khong-mo-hinh' not in sys.argv
    if mh: import che_mo_hinh as MH
    d = json.load(open(vao, encoding='utf-8')); KHO = TR.nap_kho(len(d['cai']) + len(d['doi_chung'])); k = 0
    def khung(c, cau):
        D_ = c['text'].split('\n'); vt = len(D_) // 2; return '\n'.join(D_[max(0, vt - 3):vt] + [cau] + D_[vt:vt + 3])
    tang = [('kho', TR.che_kho), ('kho+bo_sung', lambda t: BS.che(TR.che_kho(t))[0])]
    if mh: tang.append(('kho+bo_sung+mo_hinh', lambda t: MH.che(BS.che(TR.che_kho(t))[0])[0]))
    N = collections.OrderedDict(); LOT = []; NHAM = []; DC = collections.Counter()
    for x in d['cai']:
        t = khung(KHO[k], x['cau']); k += 1; a = N.setdefault(x['nhom'], collections.Counter()); a['cai'] += 1
        for ten, f in tang:
            ok = x['bi_mat'] not in f(t); a[ten] += ok
            if ten == tang[-1][0] and not ok: LOT.append({'nhom': x['nhom'], 'dang': x['dang'], 'cau': x['cau'], 'bi_mat': x['bi_mat']})
    for x in d['doi_chung']:
        t = khung(KHO[k], x['cau']); k += 1; giu = x.get('phai_con') or x['cau']
        for ten, f in tang:
            ok = giu in f(t); DC[ten] += ok
            if ten == tang[-1][0] and not ok: NHAM.append({'dang': x['dang'], 'cau': x['cau'], 'phai_con': giu})
    kq = {'bo_cai': vao, 'so_cai': len(d['cai']), 'so_doi_chung': len(d['doi_chung']), 'tang': {}, 'theo_nhom': {}, 'lot_tang_cuoi': LOT, 'che_nham_tang_cuoi': NHAM}
    for ten, _ in tang:
        tong = sum(a[ten] for a in N.values()); kq['tang'][ten] = {'bat': tong, 'ty_le': round(100 * tong / len(d['cai']), 1), 'wilson95': wilson(tong, len(d['cai'])),
                                                                   'doi_chung_con_nguyen': DC[ten], 'che_nham_wilson95': wilson(len(d['doi_chung']) - DC[ten], len(d['doi_chung']))}
    for nh, a in N.items(): kq['theo_nhom'][nh] = {'cai': a['cai'], **{ten: a[ten] for ten, _ in tang}, 'wilson95_tang_cuoi': wilson(a[tang[-1][0]], a['cai'])}
    json.dump(kq, open(ra, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(' | '.join(f"{ten}: {v['bat']}/{len(d['cai'])} = {v['ty_le']}% {v['wilson95']}, đối chứng còn nguyên {v['doi_chung_con_nguyen']}/{len(d['doi_chung'])}" for ten, v in kq['tang'].items()))
    for nh, v in kq['theo_nhom'].items(): print(f"  {nh:22s}", ' '.join(f"{v[ten]:3d}" for ten, _ in tang), f"/{v['cai']}  tầng cuối Wilson {v['wilson95_tang_cuoi']}")
if __name__ == '__main__': main()
