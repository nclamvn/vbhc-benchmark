"""QĐ-56 · dựng bộ mẫu kiểm bảng từ văn bản công khai thật (kho v4) và bảng bóc từ PDF gốc bằng pdfplumber.
  python3 scripts/thu/dung_mau_bang.py <thư mục PDF gốc>
Ra scripts/thu/mau_bang/: ba văn bản nguồn có bảng viết theo quy ước bảng kẻ của Bàn soạn thảo, và dap_an.json (kích thước, số hàng đầu bảng,
số ô gộp, khổ ngang). Quy ước: mỗi hàng là một dòng `| ô | ô |`; dòng `| --- | --- |` ngăn đầu bảng với thân bảng; ô chỉ có `<` là gộp vào ô bên trái,
ô chỉ có `^` là gộp vào ô bên trên. pdfplumber trả None cho ô bị gộp: hướng gộp suy theo ô bên trái trước, rồi ô bên trên.
  qd2032: QĐ 2032/QĐ-UBND tỉnh Thái Nguyên, phụ lục bảng 19×6 (khổ dọc)
  qd2274: QĐ 2274/QĐ-UBND tỉnh Thái Nguyên, phụ lục bảng 8 cột, đầu bảng ba tầng có ô gộp (khổ ngang)
  cv4869: Công văn 4869/UBND-NNTNMT tỉnh Hưng Yên, chèn một bảng thật (Thông báo 124/TB-SYT Hưng Yên) vào sau đoạn thân thứ nhất: mẫu ghép, chỉ để kiểm bảng nằm giữa thân văn bản"""
import glob, json, lzma, os, re, sys
import pdfplumber
G = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PDF = sys.argv[1]; RA = os.path.join(G, 'scripts', 'thu', 'mau_bang'); os.makedirs(RA, exist_ok=True)
_b = b''.join(open(x, 'rb').read() for x in sorted(glob.glob(os.path.join(G, 'kho_v4', 'toan_van_v4.jsonl.xz.phan*'))))
KHO = {json.loads(l)['docid']: json.loads(l) for l in lzma.decompress(_b).decode('utf-8').splitlines()}

def bang_pdf(docid, trang, so_dau):
    with pdfplumber.open(os.path.join(PDF, docid + '.pdf')) as pdf:
        T = [t for t in pdf.pages[trang - 1].extract_tables() if len(t) >= 2 and max(len(x) for x in t) >= 3]
    t = T[0]; n = max(len(x) for x in t); t = [list(x) + [''] * (n - len(x)) for x in t]
    o = [[None] * n for _ in t]
    for i, h in enumerate(t):
        for j, c in enumerate(h):
            if c is not None: o[i][j] = re.sub(r'\s+', ' ', c).replace('|', '/').strip(); continue
            trai = o[i][j - 1] if j else None
            o[i][j] = '<' if (j and trai is not None and trai != '^') else ('^' if i else '<')
    return o, so_dau

def ke(o, so_dau):
    d = ['| ' + ' | '.join(x if x else ' ' for x in h) + ' |' for h in o]
    if so_dau: d.insert(so_dau, '| ' + ' | '.join('---' for _ in o[0]) + ' |')
    return '\n'.join(d)

def dem_gop(o): return sum(1 for h in o for c in h if c in ('<', '^'))

DA = {}
# 1. QĐ 2032: thân văn bản và phần cuối giữ nguyên chữ kho v4; phụ lục: tiêu đề giữ nguyên, bảng thay bằng bảng bóc từ PDF gốc
t = KHO['tn-82972']['text']; i = t.index('PHỤ LỤC'); j = t.index('Thái Nguyên)', i) + len('Thái Nguyên)')
o, sd = bang_pdf('tn-82972', 4, 1)
open(os.path.join(RA, 'qd2032.txt'), 'w', encoding='utf-8').write(t[:j] + '\n\n' + ke(o, sd) + '\n')
DA['qd2032'] = {'nguon': 'tn-82972', 'vi_tri': 'phu_luc', 'hang': len(o), 'cot': len(o[0]), 'so_dau': sd, 'gop': dem_gop(o), 'ngang': False}
# 2. QĐ 2274: bảng 8 cột, đầu bảng ba hàng
t = KHO['tn-83674']['text']; i = t.index('PHỤ LỤC'); j = t.index('Thái Nguyên)', i) + len('Thái Nguyên)')
o, sd = bang_pdf('tn-83674', 4, 3)
open(os.path.join(RA, 'qd2274.txt'), 'w', encoding='utf-8').write(t[:j] + '\n\n' + ke(o, sd) + '\n')
DA['qd2274'] = {'nguon': 'tn-83674', 'vi_tri': 'phu_luc', 'hang': len(o), 'cot': len(o[0]), 'so_dau': sd, 'gop': dem_gop(o), 'ngang': True}
# 3. Công văn 4869 + một bảng thật trong thân
t = KHO['hy-4869_UBND_NNTNM-12122024']['text']
m = re.search(r'Kính gửi[^\n]*\n', t)
k = t.index('như sau:\n', m.end()) + len('như sau:\n')   # sau đoạn mở đầu "… chỉ đạo như sau:": bảng nằm giữa thân văn bản, không cắt giữa đoạn
o, sd = bang_pdf('hy-124_TB_SYT-28072022', 1, 2)
open(os.path.join(RA, 'cv4869.txt'), 'w', encoding='utf-8').write(t[:k] + '\n' + ke(o, sd) + '\n\n' + t[k:].lstrip('\n'))
DA['cv4869'] = {'nguon': 'hy-4869_UBND_NNTNM-12122024 + bảng của hy-124_TB_SYT-28072022', 'vi_tri': 'than', 'hang': len(o), 'cot': len(o[0]), 'so_dau': sd, 'gop': dem_gop(o), 'ngang': False}
json.dump(DA, open(os.path.join(RA, 'dap_an.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for k, v in DA.items(): print(k, v)
