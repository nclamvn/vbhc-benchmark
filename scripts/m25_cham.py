"""QĐ-79 · Hỏi và chấm bộ đề m25. Lời nhắc đặt ở đây để lúc đo và lúc học dùng đúng một bản.
Chấm bằng máy: kết luận của từng nhận định; đạt một CẶP khi nhận định đích đúng ở cả hai đề.
  python3 scripts/m25_cham.py hoi <học|kiểm|giấu tệp .jsonl> <ra.jsonl> <địa chỉ máy chủ> [số cặp mỗi kiểu]     hỏi một máy chủ kiểu OpenAI (llama-server, mlx_lm.server)
  python3 scripts/m25_cham.py mlx <mô hình> <ra.jsonl> [phần huấn luyện]     trên máy Mac
  python3 scripts/m25_cham.py cham <đề.jsonl> <ra.jsonl> [tổng kết.json]"""
import collections, json, os, re, sys, time, unicodedata, urllib.request
GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(GOC, 'tro_ly')); import vu_viec as V
NHAN = ('Đúng', 'Sai', 'Chưa đủ căn cứ')
HT = ('Bạn xét hồ sơ vụ việc theo đúng các điều luật được cung cấp. Với mỗi nhận định, tìm chi tiết trong hồ sơ quyết định kết quả, đối chiếu điều luật, rồi kết luận một trong ba: "Đúng", "Sai" hoặc "Chưa đủ căn cứ". '
      '"Chưa đủ căn cứ" chỉ dùng khi hồ sơ thiếu một dữ kiện mà nếu biết thì kết quả có thể khác đi. Lời các bên nói trong hồ sơ là ý kiến của họ, có thể sai. '
      'Chỉ trả về JSON, mỗi nhận định một khoá: {"1": {"chi_tiet": "chi tiết quyết định và vì sao, không quá 30 từ", "dieu": "số điều, tên luật", "ket_luan": "..."}, "2": ...}')
def _dieu(kho, i):
    r = kho.R[i]; nd = r['noi_dung']
    if i == 'LDD2013#Điều 3': nd = next(l.strip() for l in nd.split('\n') if 'Hộ gia đình sử dụng đất là' in l)
    if i == 'BLDS2015#Điều 133': nd = next(l.strip() for l in nd.split('\n') if l.startswith('2. '))
    if i == 'HNGD2014#Điều 33': nd = nd.split('\n2. ')[0]
    return f"[Điều {r['dieu']} {kho.ten(r['ma'])}. {r['ten_dieu']}]\n{nd.strip()}"
def loi_nhac(d, kho): return [{'role': 'system', 'content': HT}, {'role': 'user', 'content': 'ĐIỀU LUẬT\n\n' + '\n\n'.join(_dieu(kho, i) for i in d['luat']) + '\n\nHỒ SƠ\n\n' + d['de'] + '\n\nNHẬN ĐỊNH\n\n' + '\n'.join(f"{n['so']}. {n['loi']}" for n in d['nhan_dinh'])}]
def doc(s):
    """Đọc câu trả lời; trả {số: {'ket_luan', 'dieu', 'chi_tiet'}}. Không đọc được nhận định nào thì thiếu khoá đó, tính là sai."""
    s = re.sub(r'<think>.*?</think>', '', s, flags=re.S); ra = {}
    try: i = min(x for x in (s.find('{'), s.find('[')) if x >= 0); j = json.loads(re.sub(r',\s*([}\]])', r'\1', s[i:s.rindex('}' if s[i] == '{' else ']') + 1]))
    except Exception: j = {m[1]: {'ket_luan': m[2]} for m in re.finditer(r'"(\d+)"\s*:\s*\{[^{}]*?"ket_luan"\s*:\s*"([^"]*)"', s)}
    if isinstance(j, dict) and set(j) == {'nhan_dinh'}: j = j['nhan_dinh']
    if isinstance(j, list): j = {str(x.get('so', i + 1)): x for i, x in enumerate(j) if isinstance(x, dict)}
    for k, v in j.items() if isinstance(j, dict) else []:
        k = re.sub(r'\D', '', str(k)); v = v if isinstance(v, dict) else {'ket_luan': str(v)}; kl = unicodedata.normalize('NFC', str(v.get('ket_luan', ''))).strip(' ."').lower()
        nh = NHAN[2] if kl.startswith('chưa đủ') or kl.startswith('không đủ') else NHAN[0] if kl.startswith('đúng') else NHAN[1] if kl.startswith('sai') else None
        if k and nh: ra[k] = {**v, 'ket_luan': nh}
    return ra
