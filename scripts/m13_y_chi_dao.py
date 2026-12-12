"""M13 · Ô ý chỉ đạo của Soạn nháp có làm bản nháp gần văn bản thật hơn không (QĐ-28). Đo trên 30 việc của K3 mô phỏng.

Đầu vào "ý chỉ đạo" của mỗi việc là hai mục "Bút phê / giao việc" và "Thông tin anh/chị đang có" trong hồ sơ việc (k3mp/ho_so/).
Hồ sơ do một tác tử AI viết từ văn bản thật mà không chép nguyên câu, nên số đo này lạc quan hơn ghi chép của chuyên viên thật.
Mỗi việc chạy hai lần trên cùng máy, cùng cấu hình (v6, giao thức 2.1, chỉ mục mở rộng m11, sổ bộ máy v1.1): không có và có ý chỉ đạo.

  python3 scripts/m13_y_chi_dao.py chay --model <đường dẫn> [--adapter ...]   (Mac, cần mlx_lm) → ket_qua/m13/y_chi_dao_v6.jsonl
  python3 scripts/m13_y_chi_dao.py cham                                          (máy nào cũng được) → ket_qua/m13/bang.{json,md}

CỔNG (đặt trước khi chạy, 08/12/2026, ghi trong DECISIONS QĐ-28). ĐẠT khi cả ba điều sau đúng:
  1. "thiếu so với văn bản thật" giảm: trung vị của hiệu (có − không) ≤ −0,05, và bản có ý chỉ đạo tốt hơn ở ít nhất 20/30 việc;
  2. không bịa thêm: trung vị số cờ "Máy tự thêm" của bản có ý chỉ đạo không lớn hơn bản không có (cả hai bản tính trên cùng đầu vào là trích yếu cộng ý chỉ đạo);
  3. không cụt thêm: số bản bị cờ "Chưa xong" của bản có ý chỉ đạo không quá số của bản không có cộng 3.
ĐẠT thì ô bỏ nhãn "thử nghiệm" khi đầu mối nghiệm thu. KHÔNG ĐẠT thì giữ nhãn, và dùng số đo này làm căn cứ dạy v8 dạng đầu vào có ý chỉ đạo."""
import json, os, re, sys, statistics, difflib, argparse, time
GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(GOC)
sys.path.insert(0, os.path.join(GOC, 'ban_soan_thao')); sys.path.insert(1, os.path.join(GOC, 'scripts'))
os.environ.setdefault('VBHC_SOT_BAN', 'v1.1'); os.environ.setdefault('VBHC_TRA_CUU', 'm11')
RA = 'ket_qua/m13/y_chi_dao_v6.jsonl'
TU = lambda s: re.findall(r'\S+', s or '')

def viec():
    V = json.load(open('k3mp/viec.json', encoding='utf-8')); out = []
    for n in sorted(V):
        for x in V[n]:
            h = open(f'k3mp/ho_so/{x["viec"]}.md', encoding='utf-8').read()
            muc = [m.group(1).strip() for m in re.finditer(r'## (?:Bút phê / giao việc|Thông tin anh/chị đang có)\n(.*?)(?=\n## |\Z)', h, re.S)]
            out.append({'id': x['viec'], 'loai': x['loai'], 'co_quan': x['co_quan'], 'so_ky_hieu': x['so_ky_hieu'], 'ngay': x['ngay'], 'trich_yeu': x['trich_yeu'], 'y_chi_dao': '\n'.join(muc)[:3000]})
    return out

def chay(a):
    import loi
    loi.SOT_BAN = os.environ['VBHC_SOT_BAN']
    m = loi.May(a.model, a.adapter); os.makedirs(os.path.dirname(RA), exist_ok=True)
    xong = {(json.loads(l)['id'], json.loads(l)['dieu_kien']) for l in open(RA, encoding='utf-8')} if os.path.exists(RA) else set()
    with open(RA, 'a', encoding='utf-8') as o:
        for v in viec():
            for dk in ('khong', 'co'):
                if (v['id'], dk) in xong: continue
                t0 = time.time()
                kq = m.soan_nhap(v['loai'], v['co_quan'], v['so_ky_hieu'], v['ngay'], v['trich_yeu'], ngoai_pham_vi=True, y_chi_dao=v['y_chi_dao'] if dk == 'co' else '')
                o.write(json.dumps({'id': v['id'], 'dieu_kien': dk, 'tra_loi': kq['ban_nhap'], 'tho': kq['ban_nhap_tho'], 'giay': round(time.time() - t0, 1)}, ensure_ascii=False) + '\n'); o.flush()
                print(v['id'], dk, f'{time.time() - t0:.0f}s', flush=True)

