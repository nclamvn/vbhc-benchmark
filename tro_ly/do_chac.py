"""QĐ-112 · Mức chắc chắn của mô hình ở từng câu trên phiếu: câu nào nghi là lời nói riêng với người soạn thì tô cho người soạn xem.
Mỗi câu được hỏi riêng trong cả lời giao việc (câu trước không kéo câu sau sai theo), lấy xác suất từng chữ cái trả lời; cộng với xác suất ở hai câu hỏi xếp loại đã có sẵn (QĐ-94). Bộ trọng số (do_chac.json) học từ 48 đề L, N đã có nhãn; không có mẫu câu nào thêm.
Chỉ tô để người soạn quyết định, không tự bỏ câu nào."""
import json, math, os, re
_F = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'do_chac.json'); _T = {}
def trong_so():
    if not _T: _T.update(json.load(open(_F, encoding='utf-8')))
    return _T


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


class Cham:
    """Đọc xác suất từ mô hình MLX đang có trong bộ nhớ (đã tắt phần huấn luyện)."""
    def __init__(self, model, tok):
        self.model, self.tok, self.T = model, tok, getattr(tok, '_tokenizer', tok)
    def _cuoi(self, t, kho):
        "QĐ-114: nạp cả khối nhưng chỉ tính logits của vị trí cuối. Tính cả khối tốn thêm tới 594 MiB mà không ai dùng."
        import mlx.core as mx
        M = self.model; h = M.model(mx.array([t]), cache=kho)[:, -1:]; return (M.lm_head(h) if hasattr(M, 'lm_head') else M.model.embed_tokens.as_linear(h))[0, -1]
    def ma(self, s): return self.T.encode(s, add_special_tokens=False)
    def mau(self, tin): return self.tok.apply_chat_template(tin, add_generation_prompt=True, tokenize=False, enable_thinking=False)
    @staticmethod
    def chia(lg, cd): x = {c: float(lg[c]) for c in cd}; m = max(x.values()); z = math.log(sum(math.exp(a - m) for a in x.values())) + m; return [round(x[c] - z, 4) for c in cd]      # hai nhãn chung mảnh đầu thì cùng điểm
    def cau(self, v, L, hoi=CAU1, chu='ABC'):
        """→ [[log xác suất A, B, C]] cho từng câu trong L. Phần đầu chung đã đọc thì giữ lại, không đọc lại."""
        import mlx.core as mx
        from mlx_lm.models.cache import make_prompt_cache, trim_prompt_cache
        cd = [self.ma(c)[0] for c in chu]; kho = make_prompt_cache(self.model); da = []; kq = []
        for c in L:
            t = self.ma(self.mau([{'role': 'system', 'content': HE_CAU}, {'role': 'user', 'content': de_chung(v) + hoi(c)}])); n = 0
            while n < min(len(t) - 1, len(da)) and t[n] == da[n]: n += 1
            if len(da) > n: trim_prompt_cache(kho, len(da) - n)
            for i in range(n, len(t), 2048): lg = self._cuoi(t[i:i + 2048], kho); mx.eval(lg)
            da = t; kq.append(self.chia(lg, cd))
        mx.clear_cache(); return kq
    def chon(self, v, Q):
        """QĐ-113: với từng (chữ tắt, câu, [nghĩa]) → xác suất từng nghĩa, hỏi hai lần với thứ tự xuôi và ngược rồi lấy trung bình."""
        import mlx.core as mx, chu_tat as T
        from mlx_lm.models.cache import make_prompt_cache, trim_prompt_cache
        kho = make_prompt_cache(self.model); da = []; kq = []; dau = f"Lời giao việc soạn một {v['loai'].lower()} của {v['co_quan']} ({v['trich_yeu'].strip()}):\n\n{v['y'].strip()}\n\n=== HẾT LỜI GIAO VIỆC ===\n\n"
        for w, cau, L in Q:
            p = {x: 0. for x in L}
            for X in (L, L[::-1]):
                t = self.ma(self.mau([{'role': 'system', 'content': 'Bạn là chuyên viên văn thư, quen mọi chữ viết tắt trong cơ quan nhà nước Việt Nam. Bạn trả lời đúng một chữ cái, không giải thích.'}, {'role': 'user', 'content': dau + T.hoi_chon(w, cau, X)}])); n = 0
                while n < min(len(t) - 1, len(da)) and t[n] == da[n]: n += 1
                if len(da) > n: trim_prompt_cache(kho, len(da) - n)
                for i in range(n, len(t), 2048): lg = self._cuoi(t[i:i + 2048], kho); mx.eval(lg)
                da = t
                for x, l in zip(X, self.chia(lg, [self.ma(c)[0] for c in 'ABCDEF'[:len(X) + 1]])): p[x] += math.exp(l) / 2
            kq.append([round(p[x], 4) for x in L])
        mx.clear_cache(); return kq
    def nhan(self, P, loai, trich_yeu, tl):
        """Ở mỗi chỗ điền nhãn trong hai câu trả lời đã có (tl), mô hình nghiêng về nhãn nào, bao nhiêu. → [[6 nhãn DGHBVM]], [[CÓ, KHÔNG, LẪN]] theo mẩu"""
        import mlx.core as mx, doc_de as D
        ra = []; M = self.model
        for tin, t, bo in ((D.hoi_nhan(P, loai, trich_yeu), tl[0], list('DGHBVM')), (D.hoi_can(P, loai, trich_yeu), tl[1], ['CÓ', 'KHÔNG', 'LẪN'])):
            dau = self.ma(self.mau(tin)); e = self.T(t, add_special_tokens=False, return_offsets_mapping=True); ids, vt = e['input_ids'], e['offset_mapping']; cho = {}
            for m in re.finditer(r'(?m)^\W*(\d{1,3})\s*(=)\s*\W?(?=[A-ZĐ])', t):           # "=D" là một mảnh, "=" + "V" là hai mảnh: đo ở mảnh chứa dấu bằng
                j = next((j for j, (a, b) in enumerate(vt) if a <= m.start(2) < b), None)
                if j is not None: truoc = t[vt[j][0]:m.start(2)] + '='; cho.setdefault(int(m[1]), (len(dau) + j - 1, [self.ma(truoc + x)[0] for x in bo]))
            if not cho: ra.append([None] * len(P)); continue
            h = M.model(mx.array([dau + ids])); K = sorted(cho); g = h[0, mx.array([cho[k][0] for k in K])]; lg = M.lm_head(g) if hasattr(M, 'lm_head') else M.model.embed_tokens.as_linear(g); mx.eval(lg); d = {k: self.chia(lg[i], cho[k][1]) for i, k in enumerate(K)}; ra.append([d.get(k) for k in range(1, len(P) + 1)])
        mx.clear_cache(); return ra


