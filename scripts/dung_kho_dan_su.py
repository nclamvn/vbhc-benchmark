"""QĐ-77 · Dựng kho luật dân sự, đất đai, tố tụng cho phần xử lý vụ việc: sot/phap_luat/dan_su.jsonl (mỗi dòng một điều) và dan_su_so.json (sổ các luật kèm ngày hiệu lực).
Hai nguồn độc lập, so từng chữ: bản chép vbpl.vn (bộ th1nhng0/vietnamese-legal-documents) và bản chép thuvienphapluat.vn (bộ vohuutridung/vietnamese-legal-documents), đều CC-BY-4.0 trên Hugging Face.
Điều nào hai nguồn trùng chữ (bỏ qua khoảng trắng, dấu câu, hoa thường, dấu thanh đặt khác chỗ) thì "doi_chieu": 2; chỉ một nguồn thì 1; lệch thì ghi tỉ lệ giống và lấy bản vbpl.
  python3 scripts/dung_kho_dan_su.py <vbpl.pkl> <tvpl.pkl>      (hai tệp {mã: toàn văn} do lay.py tải; không đưa lên kho mã)"""
import difflib, html, json, os, pickle, re, sys, unicodedata
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SO = {  # mã: (tên, số, ban hành, hiệu lực từ, đến, lĩnh vực)
 'BLDS1995': ('Bộ luật Dân sự năm 1995', '', '1995-10-28', '1996-07-01', '2006-01-01', 'dan_su'), 'BLDS2005': ('Bộ luật Dân sự năm 2005', '33/2005/QH11', '2005-06-14', '2006-01-01', '2017-01-01', 'dan_su'),
 'BLDS2015': ('Bộ luật Dân sự năm 2015', '91/2015/QH13', '2015-11-24', '2017-01-01', '', 'dan_su'),
 'LDD1987': ('Luật Đất đai năm 1987', '', '1987-12-29', '1988-01-08', '1993-10-15', 'dat_dai'), 'LDD1993': ('Luật Đất đai năm 1993', '', '1993-07-14', '1993-10-15', '2004-07-01', 'dat_dai'), 'LDD2003': ('Luật Đất đai năm 2003', '13/2003/QH11', '2003-11-26', '2004-07-01', '2014-07-01', 'dat_dai'),
 'LDD2013': ('Luật Đất đai năm 2013', '45/2013/QH13', '2013-11-29', '2014-07-01', '2024-08-01', 'dat_dai'), 'LDD2024': ('Luật Đất đai năm 2024', '31/2024/QH15', '2024-01-18', '2024-08-01', '', 'dat_dai'),
 'BLTTDS2004': ('Bộ luật Tố tụng dân sự năm 2004', '24/2004/QH11', '2004-06-15', '2005-01-01', '2016-07-01', 'to_tung'), 'BLTTDS2015': ('Bộ luật Tố tụng dân sự năm 2015', '92/2015/QH13', '2015-11-25', '2016-07-01', '', 'to_tung'),
 'L85_2025': ('Luật sửa đổi, bổ sung một số điều của Bộ luật Tố tụng dân sự và các luật khác', '85/2025/QH15', '2025-06-25', '2025-07-01', '', 'to_tung'),
 'HNGD1959': ('Luật Hôn nhân và gia đình năm 1959', '', '1959-12-29', '1960-01-13', '1987-01-03', 'hon_nhan'), 'HNGD1986': ('Luật Hôn nhân và gia đình năm 1986', '', '1986-12-29', '1987-01-03', '2001-01-01', 'hon_nhan'), 'HNGD2000': ('Luật Hôn nhân và gia đình năm 2000', '22/2000/QH10', '2000-06-09', '2001-01-01', '2015-01-01', 'hon_nhan'), 'HNGD2014': ('Luật Hôn nhân và gia đình năm 2014', '52/2014/QH13', '2014-06-19', '2015-01-01', '', 'hon_nhan'),
 'ND21_2021': ('Nghị định quy định thi hành Bộ luật Dân sự về bảo đảm thực hiện nghĩa vụ', '21/2021/NĐ-CP', '2021-03-19', '2021-05-15', '', 'dan_su'),
 'NQ04_2017': ('Nghị quyết của Hội đồng Thẩm phán hướng dẫn về trả lại đơn khởi kiện', '04/2017/NQ-HĐTP', '2017-05-05', '2017-07-01', '', 'to_tung'),
 'CV02_2021': ('Công văn của Tòa án nhân dân tối cao giải đáp một số vướng mắc trong xét xử', '02/TANDTC-PC', '2021-08-02', '2021-08-02', '', 'to_tung'),
 'AL16': ('Án lệ số 16/2017/AL', '16/2017/AL', '2017-12-28', '2018-02-15', '', 'an_le'), 'AL26': ('Án lệ số 26/2018/AL', '26/2018/AL', '2018-11-06', '2018-12-03', '', 'an_le'), 'AL55': ('Án lệ số 55/2022/AL', '55/2022/AL', '2022-10-14', '', '', 'an_le')}
