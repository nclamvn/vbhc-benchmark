"""QĐ-81 · So hai cách làm cho xong bài bị chặn lặp cắt giữa chừng, qua đúng đường soạn của trợ lý, với mô hình thật.
  python3 scripts/qd81_do.py ket --ten B1_8b_l13 --model <gốc> --adapter <phần huấn luyện> --ra <tệp.jsonl>     cách A và B trên mọi đề bị cắt
  python3 scripts/qd81_do.py y   --model … --adapter … --ra <tệp.jsonl>                                          30 đề có ý chỉ đạo, soạn từ đầu
  python3 scripts/qd81_do.py cham <tệp.jsonl> [<ra.json>]                                                         chấm
Phần "ket" lấy lại bản thô đã đo (ket_qua/qd62/p20_<tên>_*.jsonl) và cắt đúng chỗ ứng dụng cắt (đối chiếu 26/26 bài thật ở QĐ-80 trùng từng chữ), nên chỉ phải sinh phần viết tiếp."""
import argparse, glob, json, os, re, statistics, sys, time
GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(GOC); sys.path[:0] = [os.path.join(GOC, x) for x in ('tro_ly', 'ban_soan_thao')]; sys.path.append(os.path.join(GOC, 'scripts'))
import chong_lap, doc_de, phan_ket as PK
_o = lambda ten, s: (re.search(r'^- ' + ten + r': (.*)$', s, re.M) or ['', ''])[1].strip()


def de_goc():
    D = {}
    for f in ['m12/de.jsonl', 'm3/test_de.jsonl']:
        for l in open(f, encoding='utf-8'):
            d = json.loads(l)
            if d['nhiem_vu'] != 'T1' or d['id'] in D: continue
            s = d['de']; n = re.search(r'(\d+) tháng (\d+) năm (\d+)', _o('Ngày ban hành', s)); lo = re.search(r'loại "([^"]+)"', s)[1]
            D[d['id']] = (lo, _o('Cơ quan ban hành', s), _o('Số, ký hiệu', s), f'{n[3]}-{int(n[2]):02d}-{int(n[1]):02d}' if n else '', _o('Trích yếu nội dung', s))
    return D


def cat_ung_dung(m):
    for x in re.finditer(r'\n', m):
        c = chong_lap.cat(m[:x.end()])
        if c is not None: return c
    w = [x.end() for x in re.finditer(r'\S+', m)]
    for e in w[42::12]:
        c = chong_lap.cat(m[:e])
        if c is not None: return c
    return m


def bai_cat(ten):
    D = de_goc()
    for f in sorted(glob.glob(f'ket_qua/qd62/p20_{ten}_m*.jsonl')):
        for l in open(f, encoding='utf-8'):
            r = json.loads(l)
            if r['id'] not in D: continue
            t = cat_ung_dung(r['tra_loi'])
            if not PK.NOI_NHAN.search(t): yield r['id'], D[r['id']], t


nua = lambda ma: 'chon' if int(re.search(r'(\d+)$', ma)[1]) % 2 else 'kiem'    # số lẻ để chọn cách, số chẵn để xác nhận


def _ghi(ra, r):
    with open(ra, 'a', encoding='utf-8') as f: f.write(json.dumps(r, ensure_ascii=False) + '\n')


def _kq(kq, m, t0): return {'moi': kq['ban_nhap'], 'co': [[c['nhom'], c['ma'], c['doi_tuong'], c['giai_thich'][:60]] for c in kq['co']], 'bo': [[b['loai'], b['da_bo']] for b in kq.get('da_de_trong', [])],
    'da_dien_han': kq.get('da_dien_han', []), 'chua_dua_vao': kq.get('chua_dua_vao', []), 'theo_dan': kq.get('theo_dan', []), 'viet_lai': getattr(m, 'viet', []), 'hieu': (getattr(m, 'doc', None) or {}).get('hieu', []), 'doc_ghi': (getattr(m, 'doc', None) or {}).get('ghi', []), 'doc_moi': bool(getattr(m, 'doc_de_bat', False)), 'da_bo': m.da_bo, 'noi_than': m.noi_than, 'co_ket': m.co_ket, 'qua_ngan': m.qua_ngan, 'noi_dieu': m.noi_dieu, 'giay': round(time.time() - t0, 1)}


