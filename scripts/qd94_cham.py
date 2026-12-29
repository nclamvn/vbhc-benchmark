"""QĐ-94 · Chấm việc đọc lời giao việc theo năm tiêu chuẩn đã ghi trong DECISIONS trước khi đo.
  python3 scripts/qd94_cham.py --de k3mp_d/de.jsonl --chuan ket_qua/qd94/chuan.jsonl --may <tệp của qd94_doc.py> [--ke]
--may chuan: thử nửa tất định bằng chính nhãn chuẩn."""
import argparse, json, os, re, sys
GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(GOC); sys.path[:0] = [os.path.join(GOC, x) for x in ('tro_ly', 'ban_soan_thao')]
import doc_de as D
chu = lambda s: re.sub(r'\W+', ' ', (s or '').lower()).strip()
def ten(s): return chu(D.ten_ky(s or '', '', '', '')[1] or re.sub(r'(?i)\b(?:đ/c|đồng chí|anh|chị|a|c|ông|bà|ký|trình|pcn|btcn|pttg|ttg|phó chủ nhiệm|bộ trưởng)\b', ' ', s or ''))
def noi(L):
    """Tập tên cơ quan nhận, đã mở chữ tắt, bỏ chữ "Bộ", "các", "2 Bộ:", chức danh đứng đầu tính riêng."""
    ra = set()
    for y in [re.sub(r'\s+để\s+báo\s+cáo(?=,|$)|\s*\([^)]*\)', '', ', '.join(L))] if L else []:
        import chuan_yeu_cau as C
        for x in re.split(r'[;,:]|\s+và\s+(?=(?:Bộ|UBND|Ủy|Chủ|các|cơ|thành|tỉnh|Thành|Sở))|\s*\+\s*', C.mo_viet_tat('Gửi ' + re.sub(r'(?<![\wÀ-ỹ])BT(?=\s+(?:Bộ|B[A-ZĐ])|,|$)', 'Bộ trưởng', re.sub(r'(?<![\wÀ-ỹ])CT(?=\s+UBND)', 'Chủ tịch', y)))[4:]):
            z = re.sub(r'^(?:(?:gửi|\d+|năm|các|đc|đ c|đồng chí|bộ trưởng|bộ|chủ tịch) )+', '', chu(x)).strip()
            if z and not re.fullmatch(r'(?:\d+ |các |hai )?(?:bộ|bộ trưởng)', z): ra.add(re.sub(r'^ủy ban nhân dân (?:thành phố|tỉnh) ', 'ủy ban nhân dân ', z))
    return ra


CHU_HOA = re.compile(r'(?<![\wÀ-ỹ])(?:\d[\d/.,]*\d|\d|[' + D.HOA + r'][\wÀ-ỹ&]*)')
def con(t, s):
    "Mẩu lẫn hoặc thông tin họp không vào nội dung: số, ngày, tên riêng của nó còn trong bản ghi hay trích yếu không."
    co = set(CHU_HOA.findall(s)); X = [x for x in CHU_HOA.findall(t)[1:] if len(x) > 1]; return sum(x in co or any(x in y for y in co) for x in X) >= 0.7 * len(X)


