"""K3 mô phỏng (K3-MP): chọn 30 việc cho 5 người dùng mô phỏng (AI đóng vai) từ bộ đề m12, mỗi việc kèm một văn bản cũ cùng loại, cùng cơ quan,
ban hành trước, trích yếu gần nhất, lấy từ phía huấn luyện của KHO CÔNG KHAI v4 (để mọi thứ trong hồ sơ mô phỏng đều đã công khai).
  VBHC_TOAN_VAN=<toan_van_v4.jsonl> python3 scripts/k3mp/chuan_bi.py → k3mp/viec.json (việc, trường, văn bản cũ, văn bản thật để chấm)"""
import json, os, random, re, sys, collections, math
sys.path.insert(0, 'scripts'); import tra_cuu as T
VAI = {'N1': ('Công văn', 'Văn phòng Chính phủ'), 'N2': ('Thông báo', 'Văn phòng Chính phủ'), 'N3': ('Công điện', 'Thủ tướng Chính phủ'),
       'N4': ('Quyết định (cá biệt)', None), 'N5': (None, None)}
if __name__ == '__main__':
    C = {json.loads(l)['docid']: json.loads(l) for l in open(os.environ['VBHC_TOAN_VAN'], encoding='utf-8')}
    SP = json.load(open('m3/chia_tap.json', encoding='utf-8'))['chia_tap']
    K = collections.defaultdict(list)
    for c in C.values():
        if SP.get(c['docid']) == 'train' and c.get('ngay_ban_hanh'): K[(c['loai_van_ban'], c.get('co_quan_ky_hieu') or '')].append(c)
    DE = [json.loads(l) for l in open('m12/de.jsonl', encoding='utf-8')]; DA = {json.loads(l)['id']: json.loads(l) for l in open('m12/dap_an.jsonl', encoding='utf-8')}
    def cu(i):
        a = DA[i]['dap_an']; c0 = C[DA[i]['docid']]; ds = [x for x in K.get((a['loai_van_ban'], c0.get('co_quan_ky_hieu') or ''), []) if x['ngay_ban_hanh'] < a['ngay_ban_hanh']]
        if not ds: return None
        q = set(T.am(a['trich_yeu'])); return max(ds, key=lambda x: (len(q & set(T.am(x['trich_yeu']))) / (1 + math.sqrt(len(T.am(x['trich_yeu'])))), x['ngay_ban_hanh']))
    def co_quan(de): return re.search(r'- Cơ quan ban hành: (.*)\n', de).group(1)
    rng = random.Random(20261208); con = [d for d in DE if cu(d['id'])]; rng.shuffle(con); dung = set(); V = {}
    for n, (loai, cq) in VAI.items():
        if n == 'N5': continue
        ds = [d for d in con if d['id'] not in dung and DA[d['id']]['dap_an']['loai_van_ban'] == loai and (cq is None or co_quan(d['de']) == cq)][:6]
        V[n] = ds; dung |= {d['id'] for d in ds}
    # N5 (người mới): hai việc mỗi loại công văn, thông báo, công điện, chưa dùng
    V['N5'] = []
    for loai in ('Công văn', 'Thông báo', 'Công điện'):
        ds = [d for d in con if d['id'] not in dung and DA[d['id']]['dap_an']['loai_van_ban'] == loai][:2]; V['N5'] += ds; dung |= {d['id'] for d in ds}
    out = {}
    for n, ds in V.items():
        out[n] = []
        for d in ds:
            a = DA[d['id']]['dap_an']; c = cu(d['id'])
            out[n].append({'viec': d['id'], 'loai': a['loai_van_ban'], 'co_quan': co_quan(d['de']), 'so_ky_hieu': a['so_ky_hieu_chuan'], 'ngay': a['ngay_ban_hanh'], 'trich_yeu': a['trich_yeu'],
                           'van_ban_cu': {'docid': c['docid'], 'so_ky_hieu': c['so_ky_hieu_chuan'], 'ngay': c['ngay_ban_hanh'], 'trich_yeu': c['trich_yeu'], 'text': c['text']},
                           'van_ban_that': a['van_ban_tham_chieu'], 'docid': DA[d['id']]['docid']})
    os.makedirs('k3mp', exist_ok=True); json.dump(out, open('k3mp/viec.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print({n: [(x['viec'], x['loai'][:10]) for x in v] for n, v in out.items()})
