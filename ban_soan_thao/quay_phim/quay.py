"""Quay màn hình Bàn soạn thảo bằng Chrome không màn hình: lưu khung JPEG kèm dấu giờ và mốc cảnh. Không dựng phim ở đây.
Cần playwright và Chrome. Dùng (máy chủ phát lại đang chạy ở <cổng>): python3 ban_soan_thao/quay_phim/quay.py <thư mục khung> <cổng>
Rồi dựng: python3 ban_soan_thao/quay_phim/dung.py <thư mục khung> <tệp.mp4> [tốc độ phát, mặc định 1.5] [số giây cho mỗi đoạn chờ, mặc định 3.5]"""
import asyncio, base64, json, os, re, sys, time
from playwright.async_api import async_playwright
MT = dict(os.environ, LANG='vi_VN.UTF-8', LANGUAGE='vi', LC_ALL='vi_VN.UTF-8')
RA = os.path.abspath(sys.argv[1]); CONG = sys.argv[2]; os.makedirs(RA + '/khung', exist_ok=True); os.chdir(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
DE = {json.loads(l)['id']: json.loads(l) for l in open('m3/test_de.jsonl', encoding='utf-8')}; DA = {json.loads(l)['id']: json.loads(l)['dap_an'] for l in open('m3/test_dap_an.jsonl', encoding='utf-8')}
def de(i): a = DA[i]; return a['loai_van_ban'], re.search(r'- Cơ quan ban hành: (.*)\n', DE[i]['de']).group(1), a['so_ky_hieu_chuan'], a['ngay_ban_hanh'], a['trich_yeu']
def vb(i): return DE[i]['de'].split('VĂN BẢN:\n', 1)[1].strip()
CON_TRO = """(() => { const c = document.createElement('div'); c.id = '__ct';
 c.innerHTML = '<svg width="22" height="30" viewBox="0 0 22 30"><path d="M2 2 L2 23 L7.5 18 L11.5 27 L15 25.5 L11 16.5 L19 16.5 Z" fill="#111" stroke="#fff" stroke-width="1.6" stroke-linejoin="round"/></svg>';
 c.style.cssText = 'position:fixed;left:640px;top:360px;z-index:2147483647;pointer-events:none;margin:-2px 0 0 -2px;transition:transform .08s';
 const gan = () => document.documentElement.appendChild(c); document.readyState === 'loading' ? document.addEventListener('DOMContentLoaded', gan) : gan();
 addEventListener('mousemove', e => { c.style.left = e.clientX + 'px'; c.style.top = e.clientY + 'px'; }, true);
 addEventListener('mousedown', () => c.style.transform = 'scale(.82)', true); addEventListener('mouseup', () => c.style.transform = '', true); })()"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(channel='chrome', args=['--no-sandbox', '--force-color-profile=srgb', '--hide-scrollbars', '--force-device-scale-factor=1.5', '--lang=vi-VN', '--accept-lang=vi-VN'], env=MT)
        cx = await b.new_context(viewport={'width': 1280, 'height': 720}, device_scale_factor=1.5, locale='vi-VN', timezone_id='Asia/Ho_Chi_Minh', permissions=['clipboard-read', 'clipboard-write'])
        pg = await cx.new_page(); await pg.add_init_script(CON_TRO); loi = []; pg.on('pageerror', lambda e: loi.append(str(e)))
        K = []; MOC = []; GHI = []; cdp = await cx.new_cdp_session(pg); vt = [640, 360]
        def khung(e):
            f = f'{RA}/khung/{len(K):06d}.jpg'; open(f, 'wb').write(base64.b64decode(e['data'])); K.append([e['metadata']['timestamp'], f]); asyncio.ensure_future(cdp.send('Page.screencastFrameAck', {'sessionId': e['sessionId']}))
        cdp.on('Page.screencastFrame', khung)
        moc = lambda ten: MOC.append([ten, time.time()])
        nghi = lambda s: pg.wait_for_timeout(int(s * 1000))
        async def toi(x, y, s=0.45):
            n = max(8, int(s * 60)); x0, y0 = vt
            for i in range(1, n + 1):
                t = i / n; e = t * t * (3 - 2 * t); await pg.mouse.move(x0 + (x - x0) * e, y0 + (y - y0) * e); await pg.wait_for_timeout(1000 * s / n)
            vt[0], vt[1] = x, y
        async def tam(sel, dx=0.5, dy=0.5):
            # Phần tử nằm trong cột trái thì cuộn cột trái, không cuộn cả trang
            can = await pg.evaluate("""s => { const e = document.querySelector(s), c = e && e.closest('#o_soan .hai > div:first-child'); if (!c) return false;
                const r = e.getBoundingClientRect(), k = c.getBoundingClientRect(); if (r.top >= k.top + 4 && r.bottom <= k.bottom - 4) return false;
                c.scrollTo({top: c.scrollTop + r.top - k.top - 90, behavior: 'smooth'}); return true; }""", sel)
            if can: await pg.wait_for_timeout(450)
            r = await pg.locator(sel).first.bounding_box(); return r['x'] + r['width'] * dx, r['y'] + r['height'] * dy
        async def bam(sel, s=0.5, dx=0.5, dy=0.5, sau=0.25):
            x, y = await tam(sel, dx, dy); await toi(x, y, s); await nghi(0.1); await pg.mouse.down(); await nghi(0.07); await pg.mouse.up(); await nghi(sau)
        async def go(chu, cham=28): await pg.keyboard.type(chu, delay=cham)
        async def go_o(sel, chu, cham=26):
            await bam(sel, dx=0.4, dy=0.4, sau=0.1); await pg.keyboard.press('Control+A'); await go(chu, cham); await nghi(0.2)
        async def cuon(dy, s=0.8):
            n = max(6, int(s * 40))
            for i in range(n): await pg.mouse.wheel(0, dy / n); await pg.wait_for_timeout(1000 * s / n)
        async def chon(dau, cuoi=None, cuoi_bai=False):
            """Bôi chọn trong khung bản nháp từ chuỗi dau tới hết chuỗi cuoi, bằng chính hàm toi_cho của trang."""
            ok = await pg.evaluate("""([d, c, cb]) => { const t = document.getElementById('ban_nhap'), v = t.value, i = cb ? v.lastIndexOf(d) : v.indexOf(d); if (i < 0) return false;
                const j = c ? v.indexOf(c, i) + c.length : i + d.length; t.setSelectionRange(0, 0); return toi_cho(v.slice(i, j)); }""", [dau, cuoi, cuoi_bai]); assert ok, dau
        async def soan(i, ten):
            if not await pg.locator('#dau_vao').get_attribute('open') is not None: await bam('#dau_vao > summary', sau=0.4)
            loai, cq, skh, ngay, ty = de(i); x, y = await tam('#loai'); await toi(x, y, 0.45); await nghi(0.15); await pg.select_option('#loai', loai); await nghi(0.3)
            await go_o('#co_quan', cq, 18); await go_o('#so_ky_hieu', skh, 28)
            x, y = await tam('#ngay', 0.3); await toi(x, y, 0.35); await pg.fill('#ngay', ngay); await nghi(0.3); await go_o('#trich_yeu', ty, 8); await nghi(0.25)
            await bam('#nut_soan', sau=0.0); moc('cho_' + ten); await pg.wait_for_selector('#nut_soan[disabled]', state='attached'); await pg.wait_for_selector('#nut_soan:not([disabled])', state='attached', timeout=90000)
            await pg.wait_for_selector('#kiem .tom'); moc('co_' + ten); await nghi(0.3)
        async def chot(sel='#nut_chep', o='#bao_chot_soan'):
            await bam(sel, s=0.6, sau=0.0); await pg.locator(o).filter(has_text='mức sửa').wait_for(); GHI.append(await pg.inner_text(o)); await nghi(1.3)
        await pg.goto(f'http://127.0.0.1:{CONG}/'); await pg.wait_for_selector('#loai option', state='attached'); await nghi(0.5)
        await cdp.send('Page.startScreencast', {'format': 'jpeg', 'quality': 92, 'maxWidth': 1920, 'maxHeight': 1080, 'everyNthFrame': 1})
        moc('mo'); await toi(700, 300, 0.5); await nghi(0.8)
        # 1 · Công điện: tên bộ đã đổi và thiếu dấu kết thúc
        await soan('T1-0025', '1'); await toi(420, 330, 0.5); await nghi(2.2)
        await bam('[data-toi]', sau=1.3); await bam('[data-thay]', sau=1.8)
        await chon('Giao thông vận tải'); await nghi(0.9); await go('Xây dựng', 50); await nghi(0.5)
        x, y = await tam('#dau_vb .d-dd', 0.3); await toi(x, y, 0.5); await pg.mouse.down(); await pg.mouse.up()       # địa danh nằm ở khối phải của phần đầu
        await pg.evaluate("""() => { const e = document.querySelector('#dau_vb .d-dd'), n = e.firstChild, i = n.data.indexOf('[Họ và tên]'), r = document.createRange(); e.focus(); r.setStart(n, i); r.setEnd(n, i + 11); const s = getSelection(); s.removeAllRanges(); s.addRange(r); }""")
        await nghi(0.8); await go('Hà Nội', 55); await nghi(0.6)
        await pg.evaluate("""() => { const t = document.getElementById('ban_nhap'), v = t.value, d = 'cao điểm du lịch hè 2025.', i = v.lastIndexOf(d) + d.length - 1; t.setSelectionRange(0, 0); toi_cho(v.slice(i - 24, i + 1)); t.setSelectionRange(i, i + 1); }"""); await nghi(1.1); await go('./.', 110); await nghi(0.8)
        await chot()
        # 2 · Quyết định cho thuê đất: viện dẫn đã đối chiếu, căn cứ máy đưa, thay tên bộ
        await soan('T1-0021', '2'); await toi(430, 300, 0.5); await nghi(2.4)
        await bam('.the[data-toi="151/2025/NĐ-CP"]', sau=1.2); await bam('.the[data-toi="151/2025/NĐ-CP"]', s=0.2, sau=1.1); await bam('.the[data-toi="102/2024/NĐ-CP"]', sau=1.2)
        await bam('.co [data-toi]', sau=1.4); await bam('[data-thay]', sau=1.8)
        await bam('details.cc > summary', sau=0.5); await cuon(380, 0.9); await nghi(2.0); await cuon(-600, 0.6)
        await chot()
        # 3 · Quyết định thành lập hội đồng: viện dẫn sai ngày, chỉ mục cho thấy đó là nghị định khác
        await soan('T1-0024', '3'); await toi(430, 380, 0.5); await nghi(2.8)
        await bam('.co [data-toi]', sau=1.6)
        await chon('; Nghị định số 15/2025/NĐ-CP', 'của Luật Tổ chức chính quyền địa phương'); await nghi(1.4); await pg.keyboard.press('Backspace'); await nghi(1.0)
        await chot()
        # 4 · Công văn: máy không thấy lỗi, chốt nguyên bản
        await soan('T1-0002', '4'); await toi(430, 330, 0.5); await nghi(2.4); x, y = await tam('#ban_nhap', 0.5, 0.5); await toi(x, y, 0.5); await cuon(500, 1.0); await nghi(1.2)
        await chot('#nut_chot_soan')
        # 5 · loại chưa hỗ trợ
        await bam('#dau_vao > summary', sau=0.4); x, y = await tam('#loai'); await toi(x, y, 0.45); await nghi(0.2); await pg.select_option('#loai', 'Kế hoạch'); await nghi(0.5)
        await bam('#nut_soan', sau=0.0); await pg.get_by_text('Loại này chưa hỗ trợ').wait_for(); await nghi(2.6)
        # 6 · trích thông tin: một bản quét nhiễu, rồi một công điện
        await bam('button[data-o=trich]', s=0.6, sau=0.7)
        for n, i in enumerate(('T3-0001', 'T3-0003')):
            await bam('#van_ban', dy=0.3, sau=0.25); await pg.evaluate("v => { const t = document.getElementById('van_ban'); t.value = v; t.scrollTop = 0; }", vb(i)); await nghi(1.5)
            await bam('#nut_trich', s=0.6, sau=0.0); moc(f'cho_t{n}'); await pg.wait_for_selector('#nut_trich[disabled]'); await pg.wait_for_selector('#nut_trich:not([disabled])', timeout=60000); await pg.wait_for_selector('#vung_trich:not([hidden])'); moc(f'co_t{n}')
            await toi(1010, 300, 0.6); await nghi(2.4); await chot('#nut_chot_trich', '#bao_chot_trich')
        # 7 · hai mục còn lại
        await bam('button[data-o=ra]', s=0.6, sau=0.0); await toi(620, 330, 0.5); await nghi(2.0)
        await bam('button[data-o=nhatky]', s=0.6, sau=0.0); await pg.wait_for_selector('#nk_bang tr td:nth-child(3)'); await toi(700, 520, 0.6); await nghi(4.0); moc('het')
        await cdp.send('Page.stopScreencast'); await nghi(0.3)
        json.dump({'khung': K, 'moc': MOC, 'loi': loi, 'chot': GHI}, open(RA + '/khung.json', 'w'), ensure_ascii=False); print(len(K), 'khung', round(MOC[-1][1] - MOC[0][1], 1), 'giây', 'lỗi trang:', loi, GHI); await b.close()
asyncio.run(main())
