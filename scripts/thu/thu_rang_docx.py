"""Phép thử có răng cho xuất .docx (QĐ-27, lỗi K3 mô phỏng).
Thân bài thông báo/công điện không được in đậm căn giữa; phụ lục sau khối ký không dồn vào cột người ký; không mất chữ.
Chạy: python3 scripts/thu/thu_rang_docx.py [đường dẫn xuat_docx.py khác để chứng răng]"""
import sys, re, io, zipfile, collections, importlib.util, os
p = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', '..', 'ban_soan_thao', 'xuat_docx.py')
s = importlib.util.spec_from_file_location('xd', p); X = importlib.util.module_from_spec(s); s.loader.exec_module(X)
CD = """CÔNG ĐIỆN
Về việc khắc phục hậu quả mưa lớn tại các tỉnh miền Trung
THỦ TƯỚNG CHÍNH PHỦ điện:
- Chủ tịch Ủy ban nhân dân các tỉnh: Quảng Bình, Quảng Trị.
Trong những ngày qua, mưa lớn đã gây ngập sâu tại nhiều địa phương, làm 3 người chết.
1. Yêu cầu Chủ tịch Ủy ban nhân dân các tỉnh khẩn trương tổ chức tìm kiếm người mất tích.
Nơi nhận:
- Như trên;
- Lưu: VT.
KT. THỦ TƯỚNG
PHÓ THỦ TƯỚNG
Trần Văn A"""
TB = """THÔNG BÁO
Kết luận của Phó Thủ tướng tại cuộc họp về dự án điện gió
Ngày 05 tháng 3 năm 2025, Phó Thủ tướng đã chủ trì cuộc họp với các bộ, ngành liên quan.
Sau khi nghe báo cáo, Phó Thủ tướng kết luận như sau:
1. Bộ Công Thương chủ trì, phối hợp với các địa phương rà soát danh mục dự án.
Nơi nhận:
- Như trên;
- Lưu: VT.
KT. BỘ TRƯỞNG, CHỦ NHIỆM
PHÓ CHỦ NHIỆM
Nguyễn Văn B
PHỤ LỤC
DANH MỤC DỰ ÁN
Dự án điện gió Hướng Linh 1"""
def doan(b):
    x = zipfile.ZipFile(io.BytesIO(b)).read('word/document.xml').decode()
    return [(re.sub('<[^>]+>', '', q), '<w:b/>' in q and 'w:jc w:val="center"' in q) for q in re.findall(r'<w:p>.*?</w:p>', x, re.S)]
loi = []
for ten, t, than in (('công điện', CD, ['Trong những ngày qua', '1. Yêu cầu']), ('thông báo', TB, ['Ngày 05 tháng 3', 'Sau khi nghe', '1. Bộ Công Thương'])):
    b = X.tao(t); D = doan(b)
    for c in than:
        if any(txt.startswith(c) and dc for txt, dc in D): loi.append(f'{ten}: đoạn thân bài "{c}" bị in đậm căn giữa')
    tui = lambda z: collections.Counter(re.sub(r'\s', '', z))
    if tui(t) - tui(X.chu_trong_docx(b)): loi.append(f'{ten}: mất chữ')
x = zipfile.ZipFile(io.BytesIO(X.tao(TB))).read('word/document.xml').decode()
if 'w:type="page"' not in x: loi.append('thông báo: phụ lục không sang trang riêng')
# QĐ-59: chỗ trống ("…", "[Tên …]") gạch chân để người soạn điền; chữ thường không gạch; không mất chữ
CT = """THÔNG BÁO
Về việc rà soát hồ sơ
Giao … chủ trì, phối hợp với [Tên cơ quan] hoàn thành trước ngày … tháng … năm 2026.
Nơi nhận:
- Như trên;
- Lưu: VT, ….
CHỦ TỊCH
[Họ và tên]"""
b = X.tao(CT); x = zipfile.ZipFile(io.BytesIO(b)).read('word/document.xml').decode()
runs = re.findall(r'<w:r>(?:(?!</w:r>).)*?<w:t[^>]*>([^<]*)</w:t></w:r>', x, re.S); gach = re.findall(r'<w:u w:val="single"/></w:rPr><w:t[^>]*>([^<]*)</w:t>', x)
for c in ('[Tên cơ quan]', '[Họ và tên]', '…'):
    if c not in gach: loi.append(f'chỗ trống "{c}" không gạch chân')
if any(re.search(r'chủ trì|rà soát|Như trên', g) for g in gach): loi.append('chữ thường bị gạch chân')
tui = lambda z: collections.Counter(re.sub(r'\s', '', z))
if tui(CT) - tui(X.chu_trong_docx(b)): loi.append('văn bản có chỗ trống: mất chữ')
print('ĐẠT' if not loi else 'TRƯỢT:\n  ' + '\n  '.join(loi)); sys.exit(1 if loi else 0)
