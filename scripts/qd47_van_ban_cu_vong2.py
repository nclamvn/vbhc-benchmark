"""Bắt đầu từ văn bản cũ (QĐ-20, tuyến sản phẩm). Không dùng mô hình.
Đo ngày 08/12/2026 (scripts/do_cong_rong.py): lấy văn bản cũ cùng loại, cùng cơ quan ra sửa tốn 0,596 công ròng, bản nháp mô hình 0,817.
Người dùng dán văn bản cũ, nhập số, ngày, trích yếu mới. Máy:
  1. thay tất định dòng số, ngày tháng và trích yếu ở phần đầu (giữ nguyên địa danh, tên cơ quan, mọi chữ khác);
  2. gắn cờ những chỗ thường bị bỏ quên khi sửa văn bản cũ: ngày tháng và năm cũ còn trong thân bài, số ký hiệu của chính văn bản cũ,
     căn cứ đã hết hiệu lực tại ngày mới (theo vbpl.vn), tên cơ quan, địa danh không còn đúng tại ngày mới (sổ bộ máy), cộng các luật thể thức.
Mọi cờ là chỗ cần người đọc lại, không phải lỗi chắc chắn.
  chuyen(loi_obj, van_ban_cu, loai, so_ky_hieu, ngay, trich_yeu) → kết quả cùng dạng với bản nháp mô hình (để trang dùng chung khung kiểm)"""
import datetime, re, time, unicodedata
import loi as L
KT = L.KT; tra_cuu = L.tra_cuu

RE_NGAY_CHU = re.compile(r'ngày\s*(\d{1,2})\s*tháng\s*(\d{1,2})\s*năm\s*(\d{4})', re.I)   # \s*: bản quét hay dính chữ ("ngày28tháng")
RE_NGAY_SO = re.compile(r'(?<![\d/])(\d{1,2})[/.-](\d{1,2})[/.-](\d{4})(?![\d/])')
RE_SO_DONG = re.compile(r'((?:^|(?<=\s))S[ốôóoồổOÔỐÓ]\s*[:;.]?\s*)([^\s,;/]{1,8}\s*/\s*[A-ZĐ][^\s,;]*|…[^\s,;]*|\.{2,}[^\s,;]*)', re.M)   # chịu lỗi OCR: Só, Sô, "§317/", "33{ /"
RE_NGAY_DAU = re.compile(r'ngày[^\n]{0,24}?n[ăa]m\s*\d[\dÏIlO]{3}', re.I)   # ngày tháng ở phần đầu, chịu được chỗ trống và lỗi OCR
TEN_LOAI = ('QUYẾT ĐỊNH', 'THÔNG BÁO', 'CÔNG ĐIỆN', 'CHỈ THỊ', 'KẾ HOẠCH', 'BÁO CÁO', 'TỜ TRÌNH')
_CHI_MUC_MO = None
def bo_dau(x): return ''.join(c for c in unicodedata.normalize('NFD', x) if not unicodedata.combining(c)).replace('Đ', 'D').replace('đ', 'd')
TEN_LOAI_KD = {bo_dau(x) for x in TEN_LOAI}   # chịu lỗi dấu ('THÔNG BẢO')
RE_VV = re.compile(r'^[\s_\-–.\'"`]*V\s*[/W]\s*[a-zA-Z]?(?=[\s.]|$)')   # "V/v", "V/V", "V/ ", "_ V/", OCR: "V/y", "V/w", "VW"
RE_THAN = re.compile(r'^\s*(Kính\s+gửi|Căn\s+cứ|Thực\s+hiện|Xét|Ngày\s+\d)')
RE_QH_DONG = re.compile(r'C[ỘỌOÔ]NG\s*H[ÒOÓ][AÀ]', re.I)
RE_SO_KH = re.compile(r'(?<![\w/])([^\s/]{0,8}\d[^\s/]{0,4}\s*/\s*[A-ZĐ][A-ZĐa-z]{0,6}-[A-ZĐ][\wĐ-]*)')   # "7383/QĐ-TTg" khi mất chữ "Số"

