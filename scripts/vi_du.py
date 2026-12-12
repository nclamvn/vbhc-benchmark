"""Văn bản mẫu cho lời yêu cầu (M14, QĐ-30). Lấy văn bản cùng loại, cùng cơ quan, ban hành TRƯỚC ngày văn bản đang soạn, trích yếu gần nhất,
CHỈ từ tập huấn luyện của kho v4 công khai (không lấy valid, test, giữ ngoài; không đụng kho v7). Trả phần thân đã bỏ phần đầu, cắt ở ranh đoạn.
  tim(loai, co_quan_ky_hieu, ngay_iso, trich_yeu, docid_bo=None) → (docid, thân) hoặc None"""
import json, lzma, os, re, math, collections
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys; sys.path.insert(0, os.path.join(G, 'scripts')); import tra_cuu as T
TOI_DA = 1500
_K = None
def _nap():
    global _K
    if _K is not None: return _K
    SP = dict(json.load(open(os.path.join(G, 'm3/chia_tap.json'), encoding='utf-8'))['chia_tap'])
    for p in ('m8/chia_tap_dot_b.json', 'm8/chia_tap_dot_c.json'): SP.update(json.load(open(os.path.join(G, p), encoding='utf-8')))
    raw = lzma.decompress(b''.join(open(os.path.join(G, f'kho_v4/toan_van_v4.jsonl.xz.phan0{i}'), 'rb').read() for i in range(3))).decode('utf-8')
    _K = collections.defaultdict(list)
    for l in raw.split('\n'):
        if not l.strip(): continue
        c = json.loads(l)
        if SP.get(c['docid']) == 'train' and c.get('ngay_ban_hanh') and c.get('text'):
            _K[(c['loai_van_ban'], c.get('co_quan_ky_hieu') or '')].append((c['ngay_ban_hanh'], T.am(c['trich_yeu']), c['docid'], c['text']))
    return _K
def than(text):
    """Bỏ phần đầu (tới hết dòng có ngày tháng của phần đầu), giữ từ tên loại / V/v trở đi, cắt ở ranh đoạn trong TOI_DA ký tự."""
    D = text.replace('\r\n', '\n').split('\n')
    k = next((i for i, d in enumerate(D[:20]) if re.search(r'ngày\s*\S{1,3}\s*tháng\s*\S{1,3}\s*năm\s*\d{4}', d)), None)
    t = '\n'.join(D[k + 1:] if k is not None else D).strip()
    t = re.sub(r'\n{3,}', '\n\n', t)
    if len(t) <= TOI_DA: return t
    c = t.rfind('\n', 0, TOI_DA); return t[:c if c > TOI_DA // 2 else TOI_DA].rstrip() + '\n[…]'
def tim(loai, co_quan_ky_hieu, ngay, trich_yeu, docid_bo=None):
    ds = [x for x in _nap().get((loai, co_quan_ky_hieu), []) if x[0] < ngay and x[2] != docid_bo]
    if not ds: return None
    q = set(T.am(trich_yeu)); x = max(ds, key=lambda x: (len(q & set(x[1])) / (1 + math.sqrt(len(x[1]))), x[0]))
    return x[2], than(x[3])
