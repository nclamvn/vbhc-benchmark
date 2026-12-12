"""Thước đo CÔNG RÒNG (QĐ-20, tuyến mô hình, bước A).
Công ròng = (số từ người dùng phải gõ ở đầu vào + số từ của văn bản thật mà bản khởi đầu không có, tức phải tự gõ thêm) / số từ văn bản thật.
Số từ phải XOÁ khỏi bản khởi đầu ghi riêng, không gộp, vì xoá rẻ hơn gõ nhưng chưa có số đo nào cho biết rẻ hơn bao nhiêu.
Thước cũ (1 − tỷ lệ giống nhau) thưởng cho việc chép đáp án vào đầu vào; thước này tính cả công gõ đầu vào.

So ba cách bắt đầu trên các đề soạn của bộ đề (bỏ đề có văn bản thật quá ngắn):
  1. Bản nháp VBHC v1 8B, giao thức 2.1 (tệp đã công bố). Người dùng gõ 5 trường.
  2. Đối chứng dán khuôn, KHÔNG mô hình: 5 trường đặt vào khung thể thức NĐ 30 cố định, phần nội dung để trống. Người dùng gõ 5 trường.
  3. Đối chứng văn bản cũ: văn bản cùng loại, cùng cơ quan, ban hành trước, trích yếu gần nhất trong tập huấn luyện. Người dùng không gõ gì, chỉ chọn.
Mô hình phải thắng cả hai đối chứng thì mới có ích.
  python3 scripts/do_cong_rong.py [tệp bản nháp 2.1 ...] → ket_qua/cong_rong.json
  Bộ đề khác: VBHC_DE=m12/de.jsonl VBHC_DA=m12/dap_an.jsonl VBHC_CONG_RONG_RA=ket_qua/m12/cong_rong.json"""
import json, re, sys, os, difflib, statistics, collections, random, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import tra_cuu as T
TU = lambda s: re.findall(r'\S+', s or '')
def cong(dau_vao_tu, khoi_dau, that):
    a, b = TU(khoi_dau), TU(that)
    khop = sum(m.size for m in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks())
    return {'go_dau_vao': dau_vao_tu, 'go_them': len(b) - khop, 'xoa': len(a) - khop, 'tu_that': len(b), 'cong_rong': (dau_vao_tu + len(b) - khop) / len(b)}
RE_TR = {'loai': r'văn bản loại "([^"]+)"', 'cq': r'Cơ quan ban hành: (.*)', 'so': r'Số, ký hiệu: (.*)', 'ngay': r'Ngày ban hành: (.*)', 'ty': r'Trích yếu nội dung: (.*)'}
def truong(de): return {k: (re.search(p, de).group(1).strip() if re.search(p, de) else '') for k, p in RE_TR.items()}
def khuon(f):
    loai = re.sub(r'\s*\(cá biệt\)', '', f['loai'])
    dau = f['loai'] in ('Công văn',)
    return '\n'.join([f['cq'].upper(), 'CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM', 'Độc lập - Tự do - Hạnh phúc', f"Số: {f['so']}", f"…, {f['ngay']}",
                      *( [f"V/v {f['ty']}", 'Kính gửi: …'] if dau else [loai.upper(), f['ty']] ), '…', 'Nơi nhận:', '- Như trên;', '- Lưu: VT.', 'NGƯỜI KÝ'])
def bo_de():
    DE = {json.loads(l)['id']: json.loads(l) for l in open(os.environ.get('VBHC_DE', 'm3/test_de.jsonl'), encoding='utf-8')}; DA = {json.loads(l)['id']: json.loads(l) for l in open(os.environ.get('VBHC_DA', 'm3/test_dap_an.jsonl'), encoding='utf-8')}
    return [(i, d['de'], dict(DA[i]['dap_an'], _docid=DA[i].get('docid'))) for i, d in DE.items() if d['nhiem_vu'] == 'T1' and len(TU(DA[i]['dap_an']['van_ban_tham_chieu'])) >= 80]
CQ_CUA = {}   # docid → mã cơ quan trong kho (co_quan_ky_hieu)
def van_ban_cu():
    SP = dict(json.load(open('m3/chia_tap.json', encoding='utf-8'))['chia_tap'])
    for p in ('m8/chia_tap_dot_b.json', 'm8/chia_tap_dot_c.json'): SP.update(json.load(open(p, encoding='utf-8')))
    K = collections.defaultdict(list)
    for l in open('data/stage4_v7/corpus.jsonl', encoding='utf-8'):
        c = json.loads(l); CQ_CUA[c['docid']] = c.get('co_quan_ky_hieu') or ''
        if SP.get(c['docid']) == 'train' and c.get('ngay_ban_hanh'): K[(c['loai_van_ban'], c.get('co_quan_ky_hieu') or '')].append((c['ngay_ban_hanh'], T.am(c['trich_yeu']), c['text']))
    return K
