"""Lớp mô hình của cổng che thông tin cá nhân (QĐ-20). Chạy SAU hai lớp luật (bộ che của kho và scripts/che_bo_sung.py).
Mô hình: OpenMed/OpenMed-PII-Vietnamese-BigMed-Large-278M-v1 (XLM-RoBERTa base, Apache-2.0), bản f253fd93, chạy trên CPU, không cần mạng sau khi tải.
Mô hình dò rộng; các luật lọc tất định bên dưới giữ lại những thứ chính sách của dự án KHÔNG che:
  tên cán bộ đang thi hành công vụ, tên đường/trường/bệnh viện/địa danh mang tên người, tên đường không kèm số nhà,
  mã số doanh nghiệp, mã số thuế, số hiệu văn bản, số tiền, ngày ban hành.
  VBHC_PII_MODEL=<thư mục mô hình>   (mặc định ~/.cache/vbhc/OpenMed-PII-Vietnamese-BigMed-Large-278M-v1)
  che(t) → (văn bản, bộ đếm)"""
import os, re, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import m8_lam_sach as LS
MO_HINH = os.environ.get('VBHC_PII_MODEL', os.path.expanduser('~/.cache/vbhc/OpenMed-PII-Vietnamese-BigMed-Large-278M-v1'))
BAN_MO_HINH = 'OpenMed/OpenMed-PII-Vietnamese-BigMed-Large-278M-v1@f253fd932f0508be1eac3d1323e41bc3efe2ef70'
NGUONG = float(os.environ.get('VBHC_PII_NGUONG', '0.5'))
TEN = {'FIRSTNAME', 'LASTNAME', 'MIDDLENAME', 'ACCOUNTNAME'}
SO = {'PHONE': '[SĐT]', 'SSN': '[SỐ ĐỊNH DANH]', 'BANKACCOUNT': '[SỐ TÀI KHOẢN]', 'IBAN': '[SỐ TÀI KHOẢN]', 'CREDITCARD': '[SỐ TÀI KHOẢN]', 'VRM': '[BIỂN SỐ]', 'VIN': '[BIỂN SỐ]'}
DIA = {'STREET', 'BUILDINGNUMBER', 'SECONDARYADDRESS'}
_p = None
def ong():
    global _p
    if _p is None:
        from transformers import pipeline
        import transformers; transformers.logging.set_verbosity_error()
        _p = pipeline('token-classification', model=MO_HINH, aggregation_strategy='simple', device=-1)
    return _p

