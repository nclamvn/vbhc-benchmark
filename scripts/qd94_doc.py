"""QĐ-94 · Cho mô hình gốc trên máy đọc và xếp loại lời giao việc. Chỉ ghi nhãn, không soạn văn bản, không huấn luyện, không gọi mạng.
  python3 scripts/qd94_doc.py --de k3mp_d/de.jsonl --model mlx-community/Qwen3-14B-4bit --ra <tệp.jsonl>"""
import argparse, json, os, re, sys, time
GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(GOC); sys.path[:0] = [os.path.join(GOC, x) for x in ('tro_ly', 'ban_soan_thao', 'scripts')]
import doc_de, sap_de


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


def chay_sap(sinh, de, ra):
    """QĐ-96: mô hình sắp cả lời giao việc thành bản ghi có mục; ghi nguyên câu trả lời để tính lại được."""
    xong = {json.loads(l)['id'] for l in open(ra, encoding='utf-8')} if os.path.exists(ra) else set(); V = [v for v in map(json.loads, open(de, encoding='utf-8')) if v['loai'] in ('Công văn', 'Thông báo', 'Công điện')]
    ca_hai = os.path.exists(os.path.join(os.path.dirname(os.path.abspath(de)), 'ca_hai_cach'))      # QĐ-97: đọc cùng đề bằng cả cách QĐ-94 để so
    for n, v in enumerate(V, 1):
        if v['id'] in xong: continue
        t0 = time.time(); GHI = []; loi = ''; k = None
        def ghi(tin, m): t = time.time(); x = sinh(tin, m); GHI.append({'loi': doc_de.ma_loi(tin), 'ra': x, 'cau': tin[-1]['content'][-1500:] if len(GHI) else '', 'giay': round(time.time() - t, 1)}); return x
        try: k = sap_de.doc(ghi, v['y_chi_dao'], v['loai'], v['trich_yeu'], v['co_quan'])      # cả các câu hỏi thêm về nơi gửi, như trong sản phẩm
        except Exception as e: loi = repr(e)[:200]
        r = {'id': v['id'], 'loai': v['loai'], 'hoi': GHI, 'ban_ghi': k[0] if k else None, 'so': k[1]['sap'] if k else None, 'loi': loi, 'giay': round(time.time() - t0, 1)}
        if ca_hai:
            G96, GHI = GHI, []; r['hoi'] = G96
            try: k2 = doc_de.doc(ghi, v['y_chi_dao'], v['loai'], v['trich_yeu'], v['co_quan']); r['ban_ghi_94'] = k2[0] if k2 else None
            except Exception as e: r['ban_ghi_94'] = None; r['loi_94'] = repr(e)[:200]
            r['hoi_94'] = GHI
        with open(ra, 'a', encoding='utf-8') as f: f.write(json.dumps(r, ensure_ascii=False) + '\n')
        print(f'{n}/{len(V)} {v["id"]} {"sắp được" if k else "KHÔNG SẮP ĐƯỢC " + loi} {r["giay"]:.0f} giây', flush=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--de', required=True); p.add_argument('--model', required=True); p.add_argument('--ra', required=True); p.add_argument('--adapter', default=''); p.add_argument('--cach', default='sap', choices=('sap', 'nhan')); a = p.parse_args(); ra = os.path.abspath(os.path.expanduser(a.ra))
    import qd99_bo; a.de, a.cach = qd99_bo.doc(a.de, a.cach)
    from mlx_lm import load, stream_generate
    import mo_hinh
    if a.adapter: import lora_moe; lora_moe.bat()
    model, tok = load(os.path.expanduser(a.model), adapter_path=os.path.expanduser(a.adapter) or None); import mlx.core as mx; chan, _ = mo_hinh.cam_chu_la(tok, model(mx.array([[0]])).shape[-1])
    def sinh(tin, toi_da): return re.sub(r'<think>.*?</think>\s*', '', ''.join(r.text for r in stream_generate(model, tok, tok.apply_chat_template(tin, add_generation_prompt=True, tokenize=False, enable_thinking=False), max_tokens=toi_da, logits_processors=[chan])), flags=re.S)
    (chay_sap if a.cach == 'sap' else chay)(sinh, a.de, ra)