def cham(de, chuan, may, ke=False):
    G = {json.loads(l)['id']: json.loads(l) for l in open(chuan, encoding='utf-8')}; M = {} if may == 'chuan' else {json.loads(l)['id']: json.loads(l) for l in open(may, encoding='utf-8')}
    c = dict(nd=0, mat=0, dan=0, lot=0, de_lot=set(), rong=[], roi=[], ky=0, ky_sai=[], gui=0, gui_sai=[], de=0, hong=[], dung=0, tong=0); K = []
    for v in map(json.loads, open(de, encoding='utf-8')):
        i = v['id']
        if i not in G or (may != 'chuan' and i not in M): continue
        P = D.cat(v['y_chi_dao']); g = G[i]['nhan']; assert len(g) == len(P), (i, len(g), len(P)); c['de'] += 1
        if may == 'chuan':      # nửa tất định, với câu trả lời đúng ở mọi lần hỏi
            N = [x if x != 'L' else 'V' for x in g]; C = [{'D': 'K', 'G': 'K', 'L': 'L'}.get(x, 'C') for x in g]; H = D.can_hoi(P, N, C); Q, S = D.soat(P, N, C, {k: '' if g[k] == 'D' else P[k]['t'] for k in H}, v['loai']); F = {a: G[i].get(a) or ([] if a in ('GUI', 'NHAN') else '') for a, _ in D.O}
            s, tt = D.lap(Q, S, F, v['y_chi_dao'], v['loai'], v['co_quan'], None, v['trich_yeu'])
        else:
            SO = {x['loi']: x['ra'] for x in M[i]['hoi']}; k = D.doc(lambda tin, n: SO[D.ma_loi(tin)], v['y_chi_dao'], v['loai'], v['trich_yeu'], v['co_quan'])
            if not k: c['hong'].append(i); continue
            s, tt = k; S = [h for h, _ in tt['hieu']]; Q = [{'t': x} for _, x in tt['hieu']]; F = tt['o']
        ca = s + ' ' + v['trich_yeu']
        for k, (x, y) in enumerate(zip(g, S)):
            goc, nay = D._gon(P[k]['t']), D._gon(Q[k]['t']); c['tong'] += 1; c['dung'] += x == y or (x == 'L' and y in 'BVH')
            if x in 'BVHL':
                c['nd'] += 1; giu = (y in 'BV' or (y == 'H' and x in 'HL')) and (x in 'HL' or len(nay) >= 0.6 * len(goc))
                if not giu and not (x in 'HL' and con(goc, ca)) and not (y in 'HM' and nay.rstrip(' :.') in s): c['mat'] += 1; K.append((i, k + 1, f'mất nội dung {x}→{y}', goc[:140]))
            if x == 'D':
                c['dan'] += 1
                if y in 'BVM' or (y == 'H' and nay in s): c['lot'] += 1; c['de_lot'].add(i); K.append((i, k + 1, f'lọt lời dặn D→{y}', nay[:140]))
        if 'V' not in S: c['rong'].append(i)
        gd = ' '.join(P[k]['t'] for k in range(len(P)) if g[k] in 'BVHL'); r = {x for x in D._so(gd) if re.search(r'[A-ZĐ]', x)} - D._so(ca)
        if r: c['roi'].append((i, sorted(r)))
        if G[i].get('KY'):
            c['ky'] += 1
            if ten(F.get('KY')) != ten(G[i]['KY']): c['ky_sai'].append((i, G[i]['KY'], F.get('KY')))
        if v['loai'] != 'Thông báo' and G[i].get('GUI'):
            c['gui'] += 1; a, b = noi(D.du_dia_danh([z for x in G[i]['GUI'] for z in re.split(r'\s+và\s+(?=UBND|Ủy)', x)], v['y_chi_dao'] + '\n' + v['trich_yeu'])), noi(F.get('GUI') or [])
            if a != b: c['gui_sai'].append((i, 'thiếu ' + '; '.join(sorted(a - b)), 'thừa ' + '; '.join(sorted(b - a))))
    ph = lambda a, b: f'{a}/{b} = {100 * a / b:.1f}%' if b else '0/0'
    D1 = c['mat'] <= 0.01 * c['nd']; D2 = c['lot'] <= 0.05 * c['dan'] and len(c['de_lot']) <= 3; D3 = not c['rong']; D4 = not c['roi']; D5 = c['ky'] - len(c['ky_sai']) >= 0.95 * c['ky'] and c['gui'] - len(c['gui_sai']) >= 0.9 * c['gui']
    x = lambda b: 'ĐẠT' if b else 'KHÔNG ĐẠT'
    print(f"{c['de']} đề, {c['tong']} mẩu, nhãn trùng {ph(c['dung'], c['tong'])}; đề phải quay về cách đọc cũ: {c['hong'] or 0}")
    print(f"1. nội dung bị coi là lời dặn/nơi gửi: {ph(c['mat'], c['nd'])} (≤1%) {x(D1)}\n2. lời dặn lọt vào nội dung: {ph(c['lot'], c['dan'])} (≤5%), ở {len(c['de_lot'])} đề (≤3) {x(D2)}\n3. đề không còn việc giao: {c['rong'] or 0} {x(D3)}\n4. số hiệu rơi: {c['roi'] or 0} {x(D4)}")
    print(f"5. người ký đúng {ph(c['ky'] - len(c['ky_sai']), c['ky'])} (≥95%); nơi gửi đúng {ph(c['gui'] - len(c['gui_sai']), c['gui'])} (≥90%) {x(D5)}")
    if ke:
        for k in K: print('  ', *k, sep=' | ')
        for k in c['ky_sai'] + c['gui_sai']: print('  ', *k, sep=' | ')
    return D1 and D2 and D3 and D4 and D5


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--de', required=True); p.add_argument('--chuan', required=True); p.add_argument('--may', required=True); p.add_argument('--ke', action='store_true'); a = p.parse_args(); print('ĐẠT CẢ NĂM' if cham(a.de, a.chuan, a.may, a.ke) else 'CHƯA ĐẠT')
