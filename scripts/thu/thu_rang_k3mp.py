"""Phép thử có răng cho các sửa sau K3 mô phỏng (QĐ-27). Chạy: python3 scripts/thu/thu_rang_k3mp.py"""
import sys, os
G = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'); sys.path.insert(0, os.path.join(G, 'ban_soan_thao'))
import loi as L, van_ban_cu as V
loi = []
nhom = lambda co: [c['nhom'] for c in co]
dv = 'Kết luận của Phó Thủ tướng tại cuộc họp ngày 12/11/2024 về điện gió'
BAI = """THÔNG BÁO
Kết luận của Phó Thủ tướng
Ngày 30 tháng 11 năm 2024, Phó Thủ tướng chủ trì cuộc họp với [Họ và tên], đại diện Bộ Công Thương.
Căn cứ Nghị định số 168/2024/NĐ-CP ngày 26 tháng 12 năm 2024 của Chính phủ, mục tiêu đạt 10.000 MW.
Nơi nhận:
- Như trên;
- Lưu: VT."""
co = L.kiem_noi_dung(BAI, dv, '2024-12-01', soan=True); dt = [c['doi_tuong'] for c in co if c['nhom'] == 'khong_co_trong_dau_vao']
if 'cho_trong' not in nhom(co): loi.append('không bắt chỗ trống [Họ và tên]')
if 'chua_xong' in nhom(co): loi.append('báo nhầm "chưa xong" khi đã có Nơi nhận')
if not any('30 tháng 11' in x for x in dt): loi.append('không bắt ngày họp tự thêm')
if any('26 tháng 12' in x for x in dt): loi.append('báo nhầm ngày của căn cứ (đứng sau số ký hiệu)')
if not any('10.000 MW' in x for x in dt): loi.append('không bắt số liệu tự thêm')
if 'chua_xong' not in nhom(L.kiem_noi_dung(BAI.split('Nơi nhận')[0], dv, soan=False)): loi.append('không bắt bản bị cắt (thiếu phần cuối)')
if L.kiem_noi_dung('THÔNG BÁO\nNội dung đầy đủ, ngày 12/11/2024.\nNơi nhận:\n- Lưu: VT.', dv, '2024-12-01', soan=True): loi.append('bản sạch bị gắn cờ')
t = V._thay_trich_yeu('Số: 1/UBND\nV/v cũ\nChỉ Lăng - Hữu Nghị  Kính gửi:\n- Bộ X.\nNội dung', 'Công văn', 'V/v mới')[0]
if 'Kính gửi:' not in t: loi.append('thay trích yếu làm mất "Kính gửi:" dính cuối dòng')
print('QĐ-27:', 'ĐẠT' if not loi else 'TRƯỢT:\n  ' + '\n  '.join(loi))
if loi: sys.exit(1)

# ---- QĐ-28: văn bản cũ chịu lỗi OCR, cờ việc cũ, bộ máy 2025, luật mới cùng tên
loi2 = []
CU = """phun
Cơ quan: VĂN PHÒNG CHÍNH PHÙ
VĂN PHÒNG CHÍNH PHỦ CỘNG HOÀ XÃ HỘI CHỦ NGHĨA VIỆT NAM
—— Độc lập - Tự do - Hạnh phúc
Só:3350/VPCP-CN Hà Nội, ngày28tháng 4 năm 2023
V/w dự thảo Nghị định quản lý,
khai thác cảng hàng không
ẾN ổ:..C............
Kính gửi: Sở Tài nguyên và Môi trường tỉnh Thái Nguyên.
Căn cứ Luật Đất đai ngày 29 tháng 11 năm 2013, xét đề nghị của Công ty Cổ phần Hương Sơn tại văn bản ngày 10 tháng 4 năm 2023 về Dự án khu dân cư Bắc Sơn diện tích 12,5 ha, đề nghị báo cáo trước ngày 15 tháng 5 năm 2023 tại cuộc họp ngày 12 tháng 4Š năm 2023.
Nơi nhận:
- Như trên;
- Lưu: VT."""
r = V.chuyen(L.Loi(), CU, 'Công văn', '812/VPCP-CN', '2025-09-10', 'V/v sửa đổi quy chế')
b = r['ban_nhap']; dt = {(c['nhom'], c['ma']): c['doi_tuong'] for c in r['co']}
if set(r['da_thay']) != {'số, ký hiệu', 'ngày tháng', 'trích yếu'}: loi2.append(f'bản quét méo: chỉ thay được {r["da_thay"]}')
if 'Cơ quan: VĂN' in b or 'ẾN ổ' in b or 'phun' in b: loi2.append('không bỏ dòng rác của bản quét')
if 'Kính gửi: Sở' not in b: loi2.append('mất dòng Kính gửi')
if 'khai thác cảng' in b: loi2.append('sót dòng thứ hai của trích yếu cũ')
nc = [c['doi_tuong'] for c in r['co'] if c['ma'] == 'ngay_cu']
if not any('10 tháng 4' in x for x in nc) or not any('15 tháng 5' in x for x in nc): loi2.append('không cờ ngày của việc cũ')
if any('2013' in x for x in nc): loi2.append('cờ nhầm ngày ban hành của luật')
if ('ngay_cu', 'ngay_meo') not in dt: loi2.append('không cờ ngày méo chữ')
vc = ' | '.join(c['doi_tuong'] for c in r['co'] if c['nhom'] == 'viec_cu')
if 'Hương Sơn' not in vc or '12,5 ha' not in vc or 'Dự án khu dân cư' not in vc: loi2.append('không cờ thực thể của việc cũ: ' + vc)
if ('bo_may', 'so_cu') not in dt: loi2.append('không cờ Sở Tài nguyên và Môi trường sau 01/3/2025')
if ('het_hieu_luc', 'co_luat_moi') not in dt: loi2.append('không cờ Luật Đất đai 2013 đã có luật mới')
if ('bo_may', 'dia_gioi_cu') in dt: loi2.append('cờ nhầm cấp huyện (chỉ có tỉnh Thái Nguyên)')
if L.kiem_bo_may_2025('Sở Tài nguyên và Môi trường; thành phố Thái Nguyên', '2024-05-01'): loi2.append('cờ bộ máy 2025 cho văn bản trước khi sắp xếp')
if not L.kiem_bo_may_2025('Ủy ban nhân dân thành phố Thái Nguyên', '2025-08-01'): loi2.append('không cờ thành phố thuộc tỉnh sau 01/7/2025')
if L.kiem_bo_may_2025('Ủy ban nhân dân Thành phố Hồ Chí Minh', '2025-08-01'): loi2.append('cờ nhầm thành phố trực thuộc trung ương')
print('QĐ-28:', 'ĐẠT' if not loi2 else 'TRƯỢT:\n  ' + '\n  '.join(loi2))
if loi2: sys.exit(1)

