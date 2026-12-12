"""M11 · Chấm VBHC v1 8B với chỉ mục mở rộng so với chính nó với chỉ mục cũ (cùng khối bộ máy v1.1, giao thức 2.1). Chạy khi tệp từ Mac về.
Mốc: ket_qua/m9/p20_v6_sot11.jsonl và ket_qua/m9/moi_v6.jsonl. Mới: ket_qua/m11/p20_v6_m11.jsonl và ket_qua/m11/moi_v6_m11.jsonl.
Chỉ số mới so với M9: vàng là MỌI viện dẫn quy phạm có năm trong văn bản thật (kể cả luật, văn bản trước 2020), và đếm viện dẫn quy phạm
không có trong chỉ mục mở rộng (bộ kiểm cũ không thấy được viện dẫn bịa với luật và văn bản trước 2020).
CỔNG (đặt trước khi có kết quả, 08/12/2026), trên CẢ HAI bộ: căn cứ đúng chỗ tăng; phủ tăng; bài sạch không thấp hơn; viện dẫn sai mỗi bài
không cao hơn; viện dẫn không có trong chỉ mục mở rộng mỗi bài không cao hơn; riêng 41 đề: điểm T1 không thấp hơn quá 1,0.
Dùng: python3 scripts/m11_cham.py → ket_qua/m11/bang_m11.json, bang_m11.md"""
import json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.environ.setdefault('VBHC_SOT_BAN', 'v1.1')
import kiem_trung_thuc as k, tra_cuu as T, m11_chi_muc_mo_rong as M
I = k.nap_chi_muc(); I2 = T.nap_mo_rong()
def nap(f): return {json.loads(l)['id']: json.loads(l) for l in open(f, encoding='utf-8')}
def dien(vao, ra, env):
    if not os.path.exists(ra): subprocess.run([sys.executable, 'scripts/dien_can_cu.py', vao, ra], env={**os.environ, **env}, check=True)
    return ra
CU = {'VBHC_SOT_BAN': 'v1.1', 'VBHC_DVD': 'm8/dong_vien_dan_c.json'}; MOI = {'VBHC_SOT_BAN': 'v1.1', 'VBHC_TRA_CUU': 'm11'}
BO = {'41': ('m3/test_de.jsonl', 'm3/test_dap_an.jsonl', 'ket_qua/m9/p20_v6_sot11.jsonl', 'ket_qua/m11/p20_v6_m11.jsonl'),
      '20': ('m9/de_moi.jsonl', 'm9/dap_an_moi.jsonl', 'ket_qua/m9/moi_v6.jsonl', 'ket_qua/m11/moi_v6_m11.jsonl')}
def trich(a, ban_than):
    s = set()
    for m in k.RE_KH.finditer(a):
        so, nam, ky = m.group(1), m.group(2), m.group(3).upper()
        if nam:
            kh = k.chuan(f'{so}/{nam}/{ky}')
            if T.QP_MO.match(kh) and kh != k.chuan(ban_than or ''): s.add(kh)
    return s
def do(f, de, da, co_diem):
    DA = nap(da); TL = {i: r.get('tra_loi', '') for i, r in nap(f).items()}; t = k.cham(I, DA, TL)[0]
    V = {i: v for i, _, _, v in M.bo_de(de, da)}; tong = trung = vang = bia = 0
    for i, a in TL.items():
        s = trich(a, DA[i]['dap_an'].get('so_ky_hieu_chuan')); tong += len(s); trung += len(s & V.get(i, set())); vang += len(V.get(i, set())); bia += len([x for x in s if x not in I2])
    r = {'tep': f, 'n': len(TL), 'sach': t['bai_sach_pct'], 'sai_moi_bai': t['trich_dan_sai_moi_bai'], 'lap': t['bai_lap_pct'],
         'can_cu_dung_cho': round(100 * trung / tong, 1) if tong else None, 'phu': round(100 * trung / max(1, vang), 1), 'ngoai_chi_muc_mo_rong_moi_bai': round(bia / max(1, len(TL)), 2), 'so_vien_dan': tong}
    if co_diem:
        d = json.loads(subprocess.run([sys.executable, 'scripts/cham_diem.py', f], capture_output=True, text=True, check=True).stdout)['T1']; r.update(T1=d['diem'], the_thuc=d['the_thuc'])
    return r
if __name__ == '__main__':
    KQ = {}; G = {}
    for ten, (de, da, f_cu, f_moi) in BO.items():
        if not os.path.exists(f_moi): print('chưa có', f_moi); continue
        if not os.path.exists(da): print('bỏ bộ', ten, ': không có', da, '(tệp mang văn bản kho v7, không đưa lên kho công khai từ QĐ-25)'); continue
        env_de = {} if ten == '41' else {'VBHC_DE': de}
        a = do(dien(f_cu, f_cu.replace('p20_', 'p21_').replace('moi_', 'moi21_'), {**CU, **env_de}), de, da, ten == '41')
        b = do(dien(f_moi, f_moi.replace('p20_', 'p21_').replace('moi_', 'moi21_'), {**MOI, **env_de}), de, da, ten == '41')
        KQ[ten] = {'chi_muc_cu': a, 'chi_muc_mo_rong': b}
        g = {'căn cứ đúng chỗ tăng': (b['can_cu_dung_cho'] or 0) > (a['can_cu_dung_cho'] or 0), 'phủ tăng': b['phu'] > a['phu'], 'bài sạch không thấp hơn': b['sach'] >= a['sach'],
             'viện dẫn sai mỗi bài không cao hơn': b['sai_moi_bai'] <= a['sai_moi_bai'], 'viện dẫn ngoài chỉ mục mở rộng không cao hơn': b['ngoai_chi_muc_mo_rong_moi_bai'] <= a['ngoai_chi_muc_mo_rong_moi_bai']}
        if ten == '41': g['điểm T1 không thấp hơn quá 1,0'] = b['T1'] >= a['T1'] - 1.0
        G[ten] = g
    dat = bool(G) and len(G) == 2 and all(all(g.values()) for g in G.values())
    json.dump({'ket_qua': KQ, 'cong': G, 'dat': dat}, open('ket_qua/m11/bang_m11.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    f1 = lambda x: '—' if x is None else str(x).replace('.', ',')
    L = ['# M11 · VBHC v1 8B: chỉ mục viện dẫn cũ so với mở rộng (khối bộ máy v1.1, giao thức 2.1)', '', '| Bộ | Chỉ mục | T1 | Bài sạch | Viện dẫn sai/bài | Ngoài chỉ mục mở rộng/bài | Căn cứ đúng chỗ | Phủ | Bài lặp |', '|---|---|---|---|---|---|---|---|---|']
    for ten, r in KQ.items():
        for c, x in (('cũ', r['chi_muc_cu']), ('mở rộng', r['chi_muc_mo_rong'])):
            L.append(f"| {ten} | {c} | {f1(x.get('T1'))} | {f1(x['sach'])}% | {f1(x['sai_moi_bai'])} | {f1(x['ngoai_chi_muc_mo_rong_moi_bai'])} | {f1(x['can_cu_dung_cho'])}% | {f1(x['phu'])}% | {f1(x['lap'])}% |")
    L += ['', '## Cổng (đặt trước khi có kết quả)', ''] + [f"- {ten}: " + ', '.join(f"{c} {'✓' if v else '✗'}" for c, v in g.items()) for ten, g in G.items()] + ['', f"**{'ĐẠT' if dat else 'KHÔNG ĐẠT'}**"]
    open('ket_qua/m11/bang_m11.md', 'w', encoding='utf-8').write('\n'.join(L) + '\n'); print('\n'.join(L))
