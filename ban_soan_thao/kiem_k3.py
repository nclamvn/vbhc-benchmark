"""Phép thử cho bộ tổng hợp K3 (không cần mô hình, máy nào cũng chạy):  python3 ban_soan_thao/kiem_k3.py
Kiểm số mốc tái lập được, bản số không lọt chữ nào của văn bản, luật kết luận đúng ở từng vùng và ở biên. Thoát mã 2 nếu có phép thử lệch."""
import contextlib, csv, io, json, os, shutil, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import k3_tong_hop as K3, nhat_ky
MAT = 'XYZBIMAT'      # chuỗi đánh dấu cài vào mọi chỗ có chữ của người dùng và của mô hình
def so(thu_muc, soan, trich=(), tu_choi=()):
    """Dựng một sổ nhật ký giả. soan/trich: danh sách mức sửa (None = không chốt)."""
    nk = nhat_ky.NhatKy(thu_muc)
    for i, m in enumerate(soan):
        nk.ghi({'su_kien': 'tao', 'id': f's{i}', 'o': 'soan', 'dau_vao': {'loai': K3.LOAI_SOAN[i % 4], 'co_quan': f'UBND {MAT}', 'so_ky_hieu': f'{i}/TB-{MAT}', 'ngay': '2026-12-01', 'trich_yeu': f'Về việc {MAT}'},
                'can_cu_dua': [{'ky_hieu': MAT}], 'ban_nhap': f'bản nháp {MAT} ' * 50, 'co': [{'nhom': 'vien_dan', 'ma': 'sai_ngay', 'doi_tuong': MAT, 'giai_thich': MAT}] if i % 3 == 0 else [], 'sach': i % 3 != 0, 'thoi_gian': 20 + i})
        if m is not None: nk.ghi({'su_kien': 'chot', 'id': f's{i}', 'ban_chot': f'bản chốt {MAT} ' * 60, 'muc_sua': m, 'giay_sua': 100 + i})
    for i, m in enumerate(trich):
        nk.ghi({'su_kien': 'tao', 'id': f't{i}', 'o': 'trich', 'dau_vao': {'van_ban': f'văn bản {MAT} ' * 200}, 'can_cu_dua': [], 'ban_nhap': json.dumps({'so_ky_hieu': MAT, 'ngay_ban_hanh': '2026-01-01', 'loai_van_ban': 'Công văn', 'trich_yeu': MAT}, ensure_ascii=False), 'co': [], 'sach': True, 'thoi_gian': 6})
        if m is not None: nk.ghi({'su_kien': 'chot', 'id': f't{i}', 'ban_chot': json.dumps({'so_ky_hieu': MAT}), 'muc_sua': m, 'giay_sua': 15})
    for loai, ld in tu_choi: nk.ghi({'su_kien': 'tu_choi', 'id': 'x', 'o': 'soan', 'loai': loai, 'ly_do': ld})
def chi_so(d):
    """Bản số chỉ được chứa khoá trong danh sách và giá trị là số, đúng/sai, ngày, hoặc nhãn cố định."""
    if MAT in json.dumps(d, ensure_ascii=False): return False
    for p in d['phien']:
        if not set(p) <= set(K3.KHOA_SO) or p['loai'] not in K3.LOAI_BIET + ('khác',) or p['o'] not in ('soan', 'trich'): return False
    return all(set(t) == {'o', 'loai', 'ngay', 'nhom_ly_do'} and t['loai'] in K3.LOAI_BIET + ('khác', '') for t in d['tu_choi'])

