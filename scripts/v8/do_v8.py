"""v8 bước E · Đo v8 so với v6 trên hai bộ việc có ý chỉ đạo, cùng mã ứng dụng hiện hành (giao thức 2.1, chỉ mục m11, sổ bộ máy v1.1, kết thúc kt2).

  python3 scripts/v8/do_v8.py chay --adapter <thư mục> --nhan v6|v8 --bo k3|m12moi   (Mac) → $VBHC_V8_RA/soan_<nhan>_<bo>.jsonl, chạy tiếp được
  python3 scripts/v8/do_v8.py cham [thư mục kết quả=ket_qua/v8]                     (máy nào cũng được) → bang.json, bang.md

Hai bộ: k3 = 30 việc K3 (ý chỉ đạo từ hồ sơ AI viết, như M13–M15); m12moi = 50 việc m12 khác, ghi chép dữ kiện bóc tất định (v8/de_m12_moi.jsonl).
v6 được chạy lại trên cùng mã (không dùng số M13 cũ, lúc đó chưa có kt2).

CỔNG NHẬN v8 (đặt trước khi có dữ liệu huấn luyện, 09/12/2026, QĐ-37). ĐẠT khi cả bốn đúng:
  1. công ròng trung vị của v8: bộ k3 ≤ 0,50 VÀ bộ m12moi ≤ 0,55;
  2. không bịa thêm: trung vị cờ "Máy tự thêm" của v8 ≤ của v6, trên từng bộ;
  3. bám ý: trung vị số chỗ "Bỏ sót ý" của v8 ≤ một nửa của v6 trên bộ k3 (v6 bằng 0 thì v8 phải bằng 0);
  4. không thoái lui: trên 41 bài T1 (giao thức 2.0 điền căn cứ thành 2.1, sổ bộ máy v1.1), bài sạch ≥ v6 − 2 điểm %, viện dẫn sai mỗi bài
     ≤ v6 + 0,02, thể thức ≥ v6 − 2; và tổng số bản bị cờ "Chưa xong" trên hai bộ của v8 ≤ của v6.
NHÃN: ghi chép của cả tập dạy lẫn hai bộ đo đều do máy viết hoặc bóc; ĐẠT là điều kiện cần, phép thử cuối là chuyên viên thật."""
import json, os, sys, time, argparse, statistics, subprocess
G = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); os.chdir(G)
sys.path.insert(0, os.path.join(G, 'ban_soan_thao')); sys.path.insert(1, os.path.join(G, 'scripts'))
os.environ.setdefault('VBHC_SOT_BAN', 'v1.1'); os.environ.setdefault('VBHC_TRA_CUU', 'm11')
RA = os.path.expanduser(os.environ.get('VBHC_V8_RA', '~/.vbhc_tam/v8/do'))

def bo(ten):
    if ten == 'k3':
        import m13_y_chi_dao as M; return M.viec()
    return [json.loads(l) for l in open('v8/de_m12_moi.jsonl', encoding='utf-8')]

def chay(a):
    import loi
    loi.SOT_BAN = os.environ['VBHC_SOT_BAN']; m = loi.May(a.model, a.adapter); os.makedirs(RA, exist_ok=True)
    f = os.path.join(RA, f'soan_{a.nhan}_{a.bo}.jsonl'); xong = {json.loads(l)['id'] for l in open(f, encoding='utf-8')} if os.path.exists(f) else set()
    print('ghi vào', f, '| đã có', len(xong), flush=True)
    with open(f, 'a', encoding='utf-8') as o:
        for v in bo(a.bo):
            if v['id'] in xong: continue
            t0 = time.time(); kq = m.soan_nhap(v['loai'], v['co_quan'], v['so_ky_hieu'], v['ngay'], v['trich_yeu'], ngoai_pham_vi=True, y_chi_dao=v['y_chi_dao'])
            o.write(json.dumps({'id': v['id'], 'adapter': os.path.abspath(os.path.expanduser(a.adapter)), 'ban_nhap': kq['ban_nhap'], 'tho': kq['ban_nhap_tho'], 'sach': kq.get('sach'),
                                'co': kq.get('co', []), 'giay': round(time.time() - t0, 1)}, ensure_ascii=False) + '\n'); o.flush(); os.fsync(o.fileno())
            print(a.nhan, a.bo, v['id'], f'{time.time() - t0:.0f}s', flush=True)

