"""QĐ-80 · Thử đường soạn của trợ lý với mô hình thật trên các đề loại Quyết định của m12: có đủ các điều và Nơi nhận không.
  python3 scripts/thu_phan_ket.py --model <gốc> --adapter <phần huấn luyện> --ra <tệp.jsonl>      chạy (dán lại thì làm tiếp)
  python3 scripts/thu_phan_ket.py --cham <tệp.jsonl>                                              đếm
Mỗi đề ghi: thô (lúc bộ chặn lặp dừng), bản cũ (nhảy tới Nơi nhận) và bản mới. Không dùng để xét cổng mô hình."""
import argparse, json, os, re, sys, time
GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [os.path.join(GOC, 'tro_ly'), os.path.join(GOC, 'ban_soan_thao')]
import phan_ket


def de_():
    lay = lambda ten, s: (re.search(r'^- ' + ten + r': (.*)$', s, re.M) or [0, ''])[1].strip()
    for l in open(os.path.join(GOC, 'm12/de.jsonl'), encoding='utf-8'):
        d = json.loads(l)
        if d['nhiem_vu'] != 'T1' or 'loại "Quyết định (cá biệt)"' not in d['de']: continue
        n = re.search(r'(\d+) tháng (\d+) năm (\d+)', lay('Ngày ban hành', d['de']))
        yield d['id'], ('Quyết định (cá biệt)', lay('Cơ quan ban hành', d['de']), lay('Số, ký hiệu', d['de']), f'{n[3]}-{int(n[2]):02d}-{int(n[1]):02d}', lay('Trích yếu nội dung', d['de']))


def chi_so(t):
    so = [int(x) for x in phan_ket.DIEU.findall(t)]
    return {'co_dieu': bool(so), 'co_thi_hanh': bool(phan_ket.THI_HANH.search(t)), 'co_noi_nhan': bool(phan_ket.NOI_NHAN.search(t)), 'dieu_dung_thu_tu': so[:1] == [1] and all(b - a == 1 for a, b in zip(so, so[1:]))}


def cham(tep):
    R = [json.loads(l) for l in open(tep, encoding='utf-8')]; loi_ = [r for r in R if r.get('loi')]; R = [r for r in R if not r.get('loi')]; S = [r for r in R if r['noi_dieu']]
    kq = {'bai': len(R), 'loi': len(loi_), 'phai_viet_tiep_dieu': len(S), 'id_viet_tiep': [r['id'] for r in S]}
    for b in ('cu', 'moi'): kq[b] = {k: sum(chi_so(r[b])[k] for r in R) for k in ('co_dieu', 'co_thi_hanh', 'co_noi_nhan', 'dieu_dung_thu_tu')}
    kq['giay_tb'] = round(sum(r['giay'] for r in R) / max(1, len(R)), 1); print(json.dumps(kq, ensure_ascii=False, indent=1)); return kq


def chay(m, ra):
    import may_chu as S
    xong = {json.loads(l)['id'] for l in open(ra, encoding='utf-8')} if os.path.exists(ra) else set(); D = list(de_()); goc = type(m).viet_tiep_cuoi
    for i, (ma, vao) in enumerate(D, 1):
        if ma in xong: continue
        g = {}
        def noi(cb, tho, cham_het=False, tien_do=None): g.update(tho=tho, cb=cb); return goc(m, cb, tho, cham_het, tien_do)
        m.viet_tiep_cuoi = noi; t0 = time.time()
        try:
            kq = m.soan_nhap(*vao); r = {'id': ma, 'tho': g['tho'], 'moi': kq['ban_nhap'], 'noi_dieu': list(m.noi_dieu), 'co': [[c['nhom'], c['ma'], c['doi_tuong']] for c in kq['co']], 'giay': round(time.time() - t0, 1)}
            r['cu'] = S.loi.May.viet_tiep_cuoi(m, g['cb'], g['tho'], True)[0] if r['noi_dieu'] else r['moi']
        except S.loi.TuChoi as e: r = {'id': ma, 'loi': str(e)}
        with open(ra, 'a', encoding='utf-8') as f: f.write(json.dumps(r, ensure_ascii=False) + '\n')
        print(f'{i}/{len(D)} {ma} {r.get("giay", "")} giây' + (f' · viết tiếp từ Điều {r["noi_dieu"][0]}' if r.get('noi_dieu') else '') + (' · ' + r['loi'] if r.get('loi') else ''), flush=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--model'); p.add_argument('--adapter'); p.add_argument('--ra'); p.add_argument('--cham'); a = p.parse_args()
    if a.cham: cham(a.cham); sys.exit()
    a.ra = os.path.abspath(os.path.expanduser(a.ra)); import may_chu as S, mo_hinh
    chay(S.MaySoan(mo_hinh.MoHinh(os.path.expanduser(a.model), os.path.expanduser(a.adapter))), a.ra); cham(a.ra)
