"""M16 (QĐ-62) · tập huấn luyện L13 = tập v6 (m7b) với câu trả lời mẫu T1 đã "làm trống" theo luật 13 (thiếu thì để trống, không điền sẵn).
  python3 scripts/m16_du_lieu_l13.py            → m16/train.jsonl, m16/valid.jsonl, m16/thong_ke.json (tất định, không cần mô hình)
  python3 scripts/m16_du_lieu_l13.py --rang     → răng: một bài mẫu có đủ 4 loại thông tin tự thêm phải bị làm trống hết, chữ có trong đầu vào giữ nguyên

Bài T1 (lời yêu cầu "Soạn hoàn chỉnh…"): đầu vào = toàn bộ lời yêu cầu (cơ quan, số, ngày, trích yếu, tư liệu tra cứu, ý chỉ đạo nếu có).
Trong THÂN câu trả lời (sau phần đầu do tach_phan_dau nhận ra), mọi thông tin bộ bắt QĐ-61 coi là không có trong đầu vào được thay:
  ngày tháng → giữ khung ("ngày … tháng … năm …", "…/…/…"); số liệu có đơn vị → "… <đơn vị>"; họ tên người → "[Họ và tên]";
  tên cơ quan, đơn vị → "…". Ngày đứng ngay sau số, ký hiệu văn bản dẫn (ngày của căn cứ) không đụng, như bộ bắt.
Phần đầu (cơ quan ban hành, số, địa danh, ngày ban hành) không đụng: các trường đó lấy từ đầu vào.
v2 (sau AI kiểm 18/12, KHÔNG ĐẠT ở v1): tên cơ quan chỉ làm trống theo từ điển sổ bộ máy (khớp đúng tên, không đoán biên);
trước đó sửa hai lỗi che tên của tập v6 có cách sửa duy nhất: "Bộ trưởng [Họ và tên] thông vận tải" → "Bộ trưởng Bộ Giao thông vận tải",
"[Họ và tên], ngày …" ở dòng ngày → "Hà Nội" (cơ quan trung ương) hoặc "…".
Bài T2, T3, T4 giữ nguyên. Thứ tự giữ nguyên. Bài T1 còn lỗi che tên không sửa ngược chắc được thì LOẠI (luật 13: không chắc thì loại)."""
import collections, json, os, re, sys
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(G); sys.path[:0] = ['scripts', 'ban_soan_thao']
import loi
KT = loi.KT

def khung_ngay(s): return '…/…/…' if re.fullmatch(r'\d{1,2}/\d{1,2}/\d{4}', s) else re.sub(r'\d+', '…', s)

# --- v2 (sau AI kiểm 18/12: phép thay tên cơ quan theo biên đoán được nuốt động từ, xóa cả bộ có trong đầu vào) ---
# Tên cơ quan chỉ làm trống khi khớp ĐÚNG một tên trong từ điển sổ bộ máy; tên lạ thì để nguyên (không chắc thì không đụng).
_BM = json.load(open('sot/bo_may.json', encoding='utf-8'))['ban_ghi']
BO = sorted({x['ten'] for x in _BM if x['loai'] in ('bo', 'co_quan_ngang_bo')}, key=len, reverse=True)
TINH = sorted({x['ten'].replace('Thành phố ', '') for x in _BM if x['loai'] in ('tinh_cu', 'tinh_34', 'thanh_pho_tw')} | {'Hồ Chí Minh', 'Bà Rịa - Vũng Tàu'}, key=len, reverse=True)
SO = sorted({'Tài chính', 'Nội vụ', 'Y tế', 'Giáo dục và Đào tạo', 'Xây dựng', 'Công Thương', 'Tư pháp', 'Ngoại vụ', 'Khoa học và Công nghệ',
             'Văn hóa, Thể thao và Du lịch', 'Văn hóa và Thể thao', 'Du lịch', 'Thông tin và Truyền thông', 'Tài nguyên và Môi trường',
             'Nông nghiệp và Phát triển nông thôn', 'Nông nghiệp và Môi trường', 'Lao động - Thương binh và Xã hội', 'Giao thông vận tải',
             'Kế hoạch và Đầu tư', 'Dân tộc và Tôn giáo'}, key=len, reverse=True)
