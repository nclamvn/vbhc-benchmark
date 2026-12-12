"""QĐ-47 · đo hai việc nhỏ của ô Từ văn bản cũ, cổng đặt trước trong DECISIONS.md (QĐ-47). Không dùng mô hình.
  python3 scripts/qd47_do.py chup   → chụp bản nháp và cờ của mã hiện hành trên 150 cặp m12 (mốc cho G5), ghi /tmp/qd47_moc.json
  python3 scripts/qd47_do.py do     → G1–G7, ghi ket_qua/qd47/ket_qua.json (chỉ số đếm, không chép văn bản kho v7)
  python3 scripts/qd47_do.py vong2  → vòng 2 trên mẫu mới (QĐ-48), ghi ket_qua/qd47/vong2.json
Cần kho v7 cục bộ (data/stage4_v7/corpus.jsonl) như scripts/do_cong_rong.py."""
import json, os, re, sys, random, statistics, collections
GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(GOC); sys.path.insert(0, os.path.join(GOC, 'ban_soan_thao')); sys.path.insert(1, os.path.join(GOC, 'scripts'))
import loi, do_cong_rong as C, tra_cuu as T, importlib
# Cờ dữ kiện việc cũ đã gỡ khỏi sản phẩm sau khi trượt vòng 2 (QĐ-48). Bản đã đo được giữ ở scripts/qd47_van_ban_cu_vong2.py để tái lập.
VC = importlib.import_module('qd47_van_ban_cu_vong2')

MOC = '/tmp/qd47_moc.json'; RA = 'ket_qua/qd47/ket_qua.json'
NGUONG = {'G1': .95, 'G2': .70, 'G3': .80, 'G4': 2, 'G7_tru': .05}
MOI = ('so_lieu_cu', 'nguoi_cu')   # mã của cờ mới
def chuan(x): return re.sub(r'\s+', ' ', x or '').strip().lower()

def cap_m12():
    """150 cặp m12: (id, loại, số ký hiệu, ngày iso, trích yếu, văn bản cũ, văn bản thật). Văn bản cũ chọn đúng như do_cong_rong."""
    os.environ['VBHC_DE'] = 'm12/de.jsonl'; os.environ['VBHC_DA'] = 'm12/dap_an.jsonl'
    K = C.van_ban_cu(); out = []
    for i, de, a in C.bo_de():
        f = C.truong(de); cu = C.gan_nhat(K, a, f, a.get('_docid'))
        if not cu: continue
        m = re.search(r'ngày (\d+) tháng (\d+) năm (\d{4})', f['ngay']); ngay = f'{m.group(3)}-{int(m.group(2)):02d}-{int(m.group(1)):02d}'
        out.append((i, a['loai_van_ban'], f['so'], ngay, f['ty'], cu, a['van_ban_tham_chieu']))
    return out

def chay(lo, c):
    i, loai, so, ngay, ty, cu, that = c
    return VC.chuyen(lo, cu, loai, so, ngay, ty)

def than_truoc_noi_nhan(b):
    k = re.search(r'^\s*N[ơo]i\s+nh[ậa]n', b, re.M); return b[:k.start()] if k else b

GIA_SO, GIA_NG = 'với tổng kinh phí 1.234,5 tỷ đồng', 'do ông Trần Văn Khải chủ trì'
def cai_gia(cu):
    """Cài một câu chứa số liệu giả và tên người giả vào giữa thân bài (trước Nơi nhận)."""
    t = than_truoc_noi_nhan(cu); p = len(t) * 2 // 3; p = cu.find('\n', p) if cu.find('\n', p) > 0 else p
    return cu[:p] + f'\nGiao các đơn vị triển khai {GIA_SO}, {GIA_NG}.\n' + cu[p:]

