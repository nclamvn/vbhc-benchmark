"""QĐ-106 · Kiểm dữ liệu: thay mô hình bằng đáp án, phần mềm lắp ra phiếu có đủ nội dung và sạch lời dặn không. python3 scripts/m26_kiem.py <đề ghép.jsonl> [in]"""
import collections, json, os, re, sys
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [os.path.join(G, x) for x in ('scripts', 'tro_ly', 'ban_soan_thao')]
import doc_de as D, chuan_yeu_cau as C, phieu as F, m26_ghep as M
am = lambda t: [w for w in re.findall(r'[\wÀ-ỹ]+', C.mo_viet_tat(t).lower()) if len(w) > 1]
def co(mau, chu):
    a = am(mau); return not a or sum(w in chu for w in a) >= .8 * len(a)


def main(f, in_=''):
    dem = collections.Counter(); X = []
    for r in map(json.loads, open(f, encoding='utf-8')):
        P = D.cat(r['y_chi_dao']); sinh, _ = M.dap_an(P, [x[1:] for x in r['mau']], r['o'], r['y_chi_dao'], r['loai']); k = D.doc(sinh, r['y_chi_dao'], r['loai'], r['trich_yeu'], r['co_quan']); yc = C.chuan(k[0], r['loai']); p = F.tu(yc, r['loai'], k[1]['hieu'], k[1]['ghi'])
        chu = ' '.join([p['hop'], p['du'], p['cau_dan'], *(x['t'] for o in ('boi_canh', 'viec') for x in p[o])]); W = set(am(chu)); dong = [x['t'] for o in ('boi_canh', 'viec') for x in p[o]]; thieu, lot = [], []
        for t, nh, c, ph in r['mau']:
            if nh in 'BVHM' and c != 'KHÔNG': dem['nội dung'] += 1; ok = co(ph, W); dem['nội dung có'] += ok; thieu += [] if ok else [(nh, ph)]
            if c == 'LẪN' and ph in t:
                d = set(am(t.replace(ph, ' '))) - set(am(ph)); n = set(am(ph)); l = len(d) >= 3 and any(len(d & set(am(z))) >= .85 * len(d) and len(n & set(am(z))) > .5 * len(n) for z in dong + [p['hop'], p['cau_dan']]); dem['mẩu lẫn'] += 1; dem['mẩu lẫn lọt phần dặn'] += l; lot += [t] if l else []
            t = re.sub(r'["“][^"”]*["”]', ' ', t)                             # chữ trích từ chính nội dung để trong ngoặc kép thì không tính
            if nh == 'D' and len(am(t)) >= 4: dem['lời dặn'] += 1; l = any(len(set(am(t)) & set(am(d))) >= .85 * len(set(am(t))) for d in dong); dem['lời dặn lọt'] += l; lot += [t] if l else []
        for o, v in (('GUI', p['gui']), ('KY', p['ky_ten'])):
            if r['o'].get(o): dem[o] += 1; dem[o + ' đúng'] += co(r['o'][o].split('; ')[0] if o == 'GUI' else ' '.join(r['o'][o].split()[-2:]), set(am(v)))
        if thieu or lot: X.append((r['id'], thieu, lot))
    print(dict(dem)); print(f"nội dung vào phiếu {dem['nội dung có'] / max(1, dem['nội dung']):.1%}; lời dặn lọt {dem['lời dặn lọt']}/{dem['lời dặn']}")
    for x in X[:int(in_ or 0)]: print(x[0], '\n   THIẾU', [(a, b[:110]) for a, b in x[1]][:4], '\n   LỌT', [t[:110] for t in x[2]][:4])
    return dem


if __name__ == '__main__': main(*sys.argv[1:3])
