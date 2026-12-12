"""Quét trước khi chia sẻ kho (QĐ-25, QĐ-49). Chạy trên máy có kho v7 cục bộ; không ghi văn bản kho v7 ra đâu, chỉ in tên tệp và số đếm.
  1. Văn bản chỉ có ở kho v7: lấy mẫu đoạn 15 chữ của các văn bản kho v7 không thuộc kho v4 (mỗi văn bản một đoạn mỗi 7 chữ),
     bỏ đoạn cũng có trong kho v4 hoặc ở từ hai văn bản v7 trở lên (câu khuôn chung), rồi tìm trong mọi tệp chữ đang được Git theo dõi
     (giải nén .xz, đọc chuỗi trong JSON). Cũng bỏ đoạn có trong danh mục công khai tên văn bản quy phạm (văn bản dẫn tên luật, nghị định). Một văn bản v7 coi là bị chép khi tệp chứa từ NGUONG_DOAN đoạn riêng của nó (khoảng 50 chữ liền trở lên).
     Báo tệp chép từ NGUONG_VB văn bản v7 trở lên. Đối chứng âm: tệp kết quả trước 27/11 (trước khi có kho v7) phải không bị báo.
  2. Bí mật: mẫu khoá API, token, mật khẩu.
  python3 scripts/quet_cong_bo.py [--v4 đường_dẫn_toàn_văn_v4.jsonl] → thoát mã 2 nếu có tệp bị báo.
Răng: python3 scripts/quet_cong_bo.py --rang (cài đoạn của 3 văn bản chỉ có ở v7 vào một tệp tạm, phải bị báo; tệp sạch không bị báo)."""
import json, lzma, os, re, subprocess, sys, glob, tempfile, collections
GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(GOC)
N, BUOC, NGUONG_DOAN, NGUONG_VB = 15, 7, 5, 3   # đối chứng âm: m7 (dựng trước khi có kho v7) khớp 1 văn bản; m8_6000/valid khớp 2, cả hai là bản gần trùng văn bản v4
# Tệp chỉ mang siêu dữ liệu của văn bản v7 (mã, trích yếu, số hiệu viện dẫn), không mang toàn văn: được miễn, vẫn in ra để người chia sẻ biết (QĐ-49).
MIEN = {'m8/dong_vien_dan.json': 'mã văn bản, trích yếu, số hiệu viện dẫn', 'm8/dong_vien_dan_c.json': 'mã văn bản, trích yếu, số hiệu viện dẫn',
        'm11/dong_vien_dan_mo_rong.json': 'mã văn bản, trích yếu, số hiệu viện dẫn'}
CHI_MUC_CONG_KHAI = ('kho_v4/chi_muc_van_ban_v4.csv.xz', 'm11/chi_muc_mo_rong.csv.xz', 'm3/chi_muc_kiem_trung_thuc.csv.xz')
TU = lambda s: re.findall(r'\w+', (s or '').lower())

def doc_v4(p):
    if p: return [json.loads(l) for l in open(p, encoding='utf-8')]
    phan = sorted(glob.glob('kho_v4/toan_van_v4.jsonl.xz.phan*'))
    b = b''.join(open(x, 'rb').read() for x in phan); return [json.loads(l) for l in lzma.decompress(b).decode('utf-8').splitlines() if l.strip()]

def chuoi(o):
    if isinstance(o, str): yield o
    elif isinstance(o, dict):
        for v in o.values(): yield from chuoi(v)
    elif isinstance(o, list):
        for v in o: yield from chuoi(v)

def noi_dung(p):
    try: b = open(p, 'rb').read()
    except Exception: return ''
    if p.endswith('.xz'):
        try: b = lzma.decompress(b)
        except Exception: return ''
    try: t = b.decode('utf-8')
    except UnicodeDecodeError: return ''
    if p.endswith(('.jsonl', '.jsonl.xz')):
        out = []
        for l in t.splitlines():
            try: out += list(chuoi(json.loads(l)))
            except Exception: out.append(l)
        return '\n'.join(out)
    if p.endswith(('.json', '.json.xz')):
        try: return '\n'.join(chuoi(json.loads(t)))
        except Exception: return t
    return t