AN_LE = {  # tóm tắt bằng lời của hệ thống, KHÔNG phải nguyên văn: không được đặt trong ngoặc kép
 'AL16': ('Công nhận hợp đồng chuyển nhượng quyền sử dụng đất là di sản do một trong các đồng thừa kế chuyển nhượng', 'Thông qua ngày 14/12/2017, công bố theo Quyết định 299/QĐ-CA ngày 28/12/2017. Tình huống: một người thừa kế bán đất là di sản; những người thừa kế còn lại biết và không phản đối; tiền bán được dùng để lo cuộc sống của các đồng thừa kế; bên mua đã được cấp giấy chứng nhận. Giải pháp: Tòa án công nhận hợp đồng; phần đất đã bán không còn là di sản để chia. Thiếu một trong các điều kiện trên thì không đương nhiên áp dụng án lệ này.', 'https://tapchitoaan.vn/an-le-so-16-2017-al'),
 'AL26': ('Thời điểm bắt đầu và thời hiệu yêu cầu chia di sản là bất động sản', 'Thông qua ngày 17/10/2018, công bố theo Quyết định 269/QĐ-CA ngày 06/11/2018. Tình huống: người để lại di sản là bất động sản chết trước ngày công bố Pháp lệnh Thừa kế 30/8/1990. Giải pháp: thời hiệu tính từ ngày công bố Pháp lệnh, độ dài thời hiệu theo Bộ luật Dân sự năm 2015 (30 năm với bất động sản). Người chết sau mốc đó nhưng trước năm 2017 thì căn cứ trực tiếp là điểm d khoản 1 Điều 688 và khoản 1 Điều 623 Bộ luật Dân sự năm 2015.', 'https://tapchitoaan.vn/an-le-so-26-2018-al-ve-xac-dinh-thoi-diem-bat-dau-tinh-thoi-hieu-va-thoi-hieu-yeu-cau-chia-di-san-thua-ke-la-bat-dong-san'),
 'AL55': ('Công nhận hiệu lực của hợp đồng vi phạm điều kiện về hình thức', 'Thông qua ngày 07/9/2022, công bố theo Quyết định 323/QĐ-CA ngày 14/10/2022. Tình huống: hợp đồng chuyển nhượng quyền sử dụng đất lập trước ngày 01/01/2017, chưa công chứng, chứng thực; bên nhận chuyển nhượng đã thực hiện ít nhất hai phần ba nghĩa vụ. Giải pháp: Tòa án công nhận hiệu lực của hợp đồng. Án lệ chỉ giải quyết khiếm khuyết về hình thức, không giải quyết việc người bán không có toàn quyền với thửa đất.', 'https://tapchitoaan.vn/an-le-so-552022al-ve-cong-nhan-hieu-luc-cua-hop-dong-vi-pham-dieu-kien-ve-hinh-thuc7370.html')}
def chu(h):
    h = re.sub(r'(?is)<(script|style).*?</\1>', '', h); h = re.sub(r'(?i)</(p|div|tr|h\d|li)>|<br\s*/?>', '\n', h); h = html.unescape(re.sub(r'<[^>]+>', '', h)).replace('\xa0', ' ').replace('\u200b', '')
    return re.sub(r'\n\s*\n+', '\n', re.sub(r'[ \t]+', ' ', unicodedata.normalize('NFC', h))).strip()
def dieu(t):
    D = {}
    for m in re.finditer(r'(?ms)^\s*Điều (\d+[a-z]?)\s*[.:]\s*(.*?)(?=^\s*Điều \d+[a-z]?\s*[.:]|\Z)', t):
        d, _, n = m[2].strip().partition('\n'); n = re.sub(r'\n\s*(?:PHẦN|Phần|CHƯƠNG|Chương|MỤC|Mục|Tiểu mục)\s+(?:thứ\s+)?[\wIVXLC]+\b.*\Z', '', '\n' + n, flags=re.S).strip()
        if re.match(r'\d+\. |[a-zđ]\) ', d): n = (d + '\n' + n).strip(); d = ''
        n = re.sub(r'\n\s*(?:Luật|Bộ luật|Nghị định|Nghị quyết) này (?:đã )?được (?:Quốc hội|Hội đồng).*\Z', '', n, flags=re.S)
        if m[1] not in D or len(n) > len(D[m[1]][1]) and not D[m[1]][1]: D[m[1]] = (re.sub(r'\s+', ' ', d).strip(), re.sub(r'\n ', '\n', n))
    return D
THANH = '\u0300\u0301\u0303\u0309\u0323'
def _tron(s):   # dấu thanh dồn về cuối âm tiết: "thoả" và "thỏa" là một
    return re.sub(r'[^\w' + THANH + ']+|_', '', re.sub(r'[^\W\d_][\w\u0300-\u036f]*', lambda m: ''.join(c for c in m[0] if c not in THANH) + ''.join(c for c in m[0] if c in THANH), unicodedata.normalize('NFD', re.sub(r'\[\d+\]', '', s).lower())))