# ---- QĐ-28: ô ý chỉ đạo
loi3 = []
lo3 = L.Loi(); A = ('Thông báo', 'Văn phòng Chính phủ', '442/TB-VPCP', '2024-10-01', 'Kết luận của Phó Thủ tướng về điện gió ngoài khơi')
cb0 = lo3.chuan_bi_soan(*A); cb1 = lo3.chuan_bi_soan(*A, y_chi_dao='  ')
if cb0['loi_yeu_cau'] != cb1['loi_yeu_cau'] or cb1.get('y_chi_dao'): loi3.append('ý chỉ đạo trống mà lời yêu cầu đổi')
cb2 = lo3.chuan_bi_soan(*A, y_chi_dao='Họp 20/9/2024; mục tiêu 2030 khoảng 6.000 MW; Bộ Công Thương chủ trì.')
if '6.000 MW' not in cb2['loi_yeu_cau'] or cb2['loi_yeu_cau'].index('6.000 MW') > cb2['loi_yeu_cau'].index('Viết đủ các thành phần'): loi3.append('ý chỉ đạo không vào lời yêu cầu, trước câu lệnh cuối')
k = lo3.hau_xu_ly('THÔNG BÁO\nNgày 20 tháng 9 năm 2024, Phó Thủ tướng chủ trì cuộc họp; mục tiêu 6.000 MW.\nNơi nhận:\n- Lưu: VT.', cb2)
g = {c['nhom']: c['doi_tuong'] for c in k['co']}
if 'khong_co_trong_dau_vao' in g: loi3.append('cờ "máy tự thêm" cho dữ kiện có trong ý chỉ đạo: ' + g['khong_co_trong_dau_vao'])
if 'Bộ Công Thương' not in g.get('bo_sot', '') or '20/9/2024' in g.get('bo_sot', '') or '6.000' in g.get('bo_sot', ''): loi3.append('cờ bỏ sót sai: ' + g.get('bo_sot', '(không có)'))
try: L.chuan_y_chi_dao('x' * 3001); loi3.append('không chặn ý chỉ đạo quá dài')
except L.TuChoi: pass
print('Ý chỉ đạo:', 'ĐẠT' if not loi3 else 'TRƯỢT:\n  ' + '\n  '.join(loi3))
if loi3: sys.exit(1)

# ---- QĐ-32: viết tiếp phần cuối là mặc định của May.soan_nhap
loi4 = []
class _Gia(L.May):
    def __init__(self, tho): L.Loi.__init__(self); self.tho = tho; self.goi = 0
    def _sinh(self, u, mt, tien_do=None, tien_to='', nhiet_do=0.0, hat=0):
        self.goi += 1; return '- Như trên;\n- Lưu: VT.' if tien_to else self.tho
A4 = ('Công điện', 'Thủ tướng Chính phủ', '12/CĐ-TTg', '2024-03-05', 'Về việc phòng, chống hạn mặn')
g = _Gia('CÔNG ĐIỆN\nVề việc phòng, chống hạn mặn\nYêu cầu các bộ, ngành chủ động ứng phó.'); k = g.soan_nhap(*A4, ngoai_pham_vi=True)
if 'ứng phó./.\n\nNơi nhận:\n- Như trên;' not in k['ban_nhap'] or not k['da_viet_tiep'] or not any(c['ma'] == 'da_viet_tiep' for c in k['co']): loi4.append('bản bị cắt không được viết tiếp phần cuối có "./." và cờ')
du = 'CÔNG ĐIỆN\nVề việc phòng, chống hạn mặn\nYêu cầu chủ động ứng phó./.\nNơi nhận:\n- Như trên;\n- Lưu: VT.'
g2 = _Gia(du); k2 = g2.soan_nhap(*A4, ngoai_pham_vi=True)
if g2.goi != 1 or k2['da_viet_tiep'] or 'Lưu: VT.' not in k2['ban_nhap'] or k2['ban_nhap'].count('Nơi nhận') != 1: loi4.append('bản đủ phần cuối bị viết tiếp hoặc bị đổi')
print('QĐ-32:', 'ĐẠT' if not loi4 else 'TRƯỢT:\n  ' + '\n  '.join(loi4)); sys.exit(1 if loi4 else 0)
