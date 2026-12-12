"""v8 bước B · Dựng tập huấn luyện v8 từ ghi chép ngược đã qua cổng (QĐ-37, docs/v8_ke_hoach.md).

  python3 scripts/v8/du_lieu_v8.py [--vao v8/ghi_chep.jsonl] [--ra v8]   → v8/train.jsonl, v8/valid.jsonl, v8/thong_ke.json

Mỗi ví dụ dùng ĐÚNG lời yêu cầu lúc chạy thật: đề T1 + tư liệu tra cứu (như v6: 70% có văn bản cần dẫn trộn nhiễu, 30% tra cứu thật)
+ khối ý chỉ đạo (loi.them_y_chi_dao). Đích là văn bản thật, đã:
  1. bỏ rác bản quét ở phần đầu (van_ban_cu.don_rac) và dòng "Cơ quan:" của chữ ký số;
  2. che viện dẫn không có trong tư liệu, che họ tên (như v6);
  3. MỚI: thay bằng "…" mọi ngày tháng, số liệu trong phần thân mà đầu vào (đề + ý chỉ đạo) không có, cùng luật với cờ "Máy tự thêm".
     Mô hình học: không có trong ghi chép thì để trống, không bịa (thay cho DPO nếu đủ).
Nhiễu kiểu RAFT: 15% ví dụ có thêm một dòng ghi chép của văn bản khác cùng loại, đích không đổi (học bỏ qua ý không thuộc văn bản này).
Ôn kỹ năng cũ: toàn bộ T2, T3, T4 của tập v6 và một phần T1 không ý chỉ đạo của v6 (≈25% tập)."""
import json, os, re, sys, random, collections, hashlib, argparse
G = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); os.chdir(G)
sys.path.insert(0, os.path.join(G, 'scripts')); sys.path.insert(0, os.path.join(G, 'ban_soan_thao')); sys.path.insert(0, os.path.join(G, 'scripts', 'v8'))
import ghi_chep_nguoc as GN
import loi as L, van_ban_cu as VC
import m7_du_lieu_v5 as v5, m7b_du_lieu_v6 as v6   # không nhập m6_du_lieu_v4: tệp đó chạy và ghi đè m6b/ ngay khi nhập
rng = random.Random(20261209)
HE = 'Bạn là trợ lý soạn thảo và rà soát văn bản hành chính Việt Nam theo Nghị định 30/2020/NĐ-CP.'
def bo_co_quan(t):   # như m6_du_lieu_v4.bo_co_quan: bỏ dòng "Cơ quan: …" (vết chữ ký số) trong 4 dòng đầu
    d = t.split('\n'); k = [i for i, x in enumerate(d[:4]) if re.match(r'\s*C[ơo] quan\s*:', x)]
    return '\n'.join(x for i, x in enumerate(d) if i not in k)
def co_quan(c): return c.get('co_quan_ten') or {'VPCP': 'Văn phòng Chính phủ', 'TTg': 'Thủ tướng Chính phủ'}.get(c['co_quan_ky_hieu'], c['co_quan_ky_hieu'])
def de_T1(c):   # cùng khuôn với scripts/m3_dung_bo.py
    y, m, d = c['ngay_ban_hanh'].split('-')
    return (f'Soạn hoàn chỉnh một văn bản loại "{c["loai_van_ban"]}" đúng thể thức Nghị định 30/2020/NĐ-CP với thông tin sau:\n- Cơ quan ban hành: {co_quan(c)}\n- Số, ký hiệu: {c["so_ky_hieu_chuan"]}\n'
            f'- Ngày ban hành: ngày {d} tháng {m if int(m) < 3 else int(m)} năm {y}\n- Trích yếu nội dung: {c["trich_yeu"]}\nViết đủ các thành phần thể thức và phần nội dung phù hợp với trích yếu. Chỉ trả về văn bản.')

RE_SO_VB = re.compile(r'\bsố\s+\S*\d\S*\s*$|\d+[-/][A-ZĐ][\w/-]*\s*$')   # ngày của một văn bản được viện dẫn (kể cả số kiểu 491-BC/TU)
def che_tu_them(t, dau_vao, ngay):
    """Thay bằng "…" ngày tháng và số liệu trong phần thân không có trong đầu vào. Cùng luật với L.kiem_noi_dung (khong_co_trong_dau_vao):
    ngày của viện dẫn (đứng sau số ký hiệu, tên luật, hoặc trong dòng Căn cứ) thì giữ: đó là việc của tư liệu tra cứu. Trả về (văn bản, số chỗ che)."""
    dv = re.sub(r'\s+', ' ', dau_vao); dv_ngay = {L._iso_ngay(m) for m in L.RE_NGAY_ND.finditer(dv)} | {ngay}
    dau = (L.tach_phan_dau(t) or {}).get('dau_tho', ''); than = t[len(dau):] if t.startswith(dau) else t
    n = [0]
    def ngay_f(m):
        iso = L._iso_ngay(m); truoc = than[max(0, m.start() - 70):m.start()]; dong = than[than.rfind('\n', 0, m.start()) + 1:m.start()]
        vien_dan = L.KT.RE_KH.search(truoc) or RE_SO_VB.search(truoc[-40:]) or re.search(r'\bLuật\b|Bộ luật|Pháp lệnh|Hiến pháp', truoc) or dong.lstrip().startswith('Căn cứ')
        if iso and iso not in dv_ngay and not vien_dan: n[0] += 1; return 'ngày … tháng … năm …' if m.group(0).lower().startswith('ngày') else '…/…/…'
        return m.group(0)
    than = L.RE_NGAY_ND.sub(ngay_f, than)
    def so_f(m):
        if m.group(1) not in dv: n[0] += 1; return '… ' + m.group(2)
        return m.group(0)
    than = L.RE_SO_LIEU.sub(so_f, than)
    return dau + than, n[0]

