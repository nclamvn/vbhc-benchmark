"""Bậc 4 của docs/phuong_phap_moe_32gb.md · Nạp mô hình cùng phần huấn luyện, tắt phần huấn luyện (hệ số 0), làm lại vài câu hỏi chung: chữ ra phải trùng khít mô hình gốc.
  python3 scripts/kiem_bac4.py --model <mô hình> --adapter <phần huấn luyện> --goc <hc_…_goc.jsonl do hoi_chung.py sinh> [--so 15]"""
import argparse, json, os, sys
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, f'{G}/scripts')
if __name__ == '__main__':
    p = argparse.ArgumentParser(); [p.add_argument(x) for x in ('--model', '--adapter', '--goc')]; p.add_argument('--so', type=int, default=15); a = p.parse_args()
    import lora_moe; lora_moe.bat(); from mlx_lm import load, generate; import hoi_chung as H
    model, tok = load(a.model, adapter_path=a.adapter); lop = [m for _, m in model.named_modules() if hasattr(m, 'lora_a') and hasattr(m, 'scale')]
    if not lop: sys.exit('không thấy phần huấn luyện')
    D = {d['id']: d for d in map(json.loads, open(H.F, encoding='utf-8'))}; R = [r for r in map(json.loads, open(a.goc, encoding='utf-8')) if r['id'] in D]; R = R[::max(1, len(R) // a.so)][:a.so]
    def lam(r):
        q = tok.apply_chat_template([{'role': 'system', 'content': H.HE}, {'role': 'user', 'content': D[r['id']]['de']}], add_generation_prompt=True, tokenize=False, enable_thinking=False); return generate(model, tok, prompt=q, max_tokens=700, verbose=False)
    cu = [m.scale for m in lop]
    for m in lop: m.scale = 0.0
    tat = [lam(r) for r in R]; lech = [r['id'] for r, t in zip(R, tat) if t != r['tra_loi']]
    for m, s in zip(lop, cu): m.scale = s
    bat = sum(lam(r) != t for r, t in list(zip(R, tat))[:3])
    print(f'BẬC 4 · {len(lop)} lớp có phần huấn luyện | tắt đi: {len(R) - len(lech)}/{len(R)} câu trùng khít mô hình gốc' + (f', lệch ở {lech}' if lech else '') + f' | bật lại: {bat}/3 câu đầu đổi khác'); print('=== BẬC 4', 'QUA' if not lech else 'CHƯA QUA')
