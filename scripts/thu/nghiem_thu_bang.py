"""QĐ-56 · nghiệm thu bảng, PDF và phụ lục khổ ngang. Cổng đặt TRƯỚC khi sửa mã; đo nền trên mã cũ rồi mới làm.
  python3 scripts/thu/nghiem_thu_bang.py <cổng máy chủ --gia>      → ket_qua/qd56/nghiem_thu.json, mã thoát 0 khi đạt hết
Mẫu: scripts/thu/mau_bang/ (dựng bằng dung_mau_bang.py từ văn bản công khai kho v4 và PDF gốc).
  B1 nhận bảng: mỗi mẫu đúng một khối bảng, đúng số hàng, số cột, số hàng đầu bảng, số ô gộp; vẫn nhận phần đầu và người ký.
  B2 không phá cũ: 300 văn bản kho v4 không có ký tự '|' (hạt giống 20261214): cây khối của vb.js và tệp Word dựng từ cây giống từng byte với bản trước QĐ-56.
  B3 Word: tệp mở được bằng python-docx; đúng một bảng số liệu có viền, đúng lưới cột, số hàng; hàng đầu bảng lặp lại khi sang trang; đúng số ô gộp;
     khớp chữ với nguồn (khop_nguon); LibreOffice dựng ra PDF và trong PDF bóc lại được bảng đúng số cột.
  B4 dán: HTML kiểu Word (phần đầu là bảng ẩn viền, có bảng số liệu gộp ô) → phần đầu vẫn nhận ra, bảng số liệu 3×3 có 2 hàng đầu, 2 ô gộp;
     HTML kiểu Excel → bảng 2×2; chữ cách bằng Tab → bảng 3×2; chữ thường không có Tab → không đổi thành bảng.
  B5 in và PDF: tờ kết quả in ra PDF khổ A4; trang 1 không có số trang, trang 2 có số 2 ở đầu trang; bóc lại được bảng đúng số cột từ PDF.
  B6 khổ ngang: phụ lục có bảng từ 7 cột: tệp Word có phần khổ ngang chứa bảng, phần thân vẫn khổ dọc; bản in có trang ngang.
  B7 sửa ô: bấm đúp một ô trên tờ kết quả, gõ chữ mới, Ctrl+Enter → chỉ ô đó đổi, bảng giữ nguyên số hàng, số cột.
  B8 soát: không cờ nào, không dấu tô nào bắt vào ký hiệu kẻ bảng '|'.
  B9 từ văn bản cũ: sau khi chuyển văn bản cũ, các dòng bảng còn nguyên từng ký tự.
  B10 tải PDF (thêm sau B1–B9, đặt trước khi đo): nút Tải PDF trên máy có LibreOffice cho tệp PDF trang đầu A4 dọc, có trang ngang cho phụ lục rộng, bóc lại được bảng 8 cột.
  B11 chép chữ: bản HTML của nút Chép chữ có bảng với viền ở từng ô (dán sang Word vẫn là bảng)."""
import asyncio, glob, importlib.util, io, json, lzma, os, random, re, subprocess, sys, tempfile
import docx, pdfplumber
from playwright.async_api import async_playwright
G = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); CONG = sys.argv[1] if len(sys.argv) > 1 else '8799'
sys.path[:0] = [os.path.join(G, 'ban_soan_thao')]
import xuat_docx
M = os.path.join(G, 'scripts', 'thu', 'mau_bang'); DA = json.load(open(os.path.join(M, 'dap_an.json'), encoding='utf-8'))
MAU = {k: open(os.path.join(M, k + '.txt'), encoding='utf-8').read() for k in DA}
LOAI = {'qd2032': 'Quyết định (cá biệt)', 'qd2274': 'Quyết định (cá biệt)', 'cv4869': 'Công văn'}
KQ = {}
def ghi(ma, dat, chi_tiet): KQ[ma] = {'dat': bool(dat), 'chi_tiet': chi_tiet}; print('ĐẠT ' if dat else 'HỎNG', ma, json.dumps(chi_tiet, ensure_ascii=False)[:400])

def cay(srcs, vb_js=os.path.join(G, 'ban_soan_thao', 'vb.js')):
    """Chạy vb.js trong Node: trả [{cay, khoi_docx}] cho từng (nguồn, loại)."""
    js = "const VB=require(process.argv[1]);const I=JSON.parse(require('fs').readFileSync(0,'utf8'));process.stdout.write(JSON.stringify(I.map(([s,l])=>{const c=VB.dung(s,l);return {cay:c,khoi:VB.khoiDocx(c)};})));"
    r = subprocess.run(['node', '-e', js, vb_js], input=json.dumps(srcs), capture_output=True, text=True, check=True)
    return json.loads(r.stdout)
