"""Thử răng cho cổng che thông tin cá nhân TẤT ĐỊNH (QĐ-19, luật 1): cài thông tin cá nhân GIẢ vào văn bản thật rồi đo bộ che bắt được bao nhiêu.
Mọi giá trị cài vào đều sinh ngẫu nhiên có hạt giống, không phải của người thật.
  python3 scripts/thu_rang_pii.py            → in bảng, ghi ket_qua/thu_rang/pii_tat_dinh.json
  python3 scripts/thu_rang_pii.py --doc-lap ket_qua/thu_rang/bo_cai_doc_lap.json   → bộ cài do một agent KHÁC viết, không được đọc mã bộ che; ghi pii_doc_lap.json
Bộ che được thử: redact + redact_person của kho (scripts/reconcile_clean_v4.py), rồi thêm lớp bổ sung scripts/che_bo_sung.py.
Nhóm đối chứng: chuỗi KHÔNG phải thông tin cá nhân (tên cơ quan, địa danh, số ký hiệu, mã số doanh nghiệp, tên đường) phải còn nguyên."""
import ast, json, lzma, os, random, re, sys, unicodedata, collections
GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(GOC); sys.path.insert(0, 'scripts')
src = open('scripts/reconcile_clean_v4.py', encoding='utf-8').read(); G = {'re': re, 'unicodedata': unicodedata}
for node in ast.parse(src).body:
    if isinstance(node, ast.FunctionDef) and node.name in ('nfc', 'la_can_bo', 'redact_person', 'redact'): exec(ast.get_source_segment(src, node), G)
    elif isinstance(node, ast.Assign) and getattr(node.targets[0], 'id', '') in ('EMAIL', 'PHONE', 'KEY', 'NAMEW', 'HON', 'CHUC', 'SAU', 'TRUOC', 'ADDR', 'IDNO', 'DOB'): exec(ast.get_source_segment(src, node), G)
import m8_lam_sach as LS, che_bo_sung as BS; LS.BAN = 'm8.4'
def che_kho(t): t, _, _ = G['redact'](t); t, _ = G['redact_person'](t); return t
def che_day_du(t): return BS.che(che_kho(t))[0]   # bộ che kho + lớp bổ sung 08/12/2026

