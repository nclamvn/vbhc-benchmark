"""QĐ-112 · Đo xác nhận bằng ĐÚNG trợ lý: nạp mô hình và phần huấn luyện y như lệnh mở trợ lý trên Mac, đưa từng lời giao việc qua MaySoan.doc_truoc, ghi lại mọi câu hỏi, câu trả lời, phiếu, chỗ tô. Không soạn văn bản, không gọi mạng.
  python3 scripts/qd112_do.py <đề.jsonl> <mô hình> <phần huấn luyện> <phần học đọc đề> <ra.jsonl>"""
import json, os, sys, time
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(G); sys.path[:0] = [G + '/tro_ly', G + '/ban_soan_thao', G + '/scripts']


def main(de, model, adapter, hoc_doc, ra, mh=None):
    import may_chu, mo_hinh, phieu, doc_de, chu_tat
    V = [json.loads(l) for l in open(de, encoding='utf-8')]; xong = {json.loads(l)['id'] for l in open(ra, encoding='utf-8')} if os.path.exists(ra) else set(); t0 = time.time()
    m = may_chu.MaySoan(mh or mo_hinh.MoHinh(os.path.expanduser(model), os.path.expanduser(adapter), os.path.expanduser(hoc_doc))); print(f'nạp xong {time.time() - t0:.0f} giây; đọc đề bằng mô hình: {"BẬT" if m.doc_de_bat else "TẮT, DỪNG"}', flush=True)
    if not m.doc_de_bat: raise SystemExit('trợ lý đang tắt phần đọc đề bằng mô hình')
    m.hoi_tat_bat = m.do_chac_bat = True; goc = m._sinh_goc; GHI = []
    def sinh(tin, n, bo=None): t = time.time(); x = goc(tin, n, bo); GHI.append({'loi': doc_de.ma_loi(tin), 'bo': bo or '', 'ra': x, 'giay': round(time.time() - t, 1)}); return x
    m._sinh_goc = sinh
    for n, v in enumerate(V, 1):
        if v['id'] in xong: continue
        GHI.clear(); t = time.time(); m.diem_tho = m.b11 = None; yc, p = m.doc_truoc(v['loai'], v['co_quan'], v['trich_yeu'], v['y_chi_dao']); s = phieu.soat(v['y_chi_dao'], p, v['loai'], v['trich_yeu'], (m.doc or {}).get('mau') or (), m.chac)
        r = {'id': v['id'], 'loai': v['loai'], 'hoi': list(GHI), 'tat': chu_tat.con_tat(v['y_chi_dao']), 'nghia': dict(chu_tat.NGHIA), 'diem': m.diem_tho, 'b11': m.b11, 'phieu': p, 'soat': s, 'giay': round(time.time() - t, 1)}
        with open(ra, 'a', encoding='utf-8') as f: f.write(json.dumps(r, ensure_ascii=False) + '\n')
        print(f"{n}/{len(V)} {v['id']} {len((m.diem_tho or {}).get('cau') or [])} câu, tô {sum(len(x) for o in ('boi_canh', 'viec') for x in s[o])}, chữ tắt {sum(bool(x) for x in chu_tat.NGHIA.values())}/{len(r['tat'])}, {r['giay']:.0f} giây", flush=True)


if __name__ == '__main__': main(*sys.argv[1:6])
