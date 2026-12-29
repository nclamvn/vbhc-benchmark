"""Một mô hình gốc trong bộ nhớ, phần huấn luyện (LoRA) bật tắt tức thì bằng hệ số nhân, không nạp lại."""
import re, time
CHU_LA = re.compile('[\u2e80-\u303f\u3040-\u30ff\u3100-\u312f\u3400-\u9fff\uac00-\ud7af\uf900-\ufaff\uff00-\uffef]')


def cam_chu_la(tok, so_o):
    """Chặn mô hình viết chữ Hán, Nhật, Hàn (B7 lẫn 2 trong 194 bài: "Dự会议", "đầu投资"). Mảnh byte lẻ ghép thành chữ lạ cũng bị chặn: chữ Việt không dùng ba byte mở đầu e3–ed."""
    import mlx.core as mx
    from mlx_lm.tokenizer_utils import TokenizerWrapper
    t = tok._tokenizer if isinstance(tok, TokenizerWrapper) else tok; la = []
    bang = {}   # bảng byte ↔ ký tự của BPE kiểu GPT-2
    b = list(range(33, 127)) + list(range(161, 173)) + list(range(174, 256)); c = b[:]; n = 0
    for x in range(256):
        if x not in b: b.append(x); c.append(256 + n); n += 1
    bang = {chr(y): x for x, y in zip(b, c)}
    for m, i in t.get_vocab().items():
        try: by = bytes(bang[k] for k in m)
        except KeyError: continue   # thẻ đặc biệt
        if CHU_LA.search(by.decode('utf-8', 'ignore')) or any(0xe3 <= x <= 0xed for x in by[:1]) or any(0xe3 <= x <= 0xed and by[k + 1:k + 3] == b'' for k, x in enumerate(by)): la.append(i)
    che = [0.0] * so_o
    for i in la:
        if i < so_o: che[i] = float('-inf')
    che = mx.array(che)
    return (lambda tokens, logits: logits + che.astype(logits.dtype)), len(la)


class MoHinh:
    gia = False
    def __init__(self, model, adapter):
        import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'scripts')); import lora_moe; lora_moe.bat()
        from mlx_lm import load
        self.duong_dan = str(model); self.model, self.tok = load(model, adapter_path=adapter)
        self.lop = [(m, m.scale) for _, m in self.model.named_modules() if hasattr(m, 'lora_a') and hasattr(m, 'scale')]
        if not self.lop: raise RuntimeError('Không thấy phần huấn luyện trong mô hình đã nạp.')
        self.dang_bat = True; import mlx.core as mx; so_o = self.model(mx.array([[0]])).shape[-1]
        self.chan_chu, self.so_chan = cam_chu_la(self.tok, so_o)
    def bat_bo_day(self, bat):
        for m, s in self.lop: m.scale = s if bat else 0.0
        self.dang_bat = bool(bat)
    def sinh(self, tin, bat, cong_cu=None, toi_da=1400, nhiet_do=0.0, tien_do=None):
        from mlx_lm import stream_generate
        from mlx_lm.sample_utils import make_sampler, make_logits_processors
        self.bat_bo_day(bat)
        p = self.tok.apply_chat_template(tin, tools=cong_cu or None, add_generation_prompt=True, tokenize=False); kw = {'logits_processors': make_logits_processors(repetition_penalty=1.05, repetition_context_size=64) + [self.chan_chu]}
        if nhiet_do: kw['sampler'] = make_sampler(temp=nhiet_do, top_p=0.9)
        s, lan = '', 0
        for r in stream_generate(self.model, self.tok, p, max_tokens=toi_da, **kw):
            s += r.text
            if tien_do and time.time() - lan > 0.15: tien_do(s); lan = time.time()
        return re.sub(r'<think>.*?</think>\s*', '', s, flags=re.S).strip()