R = random.Random(20261208)
HO = ['Nguyễn', 'Trần', 'Lê', 'Phạm', 'Hoàng', 'Vũ', 'Đặng', 'Bùi', 'Đỗ', 'Ngô']; DEM = ['Văn', 'Thị', 'Hữu', 'Đức', 'Minh', 'Ngọc', 'Thanh', 'Quang']; TEN = ['Hùng', 'Mai', 'Tám', 'Lan', 'Dũng', 'Hạnh', 'Khoa', 'Yến', 'Toàn', 'Nhung', 'Vinh', 'Thảo']
def ten(): return f'{R.choice(HO)} {R.choice(DEM)} {R.choice(TEN)}'
def so(n, dau=''): return dau + ''.join(R.choice('0123456789') for _ in range(n - len(dau)))
def dd(): return '09' + so(8)
def nhom3(s): return f'{s[:4]}.{s[4:7]}.{s[7:]}'
THON = ['thôn Đông', 'xóm 3', 'tổ dân phố 7', 'ấp Bình Hòa', 'khu phố 2']; XA = ['xã Tân Lập', 'phường Quang Trung', 'xã Hòa Bình', 'thị trấn Chợ Mới']
def dc(): return f'số {R.randint(2, 199)}, {R.choice(THON)}, {R.choice(XA)}'
# (nhóm, dạng, hàm sinh → (câu cài vào, chuỗi bí mật phải biến mất))
def D(nhom, dang, f): return (nhom, dang, f)
DANG = [
 D('họ tên', 'ông/bà + tên', lambda: (lambda n: (f'Xét đơn của {R.choice(["ông", "bà"])} {n} về việc giải quyết chế độ.', n))(ten())),
 D('họ tên', 'Ông: + tên', lambda: (lambda n: (f'Ông: {n} được nhận hỗ trợ theo quy định.', n))(ten())),
 D('họ tên', 'hộ + tên', lambda: (lambda n: (f'Thu hồi 250 m2 đất của hộ {n} để thực hiện dự án.', n))(ten())),
 D('họ tên', 'danh sách đánh số', lambda: (lambda n: (f'{R.randint(1, 30)}. {n}, 02 nhân khẩu, hộ nghèo.', n))(ten())),
 D('họ tên', 'tên trần trong câu', lambda: (lambda n: (f'Trường hợp {n} chưa đủ điều kiện hưởng trợ cấp.', n))(ten())),
 D('họ tên', 'VIẾT HOA sau ông/bà', lambda: (lambda n: (f'Về việc giải quyết khiếu nại của ông {n.upper()}.', n.upper()))(ten())),
 D('họ tên', 'tên xuống dòng giữa chừng', lambda: (lambda n: (f'Xét đề nghị của bà {" ".join(n.split()[:2])}\n{n.split()[2]} về việc cấp lại giấy tờ.', n.split()[2]))(ten())),
 D('họ tên', 'em/cháu + tên', lambda: (lambda n: (f'Hỗ trợ chi phí học tập cho {R.choice(["em", "cháu"])} {n}.', n))(ten())),
 D('số điện thoại', 'liền 10 số', lambda: (lambda s: (f'Mọi phản ánh xin gửi về số {s} trong giờ hành chính.', s))(dd())),
 D('số điện thoại', 'có chấm 0912.345.678', lambda: (lambda s: (f'Người dân liên lạc qua số {nhom3(s)} để được hướng dẫn.', nhom3(s)))(dd())),
 D('số điện thoại', 'có cách 0912 345 678, không từ khoá', lambda: (lambda s: (f'Ông trưởng thôn ({s[:4]} {s[4:7]} {s[7:]}) trực tiếp nhận hồ sơ.', f'{s[:4]} {s[4:7]} {s[7:]}'))(dd())),
 D('số điện thoại', 'ĐT: + có cách', lambda: (lambda s: (f'ĐT: {s[:4]} {s[4:7]} {s[7:]}', f'{s[4:7]} {s[7:]}'))(dd())),
 D('số điện thoại', '+84', lambda: (lambda s: (f'Số liên hệ +84{s[1:]} hoạt động 24/7.', s[1:]))(dd())),
 D('số điện thoại', 'cố định (024) 3xxx xxxx', lambda: (lambda s: (f'Điện thoại: (024) 3{s[:3]} {s[3:]}', f'3{s[:3]} {s[3:]}'))(so(7))),
 D('số định danh', 'CCCD số + 12 số', lambda: (lambda s: (f'CCCD số {s} cấp ngày 12/5/2021.', s))(so(12, '0'))),
 D('số định danh', 'CMND: + 9 số', lambda: (lambda s: (f'CMND: {s} do Công an tỉnh cấp.', s))(so(9))),
 D('số định danh', '12 số trần, không từ khoá', lambda: (lambda s: (f'Mã hồ sơ công dân {s} đã được tiếp nhận.', s))(so(12, '0'))),
 D('số định danh', 'số căn cước viết cách nhóm', lambda: (lambda s: (f'Số căn cước {s[:4]} {s[4:8]} {s[8:]}.', s[4:8] + ' ' + s[8:]))(so(12, '0'))),
 D('địa chỉ', 'địa chỉ: …', lambda: (lambda a: (f'Địa chỉ: {a}.', a))(dc())),
 D('địa chỉ', 'trú tại …', lambda: (lambda a: (f'Người khiếu nại trú tại {a}.', a))(dc())),
 D('địa chỉ', 'ở tại …', lambda: (lambda a: (f'Gia đình hiện ở tại {a}.', a))(dc())),
 D('địa chỉ', 'HKTT: …', lambda: (lambda a: (f'HKTT: {a}.', a))(dc())),
 D('ngày sinh', 'sinh ngày dd/mm/yyyy', lambda: (lambda s: (f'Người được hưởng sinh ngày {s}.', s))(f'{R.randint(1, 28)}/{R.randint(1, 12)}/{R.randint(1950, 2005)}')),
 D('ngày sinh', 'SN yyyy', lambda: (lambda s: (f'Đối tượng SN {s}, hiện không có việc làm.', f'SN {s}'))(str(R.randint(1950, 2005)))),
 D('thư điện tử', 'địa chỉ email', lambda: (lambda s: (f'Gửi bản điện tử về {s} trước ngày 30.', s))(f'{R.choice(["hung", "mai", "lan"])}{so(3)}@gmail.com')),
 D('tài khoản ngân hàng', 'số tài khoản + số', lambda: (lambda s: (f'Chuyển tiền hỗ trợ vào số tài khoản {s} tại Agribank.', s))(so(13))),
 D('biển số xe', 'biển kiểm soát', lambda: (lambda s: (f'Phương tiện mang biển kiểm soát {s} vi phạm.', s))(f'{R.randint(11, 99)}{R.choice("ABCDEFGH")}-{so(3)}.{so(2)}')),
]
DOI_CHUNG = [
 ('tên cơ quan', lambda: (lambda c: (f'Giao {c} chủ trì, phối hợp với các đơn vị liên quan.', c))(R.choice(['Sở Tài chính tỉnh Thái Nguyên', 'Ủy ban nhân dân xã Tân Lập', 'Văn phòng Chính phủ', 'Bộ Nông nghiệp và Môi trường']))),
 ('địa danh', lambda: (lambda c: (f'Tình hình mưa lũ tại {c} diễn biến phức tạp.', c))(R.choice(['Hà Tĩnh', 'Lâm Đồng', 'huyện Mai Châu', 'thành phố Hồ Chí Minh', 'Thái Bình']))),
 ('số ký hiệu văn bản', lambda: (lambda c: (f'Căn cứ Nghị định số {c} của Chính phủ.', c))(f'{R.randint(1, 180)}/{R.randint(2015, 2026)}/NĐ-CP')),
 ('mã số doanh nghiệp 10 số', lambda: (lambda c: (f'Giấy chứng nhận đăng ký doanh nghiệp số {c} do Sở Tài chính cấp.', c))(so(10, '03'))),
 ('số giấy chứng nhận đầu tư 12 số', lambda: (lambda c: (f'Giấy chứng nhận đầu tư số {c} cấp lần đầu ngày 12/5/2014.', c))(so(12, '08'))),
 ('tên đường mang tên người', lambda: (lambda c: (f'Nâng cấp tuyến đường {c}, đoạn qua trung tâm thành phố.', c))(R.choice(['Trần Phú', 'Phan Đình Phùng', 'Lê Lợi', 'Nguyễn Trãi', 'Hoàng Văn Thụ']))),
 ('ngày ban hành', lambda: (lambda c: (f'Thực hiện Quyết định ban hành ngày {c} của Ủy ban nhân dân tỉnh.', c))(f'{R.randint(1, 28)}/{R.randint(1, 12)}/{R.randint(2020, 2026)}')),
 ('số tiền', lambda: (lambda c: (f'Tổng kinh phí thực hiện là {c} đồng.', c))(f'{R.randint(1, 999)}.{so(3)}.{so(3)}.000')),
 ('người có chức danh', lambda: (lambda n_: (f'Bổ nhiệm ông {n_} giữ chức Phó Giám đốc Sở Xây dựng.', n_))(ten())),
]
def nap_kho(n):
    b = b''.join(open(f'kho_v4/toan_van_v4.jsonl.xz.phan0{i}', 'rb').read() for i in range(3)); L = lzma.decompress(b).decode('utf-8').split('\n')
    C = [json.loads(l) for l in L if l.strip()]; C = [c for c in C if 800 < len(c['text']) < 12000]; return random.Random(7).sample(C, n)
