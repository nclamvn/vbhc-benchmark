#!/usr/bin/env python3
"""Răng 2 (QĐ-40): vòng có đáp án biết trước. Ngưỡng: độ đúng vai trên khối "chac" ≥ 99%.

1. Lấy 20 cây khối có vai biết trước: VB.khoiDocx(VB.dung(bản nháp m12)) trên ket_qua/m12/p20_v6_m11.jsonl (chỉ dùng vai
   làm đáp án; vai vb.js ánh xạ ngược sang bộ vai luoc_do qua anh_xa.json). Chọn có hạt giống 20261213, phân tầng
   CV 6 / TB 6 / QĐ 4 / CĐ 4, chỉ lấy cây có phần đầu và phần cuối.
2. Ba cây mang biến thể lệch thật (H_C §2a): nơi nhận cỡ 14; Điều đậm cả dòng; căn cứ in đứng.
3. Dựng .docx bằng ban_soan_thao/xuat_docx.tao_khoi, đổi sang PDF bằng `soffice --headless --convert-to pdf`
   (máy không có Times New Roman: LibreOffice thay bằng Liberation Serif, cùng số đo).
4. Chạy suy_nhan.py (v0.2) trên PDF; căn từng khối nhãn với chuỗi đáp án theo vị trí chữ; vai đáp án của khối = vai chiếm
   đa số ký tự của nó. Khối "chac" đúng ⇔ vai suy = vai đáp án và ≥ 90% ký tự căn được.
Dùng: python3 -I rang_vong_biet_truoc.py <thư_mục_làm_việc> [--ra kết_quả.json]
"""
import sys, os, re, json, random, subprocess, hashlib, zipfile, io, unicodedata
from collections import Counter
DIR = os.path.dirname(os.path.abspath(__file__)); GOC = os.path.abspath(os.path.join(DIR, '..', '..'))
sys.path.insert(0, DIR); sys.path.insert(0, os.path.join(GOC, 'ban_soan_thao'))
import suy_nhan as SN
import xuat_docx as XD

NFC = lambda s: unicodedata.normalize('NFC', s or '')
NGUONG = 0.99
NODE = r"""
const VB = require(process.argv[1]); const fs = require('fs');
const L = fs.readFileSync(process.argv[2], 'utf8').split('\n').filter(Boolean).map(JSON.parse);
const out = [];
for (const x of L) {
  const t = x.tra_loi;
  let loai = 'Công văn';
  if (/\n\s*CÔNG ĐIỆN\s*\n/.test(t)) loai = 'Công điện'; else if (/\n\s*QUYẾT ĐỊNH\s*\n/.test(t)) loai = 'Quyết định'; else if (/\n\s*THÔNG BÁO\s*\n/.test(t)) loai = 'Thông báo';
  const cay = VB.dung(t, loai);
  out.push({id: x.id, loai, co_dau: !!cay.dau, co_cuoi: !!(cay.cuoi && cay.cuoi.ky.length), ghi: cay.ghi, khoi: VB.khoiDocx(cay)});
}
process.stdout.write(JSON.stringify(out));
"""
LOAI_MA = {'Công văn': 'cong_van', 'Thông báo': 'thong_bao', 'Quyết định': 'quyet_dinh', 'Công điện': 'cong_dien'}


def dap_an(khoi, nguoc):
    """Cây khoiDocx -> danh sách (vai luoc_do, chữ) theo thứ tự cây."""
    V = lambda v: nguoc.get(v, '(khong_anh_xa:%s)' % v)
    A = []
    for b in khoi:
        v = b['vai']
        if v == 'dau':
            for x in b.get('cq') or []: A.append((V('dau.cq'), x['chu']))
            for k, ten in (('so', 'dau.so'), ('qh', 'dau.qh'), ('tn', 'dau.tn'), ('dd', 'dau.dd'), ('vv', 'vv'), ('khan', 'khan')):
                if b.get(k): A.append((V(ten), b[k]))
        elif v == 'kinh_gui':
            if b.get('muc') and not b.get('mot'):
                A.append((V('kinh_gui'), 'Kính gửi:')); A += [(V('kinh_gui.muc'), m) for m in b['muc']]
            else: A.append((V('kinh_gui'), b['chu']))
        elif v == 'dien':
            A.append((V('dien'), b['chu'])); A += [(V('dien.muc'), m) for m in b.get('muc') or []]
        elif v == 'cuoi':
            for x in b.get('nn') or []: A.append((V(x['vai']), x['chu']))
            for x in b.get('ky') or []: A.append((V('ky'), x))
            A.append((V('hoTen'), b.get('ho_ten') or '[Họ và tên]'))
        elif v == 'doan_trai': A.append((V('vv'), b['chu']))
        else: A.append((V(v), b.get('chu', '')))
    return A


