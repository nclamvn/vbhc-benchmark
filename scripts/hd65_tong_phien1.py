"""QĐ-65 phiên 1 · tổng hợp phiếu hội đồng mô phỏng theo ngưỡng ghi trước (DECISIONS QĐ-65). Mở khoá A/B ở bước này.
  python3 scripts/hd65_tong_phien1.py  → ket_qua/hd65/phien1/tong.json"""
import json, statistics as st
K = json.load(open('ket_qua/hd65/phien1/khoa.json', encoding='utf-8'))
V = ['P1', 'P2', 'P3', 'P4', 'P5', 'P6']
R = {v: json.load(open(f'ket_qua/hd65/phien1/tra_loi_{v}.json', encoding='utf-8')) for v in V}
he = {'v1.1': {'c1': [], 'c2': [], 'c3': [], 'c4': [], 'phut': []}, 'B4': {'c1': [], 'c2': [], 'c3': [], 'c4': [], 'phut': []}}
chon_vai = {}; chon_de = []
for v in V:
    dem = {'v1.1': 0, 'B4': 0, 'ngang': 0}
    for d in R[v]['de']:
        for nhan in 'AB':
            h = K[f"{v}/{d['ma_de']}/{nhan}"]; b = d[nhan]
            for c in ('c1', 'c2', 'c3', 'c4'): he[h][c].append(b[c])
            he[h]['phut'].append(b['uoc_phut'])
        c = d['chon']; w = K[f"{v}/{d['ma_de']}/{c}"] if c in ('A', 'B') else 'ngang'
        dem[w] += 1; chon_de.append({'vai': v, 'ma_de': d['ma_de'], 'chon': w})
    chon_vai[v] = 'B4' if dem['B4'] > dem['v1.1'] else ('v1.1' if dem['v1.1'] > dem['B4'] else 'ngang')
tb = lambda x: round(st.mean(x), 2)
cong_cu = {c: tb(he['v1.1'][c] + he['B4'][c]) for c in ('c1', 'c2', 'c3', 'c4')}
c5 = tb([R[v]['c5'] for v in V])
theo_he = {h: {c: tb(x[c]) for c in x} | {'phut_max': max(x['phut'])} for h, x in he.items()}
mo_rong = cong_cu['c1'] >= 4 and c5 >= 4 and cong_cu['c2'] <= 2
phut_max = max(he['v1.1']['phut'] + he['B4']['phut'])
sua = cong_cu['c1'] < 3 or c5 < 3 or phut_max > 15
so_chon_b4 = sum(1 for v in V if chon_vai[v] == 'B4')
b4_uu = so_chon_b4 >= 4 and theo_he['B4']['c4'] >= theo_he['v1.1']['c4'] - 0.5
kq = {'nhan': 'Hội đồng mô phỏng QĐ-65 phiên 1 (AI đóng vai, không phải người thật)',
      'cong_cu': cong_cu | {'c5': c5, 'phut_max': phut_max}, 'theo_he': theo_he, 'chon_vai': chon_vai, 'so_vai_chon_B4': so_chon_b4,
      'chon_tung_de': chon_de, 'c5_tung_vai': {v: R[v]['c5'] for v in V},
      'ket_luan': {'mo_rong_thu_nghiem': mo_rong, 'sua_truoc_khi_mo_rong': sua, 'B4_duoc_uu_tien': b4_uu},
      'nguong': 'mở rộng: c1,c5 ≥ 4 và c2 ≤ 2; sửa: c1 hoặc c5 < 3 hoặc nhiệm vụ 2 > 15 phút; B4 ưu tiên: ≥ 4/6 vai chọn B4 và c4(B4) ≥ c4(v1.1) − 0,5'}
json.dump(kq, open('ket_qua/hd65/phien1/tong.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps({k: kq[k] for k in ('cong_cu', 'theo_he', 'chon_vai', 'so_vai_chon_B4', 'c5_tung_vai', 'ket_luan')}, ensure_ascii=False, indent=1))
