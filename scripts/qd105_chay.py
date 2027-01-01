"""QĐ-105 · Chạy lần lượt các lượt đo 30B và 8B trên máy Mac. Vòng việc đang mở (do_qd89_mac.sh) gọi qua tệp thay_de.json có mục "chay".
  python3 scripts/qd105_chay.py <chung|doc|soan> <tiền tố tệp ra> <tệp cấu hình json>
Mỗi lượt là một tiến trình riêng để trả hết bộ nhớ của mô hình trước. Chạy lại thì làm tiếp chỗ dở, không làm lại từ đầu."""
import json, os, subprocess, sys, time
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(G); R = os.path.expanduser('~/Documents/vbhc-ketqua')
Q8, A8, Q30, A30, L30 = 'mlx-community/Qwen3-8B-4bit', f'{R}/qd62/tot_nhat_B1_8b_l13', f'{R}/m23_30b/nen', f'{R}/m23_30b/tot_nhat', f'{R}/m20_30b/tot_nhat'


def luat(model, adapter, ra):
    """Đề luật m20 (92 câu, có sẵn từ QĐ-70), tắt chế độ suy nghĩ cho công bằng."""
    from mlx_lm import load, generate
    sys.path[:0] = ['scripts']; import lora_moe; lora_moe.bat(); model, tok = load(model, adapter_path=adapter); D = [json.loads(l) for l in open('m20/de_kiem.jsonl', encoding='utf-8')]; co = {json.loads(l)['id'] for l in open(ra, encoding='utf-8')} if os.path.exists(ra) else set()
    with open(ra, 'a', encoding='utf-8') as f:
        for n, d in enumerate(D, 1):
            if d['id'] in co: continue
            p = tok.apply_chat_template([{'role': 'system', 'content': d['he_thong']}, {'role': 'user', 'content': d['de']}], add_generation_prompt=True, tokenize=False, enable_thinking=False); t0 = time.time()
            f.write(json.dumps({'id': d['id'], 'tra_loi': generate(model, tok, prompt=p, max_tokens=1200, verbose=False), 'giay': round(time.time() - t0, 1)}, ensure_ascii=False) + '\n'); f.flush()
            if n % 20 == 0: print(f'  luật {n}/{len(D)} {time.strftime("%T")}', flush=True)