_W = lambda x: r'\s+'.join(map(re.escape, x.split()))   # khớp cả khi tên xuống dòng giữa chừng
_DIA = r'(?:\s+(?:tỉnh|thành phố)\s+(?:' + '|'.join(map(_W, TINH)) + r'))'
NGANG_BO = ['Ngân hàng Nhà nước Việt Nam', 'Ngân hàng Nhà nước', 'Thanh tra Chính phủ', 'Văn phòng Chính phủ', 'Ủy ban Dân tộc']
BO_THAT = [b for b in BO if b not in NGANG_BO]
RE_TU_DIEN = re.compile(r'(?<![\wÀ-ỹ])(?:'
    + r'(?:Ủy ban nhân dân|UBND|Hội đồng nhân dân|HĐND|Công an|Bộ Chỉ huy Quân sự)' + _DIA
    + r'|Bộ\s+(?:' + '|'.join(map(_W, BO_THAT)) + r')'
    + r'|(?:' + '|'.join(map(_W, NGANG_BO)) + r')'
    + r'|Sở\s+(?:' + '|'.join(map(_W, SO)) + r')' + _DIA + r'?'
    + r')(?![\wà-ỹ])')
# tập v6 đã che nhầm "Bộ X" trong "Bộ trưởng Bộ X…" thành "[Họ và tên]" (còn lại đuôi chữ thường) và "Hà Nội" ở dòng ngày (vì "Hà" là họ): sửa ngược được đúng
DUOI_BO = {}
for b in BO:
    w = b.split()
    if len(w) > 1 and w[1][:1].islower(): DUOI_BO.setdefault(' '.join(w[1:]), set()).add(b)
DUOI_BO = {k: next(iter(v)) for k, v in DUOI_BO.items() if len(v) == 1}
for b in BO:   # tên một chữ (Bộ Xây dựng: "Xây" bị che, còn "dựng")
    w = b.split()
    if len(w) == 2 and w[1][:1].islower(): DUOI_BO.setdefault(w[1], b)
_DAI = sorted([k for k in DUOI_BO if ' ' in k], key=len, reverse=True); _NGAN = sorted([k for k in DUOI_BO if ' ' not in k], key=len, reverse=True)
RE_DUOI = re.compile(r'((?:Bộ trưởng|Thứ trưởng)\s+)?\[Họ và tên\]\s+(' + '|'.join(map(_W, _DAI + _NGAN)) + r')(?![\wà-ỹ])')
TRUNG_UONG = ('Chính phủ', 'Thủ tướng', 'Bộ ', 'Văn phòng Chính phủ', 'Ủy ban Dân tộc', 'Ngân hàng Nhà nước', 'Thanh tra Chính phủ', 'Kiểm toán Nhà nước')
def sua_v6(bai, dau_vao):
    """Trả (bài đã sửa, số chỗ sửa). Chỉ sửa hai lỗi che tên của tập v6 có cách sửa duy nhất."""
    n = 0
    cq = re.search(r'Cơ quan ban hành:\s*(.+)', dau_vao); tw = bool(cq and any(x in cq.group(1) for x in TRUNG_UONG))
    def tra(m):
        nonlocal n
        duoi = re.sub(r'\s+', ' ', m.group(2)); truoc = bai[max(0, m.start() - 30):m.start()]
        if m.group(1): n += 1; return m.group(1) + 'Bộ ' + DUOI_BO[duoi]          # "Bộ trưởng [..] thông vận tải" → chỉ có thể là Bộ
        if ' ' in duoi and tw and not re.search(r'(Giám đốc|Chánh Văn phòng|Văn phòng|Sở)\s*$', truoc):
            n += 1; return 'Bộ ' + DUOI_BO[duoi]                                     # văn bản trung ương, đuôi nhiều chữ, không có chức danh cấp sở
        return m.group(0)                                                           # không chắc Bộ hay Sở: để nguyên, bài bị loại ở con_hong
    bai = RE_DUOI.sub(tra, bai)
    dau, sau = bai[:700], bai[700:]   # chỉ dòng địa danh, ngày ở phần đầu
    dau, k = re.subn(r'\[Họ và tên\](,?[ \t]*ngày[ \t]+(?:\d|…))', lambda m: ('Hà Nội' if tw else '…') + m.group(1), dau, count=1); n += k; bai = dau + sau
    return bai, n
