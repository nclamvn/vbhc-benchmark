"""Chụp 6 ảnh Bàn soạn thảo ở độ phân giải MacBook Pro 16 inch (1728×1117 điểm, mật độ 2 → 3456×2234 px).
Máy chủ phát lại: giao diện và lõi kiểm là của sản phẩm; bản nháp và kết quả trích là đầu ra thật đã công bố của VBHC v1 8B cho đúng đề đó.
Dữ liệu chỉ lấy từ kho v4 công khai và bộ đề m3. Cần máy chủ phát lại (ban_soan_thao/quay_phim/may_chu_phat_lai.py <cổng> <thư mục tạm>) và kho v4 đã ghép ra /tmp/hd_C/toan_van_v4.jsonl.
Dùng: python3 ban_soan_thao/quay_phim/chup_anh_mac16.py <cổng> <thư mục ra>"""
import asyncio, json, os, re, sys
from playwright.async_api import async_playwright
R = '/home/claude/vbhc-benchmark'; CONG = sys.argv[1]; RA = sys.argv[2]; os.makedirs(RA, exist_ok=True)
DE = {json.loads(l)['id']: json.loads(l) for l in open(f'{R}/m3/test_de.jsonl', encoding='utf-8')}
DA = {json.loads(l)['id']: json.loads(l)['dap_an'] for l in open(f'{R}/m3/test_dap_an.jsonl', encoding='utf-8')}
V4 = next(json.loads(l) for l in open('/tmp/hd_C/toan_van_v4.jsonl', encoding='utf-8') if '"hy-4869_UBND_NNTNM-12122024"' in l)
def de(i):
    a = DA[i]; return a['loai_van_ban'], re.search(r'- Cơ quan ban hành: (.*)\n', DE[i]['de']).group(1), a['so_ky_hieu_chuan'], a['ngay_ban_hanh'], a['trich_yeu']
