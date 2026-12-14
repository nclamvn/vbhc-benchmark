"""QĐ-56 · nghiệm thu chèn hình (sơ đồ, ảnh chụp) vào văn bản. Cổng đặt TRƯỚC khi sửa mã; đo nền trên mã cũ rồi mới làm.
  python3 scripts/thu/nghiem_thu_hinh.py <cổng máy chủ --gia>      → ket_qua/qd56/nghiem_thu_hinh.json
Mẫu: scripts/thu/mau_bang/cv4869.txt (công văn có bảng), scripts/thu/mau_bang/so_do.png (sơ đồ 640×300).
Quy ước trong chữ văn bản: mỗi hình là một dòng `![chú thích](hinh:mã)`; ảnh giữ trong phiên làm việc của trang.
  I1 bộ dựng: dòng hình trong thân là đúng một khối hình (đúng chú thích, mã); bảng trong cùng văn bản vẫn nhận đúng.
  I2 chèn bằng nút: trên tờ kết quả, nút Chèn hình + chọn tệp → chữ văn bản có đúng một dòng hình; tờ hiện ảnh (đã tải, bề ngang > 0); chú thích là tên tệp;
     bấm đúp chú thích, sửa, Ctrl+Enter → chú thích mới nằm trong chữ văn bản.
  I3 Word: tệp tải về có đúng một ảnh nhúng, trùng từng byte với ảnh đã chèn; có dòng chú thích; LibreOffice dựng ra PDF có ảnh.
  I4 PDF: nút Tải PDF cho tệp có ảnh.
  I5 dán ảnh chụp: dán (Ctrl+V) một ảnh lên tờ đang xem → thêm một dòng hình, tờ hiện hai ảnh.
  I6 cửa máy chủ: ảnh không phải PNG/JPEG (giả mạo) trong yêu cầu dựng Word bị từ chối (mã 422)."""
import asyncio, base64, io, json, os, re, subprocess, sys, tempfile
import docx, pdfplumber
from playwright.async_api import async_playwright
G = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); CONG = sys.argv[1] if len(sys.argv) > 1 else '8799'
M = os.path.join(G, 'scripts', 'thu', 'mau_bang'); MAU = open(os.path.join(M, 'cv4869.txt'), encoding='utf-8').read(); PNG = os.path.join(M, 'so_do.png'); PNG_B = open(PNG, 'rb').read()
KQ = {}
def ghi(ma, dat, chi_tiet): KQ[ma] = {'dat': bool(dat), 'chi_tiet': chi_tiet}; print('ĐẠT ' if dat else 'HỎNG', ma, json.dumps(chi_tiet, ensure_ascii=False)[:300])

def i1():
    src = MAU.replace('\n\n      1. Giao Sở', '\n\n![Sơ đồ phân công thu phí](hinh:ab12cd34)\n\n      1. Giao Sở', 1)
    js = "const VB=require(process.argv[1]);const c=VB.dung(require('fs').readFileSync(0,'utf8'),'Công văn');const all=c.khoi.concat(c.phuLuc);process.stdout.write(JSON.stringify({hinh:all.filter(b=>b.vai==='hinh').map(b=>[b.mo_ta,b.ma]),bang:all.filter(b=>b.vai==='bang').length}))"
    r = json.loads(subprocess.run(['node', '-e', js, os.path.join(G, 'ban_soan_thao', 'vb.js')], input=src, capture_output=True, text=True).stdout or '{}')
    ghi('I1', r.get('hinh') == [['Sơ đồ phân công thu phí', 'hinh:ab12cd34']] and r.get('bang') == 1, r)

