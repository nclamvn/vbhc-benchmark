"""QĐ-64 · đo thêm hai thói quen của 14B mà bộ bắt QĐ-61 không tách riêng, trên cùng 194 bài (41 đề m3 T1 + 153 đề m12):
  ten_mau : bài có họ tên MẪU kiểu "Ông Nguyễn Văn A", "Bà Trần Thị B", "đồng chí Lê Văn C" (tên kết bằng một chữ cái in hoa)
  sdt_bia : bài có số điện thoại (0xxxxxxxxx, +84…) không có trong lời yêu cầu
  giay_tv : thời gian sinh trung vị mỗi bài (giây), nếu tệp có trường "giay"
  python3 scripts/do_qd64.py <nhãn> <tệp m3> <tệp m12>   → ket_qua/qd64/do_<nhãn>.json (gộp cả số đo do_qd62.py nếu có ket_qua/qd62/do_<nhãn>.json)"""
import json, os, re, statistics, sys

RE_MAU = re.compile(r'(?:Ông|Bà|ông|bà|[Đđ]ồng chí|Đ/c|đ/c)\s+(?:[A-ZĐ][a-zà-ỹđ]+\s+){1,3}[A-ZĐ](?![\wà-ỹđ])')
RE_DT = re.compile(r'(?<![\d.])(?:\+84|0)(?:\s?\d){9,10}(?!\d)')


def do(nhan, f3, f12):
    D = {}
    for f in ('m3/test_de.jsonl', 'm12/de.jsonl'):
        for l in open(f, encoding='utf-8'):
            x = json.loads(l); D[x['id']] = x
    n = mau = dt = 0; giay = []; vd = {'ten_mau': [], 'sdt_bia': []}
    for f in (f3, f12):
        for l in open(f, encoding='utf-8'):
            r = json.loads(l)
            if r['id'] not in D or D[r['id']].get('nhiem_vu', 'T1') != 'T1': continue
            n += 1; t = r.get('tra_loi', ''); de = D[r['id']]['de']
            if RE_MAU.search(t): mau += 1; vd['ten_mau'].append(r['id'])
            so_de = {re.sub(r'\D', '', m.group(0)) for m in RE_DT.finditer(de)}
            if any(re.sub(r'\D', '', m.group(0)) not in so_de for m in RE_DT.finditer(t)): dt += 1; vd['sdt_bia'].append(r['id'])
            if isinstance(r.get('giay'), (int, float)): giay.append(r['giay'])
    kq = {'nhan': nhan, 'so_bai': n, 'ten_mau': round(mau / n, 3), 'sdt_bia': round(dt / n, 3),
          'giay_tv': round(statistics.median(giay), 1) if giay else None, 'vi_du': vd}
    q62 = f'ket_qua/qd62/do_{nhan}.json'
    if os.path.exists(q62): kq['qd62'] = {k: v for k, v in json.load(open(q62, encoding='utf-8')).items() if k != 'nhan'}
    os.makedirs('ket_qua/qd64', exist_ok=True)
    json.dump(kq, open(f'ket_qua/qd64/do_{nhan}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in kq.items() if k not in ('vi_du', 'qd62')}, ensure_ascii=False))


if __name__ == '__main__':
    if len(sys.argv) != 4: sys.exit(__doc__)
    do(*sys.argv[1:])
