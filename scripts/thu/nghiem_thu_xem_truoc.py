"""QĐ-51 · nghiệm thu tờ xem trước trong ô dán (hướng B). Cần máy chủ Bàn soạn thảo chạy mô hình giả và Playwright.
  python3 scripts/thu/nghiem_thu_xem_truoc.py <cổng> [thư mục ảnh]   → ket_qua/qd51/nghiem_thu.json
Tiêu chí (đặt trước, QĐ-51):
  N1 cân giữa: ở 1280, 1440, 1728, 1920 điểm, tâm tờ xem trước và tâm ô chữ khi sửa lệch ≤ 8 điểm so với tâm vùng chứa, ở cả ô văn bản cũ và ô văn bản đến;
     không bên nào trống quá 30% bề ngang vùng chứa.
  N2 đồng nhất: tờ xem trước và tờ kết quả cùng bề ngang và cùng zoom (lệch ≤ 2 điểm).
  N3 phần đầu: 20 văn bản mẫu kho v4 công khai (10 có lớp chữ, 10 bóc OCR, hạt giống 20261211, sáu loại ô văn bản cũ nhận):
     bản nào bộ dựng nhận ra phần đầu thì tờ có hai khối phần đầu; bản nào không nhận ra thì mở chữ gốc kèm lời giải thích, không có tờ dựng dở. 0 lỗi trang.
  N4 gợi ý số đi theo số, ký hiệu vừa gõ.
  N5 sửa tại chỗ: bấm đúp một đoạn thân trên tờ, gõ thêm chữ, Ctrl+Enter → chữ gốc có chữ mới đúng chỗ, tờ dựng lại vẫn hai khối phần đầu."""
import asyncio, json, os, random, sys, glob, lzma
from playwright.async_api import async_playwright
G = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); CONG = sys.argv[1]; ANH = sys.argv[2] if len(sys.argv) > 2 else None
LOAI = {'Công văn', 'Thông báo', 'Quyết định (cá biệt)', 'Công điện', 'Kế hoạch', 'Báo cáo'}
_b = b''.join(open(x, 'rb').read() for x in sorted(glob.glob(os.path.join(G, 'kho_v4', 'toan_van_v4.jsonl.xz.phan*'))))
V4 = [json.loads(l) for l in lzma.decompress(_b).decode('utf-8').splitlines() if l.strip()]
VD4869 = next(r for r in V4 if r['docid'] == 'hy-4869_UBND_NNTNM-12122024')
def mau():
    ung = [r for r in V4 if r['loai_van_ban'] in LOAI and 600 < len(r['text']) < 9000]; random.Random(20261211).shuffle(ung)
    a = [r for r in ung if r['boc_chu'] == 'text_layer'][:10]; b = [r for r in ung if r['boc_chu'].startswith('ocr')][:10]; return a + b
CSS = '#bang_thu{display:none !important}'
DO = '''([xem, trang, than, ta]) => { const k = document.getElementById(xem).getBoundingClientRect(), t = document.getElementById(trang).getBoundingClientRect(), h = document.getElementById(than).getBoundingClientRect();
  const an = document.getElementById(xem).hidden; const vt = an ? null : {lech: (t.left + t.width / 2) - (k.left + k.width / 2), trong_trai: (t.left - k.left) / k.width, trong_phai: (k.right - t.right) / k.width, w: t.width, zoom: document.getElementById(trang).style.zoom || '1'};
  return {xem: vt, tho: document.getElementById(than).classList.contains('sua') && !document.getElementById(than).querySelector('.ghi-goc').hidden, hai_khoi: !an && !!document.getElementById(trang).querySelector('.vb-dau .o-cq') && !!document.getElementById(trang).querySelector('.vb-dau .qh')}; }'''
DO_SUA = '''([than, ta]) => { const h = document.getElementById(than).getBoundingClientRect(), t = document.getElementById(ta).getBoundingClientRect(); return {lech: (t.left + t.width / 2) - (h.left + h.width / 2), w: t.width}; }'''

async def dan(pg, ta, chu):   # làm trống ô (ô chữ hiện lại ở trạng thái rỗng) rồi dán bằng Ctrl+V như người dùng
    await pg.evaluate('t => navigator.clipboard.writeText(t)', chu)
    await pg.eval_on_selector(ta, "e => { e.value = ''; e.dispatchEvent(new InputEvent('input', {inputType: 'deleteContent'})); }")
    await pg.focus(ta); await pg.keyboard.press('Control+V'); await pg.wait_for_timeout(350)

