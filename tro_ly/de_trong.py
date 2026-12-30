"""Luật cứng "không được giao thì để trống" cho đường soạn văn bản của trợ lý (QĐ-76, tiếp QĐ-60). Mô hình 30B hay tự suy ra tên cơ quan địa phương,
số hiệu văn bản, tên bài báo; đổi dữ liệu năm lần không hết. Sau khi soạn xong, chỗ nào đầu vào không có thì thay bằng chỗ trống giữ khung và ghi lại máy đã bỏ gì.
de_trong(bài, đầu vào đầy đủ của mô hình, ngày) → (bài mới, [{'loai', 'da_bo'}]). Chỉ bỏ, không bao giờ thêm chữ mới."""
import os, re, sys
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for p in (f'{G}/scripts', f'{G}/ban_soan_thao'):
    if p not in sys.path: sys.path.append(p)
import loi, so_ngoai_de as SN
_M = None
def _m():
    global _M
    if _M is None: import m23_du_lieu as M; _M = M
    return _M
gon = lambda t: re.sub(r'\s+', ' ', t)
KHUNG = re.compile(r'^((?:Ủy ban nhân dân|UBND|Hội đồng nhân dân|HĐND|Công an|Bộ Chỉ huy Quân sự|Bộ Chỉ huy Bộ đội Biên phòng)\s+(?:tỉnh|thành phố|huyện|quận|thị xã|xã|phường)|Sở|Bộ|Tổng cục|Cục|Vụ|Viện|Kho bạc Nhà nước|Ngân hàng|Thanh tra|Bệnh viện|Trung tâm|Tổng công ty|Tập đoàn|Công ty)\s')
BAO_VE = re.compile(r'Hoàng\s+Sa|Trường\s+Sa|Biển\s+Đông|Phú\s+Quốc|Côn\s+Đảo|Thổ\s+Chu|Việt\s+Nam')   # tên biển đảo, tên nước: không bao giờ được bỏ, dù bộ bắt nhầm là họ tên người
NGAY_LE = {(2, 9), (30, 4), (1, 5), (19, 8), (3, 2), (19, 5), (7, 5), (27, 7), (22, 12)}                             # ngày lễ, ngày kỷ niệm của đất nước không phải dữ kiện máy bịa
RE_TIN = re.compile(r'(?:bài(?: viết| báo)?|loạt bài|phóng sự|đăng(?: tải)?|đưa tin|tin bài|phản ánh|nhan đề|tiêu đề)\s*(?:[^“"\n]{0,40})$')
_DUOI = re.compile(r'\s+(?:và\s+(?:Dự|Ủy|Chủ|Lãnh|Cơ|Văn|Ban)|làm|cần|sớm|quy|phê|cấp|ký)(?!\w).*$')
DIA = re.compile(r'(?<!\w)(?:tỉnh|thành phố|TP\.?|huyện|quận|thị xã|xã|phường|đặc khu)\s')
def duoc_giao(u):
    """Bỏ danh sách bộ máy phần mềm tự chèn (34 tỉnh, các bộ): danh sách đó để viết ĐÚNG tên, không phải là địa phương được giao. Để nguyên thì mọi tên tỉnh đều bị coi là "có trong đầu vào"."""
    return re.sub(r'\nBộ máy tại ngày ban hành:\n(?:- .*(?:\n|$))+', '\n', u)
CHUNG = re.compile(r'(?:Trung tâm (?:Phục vụ|Y tế|Logistics)|Bệnh viện Đa khoa)$')   # tên một loại cơ sở, chưa phải tên riêng: để cờ cho người soạn xem
RE_DIEN_TICH = re.compile(r'(?<![\w/.,-])(\d[\d.,]*)\s*(m2|m²|mét\s+vuông|hecta|héc\s*ta|km2|km²)(?!\w)')
RE_THOI_HAN = re.compile(r'thời\s+hạn\s+(?:sử\s+dụng|thuê|giao|cho\s+thuê)[^.;]{0,200}', re.I)
RE_SO_NAM = re.compile(r'(?<![\w/.,-])(\d+)(\s*(?:\([^)\n]{2,20}\)\s*)?(năm|tháng)(?!\s*(?:\d|…))(?!\w))')
RE_SO_LUAT = re.compile(r'\d+\s?/\s?[\dA-ZĐ][^\s,;]*|(?:Điều|Khoản|khoản|điểm|Mục|mục|ngày|tháng|năm)\s+\d+')
RE_GO_MAY = re.compile(r'^[ \t]*[A-Za-zÀ-ỹ]{2,14}\s?/\s?\d{1,2}\s?/\s?(?:20)?\d{2}[ \t]*$', re.M)
RE_LUU = re.compile(r'^([ \t]*[-–•]?[ \t]*Lưu\s*:\s*VT(?:\s*[,;]\s*(?:Vụ\s+|Phòng\s+)?[A-ZĐ][A-ZĐa-z&.\-]{0,13}(?![\wÀ-ỹ]))*(?:\s*\(\s*\d{1,2}\s*b?\s*\))?)((?:(?!\s{3}|\[)[^\n])*)', re.M)   # "Lưu: VT, KGVX (2).vt. 4": phần sau nơi soạn, số bản là ký hiệu người gõ máy và rác quét ảnh
def _thay(t, x, moi):
    return re.sub(r'(?<![\wÀ-ỹ])' + r'\s+'.join(map(re.escape, x.split())) + r'(?![\wà-ỹ])', lambda m: moi, t)