# v3 (sau AI kiểm v2: xóa nhầm vì so cả chuỗi, không so tên lõi; mục "Bộ máy tại ngày ban hành" của lời yêu cầu có tên các bộ và Thủ tướng)
_DAU_CU = {'oá': 'óa', 'oà': 'òa', 'oả': 'ỏa', 'oã': 'õa', 'oạ': 'ọa', 'uý': 'úy', 'uỳ': 'ùy', 'uỷ': 'ủy', 'uỹ': 'ũy', 'uỵ': 'ụy'}
def chuan(t):
    t = re.sub(r'\s+', ' ', t).lower()
    for a, b in _DAU_CU.items(): t = t.replace(a, b)
    return t.replace('ủy ban nhân dân', 'ubnd').replace('hội đồng nhân dân', 'hđnd')
def loi_ten(x):
    """Tên lõi của một cơ quan khớp từ điển: tỉnh của UBND/HĐND/Công an tỉnh; tên bộ sau "Bộ"; "Sở X" cho sở; nguyên tên cho cơ quan ngang bộ."""
    x = re.sub(r'\s+', ' ', x)
    m = re.search(r'\s(?:tỉnh|thành phố)\s+(.+)$', x)
    if x.startswith('Sở '): return re.sub(r'\s+(?:tỉnh|thành phố)\s+.+$', '', x)[3:]   # tên ngành ("Tài chính"), như tên bộ
    if m: return m.group(1)
    return x[3:] if x.startswith('Bộ ') else x
def _bo_dau(t):
    import unicodedata
    return ''.join(c for c in unicodedata.normalize('NFD', t.replace('Đ', 'D').replace('đ', 'd')) if unicodedata.category(c) != 'Mn')
_HO_KHONG_DAU = {_bo_dau(h) for h in loi.HO_VIET}
def lam_trong(bai, dau_vao):
    """Trả (bài đã làm trống, Counter số chỗ thay theo loại). Chỉ thân bài; phần đầu giữ nguyên từng ký tự."""
    dau = (loi.tach_phan_dau(bai) or {}).get('dau_tho', '')
    if not bai.startswith(dau): dau = ''
    than = bai[len(dau):]; dv = re.sub(r'\s+', ' ', dau_vao)
    dv_ngay = {loi._iso_ngay(m) for m in loi.RE_NGAY_ND.finditer(dv)}
    thay = []   # (chuỗi, thay bằng, loại)
    for m in loi.RE_NGAY_ND.finditer(than):
        iso = loi._iso_ngay(m); truoc = than[max(0, m.start() - 70):m.start()]
        if iso and iso not in dv_ngay and not KT.RE_KH.search(truoc): thay.append((m.group(0), khung_ngay(m.group(0)), 'ngay'))
    for m in loi.RE_SO_LIEU.finditer(than):
        if m.group(1) not in dv: thay.append((m.group(0), re.sub(r'^\d[\d.,]*', '…', m.group(0)), 'so_lieu'))
    dvc = chuan(dv)
    for m in RE_TU_DIEN.finditer(than):
        x = m.group(0)
        if chuan(loi_ten(x)) not in dvc and chuan(x) not in dvc and KT.RE_KH.search(than[max(0, m.start() - 80):m.start()]) is None: thay.append((x, '…', 'don_vi'))
    for x in loi.ten_nguoi_tu_them(than, dau_vao):
        # họ bị nhận dạng sai đứng ngay trước ("Mãi Văn Chính": "Mãi" là "Mai"): gộp vào, để không sót nửa tên
        for k in re.finditer(r'([' + loi.HOA_VIET + '][' + loi.THUONG_VIET + r']+)[ \t]+' + re.escape(x) + r'(?![\wà-ỹ])', than):
            if _bo_dau(k.group(1)) in _HO_KHONG_DAU and k.group(1) not in loi.HO_VIET: thay.append((k.group(0), '[Họ và tên]', 'ten_nguoi'))
        if chuan(x) not in dvc: thay.append((x, '[Họ và tên]', 'ten_nguoi'))
    dem = collections.Counter(); da = set()
    _gop = lambda t: re.sub(r'([' + loi.HOA_VIET + '][' + loi.THUONG_VIET + r']+)\s+(?=\[Họ và tên\])', lambda m: '' if _bo_dau(m.group(1)) in _HO_KHONG_DAU else m.group(0), t)
    for cu, moi, k in sorted(thay, key=lambda t: -len(t[0])):   # dài trước: "UBND tỉnh A" trước "A"
        if cu in da or cu not in than: continue
        n = than.count(cu); than = than.replace(cu, moi); dem[k] += n; da.add(cu)
    for _ in range(3): than = _gop(than)   # họ còn sót ngay trước [Họ và tên] (khoảng trắng lạ, họ nhận dạng sai): gộp vào
    return dau + than, dem

