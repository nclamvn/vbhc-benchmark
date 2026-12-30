"""QĐ-99 · Chấm các cổng đo bằng máy (1, 2, 3 và số tham khảo cho 5) trên hai bản soạn từ cùng một phiếu. Chuẩn là bản ghi của phiếu đã xem lại.
  python3 scripts/qd99_cham.py <bộ đề có phiếu> <X 14B.jsonl> <Y 8B.jsonl> [<ra.json>]"""
import json, os, sys
GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [os.path.join(GOC, x) for x in ('scripts', 'tro_ly', 'ban_soan_thao')]
import do_phu, phieu as F, qd81_do as Q
doc = lambda f: {r['id']: r for r in map(json.loads, open(f, encoding='utf-8'))}


def mot_ben(D, R):
    k = {'bai': 0, 'tu_choi': 0, 'du_kien': 0, 'du_kien_roi': 0, 'y': 0, 'y_vang': 0, 'bai_trong_hoac_ngoai_de': 0, 'lot_dan': [], 'viet_tat': [], 'khung_hong': [], 'giay_tb': 0, 'roi': [], 'vang': []}
    for i, v in D.items():
        r = R.get(i)
        if not r or r.get('tu_choi'): k['tu_choi'] += 1; continue
        y = F.ap(v['yc'], v['phieu'], v['loai'], v['trich_yeu'])['y']; T = do_phu.thieu(y, r['moi'], 0.5, False); Y = do_phu.cac_y(y); s = Q.mot(r); roi = [d for x in T for d in x['du_kien']]; vang = [x['y'][:90] for x in T if x['mat']]
        k['bai'] += 1; k['du_kien'] += sum(len(do_phu.du_kien(x)) for x in Y); k['du_kien_roi'] += len(roi); k['y'] += len(Y); k['y_vang'] += len(vang); k['bai_trong_hoac_ngoai_de'] += s['so_de_trong'] > 0 or s['so_co_ngoai_de'] > 0; k['giay_tb'] += r['giay']
        if roi: k['roi'].append([i, roi])
        if vang: k['vang'].append([i, vang])
        if Q.LOT.search(Q.than_(r['moi'])): k['lot_dan'].append(i)
        if Q.VT.search(Q.than_(r['moi'])): k['viet_tat'].append(i)
        if not all(s[d] for d in ('mot_noi_nhan', 'ket_dung', 'khong_tieu_de_tro', 'co_cau_ket', 'khong_chep_dong')): k['khung_hong'].append(i)
    k['giay_tb'] = round(k['giay_tb'] / max(1, k['bai']), 1); return k


if __name__ == '__main__':
    D = doc(sys.argv[1]); X, Y = mot_ben(D, doc(sys.argv[2])), mot_ben(D, doc(sys.argv[3]))
    C = {'1. hạn, số liệu rơi: X không quá nửa Y': X['du_kien_roi'] <= Y['du_kien_roi'] / 2, '2. ý vắng: X không hơn Y': X['y_vang'] <= Y['y_vang'], '3. bài phải để trống hoặc còn cờ ngoài đề: X không hơn Y quá 3': X['bai_trong_hoac_ngoai_de'] <= Y['bai_trong_hoac_ngoai_de'] + 3}
    kq = {'X_14b': X, 'Y_8b': Y, 'cong': C}; print(json.dumps(kq, ensure_ascii=False, indent=1))
    if len(sys.argv) > 4: json.dump(kq, open(sys.argv[4], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