_kep = lambda p: max(-8., min(8., p))
def _lo(a): a = math.exp(a); return _kep(math.log(max(a, 1e-5) / max(1 - a, 1e-5)))
def dac_trung(c, d, nh, ca):
    """Câu c: d = log xác suất A, B, C; nh, ca = điểm của mẩu khớp nhất trong đề."""
    import phieu as F
    nh, ca = nh or [-3] * 6, ca or [-1] * 3
    return [_lo(d[0]), _lo(d[1]), _lo(d[2]), *(_kep(nh[j]) for j in (0, 4, 3, 5, 1)), *(_kep(x) for x in ca), 1. * bool(F.kieu_nghi(c)), math.log(1 + len(c.split())), 1. * ('?' in c)]
def xac_suat(f, bo='goc'):
    t = trong_so()[bo]; z = t['chan'] + sum(w * (x - m) / s for w, x, m, s in zip(t['he_so'], f, t['tb'], t['do_lech'])); return 1 / (1 + math.exp(-max(-30., min(30., z))))
def khop_mau(c, W):
    """Câu trên phiếu ứng với mẩu nào của đề."""
    import sap_de as S
    w = set(S.tieng(c)); return max(range(len(W)), key=lambda j: (len(w & W[j]) / len(w), -len(W[j]))) if w and W else None


def tinh(y, L, diem, nhan, can, b11=None):
    """→ [xác suất là lời dặn hoặc có dính lời dặn] cho từng câu trong L. b11: ([nhãn], [cần]) của phần học đọc đề, nếu có."""
    import doc_de as D, sap_de as S
    W = [set(S.tieng(p['t'])) for p in D.cat(y)]; ra = []
    for c, d in zip(L, diem):
        k = khop_mau(c, W); f = dac_trung(c, d, nhan[k] if k is not None else None, can[k] if k is not None else None)
        if b11: f += [1. * (k is not None and b11[0][k] == 'D'), 1. * (k is not None and b11[1][k] == 'K'), 1. * (k is not None and b11[1][k] == 'L')]
        ra.append(round(xac_suat(f, 'b11' if b11 else 'goc'), 4))
    return ra
