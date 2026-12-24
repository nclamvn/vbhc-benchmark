"""Một mô hình gốc trong bộ nhớ, phần huấn luyện (LoRA) bật tắt tức thì bằng hệ số nhân, không nạp lại."""
import re, time


class MoHinh:
    gia = False
    def __init__(self, model, adapter):
        from mlx_lm import load
        self.model, self.tok = load(model, adapter_path=adapter)
        self.lop = [(m, m.scale) for _, m in self.model.named_modules() if hasattr(m, 'lora_a') and hasattr(m, 'scale')]
        if not self.lop: raise RuntimeError('Không thấy phần huấn luyện trong mô hình đã nạp.')
        self.dang_bat = True
    def bat_bo_day(self, bat):
        for m, s in self.lop: m.scale = s if bat else 0.0
        self.dang_bat = bool(bat)
    def sinh(self, tin, bat, cong_cu=None, toi_da=1400, nhiet_do=0.0, tien_do=None):
        from mlx_lm import stream_generate
        from mlx_lm.sample_utils import make_sampler, make_logits_processors
        self.bat_bo_day(bat)
        p = self.tok.apply_chat_template(tin, tools=cong_cu or None, add_generation_prompt=True, tokenize=False); kw = {'logits_processors': make_logits_processors(repetition_penalty=1.05, repetition_context_size=64)}
        if nhiet_do: kw['sampler'] = make_sampler(temp=nhiet_do, top_p=0.9)
        s, lan = '', 0
        for r in stream_generate(self.model, self.tok, p, max_tokens=toi_da, **kw):
            s += r.text
            if tien_do and time.time() - lan > 0.15: tien_do(s); lan = time.time()
        return re.sub(r'<think>.*?</think>\s*', '', s, flags=re.S).strip()