def chay_ket(m, ten, ra, TuChoi, cach='AB'):
    xong = {(r['id'], r['cach']) for r in map(json.loads, open(ra, encoding='utf-8'))} if os.path.exists(ra) else set(); B = list(bai_cat(ten)); goc = m._sinh; n = 0
    viec = [(i, v, t, c) for c in cach for i, v, t in B if not (c == 'B' and v[0].startswith('Quyết định'))]
    for i, v, t, c in viec:
        n += 1
        if (i, c) in xong: continue
        dau = [True]
        def sinh(u, k, *a, tien_to='', **kk):
            if dau[0] and not tien_to: dau[0] = False; return t
            return goc(u, k, *a, tien_to=tien_to, **kk)
        m._sinh, m.cach, t0 = sinh, c, time.time()
        try: r = {'id': i, 'cach': c, 'loai': v[0], 'nua': nua(i), 'tho': t, **_kq(m.soan_nhap(*v), m, t0)}
        except TuChoi as e: r = {'id': i, 'cach': c, 'loai': v[0], 'nua': nua(i), 'tu_choi': str(e)}
        _ghi(ra, r); print(f'{n}/{len(viec)} cách {c} {i} {r.get("giay", "từ chối")} giây', flush=True)
    m._sinh, m.cach = goc, 'A'


def viec_y(bo=''):
    """30 đề bút phê: bộ cũ (k3mp) hoặc bộ mới của QĐ-86 (k3mp_b)."""
    import m13_y_chi_dao as Y
    if not bo: return [v for v in Y.viec() if v['y_chi_dao']]
    return [json.loads(l) for l in open(bo, encoding='utf-8')]


def chay_y(m, ra, TuChoi, bo=''):
    xong = {json.loads(l)['id'] for l in open(ra, encoding='utf-8')} if os.path.exists(ra) else set(); V = viec_y(bo); goc = m._sinh; goc2 = getattr(m, '_sinh_goc', None)
    for n, v in enumerate(V, 1):
        if v['id'] in xong: continue
        g = {}; t0 = time.time()
        def sinh(u, k, *a, tien_to='', **kk):
            x = goc(u, k, *a, tien_to=tien_to, **kk)
            if not tien_to: g.setdefault('tho', x)
            return x
        m._sinh = sinh; H = []
        if goc2:                                                                     # ghi câu trả lời của mô hình gốc (đọc đề, viết lại) để tính lại bằng mã khác mà không cần chạy máy
            def sg(tin, k): x = goc2(tin, k); H.append({'loi': doc_de.ma_loi(tin), 'ra': x}); return x
            m._sinh_goc = sg
        try: r = {'id': v['id'], 'cach': 'y', 'loai': v['loai'], 'y': v['y_chi_dao'], 'nua': 'y', **_kq(m.soan_nhap(v['loai'], v['co_quan'], v['so_ky_hieu'], v['ngay'], v['trich_yeu'], ngoai_pham_vi=True, y_chi_dao=v['y_chi_dao'], **({'phieu': v['phieu'], 'yc': v['yc']} if v.get('phieu') else {})), m, t0), 'tho': g['tho'], 'hoi': H}
        except TuChoi as e: r = {'id': v['id'], 'cach': 'y', 'loai': v['loai'], 'nua': 'y', 'tu_choi': str(e)}
        _ghi(ra, r); print(f'{n}/{len(V)} ý {v["id"]} {r.get("giay", "từ chối")} giây' + ('' if r.get('tu_choi') or PK.NOI_NHAN.search(r['tho']) else ' · bị cắt, đã viết tiếp'), flush=True)
    m._sinh = goc
    if goc2: m._sinh_goc = goc2


