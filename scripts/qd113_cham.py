"""QĐ-113 · Gói bài cho người chấm mù và đếm theo mốc đã ghi.
  python3 scripts/qd113_cham.py goi <đề> <ra của qd113_do> <tat.jsonl> <khóa.json>
  python3 scripts/qd113_cham.py dem <đề> <ra của qd113_do> <tắt1> <tắt2> <khóa.json> <đáp án người viết.json> [ra.json]
Cách cũ: đoán theo bảng, như trợ lý đang chạy. Cách mới: hỏi, lọc cụm có thật, hỏi lại dạng chọn, ngưỡng chu_tat.NGUONG_CHON. Chỉ đếm chữ THẬT SỰ được viết đủ trong lời giao việc."""
import json, os, random, sys
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [G + '/tro_ly', G + '/ban_soan_thao', G + '/scripts']
doc = lambda f: [json.loads(l) for l in open(f, encoding='utf-8') if l.strip()]


def hai_cach(y, r, nguong=None):
    """→ ({chữ tắt: nghĩa} của cách cũ, của cách mới, {chữ để lại: [nghĩa cho chọn]})"""
    import chu_tat as T, chuan_yeu_cau as C
    con = T.con_tat(y); y1 = C.mo_viet_tat(y); xoa = lambda: (T.NGHIA.clear(), T.CHON.clear(), T.CHAT.__setitem__(0, False)); xoa(); cu = {w: g for w, g in T.mo(y1, '', ep=True)[1] if w in con}
    N, O = T.chot([tuple(x) for x in r['hoi']], r['diem'], T.NGUONG_CHON if nguong is None else nguong); T.NGHIA.update({**{w: '' for w in r['tat']}, **N}); T.CHON.update(O); T.CHAT[0] = True
    _, moi, ngo = T.mo(y1, '', ep=True); moi = {w: g for w, g in moi if w in con}; xoa(); return cu, moi, {w: L for w, L in ngo.items() if w in con and w in O}


def goi(de, ra, ft, fk):
    R = {r['id']: r for r in doc(ra)}; B, K = [], {}; rd = random.Random(113)
    for v in doc(de):
        i = v['id']; cu, moi, de_lai = hai_cach(v['y_chi_dao'], R[i]); L = sorted({(w, g.lower()) for d in (cu, moi) for w, g in d.items()}); rd.shuffle(L)
        K[i] = {'chu': {str(n): {'tat': w, 'nghia': g, 'cu': cu.get(w, '').lower() == g, 'moi': moi.get(w, '').lower() == g} for n, (w, g) in enumerate(L, 1)}, 'de_lai': de_lai}
        B.append({**{k: v[k] for k in ('id', 'loai', 'co_quan', 'trich_yeu')}, 'de': v['y_chi_dao'], 'chu_tat': [{'k': n, 'tat': w, 'nghia': g} for n, (w, g) in enumerate(L, 1)]})
    open(ft, 'w', encoding='utf-8').write(''.join(json.dumps(x, ensure_ascii=False) + '\n' for x in B)); json.dump(K, open(fk, 'w'), ensure_ascii=False, indent=0); print(len(B), 'đề,', sum(len(x['chu_tat']) for x in B), 'dòng')


def dem(de, ra, ta, tb, fk, fd, out=''):
    import chu_tat as T
    K = json.load(open(fk)); N = len(doc(de)); A = [{r['id']: r['cham'] for r in doc(f)} for f in (ta, tb)]; D = json.load(open(fd)); kq = {'so_de': N}
    for t in A: assert all(set(t[i]) == set(K[i]['chu']) and set(t[i].values()) <= {'dung', 'sai'} for i in K)
    for c in ('cu', 'moi'):
        X = [(i, n) for i in K for n, z in K[i]['chu'].items() if z[c]]; s = [sum(t[i][n] == 'sai' for i, n in X) for t in A]; kq[c] = {'viet_du': len(X), 'sai': s, 'dung': [len(X) - x for x in s], 'sai_moi_de': [round(x / N, 3) for x in s], 'sai_phan_tram': [round(100 * x / max(1, len(X)), 1) for x in s]}
    c, m = kq['cu'], kq['moi']; kq['moc'] = {'1_sai_khong_qua_nua': all(y <= x / 2 for x, y in zip(c['sai'], m['sai'])), '2_khong_qua_0.5_moi_de': all(y <= .5 * N for y in m['sai']), '3_khong_qua_5_phan_tram': all(y <= .05 * m['viet_du'] for y in m['sai']), '4_dung_gap_1.5': all(y >= 1.5 * x for x, y in zip(c['dung'], m['dung']))}; kq['dat'] = all(kq['moc'].values())
    kq['hai_nguoi_giong'] = [sum(A[0][i][n] == A[1][i][n] for i in K for n in K[i]['chu']), sum(len(K[i]['chu']) for i in K)]
    kh = T._khoa; gan = lambda g, h: (a := set(kh(g).split())) <= (b := set(kh(h).split())) or b <= a                 # đáp án có thể viết dài hơn ("Bộ Tài chính") hoặc ngắn hơn
    kq['de_lai'] = {'so_chu': sum(len(K[i]['de_lai']) for i in K), 'dap_an_co_trong_danh_sach': sum(any(gan(g, D[i].get(w, '') or '-') for g in L) for i in K for w, L in K[i]['de_lai'].items())}
    kq['khop_dap_an_nguoi_viet'] = {c: [sum(gan(z['nghia'], D[i].get(z['tat'], '') or '-') for i in K for z in K[i]['chu'].values() if z[c]), kq[c]['viet_du']] for c in ('cu', 'moi')}
    kq['cho_sai'] = [[i, z['tat'], z['nghia'], [c for c in ('cu', 'moi') if z[c]], [t[i][n] for t in A], D[i].get(z['tat'], '')] for i in K for n, z in K[i]['chu'].items() if any(t[i][n] == 'sai' for t in A)]; print(json.dumps(kq, ensure_ascii=False, indent=1))
    if out: json.dump(kq, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)


if __name__ == '__main__': {'goi': goi, 'dem': dem}[sys.argv[1]](*sys.argv[2:])
