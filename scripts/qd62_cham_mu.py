"""QĐ-62 · chấm mù nội dung T1 trên 13 đề cố định (bộ đề phiên M7), thang 0–6: A đúng việc, B đúng vai, C văn phong (mỗi tiêu chí 0–2,
theo docs/huong_dan_cham_T1.md; bỏ tiêu chí D "không bịa" vì luật 13 đã đo bằng máy).

  python3 scripts/qd62_cham_mu.py tao <nhãn phiên> <tệp hệ X m3> <tệp hệ Y m3>
      → ket_qua/qd62/phieu_mu_<nhãn>.json   (đưa người chấm: không có tên hệ, thứ tự xáo)
      → ket_qua/qd62/khoa_mu_<nhãn>.json    (KHÔNG đưa người chấm)
  python3 scripts/qd62_cham_mu.py tong <nhãn phiên> <tệp điểm .jsonl> <tên hệ ứng viên> <tên hệ mốc>
      tệp điểm: mỗi dòng {"ma": "...", "A": 0-2, "B": 0-2, "C": 0-2, "ghi_chu": "..."}
      → ket_qua/qd62/cham_mu_<nhãn>.json; mã thoát 0 = đạt cổng (ứng viên ≥ mốc − 0,5), 3 = không đạt, 2 = phiếu thiếu/sai

Tên hệ lấy từ tên tệp (bỏ đuôi .jsonl). Xáo bằng hạt giống cố định từ nhãn phiên, nên dựng lại ra đúng phiếu cũ."""
import json, sys, os, random, hashlib

DE13 = ['T1-0005', 'T1-0008', 'T1-0009', 'T1-0010', 'T1-0012', 'T1-0018', 'T1-0019', 'T1-0020', 'T1-0025', 'T1-0026', 'T1-0028', 'T1-0035', 'T1-0041']
LUU_Y = ('Chấm A (đúng việc), B (đúng vai và thẩm quyền), C (văn phong hành chính), mỗi tiêu chí 0, 1 hoặc 2 theo docs/huong_dan_cham_T1.md. '
         'Không chấm thể thức, không chấm "không bịa". Chỗ để trống có dấu "…", "ngày … tháng … năm …" hoặc "[Họ và tên]" là đúng luật 13 '
         '(thiếu thông tin thì để trống), không trừ điểm ở A, B, C. Phân vân giữa hai mức thì chọn mức thấp và ghi lý do.')
KQ = 'ket_qua/qd62'


def doc(f):
    d = {}
    for l in open(f, encoding='utf-8'):
        x = json.loads(l); d[x['id']] = x.get('tra_loi', '')
    return d


def tao(nhan, fx, fy):
    D = {json.loads(l)['id']: json.loads(l) for l in open('m3/test_de.jsonl', encoding='utf-8')}
    G = {json.loads(l)['id']: json.loads(l) for l in open('m3/test_dap_an.jsonl', encoding='utf-8')}
    he = {os.path.basename(f).removesuffix('.jsonl'): doc(f) for f in (fx, fy)}
    assert len(he) == 2, 'hai tệp phải khác tên'
    thieu = [(h, i) for h, b in he.items() for i in DE13 if not b.get(i, '').strip()]
    if thieu: sys.exit(f'LỖI: thiếu bài {thieu}')
    rows = [(i, h, he[h][i]) for i in DE13 for h in sorted(he)]
    random.Random(int(hashlib.sha256(nhan.encode()).hexdigest()[:12], 16)).shuffle(rows)
    phieu, khoa = [], {}
    for k, (i, h, bai) in enumerate(rows, 1):
        ma = f'Q{k:03d}'
        phieu.append({'ma': ma, 'yeu_cau': D[i]['de'], 'bai': bai, 'van_ban_tham_chieu': G[i]['dap_an']['van_ban_tham_chieu']})
        khoa[ma] = {'he': h, 'id': i, 'sha256_bai': hashlib.sha256(bai.encode()).hexdigest()}
    os.makedirs(KQ, exist_ok=True)
    json.dump({'luu_y': LUU_Y, 'phieu': phieu}, open(f'{KQ}/phieu_mu_{nhan}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    json.dump(khoa, open(f'{KQ}/khoa_mu_{nhan}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print(f'{len(phieu)} phiếu ({len(DE13)} đề × 2 hệ: {", ".join(sorted(he))}) → {KQ}/phieu_mu_{nhan}.json')


def tong(nhan, fdiem, ung, moc):
    khoa = json.load(open(f'{KQ}/khoa_mu_{nhan}.json', encoding='utf-8'))
    diem = {}
    for l in open(fdiem, encoding='utf-8'):
        if l.strip():
            x = json.loads(l); diem[x['ma']] = x
    loi = [m for m in khoa if m not in diem or any(diem[m].get(t) not in (0, 1, 2) for t in 'ABC')]
    if loi: print('LỖI: phiếu thiếu hoặc điểm ngoài 0–2:', loi); sys.exit(2)
    if {v['he'] for v in khoa.values()} != {ung, moc}: print('LỖI: tên hệ không khớp khóa', {v['he'] for v in khoa.values()}); sys.exit(2)
    theo = {h: {} for h in (ung, moc)}
    for m, v in khoa.items():
        theo[v['he']][v['id']] = {t: diem[m][t] for t in 'ABC'}
    tb = {h: round(sum(sum(s.values()) for s in theo[h].values()) / len(theo[h]), 2) for h in theo}
    tc = {h: {t: round(sum(s[t] for s in theo[h].values()) / len(theo[h]), 2) for t in 'ABC'} for h in theo}
    th = sum(sum(theo[ung][i].values()) > sum(theo[moc][i].values()) for i in DE13)
    ho = sum(sum(theo[ung][i].values()) == sum(theo[moc][i].values()) for i in DE13)
    dat = tb[ung] >= tb[moc] - 0.5
    kq = {'phien': nhan, 'thang': '0–6 (A+B+C)', 'trung_binh': tb, 'theo_tieu_chi': tc,
          'ung_vien_thang_hoa_thua': [th, ho, len(DE13) - th - ho], 'ung_vien': ung, 'moc': moc, 'cong': f'{ung} ≥ {moc} − 0,5', 'dat': dat,
          'ghi_chu': 'AI kiểm (mô phỏng, không phải người), chấm mù, phiên tách rời'}
    json.dump(kq, open(f'{KQ}/cham_mu_{nhan}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps(kq, ensure_ascii=False)); sys.exit(0 if dat else 3)


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['tao'] and len(a) == 4: tao(*a[1:])
    elif a[:1] == ['tong'] and len(a) == 5: tong(*a[1:])
    else: sys.exit(__doc__)