def bien_the(docx, kieu):
    z = zipfile.ZipFile(io.BytesIO(docx)); doc = z.read('word/document.xml').decode('utf-8')
    if kieu == 'nn_co_14':   # nơi nhận cỡ 14 (như 599/TB-VPCP): mọi run cỡ 11 trong bảng phần cuối thành 14
        i = doc.rfind('<w:tbl>'); doc = doc[:i] + doc[i:].replace('<w:sz w:val="22"/><w:szCs w:val="22"/>', '<w:sz w:val="28"/><w:szCs w:val="28"/>')
    elif kieu == 'dieu_dam_ca_dong':   # Điều đậm cả dòng (như 2353/QĐ-TTg): run thứ hai của đoạn Điều cũng đậm
        doc = re.sub(r'(<w:r><w:rPr><w:sz w:val="28"/><w:szCs w:val="28"/><w:b/><w:bCs/></w:rPr><w:t xml:space="preserve">Điều \d+\.</w:t></w:r><w:r><w:rPr><w:sz w:val="28"/><w:szCs w:val="28"/>)',
                     r'\1<w:b/><w:bCs/>', doc)
    elif kieu == 'can_cu_dung':   # căn cứ in đứng
        doc = doc.replace('<w:i/><w:iCs/></w:rPr><w:t xml:space="preserve">Căn cứ', '</w:rPr><w:t xml:space="preserve">Căn cứ').replace('<w:i/><w:iCs/></w:rPr><w:t xml:space="preserve">Xét', '</w:rPr><w:t xml:space="preserve">Xét').replace('<w:i/><w:iCs/></w:rPr><w:t xml:space="preserve">Theo', '</w:rPr><w:t xml:space="preserve">Theo')
    b = io.BytesIO()
    with zipfile.ZipFile(b, 'w', zipfile.ZIP_DEFLATED) as o:
        for it in z.infolist(): o.writestr(it, doc if it.filename == 'word/document.xml' else z.read(it.filename))
    return b.getvalue()


def can(A, nhan):
    """Căn chữ khối nhãn vào chuỗi đáp án (bỏ khoảng trắng). Trả về vai đáp án theo từng ký tự đã căn của mỗi khối."""
    s = ''; vai = []
    for v, t in A:
        t = re.sub(r'\s+', '', NFC(t)); s += t; vai += [v] * len(t)
    dung = [False] * len(s); con = 0
    def tim(t, xa):
        nonlocal con
        best, kc = -1, 10 ** 9; j = s.find(t, max(0, con - 1500))
        while 0 <= j <= con + 4000:
            if not any(dung[j:j + len(t)]):
                d = j - con if j >= con else (con - j) * 1.5
                if d < kc: kc, best = d, j
                if j >= con: break
            j = s.find(t, j + 1)
        return best if best >= 0 and kc <= xa else -1
    manh = sorted([(d['hang'], d['bbox'][0], i, d['chu']) for i, k in enumerate(nhan['khoi']) for d in k['dong']])
    theo = [[] for _ in nhan['khoi']]; tong = [0] * len(nhan['khoi']); het = [-1] * len(manh)
    for _, _, i, chu in manh: tong[i] += len(re.sub(r'\s+', '', NFC(chu)))
    for luot in (1, 2):   # mảnh dài trước, mảnh ngắn sau (giống doi_chieu.js)
        for idx, (_, _, i, chu) in enumerate(manh):
            t = re.sub(r'\s+', '', NFC(chu))
            if (luot == 1) != (len(t) >= 12) or het[idx] >= 0: continue
            if luot == 2:
                k = idx - 1
                while k >= 0 and het[k] < 0: k -= 1
                con = het[k] if k >= 0 else 0
            j = tim(t, 4000 if len(t) >= 3 else 300)
            if j >= 0:
                for q in range(j, j + len(t)): dung[q] = True; theo[i].append(vai[q])
                con = j + len(t); het[idx] = con
        if luot == 2:
            for idx, (_, _, i, chu) in enumerate(manh):
                if het[idx] >= 0: continue
                k = idx - 1
                while k >= 0 and het[k] < 0: k -= 1
                con = het[k] if k >= 0 else 0
                for w in NFC(chu).split():
                    jw = tim(w, 600 if len(w) >= 3 else 120)
                    if jw >= 0:
                        for q in range(jw, jw + len(w)): dung[q] = True; theo[i].append(vai[q])
                        con = jw + len(w); het[idx] = con
    return theo, tong