def cac_bang(c): return [b for b in c['khoi'] + c['phuLuc'] if b.get('vai') == 'bang']
def hinh(b): return {'hang': len(b['hang']), 'cot': max(len(h) for h in b['hang']), 'so_dau': b.get('so_dau', 0), 'gop': sum(1 for h in b['hang'] for o in h if o['chu'] in ('<', '^'))}

def bang_word(b):
    """Các bảng có viền trong tệp Word (bảng ẩn viền của phần đầu, phần cuối không tính)."""
    d = docx.Document(io.BytesIO(b)); W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'; out = []
    for t in d.tables:
        v = t._tbl.find(f'{W}tblPr/{W}tblBorders')
        if v is None or all(e.get(f'{W}val') in ('nil', 'none') for e in v): continue
        tr = t._tbl.findall(f'{W}tr'); luoi = len(t._tbl.findall(f'{W}tblGrid/{W}gridCol'))
        dau = sum(1 for x in tr if x.find(f'{W}trPr/{W}tblHeader') is not None)
        gop = sum(int(tc.find(f'{W}tcPr/{W}gridSpan').get(f'{W}val')) - 1 for x in tr for tc in x.findall(f'{W}tc') if tc.find(f'{W}tcPr/{W}gridSpan') is not None)
        gop += sum(1 for x in tr for tc in x.findall(f'{W}tc') if tc.find(f'{W}tcPr/{W}vMerge') is not None and tc.find(f'{W}tcPr/{W}vMerge').get(f'{W}val') != 'restart')
        out.append({'hang': len(tr), 'cot': luoi, 'so_dau': dau, 'gop': gop})
    ngang = [s.orientation == 1 for s in d.sections]
    return out, ngang

def lo_pdf(b):
    with tempfile.TemporaryDirectory() as td:
        p = os.path.join(td, 'x.docx'); open(p, 'wb').write(b)
        subprocess.run(['soffice', '--headless', '--convert-to', 'pdf', '--outdir', td, p], capture_output=True, timeout=180)
        q = os.path.join(td, 'x.pdf'); return open(q, 'rb').read() if os.path.exists(q) else None
def cot_pdf(pdf_b):
    with pdfplumber.open(io.BytesIO(pdf_b)) as pdf:
        return [max(len(x) for x in t) for pg in pdf.pages for t in pg.extract_tables() if t and len(t) >= 2]

