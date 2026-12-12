"""M11 · Chỉ mục viện dẫn mở rộng (QĐ-20, tuyến mô hình, bước B "tra cứu").
Đo ngày 08/12: 43,2% viện dẫn quy phạm trong văn bản thật của 41 đề không có trong chỉ mục cũ, chủ yếu là luật và văn bản trước 2020.
Chỉ mục cũ dựng từ vanban.chinhphu.vn (văn bản từ 2020). Bản này thêm văn bản quy phạm TRUNG ƯƠNG từ bộ dữ liệu mở
th1nhng0/vietnamese-legal-documents (nguồn vbpl.vn, Bộ Tư pháp; CC BY 4.0), kèm ngày hết hiệu lực để không gợi ý văn bản đã hết hiệu lực tại ngày soạn.

  python3 scripts/m11_chi_muc_mo_rong.py dung <metadata.parquet>   → m11/chi_muc_mo_rong.csv.xz, m11/dong_vien_dan_mo_rong.json, m11/nguon.json
  python3 scripts/m11_chi_muc_mo_rong.py do                         → ket_qua/m11/tra_cuu.json (độ phủ và recall@8, @50 trên 41 đề soạn)

Chỉ mục CHẤM ĐIỂM (m3/chi_muc_kiem_trung_thuc.csv.xz) không đổi, để số liệu cũ vẫn so được. Tệp này chỉ dùng cho tra cứu."""
import sys, os, re, json, csv, lzma, io, hashlib, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.environ.setdefault('VBHC_SOT_BAN', 'v1.1')
import kiem_trung_thuc as k, tra_cuu as T

QP2 = T.QP_MO
LOAI_DUNG = {'Luật', 'Bộ luật', 'Pháp lệnh', 'Nghị định', 'Nghị quyết', 'Thông tư', 'Thông tư liên tịch', 'Quyết định'}
BO_LOAI = {'Bản dịch văn bản', 'Văn bản hợp nhất', 'Văn bản hệ thống hóa'}
TIEN_TO = re.compile(r'^\s*(?:Luật|LUẬT|Bộ luật|BỘ LUẬT|Pháp lệnh|Nghị định|Nghị quyết|Thông tư liên tịch|Thông tư|Quyết định)\s+(?:số\s+)?\S+\s*', re.U)
CHI_MUC = 'm11/chi_muc_mo_rong.csv.xz'; DVD = 'm11/dong_vien_dan_mo_rong.json'

def iso(d):
    m = re.match(r'^(\d{1,2})/(\d{1,2})/(\d{4})$', d or '')
    return f'{m.group(3)}-{int(m.group(2)):02d}-{int(m.group(1)):02d}' if m else ''

def nap(p=CHI_MUC): return T.nap_mo_rong(p)

def vien_dan(text, I2, ngay_vb, kh_ban_than):
    """Mọi viện dẫn quy phạm có năm trong văn bản, có trong chỉ mục mở rộng và ban hành trước văn bản."""
    out = set()
    for m in k.RE_KH.finditer(text):
        so, nam, ky = m.group(1), m.group(2), m.group(3).upper()
        if not nam: continue
        kh = k.chuan(f'{so}/{nam}/{ky}')
        if kh == k.chuan(kh_ban_than or '') or not QP2.match(kh) or kh not in I2: continue
        if I2[kh][0] and I2[kh][0] < ngay_vb: out.add(kh)
    return sorted(out)