def main():
    a = sys.argv[1:]; ra = None
    if '--ra' in a: i = a.index('--ra'); ra = a[i + 1]; del a[i:i + 2]
    lam = os.path.abspath(a[0] if a else '/tmp/rang_vong'); os.makedirs(lam, exist_ok=True)
    nguoc = {}
    for vai, ds in json.load(open(os.path.join(DIR, 'anh_xa.json'), encoding='utf-8'))['anh_xa'].items():
        for v in ds: nguoc[v] = vai
    nguoc['nn_o12'] = 'o12'
    jsonl = os.path.join(GOC, 'ket_qua', 'm12', 'p20_v6_m11.jsonl'); vbjs = os.path.join(GOC, 'ban_soan_thao', 'vb.js')
    p = subprocess.run(['node', '-e', NODE, vbjs, jsonl], capture_output=True, check=True)
    cay = [c for c in json.loads(p.stdout) if c['co_dau'] and c['co_cuoi']]
    rng = random.Random(20261213); chon = []
    for loai, n in (('Công văn', 6), ('Thông báo', 6), ('Quyết định', 4), ('Công điện', 4)):
        ds = sorted([c for c in cay if c['loai'] == loai], key=lambda c: c['id']); chon += rng.sample(ds, min(n, len(ds)))
    # biến thể: QĐ đầu -> Điều đậm cả dòng, QĐ thứ hai -> căn cứ in đứng, TB đầu -> nơi nhận cỡ 14
    bt = {}
    qd = [c for c in chon if c['loai'] == 'Quyết định']; tb = [c for c in chon if c['loai'] == 'Thông báo']
    if qd: bt[qd[0]['id']] = 'dieu_dam_ca_dong'
    if len(qd) > 1: bt[qd[1]['id']] = 'can_cu_dung'
    if tb: bt[tb[0]['id']] = 'nn_co_14'
    tong = Counter(); chi_tiet = []; sai = []
    for c in chon:
        ma = 'vong_' + c['id']; kt = bt.get(c['id'], 'thuong')
        docx = XD.tao_khoi(c['khoi'], c['loai'])
        if kt != 'thuong': docx = bien_the(docx, kt)
        fd = os.path.join(lam, ma + '.docx'); open(fd, 'wb').write(docx)
        subprocess.run(['soffice', '--headless', '--convert-to', 'pdf', '--outdir', lam, fd], capture_output=True, check=True, timeout=180)
        nhan = SN.chay(os.path.join(lam, ma + '.pdf'), lam, LOAI_MA[c['loai']], ma)
        A = dap_an(c['khoi'], nguoc)
        theo, tg = can(A, nhan)
        d = Counter()
        for k, vs, n in zip(nhan['khoi'], theo, tg):
            if k['vai'] == 'khac': continue
            d['khoi_' + k['do_tin']] += 1
            if not vs: va, phu = '(khong_can)', 0.0
            else: va, phu = Counter(vs).most_common(1)[0][0], len(vs) / max(n, 1)
            dung = va == k['vai'] and phu >= 0.9
            d['dung_' + k['do_tin']] += dung
            if not dung and k['do_tin'] == 'chac': sai.append({'cay': c['id'], 'bien_the': kt, 'vai_suy': k['vai'], 'vai_dap_an': va, 'phu': round(phu, 2), 'chu': k['chu'][:70]})
        d['khoi_dap_an'] = len(A)
        tong.update(d); chi_tiet.append({'cay': c['id'], 'loai': c['loai'], 'bien_the': kt, **d})
        print(f"{c['id']} {c['loai']:10s} {kt:17s} chac {d['dung_chac']}/{d['khoi_chac']}  vua {d['dung_vua']}/{d['khoi_vua']}  khong_ro {d['khoi_khong_ro']}  (đáp án {len(A)} khối)")
    ty = tong['dung_chac'] / tong['khoi_chac'] if tong['khoi_chac'] else 0
    dat = ty >= NGUONG and len(chon) == 20
    kq = {'rang': 'rang_vong_biet_truoc', 'nguong': NGUONG, 'so_cay': len(chon), 'khoi_chac': tong['khoi_chac'], 'dung_chac': tong['dung_chac'],
          'ty_le_chac': round(ty, 4), 'khoi_vua': tong['khoi_vua'], 'dung_vua': tong['dung_vua'], 'khoi_khong_ro': tong['khoi_khong_ro'],
          'khoi_dap_an': tong['khoi_dap_an'], 'ket_qua': 'ĐẠT' if dat else 'HỎNG', 'sai_chac': sai, 'chi_tiet': chi_tiet,
          'phien_ban': {'suy_nhan': SN.sha256_tep(SN.DUONG_SCRIPT), 'xuat_docx': SN.sha256_tep(XD.__file__), 'vb_js': SN.sha256_tep(vbjs),
                        'soffice': subprocess.run(['soffice', '--version'], capture_output=True).stdout.decode().strip(), 'rang': SN.sha256_tep(os.path.abspath(__file__))}}
    if ra: json.dump(kq, open(ra, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f"rang_vong_biet_truoc: chac {tong['dung_chac']}/{tong['khoi_chac']} = {ty:.4f} (ngưỡng {NGUONG}) -> {kq['ket_qua']}")
    for x in sai: print('  SAI', x)
    sys.exit(0 if dat else 1)


if __name__ == '__main__':
    main()
