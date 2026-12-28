"""QĐ-89 · Chỉ chạy bước đọc lời giao việc và viết lại thành câu đủ, bằng mô hình gốc, để đọc kỹ trước khi soạn cả bài. Không huấn luyện, không gọi mạng.
  python3 scripts/qd89_viet.py --de k3mp_c/de.jsonl --model mlx-community/Qwen3-14B-4bit --ra <tệp.jsonl>"""
import argparse, json, os, re, sys, time
GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(GOC); sys.path[:0] = [os.path.join(GOC, x) for x in ('tro_ly', 'ban_soan_thao')]
import chuan_yeu_cau, viet_lai


def chay(sinh, de, ra):
    xong = {json.loads(l)['id'] for l in open(ra, encoding='utf-8')} if os.path.exists(ra) else set(); V = [json.loads(l) for l in open(de, encoding='utf-8')]
    for n, v in enumerate(V, 1):
        if v['id'] in xong: continue
        t0 = time.time(); yc = chuan_yeu_cau.chuan(v['y_chi_dao'], v['loai'])
        try: yc['y'], hl = viet_lai.giai_tat(sinh, yc['y'], yc.get('ngo'), ve=v['trich_yeu']); yc['ngo'] = {w: L for w, L in (yc.get('ngo') or {}).items() if w not in dict(hl)}
        except Exception as e: hl = [('lỗi', str(e)[:80])]
        try: moi, nk = viet_lai.viet_lai(sinh, yc['y'], v['loai'], nen=(yc.get('dan') or '') + ' ' + v['trich_yeu'], ve=v['trich_yeu'], ngo=yc.get('ngo'))
        except Exception as e: moi, nk = yc['y'], [{'goc': '', 'moi': '', 'giu': 'lỗi: ' + str(e)[:120]}]
        t1 = time.time(); C = [(x['goc'], x['moi']) for x in nk if x['moi'] and not x['giu'] and x['goc'] != x['moi']]      # QĐ-91: nhờ mô hình soát lại nghĩa, chỉ ghi để đo
        try: ng = viet_lai.soat_nghia(sinh, C); ng = [{'goc': C[k][0], 'moi': C[k][1], 'ly_do': x} for k, x in ng.items()]
        except Exception as e: ng = [{'goc': '', 'moi': '', 'ly_do': 'lỗi: ' + str(e)[:80]}]
        r = {'id': v['id'], 'loai': v['loai'], 'y': yc['y'], 'dan': yc.get('dan'), 'hieu_la': hl, 'con_ngo': list(yc.get('ngo') or {}), 'y_moi': moi, 'viet_lai': nk, 'giay': round(t1 - t0, 1), 'nghia': ng, 'giay_soat': round(time.time() - t1, 1)}
        with open(ra, 'a', encoding='utf-8') as f: f.write(json.dumps(r, ensure_ascii=False) + '\n')
        print(f'{n}/{len(V)} {v["id"]} {len(nk)} câu, giữ gốc {sum(1 for x in nk if x["giu"])}, {r["giay"]} giây, soát nghĩa: {len(ng)} câu nghi, {r["giay_soat"]} giây', flush=True)



def do_nhan(sinh, tep, ra):
    """QĐ-91 · 90 cặp đã biết đúng sai: xem mô hình tự soát nghĩa bắt được bao nhiêu câu sai, báo nhầm bao nhiêu câu đúng."""
    X = [json.loads(l) for l in open(tep, encoding='utf-8')]; t0 = time.time(); K = {}
    for n in (5, 1): K[n] = viet_lai.soat_nghia(sinh, [(x['goc'], x['moi']) for x in X], n); print(f'soát {n} cặp một lần: bắt {sum(X[k]["sai"] for k in K[n])}/{sum(x["sai"] for x in X)} câu sai, báo nhầm {sum(1 - X[k]["sai"] for k in K[n])}/{sum(1 - x["sai"] for x in X)} câu đúng, {time.time() - t0:.0f} giây', flush=True); t0 = time.time()
    with open(ra, 'w', encoding='utf-8') as f:
        for k, x in enumerate(X): f.write(json.dumps({**x, 'soat5': K[5].get(k, ''), 'soat1': K[1].get(k, '')}, ensure_ascii=False) + '\n')


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--de', required=True); p.add_argument('--model', required=True); p.add_argument('--ra', required=True); a = p.parse_args(); ra = os.path.abspath(os.path.expanduser(a.ra))
    from mlx_lm import load, stream_generate
    import mo_hinh
    model, tok = load(os.path.expanduser(a.model)); import mlx.core as mx; chan, _ = mo_hinh.cam_chu_la(tok, model(mx.array([[0]])).shape[-1])
    def sinh(tin, toi_da): return re.sub(r'<think>.*?</think>\s*', '', ''.join(r.text for r in stream_generate(model, tok, tok.apply_chat_template(tin, add_generation_prompt=True, tokenize=False, enable_thinking=False), max_tokens=toi_da, logits_processors=[chan])), flags=re.S)
    nhan = 'ket_qua/qd90/cap_nghia.jsonl'
    if os.path.exists(nhan) and not os.path.exists(ra + '.nghia'): do_nhan(sinh, nhan, ra + '.nghia')
    chay(sinh, a.de, ra)