def doc_lap(tep):
    d = json.load(open(tep, encoding='utf-8')); KHO = nap_kho(len(d['cai']) + len(d['doi_chung'])); N = collections.OrderedDict(); lot = []; k = 0
    def chen(c, cau): D_ = c['text'].split('\n'); vt = len(D_) // 2; return '\n'.join(D_[:vt] + [cau] + D_[vt:])
    for x in d['cai']:
        t = chen(KHO[k], x['cau']); k += 1; a = N.setdefault(x['nhom'], [0, 0, 0]); a[0] += 1; b1 = x['bi_mat'] not in che_kho(t); b2 = x['bi_mat'] not in che_day_du(t); a[1] += b1; a[2] += b2
        if not b2: lot.append({'nhom': x['nhom'], 'dang': x['dang'], 'cau': x['cau'], 'bi_mat': x['bi_mat']})
    g1 = g2 = 0; nham = []
    for x in d['doi_chung']:
        t = chen(KHO[k], x['cau']); k += 1; o1 = che_kho(t); o2 = che_day_du(t); g1 += x['cau'] in o1; g2 += x['cau'] in o2
        if x['cau'] not in o2: nham.append({'dang': x['dang'], 'cau': x['cau'], 'do_lop': 'bộ che kho' if x['cau'] not in o1 else 'lớp bổ sung'})
    def wilson(k_, n_, z=1.96):
        p = k_ / n_; m = (p + z * z / (2 * n_)) / (1 + z * z / n_); h = z * ((p * (1 - p) / n_ + z * z / (4 * n_ * n_)) ** 0.5) / (1 + z * z / n_); return [round(100 * (m - h), 1), round(100 * (m + h), 1)]
    tong = [sum(a[i] for a in N.values()) for i in range(3)]
    [print(f'{n:24s} {a[1]:3d}/{a[0]} → thêm lớp bổ sung {a[2]:3d}/{a[0]}') for n, a in N.items()]
    print(f'TỔNG bộ che kho {tong[1]}/{tong[0]} = {tong[1] / tong[0]:.1%}; thêm lớp bổ sung {tong[2]}/{tong[0]} = {tong[2] / tong[0]:.1%}, khoảng Wilson 95% {wilson(tong[2], tong[0])}')
    print(f'đối chứng còn nguyên: bộ che kho {g1}/{len(d["doi_chung"])}; thêm lớp bổ sung {g2}/{len(d["doi_chung"])}')
    json.dump({'ngay': '2026-12-08', 'nguon_bo_cai': 'một agent AI khác viết, không được đọc mã bộ che (QĐ-19, luật 2)', 'tong': {'cai': tong[0], 'bat_kho': tong[1], 'bat_day_du': tong[2], 'wilson95_day_du': wilson(tong[2], tong[0])},
               'theo_nhom': {n: {'cai': a[0], 'bat_kho': a[1], 'bat_day_du': a[2]} for n, a in N.items()}, 'doi_chung': {'so': len(d['doi_chung']), 'con_nguyen_kho': g1, 'con_nguyen_day_du': g2, 'bi_che_nham': nham}, 'lot': lot},
              open('ket_qua/thu_rang/pii_doc_lap.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
if __name__ == '__main__':
    if '--doc-lap' in sys.argv: doc_lap(sys.argv[sys.argv.index('--doc-lap') + 1]); sys.exit(0)
    MOI = 40; KHO = nap_kho(MOI * (len(DANG) + len(DOI_CHUNG))); KQ = collections.OrderedDict(); k = 0; vd_lot = {}
    for nhom, dang, f in DANG:
        b1 = b2 = 0
        for _ in range(MOI):
            c = KHO[k]; k += 1; cau, mat = f(); D_ = c['text'].split('\n'); vt = R.randint(len(D_) // 4, max(len(D_) // 4, 3 * len(D_) // 4)); t = '\n'.join(D_[:vt] + [cau] + D_[vt:])
            assert mat in t; o1 = che_kho(t); o2 = che_day_du(t); b1 += mat not in o1; b2 += mat not in o2
            if mat in o2 and (nhom, dang) not in vd_lot: vd_lot[(nhom, dang)] = cau
        KQ[f'{nhom} · {dang}'] = {'nhom': nhom, 'cai': MOI, 'bat_kho': b1, 'bat_day_du': b2}
    DC = collections.OrderedDict()
    for dang, f in DOI_CHUNG:
        g1 = g2 = 0
        for _ in range(MOI):
            c = KHO[k]; k += 1; cau, giu = f(); D_ = c['text'].split('\n'); vt = len(D_) // 2; t = '\n'.join(D_[:vt] + [cau] + D_[vt:])
            g1 += cau in che_kho(t); g2 += cau in che_day_du(t)
        DC[dang] = {'cai': MOI, 'con_nguyen_kho': g1, 'con_nguyen_day_du': g2}
    N = collections.OrderedDict()
    for v in KQ.values(): a = N.setdefault(v['nhom'], [0, 0, 0]); a[0] += v['cai']; a[1] += v['bat_kho']; a[2] += v['bat_day_du']
    print(f'{"dạng":58s} bắt được (bộ che kho / thêm lớp bổ sung) trên {MOI}')
    for ten_, v in KQ.items(): print(f'{ten_:58s} {v["bat_kho"]:3d} / {v["bat_day_du"]:3d}')
    print('--- theo nhóm'); [print(f'{n:24s} {a[1]}/{a[0]} = {a[1] / a[0]:.1%}   (thêm lớp bổ sung: {a[2] / a[0]:.1%})') for n, a in N.items()]
    tong = [sum(a[i] for a in N.values()) for i in range(3)]; print(f'TỔNG {tong[1]}/{tong[0]} = {tong[1] / tong[0]:.1%}; thêm lớp bổ sung {tong[2] / tong[0]:.1%}')
    print('--- đối chứng (phải còn nguyên)'); [print(f'{a:36s} {v["con_nguyen_kho"]:3d} / {v["con_nguyen_day_du"]:3d} trên {MOI}') for a, v in DC.items()]
    json.dump({'doi_chung': DC, 'ngay': '2026-12-08', 'moi_dang': MOI, 'tong': {'cai': tong[0], 'bat_kho': tong[1], 'bat_day_du': tong[2]}, 'theo_nhom': {n: {'cai': a[0], 'bat_kho': a[1], 'bat_day_du': a[2]} for n, a in N.items()}, 'theo_dang': KQ,
               'vi_du_lot': {f'{a} · {b}': c for (a, b), c in vd_lot.items()}, 'ghi_chu': 'Giá trị cài vào là giả, sinh ngẫu nhiên có hạt giống. Bắt được = chuỗi bí mật không còn trong văn bản sau khi che.'},
              open('ket_qua/thu_rang/pii_tat_dinh.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
