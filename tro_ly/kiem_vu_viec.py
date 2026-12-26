"""Phép kiểm phần xử lý vụ việc (QĐ-77), không cần mô hình. Chạy: python3 tro_ly/kiem_vu_viec.py"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); GOC = os.path.dirname(HERE); sys.path.insert(0, HERE)
import soat_luat as S, tu_van as T, vu_viec as V
K = V.KhoDanSu(); DAT, HONG = [], []
def k(ten, dung, them=''): (DAT if dung else HONG).append(ten); print(('  đạt  ' if dung else '  HỎNG ') + ten + (f'  {them}' if not dung else ''))
def P(ten, **a): return {'ten': ten, **a}
def bang(b, ma): return {t: V.so(x) for t, x in next(x for x in b if x['ma'] == ma)['phan'].items()}
SK1 = T.sua_du_kien({'ngay_hoi': '2026-12', 'tai_san': {'so_luong': 500, 'co_duoc': '1995', 'nguon_goc': 'tiền chung', 'chu_so_huu': ['ông An', 'bà Bình'], 'giay_chung_nhan': {'nam': '2001', 'ten_ghi': 'Hộ ông An'}},
    'nguoi': [P('An', mat='2024-05-05', vo_chong='Bình'), P('Bình', mat='2012-03-10'), P('Cường', sinh='1986', cha_me=['An', 'Bình']), P('Dung', sinh='1990', cha_me=['An', 'Bình'], o_nuoc_ngoai=True), P('Em', sinh='15/8/2006', cha_me=['An', 'Bình'])],
    'di_chuc': [{'nguoi_lap': 'ông An', 'cho': {'Cường': 1}}], 'mua_ban': [{'ben_ban': 'An', 'ben_mua': 'ông Phúc', 'so_luong': 200, 'ngay': '2016-06', 'gia': 400, 'da_tra': 360, 'biet': ['Cường'], 'khong_biet': ['Dung']}],
    'the_chap': [{'nguoi_the_chap': 'An', 'so_luong': 500, 'ngay': '2020', 'tham_dinh': 'không nhắc đến nhà ông Phúc'}]})
SK2 = T.sua_du_kien({'ngay_hoi': '2026-12', 'tai_san': {'so_luong': 360, 'co_duoc': '2008', 'chu_so_huu': ['Tâm', 'Hạnh']}, 'nguoi': [P('Tâm', mat='2021-09-20', vo_chong='Hạnh', cha_me=['Nhàn']), P('Hạnh'), P('Nhàn'), P('Khoa', sinh='1985', mat='2019-02', cha_me=['Tâm', 'Hạnh']), P('Loan', sinh='1988', cha_me=['Tâm', 'Hạnh']), P('Minh', sinh='2012', cha_me=['Khoa']), P('Ngân', sinh='2015', cha_me=['Khoa'])],
    'mua_ban': [{'ben_ban': 'Hạnh', 'ben_mua': 'Quý', 'so_luong': 100, 'ngay': '2022-04', 'gia': 1000, 'da_tra': 500, 'khong_biet': ['Loan']}]})
SK3 = T.sua_du_kien({'ngay_hoi': '2026-12', 'tai_san': {'so_luong': 240, 'co_duoc': '1985', 'chu_so_huu': ['Bách'], 'nguoi_quan_ly': 'Duy'}, 'nguoi': [P('Bách', mat='1994-03-15', vo_chong='Cúc'), P('Cúc'), P('Duy', sinh='1980', cha_me=['Bách']), P('Giang', sinh='1990', cha_me=['Bách', 'Cúc'])]})

def chia_():
    v, b = V.phan_tich(SK1, K); k('vụ 1: vô hiệu', bang(b, 'vo_hieu') == {'Cường': '305,56', 'Dung': '62,5', 'Em': '131,94'}, bang(b, 'vo_hieu')); k('vụ 1: công nhận, trừ phần người bán', bang(b, 'tru_nguoi_ban') == {'Cường': '150', 'Dung': '62,5', 'Em': '87,5', 'Phúc': '200'}, bang(b, 'tru_nguoi_ban'))
    m = {x['ma']: x for x in v}; k('vụ 1: còn thời hiệu đến 2042', '10/3/2042: CÒN' in m['thoi_hieu_Bình']['ket_luan']); k('vụ 1: Em 17 tuổi được bảo đảm phần', '17 tuổi' in m['bat_buoc_Em']['ket_luan']); k('vụ 1: không có quyền thế chấp 187,5 m²', '187,5' in m['the_chap']['ket_luan']); k('vụ 1: mua bán và thế chấp để chưa chắc', m['ban_Phúc']['chac'] == m['the_chap']['chac'] == 'chưa chắc'); k('vụ 1: Em sinh sau khi cấp sổ', 'Em sinh sau năm cấp sổ 2001' in m['ho']['ket_luan'])
    v, b = V.phan_tich(SK2, K); k('vụ 2: thế vị, mẹ già có suất', bang(b, 'vo_hieu') == {'Hạnh': '225', 'Nhàn': '45', 'Loan': '45', 'Minh': '22,5', 'Ngân': '22,5'}, bang(b, 'vo_hieu')); k('vụ 2: trả 50% thì khó công nhận', 'khó được công nhận' in next(x for x in v if x['ma'] == 'ban_Quý')['ket_luan']); k('vụ 2: dẫn điều thừa kế thế vị', ('BLDS2015', '652') in next(x for x in v if x['ma'] == 'hang_Tâm')['can_cu'])
    v, b = V.phan_tich(SK3, K); k('vụ 3: hết thời hiệu, đất về người quản lý', '15/3/2024: ĐÃ HẾT' in next(x for x in v if x['ma'] == 'thoi_hieu_Bách')['ket_luan'] and {t: V.so(x) for t, x in b[0]['phan'].items()} == {'Duy': '240'}, b[0]['phan']); k('vụ 3: không áp dụng thời hiệu thì ba suất 80', {V.so(x) for x in b[1]['phan'].values()} == {'80'})
    k('luật theo ngày', [K.luat_luc('dat_dai', n) for n in ('2001', '2010-05', '2016-06', '2024-07-31', '2024-08-01')] == ['LDD1993', 'LDD2003', 'LDD2013', 'LDD2013', 'LDD2024'] and K.luat_luc('dan_su', '2016-12-31') == 'BLDS2005' and K.luat_luc('dan_su', '2017-01-01') == 'BLDS2015')
def soat_():
    f = lambda t, sk=None: {e['loai'] for e in S.soat(t, K, '2026-12', sk)}
    k('bắt luật không có thật', 'luat_khong_co' in f('Căn cứ Điều 27 Luật Đất đai năm 2014.')); k('bắt điều không có thật', 'dieu_khong_co' in f('Theo Điều 912 Bộ luật Dân sự năm 2015 thì được.')); k('bắt khoản không có thật', 'khoan_khong_co' in f('Theo khoản 7 Điều 644 Bộ luật Dân sự năm 2015 thì được.'))
    e = [x for x in S.soat('Điều 133 Bộ luật Dân sự năm 2015 quy định về giao dịch dân sự vô hiệu do vi phạm điều cấm của luật.', K) if x['loai'] == 'sai_noi_dung']; k('bắt gán sai nội dung và chỉ đúng điều', e and 'Điều 123' in e[0]['dung_la'], e)
    k('không bắt oan nội dung đúng', not f('Điều 644 Bộ luật Dân sự năm 2015 quy định về người thừa kế không phụ thuộc vào nội dung của di chúc. Khoản 1 Điều 623 Bộ luật Dân sự năm 2015 quy định thời hiệu để người thừa kế yêu cầu chia di sản là 30 năm đối với bất động sản.'))
    k('bắt lời trích sai chữ', 'trich_sai' in f('Điều 644 nêu: “Con dưới mười tám tuổi luôn được hưởng trọn một suất thừa kế của cha mẹ mình để lại”.')); k('không bắt oan lời trích đúng', 'trich_sai' not in f('“' + K.dieu('BLDS2015', '116')['noi_dung'] + '”'))
    k('bắt tòa đã bỏ', 'sai_toa' in f('Nộp đơn tại Tòa án nhân dân cấp huyện nơi có đất.')); k('không bắt oan khi nói tòa huyện đã bỏ', 'sai_toa' not in f('Từ ngày 01/7/2025 không còn Tòa án nhân dân cấp huyện, nộp tại Tòa án nhân dân khu vực.')); k('bắt số chia sai', 'so_chia_sai' in f('Mỗi người được 166,67 m².', SK1)); k('bắt bỏ sót phần của Em', any('Phần của Em' in e['vi_sao'] for e in S.soat('Cường được hưởng hết.', K, '2026-12', SK1)))
    k('năm án lệ sai thì bắt', 'an_le_sai_nam' in f('Theo Án lệ số 55/2021/AL thì được.'))
    e = [x for x in S.soat('Thời hiệu yêu cầu chia di sản đối với bất động sản là 30 năm kể từ thời điểm mở thừa kế (Điều 620 Bộ luật Dân sự năm 2015).', K) if x['loai'] == 'sai_noi_dung']; k('bắt điều dẫn trong ngoặc sai chỗ', e and 'Điều 623' in e[0]['dung_la'], e)
    k('không bắt oan điều dẫn trong ngoặc đúng chỗ', not f('Thời hiệu yêu cầu chia di sản đối với bất động sản là 30 năm kể từ thời điểm mở thừa kế (khoản 1 Điều 623 Bộ luật Dân sự năm 2015).'))
    k('bắt số gán nhầm người', any('An không gắn' in x['vi_sao'] for x in S.soat('An chỉ có quyền định đoạt phần của mình (150 m²).', K, '2026-12', SK1))); k('bắt tổng phần thiếu', any('tổng phần của Cường' in x['vi_sao'] for x in S.soat('- **Cường**: 243,06 m²', K, '2026-12', SK1))); k('không bắt oan tổng đúng', not [x for x in S.soat('- **Cường**: 305,56 m²', K, '2026-12', SK1) if x['loai'] == 'so_chia_sai'])
    v, _ = V.phan_tich(SK1, K); b = '**1. Tòa án**\n- Nộp đơn tại Tòa án nhân dân cấp huyện.\n- Theo Luật Đất đai năm 2014 thì được.\n- Cường sai.'; m, da = S.va(b, S.soat(b, K, '2026-12', SK1), v)
    k('chữa: thay dòng sai tòa, bỏ dòng luật bịa, thêm vấn đề bỏ sót, giữ dòng đúng', 'Tòa án nhân dân khu vực' in m and 'năm 2014' not in m and 'Cường sai.' in m and '17 tuổi' in m and len(da) >= 3, m[:300]); k('chữa xong soát lại không còn lỗi nặng', not [x for x in S.soat(m, K, '2026-12', SK1) if x['nang'] == 'nặng'], [x for x in S.soat(m, K, '2026-12', SK1) if x['nang'] == 'nặng'])
def doc_():
    k('đọc JSON lẫn chữ', T.lay_json('Đây:\n```json\n{"a": [1, 2,],}\n```')['a'] == [1, 2])
    try: T.sua_du_kien({'tai_san': {'so_luong': 5, 'chu_so_huu': ['X']}, 'nguoi': []}); k('thiếu người thì báo rõ', False)
    except ValueError as e: k('thiếu người thì báo rõ', 'X' in str(e))
    for n, sk in (('1', SK1), ('2', SK2), ('3', SK3)):
        v, b = V.phan_tich(sk, K); h = T.ho_so(sk, K, v, b); k(f'vụ {n}: mọi căn cứ đều có trong kho', all(K.R.get(f'{m}#Điều {d}') or K.R.get(f'{m}#{d}') or K.R.get(m) for x in v for m, d in x['can_cu'])); k(f'vụ {n}: hồ sơ của phần mềm qua được bộ soát', not [e for e in S.soat(h, K, '2026-12', sk) if e['nang'] == 'nặng'], [e for e in S.soat(h, K, '2026-12', sk) if e['nang'] == 'nặng'])
if __name__ == '__main__':
    chia_(); soat_(); doc_(); print(f'{len(DAT)} đạt, {len(HONG)} hỏng', HONG or ''); sys.exit(1 if HONG else 0)