def mot_vi_du(c, gc, nhieu, dem):
    de = de_T1(c); kh = c['so_ky_hieu_chuan']
    dich = bo_co_quan(VC.don_rac(c['text'])[0].strip())
    dap = rng.random() < 0.7; dem['co_dap_an_trong_tu_lieu' if dap else 'tra_cuu_that'] += 1
    u, cho = v6.tu_lieu(de, dich, kh, dap)
    giu = set(re.findall(r'Thủ tướng Chính phủ: ([^.]+)\.', u))
    t, a = v5.che_ngoai_danh_sach(dich, cho, kh); t, b = v5.lam_sach(t, giu); dem.update(a); dem.update(b)
    ycd = gc
    if nhieu: ycd = gc.rstrip() + '\n' + nhieu; dem['nhieu_raft'] += 1
    ycd = L.chuan_y_chi_dao(ycd); u = L.them_y_chi_dao(u, ycd)
    t, k = che_tu_them(t, de + '\n' + ycd, c['ngay_ban_hanh']); dem['che_tu_them'] += k; dem['vi_du_co_che_tu_them'] += bool(k)
    return {'messages': [{'role': 'system', 'content': HE}, {'role': 'user', 'content': u}, {'role': 'assistant', 'content': t}]}

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--vao', default='v8/ghi_chep.jsonl'); ap.add_argument('--ra', default='v8')
    ap.add_argument('--toi_da_token', type=int, default=4096); a = ap.parse_args()
    K = {c['docid']: c for c in GN.kho()}; R = [json.loads(l) for l in open(a.vao, encoding='utf-8')]
    dong = collections.defaultdict(list)   # dòng ghi chép theo loại, để làm nhiễu
    for r in R: dong[r['loai']] += [(r['docid'], x.strip()) for x in r['ghi_chep'].split('\n') if len(x.strip()) > 25]
    TK = {}; out = {'train': [], 'valid': []}; dem = {'train': collections.Counter(), 'valid': collections.Counter()}
    for r in R:
        s = 'valid' if int(hashlib.sha1(r['docid'].encode()).hexdigest(), 16) % 100 < 4 else 'train'
        nh = ''
        if rng.random() < 0.15:
            ung = [x for d, x in dong[r['loai']] if d != r['docid']]
            if ung: nh = rng.choice(ung)
        out[s].append(dict(mot_vi_du(K[r['docid']], r['ghi_chep'], nh, dem[s]), _docid=r['docid'], _muc=r['muc']))
    from transformers import AutoTokenizer
    TOK = AutoTokenizer.from_pretrained(os.environ.get('VBHC_TOKENIZER', '/home/claude/m4/qwen25_05b'))
    so_tok = lambda r: len(TOK(TOK.apply_chat_template(r['messages'], tokenize=False))['input_ids'])
    import lzma   # bài ôn đọc từ bản nén đã che (QĐ-25), không đọc bản giải nén cục bộ có thể cũ
    cu = {'train': [json.loads(l) for l in lzma.open('m7b/train.jsonl.xz', 'rt', encoding='utf-8')], 'valid': [json.loads(l) for l in open('m7b/valid.jsonl', encoding='utf-8')]}
    os.makedirs(a.ra, exist_ok=True)
    for s in ('train', 'valid'):
        X = out[s]; n0 = len(X); L_tok = [so_tok(r) for r in X]; X = [r for r, n in zip(X, L_tok) if n <= a.toi_da_token]
        dem[s]['bo_qua_qua_dai'] = n0 - len(X)
        nhom = collections.defaultdict(list)
        for r in cu[s]: nhom[v5.nv(r)].append(r)
        on = nhom['T2'] + nhom['T3'] + nhom['T4']; t1 = nhom['T1']; rng.shuffle(on); rng.shuffle(t1)
        muc_on = round(len(X) / 3); them = max(0, muc_on - len(on)); on = (on + t1[:them])[:muc_on]   # bài ôn ≈ 25% tập
        rows = [{'messages': r['messages']} for r in X] + on; rng.shuffle(rows)
        open(f'{a.ra}/{s}.jsonl', 'w', encoding='utf-8').write(''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in rows))
        ld = sorted(n for n in L_tok if n <= a.toi_da_token)
        TK[s] = {'tong': len(rows), 'y_chi_dao': len(X), 'on_v6': len(on), 'on_v6_T1': min(them, len(t1)), 'so_van_ban': len({r['_docid'] for r in X}),
                 'theo_muc': dict(collections.Counter(r['_muc'] for r in X)), 'token_trung_vi': ld[len(ld) // 2] if ld else 0,
                 'token_p95': ld[int(len(ld) * 0.95)] if ld else 0, 'xu_ly': dict(dem[s])}
    TK['nguon'] = {'ghi_chep': a.vao, 'sha_ghi_chep': hashlib.sha256(open(a.vao, 'rb').read()).hexdigest()[:16]}
    json.dump(TK, open(f'{a.ra}/thong_ke.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print(json.dumps(TK, ensure_ascii=False, indent=1))

if __name__ == '__main__': main()
