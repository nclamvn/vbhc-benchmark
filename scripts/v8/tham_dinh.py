"""v8 bước B2–B4 (QĐ-45): sau QĐ-44 (AI kiểm 50 bản: bịa 11/50), thêm hai lớp lọc nghĩa và một lượt viết lại.

  python3 scripts/v8/tham_dinh.py loc2 <ghi_chep.jsonl>             → v8/ghi_chep_b2.jsonl: luật tất định kiem2 (hạn lấy ngày của văn bản viện dẫn,
                                                                      bịa "cuộc họp", đổi giới từ mốc thời gian, câu cụt, mức đủ thiếu việc)
  python3 scripts/v8/tham_dinh.py hieu_chinh <ghi_chep.jsonl> <kiem_ai.json> --model M --cache C
                                                                    → chạy thẩm định trên 50 bản AI đã chấm (QĐ-44); v8/hieu_chinh_tham_dinh.json
                                                                      ĐẠT khi bắt ≥ 8/11 bản bịa và loại nhầm ≤ 10/39 bản không bịa (đặt trước)
  python3 scripts/v8/tham_dinh.py chay <vào.jsonl> <ra.jsonl> --model M --cache C
                                                                    → thẩm định từng dòng ghi chép bằng Qwen3-8B gốc (tham lam, 4 token): "văn bản có nói
                                                                      rõ điều này không? CÓ/KHÔNG"; một dòng KHÔNG thì bỏ cả bản
  python3 scripts/v8/tham_dinh.py viet3 <giữ.jsonl> --ra R --model M  → lượt 3: viết lại các mã chưa giữ được, lời yêu cầu cấm đặt hạn, cấm "cuộc họp" khi
                                                                      văn bản không có họp, cấm dòng khuôn, mức đủ phải đủ mọi việc được giao
  python3 scripts/v8/tham_dinh.py gop <tệp giữ>... --ra v8/ghi_chep.jsonl → mỗi mã giữ bản đầu tiên; ghi v8/loc_v2.json
Mọi bản bị loại không sửa tay. Nhãn: AI kiểm."""
import json, os, re, sys, time, argparse, hashlib, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ghi_chep_nguoc as GN   # đổi thư mục làm việc về gốc kho
CAM_KHUON = GN.RE_KHUON
def dong_y(gc):
    """các dòng có nội dung (≥ 4 chữ) để thẩm định"""
    return [x.strip(' -•+\t') for x in gc.splitlines() if len(GN.TU(x)) >= 4]
HOI = """Đọc văn bản hành chính dưới đây rồi trả lời: câu ghi chép sau có được văn bản NÓI RÕ không (cùng cơ quan, cùng việc, cùng thời hạn và con số nếu câu có nêu)?
Nếu câu thêm điều văn bản không nói (tự đặt hạn, gán việc cho cơ quan khác, nói có cuộc họp khi văn bản không nói, đổi "trong" thành "trước"…) thì trả lời KHÔNG.
Chỉ trả lời một từ: CÓ hoặc KHÔNG.

VĂN BẢN:
{van_ban}

CÂU GHI CHÉP: {cau}

TRẢ LỜI:"""
def doc_tra_loi(r):
    """CÓ → CO; KHÔNG → KHONG; trả lời lạ → KHAC (tính như không được xác nhận)"""
    r = re.sub(r'<[^>]+>', '', r or '').strip().upper()
    w = re.findall(r'[A-ZÀ-ỸĐ]+', r)[:2]
    if w[:1] in (['KHÔNG'], ['KHONG']): return 'KHONG'
    if w[:1] in (['CÓ'], ['CO']) and (len(w) < 2 or w[1] not in ('LẼ', 'THỂ', 'VẺ')): return 'CO'
    return 'KHAC:' + r[:12]