DONG_TU = ('biết', 'chủ', 'chỉ', 'kiểm', 'là', 'có', 'đã', 'giao', 'đề', 'ký', 'yêu', 'quyết', 'xem', 'trực', 'tiếp', 'làm', 'được', 'và', 'tại', 'về', 'thay', 'phụ', 'việc')
def con_hong(bai):
    """Bài còn lỗi che tên không sửa ngược chắc được (tên bộ có lỗi nhận dạng chữ, hoặc [Họ và tên] ở dòng ngày): loại khỏi tập."""
    if re.search(r'\[Họ và tên\],?\s*ngày', bai[:700]): return True
    if RE_DUOI.search(bai): return True     # còn "[Họ và tên] <đuôi tên bộ>" chưa sửa được
    return any(m.group(2) not in DONG_TU for m in re.finditer(r'(Bộ|Thứ) trưởng \[Họ và tên\]\s+([a-zà-ỹđ]+)', bai))
def la_t1(vd): return vd['messages'][-2]['role'] == 'user' and vd['messages'][-2]['content'].startswith('Soạn hoàn chỉnh')

def dung(nguon, dich):
    tk = collections.Counter(); so_bai = so_doi = 0; con_lai = 0
    with open(dich, 'w', encoding='utf-8') as f:
        for l in open(nguon, encoding='utf-8'):
            vd = json.loads(l)
            if la_t1(vd):
                so_bai += 1; dv = vd['messages'][-2]['content']; cu = vd['messages'][-1]['content']
                sua, ns = sua_v6(cu, dv); tk['sua_loi_v6'] += ns
                moi, dem = lam_trong(sua, dv)
                if con_hong(moi): tk['bo_bai_hong'] += 1; continue
                tk.update(dem); so_doi += moi != cu
                vd['messages'][-1]['content'] = moi
                con_lai += any(c['nhom'] == 'khong_co_trong_dau_vao' and c['ma'] in ('ten_nguoi_tu_them', 'don_vi_tu_them') for c in loi.kiem_noi_dung(moi, dv, '', soan=True))
            f.write(json.dumps(vd, ensure_ascii=False) + '\n')
    return {'bai_T1': so_bai, 'bai_T1_co_lam_trong': so_doi, 'cho_thay_theo_loai': dict(tk), 'bai_bo_cat_rong_con_co_ten_nguoi_hoac_don_vi_ngoai_tu_dien': con_lai}