def thieu(b, that):
    a, c = TU(b), TU(that); k = sum(x.size for x in difflib.SequenceMatcher(None, a, c, autojunk=False).get_matching_blocks()); return (len(c) - k) / max(1, len(c))

def cham():
    import loi
    DA = {json.loads(l)['id']: json.loads(l)['dap_an'] for l in open('m12/dap_an.jsonl', encoding='utf-8')}
    R = {}
    for l in open(RA, encoding='utf-8'): r = json.loads(l); R[(r['id'], r['dieu_kien'])] = r['tra_loi']
    H = []
    for v in viec():
        if (v['id'], 'khong') not in R or (v['id'], 'co') not in R: continue
        that = DA[v['id']]['van_ban_tham_chieu']; dv = v['trich_yeu'] + ' ' + v['co_quan'] + ' ' + v['y_chi_dao']; h = {'id': v['id'], 'loai': v['loai']}
        for dk in ('khong', 'co'):
            b = R[(v['id'], dk)]; co = loi.kiem_noi_dung(b, dv, v['ngay'], soan=True)
            h[dk] = {'thieu': round(thieu(b, that), 4), 'tu_them': sum(c['nhom'] == 'khong_co_trong_dau_vao' for c in co), 'chua_xong': any(c['nhom'] == 'chua_xong' for c in co),
                     'bo_sot': (loi.kiem_bo_sot(b, v['y_chi_dao']) or [{'giai_thich': '0'}])[0]['giai_thich'].split(' ')[0], 'so_tu': len(TU(b))}
        H.append(h)
    n = len(H); d = [h['co']['thieu'] - h['khong']['thieu'] for h in H]
    tot = sum(x < 0 for x in d); md = statistics.median(d) if d else 0
    tk, tc = statistics.median(h['khong']['tu_them'] for h in H), statistics.median(h['co']['tu_them'] for h in H)
    ck, cc = sum(h['khong']['chua_xong'] for h in H), sum(h['co']['chua_xong'] for h in H)
    c1, c2, c3 = md <= -0.05 and tot >= 20, tc <= tk, cc <= ck + 3
    B = {'so_viec': n, 'thieu_trung_vi': {'khong': statistics.median(h['khong']['thieu'] for h in H), 'co': statistics.median(h['co']['thieu'] for h in H)},
         'hieu_trung_vi': round(md, 4), 'co_tot_hon': f'{tot}/{n}', 'tu_them_trung_vi': {'khong': tk, 'co': tc}, 'chua_xong': {'khong': ck, 'co': cc},
         'cong': {'1_thieu_giam': c1, '2_khong_bia_them': c2, '3_khong_cut_them': c3}, 'ket_luan': 'ĐẠT' if (n == 30 and c1 and c2 and c3) else 'KHÔNG ĐẠT', 'tung_viec': H,
         'nhan': 'Ý chỉ đạo lấy từ hồ sơ việc do tác tử AI viết từ văn bản thật (K3 mô phỏng): số đo lạc quan hơn ghi chép của người thật.'}
    os.makedirs('ket_qua/m13', exist_ok=True); json.dump(B, open('ket_qua/m13/bang.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    md_ = ['# M13 · Ô ý chỉ đạo (30 việc K3 mô phỏng)', '', B['nhan'], '', '| | Không ý chỉ đạo | Có ý chỉ đạo |', '|---|---|---|',
           f"| Thiếu so với văn bản thật (trung vị) | {B['thieu_trung_vi']['khong']:.3f} | {B['thieu_trung_vi']['co']:.3f} |",
           f"| Cờ Máy tự thêm (trung vị) | {tk} | {tc} |", f"| Bản bị cờ Chưa xong | {ck} | {cc} |", '',
           f"Hiệu trung vị {md:+.3f}; có ý chỉ đạo tốt hơn ở {tot}/{n} việc. Cổng: {B['ket_luan']} (1: {c1}, 2: {c2}, 3: {c3})."]
    open('ket_qua/m13/bang.md', 'w', encoding='utf-8').write('\n'.join(md_) + '\n'); print('\n'.join(md_))

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('lenh', choices=['chay', 'cham', 'xem']); ap.add_argument('--model', default='mlx-community/Qwen3-8B-4bit'); ap.add_argument('--adapter', default=None)
    a = ap.parse_args()
    if a.lenh == 'chay': chay(a)
    elif a.lenh == 'cham': cham()
    else: v = viec(); print(len(v), 'việc;', sum(bool(x['y_chi_dao']) for x in v), 'có ý chỉ đạo; độ dài trung vị', statistics.median(len(x['y_chi_dao']) for x in v), 'ký tự')
