"""QĐ-60 · nghiệm thu nút "Để trống" cho chỗ máy tự thêm (luật 13 kho dữ liệu: thiếu thì để trống, không điền sẵn).
  python3 scripts/thu/nghiem_thu_de_trong.py <cổng máy chủ --gia>      → ket_qua/qd60/nghiem_thu_de_trong.json
Cổng đặt trước khi sửa mã; chạy trên mã cũ phải HỎNG D1 (chứng răng). Đề: theo thứ tự trong m3/test_dap_an.jsonl, đề T1 đầu tiên có đầu ra
công bố của VBHC v1 8B (máy chủ --gia phát lại đúng bản đó) mà bản nháp có cờ "Máy tự thêm" ở tầng Phải sửa; không chọn tay.
  D1 thẻ "Máy tự thêm" có nút Để trống; đầu nhóm Phải sửa có nút Để trống tất cả chỗ máy tự thêm.
  D2 bấm Để trống ở một thẻ: chuỗi bị cờ không còn trong chữ văn bản; chỗ đó thành chỗ trống giữ khung ("ngày … tháng … năm …" hoặc "…");
     thẻ chuyển sang đã xử lý; ngoài các chỗ thay, chữ văn bản không đổi.
  D3 chỗ trống mới nằm trong mục Điền chỗ trống và gạch chân trên tờ (mark.o-trong).
  D4 Hoàn tác trả lại đúng từng ký tự chữ văn bản trước khi bấm.
  D5 Để trống tất cả: mọi chuỗi bị cờ "Máy tự thêm" ở tầng Phải sửa không còn trong chữ văn bản; cờ ở tầng Nên xem lại (ngày của văn bản dẫn) giữ nguyên.
  D6 không lỗi trang."""
import asyncio, json, os, re, sys
from playwright.async_api import async_playwright
G = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); CONG = sys.argv[1] if len(sys.argv) > 1 else '8799'
U = CONG if CONG.startswith('http') else f'http://127.0.0.1:{CONG}/'
KQ = {}
def ghi(ma, dat, chi_tiet): KQ[ma] = {'dat': bool(dat), 'chi_tiet': chi_tiet}; print('ĐẠT ' if dat else 'HỎNG', ma, json.dumps(chi_tiet, ensure_ascii=False)[:300])
CO_TU_THEM = """() => __vbhc.phanTang().ds.filter(x => x.c.nhom === 'khong_co_trong_dau_vao' && !x.xong).map(x => ({khoa: x.khoa, tang: x.tang, ma: x.c.ma, chuoi: String(x.c.doi_tuong || '')}))"""
def khung(s, ma=''):   # khung chỗ trống mong đợi
    if ma == 'ten_nguoi_tu_them': return '[Họ và tên]'   # QĐ-61
    if ma == 'don_vi_tu_them': return '…'
    if re.fullmatch(r'[Nn]gày\s+\d{1,2}\s+tháng\s+\d{1,2}\s+năm\s+\d{4}', s): return re.sub(r'\d+', '…', s)
    if re.fullmatch(r'\d{1,2}/\d{1,2}/\d{4}', s): return '…/…/…'
    return re.sub(r'^\d[\d.,]*', '…', s) if re.match(r'\d', s) else '…'

