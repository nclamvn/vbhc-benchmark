"""QĐ-113 · Hỏi nghĩa chữ tắt rồi hỏi lại dạng chọn một trong các nghĩa có thật, bằng đúng lớp của trợ lý. Chỉ đọc, không soạn, không gọi mạng.
  python3 scripts/qd113_do.py <việc.jsonl> <mô hình> <phần huấn luyện> <phần học đọc đề> <đầu tên tệp ra>
Việc: id, loai, co_quan, trich_yeu, y_chi_dao, ra (câu trả lời đã có từ QĐ-112, hoặc null thì hỏi mới). Ra hai tệp: _hoc.jsonl (bộ L, N, P đã mở) và _q.jsonl (bộ mới, chỉ mở sau khi khóa ngưỡng)."""
import json, os, sys, time
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(G); sys.path[:0] = [G + '/tro_ly', G + '/ban_soan_thao', G + '/scripts']


def main(viec, model, adapter, hoc_doc, dau, mh=None):
    import may_chu, mo_hinh, chu_tat as T
    V = [json.loads(l) for l in open(viec, encoding='utf-8')]; F = {b: f'{dau}_{b}.jsonl' for b in ('hoc', 'q')}; xong = {json.loads(l)['id'] for f in F.values() if os.path.exists(f) for l in open(f, encoding='utf-8')}; t0 = time.time()
    m = may_chu.MaySoan(mh or mo_hinh.MoHinh(os.path.expanduser(model), os.path.expanduser(adapter), os.path.expanduser(hoc_doc))); print(f'nạp xong {time.time() - t0:.0f} giây', flush=True)
    for n, v in enumerate(V, 1):
        if v['id'] in xong: continue
        y = v['y_chi_dao']; tat = T.con_tat(y); t = time.time(); ra = v.get('ra'); moi = ra is None
        if moi: ra = m._sinh_goc(T.hoi(y, v['loai'], v['co_quan'], v['trich_yeu'], tat), 16 * len(tat) + 30) if tat else ''
        t1 = time.time(); N = T.doc_nghia(ra, tat); Q, d = m._chon_tat(y, v['loai'], v['co_quan'], v['trich_yeu'], N, tat) if tat else ([], [])
        with open(F['q' if v['id'].startswith('Q') else 'hoc'], 'a', encoding='utf-8') as f: f.write(json.dumps({'id': v['id'], 'tat': tat, 'ra': ra, 'hoi': Q, 'diem': d, 'giay': [round(t1 - t, 1) if moi else None, round(time.time() - t1, 1)]}, ensure_ascii=False) + '\n')
        print(f"{n}/{len(V)} {v['id']} {len(tat)} chữ tắt, hỏi lại {len(Q)}, {time.time() - t:.1f} giây", flush=True)


if __name__ == '__main__': main(*sys.argv[1:6])
