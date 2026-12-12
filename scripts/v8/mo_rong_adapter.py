"""v8 bước C · Nới bộ tinh chỉnh v6 (hạng 16, 16 khối trên cùng) thành bộ lớn hơn (hạng R, N khối) mà KHÔNG đổi hành vi lúc bắt đầu (QĐ-37).

mlx-lm tính phần cộng thêm là scale · (x·A)·B, scale không phụ thuộc hạng. Nên:
  - khối đã có ở v6: A mới = [A_v6 | A ngẫu nhiên], B mới = [B_v6 ; 0]  → phần cộng thêm giữ nguyên;
  - khối mới: A ngẫu nhiên như mlx-lm khởi tạo, B = 0                  → phần cộng thêm bằng 0.
v8 vì vậy bắt đầu đúng từ v6 (không mất kỹ năng v3–v6), có thêm sức chứa ở mọi lớp tuyến tính của nhiều khối hơn.

  python3 scripts/v8/mo_rong_adapter.py <thư mục v6> <thư mục ra> [--rank 32] [--num-layers 36] [--model mlx-community/Qwen3-8B-4bit]

Cổng (tự kiểm, chạy được nhiều lần): logits của mô hình gắn bộ mới phải trùng logits gắn bộ v6 trên 3 lời yêu cầu (sai lệch lớn nhất ≤ 0,05
và cùng token có xác suất cao nhất ở mọi vị trí). Không đạt thì xóa thư mục ra và thoát mã 2."""
import argparse, json, os, sys
import mlx.core as mx
from mlx.utils import tree_flatten

def mo_rong(model, v6_dir, rank, num_layers, scale, dropout, seed=0):
    from mlx_lm.tuner.utils import linear_to_lora_layers
    model.freeze(); mx.random.seed(seed)
    linear_to_lora_layers(model, num_layers, {'rank': rank, 'scale': scale, 'dropout': dropout})
    moi = dict(tree_flatten(model.trainable_parameters()))
    cu = mx.load(os.path.join(v6_dir, 'adapters.safetensors'))
    thieu = [k for k in cu if k not in moi]
    if thieu: raise SystemExit(f'LỖI: {len(thieu)} khóa của v6 không có trong bộ mới (num_layers quá nhỏ?), ví dụ {thieu[0]}')
    for k, v in cu.items():
        m = moi[k]
        if k.endswith('lora_a'):   # (vào, r)
            if v.shape[0] != m.shape[0] or v.shape[1] > m.shape[1]: raise SystemExit(f'LỖI: kích thước {k} {v.shape} → {m.shape}')
            moi[k] = mx.concatenate([v.astype(m.dtype), m[:, v.shape[1]:]], axis=1)
        elif k.endswith('lora_b'):   # (r, ra)
            if v.shape[1] != m.shape[1] or v.shape[0] > m.shape[0]: raise SystemExit(f'LỖI: kích thước {k} {v.shape} → {m.shape}')
            moi[k] = mx.concatenate([v.astype(m.dtype), mx.zeros((m.shape[0] - v.shape[0], m.shape[1]), dtype=m.dtype)], axis=0)
        else: raise SystemExit(f'LỖI: khóa lạ {k}')
    model.load_weights(list(moi.items()), strict=False); mx.eval(model.parameters())
    return moi, len(cu)

def logits(model, tok, p):
    ids = mx.array(tok.encode(p))[None]; out = model(ids); mx.eval(out); return out[0].astype(mx.float32)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('v6'); ap.add_argument('ra'); ap.add_argument('--rank', type=int, default=32)
    ap.add_argument('--num-layers', type=int, default=36); ap.add_argument('--model', default='mlx-community/Qwen3-8B-4bit'); a = ap.parse_args()
    from mlx_lm import load
    cfg6 = json.load(open(os.path.join(a.v6, 'adapter_config.json'))); lp = cfg6['lora_parameters']
    if a.rank < lp['rank'] or a.num_layers < cfg6['num_layers']: raise SystemExit('LỖI: chỉ nới, không thu nhỏ')
    LOI = ['Soạn hoàn chỉnh một văn bản loại "Công văn" của Văn phòng Chính phủ về tăng cường quản lý giá thịt lợn.',
           'Văn bản dưới đây có lỗi thể thức nào? Số: 12/VPCP-KTTH ngày 5 tháng 3 năm 2020.', 'Kính gửi: Bộ Tài chính.']
    m6, tok = load(a.model, adapter_path=a.v6); L6 = [logits(m6, tok, p) for p in LOI]; del m6
    m8, tok = load(a.model)
    moi, n = mo_rong(m8, a.v6, a.rank, a.num_layers, lp['scale'], lp.get('dropout', 0.0)); m8.eval()
    L8 = [logits(m8, tok, p) for p in LOI]
    lech = max(float(mx.max(mx.abs(x - y))) for x, y in zip(L6, L8)); trung = all(bool(mx.all(mx.argmax(x, -1) == mx.argmax(y, -1))) for x, y in zip(L6, L8))
    print(f'khóa v6 {n} → bộ mới {len(moi)}; sai lệch logits lớn nhất {lech:.4f}; cùng token cao nhất: {trung}')
    if lech > 0.05 or not trung:
        print('KHÔNG ĐẠT: bộ nới không giữ hành vi v6'); sys.exit(2)
    os.makedirs(a.ra, exist_ok=True); mx.save_safetensors(os.path.join(a.ra, 'adapters.safetensors'), moi)
    cfg = dict(cfg6, num_layers=a.num_layers, lora_parameters=dict(lp, rank=a.rank), nguon_mo_rong={'tu': os.path.abspath(a.v6), 'sai_lech_logits': lech})
    json.dump(cfg, open(os.path.join(a.ra, 'adapter_config.json'), 'w'), indent=1, ensure_ascii=False); print('ĐẠT, ghi', a.ra)

if __name__ == '__main__': main()
