"""M15 · Viết thân bài theo ý chỉ đạo trên khung văn bản cũ, không học thêm (QĐ-35). 30 việc của K3 mô phỏng (có ý chỉ đạo, văn bản cũ, văn bản thật).

Cách làm (mọi bước trừ phần thân bài là tất định):
  1. Văn bản cũ cùng loại, cùng cơ quan (k3mp/van_ban_cu/) cho qua ô Từ văn bản cũ: thay số, ngày, trích yếu (van_ban_cu.chuyen).
  2. Phần đầu lấy từ đó, CẮT ngay sau dòng trích yếu mới (bỏ "Kính gửi" và thân bài của việc cũ).
  3. Mô hình viết tiếp từ phần đầu ấy, với lời yêu cầu có ý chỉ đạo (như M13). Bị cắt thì viết tiếp phần cuối có "./." (kt2, QĐ-32).
  Hai cách:  kd   khung đầu (bước 1–3)
             kdv  khung đầu + thân văn bản cũ làm văn bản mẫu trong lời yêu cầu (chỉ để học cách trình bày)
5/30 văn bản cũ là bản quét hỏng, không thay được trích yếu: ở đó sản phẩm rơi về soạn nháp có ý chỉ đạo (bản M13 "co"), vẫn tính vào 30 việc.
Đối chứng trên cùng 30 việc: cu (chỉ ô Từ văn bản cũ, người tự sửa thân bài), co (M13: soạn nháp có ý chỉ đạo, không khung).

  python3 scripts/m15_khung.py chay --model … --adapter …   (Mac)        python3 scripts/m15_khung.py cham

THƯỚC: công ròng = (chữ người phải gõ ở đầu vào + chữ của văn bản thật còn thiếu) / chữ văn bản thật. Ý chỉ đạo coi là DÁN (0 chữ gõ);
số, ngày, trích yếu tính là gõ. Kèm "thừa" = chữ của bản nháp phải xoá / chữ văn bản thật (công ròng không phạt chữ thừa).
CỔNG (đặt trước khi chạy, 09/12/2026). Cách kd hoặc kdv ĐẠT khi trên 30 việc:
  1. công ròng trung vị ≤ 0,50;
  2. tốt hơn đối chứng cu: hiệu công ròng trung vị ≤ −0,03 và thấp hơn cu ở ≥ 60% số việc;
  3. "thừa" trung vị không quá thừa của cu cộng 0,10;
  4. cờ Máy tự thêm (tính trên trích yếu + ý chỉ đạo) trung vị không lớn hơn của co.
NHÃN: ý chỉ đạo lấy từ hồ sơ AI viết từ văn bản thật, giàu hơn ghi chép thật (QĐ-34) → số đo lạc quan. ĐẠT ở đây là điều kiện cần, chưa đủ."""
import json, os, re, sys, time, argparse, statistics
GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(GOC)
sys.path.insert(0, os.path.join(GOC, 'ban_soan_thao')); sys.path.insert(1, os.path.join(GOC, 'scripts'))
os.environ.setdefault('VBHC_SOT_BAN', 'v1.1'); os.environ.setdefault('VBHC_TRA_CUU', 'm11')
RA = os.environ.get('VBHC_M15_RA', 'ket_qua/m15/khung_v6.jsonl')   # lượt Mac đầu ghi vào Documents ra tệp rỗng (nghi đồng bộ iCloud thay tệp đang mở): ghi ra ngoài rồi chép vào

def viec():
    import m13_y_chi_dao as M
    return [dict(v, van_ban_cu=open(f'k3mp/van_ban_cu/{v["id"]}.txt', encoding='utf-8').read()) for v in M.viec()]