CO_SO = re.compile(r'(?i)(?:đường|phố|phường|xã|huyện|quận|thị\s+trấn|thị\s+xã|tỉnh|thành\s+phố|cầu|bệnh\s+viện|trường|THPT|THCS|tiểu\s+học|mầm\s+non|quỹ|học\s+bổng|giải\s+thưởng|công\s+ty|doanh\s+nghiệp|hợp\s+tác\s+xã|tàu|hội|đại\s+học|học\s+viện|nhà\s+văn\s+hóa|khu|tuyến|ngõ|hẻm|giống|tác\s+phẩm|chương\s+trình|đề\s+án|lăng|đền|tượng\s+đài|nhà\s+lưu\s+niệm|khu\s+lưu\s+niệm|Quốc\s+sư|Trạng|danh\s+nhân|anh\s+hùng|sử\s+gia|nhà\s+thơ|nhà\s+văn|thi\s+hào|di\s+tích|bảo\s+tàng|nhà\s+thi\s+đấu|sân\s+vận\s+động|chợ|bến|cảng|ga|đảo|đồn|trạm|đội|đoàn|bộ\s+đội|DNTN|TNHH|cổ\s+phần|chi\s+nhánh|nhà\s+máy|xí\s+nghiệp|tập\s+đoàn)\s+(?:[\w.\x27\u2019-]+\s+){0,3}$')
CHUC = re.compile(rf'(?:{LS.CHUC_DAI}{LS.DUOI}|(?<![-/]){LS.CHUC_TAT}|(?:Đại|Thượng|Trung|Thiếu)\s+(?:tướng|tá|úy)|Chuẩn\s+đô\s+đốc|Phó\s+Đô\s+đốc|Đô\s+đốc|Giáo\s+sư|Phó\s+Giáo\s+sư|GS\.|PGS\.|TS\.|ThS\.|đồng\s+chí|Đồng\s+chí|đ/c|Đ/c|Trưởng\s+phòng|Phó\s+trưởng\s+phòng|Chi\s+cục\s+trưởng|Chánh\s+án|Viện\s+trưởng|Trưởng\s+công\s+an|Đại\s+biểu|người\s+phát\s+ngôn|Người\s+phát\s+ngôn|Người\s+ký|người\s+ký|KT\.|TM\.|Q\.)[ \t:,.\-–]*(?:[\w.]+[ \t]+){{0,6}}$')
SAU_CB = re.compile(r'^[ \t,(–-]*(?:giữ\s+chức|thôi\s+giữ|được\s+bổ\s+nhiệm|làm\s+Trưởng|làm\s+Phó|Giám\s+đốc|Phó\s+Giám\s+đốc|Chủ\s+tịch|Phó\s+Chủ\s+tịch|Trưởng\s+ban|Bí\s+thư|chịu\s+trách\s+nhiệm\s+thi\s+hành|nguyên\s)')
TRUOC_CB = re.compile(r'(?i)(?:bổ\s+nhiệm(?:\s+lại)?|miễn\s+nhiệm|điều\s+động|cử|giao|phân\s+công|bầu)\s+(?:ông|bà|đồng\s+chí)?\s*$')
KHONG_SO = re.compile(r'(?i)(?:mã\s+số\s+(?:doanh\s+nghiệp|thuế|dự\s+án|thủ\s+tục|hồ\s+sơ|ĐVQHNS|đơn\s+vị)|MST|mã\s+số|đăng\s+ký\s+(?:kinh\s+doanh|doanh\s+nghiệp)|giấy\s+chứng\s+nhận|giấy\s+phép|hợp\s+đồng|số\s+hiệu|mã\s+TTHC|mã\s+thủ\s+tục|Quyết\s+định|Nghị\s+định|Thông\s+tư|Công\s+văn|tuyến|kinh\s+phí|tổng\s+(?:mức|số|cộng)|dự\s+toán|số\s+tiền|giá\s+trị)[^\n]{0,40}$')
SAU_TIEN = re.compile(r'^\s*(?:đồng|triệu|tỷ|nghìn|ngàn|VNĐ|VND|USD|m2|m²|ha|km|tấn|kg|người|hộ|/)')
DIA_KHOA = re.compile(r'(?i)(?<![\w])(?:địa\s+chỉ|đ/c|trú|ngụ|ở\s+tại|cư\s+trú|chỗ\s+ở|nơi\s+ở|HKTT|thường\s+trú|tạm\s+trú|quê\s+quán|số\s+nhà|SN)\b[^\n]{0,60}$')
SINH = re.compile(r'(?i)(?:sinh|SN|NTNS|s\.\s?n\.|birth|DOB|năm\s+sinh|tuổi)[^\n]{0,30}$')

def _mo_rong(t, a, b):
    while a > 0 and (t[a - 1].isalnum() or t[a - 1] in "'’"): a -= 1
    while b < len(t) and (t[b].isalnum() or t[b] in "'’"): b += 1
    return a, b

def _khuc(t, toi_da=1200):
    """Cắt theo dòng, gộp dòng cho tới khoảng 1.200 ký tự; trả (vị trí đầu, đoạn)."""
    out, dau, cur = [], 0, ''
    for dong in t.split('\n'):
        if cur and len(cur) + len(dong) + 1 > toi_da: out.append((dau, cur)); dau += len(cur) + 1; cur = dong
        else: cur = cur + '\n' + dong if cur else dong
    out.append((dau, cur)); return out

