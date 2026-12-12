"""K3 · dùng thử với văn thư thật: số mốc, xuất bản số, báo cáo và phiếu chấm.
  python3 ban_soan_thao/k3_tong_hop.py moc                                 số mốc từ bộ đề (40 đề soạn, 150 đề trích) -> ket_qua_k3_moc.json
  python3 ban_soan_thao/k3_tong_hop.py xuat_so [--du-lieu DIR] --ra TEP     bản số của một máy: KHÔNG có chữ nào của văn bản, gửi đi được
  python3 ban_soan_thao/k3_tong_hop.py bao_cao TEP_HOAC_DIR... [--ra TEP]   gộp các máy, tính số đo, ra kết luận theo luật đã ghi ở docs/k3_ke_hoach.md
  python3 ban_soan_thao/k3_tong_hop.py phieu [--du-lieu DIR] --ra DIR [--so 20]   phiếu chấm nội dung cho người thật (CÓ văn bản, để lại trong cơ quan)
Mỗi nguồn (một thư mục nhật ký hoặc một tệp bản số) tính là một người dùng thử, gọi N1, N2… theo thứ tự đưa vào. Không ghi tên ai."""
import argparse, csv, json, os, random, re, statistics, sys
HERE = os.path.dirname(os.path.abspath(__file__)); GOC = os.path.dirname(HERE); sys.path.insert(0, HERE)
import nhat_ky
LOAI_SOAN = ('Công văn', 'Thông báo', 'Quyết định (cá biệt)', 'Công điện'); LOAI_BIET = LOAI_SOAN + ('Chỉ thị', 'Kế hoạch', 'Báo cáo', 'Tờ trình')
BON = ('so_ky_hieu', 'ngay_ban_hanh', 'loai_van_ban', 'trich_yeu'); F_MOC = os.path.join(HERE, 'ket_qua_k3_moc.json')
DU = {'nguoi': 3, 'phien_moi_nguoi': 5, 'tong_phien': 30}      # ngưỡng đủ dữ liệu để kết luận
KHOA_SO = ('o', 'loai', 'ngay', 'thoi_gian', 'so_co', 'ma_co', 'so_tu_nhap', 'da_chot', 'muc_sua', 'giay_sua', 'so_tu_chot')   # mọi khoá được phép có trong bản số
tu = lambda s: len(re.findall(r'\S+', s or ''))
tv = lambda X: round(statistics.median(X), 4) if X else None
def khoang(X, lan=2000, muc=0.90):
    """Khoảng tin cậy của trung vị bằng lấy mẫu lại (hạt giống cố định, chạy lại ra đúng số cũ)."""
    if len(X) < 5: return None
    r = random.Random(2026); T = sorted(statistics.median(r.choices(X, k=len(X))) for _ in range(lan)); return [round(T[int(lan * (1 - muc) / 2)], 4), round(T[int(lan * (1 + muc) / 2) - 1], 4)]