async def main():
    kq = {'N1': [], 'N2': [], 'N3': [], 'N4': None, 'N5': None, 'loi_trang': []}
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for W in (1280, 1440, 1728, 1920):
            cx = await b.new_context(viewport={'width': W, 'height': round(W * 1117 / 1728)}, permissions=['clipboard-read', 'clipboard-write'])
            pg = await cx.new_page(); pg.on('pageerror', lambda e: kq['loi_trang'].append(str(e)))
            await pg.goto(f'http://127.0.0.1:{CONG}/'); await pg.wait_for_selector('#c_loai option', state='attached'); await pg.add_style_tag(content=CSS)
            await pg.click('#tab_cu'); await pg.fill('#c_so', '5120'); await pg.fill('#c_kh', 'UBND-NNMT'); await pg.fill('#c_ngay', '15/12/2026'); await pg.fill('#c_ty', 'V/v tổ chức thu phí bảo vệ môi trường đối với khí thải năm 2027')
            if W == 1728: kq['N4'] = await pg.text_content('#c_so_ghi')
            await dan(pg, '#c_vb', VD4869['text']); x = await pg.evaluate(DO, ['xem_cu', 'trang_cu', 'than_cu', 'c_vb'])
            await pg.click('#nut_sua_cu'); await pg.wait_for_timeout(250); s = await pg.evaluate(DO_SUA, ['than_cu', 'c_vb']); await pg.click('#nut_sua_cu')
            kq['N1'].append({'rong': W, 'o': 'van_ban_cu', 'xem': x['xem'], 'sua': s})
            if W == 1728:   # N5: sửa tại chỗ một đoạn thân
                k = pg.locator('#trang_cu div.p[data-tu]').first
                await k.dblclick(); await pg.wait_for_selector('#trang_cu textarea.khoi-sua'); await pg.keyboard.press('End'); await pg.keyboard.type(' (đã sửa tại chỗ)'); await pg.keyboard.press('Control+Enter'); await pg.wait_for_timeout(400)
                v = await pg.eval_on_selector('#c_vb', 'e => e.value'); h = await pg.evaluate(DO, ['xem_cu', 'trang_cu', 'than_cu', 'c_vb'])
                kq['N5'] = {'co_chu_moi': v.count('(đã sửa tại chỗ)') == 1, 'giu_phan_dau': h['hai_khoi'], 'van_la_to': h['xem'] is not None, 'dai_them': len(v) - len(VD4869['text'])}
            await pg.click('#nut_cu'); await pg.wait_for_selector('#khung_to:not([hidden])'); await pg.wait_for_timeout(900)
            r = await pg.evaluate("() => { const t = document.getElementById('trang'); return {w: t.getBoundingClientRect().width, zoom: t.style.zoom || '1'}; }")
            kq['N2'].append({'rong': W, 'xem': [x['xem']['w'], x['xem']['zoom']], 'ket_qua': [r['w'], r['zoom']]})
            await pg.click('#tab_trich'); await dan(pg, '#van_ban', VD4869['text']); x2 = await pg.evaluate(DO, ['xem_den', 'trang_den', 'than_den', 'van_ban'])
            await pg.click('#nut_sua_den'); await pg.wait_for_timeout(250); s2 = await pg.evaluate(DO_SUA, ['than_den', 'van_ban'])
            kq['N1'].append({'rong': W, 'o': 'van_ban_den', 'xem': x2['xem'], 'sua': s2})
            await cx.close()
        cx = await b.new_context(viewport={'width': 1728, 'height': 1117}, permissions=['clipboard-read', 'clipboard-write']); pg = await cx.new_page(); pg.on('pageerror', lambda e: kq['loi_trang'].append(str(e)))
        await pg.goto(f'http://127.0.0.1:{CONG}/'); await pg.wait_for_selector('#c_loai option', state='attached'); await pg.add_style_tag(content=CSS); await pg.click('#tab_cu')
        for i, r in enumerate(mau()):
            await pg.select_option('#c_loai', r['loai_van_ban']); await dan(pg, '#c_vb', r['text']); x = await pg.evaluate(DO, ['xem_cu', 'trang_cu', 'than_cu', 'c_vb'])
            lech = x['xem']['lech'] if x['xem'] else (await pg.evaluate(DO_SUA, ['than_cu', 'c_vb']))['lech']   # chữ gốc: đo tâm ô chữ
            kq['N3'].append({'docid': r['docid'], 'loai': r['loai_van_ban'], 'boc_chu': r['boc_chu'], 'hai_khoi': x['hai_khoi'], 'tho': x['tho'], 'lech': lech})
            if ANH and not x['xem']: await pg.locator('#than_cu').screenshot(path=os.path.join(ANH, f'n3_{i:02d}.png')); continue
            if ANH: await pg.locator('#xem_cu').screenshot(path=os.path.join(ANH, f'n3_{i:02d}.png'))
        await b.close()
    N1 = all(abs(v['xem']['lech']) <= 8 and abs(v['sua']['lech']) <= 8 and max(v['xem']['trong_trai'], v['xem']['trong_phai']) <= .30 for v in kq['N1'])
    N2 = all(abs(v['xem'][0] - v['ket_qua'][0]) <= 2 and v['xem'][1] == v['ket_qua'][1] for v in kq['N2'])
    N3 = len(kq['N3']) == 20 and all(v['hai_khoi'] != v['tho'] for v in kq['N3']) and all(abs(v['lech']) <= 8 for v in kq['N3'])
    N4 = kq['N4'] == 'Tờ ghi "Số: 5120/UBND-NNMT".'
    N5 = bool(kq.get('N5')) and kq['N5']['co_chu_moi'] and kq['N5']['giu_phan_dau'] and kq['N5']['van_la_to'] and kq['N5']['dai_them'] == len(' (đã sửa tại chỗ)')
    kq['cong'] = {'N1': N1, 'N2': N2, 'N3': N3, 'N4': N4, 'N5': N5, 'khong_loi_trang': not kq['loi_trang']}
    kq['N3_tom'] = {'hai_khoi': sum(v['hai_khoi'] for v in kq['N3']), 'tho': sum(v['tho'] for v in kq['N3'])}
    os.makedirs(os.path.join(G, 'ket_qua', 'qd51'), exist_ok=True)
    json.dump(kq, open(os.path.join(G, 'ket_qua', 'qd51', 'nghiem_thu.json'), 'w'), ensure_ascii=False, indent=1)
    print(json.dumps({'cong': kq['cong'], 'N3_tom': kq['N3_tom'], 'N1': [(v['rong'], v['o'], round(v['xem']['lech'], 1), round(v['sua']['lech'], 1), round(max(v['xem']['trong_trai'], v['xem']['trong_phai']), 3)) for v in kq['N1']], 'N2': kq['N2'], 'N5': kq['N5'], 'loi': kq['loi_trang'][:3]}, ensure_ascii=False))
    sys.exit(0 if all(kq['cong'].values()) else 2)
asyncio.run(main())
