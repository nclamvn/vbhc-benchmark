"""Lớp che bổ sung (08/12/2026) cho các dạng thông tin cá nhân mà phép thử răng (scripts/thu_rang_pii.py) cho thấy bộ che của kho bỏ lọt.
Chỉ gồm luật TẤT ĐỊNH đọc được bằng mắt. Họ tên đứng trần (không "ông/bà", không "hộ") KHÔNG nằm ở đây: luật cứng sẽ che nhầm tên đường, tên trường, nên phần đó thuộc lớp mô hình.
  che(t) → (văn bản, bộ đếm theo luật)"""
import re, sys, os, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import m8_lam_sach as LS
DIA_CHI = re.compile(r'((?:HKTT|(?:hộ|Hộ) khẩu thường trú tại|(?:chỗ|Chỗ|nơi|Nơi) ở hiện (?:nay|tại)|(?:quê|Quê) quán|(?:Nơi|NƠI|nơi) (?:cư trú|CƯ TRÚ)|ĐỊA CHỈ|Dia chi|dia chi|Địachỉ|(?:Chỗ|chỗ) ở|(?:Thường|thường) trú)\s*:\s*|(?<![\w])(?:ngụ|Ngụ)(?:\s+tại)?\s+(?=(?:số|ấp|thôn|xóm|tổ|khu|\d))|(?<![\w])(?<!nhà )(?<!Nhà )(?:ở|Ở) tại\s+(?=(?:số\s+\d|thôn\s|xóm\s|tổ\s+\d|tổ dân phố|ấp\s|khu phố|ngõ\s|ngách\s|hẻm\s|đội\s+\d|bản\s)|\d+[A-Za-z]?[,/ ]))([^;\n()\[\]|]{4,140})')
NAM_SINH = re.compile(r'(\bSN\s*[:.]?\s*)((?:\d{1,2}[/.\-]\d{1,2}[/.\-])?(?:19[2-9]\d|200\d|201[0-5]))\b')
TAI_KHOAN = re.compile(r'(?i)((?:số\s+tài\s+khoản|so\s+tai\s+khoan|STK|tài\s+khoản(?:\s+(?:số|thụ\s+hưởng|nhận))?|số\s+TK|TK\s+số|số\s+thẻ(?:\s+ATM)?)[^\d\n]{0,25})(\d[\d .\-]{6,22}\d)')
NGAN_HANG = re.compile(r'((?:Vietcombank|VCB|BIDV|Agribank|Vietinbank|VietinBank|MB\s?Bank|Techcombank|ACB|Sacombank|VPBank|TPBank|SHB|HDBank|OCB|SeABank|LienVietPostBank|LPBank|Kienlongbank|Ngân\s+hàng\s+[^\n,;:\d]{2,45})[\s:,–-]{1,4}(?:số\s*)?)(\d[\d .\-]{8,20}\d)(?!\d)')
HO_CHIEU = re.compile(r'(?i)((?:hộ\s+chiếu|passport)(?:\s+(?:số|no\.?|number))?\s*:?\s*)([A-Z]\d{7,8})\b')
BHXH = re.compile(r'(?i)((?:mã\s+số\s+BHXH|mã\s+BHXH|số\s+sổ\s+BHXH|sổ\s+BHXH(?:\s+số)?|số\s+sổ\s+bảo\s+hiểm\s+xã\s+hội|mã\s+số\s+bảo\s+hiểm\s+xã\s+hội|mã\s+số\s+BHYT|mã\s+thẻ\s+BHYT)[^\d\n]{0,12})(\d[\d .]{8,13}\d)')
BHYT = re.compile(r'(?<![A-Z0-9])[A-Z]{2}\d{13}(?![0-9])')
DT_O = re.compile(r'(?i)((?:ĐT|SĐT|điện\s+thoại|tel|di\s+động)\s*[:.]?\s*)([O0][\d.\s]{8,13}\d)')
TEN_GOI = re.compile(r'((?:tên\s+gọi\s+khác|bí\s+danh|tên\s+thường\s+gọi|thường\s+gọi\s+là)\s*[:]?\s*)([A-ZĐÀ-Ỹ][\w’\x27]*(?:\s+[A-ZĐÀ-Ỹ][\w’\x27]*){0,3})')
TEN_NHAY = re.compile(r'(?<![\w])((?:ông|bà|anh|chị|em|cháu|Ông|Bà)\s+)([A-ZĐ][a-zà-ỹ]?[\x27’][A-ZÀ-Ỹa-zà-ỹ][a-zà-ỹ]*(?:\s+[A-ZĐÀ-Ỹ][a-zà-ỹđ]+){0,3})')
NAM_SAU_TEN = re.compile(r'(\[HỌ TÊN\],\s*)((?:19[2-9]\d|200\d))(?=\s*[,;)])')
LO_DAT = re.compile(r'(?i)(?<![\w])((?:tái\s+định\s+cư\s+tại\s+)?lô\s+(?:đất\s+)?(?:số\s+)?)([A-Z]{0,3}\d{1,3}[A-Z]?[-–/.]\d{1,4})(?![\d/])')
BANG_TEN = re.compile(rf'(?m)^(\s*\|?\s*\d{{1,4}}\s*\|\s*(?:(?:Hộ|Ông|Bà|hộ|ông|bà)\s+)?)({LS.TEN})(\s*\|)')
BANG_SO = re.compile(r'(?m)(?<=\|)(\s*)(\d{9,16})(\s*)(?=\|)')
BIEN_SO = re.compile(r'(?<![\w/])\d{2}[A-Z]{1,2}\d?\s?[-–]\s?\d{3}\.?\d{2}(?!\d)|((?:biển kiểm soát|biển số|BKS)\s*:?\s*)(\d{2}[\dA-Z. \-–]{5,10}\d)')
SO_12 = re.compile(r'(?<![\d/.,:\-])0\d{11}(?![\d/])')
KHONG_PHAI_DINH_DANH = re.compile(r'(chứng nhận|đăng ký|mã số|giấy phép|đầu tư|hợp đồng|tài khoản|doanh nghiệp|thuế|mã hồ sơ thủ tục|mã thủ tục)[^\n]{0,60}$', re.I)
HO_GD = re.compile(rf'(?<![\w])((?:hộ|Hộ)(?:\s+gia\s+đình)?\s+)({LS.TEN})(?![a-zà-ỹđ])')
HO_HOA = '|'.join(h.upper() for h in LS.HO.split('|'))
TEN_HOA = re.compile(rf'(?<![\w])((?:ông|bà|Ông|Bà|ÔNG|BÀ|hộ|Hộ)\s+)((?:{HO_HOA})(?:[ \t]+[{LS.HOA}]{{2,7}}){{1,3}})(?![{LS.HOA}a-zà-ỹđ])')
MA_DN = re.compile(r'(doanh nghiệp|mã số thuế|MST|mã số|chứng nhận|đăng ký kinh doanh|công ty)[^\n]{0,40}$', re.I)
TEN_NGAY_SINH = re.compile(rf'({LS.TEN}[ \t|,;:\-–]{{1,6}})(\d{{1,2}}/\d{{1,2}}/(?:19[2-9]\d|200\d|201[0-5]))(?!\d)')
SAU_TEN_DA_CHE = re.compile(r'(\[HỌ TÊN\][ \t|,;:\-–]{1,6})(\d{1,2}/\d{1,2}/(?:19[2-9]\d|200\d|201[0-5]))(?!\d)')
COT_NGAY_SINH = re.compile(r'(?:[Nn]gày|[Nn]ăm|tháng, năm)\s+sinh')
NGAY_CU = re.compile(r'(?<![\d/])\d{1,2}\s?/\s?\d{1,2}\s?/\s?(?:19[3-9]\d|200[0-7])(?!\d)')