def don_rac(t):
    """Bỏ dòng rác của bản quét ở vùng phần đầu (trước 'Kính gửi'/'Căn cứ', tối đa 30 dòng): dấu 'công văn đến', dòng toàn chấm,
    dòng lạ đứng trên dòng quốc hiệu mà không có tên cơ quan in hoa. Trả (văn bản, số dòng đã bỏ). Không đụng vào thân bài."""
    D = t.split('\n'); het = next((i for i, d in enumerate(D[:30]) if RE_THAN.match(d)), min(30, len(D)))
    qh = next((i for i, d in enumerate(D[:het]) if RE_QH_DONG.search(d)), None); bo = set()
    for i, d in enumerate(D[:het]):
        g = d.strip()
        if not g: continue
        chu = len(re.findall(r'[A-Za-zÀ-ỹĐđ]', g)); cham = g.count('.') + 3 * g.count('…')
        if re.search(r'TH[ÔÒO0]NG\s*TI|ĐI[ỆEỆ]N\s*T[ỬỦU]\s*CH', g, re.I) and len(g) < 70 and not RE_QH_DONG.search(g): bo.add(i)
        elif cham >= 6 and chu < 12: bo.add(i)
        elif qh is not None and i < qh and (not re.search(r'[A-ZĐÀ-Ỹ]{2,}\s+[A-ZĐÀ-Ỹ]{2,}', g) or re.search(r'C[ơo]\s*qu[aả]n\s*:', g)): bo.add(i)   # dấu chữ ký số "Cơ quan: ..."
    return '\n'.join(d for i, d in enumerate(D) if i not in bo), len(bo)

def _noi_tiep(D, j):
    """Trích yếu bị ngắt qua dòng trống: dòng kế tiếp viết thường ở đầu thì vẫn là trích yếu."""
    k = j
    while k < len(D) and not D[k].strip(): k += 1
    if k >= len(D) or k - j > 2: return None
    g = D[k].strip()   # chữ đầu viết thường (str.islower: dải à-ỹ của regex lẫn cả chữ hoa có dấu như "Ủ"), ngắn, không có dấu chấm phẩy của danh sách
    return k if g and g[0].islower() and len(g) <= 70 and ';' not in g and not RE_THAN.match(D[k]) else None

# ---------- QĐ-47/48 · bản đã đo rồi gỡ: cờ dữ kiện việc cũ trong thân bài. Không dùng trong sản phẩm.
LOAI_CU_THEM = ('Kế hoạch', 'Báo cáo')
RE_SO_LIEU = re.compile(r'(?<![\w/.,])(\d[\d.,]*\s*(?:tỷ\s+đồng|triệu\s+đồng|nghìn\s+đồng|đồng|USD|%|ha|m2|m²|km|tấn|người|hộ|lượt|MW|kWh|m3|m³|căn\s+hộ))(?![\wÀ-ỹ])')
HO = ('Nguyễn Trần Lê Phạm Hoàng Huỳnh Phan Vũ Võ Đặng Bùi Đỗ Hồ Ngô Dương Lý Đào Đoàn Vương Trịnh Trương Lâm Mai Đinh Hà Lương Lưu Tô Tạ Cao Châu Thái '
      'Quách Kiều Tăng Lại Hầu Đàm Nghiêm Triệu Mạc Âu Thân La Khúc Chu Phùng Đồng Giang Kim Lò Hứa Nông Tống Từ Diệp Phí Lục Ninh Bạch Lã Văn Đường Doãn Ông Tôn Hàn Nhữ Vi Y').split()
_TEN = r'((?:' + '|'.join(HO) + r')(?:\s+[A-ZĐÀ-Ỹ][a-zà-ỹđ]+){1,3})'
RE_NGUOI = re.compile(r'(?<![\wÀ-ỹ])(?:[ôÔ]ng|[bB]à|[đĐ]ồng\s+chí|[đĐ]/c|Thủ\s+tướng|Phó\s+Thủ\s+tướng|Bộ\s+trưởng|Thứ\s+trưởng|Chủ\s+tịch|Phó\s+Chủ\s+tịch|Giám\s+đốc|Phó\s+Giám\s+đốc)'
                      r'(?:\s+Chính\s+phủ)?\s+' + _TEN + r'(?![\wÀ-ỹ])')
def _ten_that(x):
    W = []
    for w in x.split():
        if not (w[0].isupper() and (len(w) == 1 or w[1:].islower())): break
        W.append(w)
    return ' '.join(W) if len(W) >= 2 else ''
def _dang_giu_chuc(ngay):
    try:
        import sot_bo_may as S
        return {x for x in [S.thu_tuong(ngay)] + S.pho_thu_tuong(ngay) if x}
    except Exception: return set()