# G3 dùng bộ dò độc lập do thành viên C của hội đồng viết (không phải regex của cờ), chỉ giữ số liệu có đơn vị và tên người.
RE_SO_C = re.compile(r'(?<![\w/.,])\d[\d.,]*\s*(?:%|ha|km|tấn|người|hộ|tỷ|triệu|nghìn|MW|kWh|m2|m²)(?![\w])')
RE_NG_C = re.compile(r'(?<!\w)(?:ông|bà|đồng chí|Ông|Bà|Đồng chí|Thủ tướng|Phó Thủ tướng|Bộ trưởng|Thứ trưởng|Chủ tịch|Phó Chủ tịch|Giám đốc|Phó Giám đốc)\s+((?:[A-ZĐÀ-Ỹ][a-zà-ỹđ]+\s+){1,3}[A-ZĐÀ-Ỹ][a-zà-ỹđ]+)')
def du_kien_c(bai, ty):
    pd = loi.tach_phan_dau(bai); t = bai[len(pd['dau_tho']):] if pd else bai; t = than_truoc_noi_nhan(t); ty = chuan(ty)
    return [x for x in [m.group(0) for m in RE_SO_C.finditer(t)] + [m.group(1) for m in RE_NG_C.finditer(t)] if chuan(x) not in ty]

def co_trung(o, that):
    """Đối tượng cờ có trong văn bản thật không (người soạn thật giữ nguyên thì cờ là thừa)."""
    o = chuan(o); th = chuan(that)
    so = re.match(r'[\d.,]+', o)
    return (so.group(0) in th) if so else (o in th)

def cap_vong2():
    """Mẫu vòng 2 (QĐ-48): 150 đích mới từ kho v7, hạt giống 20261211; 75 cấp tỉnh hoặc dưới tỉnh, 75 trung ương (VPCP, TTg không quá 25).
    Bốn loại cũ, từ 01/01/2021, ngoài m12 và đề test m3. Văn bản cũ: cùng loại, cùng mã cơ quan, ban hành trước, trích yếu gần nhất."""
    bo = {json.loads(l)['docid'] for l in open('m12/dap_an.jsonl', encoding='utf-8')} | {json.loads(l).get('docid') for l in open('m3/test_dap_an.jsonl', encoding='utf-8')}
    K = collections.defaultdict(list); ung = []
    for l in open('data/stage4_v7/corpus.jsonl', encoding='utf-8'):
        c = json.loads(l)
        if not (c.get('ngay_ban_hanh') and c.get('text')): continue
        K[(c['loai_van_ban'], c.get('co_quan_ky_hieu') or '')].append(c)
        if (c['loai_van_ban'] in loi.LOAI_SOAN and c['ngay_ban_hanh'] >= '2021-01-01' and c['docid'] not in bo
                and re.fullmatch(r'\d+[a-z]?/\S+', c.get('so_ky_hieu_chuan') or '')): ung.append(c)
    random.Random(20261211).shuffle(ung); out = []; dem = collections.Counter()
    for d in ung:
        tw = d.get('cap') == 'Trung ương'; nhom = 'tw' if tw else 'tinh'; vp = (d.get('co_quan_ky_hieu') or '') in ('VPCP', 'TTg')
        if dem[nhom] >= 75 or (vp and dem['vp'] >= 25): continue
        ds = [x for x in K[(d['loai_van_ban'], d.get('co_quan_ky_hieu') or '')] if x['ngay_ban_hanh'] < d['ngay_ban_hanh'] and x['docid'] != d['docid']]
        if not ds: continue
        q = set(T.am(d['trich_yeu'])); cu = max(ds, key=lambda x: (len(q & set(T.am(x['trich_yeu']))) / (1 + len(T.am(x['trich_yeu'])) ** .5), x['ngay_ban_hanh']))
        if len(cu['text']) > 200_000: dem['bo_qua_dai'] += 1; continue   # ô Từ văn bản cũ từ chối văn bản trên 200.000 ký tự (sửa sau lần chạy hỏng đầu, chưa tính số nào)
        dem[nhom] += 1; dem['vp'] += vp
        out.append((d['docid'], d['loai_van_ban'], d['so_ky_hieu_chuan'], d['ngay_ban_hanh'], re.sub(r'^V/v\s*', '', d['trich_yeu']), cu['text'], d['text']))
        if dem['tw'] >= 75 and dem['tinh'] >= 75: break
    return out, dict(dem)