than_ = lambda t: t[t.find('\n\n'):(PK.NOI_NHAN.search(t).start() if PK.NOI_NHAN.search(t) else len(t))]
LOT = re.compile(r'^[^\n]{0,40}\b(?:soạn|dự thảo|hoàn thiện)\b[^\n]{0,200}(?:công văn|công điện|thông báo|QĐ|quyết định)[^\n]*|\b(?:Trình|trình)\b[^\n.]{2,60}\bký\b|^\s*(?:Văn bản đến|Nguồn|Việc cần làm|Hạn báo cáo|Người ký|Nội dung bài)\b[^\n]{0,30}:', re.M)      # câu dặn, nhãn ghi chú lọt vào thân bài
VT = re.compile(r'(?<![\w/&-])(?:P?TTg|B(?:YT|TC|QP|CA|XD|NG|TP|NV|CT|GTVT|TNMT|KHĐT|KHCN|TTTT)|P?CN(?=\s+VPCP)|PCN|BTCN|DN|PCCC|TTHC|GPMB|ATTP)(?![\w/&]|-[A-ZĐ])')


def mot(r):
    """Các số đo tất định của một bài."""
    t = r['moi']; v = PK.NOI_NHAN.search(t); than = (t[:v.start()] if v else t).rstrip(); D = PK.cac_doan(than); M = [d[2] for d in D if PK.MO_MUC.match(d[2]) and len(PK._tu(d[2])) >= 15]
    trung = sum(any(PK.gan_trung(x, y) for y in M[:k]) for k, x in enumerate(M)); chu = lambda x: re.sub(r'\W+', ' ', PK.MO_MUC.sub('', x).lower()).strip()
    k = PK.CO_KET.get(r['loai']); can = k is not None and not (r['loai'] == 'Công văn' and 'thủ tướng chính phủ' in t[:160].lower())
    return {'mot_noi_nhan': len(PK.NOI_NHAN.findall(t)) == 1, 'ket_dung': bool(re.search(r'\./\.\s*$', than)) and '././.' not in t and './../' not in t, 'khong_tieu_de_tro': bool(D) and not D[-1][2].rstrip(' ./').endswith(':'),
            'co_cau_ket': not can or bool(k.search(D[-1][2])) if D else False, 'khong_chep_dong': not any(chu(x) in {chu(y) for y in M[:j]} for j, x in enumerate(M)),
            'muc': len(M), 'muc_gan_trung': trung, 'so_de_trong': len(r['bo']), 'so_co_ngoai_de': sum(c[0] == 'khong_co_trong_dau_vao' for c in r['co']), 'so_tu': len(than.split())}


