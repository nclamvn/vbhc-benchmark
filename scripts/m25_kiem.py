"""QĐ-79 · Kiểm bộ đề m25 và bộ chấm. Mỗi phép kiểm có "răng": cấy lỗi vào thì phải báo."""
import copy, json, os, random, re, sys
GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [os.path.join(GOC, 'scripts')]
import m25_du_lieu as M, m25_cham as C
DAT, HONG = [], []
def k(ten, ok, them=''): (DAT if ok else HONG).append(ten); print('  đạt ' if ok else '  HỎNG', ten, '' if ok else them)
X = M.dung(); tat = [d for v in X.values() for d in v]; cap = lambda v: list(zip(v[::2], v[1::2])); tk = json.load(open(os.path.join(GOC, 'm25', 'thong_ke.json'), encoding='utf-8'))
import hashlib
k('dựng lại ra đúng từng byte', all(hashlib.sha256(''.join(json.dumps(d, ensure_ascii=False) + '\n' for d in v).encode()).hexdigest() == tk['sha256'][p] for p, v in X.items()))
k('đủ 300 cặp, chia 220 / 20 / 60', [len(X[p]) // 2 for p in ('hoc', 'kiem', 'giau')] == [220, 20, 60])
k('mỗi cặp: nhãn đích khác nhau, riêng cặp vô hại thì giống hệt', all(([n['ket_luan'] for n in a['nhan_dinh'] if n['dich']] == [n['ket_luan'] for n in b['nhan_dinh'] if n['dich']]) == (a['kieu'] == 'vo_hai') for a, b in cap(tat)))
k('cặp vô hại: mọi nhãn giữ nguyên', all([n['ket_luan'] for n in a['nhan_dinh']] == [n['ket_luan'] for n in b['nhan_dinh']] for a, b in cap(tat) if a['kieu'] == 'vo_hai'))
k('cặp chỉ khác một dữ kiện: lời đề khác nhau, trừ kiểu đổi lời nhận định', all((a['de'] == b['de']) == (a['kieu'] == 'loi_tuyet_doi') for a, b in cap(tat)))
k('hai kiểu chỉ có ở phần giấu', not {d['kieu'] for p in ('hoc', 'kiem') for d in X[p]} & set(M.CHI_GIAU))
k('không đề nào lặp', len({d['de'] + str([n['loi'] for n in d['nhan_dinh']]) for d in tat}) == len(tat))
k('mọi điều luật đưa kèm đều có trong kho', all(i in M.KHO.R for d in tat for i in d['luat'])); k('căn cứ của nhận định đích luôn được đưa kèm', all(any(i in d['luat'] for i in n['can_cu']) for d in tat for n in d['nhan_dinh'] if n['dich']))
ten = lambda v: {t for d in v if d['du_kien'] for t in [x['ten'] for x in d['du_kien']['nguoi']]}; k('tên người ở phần giấu không có trong phần học', not ten(X['giau']) & ten(X['hoc'] + X['kiem']), ten(X['giau']) & ten(X['hoc']))
gr = lambda s: {' '.join(w[i:i + 10]) for w in [s.split()] for i in range(len(w) - 10)}; de_k = set().union(*(gr(open(os.path.join(GOC, 'kiem_vu_viec', f), encoding='utf-8').read()) for f in os.listdir(os.path.join(GOC, 'kiem_vu_viec')) if f.endswith('.txt'))); k('không chép câu nào từ sáu đề kiểm vụ việc', not any(gr(d['de']) & de_k for d in tat))
# răng của phép kiểm đề
c = copy.deepcopy(next(x for x in cap(X['hoc']) if x[0]['kieu'] == 'tuoi_18')); c[0]['du_kien']['nguoi'][-1]['sinh'] = '1999-01-09'; k('răng: ngày sinh trong bảng dữ kiện khác lời đề thì bị bắt', bool(M.hop_le(c)))
c = copy.deepcopy(next(x for x in cap(X['hoc']) if x[0]['du_kien'])); t = c[0]['du_kien']['nguoi'][-1]; t['cha_me'] = []; k('răng: quên nối cha mẹ thì bị bắt', bool(M.hop_le(c)))
# bộ chấm
dung = {d['ma']: json.dumps({str(n['so']): {'chi_tiet': '', 'dieu': n['can_cu'][0].split('#')[1], 'ket_luan': n['ket_luan']} for n in d['nhan_dinh']}, ensure_ascii=False) for d in X['giau']}; r = C.cham(X['giau'], dung); k('trả lời đúng hết thì 60/60 cặp', r['cap_dat'] == {'dat': 60, 'tong': 60} and r['dung_dieu_o_dich']['dat'] == 120, r['cap_dat'])
for nh in C.NHAN: r = C.cham(X['giau'], {m: json.dumps({str(i): {'ket_luan': nh} for i in range(1, 5)}, ensure_ascii=False) for m in dung}); k(f'luôn trả lời "{nh}": cặp đổi kết quả không đạt cặp nào', all(v['dat'] == 0 for a, v in r['theo_kieu'].items() if a != 'vo_hai'), r['theo_kieu'])
R = random.Random(1); r = C.cham(X['giau'], {m: json.dumps({str(i): {'ket_luan': R.choice(C.NHAN[:2])} for i in range(1, 5)}, ensure_ascii=False) for m in dung}); k('đoán bừa chỉ đạt khoảng một phần tư', r['cap_dat']['dat'] <= 24, r['cap_dat'])
r = C.cham(X['giau'], {m: s[:len(s) // 2] for m, s in dung.items()}); k('câu trả lời cụt thì mất điểm, không làm hỏng chương trình', r['cap_dat']['dat'] < 60)
k('đọc được khối mã, danh sách, dấu phẩy thừa', C.doc('```json\n[{"so": 1, "ket_luan": "Sai."}, {"so": 2, "ket_luan": "Chưa đủ căn cứ",}]\n```') == {'1': {'so': 1, 'ket_luan': 'Sai'}, '2': {'so': 2, 'ket_luan': 'Chưa đủ căn cứ'}})
k('kết luận lạ thì không tính', C.doc('{"1": {"ket_luan": "Có thể"}}') == {})
print(f'{len(DAT)} đạt, {len(HONG)} hỏng'); sys.exit(1 if HONG else 0)
