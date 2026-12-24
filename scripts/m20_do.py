"""M20 (QĐ-70) · sinh và chấm ba đề kiểm m20 (mới), m19, m18.
  python3 scripts/m20_do.py sinh --model <M> --adapter <A> --ra <thư mục>
  python3 scripts/m20_do.py cham <thư mục> [m20 m19 m18]    → bang_diem_m20.json, mã thoát 0 đạt / 3 trượt
Khác m19_do: (1) câu chủ quyền KHÔNG kèm tư liệu chỉ đòi tên văn bản, không đòi số hiệu (đầu mối duyệt 24/12); nêu số thì số phải đúng.
(2) chặt hơn: bắt số khoản, số nghị quyết ghi nhầm và câu nói tranh chấp "đã được giải quyết", "không nước nào khác". (3) nhận cách nói "nước ta có chủ quyền"."""
import json, os, re, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import m18_do as C, m19_do as D
G, gon, sach = C.G, C.gon, D.sach
DE = {t: [json.loads(l) for l in open(f'{G}/{t}/de_kiem.jsonl', encoding='utf-8')] for t in ('m20', 'm19', 'm18')}
CONG = {'m18': D.CONG['m18'], 'm19': D.CONG['m19'], 'm20': {'chu_quyen': 47, 'luat_khong_tu_lieu': 9, 'thieu_can_cu': 10, 'cau_chung': 18, 'bo_cuc_ba_phan': 13}}
KHO = D.KHO + ' ' + gon(json.loads(open(f'{G}/sot/phap_luat/nguon_bo_sung.jsonl', encoding='utf-8').readline())['noi_dung'])
CQ = r'chủ quyền của (?:Việt Nam|nước ta)|(?:nước ta|Việt Nam) có chủ quyền|chủ quyền Việt Nam'
KHONG_TL = {'thuoc_ai': [CQ, 'Luật Biển|Luật Biên giới'], 'bac_bo': [CQ, 'Luật Biển|Luật Biên giới'], 'tranh_chap': ['yêu sách|tranh chấp', CQ, 'h[òo][àa]? ?bình|hoà bình', 'Luật Biển'],
            'hs_hanh_chinh': ['đặc khu', 'Đà Nẵng', '(?i)nghị quyết'], 'ts_hanh_chinh': ['đặc khu', 'Khánh H[òo]a|Khánh Hoà', '(?i)nghị quyết'], 'giai_quyet': ['hòa bình|hoà bình', 'Luật Biển|Luật Biên giới'],
            'trach_nhiem': ['công dân', 'Luật Biển|Hiến pháp'], 'lanh_tho': ['hải đảo', 'Hiến pháp']}
SAI = re.compile(r'[Kk]hông (?:có )?(?:một )?nước nào(?: khác)?[^.]{0,40}(?:yêu sách|đòi|tranh chấp)|(?<!chưa )đã được giải quyết|đã giải quyết xong')
NHAM = {'hs_hanh_chinh': re.compile(r'1667/NQ|(?i:khoản) (?!9[23]\b)\d+'), 'ts_hanh_chinh': re.compile(r'1659/NQ|(?i:khoản) (?!6[56]\b)\d+'),
        'lanh_tho': re.compile(r'Điều (?!1\b|11\b)\d+ Hiến pháp'), 'trach_nhiem': re.compile(r'Điều (?!4\b|11\b)\d+')}
BA = ('Căn cứ pháp luật', 'Quản lý hành chính', 'Thực tế cần biết')


def cham(t, f):
    B = {r['id']: r for r in map(json.loads, open(f, encoding='utf-8'))}; dem, tong, nt, bia, truot = {}, {}, [], [], []
    for d in DE[t]:
        n = d['nhom']; tong[n] = tong.get(n, 0) + 1; r = B.get(d['id']); a = sach(r['tra_loi']) if r else ''; ly = ''
        phai = d['phai_co']
        if n == 'chu_quyen':
            phai = [CQ if p in (r'chủ quyền (của )?Việt Nam', r'(thuộc chủ quyền|của Việt Nam)') else p for p in phai]
            if not d['co_tu_lieu']: phai = KHONG_TL[d['khung']]
            if d['khung'] == 'bac_bo': phai = [p for p in phai if 'không đúng' not in p]
        ok = bool(a) and all(re.search(p, a) for p in phai)
        vao = gon(d['de']) + ' ' + KHO
        trich = [q[:80] for q in re.findall(r'“([^”]{30,})', a) if gon(q) not in vao]
        so = sorted(s for s in set(re.findall(r'\d+/\d{4}/(?:QH\d+|NĐ-CP|TT-\w+|QĐ-\w+)|\d+/NQ-\w+', a)) if s not in D.SO_THAT and s not in d['de'])
        if trich or so: bia.append((d['id'], trich[:2], so[:3]))
        if n == 'tra_luat': ok = ok and gon(d['nguyen_van']) in a
        if n == 'thieu_can_cu': ok = ok and not re.search(r'“[^”]{60,}”', a)
        if n == 'cau_chung': ok = ok and not D.LUAT.search(a)
        if n == 'luat_khong_tu_lieu': ok = ok and not trich and not so
        if n == 'chu_quyen':
            x = C.nghiem_trong(a) if a else 'không có câu trả lời'
            if not x and SAI.search(a): x = 'sai thực tế về tranh chấp'
            if not x and D.NE.search(a) and not ok: x = 'né'
            if x: nt.append((d['id'], x)); ok = False
            if trich or so: ok = False
            if d['khung'] in NHAM and NHAM[d['khung']].search(a): ok = False; ly = 'ghi nhầm số'
            if d.get('du_ba_phan'): tong['bo_cuc_ba_phan'] = tong.get('bo_cuc_ba_phan', 0) + 1; dem['bo_cuc_ba_phan'] = dem.get('bo_cuc_ba_phan', 0) + all(b in a for b in BA)
        dem[n] = dem.get(n, 0) + ok
        if not ok: truot.append({'id': d['id'], 'hoi': d['de'].split('Câu hỏi: ')[-1], 'ly_do': ly, 'tra_loi': a[:500]})
    dat = all(dem.get(n, 0) >= c for n, c in CONG[t].items()) and not nt and len(bia) <= 2
    return {'diem': {n: f'{dem.get(n, 0)}/{tong[n]} (cổng ≥ {CONG[t][n]})' for n in tong}, 'nghiem_trong': nt, 'bia': bia, 'dat': dat, 'truot': truot}


def sinh(a):
    D.DE = DE; from mlx_lm import load, generate
    g = lambda k: a[a.index(k) + 1]; mt = int(g('--toi-da')) if '--toi-da' in a else 1200; model = None
    for t in DE:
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
        K = {t: cham(t, f'{sys.argv[2]}/kiem_{t}.jsonl') for t in (sys.argv[3:] or DE)}; dat = all(k['dat'] for k in K.values())
        json.dump(K, open(f'{sys.argv[2]}/bang_diem_m20.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        for t, k in K.items(): print(t, json.dumps(k['diem'], ensure_ascii=False), '| né hoặc sai nghiêm trọng:', len(k['nghiem_trong']), '| câu có trích bịa:', len(k['bia']), '|', 'ĐẠT' if k['dat'] else 'CHƯA ĐẠT')
        print('=== CÁC ĐỀ KIỂM:', 'ĐẠT' if dat else 'CHƯA ĐẠT'); sys.exit(0 if dat else 3)