def thuc_the(t):
    E = []
    for dau, doan in _khuc(t):
        if not doan.strip(): continue
        for e in ong()(doan):
            if e['score'] < NGUONG: continue
            a, b = _mo_rong(t, dau + e['start'], dau + e['end'])
            if b > a: E.append([a, b, e['entity_group'], float(e['score'])])
    E.sort(); G = []   # gộp các mảnh tên liền nhau thành một họ tên
    for e in E:
        if G and e[2] in TEN and G[-1][2] == 'TEN' and re.fullmatch(r"[ \t]{0,2}", t[G[-1][1]:e[0]]): G[-1][1] = max(G[-1][1], e[1]); continue
        if G and e[0] < G[-1][1]: G[-1][1] = max(G[-1][1], e[1]); continue
        G.append([e[0], e[1], 'TEN' if e[2] in TEN else e[2], e[3]])
    return G

def che(t):
    n = collections.Counter(); thay = []; giu_cuoi = None
    for a, b, g, s in thuc_the(t):
        x = t[a:b]; truoc = t[max(0, a - 120):a].split('\n')[-1]; sau = t[b:b + 60]
        if '[' in x or ']' in x: continue
        if re.match(r'^[\w.\-–]*\s*/\s*(?:\d{4}/)?[A-ZĐ]', sau) or re.search(r'/[A-ZĐ]', x): n['giu_so_hieu_van_ban'] += 1; continue
        if g == 'TEN':
            gon = re.sub(r'\s+', ' ', t[max(0, a - 120):a])   # gộp xuống dòng: chức danh hay bị OCR ngắt dòng
            if not re.search(r'[^\W\d_]', x): continue
            tu_ = x.split(); dau_ = [gon + ' '.join(tu_[:j]) + (' ' if j else '') for j in range(min(3, len(tu_)))]   # mô hình hay nuốt chữ cuối của chức danh ("tướng Vũ Đức Đam")
            if len(x) < 2 or LS.la_dia_danh(x) or any(CO_SO.search(p) for p in dau_): n['giu_ten_co_so'] += 1; continue
            if any(CHUC.search(p) for p in dau_) or SAU_CB.search(sau) or TRUOC_CB.search(gon) or (giu_cuoi is not None and re.fullmatch(r'\s*(?:,|và)\s*', t[giu_cuoi:a])):
                n['giu_ten_can_bo'] += 1; giu_cuoi = b; continue
            if re.search(r'Lưu\s*:|Nơi\s+nhận', t[max(0, a - 800):a]): n['giu_ten_khoi_ky_noi_nhan'] += 1; giu_cuoi = b; continue   # khối nơi nhận và chữ ký: tên cán bộ; tên người dân có danh xưng đã do lớp luật xử lý
            thay.append((a, b, '[HỌ TÊN]')); n['ho_ten'] += 1
        elif g in SO:
            if sum(c.isdigit() for c in x) < (5 if g == 'VRM' else 7) and g != 'VRM': continue
            if KHONG_SO.search(truoc) or SAU_TIEN.search(sau) or re.match(r'^/\d', sau): n['giu_so'] += 1; continue
            thay.append((a, b, SO[g])); n[g.lower()] += 1
        elif g == 'EMAIL':
            thay.append((a, b, '[EMAIL]')); n['email'] += 1
        elif g in DIA:
            co_chu_so = re.search(r'[^\W\d_]', x) and (re.search(r'\d', x) or re.search(r'\d', t[max(0, a - 15):a]))   # số nhà kèm tên đường
            if not (co_chu_so or DIA_KHOA.search(truoc)): n['giu_dia_danh'] += 1; continue
            thay.append((a, b, '[ĐỊA CHỈ]')); n['dia_chi'] += 1
        elif g == 'DATEOFBIRTH' or (g == 'DATE' and SINH.search(truoc[-40:])):
            nam = re.findall(r'(1[5-9]\d\d|20\d\d)', x)
            if nam and int(nam[-1]) < 1920: n['giu_ngay_lich_su'] += 1; continue
            ten_ngay_truoc = any(z[2] == '[HỌ TÊN]' and 0 <= a - z[1] <= 8 for z in thay)
            if not (SINH.search(truoc[-40:]) or ten_ngay_truoc): n['giu_ngay'] += 1; continue
            thay.append((a, b, '[NGÀY SINH]')); n['ngay_sinh'] += 1
    for a, b, r in sorted(thay, reverse=True): t = t[:a] + r + t[b:]
    return t, n