def vb(i): return DE[i]['de'].split('VĂN BẢN:\n', 1)[1].strip()
vn = lambda iso: '/'.join(iso.split('-')[::-1])
# Trên Mac giao diện dùng SF, tờ dùng Times New Roman. Máy chụp không có hai phông này: Inter thay SF, Liberation Serif (cùng số đo chữ) thay Times.
# Ẩn dải "BẢN CHẠY THỬ": dải này viết cho chế độ mẫu cố định; ở chế độ phát lại chữ trên tờ là đầu ra thật của mô hình cho đúng đề đã nhập.
CSS = ':root{--ui:"Inter",-apple-system,sans-serif !important}#bang_thu{display:none !important}'

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--force-color-profile=srgb', '--hide-scrollbars', '--font-render-hinting=none'])
        cx = await b.new_context(viewport={'width': 1728, 'height': 1117}, device_scale_factor=2, locale='vi-VN', timezone_id='Asia/Ho_Chi_Minh', permissions=['clipboard-read', 'clipboard-write'])
        pg = await cx.new_page(); loi = []; pg.on('pageerror', lambda e: loi.append(str(e))); pg.on('console', lambda m: loi.append(m.text) if m.type == 'error' else None)
        async def chup(ten):
            await pg.add_style_tag(content=CSS); await pg.wait_for_timeout(500); await pg.screenshot(path=f'{RA}/{ten}.png'); print('chụp', ten, flush=True)
        await pg.goto(f'http://127.0.0.1:{CONG}/'); await pg.wait_for_selector('#c_loai option', state='attached'); await pg.add_style_tag(content=CSS); await pg.wait_for_timeout(600)

        # 1, 2 · Sửa từ văn bản cũ: công văn UBND tỉnh Thái Bình 2024 (kho v4 công khai) thành văn bản tháng 12/2026
        await pg.click('#tab_cu'); await pg.select_option('#c_loai', 'Công văn')
        await pg.fill('#c_so', '5120'); await pg.fill('#c_kh', 'UBND-NNMT'); await pg.fill('#c_ngay', '15/12/2026')
        await pg.fill('#c_ty', 'V/v tổ chức thu phí bảo vệ môi trường đối với khí thải năm 2027')
        await pg.evaluate('t => navigator.clipboard.writeText(t)', V4['text']); await pg.focus('#c_vb'); await pg.keyboard.press('Control+V'); await pg.wait_for_timeout(600)   # dán như người dùng: hiện tờ xem trước (QĐ-51)
        await chup('1_sua_tu_van_ban_cu_nhap')
        await pg.click('#nut_cu'); await pg.wait_for_selector('#khung_to:not([hidden])', timeout=60000); await pg.wait_for_timeout(1500)
        # cuộn cột soát tới cờ 2 (cờ 1 là báo nhầm của bộ kiểm viện dẫn, đã ghi lại để sửa)
        await pg.evaluate('''() => { const e = [...document.querySelectorAll('#cot_soat *')].find(x => x.children.length === 0 && x.textContent.trim() === 'Tên cơ quan, địa danh');
          let c = e.parentElement; while (c && !/(auto|scroll)/.test(getComputedStyle(c).overflowY)) c = c.parentElement;
          const t = e.getBoundingClientRect().top - c.getBoundingClientRect().top; c.scrollTop += t - 36; document.activeElement && document.activeElement.blur(); }''')
        await pg.wait_for_timeout(800)
        await chup('2_sua_tu_van_ban_cu_ket_qua')

        # 3, 4 · Máy soạn bản nháp: quyết định cá biệt (T1-0024)
        await pg.click('#tab_soan'); await pg.wait_for_timeout(300)
        if await pg.is_visible('#nut_viec_moi'): await pg.click('#nut_viec_moi')
        loai, cq, skh, ngay, ty = de('T1-0024')
        await pg.select_option('#loai', loai); await pg.fill('#co_quan', cq); so, kh = skh.split('/', 1); await pg.fill('#so', so); await pg.fill('#kh', kh)
        await pg.fill('#ngay', vn(ngay)); await pg.fill('#trich_yeu', ty); await pg.wait_for_timeout(300)
        await pg.click('#nut_soan'); await pg.wait_for_selector('#tien:not([hidden])'); await pg.wait_for_timeout(26000)
        await chup('3_may_dang_viet')
        await pg.wait_for_selector('#tien', state='hidden', timeout=180000); await pg.wait_for_timeout(6500)   # chờ dải thông báo tự tắt
        await chup('4_may_soan_ket_qua')

        # 5 · Máy soạn công điện (T1-0025)
        for s in ('#nut_viec_moi', 'button:has-text("Việc mới")'):
            if await pg.is_visible(s): await pg.click(s); break
        await pg.wait_for_selector('#f_soan:not([hidden])'); loai, cq, skh, ngay, ty = de('T1-0025')
        await pg.select_option('#loai', loai); await pg.fill('#co_quan', cq); so, kh = skh.split('/', 1); await pg.fill('#so', so); await pg.fill('#kh', kh)
        await pg.fill('#ngay', vn(ngay)); await pg.fill('#trich_yeu', ty)
        await pg.click('#nut_soan'); await pg.wait_for_selector('#tien:not([hidden])')
        await pg.wait_for_selector('#tien', state='hidden', timeout=180000); await pg.wait_for_timeout(6500)
        await chup('5_may_soan_cong_dien')

        # 6 · Lấy thông tin vào sổ: công điện bản quét (T3-0003)
        await pg.click('#tab_trich'); await pg.evaluate('t => navigator.clipboard.writeText(t)', vb('T3-0003')); await pg.focus('#van_ban'); await pg.keyboard.press('Control+V'); await pg.wait_for_timeout(500)
        await pg.click('#nut_trich'); await pg.wait_for_selector('#vung_trich:not([hidden])', timeout=60000); await pg.wait_for_timeout(1500)
        await chup('6_lay_thong_tin_vao_so')
        print('lỗi trang:', loi); await b.close()
asyncio.run(main())