def mau_v7(v4):
    ids4 = {r['docid'] for r in v4}; M = {}; chung = set()
    for l in open('data/stage4_v7/corpus.jsonl', encoding='utf-8'):
        c = json.loads(l)
        if c['docid'] in ids4: continue
        w = TU(c.get('text'))
        for i in range(0, max(0, len(w) - N + 1), BUOC):
            h = hash(' '.join(w[i:i + N]))
            if M.get(h, c['docid']) != c['docid']: chung.add(h)
            M[h] = c['docid']
    for l in open('data/stage4_v7/corpus.jsonl', encoding='utf-8'):   # đoạn mẫu của văn bản này xuất hiện ở vị trí bất kỳ của văn bản v7 khác: khuôn chung
        c = json.loads(l)
        if c['docid'] in ids4: continue
        w = TU(c.get('text'))
        for i in range(max(0, len(w) - N + 1)):
            h = hash(' '.join(w[i:i + N]))
            if h in M and M[h] != c['docid']: chung.add(h)
    for h in chung: M.pop(h, None)
    for p in CHI_MUC_CONG_KHAI:   # tên văn bản quy phạm (danh mục công khai): văn bản v7 dẫn tên đầy đủ của luật, nghị định, không phải nội dung riêng
        w = TU(noi_dung(p))
        for i in range(max(0, len(w) - N + 1)): M.pop(hash(' '.join(w[i:i + N])), None)
    for r in v4:   # bỏ đoạn khuôn chung cũng có trong v4
        w = TU(r.get('text') or r.get('toan_van'))
        for i in range(max(0, len(w) - N + 1)): M.pop(hash(' '.join(w[i:i + N])), None)
    return M

def quet_tep(p, M):
    w = TU(noi_dung(p)); dem = collections.Counter(M[h] for h in {hash(' '.join(w[i:i + N])) for i in range(max(0, len(w) - N + 1))} if h in M)
    return {d for d, k in dem.items() if k >= NGUONG_DOAN}

RE_BI_MAT = re.compile(r'(sk-[A-Za-z0-9]{20,}|ghp_[A-Za-z0-9]{30,}|github_pat_\w{30,}|AKIA[0-9A-Z]{16}|xox[bp]-[\w-]{20,}|hf_[A-Za-z0-9]{30,}|-----BEGIN [A-Z ]*PRIVATE KEY-----|(?i:password|mật khẩu)\s*[:=]\s*["\'][^"\']{6,})')

def main():
    a = sys.argv[1:]; p4 = a[a.index('--v4') + 1] if '--v4' in a else None
    v4 = doc_v4(p4); M = mau_v7(v4); print(f'mẫu v7: {len(M)} đoạn {N} chữ của văn bản chỉ có ở v7')
    tep = [x for x in subprocess.run(['git', 'ls-files'], capture_output=True, text=True).stdout.split('\n') if x and os.path.isfile(x) and not os.path.islink(x)]
    if '--rang' in a:
        ids4 = {r['docid'] for r in v4}; mau = []
        for l in open('data/stage4_v7/corpus.jsonl', encoding='utf-8'):
            c = json.loads(l)
            if c['docid'] not in ids4 and len(TU(c['text'])) > 500: mau.append(' '.join(TU(c['text'])[200:400]))   # 200 chữ liền mỗi văn bản
            if len(mau) == 3: break
        with tempfile.NamedTemporaryFile('w', suffix='.md', delete=False, encoding='utf-8') as f: f.write('Ghi chú.\n' + '\n'.join(mau)); ban = f.name
        bat = len(quet_tep(ban, M)) >= NGUONG_VB; sach = len(quet_tep('README.md', M)) < NGUONG_VB; os.unlink(ban)
        print('RĂNG:', 'ĐẠT' if bat and sach else 'KHÔNG ĐẠT', f'(tệp cài 3 văn bản v7 bị báo: {bat}; README không bị báo: {sach})'); sys.exit(0 if bat and sach else 2)
    bao = []; bi_mat = []
    for p in tep:
        if p.endswith(('.png', '.jpg', '.jpeg', '.pdf', '.docx', '.safetensors', '.mp4', '.zip')): continue
        t = quet_tep(p, M)
        if len(t) >= NGUONG_VB:
            if p in MIEN: print(f'  MIỄN  {p}: {len(t)} văn bản v7, chỉ có {MIEN[p]}')
            else: bao.append((p, len(t)))
        nd = noi_dung(p)
        if RE_BI_MAT.search(nd): bi_mat.append(p)
    print(f'đã quét {len(tep)} tệp')
    for p, k in sorted(bao, key=lambda x: -x[1]): print(f'  V7  {p}: đoạn trùng của {k} văn bản chỉ có ở v7')
    for p in bi_mat: print(f'  BÍ MẬT?  {p}')
    print('KẾT QUẢ:', 'SẠCH' if not bao and not bi_mat else 'CÓ TỆP BỊ BÁO'); sys.exit(2 if bao or bi_mat else 0)

if __name__ == '__main__': main()