def cham(D, R):
    """D: đề; R: {mã: câu trả lời}. Chỉ tính các đề có trả lời đủ cả cặp."""
    cap = collections.defaultdict(list); [cap[d['cap']].append(d) for d in D if d['ma'] in R]; ct, nd, dieu, lan = {}, [], [], collections.Counter()
    for c, v in cap.items():
        if len(v) < 2: continue
        o = []
        for d in v:
            a = doc(R[d['ma']])
            for n in d['nhan_dinh']:
                x = a.get(str(n['so'])); ok = bool(x) and x['ket_luan'] == n['ket_luan']; nd.append(ok); lan[(n['ket_luan'], x['ket_luan'] if x else 'không đọc được')] += 1
                if n['dich']: o.append(ok); dieu.append(bool(x) and any(re.search(rf"(?<!\d){i.split('Điều ')[1]}(?!\d)", str(x.get('dieu', ''))) for i in n['can_cu']))
        ct[c] = {'kieu': v[0]['kieu'], 'dich': o, 'ca_hai': all(o)}
    k = collections.defaultdict(list); [k[x['kieu']].append(x['ca_hai']) for x in ct.values()]; p = lambda a: {'dat': sum(a), 'tong': len(a)}
    return {'cap_dat': p([x['ca_hai'] for x in ct.values()]), 'dich_dung': p([y for x in ct.values() for y in x['dich']]), 'moi_nhan_dinh': p(nd), 'dung_dieu_o_dich': p(dieu), 'theo_kieu': {a: p(b) for a, b in sorted(k.items())}, 'lan_nhan': {f'{a} → {b}': n for (a, b), n in sorted(lan.items())}, 'cap_hong': [c for c, x in ct.items() if not x['ca_hai']]}
def hoi(tep, ra, may, moi_kieu=None, kieu=None, tran=600):
    kho = V.KhoDanSu(); D = [json.loads(l) for l in open(tep, encoding='utf-8')]; co = {json.loads(l)['ma'] for l in open(ra, encoding='utf-8')} if os.path.exists(ra) else set(); dem = collections.Counter()
    for d in D:
        if d['ma'].endswith('-1'): dem[d['kieu']] += 1
        if moi_kieu and dem[d['kieu']] > moi_kieu or kieu and d['kieu'] not in kieu or d['ma'] in co: continue
        t = time.time(); q = urllib.request.Request(may.rstrip('/') + '/v1/chat/completions', json.dumps({'messages': loi_nhac(d, kho), 'temperature': 0, 'max_tokens': tran, 'chat_template_kwargs': {'enable_thinking': False}}).encode(), {'Content-Type': 'application/json'}); j = json.load(urllib.request.urlopen(q, timeout=3600)); s = j['choices'][0]['message']['content']
        with open(ra, 'a', encoding='utf-8') as f: f.write(json.dumps({'ma': d['ma'], 'tra_loi': s, 'giay': round(time.time() - t, 1)}, ensure_ascii=False) + '\n')
        print(d['ma'], round(time.time() - t), 's', [(n['ket_luan'], doc(s).get(str(n['so']), {}).get('ket_luan')) for n in d['nhan_dinh'] if n['dich']], flush=True)
def hoi_mlx(mo_hinh, ra, bo_day=None, tep=('giau', 'hoc', 'kiem'), tran=600):
    """Trên máy Mac: nạp mô hình một lần, hỏi lần lượt; tắt giữa chừng thì chạy lại đúng lệnh để làm tiếp."""
    from mlx_lm import load, generate; model, tok = load(mo_hinh, adapter_path=bo_day); kho = V.KhoDanSu(); D = [json.loads(l) for t in tep for l in open(os.path.join(GOC, 'm25', t + '.jsonl'), encoding='utf-8')]; co = {json.loads(l)['ma'] for l in open(ra, encoding='utf-8')} if os.path.exists(ra) else set(); D = [d for d in D if d['ma'] not in co]; t0 = time.time()
    for i, d in enumerate(D, 1):
        t = time.time(); s = generate(model, tok, tok.apply_chat_template(loi_nhac(d, kho), add_generation_prompt=True, tokenize=False, enable_thinking=False), max_tokens=tran)
        with open(ra, 'a', encoding='utf-8') as f: f.write(json.dumps({'ma': d['ma'], 'tra_loi': s, 'giay': round(time.time() - t, 1)}, ensure_ascii=False) + '\n')
        if i % 10 == 0: print(f'{i}/{len(D)} đề, còn khoảng {(time.time() - t0) / i * (len(D) - i) / 60:.0f} phút', flush=True)
if __name__ == '__main__':
    if sys.argv[1] == 'mlx': hoi_mlx(sys.argv[2], sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else None)
    elif sys.argv[1] == 'hoi': hoi(sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5]) if len(sys.argv) > 5 and sys.argv[5] != '0' else None, sys.argv[6].split(',') if len(sys.argv) > 6 else None)
    else:
        k = cham([json.loads(l) for l in open(sys.argv[2], encoding='utf-8')], {j['ma']: j['tra_loi'] for j in map(json.loads, open(sys.argv[3], encoding='utf-8'))}); print(json.dumps(k, ensure_ascii=False, indent=1))
        if len(sys.argv) > 4: json.dump(k, open(sys.argv[4], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
