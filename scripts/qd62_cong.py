"""QĐ-62 · xét cổng đã ghi TRƯỚC khi có kết quả (DECISIONS.md, mục QĐ-62). Không đổi ngưỡng ở đây sau khi có số.

  python3 scripts/qd62_cong.py b1   [ket_qua/qd62/do_B1_8b_l13.json] [ket_qua/qd62/cham_mu_b1_v6.json]
  python3 scripts/qd62_cong.py b2b3 [ket_qua/qd62/do_B2_14b_l13.json] [ket_qua/qd62/do_B3_8b_l13_goc.json] [chon_B2.json]

Mã thoát: 0 đạt đủ, 3 trượt ít nhất một cổng, 2 thiếu tệp. Tệp kết quả: ket_qua/qd62/cong_<b1|b2b3>.json"""
import json, sys, os

KQ = 'ket_qua/qd62'
MOC = 'ket_qua/qd62/do_v6_moc.json'
# B1 thay v6: ngưỡng tuyệt đối đã ghi (mốc v6 đo đúng: bất kỳ 77,3%; T1 98,2; thể thức 93,3)
B1 = [('bat_ky', '<=', 0.473), ('ten_nguoi', '<=', 0.020), ('dia_danh_ho_ten', '<=', 0.020), ('bo_truong_hong', '<=', 0.020),
      ('T1', '>=', 97.2), ('the_thuc', '>=', 92.3)]


def nap(f):
    if not os.path.exists(f): print('THIẾU', f); sys.exit(2)
    return json.load(open(f, encoding='utf-8'))


def xet(v, op, n): return v <= n if op == '<=' else v >= n


def b1(fdo=f'{KQ}/do_B1_8b_l13.json', fmu=f'{KQ}/cham_mu_b1_v6.json'):
    d, m, mu = nap(fdo), nap(MOC), nap(fmu)
    dong = [{'chi_so': k, 'B1': d[k], 'v6': m[k], 'nguong': f'{op} {n}', 'dat': xet(d[k], op, n)} for k, op, n in B1]
    dong.append({'chi_so': 'noi_dung_mu_0_6', 'B1': mu['trung_binh'][mu['ung_vien']], 'v6': mu['trung_binh'][mu['moc']],
                 'nguong': 'B1 ≥ v6 − 0,5', 'dat': mu['trung_binh'][mu['ung_vien']] >= mu['trung_binh'][mu['moc']] - 0.5})
    return dong


def b2b3(f2=f'{KQ}/do_B2_14b_l13.json', f3=f'{KQ}/do_B3_8b_l13_goc.json', fchon=None):
    a, b = nap(f2), nap(f3)
    hon_tt = a['the_thuc'] - b['the_thuc']; hon_bk = b['bat_ky'] - a['bat_ky']
    dong = [{'chi_so': 'the_thuc', 'B2': a['the_thuc'], 'B3': b['the_thuc'], 'chenh': round(hon_tt, 1), 'nguong': 'B2 − B3 ≥ 2'},
            {'chi_so': 'bat_ky', 'B2': a['bat_ky'], 'B3': b['bat_ky'], 'chenh_diem_pct': round(hon_bk * 100, 1), 'nguong': 'B3 − B2 ≥ 10 điểm %'}]
    hon = hon_tt >= 2 or hon_bk >= 0.10
    du_vong = True
    if fchon:
        c = nap(fchon); du_vong = c.get('val_loss') is not None
        dong.append({'chi_so': 'huan_luyen_xong', 'chon': c, 'dat': du_vong})
    dong.append({'chi_so': 'ket_luan', 'dat': hon and du_vong, 'nghia': '14B đáng dùng tiếp' if hon and du_vong else 'giữ 8B; ghi 14B làm kết quả phương pháp'})
    return dong


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a or a[0] not in ('b1', 'b2b3'): sys.exit(__doc__)
    dong = b1(*a[1:]) if a[0] == 'b1' else b2b3(*a[1:])
    dat = all(x.get('dat', True) for x in dong)
    json.dump({'nhanh': a[0], 'dat_du': dat, 'chi_tiet': dong, 'ghi_chu': 'ngưỡng theo DECISIONS QĐ-62, ghi trước khi có kết quả'},
              open(f'{KQ}/cong_{a[0]}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for x in dong: print(('ĐẠT ' if x.get('dat', True) else 'TRƯỢT ') + json.dumps(x, ensure_ascii=False))
    print('=== KẾT LUẬN', a[0], 'ĐẠT ĐỦ' if dat else 'KHÔNG ĐẠT'); sys.exit(0 if dat else 3)
