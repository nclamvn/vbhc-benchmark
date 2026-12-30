"""QĐ-106 · Từ các cặp hỏi đáp của m26_ghep.py → tập học và tập kiểm cho phần huấn luyện "đọc lời giao việc" của 30B.
  python3 scripts/m26_du_lieu.py <cau1.jsonl> [cau2.jsonl …]     → m26/train.jsonl, valid.jsonl, thong_ke.json, phan_1..N (tất định)
Chia theo văn bản nguồn: một văn bản chỉ nằm ở một bên. Văn bản giữ riêng cho lần đo sau mà lọt vào thì dừng hẳn."""
import collections, hashlib, json, os, random, sys
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(G); SO_PHAN = 12; TI_LE = {'nhan': 1, 'can': 1, 'phan': 1, 'gui': .6, 'o': .3}


def main(*F):
    giu = {str(x) for x in json.load(open('m26/giu_rieng.json'))}; h = lambda s: int(hashlib.sha1(s.encode()).hexdigest(), 16); out = {'train': [], 'valid': []}; dem = collections.Counter(); da = set(); vb = {'train': set(), 'valid': set()}
    for f in F:
        for l in open(f, encoding='utf-8'):
            c = json.loads(l); doc = c['id'].split('-', 1)[1]; assert doc not in giu, 'văn bản giữ riêng lọt vào bài học: ' + doc
            if c['viec'] not in TI_LE: dem['bỏ câu loại ' + c['viec']] += 1; continue
            if c['viec'] == 'phan' and not c['messages'][-1]['content'].strip(): dem['bỏ câu trống'] += 1; continue
            s = 'valid' if h('m26' + doc) % 100 < 4 else 'train'; k = h(c['messages'][1]['content'])
            if s == 'train' and h(c['id'] + c['viec']) % 100 >= 100 * TI_LE[c['viec']]: continue
            if k in da: dem['trùng'] += 1; continue
            if sum(len(m['content']) for m in c['messages']) > 7600: dem['quá dài'] += 1; continue
            da.add(k); vb[s].add(doc); dem[f'{s}: {c["viec"]}'] += 1; out[s].append({'messages': c['messages']})
    assert not vb['train'] & vb['valid']; random.Random(20261230).shuffle(out['train']); random.Random(1).shuffle(out['valid']); out['valid'] = out['valid'][:60]; os.makedirs('m26', exist_ok=True)
    W = lambda p, X: open(p, 'w', encoding='utf-8').write(''.join(json.dumps(x, ensure_ascii=False) + '\n' for x in X))
    for s, x in out.items(): W(f'm26/{s}.jsonl', x)
    for p in range(SO_PHAN): os.makedirs(f'm26/phan_{p + 1}', exist_ok=True); W(f'm26/phan_{p + 1}/train.jsonl', out['train'][p::SO_PHAN]); W(f'm26/phan_{p + 1}/valid.jsonl', out['valid']); W(f'm26/phan_{p + 1}/test.jsonl', out['valid'])
    D = [sum(len(m['content']) for m in x['messages']) for x in out['train']]; sha = lambda s: hashlib.sha256(open(f'm26/{s}.jsonl', 'rb').read()).hexdigest()[:16]
    kq = {'van_ban': {s: len(x) for s, x in vb.items()}, 'dong': {s: len(x) for s, x in out.items()}, 'dem': dict(dem), 'chu_tb': round(sum(D) / max(1, len(D))), 'chu_max': max(D or [0]), 'sha_train': sha('train'), 'sha_valid': sha('valid')}
    json.dump(kq, open('m26/thong_ke.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print(json.dumps(kq, ensure_ascii=False))


if __name__ == '__main__': main(*sys.argv[1:])
