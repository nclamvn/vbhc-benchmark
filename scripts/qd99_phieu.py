"""QĐ-99 · Dựng phiếu từ nhật ký đọc đề, đóng gói cho người soạn mô phỏng, nhận phiếu đã sửa về, kiểm số lạ, ra bộ đề cho hai mô hình soạn.
  python3 scripts/qd99_phieu.py goi  <de.jsonl> <nhật ký đọc.jsonl> <gói.jsonl>
  python3 scripts/qd99_phieu.py nhan <gói.jsonl> <phiếu đã sửa.jsonl …> -- <bộ đề có phiếu.jsonl>"""
import json, os, re, sys
GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [os.path.join(GOC, x) for x in ('tro_ly', 'ban_soan_thao')]
import bo_o, chuan_yeu_cau as C, doc_de as D, phieu as F
doc = lambda f: [json.loads(l) for l in open(f, encoding='utf-8')]


def phat_lai(hoi):
    """Trả lại đúng câu trả lời đã ghi; mã lời hỏi lệch nghĩa là phần mềm đã khác lúc chạy."""
    K = {}
    for h in hoi: K.setdefault(h['loi'], []).append(h['ra'])
    def sinh(tin, n):
        m = D.ma_loi(tin)
        if not K.get(m): raise SystemExit('lời hỏi không có trong nhật ký: phần mềm khác lúc chạy trên máy')
        return K[m].pop(0) if len(K[m]) > 1 else K[m][0]
    return sinh


def goi(de, nk, ra):
    H = {r['id']: r.get('hoi_94') or r['hoi'] for r in doc(nk)}; n = 0
    with open(ra, 'w', encoding='utf-8') as f:
        for v in doc(de):
            y, lo = v['y_chi_dao'], v['loai']; k = D.doc(phat_lai(H[v['id']]), y, lo, v['trich_yeu'], v['co_quan']) if v['id'] in H else None; n += k is not None
            yc = C.chuan(k[0] if k else y, lo); d = k[1] if k else {'hieu': [], 'ghi': []}; p = F.tu(yc, lo, d['hieu'], d['ghi']); p = p if os.environ.get('BO_O') == '0' else bo_o.bo(p, y, lo, v['co_quan'], v['trich_yeu'], d.get('tho') or []); s = F.soat(y, p, lo, v['trich_yeu'])
            f.write(json.dumps({'id': v['id'], 'loai': lo, 'co_quan': v['co_quan'], 'trich_yeu': v['trich_yeu'], 'de': y, 'phieu': {'ty': v['trich_yeu'], **{x: z for x, z in p.items() if x != 'bao'}}, 'may_da_dien': p['bao'], 'canh_bao': {'dan': [c for o in ('boi_canh', 'viec') for L in s[o] for c, t, *_ in L if t == 'dan'], 'lan': [c for o in ('boi_canh', 'viec') for L in s[o] for c, t, *_ in L if t == 'lan'], 'chua_thay': s['chua_thay'], 'trong': s['trong']}, '_goc': {**v, 'yc': yc}}, ensure_ascii=False) + '\n')
    print('mô hình đọc được', n)


_so = lambda t: set(re.findall(r'\d+(?:[.,/]\d+)*', re.sub(r'(?<=\d)\.(?=\d{3}\b)', '', t)))
def so_la(p, v):
    """Số, ngày, số hiệu trên phiếu mà đề không có."""
    co = v['de'] + ' ' + v['trich_yeu'] + ' ' + json.dumps(v['phieu'], ensure_ascii=False); c = _so(co); c |= {x.lstrip('0') for x in c} | {q for x in c for q in re.split(r'[/.,]', x)} | {q.lstrip('0') for x in c for q in re.split(r'[/.,]', x)}
    chu = ' '.join([p['gui'], p['hop'], p['du'], p['cau_dan'], p.get('ket', ''), *(d['t'] for k in ('boi_canh', 'viec') for d in p[k]), *p['nhan']])
    return sorted(x for x in _so(chu) if x not in c and x.lstrip('0') not in c and not all(q in c or q.lstrip('0') in c for q in re.split(r'[/.,]', x)))


def nhan(g, sua, ra):
    G = {v['id']: v for v in doc(g)}; S = {}
    for f in sua:
        for r in doc(f): S[r['id']] = r
    thieu = [i for i in G if i not in S]; hong = 0; bu = []
    with open(ra, 'w', encoding='utf-8') as f:
        for i, v in G.items():
            if i not in S: continue
            p = F.sach(S[i]['phieu']); la = so_la(p, v); m = v['phieu']
            if not p['ky_chuc'] and p['ky_ten'] and m['ky_chuc'] and p['ky_ten'] == m['ky_ten']: p['ky_chuc'] = m['ky_chuc']; bu.append(i)      # gói gửi người soạn quên kèm dòng "máy đã tự điền theo danh bạ" mà màn hình có hiện
            yc = F.ap(v['_goc']['yc'], p, v['loai'], v['trich_yeu'])
            if la or not p['viec']: hong += 1; print(i, 'số lạ:', la, '' if p['viec'] else 'không có việc nào')
            f.write(json.dumps({**{k: x for k, x in v['_goc'].items() if k != 'yc'}, 'phieu': p, 'yc': v['_goc']['yc']}, ensure_ascii=False) + '\n')
    print('giữ chức vụ máy điền theo danh bạ:', bu); print(len(S), 'phiếu, thiếu', thieu, ', cần xem lại', hong)


if __name__ == '__main__':
    if sys.argv[1] == 'goi': goi(*sys.argv[2:5])
    else: k = sys.argv.index('--'); nhan(sys.argv[2], sys.argv[3:k], sys.argv[k + 1])