tam = tempfile.mkdtemp(); T = {}; M0 = json.load(open(K3.F_MOC, encoding='utf-8')); cu, that, ng = M0['soan']['ban_nhap_den_van_ban_khac_cung_loai'], M0['soan']['ban_nhap_den_van_ban_that'], M0['trich']['nguong_xem_lai']
try:
    cu_dir = os.getcwd()
    with contextlib.redirect_stdout(io.StringIO()): K3.moc()
    os.chdir(cu_dir); M = json.load(open(K3.F_MOC, encoding='utf-8'))
    T['số mốc tái lập đúng tệp đã ghi'] = M == M0 and M['soan']['so_de'] == 40 and M['trich']['so_de'] == 150 and that < cu
    def ba(ms_soan, ms_trich=(), n=3, moi=10):
        g = tempfile.mkdtemp(dir=tam); D = []
        for i in range(n): d = os.path.join(g, f'n{i}'); so(d, [ms_soan] * moi, [x for x in ms_trich]); D.append(d)
        return K3.bao_cao(D, M)
    d0 = os.path.join(tam, 'a'); so(d0, [0.2, None, 0.5], [0.0, 0.3], [('Kế hoạch', 'Loại "Kế hoạch" chưa hỗ trợ'), (f'{MAT}', f'Loại "{MAT}" chưa hỗ trợ'), ('Công văn', f'Số, ký hiệu "{MAT}" không đúng dạng')]); b = K3.ban_so(d0)
    T['bản số: không có chữ nào của văn bản, chỉ khoá và nhãn cho phép'] = chi_so(b) and len(b['phien']) == 5 and len(b['tu_choi']) == 3
    T['răng: bộ dò bắt được khi lọt một trường chữ'] = not chi_so({'phien': [dict(b['phien'][0], trich_yeu='x')], 'tu_choi': []}) and not chi_so({'phien': [dict(b['phien'][0], loai=f'a {MAT}')], 'tu_choi': []})
    T['loại lạ và lý do được quy về nhãn cố định'] = sorted(t['loai'] for t in b['tu_choi']) == ['Công văn', 'Kế hoạch', 'khác'] and sorted(t['nhom_ly_do'] for t in b['tu_choi']) == ['loại chưa hỗ trợ', 'loại chưa hỗ trợ', 'sai dạng số ký hiệu']
    f = os.path.join(tam, 'a.json'); json.dump(b, open(f, 'w', encoding='utf-8'), ensure_ascii=False); S = K3.bao_cao([f, d0], M)
    T['báo cáo nhận cả thư mục nhật ký lẫn tệp bản số, cho cùng số'] = S['so_nguoi'] == 2 and S['soan']['phien'] == 6 and S['soan']['da_chot'] == 4 and S['soan']['muc_sua_trung_vi'] == 0.35 and S['tu_choi']['theo_loai'].get('Kế hoạch') == 2
    T['thiếu người hoặc thiếu phiên thì không kết luận'] = S['ket_luan']['soan'] == 'CHƯA ĐỦ DỮ LIỆU' and ba(0.3, n=2, moi=20)['ket_luan']['soan'] == 'CHƯA ĐỦ DỮ LIỆU' and ba(0.3, n=3, moi=9)['ket_luan']['soan'] == 'CHƯA ĐỦ DỮ LIỆU' \
        and ba(0.3, n=6, moi=5)['ket_luan']['soan'] == 'TIẾP' and K3.bao_cao([d0], M)['ket_luan']['trich'] == 'CHƯA ĐỦ DỮ LIỆU'
    T['soạn: ba vùng kết luận và hai biên'] = [ba(x)['ket_luan']['soan'] for x in (0.3, round(that - 0.001, 4), that, 0.78, round(cu - 0.001, 4), cu, 0.95)] == ['TIẾP', 'TIẾP', 'GIỮ, CHƯA MỞ RỘNG', 'GIỮ, CHƯA MỞ RỘNG', 'GIỮ, CHƯA MỞ RỘNG', 'DỪNG', 'DỪNG']
    def tr(k): r = ba(0.3, [0.0] * k + [0.2] * (10 - k)); return r['trich']['ty_le_giu_nguyen'], r['ket_luan']['trich']
    T['trích: trên ngưỡng thì tiếp, dưới ngưỡng thì xem lại'] = tr(8) == (0.8, 'TIẾP') and tr(6)[1] == 'TIẾP' and tr(5)[1] == ('TIẾP' if 0.5 >= ng else 'XEM LẠI') and tr(3) == (0.3, 'XEM LẠI')
    g = tempfile.mkdtemp(dir=tam); D = []
    for i in range(3): d = os.path.join(g, f'n{i}'); so(d, [0.55, 0.6, 0.65, 0.7, 0.7, 0.72, 0.75, 0.8, 0.85, 0.9]); D.append(d)
    B1, B2 = K3.bao_cao(D, M), K3.bao_cao(D, M)
    T['sát biên: khoảng 90% chứa biên thì báo chưa chắc, chạy lại ra đúng số cũ'] = B1['soan']['sat_bien'] is True and B1 == B2 and B1['soan']['muc_sua_khoang_90'][0] < that <= B1['soan']['muc_sua_khoang_90'][1] \
        and ba(0.3)['soan']['sat_bien'] is False and ba(0.95)['soan']['sat_bien'] is False
    R = ba(0.3); T['số phụ: tỷ lệ chốt, thời gian, cờ theo mã'] = R['soan']['ty_le_chot'] == 1.0 and R['soan']['giay_may_trung_vi'] == 24.5 and R['soan']['ma_co'] == {'vien_dan:sai_ngay': 12} and R['soan']['chot_theo_nguoi'] == {'N1': 10, 'N2': 10, 'N3': 10}
    ra = os.path.join(tam, 'ph')
    with contextlib.redirect_stdout(io.StringIO()): K3.phieu(d0, ra, 20)
    H = list(csv.reader(open(os.path.join(ra, 'phieu_cham_k3.csv'), encoding='utf-8-sig')))
    T['phiếu chấm: mỗi phiên chốt một dòng, đủ cột bốn tiêu chí'] = len(H) == 3 and H[0][6:10] == ['A_dung_viec', 'B_dung_vai', 'C_van_phong', 'D_khong_bia'] and MAT in H[1][2]
finally: shutil.rmtree(tam, ignore_errors=True)
for k, v in T.items(): print('ĐẠT ' if v else 'LỆCH', k)
dat = all(T.values()); print('=== Bộ tổng hợp K3:', 'ĐẠT' if dat else 'KHÔNG ĐẠT'); sys.exit(0 if dat else 2)