def du_kien_than(bai, trich_yeu, ngay=None):
    pd = L.tach_phan_dau(bai); t = bai[len(pd['dau_tho']) + len(pd['noi']):] if pd else bai
    k = re.search(r'^\s*N[ơo]i\s+nh[ậa]n', t, re.M); t = t[:k.start()] if k else t
    ty = re.sub(r'\s+', ' ', trich_yeu).lower(); out = []; giu = _dang_giu_chuc(ngay) if ngay else set()
    for nhom, R in (('so_lieu_cu', RE_SO_LIEU), ('nguoi_cu', RE_NGUOI)):
        for m in R.finditer(t):
            x = re.sub(r'\s+', ' ', m.group(1)).strip().rstrip('.,')
            if nhom == 'nguoi_cu':
                x = _ten_that(x)
                if not x or x in giu: continue
            if x.lower() not in ty and (nhom, x) not in out: out.append((nhom, x))
    return out

def ngay_nd30(iso):
    y, m, d = iso.split('-'); return f'ngày {d} tháng {m if int(m) < 3 else int(m)} năm {y}'   # NĐ 30: ngày dưới 10 và tháng 1, 2 có số 0 ở trước

def _iso(d, m, y):
    try: return datetime.date(int(y), int(m), int(d)).isoformat()
    except ValueError: return None

def _thay_trich_yeu(than, loai, trich_yeu):
    """Thay trích yếu ở đầu thân bài. Công văn: dòng V/v (có thể nhiều dòng) tới trước 'Kính gửi'. Loại khác: các dòng ngay sau tên loại."""
    D = than.split('\n')
    if loai == 'Công văn':
        k = next((i for i, d in enumerate(D[:25]) if RE_VV.match(d)), None)
        if k is None: return than, False
        j = k + 1
        truoc, giu = [], []   # "Kính gửi:" dính cuối dòng V/v (bản quét hai cột): giữ lại phần từ "Kính gửi" trở đi
        md = re.search(r'\s((?:[A-ZĐ][^\s,]*\s*){1,4},\s*ngày\b.*)$', D[k])   # địa danh, ngày tháng dính cuối dòng V/v: giữ, đưa lên trước
        if md: truoc = [md.group(1).strip()]
        mk = re.search(r'Kính\s+gửi', D[k])
        while not mk and j < len(D) and j - k < 7 and not re.match(r'^\s*Kính\s+gửi', D[j]) and len(D[j].strip()) <= 70:   # dòng dài là thân bài, không phải cột trích yếu
            if not D[j].strip():
                nt = _noi_tiep(D, j)
                if nt is None: break
                j = nt
            mk = re.search(r'Kính\s+gửi', D[j]); j += 1
        if mk: giu = [mk.string[mk.start():]]
        lead = re.match(r'^\s*', D[k]).group(0); return '\n'.join(D[:k] + truoc + [lead + 'V/v ' + re.sub(r'^\s*V/v\s*', '', trich_yeu)] + giu + D[j:]), True
    k = next((i for i, d in enumerate(D[:25]) if bo_dau(re.sub(r'\s+', ' ', d).strip().rstrip(':')) in TEN_LOAI_KD), None)
    if k is None: return than, False
    j = k + 1
    while j < len(D) and not D[j].strip(): j += 1
    a = j
    while j < len(D) and j - a < 8 and len(D[j].strip()) <= 85 and not re.match(r'^\s*(Căn\s+cứ|Kính\s+gửi|Xét|Theo|Thực\s+hiện|Ngày\s+\d)', D[j]) and not (D[j].strip().isupper() and len(D[j].strip()) > 25):
        if not D[j].strip():
            nt = _noi_tiep(D, j)
            if nt is None: break
            j = nt
        j += 1
    if j == a: return than, False
    lead = re.match(r'^\s*', D[a]).group(0); return '\n'.join(D[:a] + [lead + trich_yeu] + D[j:]), True