def dung(parquet):
    import pyarrow.parquet as pq
    os.makedirs('m11', exist_ok=True)
    I = k.nap_chi_muc(); hang = []
    for kh, ds in I.items():
        for ngay, ty in ds: hang.append({'so_ky_hieu_chuan': kh, 'ngay_ban_hanh': ngay, 'trich_yeu': ty, 'ngay_het_hieu_luc': '', 'tinh_trang_hieu_luc': '', 'loai_van_ban': '', 'co_quan': '', 'nguon': 'vanban.chinhphu.vn'})
    co = set(I); them = 0; n_loai = collections.Counter(); bo_trung = 0; bo_sung_cu = 0
    M = pq.read_table(parquet).to_pylist()
    VB = collections.defaultdict(list)
    for x in M:
        if x['so_ky_hieu'] and x['pham_vi'] in ('Trung ương', 'Toàn quốc') and x['loai_van_ban'] not in BO_LOAI: VB[k.chuan(x['so_ky_hieu'])].append(x)
    for r in hang:   # văn bản đã có trong chỉ mục cũ: lấy thêm loại, cơ quan, ngày hết hiệu lực từ vbpl khi trùng cả số ký hiệu lẫn ngày ban hành
        x = next((x for x in VB.get(r['so_ky_hieu_chuan'], []) if iso(x['ngay_ban_hanh']) == r['ngay_ban_hanh']), None)
        if x:
            bo_sung_cu += 1; r.update(ngay_het_hieu_luc=iso(x['ngay_het_hieu_luc']), tinh_trang_hieu_luc=x['tinh_trang_hieu_luc'] or '',
                                      loai_van_ban=x['loai_van_ban'] if x['loai_van_ban'] in LOAI_DUNG else '', co_quan=x['co_quan_ban_hanh'] or '')
    for x in M:
        if not x['so_ky_hieu'] or x['loai_van_ban'] in BO_LOAI or x['pham_vi'] not in ('Trung ương', 'Toàn quốc'): continue
        kh = k.chuan(x['so_ky_hieu'])
        if not QP2.match(kh) or not iso(x['ngay_ban_hanh']): continue
        if kh in co: bo_trung += 1; continue
        co.add(kh); them += 1; n_loai[x['loai_van_ban']] += 1
        ty = TIEN_TO.sub('', x['title'] or '', count=1).strip() or (x['title'] or '')
        hang.append({'so_ky_hieu_chuan': kh, 'ngay_ban_hanh': iso(x['ngay_ban_hanh']), 'trich_yeu': ty, 'ngay_het_hieu_luc': iso(x['ngay_het_hieu_luc']),
                     'tinh_trang_hieu_luc': x['tinh_trang_hieu_luc'] or '', 'loai_van_ban': x['loai_van_ban'] if x['loai_van_ban'] in LOAI_DUNG else '', 'co_quan': x['co_quan_ban_hanh'] or '', 'nguon': 'vbpl.vn qua th1nhng0/vietnamese-legal-documents'})
    hang.sort(key=lambda r: (r['ngay_ban_hanh'], r['so_ky_hieu_chuan']), reverse=True)
    b = io.StringIO(); w = csv.DictWriter(b, fieldnames=list(hang[0]), lineterminator='\n'); w.writeheader(); w.writerows(hang)
    with lzma.open(CHI_MUC, 'wt', encoding='utf-8', preset=9) as f: f.write(b.getvalue())
    I2 = nap(); SP = dict(json.load(open('m3/chia_tap.json', encoding='utf-8'))['chia_tap'])
    for p in ('m8/chia_tap_dot_b.json', 'm8/chia_tap_dot_c.json'): SP.update(json.load(open(p, encoding='utf-8')))
    out = []
    for l in open(os.environ.get('VBHC_TOAN_VAN', 'data/stage4_v7/corpus.jsonl'), encoding='utf-8'):
        c = json.loads(l)
        if SP.get(c['docid']) != 'train' or not c.get('ngay_ban_hanh'): continue   # chỉ tập huấn luyện: không dùng văn bản thuộc đề
        vd = vien_dan(c['text'], I2, c['ngay_ban_hanh'], c.get('so_ky_hieu_chuan'))
        if vd: out.append({'docid': c['docid'], 'trich_yeu': c['trich_yeu'], 'vien_dan': vd})
    json.dump(out, open(DVD, 'w', encoding='utf-8'), ensure_ascii=False)
    nguon = {'ngay_dung': '2026-12-08', 'bo_du_lieu': 'https://huggingface.co/datasets/th1nhng0/vietnamese-legal-documents', 'giay_phep': 'CC BY 4.0', 'nguon_goc': 'vbpl.vn (Cơ sở dữ liệu quốc gia về văn bản pháp luật, Bộ Tư pháp)',
             'tep': os.path.basename(parquet), 'sha256': hashlib.sha256(open(parquet, 'rb').read()).hexdigest(), 'anh_chup_bo_du_lieu': '23/07/2026 (theo thẻ bộ dữ liệu)',
             'chi_muc_cu': len(I), 'chi_muc_cu_bo_sung_hieu_luc_tu_vbpl': bo_sung_cu, 'them_tu_vbpl': them, 'trung_khoa_bo_qua': bo_trung, 'theo_loai': dict(n_loai), 'tong_khoa': len(I2), 'dong_vien_dan_van_ban': len(out)}
    json.dump(nguon, open('m11/nguon.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print(nguon)

TraCuu2 = T.TraCuuMoRong

def bo_de(de='m3/test_de.jsonl', da='m3/test_dap_an.jsonl'):
    DE = {json.loads(l)['id']: json.loads(l) for l in open(de, encoding='utf-8')}; DA = {json.loads(l)['id']: json.loads(l) for l in open(da, encoding='utf-8')}
    out = []
    for i, d in DE.items():
        if d['nhiem_vu'] != 'T1': continue
        a = DA[i]['dap_an']; m = T.RE_DE.search(d['de']); ngay = f'{m.group(3)}-{int(m.group(2)):02d}-{int(m.group(1)):02d}'
        vang = set()
        for x in k.RE_KH.finditer(a['van_ban_tham_chieu']):
            so, nam, ky = x.group(1), x.group(2), x.group(3).upper()
            if nam:
                kh = k.chuan(f'{so}/{nam}/{ky}')
                if QP2.match(kh) and kh != k.chuan(a.get('so_ky_hieu_chuan') or ''): vang.add(kh)
        out.append((i, m.group(4), ngay, vang))
    return out

def do():
    I2 = nap(); Icu = set(k.nap_chi_muc())
    he = {'cũ: chỉ mục 2020+, đồng viện dẫn cũ': T.TraCuu(dong_vien_dan='m8/dong_vien_dan_c.json'),
          'mở rộng, không lọc hiệu lực': TraCuu2(loc_hieu_luc=False),
          'mở rộng, lọc hiệu lực tại ngày soạn': TraCuu2(loc_hieu_luc=True)}
    kq = {'ngay': '2026-12-08', 'ghi_chu': 'Vàng = mọi viện dẫn quy phạm có năm trong văn bản thật (kể cả luật, văn bản trước 2020), trừ chính văn bản. Bảng đồng viện dẫn chỉ dựng từ tập huấn luyện.'}
    for ten_bo, (de, da) in {'41 đề soạn (m3)': ('m3/test_de.jsonl', 'm3/test_dap_an.jsonl'), '20 văn bản mới nhất (m9)': ('m9/de_moi.jsonl', 'm9/dap_an_moi.jsonl')}.items():
        if not os.path.exists(da): print('bỏ', ten_bo, ': không có', da); continue
        D = bo_de(de, da); vang = sum(len(v) for *_, v in D); r0 = {'so_de': len(D), 'vien_dan_vang': vang,
              'do_phu_chi_muc_cu': round(100 * sum(len(v & Icu) for *_, v in D) / max(1, vang), 1), 'do_phu_chi_muc_mo_rong': round(100 * sum(len(v & set(I2)) for *_, v in D) / max(1, vang), 1), 'he': {}}
        for ten, tc in he.items():
            r = {}
            for kk in (8, 50):
                lay = [{x[0] for x in tc.tim(q, ngay, kk)} for _, q, ngay, v in D]; trung = sum(len(v & l) for (*_, v), l in zip(D, lay))
                r[f'recall@{kk}'] = round(100 * trung / max(1, vang), 1); r[f'precision@{kk}'] = round(100 * trung / max(1, sum(len(l) for l in lay)), 1)
            r0['he'][ten] = r
        r0['vang_het_hieu_luc_tai_ngay_soan'] = [(i, kh, I2[kh][2]) for i, _, ngay, v in D for kh in v if kh in I2 and I2[kh][2] and I2[kh][2] <= ngay]
        kq[ten_bo] = r0; print(ten_bo, json.dumps({x: r0[x] for x in r0 if x != 'vang_het_hieu_luc_tai_ngay_soan'}, ensure_ascii=False))
    os.makedirs('ket_qua/m11', exist_ok=True); json.dump(kq, open('ket_qua/m11/tra_cuu.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

if __name__ == '__main__':
    if sys.argv[1] == 'dung': dung(sys.argv[2])
    elif sys.argv[1] == 'do': do()