def chinh():
    V, W = (pickle.load(open(f, 'rb')) for f in sys.argv[1:3]); ra = []; bao = {}
    for ma in ('BLDS2015', 'BLDS2005', 'LDD2024', 'LDD2013', 'BLTTDS2015', 'HNGD2014', 'ND21_2021', 'NQ04_2017'):
        a, b = dieu(chu(V.get(ma, ''))), dieu(chu(W.get(ma, ''))); c = {'hai_nguon': 0, 'mot_nguon': 0, 'lech': []}
        for i in sorted(set(a) | set(b), key=lambda x: (int(re.match(r'\d+', x)[0]), x)):
            x, y = a.get(i), b.get(i); t = x if x and x[1] else y
            if not t or not (t[1] or t[0]): continue
            r = 1.0 if x and y and _tron(' '.join(x)) == _tron(' '.join(y)) else round(difflib.SequenceMatcher(None, _tron(' '.join(x))[:6000], _tron(' '.join(y))[:6000], autojunk=False).ratio(), 4) if x and y else None
            dc = 2 if r and r >= .995 else 1; c['hai_nguon' if dc == 2 else 'mot_nguon'] += 1
            if r and r < .995: c['lech'].append((i, r))
            ten = (x or y)[0] or (y or x)[0]; ra.append({'id': f'{ma}#Điều {i}', 'ma': ma, 'dieu': i, 'ten_dieu': ten, 'noi_dung': t[1] or ten, 'doi_chieu': dc, **({'giong': r} if r and r < .995 else {})})
        bao[ma] = {k: (v if k != 'lech' else f'{len(v)} điều: ' + ', '.join(f'{i} ({r})' for i, r in sorted(v, key=lambda z: z[1])[:6])) for k, v in c.items()}
    # Luật 85/2025 sửa Bộ luật Tố tụng dân sự: thay điều được viết lại trọn vẹn, đánh dấu điều chỉ sửa một phần
    s = chu(V['L85_2025']); d1 = s[s.find('Điều 1'):re.search(r'\n\s*Điều 2\s*\.', s).start()]; T = {r['id']: r for r in ra}; thay = []; phan = []
    for m in re.finditer(r'(?s)Sửa đổi, bổ sung Điều (\d+[a-z]?) như sau:\s*["“](Điều \1\..*?)["”]\.?\s*(?=\n|\Z)', d1):
        if f'BLTTDS2015#Điều {m[1]}' in T and (q := dieu(m[2]).get(m[1])): T[f'BLTTDS2015#Điều {m[1]}'].update(ten_dieu=q[0], noi_dung=q[1], sua_boi='Luật số 85/2025/QH15', tu='2025-07-01', doi_chieu=1); thay.append(m[1])
    for m in re.finditer(r'(?:khoản|điểm)[^\n;]{0,80}?Điều (\d+[a-z]?)', d1):
        r = T.get(f'BLTTDS2015#Điều {m[1]}')
        if r and 'sua_boi' not in r: r['co_sua'] = 'Luật số 85/2025/QH15'; phan.append(m[1])
    cv = chu(W['CV02_2021']); i = cv.find('sau đó, C dùng tài sản này để thế chấp') if 'sau đó, C dùng' in cv else cv.find('Trường hợp này, việc ông A giả chữ ký'); j = cv.find('do vậy, hợp đồng thế chấp tài sản cũng vô hiệu.'); i = cv.rfind('\n', 0, cv.find('Trường hợp này, việc ông A giả chữ ký')) + 1
    ra.append({'id': 'CV02_2021#mục 1 phần II', 'ma': 'CV02_2021', 'dieu': 'mục 1 phần II', 'ten_dieu': 'Ngân hàng nhận thế chấp có phải người thứ ba ngay tình', 'noi_dung': cv[i:j + len('do vậy, hợp đồng thế chấp tài sản cũng vô hiệu.')], 'doi_chieu': 1})
    for ma, (ten, nd, ng) in AN_LE.items(): ra.append({'id': ma, 'ma': ma, 'dieu': '', 'ten_dieu': ten, 'noi_dung': nd, 'doi_chieu': 1, 'tom_tat': True, 'nguon': ng})
    with open(f'{G}/sot/phap_luat/dan_su.jsonl', 'w', encoding='utf-8') as f:
        for r in ra: f.write(json.dumps(r, ensure_ascii=False) + '\n')
    json.dump({k: dict(zip(('ten', 'so', 'ban_hanh', 'tu', 'den', 'linh_vuc'), v)) for k, v in SO.items()}, open(f'{G}/sot/phap_luat/dan_su_so.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(len(ra), 'mục;', json.dumps(bao, ensure_ascii=False, indent=0)); print('Luật 85/2025 thay trọn:', thay, '· sửa một phần:', sorted(set(phan), key=int))
if __name__ == '__main__': chinh()
