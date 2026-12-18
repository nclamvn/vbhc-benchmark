"""QĐ-61 · đo VBHC v1 8B theo luật 13 (thiếu thì để trống, không điền sẵn) trên đầu ra công bố. Cách đo ghi trước trong DECISIONS.md QĐ-61.
  python3 scripts/do_luat13.py   → ket_qua/qd61/do_luat13.json, ket_qua/qd61/mau_kiem.jsonl (mẫu cờ cho AI kiểm độc lập)"""
import collections, json, os, random, re, sys
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(G); sys.path[:0] = ['scripts', 'ban_soan_thao']
import loi
BO = [('m3 T1', 'm3/test_de.jsonl', 'ket_qua/m7b/p20_qwen3_8b_tinh_chinh_v6.jsonl'), ('m12', 'm12/de.jsonl', 'ket_qua/m12/p20_v6_m11.jsonl')]
def ngay_de(de):
    m = re.search(r'Ngày ban hành:\s*ngày\s+(\d{1,2})\s+tháng\s+(\d{1,2})\s+năm\s+(\d{4})', de)
    return f'{int(m.group(3)):04d}-{int(m.group(2)):02d}-{int(m.group(1)):02d}' if m else ''
LOAI = ('ngay', 'so_lieu', 'ten_nguoi', 'don_vi')
def loai(c):
    if c['ma'] == 'ten_nguoi_tu_them': return 'ten_nguoi'
    if c['ma'] == 'don_vi_tu_them': return 'don_vi'
    return 'ngay' if loi.RE_NGAY_ND.search(c['doi_tuong']) else 'so_lieu'
KQ = {}; MAU = {'ten_nguoi': [], 'don_vi': []}
for ten, f_de, f_ra in BO:
    DE = {json.loads(l)['id']: json.loads(l) for l in open(f_de, encoding='utf-8')}
    RA = [json.loads(l) for l in open(f_ra, encoding='utf-8')]
    RA = [r for r in RA if r['id'] in DE and DE[r['id']]['nhiem_vu'] == 'T1' and isinstance(r.get('tra_loi'), str)]
    dem = collections.Counter(); vd = collections.defaultdict(list)
    for r in RA:
        de = DE[r['id']]['de']; co = [c for c in loi.kiem_noi_dung(r['tra_loi'], de, ngay_de(de), soan=True) if c['nhom'] == 'khong_co_trong_dau_vao']
        cac = {loai(c) for c in co}
        for k in cac: dem[k] += 1
        dem['bat_ky'] += bool(cac)
        for c in co:
            k = loai(c)
            if len(vd[k]) < 4: vd[k].append(c['doi_tuong'])
            if k in MAU: MAU[k].append({'id': r['id'], 'bo': ten, 'loai': k, 'doi_tuong': c['doi_tuong'], 'de': de,
                                        'ngu_canh': (lambda t, x: t[max(0, t.find(x) - 160): t.find(x) + len(x) + 80])(r['tra_loi'], c['doi_tuong'])})
    n = len(RA)
    KQ[ten] = {'so_ban': n, **{k: {'so_ban': dem[k], 'ty_le': round(dem[k] / n, 3)} for k in LOAI + ('bat_ky',)}, 'vi_du': dict(vd)}
tong = {'so_ban': sum(v['so_ban'] for v in KQ.values())}
for k in LOAI + ('bat_ky',):
    s = sum(v[k]['so_ban'] for v in KQ.values()); tong[k] = {'so_ban': s, 'ty_le': round(s / tong['so_ban'], 3)}
KQ['tong'] = tong
R = random.Random(20261218); mau = []
for k in ('ten_nguoi', 'don_vi'): mau += R.sample(MAU[k], min(25, len(MAU[k])))
KQ['so_co_trong_mau_kiem'] = {k: min(25, len(MAU[k])) for k in MAU}; KQ['so_co_toan_bo'] = {k: len(MAU[k]) for k in MAU}
os.makedirs('ket_qua/qd61', exist_ok=True)
json.dump(KQ, open('ket_qua/qd61/do_luat13.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
with open('ket_qua/qd61/mau_kiem.jsonl', 'w', encoding='utf-8') as f:
    for i, x in enumerate(mau): f.write(json.dumps({'stt': i + 1, **x}, ensure_ascii=False) + '\n')
print(json.dumps({k: v for k, v in KQ.items() if k != 'tong'} | {'tong': tong}, ensure_ascii=False, indent=1)[:3000])
