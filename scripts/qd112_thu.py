"""QĐ-112 · Lượt thử trên máy Mac: đo mức chắc chắn của 30B ở từng câu và hỏi nghĩa chữ tắt theo ngữ cảnh. Chỉ đọc, không huấn luyện, không gọi mạng. Quá giờ thì dừng gọn, chạy lại thì làm tiếp.
  python3 scripts/qd112_thu.py <việc.jsonl> <mô hình> <ra.jsonl> [số phút tối đa]
Mỗi dòng việc: id, loai, co_quan, trich_yeu, y (lời giao việc), cau [chữ từng câu trên phiếu], tat [chữ tắt], tl [hai câu trả lời đã ghi của QĐ-94].
Ra: {"id", "viec": "tat" | "cau" | "ab" | "can2", ...}. Điểm là log xác suất của từng chữ cái trả lời được phép, sau khi chia lại cho các chữ ấy."""
import json, math, os, re, sys, time
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [G + '/tro_ly', G + '/ban_soan_thao', G + '/scripts']

HE_CAU = 'Bạn là chuyên viên văn thư nhiều năm kinh nghiệm. Bạn đọc kỹ lời giao việc, rồi trả lời đúng một chữ cái, không giải thích.'
def de_chung(v): return f'''Người giao việc gửi lời dưới đây cho người soạn một {v['loai'].lower()} của {v['co_quan']} ({v['trich_yeu'].strip()}).

=== LỜI GIAO VIỆC ===
{v['y'].strip()}
=== HẾT LỜI GIAO VIỆC ===

Trong lời ấy có câu là nội dung của văn bản, có câu chỉ để người soạn biết cách làm. Xét câu được hỏi trong cả lời giao việc, rồi chọn:
A = nội dung: sự việc, căn cứ, ý kiến của lãnh đạo, việc giao, thời hạn, số liệu, điều kiện, nơi nhận, người dự. Viết tắt, cụt lủn hay giọng thân mật vẫn là A, miễn là người nhận văn bản cần biết.
B = lời nói riêng với người soạn: nhờ soạn, cách viết, cách trình bày, thứ tự các mục, ai ký, ai xem, lời giải thích cho người soạn hiểu, câu hỏi đáp qua lại, nhãn ghi chú, điều dặn không đưa vào văn bản.
C = lẫn cả hai: có nội dung phải đưa vào văn bản, nhưng dính một cụm lời nói riêng với người soạn.

Ví dụ:
"Sở Y tế lo đủ thuốc cho mấy xã vùng trũng, đừng để bà con thiếu" → A
"Nhà mình nhớ trả lời trước 15/3" → A
"Việc này Sở Tài chính hay cãi nên viết cho chặt" → B
"Cái câu cuối ấy, chị sửa rồi, cứ thế mà gõ" → B
"Mở ra thì kể: mưa từ đêm 12 làm sạt 3 đoạn đường" → C
"Sở Xây dựng kiểm tra lại móng cầu, ý này cho lên đầu" → C

'''
CAU1 = lambda c: f'Câu được hỏi: "{c}"\nTrả lời A, B hoặc C.'
CAU2 = lambda c: f'Câu được hỏi: "{c}"\nBây giờ chỉ xét một điều: nếu xóa hẳn câu này, không chép ý nào của nó vào văn bản, thì người nhận văn bản có bị thiếu điều cần biết không? A = có, bị thiếu. B = không thiếu gì.\nTrả lời A hoặc B.'
HE_TAT = 'Bạn là chuyên viên văn thư, quen mọi chữ viết tắt trong cơ quan nhà nước Việt Nam.'
def hoi_tat(v): return [{'role': 'system', 'content': HE_TAT}, {'role': 'user', 'content': f'''Lời giao việc soạn một {v['loai'].lower()} của {v['co_quan']} ({v['trich_yeu'].strip()}):

{v['y'].strip()}

Viết đầy đủ từng chữ viết tắt sau, theo đúng nghĩa của nó trong lời giao việc này: {', '.join(v['tat'])}

Mỗi dòng một chữ, dạng "CHỮ TẮT = viết đầy đủ". Chữ cái của chữ tắt phải khớp chữ đầu của các tiếng. Tên riêng, ký hiệu, tiếng nước ngoài thì viết "CHỮ TẮT = giữ nguyên". Không chắc thì viết "CHỮ TẮT = ?".'''}]