async def giao_dien():
    out = {}
    async with async_playwright() as p:
        br = await p.chromium.launch()
        cx = await br.new_context(viewport={'width': 1728, 'height': 1117}, permissions=['clipboard-read', 'clipboard-write'], accept_downloads=True)
        pg = await cx.new_page(); loi = []; pg.on('pageerror', lambda e: loi.append(str(e)))
        await pg.goto(f'http://127.0.0.1:{CONG}/'); await pg.wait_for_selector('#c_loai option', state='attached')
        # B4: chuyển chữ dán
        WORD = ("<html><body><table style='border-collapse:collapse;border:none'><tr><td style='border:none'><p>ỦY BAN NHÂN DÂN</p><p><b>TỈNH HƯNG YÊN</b></p><p>Số: 12/UBND-KT</p></td>"
                "<td style='border:none'><p><b>CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM</b></p><p><b>Độc lập - Tự do - Hạnh phúc</b></p><p><i>Hưng Yên, ngày 01 tháng 12 năm 2026</i></p></td></tr></table>"
                "<p>Kính gửi: Sở Tài chính.</p><p>Ủy ban nhân dân tỉnh đề nghị như sau:</p>"
                "<table border=1 style='border-collapse:collapse;border:solid windowtext 1.0pt'><tr><td rowspan=2 style='border:solid windowtext 1.0pt'><b>TT</b></td><td colspan=2 style='border:solid windowtext 1.0pt'><b>Kinh phí (triệu đồng)</b></td></tr>"
                "<tr><td style='border:solid windowtext 1.0pt'><b>Năm 2025</b></td><td style='border:solid windowtext 1.0pt'><b>Năm 2026</b></td></tr>"
                "<tr><td style='border:solid windowtext 1.0pt'>1</td><td style='border:solid windowtext 1.0pt'>10</td><td style='border:solid windowtext 1.0pt'>12</td></tr></table>"
                "<p>Đề nghị Sở Tài chính tổng hợp./.</p></body></html>")
        EXCEL = "<table><tr><td>Tỉnh</td><td>Số lượng</td></tr><tr><td>Hưng Yên</td><td>12</td></tr></table>"
        out['b4'] = await pg.evaluate('''([w, e]) => { const V = window.VB; if (!V.chuTuHtml || !V.chuTuTab) return {co_ham: false};
            const a = V.chuTuHtml(w), b = V.chuTuHtml(e), c = V.chuTuTab('Tỉnh\\tSố lượng\\nHưng Yên\\t12\\nThái Nguyên\\t7'), d = V.chuTuTab('Đoạn văn\\nkhác');
            const hinh = s => { const t = V.dung(s, 'Công văn'); const B = t.khoi.concat(t.phuLuc).filter(x => x.vai === 'bang');
              return {dau: !!t.dau, so: t.dau ? t.dau.so.chu : null, bang: B.map(x => ({hang: x.hang.length, cot: Math.max(...x.hang.map(h => h.length)), so_dau: x.so_dau, gop: x.hang.flat().filter(o => o.chu === '<' || o.chu === '^').length}))}; };
            return {co_ham: true, word: hinh(a), excel: hinh(b), tab: c ? hinh(c) : null, khong_tab: d}; }''', [WORD, EXCEL])
        # B5–B9: đường "Từ văn bản cũ" trên ba mẫu
        for k in DA:
            await pg.goto(f'http://127.0.0.1:{CONG}/'); await pg.wait_for_selector('#c_loai option', state='attached'); await pg.click('#tab_cu')
            await pg.select_option('#c_loai', LOAI[k]); so, kh = ('2032', 'QĐ-UBND') if k == 'qd2032' else ('2274', 'QĐ-UBND') if k == 'qd2274' else ('5120', 'UBND-NNMT')
            await pg.fill('#c_so', so); await pg.fill('#c_kh', kh); await pg.fill('#c_ngay', '15/12/2026')
            await pg.fill('#c_ty', 'Về việc giao đất thực hiện dự án' if k != 'cv4869' else 'V/v tổ chức thu phí bảo vệ môi trường đối với khí thải năm 2027')
            await pg.evaluate('t => navigator.clipboard.writeText(t)', MAU[k]); await pg.eval_on_selector('#c_vb', "e => { e.value = ''; e.dispatchEvent(new InputEvent('input')); }")
            await pg.focus('#c_vb'); await pg.keyboard.press('Control+V'); await pg.wait_for_timeout(400)
            await pg.click('#nut_cu'); await pg.wait_for_selector('#khung_to:not([hidden])', timeout=60000); await pg.wait_for_timeout(900)
            src = await pg.evaluate('S.src'); dong_bang = [d for d in MAU[k].split('\n') if d.startswith('|')]
            r = {'b9_giu_bang': all(d in src.split('\n') for d in dong_bang),
                 'b8_dau_|': await pg.evaluate("() => [...document.querySelectorAll('#trang mark')].filter(m => m.textContent.includes('|')).length + ((document.getElementById('soat_than') || {}).textContent || '').split('|').length - 1"),
                 'o_bang_tren_to': await pg.evaluate("() => document.querySelectorAll('#trang table.bang td, #trang table.bang th').length")}
            pdf = await pg.pdf(prefer_css_page_size=True, print_background=False)
            with pdfplumber.open(io.BytesIO(pdf)) as P:
                r['trang'] = [[round(x.width), round(x.height)] for x in P.pages]
                r['dau_trang'] = [(x.extract_text() or '').strip().split('\n')[0][:12] for x in P.pages[:3]]
                r['cot_pdf'] = [max(len(h) for h in t) for x in P.pages for t in x.extract_tables() if t and len(t) >= 2]
            if k == 'qd2274':   # B10, B11
                r['b11'] = await pg.evaluate("() => { const h = banHtml(); return {bang: (h.match(/<table/g) || []).length, o_vien: (h.match(/<t[dh][^>]*border:\\.75pt solid/g) || []).length}; }")
                try:
                    async with pg.expect_download(timeout=150000) as dl:
                        await pg.click('#nut_pdf')
                        if await pg.locator('#nut_van_tai').count(): await pg.click('#nut_van_tai')
                    f = await (await dl.value).path(); bb = open(f, 'rb').read()
                    with pdfplumber.open(io.BytesIO(bb)) as P:
                        r['b10'] = {'ten': (await dl.value).suggested_filename, 'trang': [[round(x.width), round(x.height)] for x in P.pages], 'cot': [max(len(h) for h in t) for x in P.pages for t in x.extract_tables() if t and len(t) >= 2]}
                except Exception as e: r['b10'] = {'loi': str(e)[:200]}
            if k == 'qd2032':   # B7: sửa một ô
                o = pg.locator('#trang table.bang tr').nth(3).locator('td').nth(1)
                if await o.count():
                    cu = (await o.text_content()).strip(); await o.dblclick(); await pg.wait_for_selector('#trang textarea.khoi-sua', timeout=5000)
                    await pg.keyboard.press('Control+A'); await pg.keyboard.type('Ô ĐÃ SỬA'); await pg.keyboard.press('Control+Enter'); await pg.wait_for_timeout(500)
                    src2 = await pg.evaluate('S.src')
                    r['b7'] = {'cu': cu, 'co_moi': src2.count('Ô ĐÃ SỬA') == 1, 'mat_cu': src2.count('| ' + cu + ' |') == src.count('| ' + cu + ' |') - 1,
                               'so_dong_bang': [len([d for d in src.split('\n') if d.startswith('|')]), len([d for d in src2.split('\n') if d.startswith('|')])],
                               'hinh_sau': await pg.evaluate("() => { const t = document.querySelector('#trang table.bang'); return t ? [t.rows.length, Math.max(...[...t.rows].map(x => [...x.cells].reduce((a, c) => a + (c.colSpan || 1), 0)))] : null; }")}
                else: r['b7'] = None
            out[k] = r
        out['loi_trang'] = loi; await br.close()
    return out