def khung(lo, v):
    """(phần đầu đến hết dòng trích yếu mới, thân văn bản cũ sau trích yếu, kết quả chuyen)"""
    import van_ban_cu as V
    r = V.chuyen(lo, v['van_ban_cu'], v['loai'], v['so_ky_hieu'], v['ngay'], v['trich_yeu'])
    b = r['ban_nhap']; ty = re.sub(r'^\s*V/v\s*', '', v['trich_yeu']).strip()
    k = b.find(ty[:40])
    if k < 0 or 'trích yếu' not in r['da_thay']: return None, None, r
    e = b.find('\n', k + len(ty) - 1 if b[k:k + len(ty)] == ty else k)
    e = len(b) if e < 0 else e
    return b[:e].rstrip() + '\n', b[e:].strip(), r

def chay(a):
    import loi
    loi.SOT_BAN = os.environ['VBHC_SOT_BAN']; m = loi.May(a.model, a.adapter); os.makedirs(os.path.dirname(RA), exist_ok=True)
    xong = {(r['id'], r['cach']) for r in (json.loads(l) for l in open(RA, encoding='utf-8'))} if os.path.exists(RA) else set()
    CO = {json.loads(l)['id']: json.loads(l)['tho'] for l in open('ket_qua/m13/y_chi_dao_v6.jsonl', encoding='utf-8') if json.loads(l)['dieu_kien'] == 'co'}
    print('ghi kết quả vào', os.path.abspath(RA), flush=True)
    with open(RA, 'a', encoding='utf-8') as o:
        for v in viec():
            dau, than_cu, r = khung(m, v)
            for cach in ('kd', 'kdv'):
                if (v['id'], cach) in xong: continue
                t0 = time.time()
                if dau is None:   # văn bản cũ quét hỏng, không thay được trích yếu: sản phẩm rơi về soạn nháp có ý chỉ đạo không khung, đúng bản M13 "co"
                    o.write(json.dumps({'id': v['id'], 'cach': cach, 'tho': CO[v['id']], 'khung': False, 'giay': 0}, ensure_ascii=False) + '\n'); o.flush(); continue
                vd = than_cu[:1500] if cach == 'kdv' else ''
                cb = m.chuan_bi_soan(v['loai'], v['co_quan'], v['so_ky_hieu'], v['ngay'], v['trich_yeu'], ngoai_pham_vi=True, y_chi_dao=v['y_chi_dao'], vi_du=vd)
                tho = dau + m._sinh(cb['loi_yeu_cau'], 2200, tien_to=dau)
                tho, vt = m.viet_tiep_cuoi(cb, tho, cham_het=True)
                kq = m.hau_xu_ly(tho, cb)
                o.write(json.dumps({'id': v['id'], 'cach': cach, 'tho': tho, 'tra_loi': kq['ban_nhap'], 'viet_tiep': vt, 'khung': True, 'giay': round(time.time() - t0, 1)}, ensure_ascii=False) + '\n'); o.flush()
                os.fsync(o.fileno()); print(v['id'], cach, f'{time.time() - t0:.0f}s', flush=True)
    n = sum(1 for _ in open(RA, encoding='utf-8')); print('số dòng kết quả:', n, flush=True)
    if n < 60: raise SystemExit(f'LỖI: tệp kết quả chỉ có {n} dòng, cần 60')

