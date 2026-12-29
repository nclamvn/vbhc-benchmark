"""QĐ-94 · Cho mô hình gốc trên máy đọc và xếp loại lời giao việc. Chỉ ghi nhãn, không soạn văn bản, không huấn luyện, không gọi mạng.
  python3 scripts/qd94_doc.py --de k3mp_d/de.jsonl --model mlx-community/Qwen3-14B-4bit --ra <tệp.jsonl>"""
import argparse, json, os, re, sys, time
GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(GOC); sys.path[:0] = [os.path.join(GOC, x) for x in ('tro_ly', 'ban_soan_thao')]
import doc_de


def chay(sinh, de, ra):
    xong = {json.loads(l)['id'] for l in open(ra, encoding='utf-8')} if os.path.exists(ra) else set(); V = [v for v in map(json.loads, open(de, encoding='utf-8')) if v['loai'] in ('Công văn', 'Thông báo', 'Công điện')]
    for n, v in enumerate(V, 1):
        if v['id'] in xong: continue
        t0 = time.time(); GHI = []
        def ghi(tin, n): t = time.time(); x = sinh(tin, n); GHI.append({'loi': doc_de.ma_loi(tin), 'ra': x, 'giay': round(time.time() - t, 1)}); return x
        try: k = doc_de.doc(ghi, v['y_chi_dao'], v['loai'], v['trich_yeu'], v['co_quan']); loi = ''
        except Exception as e: k, loi = None, str(e)[:200]
        r = {'id': v['id'], 'loai': v['loai'], 'hoi': GHI, 'nhan': ''.join(h[0] for h in k[1]['hieu']) if k else '', 'loi': loi, 'giay': round(time.time() - t0, 1)}
        with open(ra, 'a', encoding='utf-8') as f: f.write(json.dumps(r, ensure_ascii=False) + '\n')
        print(f'{n}/{len(V)} {v["id"]} {len(r["nhan"])} mẩu {r["nhan"] or "KHÔNG ĐỌC ĐƯỢC " + loi} {r["giay"]:.0f} giây', flush=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--de', required=True); p.add_argument('--model', required=True); p.add_argument('--ra', required=True); a = p.parse_args(); ra = os.path.abspath(os.path.expanduser(a.ra))
    from mlx_lm import load, stream_generate
    import mo_hinh
    model, tok = load(os.path.expanduser(a.model)); import mlx.core as mx; chan, _ = mo_hinh.cam_chu_la(tok, model(mx.array([[0]])).shape[-1])
    def sinh(tin, toi_da): return re.sub(r'<think>.*?</think>\s*', '', ''.join(r.text for r in stream_generate(model, tok, tok.apply_chat_template(tin, add_generation_prompt=True, tokenize=False, enable_thinking=False), max_tokens=toi_da, logits_processors=[chan])), flags=re.S)
    chay(sinh, a.de, ra)
