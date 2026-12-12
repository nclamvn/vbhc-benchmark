"""M12 · Chấm bản nháp trên bộ đề mở rộng (m12/de.jsonl, 153 đề). Chạy khi tệp từ Mac về: ket_qua/m12/p20_v6_m11.jsonl (giao thức 2.0, chỉ mục mở rộng).
Đo: bài sạch, viện dẫn sai mỗi bài (bộ kiểm đã sửa ở QĐ-22), viện dẫn ngoài chỉ mục mở rộng mỗi bài, căn cứ đúng chỗ, phủ (vàng = mọi viện dẫn quy phạm
có năm trong văn bản thật), bài lặp; công ròng so với hai đối chứng không mô hình (dán khuôn, văn bản cũ gần nhất), có khoảng tin cậy và so ghép cặp.
Đây là mốc đầu tiên trên bộ đề này, không có cổng: các lần sau so với mốc này.
  python3 scripts/m12_cham.py → ket_qua/m12/bang_m12.json, bang_m12.md"""
import json, os, subprocess, sys, statistics, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.environ.setdefault('VBHC_SOT_BAN', 'v1.1')
import m11_cham as C
DE, DA, F20 = 'm12/de.jsonl', 'm12/dap_an.jsonl', 'ket_qua/m12/p20_v6_m11.jsonl'
def khoang(xs, n=2000):
    r = random.Random(0); m = sorted(statistics.mean(r.choices(xs, k=len(xs))) for _ in range(n)); return [round(m[int(.05 * n)], 3), round(m[int(.95 * n)], 3)]
if __name__ == '__main__':
    if not os.path.exists(F20): sys.exit('chưa có ' + F20)
    env = {'VBHC_SOT_BAN': 'v1.1', 'VBHC_TRA_CUU': 'm11', 'VBHC_DE': DE}
    F21 = F20.replace('p20_', 'p21_')
    if not os.path.exists(F21): subprocess.run([sys.executable, 'scripts/dien_can_cu.py', F20, F21], env={**os.environ, **env}, check=True)
    r = C.do(F21, DE, DA, False)
    subprocess.run([sys.executable, 'scripts/do_cong_rong.py', F21], env={**os.environ, 'VBHC_DE': DE, 'VBHC_DA': DA, 'VBHC_CONG_RONG_RA': 'ket_qua/m12/cong_rong.json'}, check=True, capture_output=True)
    cr = json.load(open('ket_qua/m12/cong_rong.json', encoding='utf-8'))
    KQ = {'bo_de': DE, 'so_de': sum(1 for _ in open(DE, encoding='utf-8')), 'v6_chi_muc_mo_rong': r, 'cong_rong': {h: {x: v[x] for x in v} for h, v in cr['he'].items()}, 'so_de_cong_rong': cr['so_de_so_sanh']}
    json.dump(KQ, open('ket_qua/m12/bang_m12.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    f1 = lambda x: '—' if x is None else str(x).replace('.', ',')
    L = ['# M12 · Mốc VBHC v1 8B trên bộ đề mở rộng (153 đề, chỉ mục mở rộng, giao thức 2.1)', '',
         '| Bài sạch | Viện dẫn sai/bài | Ngoài chỉ mục mở rộng/bài | Căn cứ đúng chỗ | Phủ | Bài lặp |', '|---|---|---|---|---|---|',
         f"| {f1(r['sach'])}% | {f1(r['sai_moi_bai'])} | {f1(r['ngoai_chi_muc_mo_rong_moi_bai'])} | {f1(r['can_cu_dung_cho'])}% | {f1(r['phu'])}% | {f1(r['lap'])}% |", '',
         f"## Công ròng ({cr['so_de_so_sanh']} đề có văn bản thật đủ dài; thấp hơn là đỡ việc hơn)", '', '| Cách bắt đầu | Công ròng | Khoảng 90% |', '|---|---|---|']
    for h, v in cr['he'].items(): L.append(f"| {h} | {f1(v['cong_rong_tb'])} | {f1(v['khoang_90'][0])}–{f1(v['khoang_90'][1])} |")
    for h, v in cr['he'].items():
        for kk, x in v.items():
            if kk.startswith('hơn '): L.append(f"\n- {h} {kk}: chênh {f1(x['chenh_tb'])} (khoảng 90% {f1(x['khoang_90'][0])}–{f1(x['khoang_90'][1])}), hơn ở {x['so_de_hon']}/{x['so_de']} đề")
    open('ket_qua/m12/bang_m12.md', 'w', encoding='utf-8').write('\n'.join(L) + '\n'); print('\n'.join(L))