def chuyen(loi_obj, van_ban_cu, loai, so_ky_hieu, ngay, trich_yeu):
    global _CHI_MUC_MO
    t0 = time.time()
    if not (van_ban_cu or '').strip(): raise L.TuChoi('Chưa dán văn bản cũ.')
    if len(van_ban_cu) > 200_000: raise L.TuChoi('Văn bản quá dài (trên 200.000 ký tự).')
    truong, cb = L.kiem_dau_vao(loai, 'cơ quan', so_ky_hieu, ngay, trich_yeu, loai_them=LOAI_CU_THEM)
    _, _, so_ky_hieu, ngay, trich_yeu = truong
    t, n_rac = don_rac(van_ban_cu.replace('\r\n', '\n'))
    pd = L.tach_phan_dau(t); co, sua = [], []
    if n_rac: co.append({'nhom': 'phan_dau', 'ma': 'don_rac', 'doi_tuong': f'{n_rac} dòng', 'giai_thich': f'đã bỏ {n_rac} dòng rác của bản quét ở phần đầu (dấu công văn đến, dòng toàn chấm, ký tự lạ); so với bản gốc nếu nghi mất chữ'})
    if pd: dau, than = pd['dau_tho'] + pd['noi'], t[len(pd['dau_tho']) + len(pd['noi']):]
    else:   # phần đầu không theo mẫu: lấy tới dòng cuối cùng (trong 15 dòng đầu) có số ký hiệu hoặc ngày tháng
        D = t.split('\n'); ix = [i for i, d in enumerate(D[:15]) if RE_SO_DONG.search(d) or RE_NGAY_DAU.search(d)]
        k = max(i for i in ix if i <= ix[0] + 3) if ix else None   # số và ngày thường cách nhau không quá 3 dòng; xa hơn là ngày trong thân bài
        n = sum(len(d) + 1 for d in D[:k + 1]) if k is not None else 0; dau, than = t[:n], t[n:]
        co.append({'nhom': 'phan_dau', 'ma': 'khong_nhan_ra_phan_dau', 'doi_tuong': 'Phần đầu', 'giai_thich': 'không nhận ra phần đầu theo mẫu Nghị định 30, kiểm tay dòng số và ngày tháng'})
    so_cu = RE_SO_DONG.search(dau)
    if so_cu: dau = dau[:so_cu.start(2)] + so_ky_hieu + dau[so_cu.end(2):]; sua.append('số, ký hiệu')
    else:   # mất chữ "Số": tìm số ký hiệu dạng 7383/QĐ-TTg trên dòng có ngày tháng của phần đầu
        dn = RE_NGAY_DAU.search(dau); dong = dau[:dn.start()].rsplit('\n', 1)[-1] if dn else ''
        mk = RE_SO_KH.search(dong)
        if mk:
            p = dn.start() - len(dong) + mk.start(1); dau = dau[:p] + 'Số: ' + so_ky_hieu + dau[p + len(mk.group(1)):]; sua.append('số, ký hiệu')
            co.append({'nhom': 'phan_dau', 'ma': 'so_khong_chu_so', 'doi_tuong': mk.group(1), 'giai_thich': 'dòng số của bản quét mất chữ "Số", máy đã thay theo dạng số/ký hiệu: kiểm lại'})
    m = RE_NGAY_CHU.search(dau) or RE_NGAY_DAU.search(dau)
    iso_cu = _iso(*m.groups()) if m and m.re is RE_NGAY_CHU else None   # ngày của văn bản cũ: mốc để biết ngày nào trong thân bài là của việc cũ
    if m: dau = dau[:m.start()] + ngay_nd30(ngay) + dau[m.end():]; sua.append('ngày tháng')
    toan, ok = _thay_trich_yeu(dau + than, loai, trich_yeu)   # tìm trên cả phần đầu: bản quét hai cột hay để dòng V/v lẫn vào khối số, ngày
    if ok:
        sua.append('trích yếu')
        if toan[:len(dau)] == dau: than = toan[len(dau):]
        else: dau, than = '', toan
    else: co.append({'nhom': 'phan_dau', 'ma': 'khong_thay_duoc_trich_yeu', 'doi_tuong': 'Trích yếu', 'giai_thich': 'không tìm thấy chỗ trích yếu để thay, sửa tay'})
    bai = dau + than
    # cờ 1: ngày tháng của việc cũ còn trong thân bài. Chỉ lấy ngày gần ngày văn bản cũ (±400 ngày), bỏ ngày đứng sau tên luật hoặc số hiệu văn bản quy phạm
    # (ngày ban hành căn cứ, không phải của việc), bỏ ngày đã có trong trích yếu mới. Ngày méo chữ do bản quét thì cờ riêng.
    ty_ngay = {_iso(*x.groups()) for x in list(RE_NGAY_CHU.finditer(trich_yeu)) + list(RE_NGAY_SO.finditer(trich_yeu))}
    def la_viec_cu(iso):
        if not iso or iso >= ngay or iso in ty_ngay: return False
        if iso_cu: return abs((datetime.date.fromisoformat(iso) - datetime.date.fromisoformat(iso_cu)).days) <= 400
        return iso[:4] >= str(int(ngay[:4]) - 2)
    NC, MEO = [], []
    for mm in sorted(list(RE_NGAY_CHU.finditer(than)) + list(RE_NGAY_SO.finditer(than)), key=lambda x: x.start()):
        truoc = than[max(0, mm.start() - 90):mm.start()]
        if re.search(r'(?:Luật|Bộ luật|Pháp lệnh|Hiến pháp)\b[^;\n]*$', truoc) or re.search(r'\d+/\d{4}/(?:NĐ-CP|QH\d+|TT-\S+|NQ-CP|QĐ-TTg|TTLT-\S+)\s*$', truoc.rstrip(' ,')): continue
        if la_viec_cu(_iso(*mm.groups())) and mm.group(0) not in NC: NC.append(mm.group(0))
    for mm in re.finditer(r'ngày\s*\S{1,3}\s*tháng\s*\S{1,3}\s*năm\s*\S{4}', than):
        if not RE_NGAY_CHU.fullmatch(mm.group(0)) and re.search(r'[^\d\s]', re.sub(r'ngày|tháng|năm', '', mm.group(0))) and mm.group(0) not in MEO: MEO.append(mm.group(0))
    for j, x in enumerate(NC[:3]):   # tối đa ba cờ, cờ cuối nói còn bao nhiêu chỗ: quá nhiều cờ thì người soát bỏ qua cả
        con = len(NC) - 3
        co.append({'nhom': 'ngay_cu', 'ma': 'ngay_cu', 'doi_tuong': x, 'giai_thich': 'ngày tháng của việc cũ còn trong thân bài: hạn, mốc thời gian hoặc kỳ báo cáo có thể phải đổi' + (f' (còn {con} ngày tháng cũ khác)' if j == 2 and con > 0 else '')})
    if MEO: co.append({'nhom': 'ngay_cu', 'ma': 'ngay_meo', 'doi_tuong': MEO[0], 'giai_thich': 'ngày tháng bị méo chữ do bản quét, máy không đọc được: kiểm tay' + (f' (còn {len(MEO) - 1} chỗ khác)' if len(MEO) > 1 else '')})
    # cờ 1b: tên doanh nghiệp, dự án, diện tích, phiên họp của việc cũ (không có trong trích yếu mới)
    tyn = re.sub(r'\s+', ' ', trich_yeu).lower(); VC = []
    for mau in (r'(?<!\w)((?:Tổng công ty|Công ty(?:\s+(?i:cổ\s+phần|trách nhiệm hữu hạn)|\s+TNHH)?|Tập đoàn|Hợp tác xã)\s+(?:[A-ZĐÀ-Ỹ0-9][\wÀ-ỹ&.\-]*[ \t]*){1,6})',
                r'(?<!\w)(Dự án\s+[^,.;:\n()“”"]{5,70}?)(?=\s+(?:diện tích|tại|với|có|của|do|theo|đã|được|trên)\b|[,.;:\n(]|$)', r'(?<![\w.,])(\d[\d.,]*\s*(?:ha|m2|m²|km2|km²))(?![\w])', r'(?<!\w)((?:phiên họp|cuộc họp|lần)\s+thứ\s+[\wÀ-ỹ]+)'):
        for mm in re.finditer(mau, than):
            x = re.sub(r'\s+', ' ', mm.group(1)).strip()
            if x.lower() not in tyn and x not in VC: VC.append(x)
    for j, x in enumerate(VC[:3]):
        con = len(VC) - 3
        co.append({'nhom': 'viec_cu', 'ma': 'viec_cu', 'doi_tuong': x, 'giai_thich': 'tên doanh nghiệp, dự án, diện tích hoặc phiên họp của việc cũ: xem có phải đổi không' + (f' (còn {con} chỗ khác)' if j == 2 and con > 0 else '')})
    DK = du_kien_than(dau + than, trich_yeu, ngay)
    for nhom, giai in (('so_lieu_cu', 'số liệu của việc cũ (kinh phí, số người, tỷ lệ...): xem có phải đổi không'), ('nguoi_cu', 'tên người của việc cũ (chủ trì, phụ trách): xem có phải đổi không')):
        X = [x for g, x in DK if g == nhom and x not in VC]
        for j, x in enumerate(X[:3]):
            con = len(X) - 3
            co.append({'nhom': 'viec_cu', 'ma': nhom, 'doi_tuong': x, 'giai_thich': giai + (f' (còn {con} chỗ khác: {"; ".join(X[3:13])}{"..." if con > 10 else ""})' if j == 2 and con > 0 else '')})
    # cờ 2: số ký hiệu của chính văn bản cũ
    if so_cu:
        kh_cu = re.sub(r'\s+', '', so_cu.group(2))
        if kh_cu and kh_cu in re.sub(r'\s+', '', than): co.append({'nhom': 'so_cu', 'ma': 'so_cu', 'doi_tuong': kh_cu, 'giai_thich': 'số ký hiệu của văn bản cũ còn trong thân bài'})
    # cờ 3: căn cứ hết hiệu lực tại ngày mới (chỉ mục mở rộng, nguồn vbpl.vn)
    if _CHI_MUC_MO is None:
        try: _CHI_MUC_MO = tra_cuu.nap_mo_rong()
        except Exception: _CHI_MUC_MO = {}
    het = set()
    for mm in KT.RE_KH.finditer(bai):
        so, nam, ky = mm.group(1), mm.group(2), mm.group(3).upper()
        if not nam: continue
        kh = KT.chuan(f'{so}/{nam}/{ky}'); r = _CHI_MUC_MO.get(kh)
        if r and r[2] and r[2] <= ngay and kh not in het:
            het.add(kh); co.append({'nhom': 'het_hieu_luc', 'ma': 'het_hieu_luc', 'doi_tuong': mm.group(0), 'giai_thich': f'theo vbpl.vn, văn bản này hết hiệu lực từ {"/".join(r[2].split("-")[::-1])}', 'goi_y': 'Tìm văn bản thay thế trước khi giữ căn cứ này'})
    # cờ 4: viện dẫn sai ngày hoặc sai nội dung, tên cơ quan, địa danh theo thời điểm (cùng bộ kiểm với bản nháp mô hình)
    td = KT.kiem_trich_dan(bai, loi_obj.I, ngay, so_ky_hieu); vai, thoi = KT.kiem_khac(bai, so_ky_hieu.split('/')[-1], ngay)
    co += [{'nhom': 'vien_dan', 'ma': kq, 'doi_tuong': kh, 'giai_thich': L.GIAI_THICH[kq]} for kh, kq in td if kq not in ('dung', 'khong_kiem_duoc', 'sau_ngay_van_ban')]
    co += [{'nhom': 'thoi_diem', 'ma': x.split(':')[0], 'doi_tuong': x.split(':', 1)[-1] if ':' in x else '', 'giai_thich': 'tên cơ quan hoặc địa danh không còn đúng ở ngày ban hành mới'} for x in thoi]
    # cờ 5: năm cũ nêu thẳng ("năm 2025" trong văn bản năm 2026)
    nam_cu = str(int(ngay[:4]) - 1)
    for mm in re.finditer(r'(?:năm|Năm)\s+' + nam_cu + r'(?!\d)', than):
        co.append({'nhom': 'ngay_cu', 'ma': 'nam_cu', 'doi_tuong': mm.group(0), 'giai_thich': 'năm của văn bản cũ, xem có phải đổi sang năm mới không'}); break
    co += L.kiem_noi_dung(bai, soan=False) + L.kiem_bo_may_2025(bai, ngay) + L.kiem_luat_moi(bai, ngay)
    co = [loi_obj._goi_y(c) for c in co]
    return {'ban_nhap': bai, 'ban_nhap_tho': bai, 'da_dien_can_cu': False, 'co': co, 'sach': not co, 'da_thay': sua,
            'vien_dan_dung': [kh for kh, kq in td if kq == 'dung'], 'vien_dan_nguoi_soat': [kh for kh, kq in td if kq == 'khong_kiem_duoc'],
            'the_thuc': L.ra_the_thuc(bai, so_ky_hieu, loai), 'phan_dau': L.tach_phan_dau(bai), 'can_cu_dua': [], 'canh_bao': [x for x in cb if not x.startswith('Văn bản từ năm 2026')],
            'giay': round(time.time() - t0, 2)}
