"""M10.0 · Đo suy luận v6 trên Mac: tách pha nạp prompt và pha sinh, rồi so chạy đơn với chạy theo lô (mlx_lm.batch_generate).
Cùng 41 đề T1 giao thức 2.0 (tra cứu, khối bộ máy cũ), phạt lặp 1,1 cửa sổ 64, tối đa 1.800 token, KHÔNG dừng sớm theo đoạn lặp
ở cả hai cách để so đúng từng token. Cổng: đầu ra theo lô trùng từng token với chạy đơn; nhanh hơn từ 2 lần; đỉnh bộ nhớ dưới 28 GB.
Dùng: python3 scripts/m10_do.py chay <don|lo4|lo8> --model M --adapter A --ra <thư mục>   (chạy lại sẽ tiếp tục)
      python3 scripts/m10_do.py so <thư mục>                                              → in bảng, ghi <thư mục>/bang_m10.json
"""
import argparse, json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def so(d):
    def nap(t):
        f = f'{d}/{t}.jsonl'
        return {json.loads(l)['id']: json.loads(l) for l in open(f, encoding='utf-8')} if os.path.exists(f) else {}
    D = nap('don'); B = {'so_bai': len(D)}
    if D:
        gp = sum(r['prompt_tokens'] for r in D.values()); gs = sum(r['so_token'] for r in D.values())
        tp = sum(r['prompt_tokens'] / r['prompt_tps'] for r in D.values() if r['prompt_tps']); ts = sum(r['so_token'] / r['gen_tps'] for r in D.values() if r['gen_tps'])
        B['don'] = {'giay_tong': round(sum(r['giay'] for r in D.values()), 1), 'token_prompt_tb': round(gp / len(D)), 'token_sinh_tb': round(gs / len(D)),
                    'nap_tok_s': round(gp / tp, 1) if tp else None, 'sinh_tok_s': round(gs / ts, 1) if ts else None,
                    'ty_le_thoi_gian_nap_pct': round(100 * tp / (tp + ts), 1) if tp + ts else None, 'dinh_GB': max(r['dinh_GB'] for r in D.values())}
    for t in ('lo4', 'lo8'):
        L = nap(t)
        if not L: continue
        chung = [i for i in L if i in D]; trung = [i for i in chung if L[i]['token'] == D[i]['token']]
        lech = []
        for i in chung:
            if i in trung: continue
            a, b = D[i]['token'], L[i]['token']; k = next((j for j, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b))); lech.append({'id': i, 'lech_tu_token': k, 'don': len(a), 'lo': len(b)})
        gl = sum(L[i]['giay_chia'] for i in chung); gd = sum(D[i]['giay'] for i in chung)
        B[t] = {'so_bai': len(chung), 'trung_tung_token': len(trung), 'giay_tong': round(gl, 1), 'nhanh_hon_lan': round(gd / gl, 2) if gl else None,
                'sinh_tok_s_gop': round(sum(len(L[i]['token']) for i in chung) / gl, 1) if gl else None, 'dinh_GB': max(L[i]['dinh_GB'] for i in chung) if chung else None, 'lech': lech[:10]}
        B[t]['cong'] = {'trùng từng token': len(trung) == len(chung) and bool(chung), 'nhanh hơn ≥ 2 lần': (B[t]['nhanh_hon_lan'] or 0) >= 2, 'đỉnh < 28 GB': (B[t]['dinh_GB'] or 99) < 28}
    json.dump(B, open(f'{d}/bang_m10.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print(json.dumps(B, ensure_ascii=False, indent=1))

def chay(a):
    import mlx.core as mx
    from mlx_lm import load, stream_generate, batch_generate
    from mlx_lm.sample_utils import make_logits_processors
    import tra_cuu
    dinh = lambda: round((getattr(mx, 'get_peak_memory', None) or mx.metal.get_peak_memory)() / 1e9, 2)
    D = [json.loads(l) for l in open('m3/test_de.jsonl', encoding='utf-8')]; D = [d for d in D if d['nhiem_vu'] == 'T1'][:a.so_bai]
    TC = tra_cuu.TraCuu()
    os.makedirs(a.ra, exist_ok=True); f_ra = f'{a.ra}/{a.che_do}.jsonl'
    xong = {json.loads(l)['id'] for l in open(f_ra, encoding='utf-8')} if os.path.exists(f_ra) else set()
    D = [d for d in D if d['id'] not in xong]
    if not D: print('đã đủ', f_ra); return
    model, tok = load(a.model, adapter_path=a.adapter)
    def ids(d):
        m = [{'role': 'system', 'content': d['he_thong']}, {'role': 'user', 'content': tra_cuu.lam_giau_de(d['de'], TC, 8)}]
        p = tok.apply_chat_template(m, add_generation_prompt=True, tokenize=False, enable_thinking=False)
        return tok.encode(p, add_special_tokens=tok.bos_token is None or not p.startswith(tok.bos_token))
    LP = lambda: make_logits_processors(repetition_penalty=1.1, repetition_context_size=64)
    out = open(f_ra, 'a', encoding='utf-8'); ghi = lambda r: (out.write(json.dumps(r, ensure_ascii=False) + '\n'), out.flush())
    if a.che_do == 'don':
        for n, d in enumerate(D, 1):
            t0 = time.time(); T = []; r = None
            for r in stream_generate(model, tok, ids(d), max_tokens=1800, logits_processors=LP()): T.append(int(r.token))
            if T and T[-1] in tok.eos_token_ids: T = T[:-1]
            ghi({'id': d['id'], 'token': T, 'so_token': len(T), 'giay': round(time.time() - t0, 2), 'prompt_tokens': r.prompt_tokens, 'prompt_tps': round(r.prompt_tps, 1), 'gen_tps': round(r.generation_tps, 1), 'dinh_GB': dinh(), 'van_ban': tok.decode(T)})
            print(f'đơn {n}/{len(D)}: prompt {r.prompt_tokens} token {r.prompt_tps:.0f} tok/s, sinh {len(T)} token {r.generation_tps:.1f} tok/s', flush=True)
    else:
        b = int(a.che_do[2:])
        for k in range(0, len(D), b):   # mỗi nhóm b đề chạy cùng lúc, ghi xong mới sang nhóm sau để chạy lại được
            G = D[k:k + b]; t0 = time.time()
            R = batch_generate(model, tok, prompts=[ids(d) for d in G], max_tokens=1800, return_token_ids=True, logits_processors=LP(), completion_batch_size=b, prefill_batch_size=b)
            dt = time.time() - t0; tong = sum(len(x) for x in R.token_ids) or 1
            for d, T in zip(G, R.token_ids):
                T = [int(x) for x in T]
                if T and T[-1] in tok.eos_token_ids: T = T[:-1]
                ghi({'id': d['id'], 'token': T, 'so_token': len(T), 'giay_nhom': round(dt, 2), 'giay_chia': round(dt * max(1, len(T)) / tong, 2), 'dinh_GB': dinh(), 'van_ban': tok.decode(T)})
            print(f'lô {b}: {min(k + b, len(D))}/{len(D)} đề, nhóm này {dt:.0f} giây, {tong / dt:.1f} tok/s gộp, đỉnh {dinh()} GB', flush=True)

if __name__ == '__main__':
    if sys.argv[1] == 'so': so(sys.argv[2])
    else:
        ap = argparse.ArgumentParser(); ap.add_argument('lenh'); ap.add_argument('che_do', choices=['don', 'lo4', 'lo8']); ap.add_argument('--model', required=True); ap.add_argument('--adapter', required=True)
        ap.add_argument('--ra', required=True); ap.add_argument('--so-bai', type=int, default=41); chay(ap.parse_args())
