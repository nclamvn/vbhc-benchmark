"""QĐ-99 · Gói đọc mù cho từng người: thứ tự đề và tên X/Y xáo riêng. python3 scripts/qd99_mu.py <bộ đề có phiếu> <14B.jsonl> <8B.jsonl> <thư mục ra> <hạt người 1> <hạt người 2>"""
import json, os, random, sys
GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [os.path.join(GOC, x) for x in ('tro_ly', 'ban_soan_thao')]
import phieu as F
doc = lambda f: {r['id']: r for r in map(json.loads, open(f, encoding='utf-8'))}
TEN = (os.environ.get('TEN') or '14b,8b').split(',')      # QĐ-100: TEN=moi,cu
D, A, B = doc(sys.argv[1]), doc(sys.argv[2]), doc(sys.argv[3]); ra = sys.argv[4]


def phieu(v):
    p = F._tach_ket(F.sach(v['phieu'])); d = lambda L: [('  + ' if x['c'] else '- ') + x['t'] for x in L]
    return '\n'.join(([f"- Trích yếu: {p['ty']}"] if p.get('ty') else []) + ([f"- Kính gửi: {p['gui']}"] if p['gui'] and v['loai'] != 'Thông báo' else []) + ([f"- Cuộc họp: {p['hop']}"] if p['hop'] else []) + ([f"- Dự: {p['du']}"] if p['du'] else []) + d(p['boi_canh']) + ([f"- {p['cau_dan']}:"] if p['cau_dan'] else []) + d(p['viec']) + ([f"- (câu kết) {p['ket']}"] if p['ket'] else [])) + f"\n* Người ký: {(p['ky_chuc'] + ' ' + p['ky_ten']).strip() or '(không nói)'}\n* Nơi nhận thêm: {'; '.join(p['nhan']) or '(không nói)'}"


for n, hat in ((1, sys.argv[5]), (2, sys.argv[6])):
    rd = random.Random(int(hat)); I = [i for i in D if not (A.get(i, {}).get('tu_choi') or B.get(i, {}).get('tu_choi')) and i in A and i in B]; rd.shuffle(I); khoa, out = {}, []
    for i in I:
        v = D[i]; C = [(TEN[0], A[i]['moi']), (TEN[1], B[i]['moi'])]; rd.shuffle(C); khoa[i] = [c for c, _ in C]
        out.append(f"## {i} · {v['loai']} · {v['co_quan']}\nTrích yếu: {v['trich_yeu']}\n\n### ĐỀ\n{v['y_chi_dao'].strip()}\n\n### PHIẾU\n{phieu(v)}\n" + ''.join(f"\n### BẢN {t}\n{b.strip()}\n" for t, (_, b) in zip('XY', C)))
    os.makedirs(f'{ra}/n{n}', exist_ok=True); m = (len(out) + 1) // 2
    for k in (0, 1): open(f'{ra}/n{n}/goi{k + 1}.md', 'w', encoding='utf-8').write('\n\n'.join(out[k * m:(k + 1) * m]))
    json.dump(khoa, open(f'{ra}/khoa{n}.json', 'w')); print('người', n, len(out), 'cặp')
