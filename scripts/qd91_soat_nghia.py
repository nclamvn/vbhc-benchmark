"""QĐ-91 · Đã đo, KHÔNG DÙNG: nhờ chính mô hình gốc 14B soát lại xem câu viết lại có đổi nghĩa không. Giữ lại để ai cũng chạy lại được phép đo.
  python3 scripts/qd91_soat_nghia.py --model mlx-community/Qwen3-14B-4bit --ra <tệp.jsonl>"""
import argparse, json, os, re, sys, time
GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(GOC); sys.path[:0] = [os.path.join(GOC, x) for x in ('tro_ly', 'ban_soan_thao')]
from viet_lai import HE_THONG


LOI_SOAT = '''Dưới đây là từng cặp: GỐC là ý ghi nhanh của lãnh đạo, VIẾT LẠI là câu văn hành chính do người khác viết từ ý đó. Hãy soát xem câu viết lại có đổi nghĩa không.

Coi là ĐỔI NGHĨA khi: đổi người hoặc cơ quan làm việc đó; tự thêm người làm hoặc vai "chủ trì"; đổi việc này thành việc khác; "phải làm" thành "đã làm"; đổi hạn hoặc đổi "vào", "trong" thành "trước"; bỏ mất một việc, một nhận xét; hiểu sai chữ của ý gốc.
KHÔNG coi là đổi nghĩa khi chỉ: viết đủ chữ, thêm từ nối, đổi lời nói thường sang văn hành chính ("rà" thành "rà soát", "gỡ" thành "tháo gỡ", "xong" thành "hoàn thành").

Trả lời mỗi cặp đúng một dòng: số thứ tự, dấu chấm, rồi ĐÚNG hoặc SAI. Nếu SAI thì thêm dấu hai chấm và nói ngắn chỗ sai.

{cap}

Trả lời:
'''
def soat_nghia(sinh, cap, moi_lan=5):
    """Nhờ chính mô hình gốc soát lại nghĩa từng cặp (ý gốc, câu viết lại). → {thứ tự trong cap: lý do}. """
    ra = {}
    for a in range(0, len(cap), moi_lan):
        N = cap[a:a + moi_lan]; s = '\n\n'.join(f'{k}. GỐC: {g}\n   VIẾT LẠI: {m}' for k, (g, m) in enumerate(N, 1))
        kq = sinh([{'role': 'system', 'content': HE_THONG}, {'role': 'user', 'content': LOI_SOAT.format(cap=s)}], 60 * len(N) + 40)
        for m in re.finditer(r'(?m)^[ \t]*(\d+)[ \t]*[.):-][ \t]*\**(ĐÚNG|SAI)\**[ \t]*[:.–-]?[ \t]*(.*)$', kq, re.I):
            k = int(m[1])
            if 1 <= k <= len(N) and m[2].upper() == 'SAI': ra[a + k - 1] = m[3].strip()[:160] or 'đổi nghĩa'
    return ra


def do_nhan(sinh, tep, ra):
    """QĐ-91 · 90 cặp đã biết đúng sai: xem mô hình tự soát nghĩa bắt được bao nhiêu câu sai, báo nhầm bao nhiêu câu đúng."""
    X = [json.loads(l) for l in open(tep, encoding='utf-8')]; t0 = time.time(); K = {}
    for n in (5, 1): K[n] = soat_nghia(sinh, [(x['goc'], x['moi']) for x in X], n); print(f'soát {n} cặp một lần: bắt {sum(X[k]["sai"] for k in K[n])}/{sum(x["sai"] for x in X)} câu sai, báo nhầm {sum(1 - X[k]["sai"] for k in K[n])}/{sum(1 - x["sai"] for x in X)} câu đúng, {time.time() - t0:.0f} giây', flush=True); t0 = time.time()
    with open(ra, 'w', encoding='utf-8') as f:
        for k, x in enumerate(X): f.write(json.dumps({**x, 'soat5': K[5].get(k, ''), 'soat1': K[1].get(k, '')}, ensure_ascii=False) + '\n')


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--model', required=True); p.add_argument('--ra', required=True); a = p.parse_args(); ra = os.path.abspath(os.path.expanduser(a.ra))
    from mlx_lm import load, stream_generate
    import mo_hinh
    model, tok = load(os.path.expanduser(a.model)); import mlx.core as mx; chan, _ = mo_hinh.cam_chu_la(tok, model(mx.array([[0]])).shape[-1])
    def sinh(tin, toi_da): return re.sub(r'<think>.*?</think>\s*', '', ''.join(r.text for r in stream_generate(model, tok, tok.apply_chat_template(tin, add_generation_prompt=True, tokenize=False, enable_thinking=False), max_tokens=toi_da, logits_processors=[chan])), flags=re.S)
    do_nhan(sinh, 'ket_qua/qd90/cap_nghia.jsonl', ra)