async def chay():
    async with async_playwright() as p:
        br = await p.chromium.launch(); cx = await br.new_context(viewport={'width': 1728, 'height': 1117})
        pg = await cx.new_page(); loi = []; pg.on('pageerror', lambda e: loi.append(str(e)))
        await pg.goto(U); await pg.wait_for_selector('#c_loai option', state='attached')
        chon = None; da_thu = 0
        P = {json.loads(l)['id'] for l in open(os.path.join(G, 'ket_qua', 'm7b', 'p20_qwen3_8b_tinh_chinh_v6.jsonl'), encoding='utf-8')}
        DE = [d for d in map(json.loads, open(os.path.join(G, 'm3', 'test_dap_an.jsonl'), encoding='utf-8')) if d['id'].startswith('T1') and d['id'] in P]
        CQ = {'TTg': 'Thủ tướng Chính phủ', 'UBND': 'Ủy ban nhân dân tỉnh', 'CP': 'Chính phủ'}
        for d in DE[:12]:
            a = d['dap_an']; so, kh = a['so_ky_hieu_chuan'].split('/', 1); y, m, n = a['ngay_ban_hanh'].split('-'); da_thu += 1
            cq = next((v for k, v in CQ.items() if re.search(r'(^|-)' + k + r'(-|$)', kh)), 'Ủy ban nhân dân tỉnh')
            await pg.click('#tab_soan')
            if await pg.is_visible('#nut_viec_moi'): await pg.click('#nut_viec_moi')
            await pg.select_option('#loai', a['loai_van_ban']); await pg.fill('#co_quan', cq); await pg.fill('#so', so); await pg.fill('#kh', kh)
            await pg.fill('#ngay', f'{n}/{m}/{y}'); await pg.fill('#trich_yeu', a['trich_yeu']); await pg.fill('#y_chi_dao', ''); await pg.click('#nut_soan')
            try: await pg.wait_for_function("() => window.__vbhc && __vbhc.S && __vbhc.S.trang_thai === 'xong'", timeout=60000)
            except Exception: continue
            await pg.wait_for_timeout(300)
            co = await pg.evaluate(CO_TU_THEM); src = await pg.evaluate('__vbhc.S.src')
            if any(c['tang'] == 'do' and c['chuoi'] and c['chuoi'] in src for c in co): chon = d['id']; break
        if chon is None: ghi('D1', False, {'ly_do': 'không đề nào có cờ Máy tự thêm ở tầng Phải sửa', 'da_thu': da_thu}); await br.close(); return
        await pg.evaluate("() => document.querySelectorAll('#soat_than details.nhom').forEach(d => d.open = true)")
        co = await pg.evaluate(CO_TU_THEM); do = [c for c in co if c['tang'] == 'do']; ho = [c for c in co if c['tang'] != 'do']
        nut1 = await pg.locator(f'#soat_than .the[data-khoa="{do[0]["khoa"]}"] [data-de-trong]').count()
        nut_het = await pg.locator('#soat_than [data-de-trong-het]').count()
        ghi('D1', nut1 == 1 and nut_het == 1, {'de': chon, 'co_phai_sua': len(do), 'co_nen_xem': len(ho), 'nut_the': nut1, 'nut_tat_ca': nut_het})
        if not (nut1 and nut_het): ghi('D6', not loi, {'loi_trang': loi[:3]}); await br.close(); return
        # D2, D3
        src0 = await pg.evaluate('__vbhc.S.src'); c0 = do[0]; mong = src0.replace(c0['chuoi'], khung(c0['chuoi'], c0['ma']))
        await pg.click(f'#soat_than .the[data-khoa="{c0["khoa"]}"] [data-de-trong]'); await pg.wait_for_timeout(300)
        src1 = await pg.evaluate('__vbhc.S.src'); xong = await pg.evaluate(f"() => !!__vbhc.S.xu_ly['{c0['khoa']}']")
        ghi('D2', c0['chuoi'] not in src1 and src1 == mong and xong, {'chuoi': c0['chuoi'], 'thanh': khung(c0['chuoi'], c0['ma']), 'dung_nhu_mong': src1 == mong, 'the_da_xu_ly': xong})
        ct0 = await pg.evaluate("s => (s.match(/\\[[^\\]\\n]{1,90}\\]|…+(?:\\s*\\/\\s*…)*|\\.{4,}/g) || []).length", src0)
        ct = await pg.evaluate('__vbhc.choTrong().map(x => x.chu)'); dau = await pg.evaluate("() => [...document.querySelectorAll('#trang mark.o-trong')].map(m => m.textContent)")
        from collections import Counter
        thieu = {k: v - Counter(dau).get(k, 0) for k, v in Counter(ct).items() if Counter(dau).get(k, 0) < v}
        ghi('D3', len(ct) > ct0 and not thieu, {'cho_trong_truoc': ct0, 'cho_trong_sau': len(ct), 'thieu_gach': thieu})
        # D4
        await pg.click('#nut_hoan'); await pg.wait_for_timeout(300)
        ghi('D4', await pg.evaluate('__vbhc.S.src') == src0, {'tra_lai_dung': await pg.evaluate('__vbhc.S.src') == src0})
        # D5
        await pg.evaluate("() => document.querySelectorAll('#soat_than details.nhom').forEach(d => d.open = true)")
        await pg.click('#soat_than [data-de-trong-het]'); await pg.wait_for_timeout(400)
        src2 = await pg.evaluate('__vbhc.S.src'); mong2 = src0
        for c in do: mong2 = mong2.replace(c['chuoi'], khung(c['chuoi'], c['ma']))
        con = [c['chuoi'] for c in do if c['chuoi'] in src2]; giu = all(c['chuoi'] in src2 for c in ho if c['chuoi'] in src0 and not any(c['chuoi'] in d['chuoi'] or d['chuoi'] in c['chuoi'] for d in do))
        ghi('D5', not con and src2 == mong2 and giu, {'con_lai': con, 'dung_nhu_mong': src2 == mong2, 'giu_tang_nen_xem': giu})
        ghi('D6', not loi, {'loi_trang': loi[:3]})
        await br.close()

if __name__ == '__main__':
    asyncio.run(chay())
    os.makedirs(os.path.join(G, 'ket_qua', 'qd60'), exist_ok=True)
    json.dump(KQ, open(os.path.join(G, 'ket_qua', 'qd60', 'nghiem_thu_de_trong.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    sys.exit(0 if KQ and all(v['dat'] for v in KQ.values()) else 1)
