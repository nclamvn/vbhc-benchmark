"""QĐ-53 · nghiệm thu trang thử trên web (bản dựng tĩnh, lõi Python chạy trong trình duyệt bằng Pyodide).
  python3 scripts/dung_trang_thu.py <Pyodide> _site && (cd _site && python3 -m http.server 8800 &)
  python3 scripts/thu/thu_trang_web.py [http://127.0.0.1:8800/]
W1 lõi nạp được · W2 văn bản cũ ra cờ · W3 tải Word (nhắc còn chỗ phải sửa trước) · W4 đủ 16 đề có sẵn
W5 phát lại đề có sẵn ra cờ · W6 đề tự do bị từ chối có lời giải thích · W7 lấy thông tin vào sổ · W8 không lỗi trang
W9 nhãn bản thử không che nút chính ở cả 4 bề rộng màn hình. Kết quả: ket_qua/qd53/nghiem_thu.json."""
import asyncio, glob, json, lzma, os, sys
from playwright.async_api import async_playwright
G = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
U = sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8800/'
_b = b''.join(open(x, 'rb').read() for x in sorted(glob.glob(os.path.join(G, 'kho_v4', 'toan_van_v4.jsonl.xz.phan*'))))
VD = next(json.loads(l)['text'] for l in lzma.decompress(_b).decode('utf-8').splitlines() if '"hy-4869_UBND_NNTNM-12122024"' in l)
KQ = {}
def ghi(ma, dat, chi_tiet): KQ[ma] = {'dat': bool(dat), 'chi_tiet': chi_tiet}; print(('ĐẠT ' if dat else 'HỎNG'), ma, chi_tiet)

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        cx = await b.new_context(viewport={'width': 1728, 'height': 1117}, permissions=['clipboard-read', 'clipboard-write'], accept_downloads=True)
        pg = await cx.new_page(); loi = []
        pg.on('pageerror', lambda e: loi.append(str(e))); pg.on('console', lambda m: loi.append(m.text) if m.type == 'error' else None)
        await pg.goto(U)
        try: await pg.wait_for_selector('#web_nhan.xong', timeout=120000); ghi('W1', True, await pg.text_content('#web_nap'))
        except Exception as e: ghi('W1', False, str(e)[:200]); await b.close(); return
        await pg.click('#tab_cu'); await pg.fill('#c_so', '5120'); await pg.fill('#c_kh', 'UBND-NNMT'); await pg.fill('#c_ngay', '15/12/2026')
        await pg.fill('#c_ty', 'V/v tổ chức thu phí bảo vệ môi trường đối với khí thải năm 2027')
        await pg.evaluate('t => navigator.clipboard.writeText(t)', VD); await pg.focus('#c_vb'); await pg.keyboard.press('Control+V'); await pg.wait_for_timeout(400)
        await pg.click('#nut_cu'); await pg.wait_for_selector('#khung_to:not([hidden])', timeout=60000); await pg.wait_for_timeout(800)
        c = await pg.text_content('#soat_dem'); ghi('W2', c and c.strip()[0].isdigit() and int(c.split()[0]) > 0, c)
        await pg.click('#nut_docx'); await pg.wait_for_selector('#nut_van_tai', timeout=10000); nhac = (await pg.text_content('#nhac_tai'))[:30]
        async with pg.expect_download() as dl: await pg.click('#nut_van_tai')
        d = await dl.value; dau = open(await d.path(), 'rb').read(2); ghi('W3', dau == b'PK' and 'phải sửa' in nhac, f'{nhac} → {d.suggested_filename}')
        await pg.click('#tab_soan'); await pg.click('#nut_viec_moi') if await pg.is_visible('#nut_viec_moi') else None
        await pg.wait_for_selector('#vd_luoi [data-mau]'); n = await pg.locator('#vd_luoi [data-mau]').count(); ghi('W4', n == 16, f'{n} thẻ')
        await pg.locator('#vd_luoi [data-mau]').nth(8).click(); await pg.wait_for_timeout(200); await pg.click('#nut_soan')
        await pg.wait_for_selector('#tien', state='hidden', timeout=90000); await pg.wait_for_timeout(1000)
        c = await pg.text_content('#soat_dem'); ghi('W5', c and c.strip()[0].isdigit(), c)
        await pg.click('#nut_viec_moi'); await pg.fill('#trich_yeu', 'Về việc thử một đề tự do'); await pg.fill('#so', '9'); await pg.click('#nut_soan'); await pg.wait_for_timeout(1200)
        t = (await pg.text_content('#tc_soan') or ''); ghi('W6', 'đề có sẵn' in t, t[:90].replace('\n', ' '))
        await pg.click('#tab_trich'); await pg.evaluate('t => navigator.clipboard.writeText(t)', VD); await pg.focus('#van_ban'); await pg.keyboard.press('Control+V'); await pg.wait_for_timeout(300)
        await pg.click('#nut_trich'); await pg.wait_for_selector('#vung_trich:not([hidden])', timeout=30000)
        so, ngay = await pg.input_value('#t_so'), await pg.input_value('#t_ngay'); ghi('W7', so == '4869/UBND-NNTNMT' and ngay == '12/12/2024', f'{so} {ngay}')
        ghi('W8', not loi, loi[:3])
        che = []
        for w in (1280, 1440, 1728, 1920):
            await pg.set_viewport_size({'width': w, 'height': 900}); await pg.click('#tab_cu'); await pg.wait_for_timeout(150)
            for nut in ('#nut_cu', '#nut_den', '#nut_hoi', '#tab_trich'):
                if not await pg.is_visible(nut): continue
                trung = await pg.evaluate("s => { const r = document.querySelector(s).getBoundingClientRect(); const e = document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2); return !!e && !!e.closest(s); }", nut)
                if not trung: che.append(f'{w}:{nut}')
        ghi('W9', not che, che or 'không nút nào bị che')
        await b.close()
    os.makedirs(os.path.join(G, 'ket_qua', 'qd53'), exist_ok=True)
    json.dump({'url': U, 'ket_qua': KQ}, open(os.path.join(G, 'ket_qua', 'qd53', 'nghiem_thu.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    sys.exit(0 if all(v['dat'] for v in KQ.values()) else 1)
asyncio.run(main())
