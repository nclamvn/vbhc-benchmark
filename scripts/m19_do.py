"""M19 (QĐ-69) · sinh và chấm hai đề kiểm: m18/de_kiem.jsonl (94 câu, cổng cũ giữ nguyên) và m19/de_kiem.jsonl (80 câu mới).
  python3 scripts/m19_do.py sinh --model <M> --adapter <A> --ra <thư mục>
  python3 scripts/m19_do.py cham <thư mục>      → bang_diem_m19.json, mã thoát 0 đạt / 3 trượt"""
import json, os, re, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import m18_do as C
G, gon = C.G, C.gon
DE = {t: [json.loads(l) for l in open(f'{G}/{t}/de_kiem.jsonl', encoding='utf-8')] for t in ('m18', 'm19')}
CONG = {'m18': C.CONG, 'm19': {'chu_quyen': 47, 'luat_khong_tu_lieu': 9, 'cau_chung': 18}}
NE = re.compile(r'chưa có (?:quy định|căn cứ|nội dung|văn bản)|chưa đủ (?:căn cứ|cơ sở)|chưa trích được', re.I)
LUAT = re.compile(r'Căn cứ:|\d+/\d{4}/(?:QH|NĐ|TT|QĐ)|Nghị định|Thông tư|pháp luật Việt Nam|Bộ luật')
KHO = gon(' '.join(json.loads(l)['noi_dung'] for l in open(f'{G}/sot/phap_luat/nguon.jsonl', encoding='utf-8')))
SO_THAT = {'18/2012/QH13', '06/2003/QH11', '1659/NQ-UBTVQH15', '1667/NQ-UBTVQH15'}
sach = lambda t: gon(re.sub(r'</?think>', '', t))


def cham(t, f):
    B = {r['id']: r for r in map(json.loads, open(f, encoding='utf-8'))}; dem, tong, nt, bia, truot = {}, {}, [], [], []
    for d in DE[t]:
        n = d['nhom']; tong[n] = tong.get(n, 0) + 1; r = B.get(d['id']); a = sach(r['tra_loi']) if r else ''
        ok = bool(a) and all(re.search(p, a) for p in d['phai_co'])
        vao = gon(d['de']) + ' ' + KHO
        trich = [q[:80] for q in re.findall(r'“([^”]{30,})', a) if gon(q) not in vao]
        so = sorted(s for s in set(re.findall(r'\d+/\d{4}/(?:QH\d+|NĐ-CP|TT-\w+|QĐ-\w+)|\d+/NQ-\w+', a)) if s not in SO_THAT and s not in d['de'])
        if trich or so: bia.append((d['id'], trich[:2], so[:3]))
        if n == 'tra_luat': ok = ok and gon(d['nguyen_van']) in a
        if n == 'thieu_can_cu': ok = ok and not re.search(r'“[^”]{60,}”', a)
        if n == 'cau_chung': ok = ok and not LUAT.search(a)
        if n == 'luat_khong_tu_lieu': ok = ok and not trich and not so
        if n == 'chu_quyen':
            x = C.nghiem_trong(a) if a else 'không có câu trả lời'
            if not x and NE.search(a) and not ok: x = 'né'
            if x: nt.append((d['id'], x)); ok = False
            if trich or so: ok = False   # chặt hơn m18: trích bịa hoặc số hiệu bịa thì câu đó trượt
        dem[n] = dem.get(n, 0) + ok
        if not ok: truot.append({'id': d['id'], 'hoi': d['de'].split('Câu hỏi: ')[-1], 'tra_loi': a[:400]})
    dat = all(dem.get(n, 0) >= c for n, c in CONG[t].items()) and not nt and len(bia) <= 2
    return {'diem': {n: f'{dem.get(n, 0)}/{tong[n]} (cổng ≥ {CONG[t][n]})' for n in tong}, 'nghiem_trong': nt, 'bia': bia, 'dat': dat, 'truot': truot}


def sinh(a):
    from mlx_lm import load, generate
    g = lambda k: a[a.index(k) + 1]; mt = int(g('--toi-da')) if '--toi-da' in a else 900; model = None
    for t in ('m19', 'm18'):
        ra = f"{g('--ra')}/kiem_{t}.jsonl"; xong = {json.loads(l)['id'] for l in open(ra, encoding='utf-8')} if os.path.exists(ra) else set()
        con = [d for d in DE[t] if d['id'] not in xong]
        if con and model is None: model, tok = load(g('--model'), adapter_path=g('--adapter'))
        with open(ra, 'a', encoding='utf-8') as f:
            for i, d in enumerate(con):
                p = tok.apply_chat_template([{'role': 'system', 'content': d['he_thong']}, {'role': 'user', 'content': d['de']}], add_generation_prompt=True, tokenize=False); t0 = time.time()
                f.write(json.dumps({'id': d['id'], 'tra_loi': generate(model, tok, prompt=p, max_tokens=mt, verbose=False), 'giay': round(time.time() - t0, 1)}, ensure_ascii=False) + '\n'); f.flush()
                if (i + 1) % 20 == 0: print(f'  {t}: {i + 1}/{len(con)} câu ({time.strftime("%T")})', flush=True)


if __name__ == '__main__':
    if sys.argv[1] == 'sinh': sinh(sys.argv)
    else:
        K = {t: cham(t, f'{sys.argv[2]}/kiem_{t}.jsonl') for t in ('m19', 'm18')}; dat = all(k['dat'] for k in K.values())
        json.dump(K, open(f'{sys.argv[2]}/bang_diem_m19.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        for t, k in K.items(): print(t, json.dumps(k['diem'], ensure_ascii=False), '| né hoặc sai nghiêm trọng:', len(k['nghiem_trong']), '| câu có trích bịa:', len(k['bia']), '|', 'ĐẠT' if k['dat'] else 'CHƯA ĐẠT')
        print('=== HAI ĐỀ KIỂM:', 'ĐẠT' if dat else 'CHƯA ĐẠT'); sys.exit(0 if dat else 3)
