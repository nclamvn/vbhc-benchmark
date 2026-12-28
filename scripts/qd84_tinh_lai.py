"""QĐ-84: tính lại khâu sau khi soạn bằng phần mềm mới nhất, từ bản thô mô hình đã sinh ở lượt QĐ-83 (KHÔNG sinh lại).
Dùng: python3 scripts/qd84_tinh_lai.py vao.jsonl ra.jsonl      (áp như nhau cho mọi mô hình)
      python3 scripts/qd84_tinh_lai.py --that                  (cho chạy trên văn bản thật: phần mềm có sửa nhầm văn bản đúng không)
Bài bị chặn lặp cắt giữa chừng thì tính từ bản đã viết tiếp ('moi'), vì phần viết tiếp cần mô hình."""
import json, os, sys
GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [os.path.join(GOC, x) for x in ('tro_ly', 'scripts', 'ban_soan_thao')]
import may_chu as S, phan_ket as PK, m13_y_chi_dao as Y
VV = {v['id']: v for v in Y.viec() if v['y_chi_dao']}; _BB = [os.path.join(GOC, x) for x in ('k3mp_b/de.jsonl', 'k3mp_c/de.jsonl')]
for _B in _BB:
    if os.path.exists(_B): VV.update({v['id']: v for v in map(json.loads, open(_B, encoding='utf-8'))})      # bộ đề của QĐ-86, QĐ-88


class M(S.MaySoan):
    def __init__(s): S.loi.Loi.__init__(s); s._xoa_ghi(); s.t = ''
    def _sinh(s, u, n, tien_do=None, tien_to='', **k): return s.t if not tien_to else ''


def chay(m, v, tho): m.t = tho; return m.soan_nhap(v['loai'], v['co_quan'], v['so_ky_hieu'], v['ngay'], v['trich_yeu'], ngoai_pham_vi=True, y_chi_dao=v['y_chi_dao'])
def lai(m, r):
    m.viet_san = r.get('viet_lai')
    kq = chay(m, VV[r['id']], r['tho'] if PK.NOI_NHAN.search(r['tho']) else r['moi'])
    return {**r, 'moi': kq['ban_nhap'], 'co': [[c['nhom'], c['ma'], c['doi_tuong'], c['giai_thich'][:60]] for c in kq['co']], 'bo': [[b['loai'], b['da_bo']] for b in kq['da_de_trong']],
            **{k: kq.get(k) for k in ('da_dien_han', 'chua_dua_vao', 'theo_dan', 'tu_them')}}


if __name__ == '__main__':
    m = M()
    if sys.argv[1] == '--that':
        DA = {x['id']: x['dap_an']['van_ban_tham_chieu'] for x in map(json.loads, open(os.path.join(GOC, 'm12/dap_an.jsonl')))}
        for i, v in VV.items():
            kq = chay(m, v, DA[i]); print(i, v['loai'], '|', [x for x in kq['theo_dan'] if not x.startswith('Khối ký')], '| điền', [x[0] for x in kq['da_dien_han']])
    else:
        with open(sys.argv[2], 'w') as f:
            for l in open(sys.argv[1]): f.write(json.dumps(lai(m, json.loads(l)), ensure_ascii=False) + '\n')