def moc():
    os.chdir(GOC); G = {json.loads(l)['id']: json.loads(l)['dap_an'] for l in open('m3/test_dap_an.jsonl', encoding='utf-8')}
    nap = lambda f: {json.loads(l)['id']: json.loads(l)['tra_loi'] for l in open(f, encoding='utf-8')}
    p21 = nap('ket_qua/m7b/p21_qwen3_8b_tinh_chinh_v6.jsonl'); v6 = nap('ket_qua/m7b/qwen3_8b_tinh_chinh_v6.jsonl')
    T1 = [i for i in p21 if i.startswith('T1') and G[i]['loai_van_ban'] in LOAI_SOAN]; that = lambda i: G[i]['van_ban_tham_chieu']
    a = [nhat_ky.muc_sua(p21[i], that(i)) for i in T1]; r = random.Random(0)
    b = [nhat_ky.muc_sua(p21[i], that(r.choice([j for j in T1 if j != i and G[j]['loai_van_ban'] == G[i]['loai_van_ban']]))) for i in T1]
    T3 = [i for i in v6 if i.startswith('T3')]; giu = 0
    for i in T3:
        m, g = json.loads(v6[i]), G[i]; d = {'so_ky_hieu': g.get('so_ky_hieu_chuan') or g.get('so_ky_hieu'), 'ngay_ban_hanh': g['ngay_ban_hanh'], 'loai_van_ban': g['loai_van_ban'], 'trich_yeu': g['trich_yeu']}
        giu += all(str(m.get(k, '')) == str(d[k]) for k in BON)
    p = giu / len(T3); se = (p * (1 - p) / DU['tong_phien']) ** 0.5
    M = {'soan': {'so_de': len(T1), 'ban_nhap_den_van_ban_that': tv(a), 'tu_phan': [round(x, 3) for x in statistics.quantiles(a, n=4)], 'ban_nhap_den_van_ban_khac_cung_loai': tv(b),
                  'theo_loai': {l: tv([x for i, x in zip(T1, a) if G[i]['loai_van_ban'] == l]) for l in LOAI_SOAN},
                  'van_ban_khac_theo_loai': {l: tv([x for i, x in zip(T1, b) if G[i]['loai_van_ban'] == l]) for l in LOAI_SOAN},
                  'so_tu_ban_nhap': statistics.median(tu(p21[i]) for i in T1), 'so_tu_van_ban_that': statistics.median(tu(that(i)) for i in T1)},
         'trich': {'so_de': len(T3), 'giu_nguyen': round(p, 4), 'nguong_xem_lai': round(p - 2 * se, 4), 'cach_tinh_nguong': f'tỷ lệ mốc trừ 2 sai số chuẩn ở {DU["tong_phien"]} phiên'},
         'ghi_chu': 'Mức sửa = 1 − tỷ lệ giống nhau theo từ. Văn bản thật trong bộ đề là chữ qua OCR, dài gấp đôi bản nháp, nên mốc soạn là mức phải viết lại để ra đúng văn bản thật, không phải mức người dùng sẽ sửa.'}
    json.dump(M, open(F_MOC, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print(json.dumps(M, ensure_ascii=False, indent=1))

def nhom_ly_do(s):
    for dau, ten in (('Loại', 'loại chưa hỗ trợ'), ('Thiếu trường', 'thiếu trường'), ('Số, ký hiệu', 'sai dạng số ký hiệu'), ('Ngày', 'ngày sai hoặc ngoài phạm vi'), ('Văn bản rỗng', 'văn bản rỗng'), ('Văn bản quá dài', 'văn bản quá dài')):
        if (s or '').startswith(dau): return ten
    return 'khác'

def ban_so(thu_muc):
    """Đổi sổ nhật ký của một máy thành bản số: chỉ số đếm và nhãn trong danh sách cố định. Không chép chuỗi nào người dùng gõ hay mô hình viết."""
    nk = nhat_ky.NhatKy(thu_muc); P = []
    for p in nk.phien():
        if p.get('o') not in ('soan', 'trich', 'cu'): continue
        if p['o'] in ('soan', 'cu'): loai = (p.get('dau_vao') or {}).get('loai')
        else:
            try: loai = json.loads(p.get('ban_nhap') or '').get('loai_van_ban')
            except Exception: loai = None
        r = {'o': p['o'], 'loai': loai if loai in LOAI_BIET else 'khác', 'ngay': (p.get('luc_tao') or '')[:10], 'thoi_gian': p.get('thoi_gian'), 'so_co': len(p.get('co') or []),
             'ma_co': sorted({str(c.get('nhom') or '') + ':' + re.sub(r'[^A-Za-z0-9_.]', '', str(c.get('ma') or ''))[:30] for c in (p.get('co') or [])}),
             'so_tu_nhap': tu(p.get('ban_nhap')), 'da_chot': 'ban_chot' in p}
        if r['da_chot']: r.update(muc_sua=p.get('muc_sua'), giay_sua=p.get('giay_sua'), so_tu_chot=tu(p['ban_chot']))
        P.append(r)
    T = [{'o': 'tu_choi_' + t.get('o', ''), 'loai': t.get('loai') if t.get('loai') in LOAI_BIET else ('' if not t.get('loai') else 'khác'), 'ngay': (t.get('luc') or '')[:10], 'nhom_ly_do': nhom_ly_do(t.get('ly_do'))} for t in nk.tu_choi()]
    return {'loai_tep': 'k3_ban_so', 'ban': 1, 'phien': P, 'tu_choi': T}

def nap_nguon(x):
    if os.path.isdir(x): return ban_so(x)
    d = json.load(open(x, encoding='utf-8'))
    if d.get('loai_tep') != 'k3_ban_so': sys.exit(f'{x}: không phải bản số K3')
    return d

def ket_luan(S, M):
    """Luật ghi ở docs/k3_ke_hoach.md. Trả (kết luận ô soạn, kết luận ô trích, lý do)."""
    ld = []; du_nguoi = sum(n >= DU['phien_moi_nguoi'] for n in S['soan']['chot_theo_nguoi'].values())
    if du_nguoi < DU['nguoi'] or S['soan']['da_chot'] < DU['tong_phien']:
        ks = 'CHƯA ĐỦ DỮ LIỆU'; ld.append(f"Soạn: {S['soan']['da_chot']} phiên chốt, {du_nguoi} người có từ {DU['phien_moi_nguoi']} phiên. Cần {DU['tong_phien']} phiên và {DU['nguoi']} người.")
    else:
        m, cu, that = S['soan']['muc_sua_trung_vi'], M['soan']['ban_nhap_den_van_ban_khac_cung_loai'], M['soan']['ban_nhap_den_van_ban_that']
        kh = S['soan'].get('muc_sua_khoang_90'); S['soan']['sat_bien'] = bool(kh) and any(kh[0] < b <= kh[1] for b in (that, cu))
        if S['soan']['sat_bien']: ld.append(f'Soạn: khoảng 90% của trung vị là {kh[0]} đến {kh[1]}, chứa một biên. Kết luận dưới đây chưa chắc, kéo dài thêm một tuần rồi tính lại.')
        if m >= cu: ks = 'DỪNG'; ld.append(f'Soạn: mức sửa trung vị {m} không thấp hơn mốc lấy văn bản cũ cùng loại ({cu}). Bản nháp không đỡ việc.')
        elif m >= that: ks = 'GIỮ, CHƯA MỞ RỘNG'; ld.append(f'Soạn: mức sửa trung vị {m} nằm giữa mốc văn bản thật ({that}) và mốc văn bản cũ ({cu}). Người dùng vẫn viết lại phần lớn.')
        else: ks = 'TIẾP'; ld.append(f'Soạn: mức sửa trung vị {m} thấp hơn mốc văn bản thật ({that}).')
    if S['trich']['da_chot'] < DU['tong_phien']: kt = 'CHƯA ĐỦ DỮ LIỆU'; ld.append(f"Trích: {S['trich']['da_chot']} phiên chốt, cần {DU['tong_phien']}.")
    else:
        g, ng = S['trich']['ty_le_giu_nguyen'], M['trich']['nguong_xem_lai']
        kt = 'TIẾP' if g >= ng else 'XEM LẠI'; ld.append(f"Trích: giữ nguyên {g}, ngưỡng {ng} (mốc bộ đề {M['trich']['giu_nguyen']}).")
    return ks, kt, ld

def bao_cao(nguon, M=None):
    M = M or json.load(open(F_MOC, encoding='utf-8')); D = [nap_nguon(x) for x in nguon]
    def o(ten):
        X = [(f'N{i + 1}', p) for i, d in enumerate(D) for p in d['phien'] if p['o'] == ten]; C = [(n, p) for n, p in X if p['da_chot']]; ms = [p['muc_sua'] for _, p in C]
        r = {'phien': len(X), 'da_chot': len(C), 'ty_le_chot': round(len(C) / len(X), 4) if X else None, 'muc_sua_trung_vi': tv(ms), 'muc_sua_khoang_90': khoang(ms), 'muc_sua_tu_phan': [round(x, 3) for x in statistics.quantiles(ms, n=4)] if len(ms) >= 4 else None,
             'giu_nguyen': sum(m == 0 for m in ms), 'ty_le_giu_nguyen': round(sum(m == 0 for m in ms) / len(ms), 4) if ms else None,
             'giay_may_trung_vi': tv([p['thoi_gian'] for _, p in X if p.get('thoi_gian') is not None]), 'giay_sua_trung_vi': tv([p['giay_sua'] for _, p in C if p.get('giay_sua') is not None]),
             'chot_theo_nguoi': {f'N{i + 1}': sum(n == f'N{i + 1}' for n, _ in C) for i in range(len(D))},
             'theo_loai': {l: {'phien': sum(p['loai'] == l for _, p in X), 'da_chot': sum(p['loai'] == l for _, p in C), 'muc_sua_trung_vi': tv([p['muc_sua'] for _, p in C if p['loai'] == l])} for l in sorted({p['loai'] for _, p in X})}}
        if ten in ('soan', 'cu') and X: r.update(ty_le_ban_nhap_co_co=round(sum(p['so_co'] > 0 for _, p in X) / len(X), 4) if X else None, so_co_trung_vi=tv([p['so_co'] for _, p in X]),
                                   ma_co={m: sum(m in p['ma_co'] for _, p in X) for m in sorted({m for _, p in X for m in p['ma_co']})})
        return r
    TC = [t for d in D for t in d['tu_choi']]
    S = {'so_nguoi': len(D), 'soan': o('soan'), 'trich': o('trich'), 'cu': o('cu'),
         'tu_choi': {'tong': len(TC), 'theo_loai': {l: sum(t['loai'] == l for t in TC) for l in sorted({t['loai'] for t in TC if t['loai']})}, 'theo_ly_do': {l: sum(t['nhom_ly_do'] == l for t in TC) for l in sorted({t['nhom_ly_do'] for t in TC})}},
         'ngay': [min([p['ngay'] for d in D for p in d['phien']] or ['']), max([p['ngay'] for d in D for p in d['phien']] or [''])]}
    ks, kt, ld = ket_luan(S, M); S['ket_luan'] = {'soan': ks, 'trich': kt, 'ly_do': ld}; S['moc'] = {'soan_van_ban_that': M['soan']['ban_nhap_den_van_ban_that'], 'soan_van_ban_cu': M['soan']['ban_nhap_den_van_ban_khac_cung_loai'], 'trich_nguong': M['trich']['nguong_xem_lai']}
    return S

def phieu(thu_muc, ra, so):
    """Phiếu chấm nội dung theo docs/huong_dan_cham_T1.md, trên bản nháp của máy (trước khi người sửa). Có văn bản của cơ quan: để lại trong cơ quan."""
    P = [p for p in nhat_ky.NhatKy(thu_muc).phien() if p.get('o') == 'soan' and 'ban_chot' in p]; random.Random(2026).shuffle(P); P = P[:so]; os.makedirs(ra, exist_ok=True)
    with open(os.path.join(ra, 'phieu_cham_k3.csv'), 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f); w.writerow(['ma_phieu', 'yeu_cau', 'ban_nhap_cua_may', 'ban_nguoi_chot', 'muc_sua', 'may_bao_sach', 'A_dung_viec', 'B_dung_vai', 'C_van_phong', 'D_khong_bia', 'vien_dan_sai_ma_may_khong_bao', 'ghi_chu'])
        for i, p in enumerate(P, 1):
            d = p['dau_vao']; w.writerow([f'K{i:03d}', f"{d['loai']} · {d['co_quan']} · {d['so_ky_hieu']} · {d['ngay']} · {d['trich_yeu']}", p['ban_nhap'], p['ban_chot'], p['muc_sua'], 'có' if p.get('sach') else 'không', '', '', '', '', '', ''])
    print(len(P), 'phiếu ->', os.path.join(ra, 'phieu_cham_k3.csv'))

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('lenh', choices=['moc', 'xuat_so', 'bao_cao', 'phieu']); ap.add_argument('nguon', nargs='*')
    ap.add_argument('--du-lieu', default=nhat_ky.thu_muc_mac_dinh()); ap.add_argument('--ra'); ap.add_argument('--so', type=int, default=20); a = ap.parse_args(); dl = os.path.expanduser(a.du_lieu)
    if a.lenh == 'moc': moc()
    elif a.lenh == 'xuat_so':
        d = ban_so(dl); ra = os.path.expanduser(a.ra or os.path.join(dl, 'k3_ban_so.json')); json.dump(d, open(ra, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
        print(f"{len(d['phien'])} phiên, {len(d['tu_choi'])} lần bị từ chối -> {ra}\nTệp này chỉ có số đếm và nhãn loại, không có chữ nào của văn bản.")
    elif a.lenh == 'bao_cao':
        S = bao_cao([os.path.expanduser(x) for x in (a.nguon or [dl])]); print(json.dumps(S, ensure_ascii=False, indent=1))
        if a.ra: json.dump(S, open(os.path.expanduser(a.ra), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    else: phieu(dl, os.path.expanduser(a.ra or os.path.join(dl, 'phieu_k3')), a.so)
