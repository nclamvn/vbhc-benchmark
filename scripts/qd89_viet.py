"""QĐ-89 · Chỉ chạy bước đọc lời giao việc và viết lại thành câu đủ, bằng mô hình gốc, để đọc kỹ trước khi soạn cả bài. Không huấn luyện, không gọi mạng.
  python3 scripts/qd89_viet.py --de k3mp_c/de.jsonl --model mlx-community/Qwen3-14B-4bit --ra <tệp.jsonl>"""
import argparse, json, os, re, sys, time
GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(GOC); sys.path[:0] = [os.path.join(GOC, x) for x in ('tro_ly', 'ban_soan_thao')]
import chuan_yeu_cau, doc_de, viet_lai


def chay(sinh, de, ra, doc=False):
    xong = {json.loads(l)['id'] for l in open(ra, encoding='utf-8')} if os.path.exists(ra) else set(); V = [json.loads(l) for l in open(de, encoding='utf-8')]
    for n, v in enumerate(V, 1):
        if v['id'] in xong: continue
        t0 = time.time(); y = v['y_chi_dao']; hieu = None
        if doc:
            try: d = doc_de.doc(sinh, y, v['loai'], v['trich_yeu'], v['co_quan']); y, hieu = (d[0], d[1]['hieu']) if d else (y, None)
            except Exception as e: hieu = 'lỗi: ' + str(e)[:120]
        yc = chuan_yeu_cau.chuan(y, v['loai'])
        try: yc['y'], hl = viet_lai.giai_tat(sinh, yc['y'], yc.get('ngo'), ve=v['trich_yeu']); yc['ngo'] = {w: L for w, L in (yc.get('ngo') or {}).items() if w not in dict(hl)}
        except Exception as e: hl = [('lỗi', str(e)[:80])]
        try: moi, nk = viet_lai.viet_lai(sinh, yc['y'], v['loai'], nen=(yc.get('dan') or '') + ' ' + v['trich_yeu'], ve=v['trich_yeu'], ngo=yc.get('ngo'))
        except Exception as e: moi, nk = yc['y'], [{'goc': '', 'moi': '', 'giu': 'lỗi: ' + str(e)[:120]}]
        r = {'id': v['id'], 'loai': v['loai'], 'hieu': hieu, 'y': yc['y'], 'ky': yc.get('ky'), 'noi_nhan': yc.get('noi_nhan'), 'dan': yc.get('dan'), 'hieu_la': hl, 'con_ngo': list(yc.get('ngo') or {}), 'y_moi': moi, 'viet_lai': nk, 'giay': round(time.time() - t0, 1)}
        with open(ra, 'a', encoding='utf-8') as f: f.write(json.dumps(r, ensure_ascii=False) + '\n')
        print(f'{n}/{len(V)} {v["id"]} {len(nk)} câu, giữ gốc {sum(1 for x in nk if x["giu"])}, {r["giay"]} giây', flush=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--de', required=True); p.add_argument('--model', required=True); p.add_argument('--ra', required=True); a = p.parse_args(); ra = os.path.abspath(os.path.expanduser(a.ra))
    from mlx_lm import load, stream_generate
    import mo_hinh
    model, tok = load(os.path.expanduser(a.model)); import mlx.core as mx; chan, _ = mo_hinh.cam_chu_la(tok, model(mx.array([[0]])).shape[-1])
    def sinh(tin, toi_da): return re.sub(r'<think>.*?</think>\s*', '', ''.join(r.text for r in stream_generate(model, tok, tok.apply_chat_template(tin, add_generation_prompt=True, tokenize=False, enable_thinking=False), max_tokens=toi_da, logits_processors=[chan])), flags=re.S)
    chay(sinh, a.de, ra, doc_de.bat_cho(a.model))