class Tham:
    def __init__(s, model, cache):
        from mlx_lm import load, generate
        s.g = generate; s.m, s.t = load(model); s.cf = cache; s.c = {}
        if os.path.exists(cache):
            for l in open(cache, encoding='utf-8'): d = json.loads(l); s.c[d['k']] = d['v']
        s.o = open(cache, 'a', encoding='utf-8')
    def hoi(s, van_ban, cau):
        k = hashlib.sha256((van_ban[:200] + '\x00' + cau).encode()).hexdigest()[:24]
        if k in s.c: return s.c[k]
        p = s.t.apply_chat_template([{'role': 'user', 'content': HOI.format(van_ban=van_ban, cau=cau)}], add_generation_prompt=True, tokenize=False, enable_thinking=False)
        v = doc_tra_loi(s.g(s.m, s.t, p, max_tokens=4, verbose=False))
        s.c[k] = v; s.o.write(json.dumps({'k': k, 'v': v}, ensure_ascii=False) + '\n'); s.o.flush(); return v
    def ban(s, r, K):
        vb = GN.than(K[r['docid']]['text']); bad = [c for c in dong_y(r['ghi_chep']) if s.hoi(vb, c) != 'CO']
        return bad
def doc(p): return [json.loads(l) for l in open(p, encoding='utf-8')]
def loc2(p):
    K = {c['docid']: c for c in GN.kho()}; giu, ly = [], collections.Counter(); R = doc(p)
    for r in R:
        l = GN.kiem2(r['ghi_chep'], K[r['docid']]['text'], r['muc'])
        for x in l: ly[x] += 1
        if not l: giu.append(r)
    with open('v8/ghi_chep_b2.jsonl', 'w', encoding='utf-8') as o:
        for r in giu: o.write(json.dumps(r, ensure_ascii=False) + '\n')
    B = {'vao': len(R), 'giu': len(giu), 'ly_do_bo': dict(ly), 'khuon_dem': sum(1 for r in giu if CAM_KHUON.search(r['ghi_chep']))}
    json.dump(B, open('v8/loc_b2.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print(json.dumps(B, ensure_ascii=False))
def hieu_chinh(a):
    K = {c['docid']: c for c in GN.kho()}; G = {r['ma']: r for r in doc(a.arg[0])}; L = json.load(open(a.arg[1], encoding='utf-8'))['chi_tiet']
    T = Tham(a.model, a.cache); bat = nham = nb = nk = 0; ct = []
    for x in L:
        bad = T.ban(G[x['ma']], K); bo = bool(bad)
        if x['bia']: nb += 1; bat += bo
        else: nk += 1; nham += bo
        ct.append({'ma': x['ma'], 'bia_ai': x['bia'], 'tham_dinh_bo': bo, 'dong_bi_bac': bad[:3]})
    B = {'bia': nb, 'bat_bia': bat, 'khong_bia': nk, 'bo_nham': nham, 'nguong': 'bắt ≥ 8/11 và bỏ nhầm ≤ 10/39 (QĐ-45)', 'dat': bat >= 8 and nham <= 10, 'chi_tiet': ct}
    json.dump(B, open('v8/hieu_chinh_tham_dinh.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print({k: B[k] for k in ('bia', 'bat_bia', 'khong_bia', 'bo_nham', 'dat')}); sys.exit(0 if B['dat'] else 3)
def chay(a):
    K = {c['docid']: c for c in GN.kho()}; R = doc(a.arg[0]); T = Tham(a.model, a.cache); giu = []; t0 = time.time(); ly = collections.Counter()
    for i, r in enumerate(R):
        bad = T.ban(r, K)
        if bad: ly['tham_dinh'] += 1
        else: giu.append(r)
        if i % 50 == 0: print(f'{i}/{len(R)} giữ {len(giu)} · {time.time() - t0:.0f}s', flush=True)
    with open(a.arg[1], 'w', encoding='utf-8') as o:
        for r in giu: o.write(json.dumps(r, ensure_ascii=False) + '\n')
    print(json.dumps({'vao': len(R), 'giu': len(giu), 'bo': dict(ly)}, ensure_ascii=False))
HUONG3 = dict(GN.HUONG2, du='Ghi đủ MỌI việc được giao trong văn bản: cơ quan nào làm việc gì, hạn nếu văn bản có nêu, số liệu quan trọng.')
LOI3 = GN.LOI2.replace('Diễn đạt bằng lời của chuyên viên, rút gọn; không lặp lại các cụm dài của văn bản.',
    'Diễn đạt bằng lời của chuyên viên, rút gọn; không lặp lại các cụm dài của văn bản. TUYỆT ĐỐI không tự đặt hạn: chỉ ghi hạn khi văn bản giao hạn cho việc đó, '
    'không lấy ngày của văn bản được viện dẫn làm hạn; giữ đúng "trong", "trước", "sau" như văn bản. Chỉ nói "cuộc họp" khi văn bản là kết luận một cuộc họp. '
    'Không viết các dòng như "văn bản không nêu", "trong văn bản", "để … biết, thực hiện". Câu cuối phải trọn ý.')
def viet3(a):
    from mlx_lm import load, generate
    from mlx_lm.sample_utils import make_logits_processors, make_sampler
    import mlx.core as mx
    K = {c['docid']: c for c in GN.kho()}; da_giu = {r['ma'] for r in doc(a.arg[0])}
    V = [v for v in doc('v8/viec.jsonl') if v['ma'] not in da_giu]
    model, tok = load(a.model); phat = make_logits_processors(repetition_penalty=1.1, repetition_context_size=64); mx.random.seed(20261211); sm = make_sampler(0.7, top_p=0.9)
    da = {json.loads(l)['ma'] for l in open(a.ra, encoding='utf-8')} if os.path.exists(a.ra) else set()
    print('lượt 3:', len(V), 'mã; đã có', len(da), flush=True)
    with open(a.ra, 'a', encoding='utf-8') as o:
        for i, v in enumerate(V):
            if v['ma'] in da: continue
            t0 = time.time(); u = LOI3.format(huong=HUONG3[v['muc']], van_ban=GN.than(K[v['docid']]['text']))
            p = tok.apply_chat_template([{'role': 'user', 'content': u}], add_generation_prompt=True, tokenize=False, enable_thinking=False)
            g = generate(model, tok, p, max_tokens=500 if v['muc'] != 'but_phe' else 160, logits_processors=phat, sampler=sm, verbose=False)
            o.write(json.dumps(dict(v, ghi_chep=GN.lam_gon(g.strip()), giay=round(time.time() - t0, 1), luot=3), ensure_ascii=False) + '\n'); o.flush(); os.fsync(o.fileno())
            if i % 25 == 0: print(f'{i}/{len(V)} {time.time() - t0:.0f}s/bản', flush=True)
def loc3(p, ra):
    """lượt 3 qua cả cổng cũ (kiem) lẫn kiem2"""
    K = {c['docid']: c for c in GN.kho()}; giu = []
    for r in doc(p):
        t = K[r['docid']]['text']
        if not GN.kiem(r['ghi_chep'], t, r['muc']) and not GN.kiem2(r['ghi_chep'], t, r['muc']): giu.append(r)
    with open(ra, 'w', encoding='utf-8') as o:
        for r in giu: o.write(json.dumps(r, ensure_ascii=False) + '\n')
    print('lượt 3 qua cổng tất định:', len(giu))
def gop(ps, ra):
    da, giu = set(), []
    for p in ps:
        if not os.path.exists(p): continue
        for r in doc(p):
            if r['ma'] not in da: da.add(r['ma']); giu.append(r)
    with open(ra, 'w', encoding='utf-8') as o:
        for r in giu: o.write(json.dumps(r, ensure_ascii=False) + '\n')
    B = {'giu': len(giu), 'theo_muc': dict(collections.Counter(r['muc'] for r in giu)), 'theo_loai': dict(collections.Counter(r['loai'] for r in giu)),
         'theo_luot': dict(collections.Counter(r['luot'] for r in giu)), 'so_van_ban': len({r['docid'] for r in giu})}
    json.dump(B, open('v8/loc_v2.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print(json.dumps(B, ensure_ascii=False))
if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('lenh', choices=['loc2', 'hieu_chinh', 'chay', 'viet3', 'loc3', 'gop']); ap.add_argument('arg', nargs='*')
    ap.add_argument('--model', default='mlx-community/Qwen3-8B-4bit'); ap.add_argument('--cache', default=os.path.expanduser('~/.vbhc_tam/v8/tham_dinh_cache.jsonl'))
    ap.add_argument('--ra', default=os.path.expanduser('~/.vbhc_tam/v8/ghi_chep_tho3.jsonl'))
    a = ap.parse_args()
    if a.lenh == 'loc2': loc2(a.arg[0])
    elif a.lenh == 'hieu_chinh': hieu_chinh(a)
    elif a.lenh == 'chay': chay(a)
    elif a.lenh == 'viet3': viet3(a)
    elif a.lenh == 'loc3': loc3(a.arg[0], a.arg[1])
    else: gop(a.arg, a.ra)
