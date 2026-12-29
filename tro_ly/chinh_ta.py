"""QĐ-81 · Sửa lỗi chính tả kiểu quét ảnh mà mô hình học theo ("đây mạnh", "vượt thâm quyền", "cuộc hợp").
Chỉ gồm các cụm sai trong mọi ngữ cảnh văn bản hành chính, chọn tay từ 227 ứng viên dò trên 1.552 bài máy viết và 6.676 bài học (cụm hiếm có cụm cùng chữ, khác dấu, gặp nhiều hơn 25 lần).
Cụm có thể đúng thì không đưa vào ("Vân Phong" ở Khánh Hòa, "điều chỉnh phù hợp", "tài sản sang tên", "chống địch") hoặc chỉ sửa khi chữ đứng trước, đứng sau loại trừ được nghĩa đúng ("phổ biến pháp luật", "nguyên nhân dẫn đến", "quần đảo tạo điều kiện").
sua(bài, đầu vào) → (bài mới, [(sai, đúng)]). Cụm có trong đầu vào của người soạn thì để nguyên. Không đổi số chữ, dòng, khoảng trắng."""
import re
_TEN_VB = r'(?:văn bản|công văn|quyết định|nghị quyết|nghị định|thông tư|chỉ thị|kết luận|thông báo|tờ trình|công điện|kế hoạch|báo cáo|luật|một|điều khoản)'
_CAP = """đây mạnh=đẩy mạnh|thê giới=thế giới|đấy mạnh=đẩy mạnh|đây nhanh=đẩy nhanh|đấy nhanh=đẩy nhanh|thúc đây=thúc đẩy|thúc đấy=thúc đẩy
thâm quyền=thẩm quyền|thâm quyển=thẩm quyền|thẩm quyển=thẩm quyền|thấm quyền=thẩm quyền|thầm quyền=thẩm quyền|thầm quyên=thẩm quyền|thấm quyên=thẩm quyền|thẩm quyên=thẩm quyền|thắm định=thẩm định|thâm định=thẩm định
tô chức=tổ chức|bô sung=bổ sung|bỗ sung=bổ sung|phô biến=phổ biến|thành phô=thành phố|cuộc hợp=cuộc họp|phiên hợp=phiên họp|kỳ hợp=kỳ họp|phối họp=phối hợp|phù họp=phù hợp
quyét định=quyết định|quyêt định=quyết định|kiêm soát=kiểm soát|biến pháp=biện pháp|chủ nhiêm=chủ nhiệm|chu nhiệm=chủ nhiệm|chính phù=chính phủ|chính quyên=chính quyền
chỉ tiết=chi tiết|địch bệnh=dịch bệnh|đâu tư=đầu tư|khác phục=khắc phục|xã họi=xã hội|nhân dẫn=nhân dân|triên khai=triển khai|thông bảo=thông báo|kêt quả=kết quả|kêt luận=kết luận|vướng măc=vướng mắc|hỗ chí=hồ chí"""
CAP = [tuple(x.split('=')) for x in _CAP.replace('\n', '|').split('|')]
_dau, _cuoi = r'(?<![\wÀ-ỹ])', r'(?![\wÀ-ỹ])'
TRUOC = {'biến pháp': 'phổ|chuyển|đột|thị', 'nhân dẫn': 'nguyên|tác', 'khác phục': '', 'thông bảo': 'bình|hưng|long|trị|đại|nguyên'}      # chữ đứng ngay trước mà có thì không sửa
SAU = {'biến pháp': 'luật|lý|lệnh|quy|chế', 'nhân dẫn': 'đến|tới|đầu|đường|chứng', 'khác phục': 'vụ|hồi|dựng|sức|tùng', 'chính phù': 'hợp|hiệu|du', 'chỉ tiết': 'kiệm|lộ|chế|giảm|giao|diện', 'cuộc hợp': 'tác|đồng|nhất|xướng|luyện|ca|hôn', 'kỳ hợp': 'tác|đồng|nhất|lý|pháp', 'phiên hợp': 'tác|đồng|nhất|lý|pháp',
       'đây mạnh': 'dạn|mẽ|hơn', 'đây nhanh': 'chóng|hơn|nhất', 'đấy mạnh': 'dạn|mẽ|hơn', 'đấy nhanh': 'chóng|hơn|nhất', 'kiêm soát': 'vé', 'chu nhiệm': 'vụ|kỳ', 'thông bảo': 'đảm|hiểm|vệ|hành'}