def che(t):
    n = collections.Counter()
    def dem(khoa, thay): n[khoa] += 1; return thay
    t = LS.DI_DONG.sub(lambda m: m.group(0) if MA_DN.search(t[max(0, m.start() - 60):m.start()]) else dem('so_dien_thoai', '[SĐT]'), t)
    t = DIA_CHI.sub(lambda m: dem('dia_chi', m.group(1) + '[ĐỊA CHỈ]'), t)
    t = NAM_SINH.sub(lambda m: dem('ngay_sinh', m.group(1) + '[NGÀY SINH]'), t)
    t = TEN_NGAY_SINH.sub(lambda m: dem('ngay_sinh_canh_ten', m.group(1) + '[NGÀY SINH]'), t)
    t = SAU_TEN_DA_CHE.sub(lambda m: dem('ngay_sinh_canh_ten', m.group(1) + '[NGÀY SINH]'), t)
    if n['ngay_sinh_canh_ten'] and COT_NGAY_SINH.search(t):   # bảng lý lịch: đã thấy tên kèm ngày sinh và có cột ngày/năm sinh, thì mọi ngày tháng trước 2008 trong văn bản là ngày của cá nhân
        t = NGAY_CU.sub(lambda m: dem('ngay_sinh_trong_bang', '[NGÀY SINH]'), t)
    t = TAI_KHOAN.sub(lambda m: dem('tai_khoan', m.group(1) + '[SỐ TÀI KHOẢN]'), t)
    t = NGAN_HANG.sub(lambda m: dem('tai_khoan', m.group(1) + '[SỐ TÀI KHOẢN]'), t)
    t = HO_CHIEU.sub(lambda m: dem('so_dinh_danh', m.group(1) + '[SỐ ĐỊNH DANH]'), t)
    t = BHXH.sub(lambda m: dem('so_dinh_danh', m.group(1) + '[SỐ ĐỊNH DANH]'), t)
    t = BHYT.sub(lambda m: dem('so_dinh_danh', '[SỐ ĐỊNH DANH]'), t)
    t = DT_O.sub(lambda m: dem('so_dien_thoai', m.group(1) + '[SĐT]'), t)
    t = TEN_GOI.sub(lambda m: dem('ho_ten', m.group(1) + '[HỌ TÊN]'), t)
    t = TEN_NHAY.sub(lambda m: dem('ho_ten', m.group(1) + '[HỌ TÊN]'), t)
    t = LO_DAT.sub(lambda m: dem('dia_chi', m.group(1) + '[ĐỊA CHỈ]'), t)
    t = BANG_TEN.sub(lambda m: m.group(0) if LS.la_dia_danh(m.group(2)) else dem('ho_ten', m.group(1) + '[HỌ TÊN]' + m.group(3)), t)
    t = BANG_SO.sub(lambda m: dem('so_trong_bang', m.group(1) + '[SỐ TÀI KHOẢN]' + m.group(3)) if '[HỌ TÊN]' in t[max(0, m.start() - 120):m.start()].split('\n')[-1] else m.group(0), t)
    t = NAM_SAU_TEN.sub(lambda m: dem('ngay_sinh', m.group(1) + '[NGÀY SINH]'), t)
    t = BIEN_SO.sub(lambda m: dem('bien_so', (m.group(1) or '') + '[BIỂN SỐ]'), t)
    def s12(m):
        s = m.group(0)
        if not (1 <= int(s[:3]) <= 96) or KHONG_PHAI_DINH_DANH.search(t[max(0, m.start() - 80):m.start()]): return s
        return dem('so_dinh_danh', '[SỐ ĐỊNH DANH]')
    t = SO_12.sub(s12, t)
    def ho(m):
        ten = re.sub(r'\s+', ' ', m.group(2))
        return m.group(0) if LS.la_dia_danh(ten) else dem('ho_ten', m.group(1) + '[HỌ TÊN]')
    t = HO_GD.sub(ho, t)
    t = TEN_HOA.sub(lambda m: m.group(0) if LS.la_dia_danh(m.group(2).title()) else dem('ho_ten_viet_hoa', m.group(1) + '[HỌ TÊN]'), t)
    return t, n