def main(viec, mo_hinh_, ra, phut=20):
    import doc_de as D, mo_hinh
    from mlx_lm import load, stream_generate
    from mlx_lm.models.cache import make_prompt_cache, trim_prompt_cache
    import mlx.core as mx
    t_dau = time.time(); V = [json.loads(l) for l in open(viec, encoding='utf-8')]; co = {(r['id'], r['viec']) for r in map(json.loads, open(ra, encoding='utf-8'))} if os.path.exists(ra) else set()
    model, tok = load(os.path.expanduser(mo_hinh_)); T = tok._tokenizer if hasattr(tok, '_tokenizer') else tok; chan, _ = mo_hinh.cam_chu_la(tok, model(mx.array([[0]])).shape[-1]); print(f'nạp xong {time.time() - t_dau:.0f} giây', flush=True); t_dau = time.time()
    het = lambda: time.time() - t_dau > 60 * float(phut); ma = lambda s: T.encode(s, add_special_tokens=False); mau = lambda tin: tok.apply_chat_template(tin, add_generation_prompt=True, tokenize=False, enable_thinking=False)
    def ghi(r):
        with open(ra, 'a', encoding='utf-8') as f: f.write(json.dumps(r, ensure_ascii=False) + '\n')
    def chia(lg, cd): x = {c: float(lg[c]) for c in cd}; m = max(x.values()); z = math.log(sum(math.exp(a - m) for a in x.values())) + m; return [round(x[c] - z, 4) for c in cd]      # hai nhãn chung mảnh đầu thì cùng điểm
    dau_ra = lambda h: model.lm_head(h) if hasattr(model, 'lm_head') else model.model.embed_tokens.as_linear(h)
    def cham(v, hoi, chu):
        """Mỗi câu hỏi riêng, chung phần đầu đã đọc: câu trước không ảnh hưởng câu sau."""
        cd = [ma(c)[0] for c in chu]; kho = make_prompt_cache(model); da = []; kq = []; la = 0
        for c in v['cau']:
            t = ma(mau([{'role': 'system', 'content': HE_CAU}, {'role': 'user', 'content': de_chung(v) + hoi(c)}])); n = 0
            while n < min(len(t) - 1, len(da)) and t[n] == da[n]: n += 1
            if len(da) > n: trim_prompt_cache(kho, len(da) - n)
            lg = None
            for i in range(n, len(t), 2048): lg = model(mx.array([t[i:i + 2048]]), cache=kho)[0, -1]; mx.eval(lg)
            da = t; kq.append(chia(lg, cd)); la += int(mx.argmax(lg)) not in cd
        mx.clear_cache(); return kq, la
    def ab(v):
        """Chấm lại hai câu trả lời đã ghi: ở mỗi chỗ điền nhãn, mô hình nghiêng về nhãn nào, bao nhiêu."""
        P = D.cat(v['y']); ra_ = []
        for tin, tl, bo in ((D.hoi_nhan(P, v['loai'], v['trich_yeu']), v['tl'][0], list('DGHBVM')), (D.hoi_can(P, v['loai'], v['trich_yeu']), v['tl'][1], ['CÓ', 'KHÔNG', 'LẪN'])):
            dau = ma(mau(tin)); e = T(tl, add_special_tokens=False, return_offsets_mapping=True); ids, vt = e['input_ids'], e['offset_mapping']; cho = {}
            for m in re.finditer(r'(?m)^\W*(\d{1,3})\s*(=)\s*\W?(?=[A-ZĐ])', tl):           # "=D" là một mảnh, "=" + "V" là hai mảnh: đo ở mảnh chứa dấu bằng
                j = next((j for j, (a, b) in enumerate(vt) if a <= m.start(2) < b), None)
                if j is not None: truoc = tl[vt[j][0]:m.start(2)] + '='; cho.setdefault(int(m[1]), (len(dau) + j - 1, [ma(truoc + x)[0] for x in bo]))
            h = model.model(mx.array([dau + ids])); K = sorted(cho); lg = dau_ra(h[0, mx.array([cho[k][0] for k in K])]); mx.eval(lg); d = {k: chia(lg[i], cho[k][1]) for i, k in enumerate(K)}; ra_.append([d.get(k) for k in range(1, len(P) + 1)])
        mx.clear_cache(); return ra_
    def tat(v): return ''.join(r.text for r in stream_generate(model, tok, mau(hoi_tat(v)), max_tokens=16 * len(v['tat']) + 30, logits_processors=[chan]))
    for viec_, lam in (('tat', lambda v: {'ra': tat(v) if v['tat'] else ''}), ('cau', lambda v: dict(zip(('diem', 'la'), cham(v, CAU1, 'ABC')))), ('ab', lambda v: dict(zip(('nhan', 'can'), ab(v)))), ('can2', lambda v: dict(zip(('diem', 'la'), cham(v, CAU2, 'AB'))))):
        t1 = time.time()
        for n, v in enumerate(V, 1):
            if (v['id'], viec_) in co: continue
            if het(): print(f'hết giờ ở việc {viec_}, đề {n}/{len(V)}; phần đã làm vẫn còn', flush=True); return
            t = time.time()
            try: r = lam(v)
            except Exception as e: r = {'loi': repr(e)[:300]}
            ghi({'id': v['id'], 'viec': viec_, **r, 'giay': round(time.time() - t, 1)})
            if n % 6 == 0 or 'loi' in r: print(f'{viec_} {n}/{len(V)} {v["id"]} {time.time() - t:.1f} giây {r.get("loi", "")}', flush=True)
        print(f'--- xong {viec_}: {time.time() - t1:.0f} giây, bộ nhớ đỉnh {mx.get_peak_memory() / 1e9:.1f} GB', flush=True)


if __name__ == '__main__': main(*sys.argv[1:5])