def cham():
    import loi, do_cong_rong as C
    lo = loi.Loi(); DA = {json.loads(l)['id']: json.loads(l)['dap_an']['van_ban_tham_chieu'] for l in open('m12/dap_an.jsonl', encoding='utf-8')}
    R = {}
    for l in open(RA, encoding='utf-8'): r = json.loads(l); R[(r['id'], r['cach'])] = r
    CO = {json.loads(l)['id']: json.loads(l)['tho'] for l in open('ket_qua/m13/y_chi_dao_v6.jsonl', encoding='utf-8') if json.loads(l)['dieu_kien'] == 'co'}
    V = viec(); H = []
    for v in V:
        that = DA[v['id']]; go = sum(len(C.TU(v[k])) for k in ('so_ky_hieu', 'ngay', 'trich_yeu')); dv = v['trich_yeu'] + ' ' + v['co_quan'] + ' ' + v['y_chi_dao']
        _, _, r = khung(lo, v)
        ban = {'cu': r['ban_nhap'], 'co': CO.get(v['id'])}
        for c in ('kd', 'kdv'):
            if (v['id'], c) in R and R[(v['id'], c)].get('tho'): ban[c] = R[(v['id'], c)]['tho']
        h = {'id': v['id'], 'loai': v['loai']}
        for c, b in ban.items():
            if not b: continue
            k = C.cong(go, b, that)
            h[c] = {'cong_rong': round(k['cong_rong'], 4), 'thua': round(k['xoa'] / k['tu_that'], 4), 'tu_them': sum(x['nhom'] == 'khong_co_trong_dau_vao' for x in loi.kiem_noi_dung(b, dv, v['ngay'], soan=True))}
        H.append(h)
    B = {'nhan': 'M15 · 30 việc K3 mô phỏng; ý chỉ đạo từ hồ sơ AI (lạc quan, QĐ-34)', 'doi_chung': {}, 'cach': {}}
    md = ['# M15 · Thân bài theo ý chỉ đạo trên khung văn bản cũ', '', B['nhan'], '', '| Cách | Công ròng (trung vị) | Thừa | Máy tự thêm | Số việc |', '|---|---|---|---|---|']
    tv = lambda c, f: statistics.median(h[c][f] for h in H if c in h)
    for c in ('cu', 'co', 'kd', 'kdv'):
        n = sum(c in h for h in H)
        if not n: continue
        md.append(f"| {c} | {tv(c, 'cong_rong'):.3f} | {tv(c, 'thua'):.3f} | {tv(c, 'tu_them')} | {n} |")
        B['doi_chung' if c in ('cu', 'co') else 'cach'][c] = {'cong_rong': tv(c, 'cong_rong'), 'thua': tv(c, 'thua'), 'tu_them': tv(c, 'tu_them'), 'n': n}
    for c in ('kd', 'kdv'):
        ids = [h for h in H if c in h and 'cu' in h]
        if not ids: continue
        d = [h[c]['cong_rong'] - h['cu']['cong_rong'] for h in ids]; tot = sum(x < 0 for x in d)
        c1 = tv(c, 'cong_rong') <= 0.50; c2 = statistics.median(d) <= -0.03 and tot >= 0.6 * len(ids)
        c3 = tv(c, 'thua') <= tv('cu', 'thua') + 0.10; c4 = tv(c, 'tu_them') <= tv('co', 'tu_them')
        B['cach'][c].update({'hieu_voi_cu': round(statistics.median(d), 4), 'tot_hon_cu': f'{tot}/{len(ids)}', 'cong': {'1': c1, '2': c2, '3': c3, '4': c4},
                             'ket_luan': 'ĐẠT' if (c1 and c2 and c3 and c4 and len(ids) == 30) else 'KHÔNG ĐẠT'})
        md.append(f"\n**{c}**: hiệu với cu {statistics.median(d):+.3f}, tốt hơn cu ở {tot}/{len(ids)} việc. Cổng 1 {c1}, 2 {c2}, 3 {c3}, 4 {c4} → {B['cach'][c]['ket_luan']}")
    B['tung_viec'] = H
    os.makedirs('ket_qua/m15', exist_ok=True); json.dump(B, open('ket_qua/m15/bang.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    open('ket_qua/m15/bang.md', 'w', encoding='utf-8').write('\n'.join(md) + '\n'); print('\n'.join(md))

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('lenh', choices=['chay', 'cham', 'xem']); ap.add_argument('--model', default='mlx-community/Qwen3-8B-4bit'); ap.add_argument('--adapter', default=None)
    a = ap.parse_args()
    if a.lenh == 'chay': chay(a)
    elif a.lenh == 'cham': cham()
    else:
        import loi; lo = loi.Loi(); n = 0
        for v in viec():
            d, t, r = khung(lo, v); n += d is not None
            print(v['id'], v['loai'], '| khung:', 'có' if d else 'KHÔNG', '|', repr((d or '')[-90:]))
        print('có khung:', n, '/ 30')