def _rx(s):
    a, b = TRUOC.get(s), SAU.get(s); tr = ''.join(f'(?<!{x} )(?<!{x}\\n)' for x in a.split('|')) if a else ''
    return re.compile(_dau + tr + r'(\s+)'.join(f'({re.escape(y)})' for y in s.split()) + _cuoi + (rf'(?!\s+(?:{b}){_cuoi})' if b else ''), re.I)
LUAT = [(_rx(s), s, d) for s, d in CAP]
RIENG = [(re.compile(r'(\(để\s+)(b[íiì]c|b/e|bíe|b/c\.)(?=\))', re.I), 'b/c'), (re.compile(_dau + r'(đại\s+)(điện)(?=\s+(?:lãnh|các|bộ|cơ|của|văn|ủy)' + _cuoi + ')', re.I), 'diện'), (re.compile(_dau + r'(yêu\s+)(câu)' + _cuoi, re.I), 'cầu'), (re.compile(r'((?:tổ\s+chức|bộ|sở|ngành)\s+Y\s+)(tê)' + _cuoi, re.I), 'tế'), (re.compile(_dau + r'(thông\s+báo\s+)(đề)(?=\s+(?:các|bộ|ủy\s+ban|cơ\s+quan|quý|văn\s+phòng)' + _cuoi + ')', re.I), 'để'), (re.compile(_dau + r'(thực\s+)(hiệc)' + _cuoi, re.I), 'hiện'), (re.compile(_dau + r'(' + _TEN_VB.replace(' ', r'\s+') + r'\s+)(sô)' + _cuoi, re.I), 'số'), (re.compile(r'(?<!liên )(?<!quan )' + _dau + r'(hệ\s+)(thông)(?=\s+(?:văn\s+bản|chính\s+trị|pháp\s+luật|tổ\s+chức|giao\s+thông|đường|điện|cơ\s+quan|hành\s+chính))', re.I), 'thống'),
         (re.compile(_dau + r'(các\s+)(tình)(?=,\s+thành\s+phố)', re.I), 'tỉnh'), (re.compile(_dau + r'(thành\s+)(phó)(?=\s+(?:Hà Nội|Hồ Chí Minh|Đà Nẵng|Hải Phòng|Cần Thơ|Huế))'), 'phố'), (re.compile(_dau + r'((?:giáo\s+dục\s+và|công\s+tác|chương\s+trình|kinh\s+phí|cơ\s+sở)\s+)(đảo)(?=\s+tạo' + _cuoi + r'(?!\s+(?:điều|thành|ra|nên|lập)' + _cuoi + '))', re.I), 'đào')]
def _kieu(mau, moi): return moi.upper() if len(mau) > 1 and mau.isupper() else moi[0].upper() + moi[1:] if mau[:1].isupper() else moi


def sua(t, dau_vao=''):
    vao, bo = re.sub(r'\s+', ' ', dau_vao).lower(), []
    for rx, sai, dung in LUAT:
        if sai in vao: continue
        a, b = dung.split()
        def th(m): bo.append((re.sub(r'\s+', ' ', m.group(0)), dung)); return _kieu(m.group(1), a) + m.group(2) + _kieu(m.group(3), b)
        t = rx.sub(th, t)
    for rx, dung in RIENG:
        def th(m):
            cu = re.sub(r'\s+', ' ', m.group(0))
            if cu.lower() in vao: return m.group(0)
            bo.append((cu, re.sub(r'\s+', ' ', m.group(1)) + dung)); return m.group(1) + _kieu(m.group(2), dung)
        t = rx.sub(th, t)
    n = len(re.findall('Ð|UBNĐ', t))                                  # chữ Eth (U+00D0) nhìn giống Đ; "TGĐÐ" là lỗi quét của "TGĐ"
    if n: t = t.replace('ĐÐ', 'Đ').replace('Ð', 'Đ').replace('UBNĐ', 'UBND')
    return t, bo