def chi_so(v, r, that):
    import loi, do_cong_rong as C
    b = r['ban_nhap']; dv = v['trich_yeu'] + ' ' + v['co_quan'] + ' ' + v['y_chi_dao']
    go = sum(len(C.TU(v[k])) for k in ('so_ky_hieu', 'ngay', 'trich_yeu')); k = C.cong(go, b, that); co = loi.kiem_noi_dung(b, dv, v['ngay'], soan=True)
    bs = loi.kiem_bo_sot(b, v['y_chi_dao']); nbs = int(bs[0]['giai_thich'].split(' ')[0]) if bs else 0
    return {'cong_rong': round(k['cong_rong'], 4), 'thua': round(k['xoa'] / k['tu_that'], 4), 'tu_them': sum(c['nhom'] == 'khong_co_trong_dau_vao' for c in co),
            'bo_sot': nbs, 'chua_xong': any(c['nhom'] == 'chua_xong' for c in r.get('co', [])) or any(c['nhom'] == 'chua_xong' for c in co), 'sach': r.get('sach')}

def t41(D, nhan):
    """41 bài T1, giao thức 2.0 → điền căn cứ 2.1 (như m9_cham), sổ bộ máy v1.1"""
    f20 = os.path.join(D, f'p20_{nhan}.jsonl')
    if not os.path.exists(f20): return None
    f21 = f20.replace('p20_', 'p21_'); env = {**os.environ, 'VBHC_SOT_BAN': 'v1.1', 'VBHC_DVD': 'm8/dong_vien_dan_c.json'}
    if not os.path.exists(f21): subprocess.run([sys.executable, 'scripts/dien_can_cu.py', f20, f21], env=env, check=True)
    import kiem_trung_thuc as k
    DA = {json.loads(l)['id']: json.loads(l) for l in open('m3/test_dap_an.jsonl', encoding='utf-8')}
    TL = {json.loads(l)['id']: json.loads(l).get('tra_loi', '') for l in open(f21, encoding='utf-8')}
    t = k.cham(k.nap_chi_muc(), DA, TL)[0]
    d = json.loads(subprocess.run([sys.executable, 'scripts/cham_diem.py', f21], capture_output=True, text=True, check=True).stdout)['T1']
    return {'n': len(TL), 'sach': t['bai_sach_pct'], 'sai_moi_bai': t['trich_dan_sai_moi_bai'], 'the_thuc': d['the_thuc'], 'T1': d['diem']}