def gan_nhat(K, a, f, docid=None):
    # 08/12/2026: lấy mã cơ quan từ kho theo docid. Bản trước cắt phần sau dấu gạch của số ký hiệu, đúng với "145/TB-UBND" nhưng sai với công văn
    # ("1721/VPCP-KTTH": cơ quan đứng trước dấu gạch), nên mọi đề công văn bị loại khỏi đối chứng này.
    if docid and docid in CQ_CUA: cq = CQ_CUA[docid]
    else: m = re.search(r'-(\S+)$', a.get('so_ky_hieu_chuan') or f['so'] or ''); cq = m.group(1) if m else ''
    ds = [x for x in K.get((a['loai_van_ban'], cq), []) if x[0] < a['ngay_ban_hanh']]
    if not ds: return None
    q = set(T.am(f['ty'])); return max(ds, key=lambda x: (len(q & set(x[1])) / (1 + math.sqrt(len(x[1]))), x[0]))[2]
def khoang(xs, n=2000):
    r = random.Random(0); m = [statistics.mean(r.choices(xs, k=len(xs))) for _ in range(n)]; m.sort(); return [round(m[int(.05 * n)], 3), round(m[int(.95 * n)], 3)]
if __name__ == '__main__':
    tep = sys.argv[1:] or ['ket_qua/m7b/p21_qwen3_8b_tinh_chinh_v6.jsonl']
    D = bo_de(); K = van_ban_cu(); KQ = {'so_de': len(D), 'cach_tinh': __doc__.split('\n')[1], 'he': {}}; theo = collections.defaultdict(dict)
    for i, de, a in D:
        f = truong(de); go = sum(len(TU(f[k])) for k in ('cq', 'so', 'ngay', 'ty')); that = a['van_ban_tham_chieu']
        theo[i]['dán khuôn (không mô hình)'] = cong(go, khuon(f), that)
        cu = gan_nhat(K, a, f, a.get('_docid'))
        if cu: theo[i]['văn bản cũ gần nhất'] = cong(0, cu, that)
    for p in tep:
        TL = {json.loads(l)['id']: json.loads(l)['tra_loi'] for l in open(p, encoding='utf-8')}
        for i, de, a in D:
            if i in TL: f = truong(de); theo[i][os.path.basename(p)] = cong(sum(len(TU(f[k])) for k in ('cq', 'so', 'ngay', 'ty')), TL[i], a['van_ban_tham_chieu'])
    ten_he = sorted({h for v in theo.values() for h in v})
    chung = [i for i in theo if all(h in theo[i] for h in ten_he)]   # chỉ so trên đề mà mọi cách đều có
    for h in ten_he:
        xs = [theo[i][h]['cong_rong'] for i in chung]
        KQ['he'][h] = {'cong_rong_tb': round(statistics.mean(xs), 3), 'khoang_90': khoang(xs), 'go_dau_vao_tb': round(statistics.mean(theo[i][h]['go_dau_vao'] for i in chung), 1),
                       'go_them_tb': round(statistics.mean(theo[i][h]['go_them'] for i in chung), 1), 'xoa_tb': round(statistics.mean(theo[i][h]['xoa'] for i in chung), 1)}
    goc = [h for h in ten_he if h.endswith('.jsonl')]
    for h in goc:
        for dc in ('dán khuôn (không mô hình)', 'văn bản cũ gần nhất'):
            cap = [i for i in theo if dc in theo[i] and h in theo[i]]   # mỗi cặp so trên mọi đề có cả hai (văn bản cũ chỉ có khi tập huấn luyện có văn bản cùng loại, cùng cơ quan, ban hành trước)
            d = [theo[i][dc]['cong_rong'] - theo[i][h]['cong_rong'] for i in cap]
            KQ['he'][h][f'hơn {dc} (ghép cặp)'] = {'so_de': len(cap), 'chenh_tb': round(statistics.mean(d), 3), 'khoang_90': khoang(d), 'so_de_hon': sum(x > 0 for x in d)}
    KQ['so_de_so_sanh'] = len(chung); KQ['theo_de'] = {i: theo[i] for i in chung}
    json.dump(KQ, open(os.environ.get('VBHC_CONG_RONG_RA', 'ket_qua/cong_rong.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in KQ.items() if k != 'theo_de'}, ensure_ascii=False, indent=1))
