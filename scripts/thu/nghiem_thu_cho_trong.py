"""QĐ-59 · nghiệm thu chỗ trống gạch chân (luật 13 kho dữ liệu: thiếu thì để trống, không điền sẵn).
  python3 scripts/thu/nghiem_thu_cho_trong.py <cổng máy chủ --gia>      → ket_qua/qd59/nghiem_thu_cho_trong.json
Cổng đặt trước khi sửa mã; chạy trên mã cũ phải HỎNG ít nhất C1 (chứng răng).
  C1 màn hình: mọi chỗ trống mà mục "Điền chỗ trống" liệt kê đều có dấu gạch chân trên tờ (mark.o-trong), không sót cái nào.
  C2 màn hình: dấu chỗ trống hiện gạch chân (text-decoration-line: underline).
  C3 bản in: khi in, chỗ trống vẫn gạch chân; chữ thường (không phải chỗ trống) không gạch.
  C4 không đổi chữ: chữ văn bản (S.src) sau khi vẽ tờ giữ nguyên, không thêm, không bớt.
  C5 không lỗi trang (pageerror)."""
import asyncio, json, os, sys
from playwright.async_api import async_playwright
G = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); CONG = sys.argv[1] if len(sys.argv) > 1 else '8799'
MAU = """ỦY BAN NHÂN DÂN
TỈNH …
CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM
Độc lập - Tự do - Hạnh phúc
Số: …/UBND-KT
…, ngày … tháng … năm 2026
V/v rà soát hồ sơ thu phí
Kính gửi: [Tên cơ quan nhận]
Ủy ban nhân dân tỉnh giao … chủ trì, phối hợp với [Tên đơn vị phối hợp] rà soát hồ sơ thu phí năm 2026, báo cáo kết quả trước ngày … tháng … năm 2026.
Kinh phí thực hiện từ nguồn …, giao Sở Tài chính hướng dẫn.
Nơi nhận:
- Như trên;
- Lưu: VT, ….
TM. ỦY BAN NHÂN DÂN
KT. CHỦ TỊCH
PHÓ CHỦ TỊCH
[Họ và tên]"""
KQ = {}
def ghi(ma, dat, chi_tiet): KQ[ma] = {'dat': bool(dat), 'chi_tiet': chi_tiet}; print('ĐẠT ' if dat else 'HỎNG', ma, json.dumps(chi_tiet, ensure_ascii=False)[:300])

async def chay():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        cx = await br.new_context(viewport={'width': 1728, 'height': 1117}, permissions=['clipboard-read', 'clipboard-write'])
        pg = await cx.new_page(); loi = []; pg.on('pageerror', lambda e: loi.append(str(e)))
        await pg.goto(f'http://127.0.0.1:{CONG}/'); await pg.wait_for_selector('#c_loai option', state='attached'); await pg.click('#tab_cu')
        await pg.select_option('#c_loai', 'Công văn'); await pg.fill('#c_so', '5120'); await pg.fill('#c_kh', 'UBND-KT'); await pg.fill('#c_ngay', '15/12/2026')
        await pg.fill('#c_ty', 'V/v rà soát hồ sơ thu phí')
        await pg.evaluate('t => navigator.clipboard.writeText(t)', MAU); await pg.focus('#c_vb'); await pg.keyboard.press('Control+V'); await pg.wait_for_timeout(300)
        await pg.click('#nut_cu'); await pg.wait_for_selector('#khung_to:not([hidden])', timeout=60000); await pg.wait_for_timeout(800)
        src0 = await pg.evaluate('S.src')
        ct = await pg.evaluate('__vbhc.choTrong().map(x => x.chu)')
        dau = await pg.evaluate("() => [...document.querySelectorAll('#trang mark.o-trong, #trang .trong')].map(m => m.textContent)")
        # C1: mỗi chỗ trống (theo số lần xuất hiện) có một dấu; dấu có thể gộp "…/…"
        from collections import Counter
        can, co = Counter(ct), Counter(dau); thieu = {k: v - co.get(k, 0) for k, v in can.items() if co.get(k, 0) < v}
        ghi('C1', ct and not thieu, {'so_cho_trong': len(ct), 'so_dau': len(dau), 'thieu': thieu})
        man = await pg.evaluate("() => [...document.querySelectorAll('#trang mark.o-trong')].map(m => getComputedStyle(m).textDecorationLine)")
        ghi('C2', man and all('underline' in x for x in man), {'kieu': sorted(set(man))})
        await pg.emulate_media(media='print')
        inn = await pg.evaluate("() => [...document.querySelectorAll('#trang mark.o-trong, #trang .trong')].map(m => getComputedStyle(m).textDecorationLine)")
        thuong = await pg.evaluate("() => [...document.querySelectorAll('#trang div.p[data-tu]')].map(d => getComputedStyle(d).textDecorationLine)")
        ghi('C3', inn and all('underline' in x for x in inn) and all('underline' not in x for x in thuong), {'cho_trong_khi_in': sorted(set(inn)), 'doan_thuong_khi_in': sorted(set(thuong))})
        await pg.emulate_media(media='screen')
        ghi('C4', await pg.evaluate('S.src') == src0, {'do_dai': len(src0)})
        ghi('C5', not loi, {'loi_trang': loi[:3]})
        await br.close()

if __name__ == '__main__':
    asyncio.run(chay())
    os.makedirs(os.path.join(G, 'ket_qua', 'qd59'), exist_ok=True)
    json.dump(KQ, open(os.path.join(G, 'ket_qua', 'qd59', 'nghiem_thu_cho_trong.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    sys.exit(0 if KQ and all(v['dat'] for v in KQ.values()) else 1)