def cham(D):
    DA = {json.loads(l)['id']: json.loads(l)['dap_an']['van_ban_tham_chieu'] for l in open('m12/dap_an.jsonl', encoding='utf-8')}
    B = {'nhan': 'Ghi chép của tập dạy và hai bộ đo do máy viết hoặc bóc (AI): ĐẠT là điều kiện cần, chưa đủ.', 'bo': {}}
    tv = lambda H, h, x: statistics.median(r[h][x] for r in H) if H else None
    for b in ('k3', 'm12moi'):
        R = {}
        for h in ('v6', 'v8'):
            f = os.path.join(D, f'soan_{h}_{b}.jsonl')
            R[h] = {json.loads(l)['id']: json.loads(l) for l in open(f, encoding='utf-8')} if os.path.exists(f) else {}
        H = []
        for v in bo(b):
            if v['id'] in R['v6'] and v['id'] in R['v8']: H.append({'id': v['id'], 'loai': v['loai'], **{h: chi_so(v, R[h][v['id']], DA[v['id']]) for h in ('v6', 'v8')}})
        B['bo'][b] = {'n': len(H), **{f'{x}_{h}': tv(H, h, x) for x in ('cong_rong', 'thua', 'tu_them', 'bo_sot') for h in ('v6', 'v8')},
                      'chua_xong_v6': sum(r['v6']['chua_xong'] for r in H), 'chua_xong_v8': sum(r['v8']['chua_xong'] for r in H),
                      'v8_cong_rong_thap_hon': sum(r['v8']['cong_rong'] < r['v6']['cong_rong'] for r in H), 'tung_viec': H}
    k3, mm = B['bo']['k3'], B['bo']['m12moi']; T = {h: t41(D, h) for h in ('v6', 'v8')}; B['t41'] = T
    du = k3['n'] == 30 and mm['n'] == 50 and T['v6'] and T['v8']
    if du:
        c1 = k3['cong_rong_v8'] <= 0.50 and mm['cong_rong_v8'] <= 0.55
        c2 = k3['tu_them_v8'] <= k3['tu_them_v6'] and mm['tu_them_v8'] <= mm['tu_them_v6']
        c3 = k3['bo_sot_v8'] <= 0.5 * k3['bo_sot_v6']
        c4 = (T['v8']['sach'] >= T['v6']['sach'] - 2 and T['v8']['sai_moi_bai'] <= T['v6']['sai_moi_bai'] + 0.02 and T['v8']['the_thuc'] >= T['v6']['the_thuc'] - 2
              and k3['chua_xong_v8'] + mm['chua_xong_v8'] <= k3['chua_xong_v6'] + mm['chua_xong_v6'])
        B['cong'] = {'1_cong_rong': c1, '2_khong_bia_them': c2, '3_bam_y': c3, '4_khong_thoai_lui': c4}; B['ket_luan'] = 'ĐẠT' if all(B['cong'].values()) else 'KHÔNG ĐẠT'
    else: B['ket_luan'] = 'CHƯA ĐỦ SỐ ĐO'
    json.dump(B, open(os.path.join(D, 'bang.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    s = lambda x: '—' if x is None else (f'{x:.3f}' if isinstance(x, float) else str(x))
    md = ['# v8 so với v6 (QĐ-37)', '', B['nhan'], '', '| Bộ | n | Công ròng v6 → v8 | Thừa v6 → v8 | Máy tự thêm v6 → v8 | Bỏ sót ý v6 → v8 | Chưa xong v6 → v8 | v8 tốt hơn |', '|---|---|---|---|---|---|---|---|']
    for b, x in B['bo'].items():
        md.append(f"| {b} | {x['n']} | {s(x['cong_rong_v6'])} → {s(x['cong_rong_v8'])} | {s(x['thua_v6'])} → {s(x['thua_v8'])} | {s(x['tu_them_v6'])} → {s(x['tu_them_v8'])} | "
                  f"{s(x['bo_sot_v6'])} → {s(x['bo_sot_v8'])} | {x['chua_xong_v6']} → {x['chua_xong_v8']} | {x['v8_cong_rong_thap_hon']}/{x['n']} |")
    if T['v6'] and T['v8']:
        md += ['', '41 bài T1 (2.1, sổ bộ máy v1.1): ' + '; '.join(f"{h}: sạch {T[h]['sach']}%, viện dẫn sai {T[h]['sai_moi_bai']}/bài, thể thức {T[h]['the_thuc']}" for h in ('v6', 'v8'))]
    md += ['', f"Cổng: {B['ket_luan']}" + (f" {B['cong']}" if 'cong' in B else '')]
    open(os.path.join(D, 'bang.md'), 'w', encoding='utf-8').write('\n'.join(md) + '\n'); print('\n'.join(md))

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('lenh', choices=['chay', 'cham']); ap.add_argument('thu_muc', nargs='?', default='ket_qua/v8')
    ap.add_argument('--model', default='mlx-community/Qwen3-8B-4bit'); ap.add_argument('--adapter'); ap.add_argument('--nhan'); ap.add_argument('--bo', choices=['k3', 'm12moi'])
    a = ap.parse_args()
    chay(a) if a.lenh == 'chay' else cham(a.thu_muc)