def moc_cu():
    """Mã ở commit 62a0230 (chưa có cờ mới), nạp thành mô-đun riêng để làm mốc G5 cho vòng 2."""
    import subprocess, importlib.util
    src = subprocess.run(['git', 'show', '62a0230:ban_soan_thao/van_ban_cu.py'], capture_output=True, text=True, check=True).stdout
    f = '/tmp/van_ban_cu_62a0230.py'; open(f, 'w', encoding='utf-8').write(src)
    sp = importlib.util.spec_from_file_location('van_ban_cu_62a0230', f); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m

def do_g1_g5(lo, P=None, moc=None):
    if P is None: P = cap_m12(); moc = json.load(open(MOC)) if os.path.exists(MOC) else None
    g1 = g5_bn = g5_co = 0; huu = tong = huu_vc = tong_vc = 0; can = phu = 0; so_moi = []
    for c in P:
        i, loai, so, ngay, ty, cu, that = c
        kq = chay(lo, c); moi = [x for x in kq['co'] if x['ma'] in MOI]; cu_co = [x for x in kq['co'] if x['ma'] not in MOI]
        if moc:
            g5_bn += kq['ban_nhap'] == moc[i]['ban_nhap']
            g5_co += [(x['ma'], x['doi_tuong']) for x in cu_co] == [tuple(x) for x in moc[i]['co']]
        so_moi.append(len(moi))
        for x in moi: tong += 1; huu += not co_trung(x['doi_tuong'], that)
        for x in kq['co']:
            if x['ma'] == 'viec_cu': tong_vc += 1; huu_vc += not co_trung(x['doi_tuong'], that)
        # G3: văn bản cũ có dữ kiện (số liệu có đơn vị hoặc tên người) ở thân bài mà văn bản thật không có
        dk = du_kien_c(kq['ban_nhap'], ty)
        if any(not co_trung(o, that) for o in dk): can += 1; phu += bool(moi)
        kg = VC.chuyen(lo, cai_gia(cu), loai, so, ngay, ty)
        dt = ' | '.join(x['doi_tuong'] + ' ' + x.get('giai_thich', '') for x in kg['co'] if x['ma'] in MOI)
        g1 += ('1.234,5 tỷ đồng' in dt or '1.234,5' in dt) and 'Trần Văn Khải' in dt
    n = len(P)
    return {'so_cap': n, 'G1_ty_le': round(g1 / n, 4), 'G2_huu_ich': round(huu / max(1, tong), 4), 'G2_so_co_moi': tong,
            'G3_phu': round(phu / max(1, can), 4), 'G3_so_van_ban_can': can, 'G4_trung_vi_co_moi': statistics.median(so_moi),
            'G4_phan_bo': dict(sorted(collections.Counter(so_moi).items())),
            'G5_ban_nhap_trung': f'{g5_bn}/{n}' if moc else 'chưa chụp mốc', 'G5_co_cu_trung': f'{g5_co}/{n}' if moc else 'chưa chụp mốc',
            'bao_kem_viec_cu_huu_ich': round(huu_vc / max(1, tong_vc), 4), 'bao_kem_viec_cu_so_co': tong_vc}

def do_g6_g7(lo):
    """Mỗi loại tối đa 60 đích; văn bản cũ = cùng loại, cùng mã cơ quan, trước, trích yếu gần nhất (không phải chính nó)."""
    K = collections.defaultdict(list)
    for l in open('data/stage4_v7/corpus.jsonl', encoding='utf-8'):
        c = json.loads(l)
        if c.get('ngay_ban_hanh') and c.get('text'): K[(c['loai_van_ban'], c.get('co_quan_ky_hieu') or '')].append(c)
    kq = {}
    for loai in ('Công văn', 'Thông báo', 'Quyết định (cá biệt)', 'Công điện', 'Kế hoạch', 'Báo cáo', 'Chỉ thị'):
        ung = [(k, c) for k, ds in K.items() if k[0] == loai for c in ds if c['ngay_ban_hanh'] >= '2020-06-01' and re.fullmatch(r'\d+[a-z]?/\S+', c.get('so_ky_hieu_chuan') or '')]
        random.Random(20261210).shuffle(ung); n = du = loi_chay = tu_choi = 0
        for k, d in ung:
            ds = [x for x in K[k] if x['ngay_ban_hanh'] < d['ngay_ban_hanh'] and x['docid'] != d['docid']]
            if not ds: continue
            q = set(T.am(d['trich_yeu'])); cu = max(ds, key=lambda x: (len(q & set(T.am(x['trich_yeu']))) / (1 + len(T.am(x['trich_yeu'])) ** .5), x['ngay_ban_hanh']))
            n += 1
            try:
                r = VC.chuyen(lo, cu['text'], loai, d['so_ky_hieu_chuan'], d['ngay_ban_hanh'], re.sub(r'^V/v\s*', '', d['trich_yeu']))
                du += {'số, ký hiệu', 'ngày tháng', 'trích yếu'} <= set(r['da_thay'])
            except loi.TuChoi: tu_choi += 1
            except Exception: loi_chay += 1
            if n >= 60: break
        kq[loai] = {'so_dich': n, 'thay_du_ba': du, 'ty_le': round(du / max(1, n), 4), 'tu_choi': tu_choi, 'loi_chay': loi_chay}
    return kq

