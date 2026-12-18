"""QĐ-64 · cổng ghi TRƯỚC khi chạy B4 (DECISIONS.md, QĐ-64). B4 thay v1.1 trong sản phẩm khi đạt đủ.
  python3 scripts/qd64_cong.py <nhãn ứng viên, mặc định B4_14b_m17> [tệp chấm mù cham_mu_<..>.json]
Đọc ket_qua/qd62/do_<nhãn>.json và ket_qua/qd64/do_<nhãn>.json. Mã thoát 0 đạt đủ, 3 trượt, 2 thiếu tệp."""
import json, os, sys
N = sys.argv[1] if len(sys.argv) > 1 else 'B4_14b_m17'
FMU = sys.argv[2] if len(sys.argv) > 2 else 'ket_qua/qd62/cham_mu_b4_v11.json'
def nap(f):
    if not os.path.exists(f): print('THIẾU', f); sys.exit(2)
    return json.load(open(f, encoding='utf-8'))
a, b, mu = nap(f'ket_qua/qd62/do_{N}.json'), nap(f'ket_qua/qd64/do_{N}.json'), nap(FMU)
CONG = [('don_vi', a['don_vi'], '<=', 0.178, 'tên cơ quan tự thêm giảm ≥ 10 điểm % so với B2 (27,8%)'),
        ('ten_nguoi', a['ten_nguoi'], '<=', 0.021, 'tên người tự thêm ≤ v1.1 (2,1%)'),
        ('ten_mau', b['ten_mau'], '<=', 0.010, 'tên mẫu "Nguyễn Văn A" ≤ 1% (B2: 2,1%)'),
        ('sdt_bia', b['sdt_bia'], '<=', 0.0, 'không bịa số điện thoại'),
        ('bat_ky', a['bat_ky'], '<=', 0.309, 'bài có thông tin tự thêm ≤ B2 (30,9%)'),
        ('dia_danh_ho_ten', a['dia_danh_ho_ten'], '<=', 0.02, '≤ 2%'), ('bo_truong_hong', a['bo_truong_hong'], '<=', 0.02, '≤ 2%'),
        ('T1', a['T1'], '>=', 97.4, 'T1 ≥ v1.1 − 1'), ('the_thuc', a['the_thuc'], '>=', 93.4, 'thể thức ≥ v1.1'),
        ('giay_tv', b['giay_tv'], '<=', 60, 'sinh trung vị ≤ 60 giây/bài trên M1 Max'),
        ('noi_dung_mu', mu['trung_binh'][mu['ung_vien']], '>=', round(mu['trung_binh'][mu['moc']] - 0.5, 2), 'nội dung chấm mù ≥ v1.1 − 0,5')]
dong = [{'chi_so': k, 'gia_tri': v, 'nguong': f'{op} {n}', 'y_nghia': y, 'dat': v is not None and (v <= n if op == '<=' else v >= n)} for k, v, op, n, y in CONG]
dat = all(x['dat'] for x in dong)
json.dump({'ung_vien': N, 'dat_du': dat, 'chi_tiet': dong, 'ghi_chu': 'ngưỡng theo DECISIONS QĐ-64, ghi trước khi chạy B4'},
          open(f'ket_qua/qd64/cong_{N}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for x in dong: print(('ĐẠT ' if x['dat'] else 'TRƯỢT ') + json.dumps(x, ensure_ascii=False))
print('=== KẾT LUẬN', N, 'ĐẠT ĐỦ' if dat else 'KHÔNG ĐẠT'); sys.exit(0 if dat else 3)