def rang():
    dv = 'Soạn hoàn chỉnh một văn bản loại "Công văn"…\n- Cơ quan ban hành: Văn phòng Chính phủ\n- Ngày ban hành: ngày 26 tháng 8 năm 2020\n- Trích yếu nội dung: V/v xử lý phản ánh của Báo Thanh Niên'
    bai = ('VĂN PHÒNG CHÍNH PHỦ\nCỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM\nĐộc lập - Tự do - Hạnh phúc\nSố: 7101/VPCP-NN\nHà Nội, ngày 26 tháng 8 năm 2020\n'
           'V/v xử lý phản ánh của Báo Thanh Niên\nKính gửi:\n- Bộ Tài nguyên và Môi trường;\n- Ủy ban nhân dân tỉnh Hà Nam.\n'
           'Báo Thanh Niên ngày 19 tháng 8 năm 2020 phản ánh 300 hộ dân mất đất, thiệt hại 12 tỷ đồng. Phó Thủ tướng Trịnh Đình Dũng giao '
           'Bộ Tài nguyên và Môi trường kiểm tra theo Nghị định số 43/2014/NĐ-CP ngày 15 tháng 5 năm 2014.\nNơi nhận:\n- Như trên;\n- Lưu: VT.\nKT. BỘ TRƯỞNG, CHỦ NHIỆM\nPHÓ CHỦ NHIỆM\n[Họ và tên]')
    dv += '\n- Nghị định của Bộ Công an về cơ sở dữ liệu'
    bai = bai.replace('Hà Nội, ngày 26', '[Họ và tên], ngày 26').replace('kiểm tra theo', 'phối hợp với Bộ Công an khai thác dữ liệu, Bộ trưởng [Họ và tên] thông vận tải và Phó Thủ tướng [Họ và tên] giao Sở Tài chính tỉnh Hà Nam kiểm tra theo')
    dv += '\nBộ máy tại ngày ban hành:\n- Các bộ: Công an, Giao thông vận tải, Y tế.\n- V/v UBND tỉnh Thái Nguyên sử dụng quỹ đất'
    bai = bai.replace('Nơi nhận:', 'Bộ trưởng Bộ Y tế chỉ đạo; Ủy ban nhân dân tỉnh Thái Nguyên báo cáo; Phó Thủ tướng Mãi Văn Chính kết luận; Sở Y tế phối hợp; Bộ trưởng Bộ Giao thông vận tải Nguyễn\xa0Văn Thể ký.\nNơi nhận:')
    bai, _ = sua_v6(bai, dv); moi, dem = lam_trong(bai, dv); loi_ = []
    for x in ('ngày 19 tháng 8 năm 2020', '300 hộ', '12 tỷ đồng', 'Trịnh Đình Dũng', 'Bộ Tài nguyên và Môi trường', 'Ủy ban nhân dân tỉnh Hà Nam', 'Sở Tài chính', '[Họ và tên] thông vận tải', '[Họ và tên], ngày', 'Mãi', 'Nguyễn'):
        if x in moi: loi_.append(f'còn "{x}"')
    for x in ('Bộ Công an khai thác dữ liệu', 'Bộ trưởng Bộ Giao thông vận tải', 'Bộ trưởng Bộ Y tế chỉ đạo', 'Ủy ban nhân dân tỉnh Thái Nguyên báo cáo', 'Phó Thủ tướng [Họ và tên] kết luận', 'Sở Y tế phối hợp', 'Giao thông vận tải [Họ và tên] ký', 'Phó Thủ tướng [Họ và tên] giao …', 'Số: 7101/VPCP-NN', 'Hà Nội, ngày 26 tháng 8 năm 2020', 'Báo Thanh Niên', 'Nghị định số 43/2014/NĐ-CP ngày 15 tháng 5 năm 2014', 'ngày … tháng … năm …', '[Họ và tên]', '… hộ', '… tỷ đồng'):
        if x not in moi: loi_.append(f'mất "{x}"')
    print('ĐẠT' if not loi_ else 'TRƯỢT:\n  ' + '\n  '.join(loi_)); print(moi[moi.find('Kính gửi'):moi.find('Nơi nhận')])
    return not loi_

if __name__ == '__main__':
    if '--rang' in sys.argv: sys.exit(0 if rang() else 2)
    os.makedirs('m16', exist_ok=True)
    # nguồn train luôn lấy từ bản công khai đã che PII (train.jsonl.xz), không dùng m7b/train.jsonl cục bộ (có thể là bản trước khi che)
    import lzma; os.makedirs('m16', exist_ok=True); open('m16/.nguon_train.jsonl', 'wb').write(lzma.open('m7b/train.jsonl.xz').read())
    TK = {'nguon': 'm7b (tập v6)', 'quy_tac': 'QĐ-62, bộ bắt QĐ-61', 'train': dung('m16/.nguon_train.jsonl', 'm16/train.jsonl'), 'valid': dung('m7b/valid.jsonl', 'm16/valid.jsonl')}
    json.dump(TK, open('m16/thong_ke.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print(json.dumps(TK, ensure_ascii=False, indent=1))