def chay(viec, dau, cau_hinh):
    c = json.load(open(cau_hinh, encoding='utf-8'))['soan']['chay']; py = sys.executable; moi = dict(os.environ); B = []
    if viec == 'chung':
        moi['HC_DE'] = 'm105/de_hoi_chung.jsonl'
        B = [('hỏi chung 8B', [py, 'scripts/hoi_chung.py', 'sinh', '--model', Q8, '--ra', dau + '_hc_8b.jsonl']), ('hỏi chung 30B', [py, 'scripts/hoi_chung.py', 'sinh', '--model', Q30, '--ra', dau + '_hc_30b.jsonl']), ('luật 8B v1.1', [py, 'scripts/qd105_chay.py', '_luat', Q8, A8, dau + '_luat_8b.jsonl'])]
    elif viec == 'hoc_b11':                                                          # huấn luyện B11 rồi đọc đề kiểm bằng bản vừa học
        moi.update(CAU=os.path.expanduser(c['cau']), CAU_SHA=c['cau_sha'], HOC_SHA=c['hoc_sha']); de = os.path.expanduser(c['de']); B = [('huấn luyện B11', ['bash', 'scripts/chay_30b_b11_mac.sh']), ('đọc đề kiểm bằng B11', [py, 'scripts/qd94_doc.py', '--de', de, '--model', Q30, '--adapter', f'{R}/m26_30b/tot_nhat', '--cach', 'nhan', '--ra', dau + '_doc_b11.jsonl'])]
    elif viec == 'm26dem': os.execv(py, [py, 'scripts/m26_dem.py', cau_hinh])            # cả đêm: đề kiểm, viết nốt, kiểm, huấn luyện, đo
    else:
        import qd99_bo; de = qd99_bo._dung({'de': c['de'], 'sha': c['sha']}, '')
        if viec == 'm26': B = [('viết ngược 30B', [py, 'scripts/m26_viet.py', de, Q30, dau + '_m26.jsonl', c.get('hat') or 'm26a'])]
        elif viec == 'm26doc': g, q = dau + '_m26_de.jsonl', dau + '_m26_cau.jsonl'; B = [('viết ngược 30B', [py, 'scripts/m26_viet.py', de, Q30, dau + '_m26.jsonl', c['hat']]), ('ghép đề', [py, 'scripts/m26_ghep.py', de, dau + '_m26.jsonl', g, q]), ('30B gốc đọc đề ghép', [py, 'scripts/qd94_doc.py', '--de', g, '--model', Q30, '--cach', 'nhan', '--ra', dau + '_doc_30b.jsonl'])]
        elif viec == 'm26noi': k = c['kiem']; dk = qd99_bo._dung({'de': k['de'], 'sha': k['sha']}, ''); g = dau + '_kiem_de.jsonl'; B = [('viết ngược đề kiểm', [py, 'scripts/m26_viet.py', dk, Q30, dau + '_kiem.jsonl', k['hat']]), ('ghép đề kiểm', [py, 'scripts/m26_ghep.py', dk, dau + '_kiem.jsonl', g, dau + '_kiem_cau.jsonl']), ('30B gốc đọc đề kiểm', [py, 'scripts/qd94_doc.py', '--de', g, '--model', Q30, '--cach', 'nhan', '--ra', dau + '_kiem_doc_30b.jsonl']), ('viết ngược nốt', [py, 'scripts/m26_viet.py', de, Q30, dau + '_m26.jsonl', c['hat'], c['bo'], str(c['toi_da'])])]
        elif viec == 'docb11': B = [('đọc đề ' + t, [py, 'scripts/qd94_doc.py', '--de', de, '--model', Q30, '--cach', 'nhan', '--ra', f'{dau}_doc_{t}.jsonl', *x]) for t, x in (('30b', []), ('b11', ['--adapter', f'{R}/m26_30b/tot_nhat']))]   # QĐ-109: mốc 4
        elif viec == 'qd112': B = [('đo mức chắc chắn và chữ tắt', [py, 'scripts/qd112_thu.py', de, Q30, dau + '_thu.jsonl', str(c.get('phut', 18))])]   # QĐ-112
        elif viec == 'qd112do': B = [('đọc đề bằng đúng trợ lý', [py, 'scripts/qd112_do.py', de, f'{R}/m20_30b/nen', L30, f'{R}/m26_30b/tot_nhat', dau + '_tro_ly.jsonl'])]   # QĐ-112: đo xác nhận
        elif viec == 'qd113': B = [('hỏi nghĩa chữ tắt, rồi hỏi lại dạng chọn', [py, 'scripts/qd113_do.py', de, f'{R}/m20_30b/nen', L30, f'{R}/m26_30b/tot_nhat', dau + '_tat'])]   # QĐ-113
        elif viec == 'doc30': B = [('đọc đề 30b', [py, 'scripts/qd94_doc.py', '--de', de, '--model', Q30, '--cach', 'nhan', '--ra', dau + '_doc_30b.jsonl'])]
        elif viec == 'doc': B = [('đọc đề ' + t, [py, 'scripts/qd94_doc.py', '--de', de, '--model', m, '--cach', 'nhan', '--ra', f'{dau}_doc_{t}.jsonl']) for t, m in (('8b', Q8), ('30b', Q30))]
        else: B = [('soạn ' + t, [py, 'scripts/qd81_do.py', 'y', '--de', de, '--model', m, '--adapter', a, '--ra', f'{dau}_soan_{t}.jsonl', '--doc', '0']) for t, m, a in (('8b', Q8, A8), ('30b', Q30, A30))]
    for ten, lenh in B:
        print(f'--- {ten} {time.strftime("%T")}', flush=True); r = subprocess.run(lenh, env=moi, stdin=subprocess.DEVNULL).returncode
        if r: print(f'{ten}: LỖI mã {r}', flush=True)
        time.sleep(5)


if __name__ == '__main__':
    sys.path[:0] = [os.path.join(G, 'scripts')]
    luat(*sys.argv[2:5]) if sys.argv[1] == '_luat' else chay(*sys.argv[1:4])