def cham(tep, ra=None):
    R = [json.loads(l) for l in open(tep, encoding='utf-8')]; kq = {}
    for c in ('A', 'B', 'y'):
        for n in ('chon', 'kiem', 'y'):
            X = [r for r in R if r['cach'] == c and r['nua'] == n and not r.get('tu_choi')]
            if not X: continue
            S = [mot(r) for r in X]; dung = ('mot_noi_nhan', 'ket_dung', 'khong_tieu_de_tro', 'co_cau_ket', 'khong_chep_dong')
            kq[f'{c}_{n}'] = {'bai': len(X), 'dung_ca_nam': sum(all(s[d] for d in dung) for s in S), **{d: sum(s[d] for s in S) for d in dung}, 'ty_le_muc_gan_trung': round(sum(s['muc_gan_trung'] for s in S) / max(1, sum(s['muc'] for s in S)), 3),
                'bai_phai_de_trong': sum(s['so_de_trong'] > 0 for s in S), 'cho_de_trong': sum(s['so_de_trong'] for s in S), 'bai_con_co_ngoai_de': sum(s['so_co_ngoai_de'] > 0 for s in S), 'so_tu_giua': statistics.median(s['so_tu'] for s in S),
                'viet_tiep_than': sum(r['noi_than'] for r in X), 'chua_co_noi_dung': sum(r['qua_ngan'] for r in X), 'giay_tb': round(statistics.mean(r['giay'] for r in X), 1), 'hong': [r['id'] for r, s in zip(X, S) if not all(s[d] for d in dung)]}
            if c == 'y':
                import do_phu
                T = [do_phu.thieu(r['y'], r['moi'], 0.5, False) for r in X]; T2 = [do_phu.thieu(r['y'], r['moi']) for r in X]; Y = [do_phu.cac_y(r['y']) for r in X]
                kq[f'{c}_{n}'].update(bi_cat=[r['id'] for r in X if not PK.NOI_NHAN.search(r['tho'])], y_tong=sum(map(len, Y)), y_vang=sum(x['mat'] for t in T for x in t), y_vang_thuoc_moi=sum(x['mat'] for t in T2 for x in t), du_kien_tong=sum(len(do_phu.du_kien(x)) for y in Y for x in y),
                    du_kien_roi=sum(len(x['du_kien']) for t in T for x in t), lot_cau_dan=[r['id'] for r in X if LOT.search(than_(r['moi']))], viet_tat_trong_than=[r['id'] for r in X if VT.search(than_(r['moi']))], han_da_dien=sum(len(r.get('da_dien_han') or []) for r in X), bai_con_thieu=sum(bool(t) for t in T))
    kq['tu_choi'] = sorted({r['id'] for r in R if r.get('tu_choi')}); print(json.dumps(kq, ensure_ascii=False, indent=1))
    if ra: json.dump(kq, open(ra, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return kq


if __name__ == '__main__':
    if sys.argv[1] == 'cham': cham(*sys.argv[2:4]); sys.exit()
    p = argparse.ArgumentParser(); p.add_argument('viec', choices=('ket', 'y')); p.add_argument('--ten'); p.add_argument('--model'); p.add_argument('--adapter'); p.add_argument('--ra'); p.add_argument('--cach', default='AB'); p.add_argument('--de', default=''); p.add_argument('--doc', default='', choices=('', '0', '1', '2')); a = p.parse_args()      # --doc 0: mẫu câu; 1: QĐ-94 xếp loại từng mẩu; 2: QĐ-96 sắp cả đề
    a.ra = os.path.abspath(os.path.expanduser(a.ra)); tiep = None; ch = {}
    if a.viec == 'y' and a.de: import qd99_bo; tiep, a.de, ch = qd99_bo.soan(a.de, a.ra); a.model, a.adapter = ch.get('model') or a.model, ch.get('adapter') or a.adapter      # bộ đề có phiếu đã xem lại: hai mô hình soạn lần lượt từ cùng một phiếu
    import may_chu as S, mo_hinh
    m = S.MaySoan(mo_hinh.MoHinh(os.path.expanduser(a.model), os.path.expanduser(a.adapter)))
    m.bam_goc_bat = ch.get('bam', m.bam_goc_bat); print('cách viết lại:', 'QĐ-100' if m.bam_goc_bat else 'cũ', '·', a.model, flush=True)
    m.doc_de_bat = m.doc_de_bat if a.doc == '' else a.doc in '12'; m.sap_de_bat = m.doc_de_bat and a.doc in ('', '2')
    chay_ket(m, a.ten, a.ra, S.loi.TuChoi, a.cach) if a.viec == 'ket' else chay_y(m, a.ra, S.loi.TuChoi, a.de); cham(a.ra)
    if tiep: sys.stdout.flush(); os.execv(sys.executable, [sys.executable, *tiep])      # thay hẳn tiến trình để trả bộ nhớ của mô hình thứ nhất
