"""M10.0b · So suy luận chạy đơn có và không có MLX_MAX_OPS_PER_BUFFER=2 / MLX_MAX_MB_PER_BUFFER=256 trên cùng 5 đề T1.
Cổng dùng cách không đặt biến: trùng từng token 5/5 và sinh nhanh hơn từ 1,2 lần. Dùng: python3 scripts/m10b_so.py <thư mục có co/ và khong/>"""
import json, sys
d = sys.argv[1]
nap = lambda t: {json.loads(l)['id']: json.loads(l) for l in open(f'{d}/{t}/don.jsonl', encoding='utf-8')}
C, K = nap('co'), nap('khong'); ids = [i for i in C if i in K]
def tb(R): return round(sum(R[i]['so_token'] for i in ids) / sum(R[i]['so_token'] / R[i]['gen_tps'] for i in ids), 1)
trung = sum(C[i]['token'] == K[i]['token'] for i in ids)
kq = {'so_de': len(ids), 'sinh_tok_s_co_bien': tb(C), 'sinh_tok_s_khong_bien': tb(K), 'nhanh_hon_lan': round(tb(K) / tb(C), 2),
      'giay_co': round(sum(C[i]['giay'] for i in ids), 1), 'giay_khong': round(sum(K[i]['giay'] for i in ids), 1),
      'trung_tung_token': f'{trung}/{len(ids)}', 'dinh_GB_khong': max(K[i]['dinh_GB'] for i in ids)}
kq['cong'] = {'trùng từng token': trung == len(ids), 'nhanh hơn ≥ 1,2 lần': kq['nhanh_hon_lan'] >= 1.2}
json.dump(kq, open(f'{d}/bang_m10b.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print(json.dumps(kq, ensure_ascii=False, indent=1))
