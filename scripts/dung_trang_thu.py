"""QĐ-53 · dựng trang thử trên web của Bàn soạn thảo (GitHub Pages). Không cần mô hình, không cần kho v7.
  python3 scripts/dung_trang_thu.py <thư mục Pyodide> [thư mục ra, mặc định _site]
<thư mục Pyodide>: bản phân phối Pyodide 0.27.x (npm install pyodide@0.27.7 → node_modules/pyodide).
Ra: index.html (trang.html + lớp nối web), vb.js, cau_noi.js, web_them.js, pyodide/, goi_py.zip (lõi Python + dữ liệu), .nojekyll.
Đề có sẵn để phát lại: 4 đề mỗi loại, chọn ngẫu nhiên theo hạt giống 20261211 trong các đề có đầu ra công bố của VBHC v1 8B
(m3: ket_qua/m7b/p20_qwen3_8b_tinh_chinh_v6.jsonl, m12: ket_qua/m12/p20_v6_m11.jsonl), không chọn tay, không lọc theo chất lượng."""
import io, json, lzma, os, random, re, shutil, sys, zipfile
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PYO = sys.argv[1]; RA = sys.argv[2] if len(sys.argv) > 2 else os.path.join(G, '_site')
MO_DUN = ['ban_soan_thao/loi.py', 'ban_soan_thao/van_ban_cu.py', 'ban_soan_thao/xuat_docx.py', 'ban_soan_thao/may_chu.py', 'ban_soan_thao/nhat_ky.py',
          'ban_soan_thao/ho_so_the_thuc.json', 'ban_soan_thao/web/may_web.py',
          'scripts/cham_diem.py', 'scripts/chan_lap.py', 'scripts/dien_can_cu.py', 'scripts/kiem_trung_thuc.py', 'scripts/moc_khong_mo_hinh.py',
          'scripts/sot_bo_may.py', 'scripts/the_thuc_nd30.py', 'scripts/the_thuc_nd30_v2.py', 'scripts/tra_cuu.py']
DU_LIEU = ['m11/chi_muc_mo_rong.csv.xz', 'm11/dong_vien_dan_mo_rong.json', 'm3/chi_muc_kiem_trung_thuc.csv.xz', 'm7/dong_vien_dan.json', 'sot/bo_may.json', 'sot/so_tinh_2025.json', 'mo_hinh/mac_dinh.json']
# Pyodide lõi không có lzma: dữ liệu .xz được giải nén sẵn, mô-đun lzma thay thế đọc thẳng tệp đã giải nén (mã nguồn không đổi)
LZMA_THAY = '''"""lzma thay thế cho bản web: tệp .xz đã được giải nén sẵn ở cùng chỗ (bỏ đuôi .xz)."""
import builtins
def open(p, mode='rb', encoding=None, **k):
    p = str(p); p = p[:-3] if p.endswith('.xz') else p
    return builtins.open(p, mode if 't' in mode or 'b' in mode else mode + 'b', encoding=encoding) if 't' in mode else builtins.open(p, 'rb')
'''
LOAI = ['Công văn', 'Thông báo', 'Quyết định (cá biệt)', 'Công điện']

def de_co_san():
    U = []
    MD = json.load(open(os.path.join(G, 'mo_hinh', 'mac_dinh.json'), encoding='utf-8'))   # đầu ra công bố của mô hình mặc định
    for de_f, da_f, kq_f, nguon in (('m3/test_de.jsonl', 'm3/test_dap_an.jsonl', MD['dau_ra_m3'], 'm3'),
                                    ('m12/de.jsonl', 'm12/dap_an.jsonl', MD['dau_ra_m12'], 'm12')):
        DE = {json.loads(l)['id']: json.loads(l)['de'] for l in open(os.path.join(G, de_f), encoding='utf-8')}
        KQ = {json.loads(l)['id']: json.loads(l)['tra_loi'] for l in open(os.path.join(G, kq_f), encoding='utf-8')}
        for l in open(os.path.join(G, da_f), encoding='utf-8'):
            r = json.loads(l); a = r['dap_an']
            if r['id'] not in KQ or a['loai_van_ban'] not in LOAI or not r['id'].startswith(('T1', 'M12')): continue
            cq = re.search(r'- Cơ quan ban hành: (.*)\n', DE[r['id']])
            if not cq: continue
            U.append({'id': r['id'], 'nguon': nguon, 'loai': a['loai_van_ban'], 'co_quan': cq.group(1).strip(), 'so_ky_hieu': a['so_ky_hieu_chuan'],
                      'ngay': a['ngay_ban_hanh'], 'trich_yeu': a['trich_yeu'], 'tho': KQ[r['id']]})
    random.Random(20261211).shuffle(U); out = []
    for loai in LOAI: out += [u for u in U if u['loai'] == loai][:4]
    return out

def main():
    if os.path.exists(RA): shutil.rmtree(RA)
    os.makedirs(os.path.join(RA, 'pyodide'))
    for f in ('pyodide.js', 'pyodide.asm.js', 'pyodide.asm.wasm', 'python_stdlib.zip', 'pyodide-lock.json'):
        shutil.copy(os.path.join(PYO, f), os.path.join(RA, 'pyodide', f))
    open(os.path.join(RA, 'pyodide', 'NGUON.txt'), 'w', encoding='utf-8').write(
        'Pyodide 0.27.7, bản phân phối gốc không sửa, giấy phép Mozilla Public License 2.0.\n'
        'Mã nguồn: https://github.com/pyodide/pyodide (thẻ 0.27.7). Giấy phép: https://www.mozilla.org/MPL/2.0/\n')
    b = io.BytesIO(); z = zipfile.ZipFile(b, 'w', zipfile.ZIP_DEFLATED)
    for f in MO_DUN: z.write(os.path.join(G, f), f)
    for f in DU_LIEU:
        if f.endswith('.xz'): z.writestr(f[:-3], lzma.open(os.path.join(G, f)).read())
        else: z.write(os.path.join(G, f), f)
    z.writestr('ban_soan_thao/web/lzma.py', LZMA_THAY)
    D = de_co_san(); z.writestr('de_co_san.json', json.dumps(D, ensure_ascii=False)); z.close()
    open(os.path.join(RA, 'goi_py.zip'), 'wb').write(b.getvalue())
    for f in ('vb.js', 'web/cau_noi.js', 'web/web_them.js'): shutil.copy(os.path.join(G, 'ban_soan_thao', f), os.path.join(RA, os.path.basename(f)))
    h = open(os.path.join(G, 'ban_soan_thao', 'trang.html'), encoding='utf-8').read()
    assert h.count('<script src="/vb.js"></script>') == 1 and h.count('</body>') == 1
    h = h.replace('<script src="/vb.js"></script>', '<script src="pyodide/pyodide.js"></script>\n<script src="cau_noi.js"></script>\n<script src="vb.js"></script>')
    h = h.replace('</body>', '<script src="web_them.js"></script>\n</body>')
    h = h.replace('<title>', '<meta name="description" content="Bàn soạn thảo văn bản hành chính VBHC · bản thử chạy trong trình duyệt">\n<title>', 1)
    open(os.path.join(RA, 'index.html'), 'w', encoding='utf-8').write(h)
    open(os.path.join(RA, '.nojekyll'), 'w').close()
    tong = sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(RA) for f in fs)
    print(f'dựng xong {RA}: {tong / 1e6:.1f} MB, {len(D)} đề có sẵn ({", ".join(sorted({d["loai"] for d in D}))}), goi_py.zip {len(b.getvalue()) / 1e6:.1f} MB')

if __name__ == '__main__': main()
