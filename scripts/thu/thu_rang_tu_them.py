"""QĐ-61 · răng của bộ bắt "máy tự thêm" tên người, tên cơ quan/đơn vị (luật 13 kho dữ liệu: thiếu thì để trống, không điền sẵn).
Viết TRƯỚC khi sửa loi.py. Chạy trên loi.py cũ phải TRƯỢT (không bắt các ca dương).
  python3 scripts/thu/thu_rang_tu_them.py [đường dẫn loi.py khác]
Ca dương: chuỗi phải có trong cờ khong_co_trong_dau_vao. Ca âm: không cờ nào được chứa chuỗi đó."""
import importlib.util, os, sys
G = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [os.path.join(G, 'scripts'), os.path.join(G, 'ban_soan_thao')]; os.chdir(G)
p = sys.argv[1] if len(sys.argv) > 1 else os.path.join(G, 'ban_soan_thao', 'loi.py')
sp = importlib.util.spec_from_file_location('loi_thu', p); L = importlib.util.module_from_spec(sp); sp.loader.exec_module(L)
DAU = 'ỦY BAN NHÂN DÂN\nTỈNH THÁI BÌNH\nCỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM\nĐộc lập - Tự do - Hạnh phúc\nSố: 145/TB-UBND\nThái Bình, ngày 29 tháng 10 năm 2024\nTHÔNG BÁO\nKết quả chỉ đạo, điều hành tuần 43\n'
CUOI = '\nNơi nhận:\n- Như trên;\n- Lưu: VT.\nTL. CHỦ TỊCH\nCHÁNH VĂN PHÒNG\n[Họ và tên]'
DV = 'Thông báo kết quả chỉ đạo, điều hành của UBND tỉnh Tuần 43 Văn phòng UBND tỉnh Sở Tài chính'
CA = [  # (tên ca, thân bài, chuỗi, phải bắt?)
    ('họ tên sau chức danh', 'Phó Chủ tịch Thường trực UBND tỉnh Đào Mạnh Cường đã chủ trì cuộc họp.', 'Đào Mạnh Cường', True),
    ('họ tên sau "đồng chí"', 'Giao đồng chí Trần Thị Bình theo dõi, đôn đốc.', 'Trần Thị Bình', True),
    ('họ tên người ký máy điền', 'Giao các sở thực hiện.', 'Nguyễn Văn An', True),
    ('sở không có trong đầu vào', 'Giao Sở Kế hoạch và Đầu tư chủ trì, phối hợp với các đơn vị.', 'Sở Kế hoạch và Đầu tư', True),
    ('bộ không có trong đầu vào', 'Đề nghị Bộ Giao thông vận tải hướng dẫn thực hiện.', 'Bộ Giao thông vận tải', True),
    ('công an tỉnh có tên riêng', 'Giao Công an tỉnh Đồng Nai bảo đảm an ninh.', 'Công an tỉnh Đồng Nai', True),
    ('thành phố Hồ Chí Minh', 'Phối hợp với Thành phố Hồ Chí Minh tổ chức hội nghị.', 'Hồ Chí Minh', False),
    ('tư tưởng Hồ Chí Minh', 'Học tập và làm theo tư tưởng, đạo đức, phong cách Hồ Chí Minh.', 'Hồ Chí Minh', False),
    ('tên đường', 'Địa điểm: số 10 đường Trần Hưng Đạo.', 'Trần Hưng Đạo', False),
    ('chỗ trống họ tên', 'Giao các sở thực hiện.', '[Họ và tên]', False),
    ('sở có trong đầu vào', 'Giao Sở Tài chính chủ trì thẩm định.', 'Sở Tài chính', False),
    ('cơ quan ban hành chung chung', 'Ủy ban nhân dân tỉnh yêu cầu các sở, ban, ngành thực hiện.', 'Ủy ban nhân dân tỉnh', False),
    ('cơ quan sau số ký hiệu văn bản dẫn', 'Thực hiện Tờ trình số 3/TTr-BGTVT ngày 17 tháng 01 năm 2025 của Bộ Giao thông vận tải về đề án.', 'Bộ Giao thông vận tải', False),
    ('các sở viết thường', 'Các sở, ban, ngành, địa phương tiếp tục thực hiện.', 'sở, ban, ngành', False),
    ('họ tên không nuốt chữ thường có dấu phía sau', 'Đồng chí Nguyễn Xuân Phúc đã chỉ đạo quyết liệt.', 'Phúc đã', False),
    ('họ cuối dòng không nối sang dòng sau', 'Phối hợp với xã Hương Giang\nKính gửi các đơn vị liên quan.', 'Giang\nKính', False),
    ('tên cơ quan không nuốt chữ "biết"', 'Văn phòng Chính phủ thông báo để Bộ Giao thông vận tải biết, thực hiện.', 'tải biết', False),
    ('tên có "Phát triển"', 'Giao Bộ Kế hoạch và Đầu tư, Bộ Nông nghiệp và Phát triển nông thôn hướng dẫn.', 'Bộ Nông nghiệp và Phát triển nông thôn', True),
    ('tên cơ quan xuống dòng giữa chừng', 'Đề nghị Bộ Nông nghiệp và Phát\ntriển nông thôn hướng dẫn.', 'Bộ Nông nghiệp và Phát\ntriển nông thôn', True),
    ('địa danh trong đầu vào', 'Tình hình kinh tế tỉnh Thái Bình tuần 43 ổn định.', 'Thái Bình', False),
]
loi = []
for ten, than, chuoi, phai in CA:
    cuoi = CUOI.replace('[Họ và tên]', 'Nguyễn Văn An') if ten == 'họ tên người ký máy điền' else CUOI
    co = [c for c in L.kiem_noi_dung(DAU + than + cuoi, DV, '2024-10-29', soan=True) if c['nhom'] == 'khong_co_trong_dau_vao']
    bat = any(chuoi in str(c.get('doi_tuong', '')) for c in co)
    if bat != phai: loi.append(f'{ten}: {"không bắt" if phai else "bắt nhầm"} "{chuoi}"')
print('ĐẠT' if not loi else 'TRƯỢT:\n  ' + '\n  '.join(loi)); sys.exit(1 if loi else 0)