if __name__ == '__main__':
    lo = loi.Loi(); viec = sys.argv[1] if len(sys.argv) > 1 else 'do'
    if viec == 'vong2':
        P, dem = cap_vong2(); M0 = moc_cu(); moc = {}
        for c in P:
            k0 = M0.chuyen(lo, c[5], c[1], c[2], c[3], c[4]); moc[c[0]] = {'ban_nhap': k0['ban_nhap'], 'co': [(x['ma'], x['doi_tuong']) for x in k0['co']]}
        A = do_g1_g5(lo, P, moc); A['mau'] = dem
        cong = {'G1': A['G1_ty_le'] >= NGUONG['G1'], 'G2': A['G2_huu_ich'] >= NGUONG['G2'], 'G3': A['G3_phu'] >= NGUONG['G3'], 'G4': A['G4_trung_vi_co_moi'] <= NGUONG['G4'],
                'G5': A['G5_ban_nhap_trung'] == A['G5_co_cu_trung'] == f"{A['so_cap']}/{A['so_cap']}"}
        json.dump({'nguong': NGUONG, 'vong': 2, 'co_viec_cu': A, 'cong': cong}, open('ket_qua/qd47/vong2.json', 'w'), ensure_ascii=False, indent=1)
        print(json.dumps({'co_viec_cu': A, 'cong': cong}, ensure_ascii=False, indent=1)); sys.exit()
    if viec == 'chup':
        M = {}
        for c in cap_m12():
            kq = chay(lo, c); M[c[0]] = {'ban_nhap': kq['ban_nhap'], 'co': [(x['ma'], x['doi_tuong']) for x in kq['co']]}
        json.dump(M, open(MOC, 'w'), ensure_ascii=False); print('chụp', len(M), 'cặp →', MOC); sys.exit()
    A = do_g1_g5(lo); B = do_g6_g7(lo)
    cu4 = min(B[x]['ty_le'] for x in ('Công văn', 'Thông báo', 'Quyết định (cá biệt)', 'Công điện'))
    cong = {'G1': A['G1_ty_le'] >= NGUONG['G1'], 'G2': A['G2_huu_ich'] >= NGUONG['G2'], 'G3': A['G3_phu'] >= NGUONG['G3'], 'G4': A['G4_trung_vi_co_moi'] <= NGUONG['G4'],
            'G5': A['G5_ban_nhap_trung'] == A['G5_co_cu_trung'] == f"{A['so_cap']}/{A['so_cap']}",
            'G6': all(B[x]['loi_chay'] == 0 for x in B), 'G7': {x: B[x]['ty_le'] >= cu4 - NGUONG['G7_tru'] for x in ('Kế hoạch', 'Báo cáo', 'Chỉ thị')}}
    os.makedirs(os.path.dirname(RA), exist_ok=True)
    json.dump({'nguong': NGUONG, 'co_viec_cu': A, 'loai_moi': B, 'san_bon_loai_cu': cu4, 'cong': cong}, open(RA, 'w'), ensure_ascii=False, indent=1)
    print(json.dumps({'co_viec_cu': A, 'loai_moi': B, 'cong': cong}, ensure_ascii=False, indent=1))