def de_trong(bai, dau_vao, ngay=''):
    M = _m(); D, M16 = M.D, M.M16; k = len((loi.tach_phan_dau(bai) or {}).get('dau_tho', '')); dau, t = bai[:k], bai[k:]; bo = []; dv = gon(dau_vao); uc = M16.chuan(dv); dg = gon(duoc_giao(dau_vao)); ug = M16.chuan(dg)
    nguoi_giao = {loi._iso_ngay(m) for m in loi.RE_NGAY_ND.finditer(gon(re.sub(r'\n- [^\n]*?số \d+[^\n]*? ngày \d[^\n]*', '', duoc_giao(dau_vao))))}   # ngày do người soạn đưa, không kể ngày của các luật tra cứu
    ghi = lambda loai, x: bo.append({'loai': loai, 'da_bo': gon(x).strip()})
    # 1. số hiệu, mã số, điện thoại, thư điện tử; ngày đi liền số hiệu la_ten lo ở bước 4
    for loai, x, a, b in reversed(SN.ngoai(dau_vao, t)):
        moi = re.sub(r'\d+(?=\s?/\s?\d{4}\s?/)|\d{4}(?=\s?/\s?[' + SN.H + r'])|^\d+', '…', x) if loai == 'so_hieu' else '…'
        sau = t[b:]; m = loi.RE_NGAY_ND.search(sau[:60]) if loai == 'so_hieu' else None
        if m and re.fullmatch(r'[\s,]*(?:ngày\s*)?', sau[:m.start()]) and loi._iso_ngay(m) not in nguoi_giao: ghi('ngay', m.group(0)); sau = sau[:m.start()] + re.sub(r'\d+', '…', m.group(0)) + sau[m.end():]   # số hiệu bịa thì ngày đi kèm cũng bịa
        t = t[:a] + moi + sau; ghi(loai, x)
    # 2. tên bài báo tự đặt
    for a, b in reversed(SN.bai_bao(SN.chu(dau_vao), t)):
        if not RE_TIN.search(t[max(0, a - 70):a - 1]) or re.search(r'[…\n]', t[a:b]) or BAO_VE.search(t[a:b]) and not re.search(r'\w', BAO_VE.sub('', t[a:b])): continue
        ghi('ten_bai_bao', t[a:b]); t = t[:a] + '…' + t[b:]
    # 3. tên cơ quan: chỉ bỏ khi chính tên đó (không phải đuôi bị bắt lố) không có trong đầu vào
    for x in sorted(set(loi.don_vi_tu_them(t, dv)) | {x for x in loi.don_vi_tu_them(t, dg) if DIA.search(gon(x))}, key=len, reverse=True):
        m = D.RE_CQ.match(gon(x)); co = ug if DIA.search(gon(x)) else uc
        if m:
            if M16.chuan(M16.loi_ten(m.group(0))) in co or M16.chuan(m.group(0)) in co: continue
            x = m.group(0)
        else:
            x = _DUOI.sub('', x); w = gon(x).split()
            if CHUNG.match(gon(x)) or any(M16.chuan(' '.join(w[:i])) in co for i in ([len(w)] if DIA.search(gon(x)) else range(len(w), 3, -1))): continue   # tên được giao, chỉ phần đuôi bị bắt lố
        if re.search(r'Hoàng\s+Sa|Trường\s+Sa', x): continue
        q = KHUNG.match(gon(x)); moi = _thay(t, x, (q.group(1) + ' …') if q else '…')
        if moi != t: t = moi; ghi('co_quan', x)
    for x in M16.TINH:   # tỉnh đi cùng cơ quan vừa để trống: "trên địa bàn tỉnh Đồng Nai"
        if M16.chuan(x) in ug or not any(x in b['da_bo'] for b in bo if b['loai'] == 'co_quan'): continue
        moi = re.sub(r'(?<!\w)(tỉnh|thành phố|Thành phố|TP\.?)(\s+)' + r'\s+'.join(map(re.escape, x.split())) + r'(?!\w)', r'\1\2…', t)
        if moi != t: t = moi; ghi('dia_phuong', x)
    # 4. ngày, số liệu, họ tên: đúng các chỗ bộ kiểm nội dung bắt
    la_ten = set(loi.ten_nguoi_tu_them(t, dv))   # chỉ bỏ khi đứng ngay sau chức danh; tên đứng một mình có thể là địa danh ("Hoàng Sa", "Vũ Thư"): để cờ cho người soạn xem
    def ht(m):
        if gon(m.group(2)) not in la_ten or BAO_VE.search(m.group(2)): return m.group(0)
        ghi('ho_ten', m.group(2)); return m.group(1) + '[Họ và tên]'
    t = D.RE_TEN.sub(ht, t)
    co_ngay = {loi._iso_ngay(m) for m in loi.RE_NGAY_ND.finditer(dv)} | {ngay}
    def ng(m):
        i = loi._iso_ngay(m)
        if i in co_ngay or i and tuple(int(y) for y in (i[8:], i[5:7])) in NGAY_LE or loi.KT.RE_KH.search(t[max(0, m.start() - 70):m.start()]): return m.group(0)
        ghi('ngay', m.group(0)); return re.sub(r'\d+', '…', m.group(0))
    t = loi.RE_NGAY_ND.sub(ng, t)
    def sl(m):
        if m.group(1) in dv and re.search(r'(?<![\d/.,])' + re.escape(m.group(1).rstrip('.,')) + r'(?![\d/]|[.,]\d)', RE_SO_LUAT.sub(' ', dg)): return m.group(0)   # số trong ký hiệu, ngày, điều khoản không phải là số liệu được giao
        if re.fullmatch(r'(?:19|20)\d\d[,.]?', m.group(1)) and re.search(r'(?<![\wÀ-ỹ])năm\s+$', t[max(0, m.start() - 8):m.start()]): return m.group(0)      # "Từ đầu năm 2022, ca mắc …": là năm, không phải số ca
        ghi('so_lieu', m.group(0)); return '…' + m.group(0)[len(m.group(1)):]
    t = loi.RE_SO_LIEU.sub(sl, t)
    # 5. QĐ-80: diện tích và thời hạn đất (bộ bắt đóng băng của loi.py chưa có m2, năm); dòng ký hiệu người gõ máy chép từ văn bản cũ
    dat = {(m.group(1).rstrip('.,'), m.group(2)[0]) for m in RE_DIEN_TICH.finditer(dg)}; nam = {(int(m.group(1)), m.group(3)) for m in RE_SO_NAM.finditer(dg)}   # so cả số lẫn đơn vị: "30" trong "Nghị định 30/2020" không phải là 30 m2 được giao
    def dt(m):
        if (m.group(1).rstrip('.,'), m.group(2)[0]) in dat or re.search(r'\d[.,]\d', m.group(1)) and re.search(r'(?<![\d.,])' + re.escape(m.group(1).rstrip('.,')) + r'(?!\d)', dg): return m.group(0)      # "giao thông 534,76": đề cho số lẻ mà không ghi đơn vị
        ghi('so_lieu', m.group(0)); return '…' + m.group(0)[len(m.group(1)):]
    def so_nam(m):
        if (int(m.group(1)), m.group(3)) in nam: return m.group(0)
        ghi('so_lieu', m.group(0)); return '…' + m.group(2)
    th = lambda m: RE_SO_NAM.sub(so_nam, m.group(0))
    def go(m):
        if gon(m.group(0)).strip() in dv: return m.group(0)
        ghi('nguoi_go_may', m.group(0)); return ''
    def luu(m):
        d = m.group(2).strip()
        if not re.search(r'\w|@|[#+£§]', d) or d in dv: return m.group(0)
        ghi('nguoi_go_may', d); return m.group(1).rstrip(' .;,') + '.'
    t = RE_THOI_HAN.sub(th, RE_DIEN_TICH.sub(dt, t)); i = t.rfind('Nơi nhận'); t = t if i < 0 else t[:i] + RE_LUU.sub(luu, RE_GO_MAY.sub(go, t[i:]))
    t = dau + t; dem = lambda z: sorted(gon(m.group(0)) for m in re.finditer(r'Hoàng\s+Sa|Trường\s+Sa|Biển\s+Đông', z))
    if dem(t) != dem(bai): raise AssertionError('luật để trống vừa động tới tên biển đảo')   # chốt cuối: hỏng thì trả bản gốc, xem goi()
    return t, bo[::-1]
def goi(bai, dau_vao, ngay=''):
    """Bản dùng trong máy chủ: có trục trặc gì thì giữ nguyên bài và nói rõ là chưa chạy được."""
    try: return (*de_trong(bai, dau_vao, ngay), '')
    except Exception as e: return bai, [], f'{type(e).__name__}: {e}'