def main():
    # B1 + B3 + B6 (Word)
    C = cay([[MAU[k], LOAI[k]] for k in DA]); b1, b3, b6 = {}, {}, {}
    for (k, da), c in zip(DA.items(), C):
        B = cac_bang(c['cay']); h = [hinh(b) for b in B]
        b1[k] = {'bang': h, 'mong': {x: da[x] for x in ('hang', 'cot', 'so_dau', 'gop')}, 'dau': bool(c['cay']['dau']), 'ky': bool(c['cay']['cuoi'] and c['cay']['cuoi']['ky'])}
        try: w = xuat_docx.tao_khoi(c['khoi'], LOAI[k]); kn = xuat_docx.khop_nguon(c['khoi'], MAU[k]); bw, ngang = bang_word(w); lp = lo_pdf(w)
        except Exception as e: b3[k] = {'loi': str(e)[:200]}; continue
        b3[k] = {'bang': bw, 'khop_nguon': kn, 'lo_pdf': lp is not None, 'cot_lo': cot_pdf(lp) if lp else []}
        b6[k] = {'ngang': ngang}
    ok1 = all(len(v['bang']) == 1 and v['bang'][0] == v['mong'] and v['dau'] and v['ky'] for v in b1.values()); ghi('B1', ok1, b1)
    ok3 = all('loi' not in v and v['khop_nguon'] and v['lo_pdf'] and len(v['bang']) == 1 and v['bang'][0] == b1[k]['mong'] and DA[k]['cot'] in v['cot_lo'] for k, v in b3.items()); ghi('B3', ok3, b3)
    # B2: không phá cũ
    _b = b''.join(open(x, 'rb').read() for x in sorted(glob.glob(os.path.join(G, 'kho_v4', 'toan_van_v4.jsonl.xz.phan*'))))
    V4 = [json.loads(l) for l in lzma.decompress(_b).decode('utf-8').splitlines()]; V4 = [r for r in V4 if '|' not in r['text']]; random.Random(20261214).shuffle(V4); V4 = V4[:300]
    cu_js = tempfile.mktemp(suffix='.js'); open(cu_js, 'w').write(subprocess.run(['git', 'show', '19481ff:ban_soan_thao/vb.js'], cwd=G, capture_output=True, text=True, check=True).stdout)
    cu_py = tempfile.mktemp(suffix='.py'); open(cu_py, 'w').write(subprocess.run(['git', 'show', '19481ff:ban_soan_thao/xuat_docx.py'], cwd=G, capture_output=True, text=True, check=True).stdout)
    sp = importlib.util.spec_from_file_location('xuat_docx_cu', cu_py); XC = importlib.util.module_from_spec(sp); sp.loader.exec_module(XC)
    I = [[r['text'], r['loai_van_ban']] for r in V4]; A, Bm = cay(I, cu_js), cay(I)
    lech_cay = [V4[i]['docid'] for i in range(len(I)) if json.dumps(A[i]['cay'], sort_keys=True) != json.dumps(Bm[i]['cay'], sort_keys=True)]
    xuat_docx.GACH_CHO_TRONG = False   # QĐ-59 cố ý thêm gạch chân chỗ trống; B2 đối chiếu từng byte phần còn lại
    lech_docx = [V4[i]['docid'] for i in range(len(I)) if XC.tao_khoi(A[i]['khoi'], I[i][1]) != xuat_docx.tao_khoi(Bm[i]['khoi'], I[i][1])]
    xuat_docx.GACH_CHO_TRONG = True
    ghi('B2', not lech_cay and not lech_docx, {'so_van_ban': len(I), 'lech_cay': lech_cay[:5], 'so_lech_cay': len(lech_cay), 'lech_docx': lech_docx[:5], 'so_lech_docx': len(lech_docx)})
    # giao diện
    U = asyncio.run(giao_dien())
    b4 = U['b4']; ok4 = bool(b4.get('co_ham')) and b4['word']['dau'] and b4['word']['so'] == 'Số: 12/UBND-KT' and b4['word']['bang'] == [{'hang': 3, 'cot': 3, 'so_dau': 2, 'gop': 2}] \
        and b4['excel']['bang'] == [{'hang': 2, 'cot': 2, 'so_dau': 0, 'gop': 0}] and b4['tab'] and b4['tab']['bang'] == [{'hang': 3, 'cot': 2, 'so_dau': 0, 'gop': 0}] and b4['khong_tab'] is None
    ghi('B4', ok4, b4)
    ok5 = all(U[k]['trang'][0] == [595, 842] and len(U[k]['trang']) >= 2 and not re.match(r'^\d+$', U[k]['dau_trang'][0]) and U[k]['dau_trang'][1] == '2' and DA[k]['cot'] in U[k]['cot_pdf'] for k in ('qd2032', 'cv4869'))
    ghi('B5', ok5, {k: {x: U[k][x] for x in ('trang', 'dau_trang', 'cot_pdf')} for k in DA})
    ok6 = b6.get('qd2274', {}).get('ngang') and b6['qd2274']['ngang'][0] is False and True in b6['qd2274']['ngang'] and not any(b6['qd2032']['ngang']) \
        and U['qd2274']['trang'][0] == [595, 842] and [842, 595] in U['qd2274']['trang']
    ghi('B6', ok6, {'word': b6, 'in_qd2274': U['qd2274']['trang']})
    b7 = U['qd2032'].get('b7'); ok7 = bool(b7) and b7['co_moi'] and b7['mat_cu'] and b7['so_dong_bang'][0] == b7['so_dong_bang'][1] and b7['hinh_sau'] == [DA['qd2032']['hang'], DA['qd2032']['cot']]
    ghi('B7', ok7, b7)
    ghi('B8', all(U[k]['b8_dau_|'] == 0 for k in DA) and all(U[k]['o_bang_tren_to'] > 0 for k in DA), {k: [U[k]['b8_dau_|'], U[k]['o_bang_tren_to']] for k in DA})
    ghi('B9', all(U[k]['b9_giu_bang'] for k in DA), {k: U[k]['b9_giu_bang'] for k in DA})
    b10 = U['qd2274'].get('b10') or {}; ghi('B10', 'loi' not in b10 and b10.get('ten', '').endswith('.pdf') and b10['trang'][0] == [595, 842] and [842, 595] in b10['trang'] and 8 in b10['cot'], b10)
    b11 = U['qd2274'].get('b11') or {}; ghi('B11', b11.get('bang', 0) >= 1 and b11.get('o_vien', 0) >= DA['qd2274']['hang'], b11)
    ghi('loi_trang', not U['loi_trang'], U['loi_trang'][:3])
    os.makedirs(os.path.join(G, 'ket_qua', 'qd56'), exist_ok=True)
    json.dump(KQ, open(os.path.join(G, 'ket_qua', 'qd56', 'nghiem_thu.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    sys.exit(0 if all(v['dat'] for v in KQ.values()) else 1)

if __name__ == '__main__': main()
