"""QĐ-72, QĐ-73 · đo một bản mới so thẳng với một bản cũ (B8 30B với B4 14B; B9 14B với B4; B8 với B9). Cổng ghi TRƯỚC khi huấn luyện, xem DECISIONS QĐ-72.
  python3 scripts/qd72_do.py do <nhãn> <tệp m3> <tệp m12> [tệp de_y]     → ket_qua/qd72/do_<nhãn>.json
  python3 scripts/qd72_do.py cong <nhãn 30B> <nhãn 14B>                  → bảng so và kết luận; mã thoát 0 đạt, 3 trượt"""
import json, os, re, subprocess, sys
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(G); sys.path[:0] = ['scripts', 'ban_soan_thao', 'tro_ly']


def con_lap(t):
    import chong_lap
    s = ''
    for d in t.split('\n'):
        s += d
        if chong_lap.lap_cum(s) is not None: return True
        s += '\n'
        if chong_lap.lap_dong(s) is not None: return True
    return False


def do(nhan, f3, f12, fy=None):
    import loi
    subprocess.run([sys.executable, 'scripts/do_qd62.py', nhan, f3, f12], check=True, stdout=subprocess.DEVNULL); subprocess.run([sys.executable, 'scripts/do_qd64.py', nhan, f3, f12], check=True, stdout=subprocess.DEVNULL)
    a = json.load(open(f'ket_qua/qd62/do_{nhan}.json', encoding='utf-8')); b = json.load(open(f'ket_qua/qd64/do_{nhan}.json', encoding='utf-8'))
    T1 = {json.loads(l)['id'] for f in ('m3/test_de.jsonl', 'm12/de.jsonl') for l in open(f, encoding='utf-8') if json.loads(l).get('nhiem_vu', 'T1') == 'T1'}
    x = [json.loads(l) for f in (f3, f12) for l in open(f, encoding='utf-8')]; x = [r['tra_loi'] for r in x if r['id'] in T1]
    kq = {'nhan': nhan, 'so_bai': len(x), **{k: a[k] for k in ('bat_ky', 'don_vi', 'ten_nguoi', 'T1', 'the_thuc')}, **{k: b[k] for k in ('ten_mau', 'sdt_bia', 'giay_tv')},
          'cut': round(sum(not re.search(r'N[ơo]i\s+nh[ậa]n', t) for t in x) / len(x), 3), 'lap': round(sum(map(con_lap, x)) / len(x), 3)}
    if fy:
        DE = {json.loads(l)['id']: json.loads(l)['de'] for l in open('m21/de_y.jsonl', encoding='utf-8')}; n = giao = sot = bs = tt = cut = lp = 0
        for r in map(json.loads, open(fy, encoding='utf-8')):
            de, t = DE[r['id']], r['tra_loi']; i = de.find('"…"):\n'); y = de[i + 6:de.find('Viết đủ các thành phần')]; n += 1
            b_ = re.sub(r'\s+', ' ', t); ng = {loi._iso_ngay(m) for m in loi.RE_NGAY_ND.finditer(b_)}
            for m in list(loi.RE_NGAY_ND.finditer(y)) + list(loi.RE_SO_LIEU.finditer(y)):   # hạn và số liệu được giao
                giao += 1; sot += not (loi._iso_ngay(m) in ng if m.re is loi.RE_NGAY_ND else re.sub(r'\s+', ' ', m.group(0)) in b_)
            bs += bool(loi.kiem_bo_sot(t, y)); m = re.search(r'Ngày ban hành:\s*ngày\s+(\d+)\s+tháng\s+(\d+)\s+năm\s+(\d+)', de)
            tt += any(c['nhom'] == 'khong_co_trong_dau_vao' for c in loi.kiem_noi_dung(t, de, f'{m[3]}-{int(m[2]):02d}-{int(m[1]):02d}', soan=True)); cut += 'Nơi nhận' not in t; lp += con_lap(t)
        kq['co_y'] = {'so_bai': n, 'han_so_lieu_giao': giao, 'bo_sot_han_so_lieu': round(sot / max(1, giao), 3), 'bai_bo_sot': round(bs / n, 3), 'bai_tu_them': round(tt / n, 3), 'cut': round(cut / n, 3), 'lap': round(lp / n, 3)}
    os.makedirs('ket_qua/qd72', exist_ok=True); json.dump(kq, open(f'ket_qua/qd72/do_{nhan}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print(json.dumps(kq, ensure_ascii=False))


def cong(a, b):
    A, B = (json.load(open(f'ket_qua/qd72/do_{x}.json', encoding='utf-8')) for x in (a, b)); d = []
    for k, chieu, le in (('bat_ky', -1, 0), ('don_vi', -1, 0), ('ten_nguoi', -1, .005), ('ten_mau', -1, .005), ('sdt_bia', -1, 0), ('cut', -1, 0), ('lap', -1, 0), ('T1', 1, .3), ('the_thuc', 1, 0), ('giay_tv', -1, 4)):
        d.append((k, A[k], B[k], (B[k] - A[k] if chieu < 0 else A[k] - B[k]) >= -le - 1e-9))
    if 'co_y' in A:
        y = A['co_y']; z = B.get('co_y')
        d.append(('có ý: bỏ sót hạn, số liệu', y['bo_sot_han_so_lieu'], '≤ 0,10' + (f" và ≤ {z['bo_sot_han_so_lieu']}" if z else ''), y['bo_sot_han_so_lieu'] <= .10 and (not z or y['bo_sot_han_so_lieu'] <= z['bo_sot_han_so_lieu'])))
        d.append(('có ý: bài tự thêm', y['bai_tu_them'], z['bai_tu_them'] if z else '≤ 0,15', y['bai_tu_them'] <= (z['bai_tu_them'] if z else .15)))
    for k, x, y, ok in d: print(f"{'ĐẠT  ' if ok else 'TRƯỢT'} {k:28} {a}={x}   {b}={y}")
    ok = all(x[3] for x in d); print('=== SỐ ĐO MÁY:', f'KHÔNG THUA {b} Ở CHỈ SỐ NÀO' if ok else 'CÒN THUA Ở ' + ', '.join(x[0] for x in d if not x[3])); return ok


if __name__ == '__main__':
    if len(sys.argv) < 4: sys.exit(__doc__)
    if sys.argv[1] == 'do': do(*sys.argv[2:])
    else: sys.exit(0 if cong(*sys.argv[2:4]) else 3)