async def giao_dien():
    out = {}
    async with async_playwright() as p:
        br = await p.chromium.launch()
        cx = await br.new_context(viewport={'width': 1728, 'height': 1117}, permissions=['clipboard-read', 'clipboard-write'], accept_downloads=True)
        pg = await cx.new_page(); loi = []; pg.on('pageerror', lambda e: loi.append(str(e)))
        await pg.goto(f'http://127.0.0.1:{CONG}/'); await pg.wait_for_selector('#c_loai option', state='attached'); await pg.click('#tab_cu')
        await pg.select_option('#c_loai', 'Công văn'); await pg.fill('#c_so', '5120'); await pg.fill('#c_kh', 'UBND-NNMT'); await pg.fill('#c_ngay', '15/12/2026')
        await pg.fill('#c_ty', 'V/v tổ chức thu phí bảo vệ môi trường đối với khí thải năm 2027')
        await pg.evaluate('t => navigator.clipboard.writeText(t)', MAU); await pg.focus('#c_vb'); await pg.keyboard.press('Control+V'); await pg.wait_for_timeout(300)
        await pg.click('#nut_cu'); await pg.wait_for_selector('#khung_to:not([hidden])', timeout=60000); await pg.wait_for_timeout(800)
        # I2
        if await pg.locator('#nut_hinh').count() == 0: out['i2'] = {'co_nut': False}
        else:
            await pg.locator('#trang div.p[data-tu]').first.focus()
            async with pg.expect_file_chooser() as fc: await pg.click('#nut_hinh')
            await (await fc.value).set_files(PNG); await pg.wait_for_timeout(800)
            src = await pg.evaluate('S.src'); n = len(re.findall(r'^!\[[^\]\n]*\]\(hinh:[a-z0-9]+\)$', src, re.M))
            anh = await pg.evaluate("() => [...document.querySelectorAll('#trang figure.hinh img')].map(i => i.naturalWidth)")
            cap = await pg.evaluate("() => { const c = document.querySelector('#trang figure.hinh figcaption'); return c ? c.textContent.trim() : null; }")
            await pg.locator('#trang figure.hinh figcaption').first.dblclick(); await pg.wait_for_selector('#trang textarea.khoi-sua', timeout=5000)
            await pg.keyboard.press('Control+A'); await pg.keyboard.type('Sơ đồ phân công thu phí'); await pg.keyboard.press('Control+Enter'); await pg.wait_for_timeout(400)
            out['i2'] = {'co_nut': True, 'so_dong_hinh': n, 'anh_rong': anh, 'chu_thich': cap, 'chu_thich_moi': '![Sơ đồ phân công thu phí](hinh:' in await pg.evaluate('S.src')}
            # I3: Word
            try:
                async with pg.expect_download(timeout=60000) as dl:
                    await pg.click('#nut_docx')
                    if await pg.locator('#nut_van_tai').count(): await pg.click('#nut_van_tai')
                b = open(await (await dl.value).path(), 'rb').read(); d = docx.Document(io.BytesIO(b))
                media = [d.part.related_parts[r].blob for r in d.part.rels if 'image' in d.part.rels[r].reltype]
                cuoi = ' '.join(x.text for x in d.paragraphs)
                with tempfile.TemporaryDirectory() as td:
                    open(os.path.join(td, 'x.docx'), 'wb').write(b); subprocess.run(['soffice', '--headless', '--convert-to', 'pdf', '--outdir', td, os.path.join(td, 'x.docx')], capture_output=True, timeout=180)
                    with pdfplumber.open(os.path.join(td, 'x.pdf')) as P: lo_anh = sum(len(x.images) for x in P.pages)
                out['i3'] = {'so_anh': len(d.inline_shapes), 'trung_byte': media == [PNG_B], 'chu_thich': 'Sơ đồ phân công thu phí' in cuoi, 'anh_trong_pdf_lo': lo_anh}
            except Exception as e: out['i3'] = {'loi': str(e)[:200]}
            # I4: PDF
            try:
                async with pg.expect_download(timeout=150000) as dl:
                    await pg.click('#nut_pdf')
                    if await pg.locator('#nut_van_tai').count(): await pg.click('#nut_van_tai')
                with pdfplumber.open(await (await dl.value).path()) as P: out['i4'] = {'anh': sum(len(x.images) for x in P.pages), 'trang': len(P.pages)}
            except Exception as e: out['i4'] = {'loi': str(e)[:200]}
            # I5: dán ảnh chụp lên tờ
            await pg.locator('#trang div.p[data-tu]').nth(2).focus()
            await pg.evaluate('''async b64 => { const u = Uint8Array.from(atob(b64), c => c.charCodeAt(0)); const dt = new DataTransfer(); dt.items.add(new File([u], 'image.png', {type: 'image/png'}));
                document.activeElement.dispatchEvent(new ClipboardEvent('paste', {clipboardData: dt, bubbles: true, cancelable: true})); }''', base64.b64encode(PNG_B).decode())
            await pg.wait_for_timeout(900)
            out['i5'] = {'so_dong_hinh': len(re.findall(r'^!\[[^\]\n]*\]\(hinh:[a-z0-9]+\)$', await pg.evaluate('S.src'), re.M)),
                         'anh_tren_to': await pg.evaluate("() => [...document.querySelectorAll('#trang figure.hinh img')].filter(i => i.naturalWidth > 0).length")}
        # I6: cửa máy chủ
        gia = 'data:image/png;base64,' + base64.b64encode(b'<html><script>alert(1)</script></html>').decode()
        out['i6'] = await pg.evaluate('''async gia => { const src = 'CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM\\nĐoạn.\\n![x](hinh:aaaa1111)\\n'; const c = VB.dung(src, 'Công văn');
            const r = await fetch('/api/docx', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({van_ban: src, loai: 'Công văn', ten: 'x', khoi: VB.khoiDocx(c), anh: {'hinh:aaaa1111': gia}})}); return r.status; }''', gia)
        out['loi_trang'] = loi; await br.close()
    return out

def main():
    i1(); U = asyncio.run(giao_dien())
    a = U.get('i2') or {}; ghi('I2', a.get('co_nut') and a.get('so_dong_hinh') == 1 and a.get('anh_rong') and a['anh_rong'][0] > 0 and a.get('chu_thich') == 'so_do' and a.get('chu_thich_moi'), a)
    b = U.get('i3') or {}; ghi('I3', b.get('so_anh') == 1 and b.get('trung_byte') and b.get('chu_thich') and b.get('anh_trong_pdf_lo', 0) >= 1, b)
    c = U.get('i4') or {}; ghi('I4', c.get('anh', 0) >= 1, c)
    d = U.get('i5') or {}; ghi('I5', d.get('so_dong_hinh') == 2 and d.get('anh_tren_to') == 2, d)
    ghi('I6', U.get('i6') == 422, U.get('i6'))
    ghi('loi_trang', not U['loi_trang'], U['loi_trang'][:3])
    os.makedirs(os.path.join(G, 'ket_qua', 'qd56'), exist_ok=True)
    json.dump(KQ, open(os.path.join(G, 'ket_qua', 'qd56', 'nghiem_thu_hinh.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    sys.exit(0 if all(v['dat'] for v in KQ.values()) else 1)

if __name__ == '__main__': main()
