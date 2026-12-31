"""QĐ-108 · Ảnh hỏi đáp theo khung màn hình MacBook Pro 16 inch (1728 × 1117 điểm, gấp đôi: 3456 × 2234 điểm ảnh, 144 dpi).
  python3 scripts/anh_man_hinh_mac.py <thư mục ra> "<mã câu>=<tên ảnh>[=<chữ trong tên nguồn luật cần mở, từng màn cách nhau dấu |>]" …
Vẫn chỉ phát lại câu trả lời ĐÃ GHI (anh_hoi_dap.Phat). Câu dài chụp thành nhiều màn hình khi cuộn, màn sau bắt đầu ở mẩu chưa hiện hết của màn trước.
Khung cửa sổ trình duyệt là hình vẽ trung tính, không logo, không đồng hồ. Dải chữ cuối màn hình ghi nguồn câu trả lời."""
import os, re, sys, threading
from http.server import ThreadingHTTPServer
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import anh_hoi_dap as A
RONG, CAO, DAU, CHAN = 1728, 1117, 80, 28; TRANG = CAO - DAU - CHAN
NGUON = {'m2': 'Mô hình 30B đã học thêm về luật, ghi ngày 24/12/2026', 'de': 'Mô hình 30B gốc đọc đề và viết; phần mềm chia di sản, soát luật; ghi ngày 27/12/2026'}
KHUNG = """<meta charset=utf-8><style>*{box-sizing:border-box}body{margin:0;font:13px Inter,sans-serif;color:#2A3138;background:#fff}svg{fill:none;stroke:#59636D;stroke-width:1.7;stroke-linecap:round;stroke-linejoin:round}
.t{height:40px;background:#DCE0E5;display:flex;align-items:flex-end;padding-left:16px}.d{display:flex;gap:8px;align-self:center;margin-right:18px}.d i{width:12px;height:12px;border-radius:50%}
.b{height:33px;width:236px;background:#fff;border-radius:10px 10px 0 0;display:flex;align-items:center;gap:9px;padding:0 12px}.b svg{fill:#1B4B7A;stroke:none}.b em{margin-left:auto;font-style:normal;color:#59636D;font-size:15px}
.u{height:40px;background:#fff;border-bottom:1px solid #DDE2E7;display:flex;align-items:center;gap:18px;padding:0 18px}.u div{flex:1;height:29px;border-radius:15px;background:#F0F2F5;display:flex;align-items:center;gap:8px;padding:0 14px}
.g{height:TRANGpx}.c{height:CHANpx;background:#16202A;color:#E6EEF6;display:flex;align-items:center;justify-content:space-between;padding:0 18px;font-size:12.5px}</style>
<div class=t><div class=d><i style="background:#EC6A5E"></i><i style="background:#F4BF4F"></i><i style="background:#61C554"></i></div><div class=b><svg width=15 height=15 viewBox="0 0 16 16"><path d="M2 1h8l4 4v10H2z"/></svg>Trợ lý VBHC<em>×</em></div></div>
<div class=u><svg width=18 height=18 viewBox="0 0 18 18"><path d="M11 4 6 9l5 5"/></svg><svg width=18 height=18 viewBox="0 0 18 18" style="opacity:.35"><path d="m7 4 5 5-5 5"/></svg><svg width=18 height=18 viewBox="0 0 18 18"><path d="M14 9a5 5 0 1 1-1.6-3.7M14 3v3h-3"/></svg><div>127.0.0.1:8770</div></div>
<div class=g></div><div class=c><span>CHU</span><span>PHAN</span></div>""".replace('TRANG', str(TRANG)).replace('CHAN', str(CHAN))
MOC = """() => { const c = document.querySelector('#cuon'), g = c.getBoundingClientRect().top - c.scrollTop, W = document.createTreeWalker(document.querySelector('#cot'), 4), d = new Set(); let t;
  while (t = W.nextNode()) { const r = document.createRange(); r.selectNodeContents(t); for (const q of r.getClientRects()) if (q.height > 8) d.add(Math.round(q.top - g)); }
  return {cao: c.clientHeight, het: c.scrollHeight, dong: [...d].sort((a, b) => a - b), moc: [...document.querySelectorAll('.toi, .may > *, .may li')].filter(x => !x.matches('ul, ol')).map(x => { const r = x.getBoundingClientRect(); return [r.top - g, r.bottom - g, x.matches('h3')]; }).sort((a, b) => a[0] - b[0])}; }"""
MO_NGUON = """tu => { const N = [...document.querySelectorAll('#phai .ng')]; if (!N.length) return ''; const k = Math.max(0, tu ? N.findIndex(x => x.querySelector('summary').innerText.replace(/\\s+/g, ' ').includes(tu)) : 0);
  N.forEach((x, i) => { x.open = i === k; }); const t = document.querySelector('#phai .ph-than'); t.scrollTop = 0; t.scrollTop = N[Math.max(0, k - 1)].getBoundingClientRect().top - t.getBoundingClientRect().top - 16; return N[k].querySelector('summary').innerText.replace(/\\s+/g, ' '); }"""


def cat_man(M):
    "Vị trí cuộn từng màn: màn sau bắt đầu ở mẩu đầu tiên chưa hiện hết của màn trước."
    V, H, S = M['cao'], M['het'], [0]
    cuoi = max([d - 5 for d in M['dong'] if H - V - 8 <= d - 5 <= H - V], default=H - V)   # màn cuối: mép trên không cắt ngang dòng chữ (nếu lệch không quá 8 điểm)
    while S[-1] + V < H - 24:
        s = S[-1]; K = M['moc']; j = next((j for j, (a, b, _) in enumerate(K) if b > s + V - 18 and a > s + V * .35), None); n = None if j is None else K[j - (K[j - 1][2] and K[j - 1][0] > s + V * .35)][0] - 3
        if n is None: n = max([d - 5 for d in M['dong'] if d - 5 <= s + V - 60], default=s + V - 90)
        S.append(cuoi if n > cuoi - 40 else n)
    return S


def main(ra, *muc):
    from playwright.sync_api import sync_playwright
    from PIL import Image
    import io
    muc = [(m.split('=') + [''])[:3] for m in muc]; os.makedirs(ra, exist_ok=True)
    ban = A.MC.Ban(A.Phat(), None, A.cong_cu.KhoLuat(), 'that'); sv = ThreadingHTTPServer(('127.0.0.1', 8799), A.MC.xu_ly(ban, 8799, ())); threading.Thread(target=sv.serve_forever, daemon=True).start(); threading.Thread(target=ban.vong, daemon=True).start()
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=os.environ.get('CHROME') or None)
        t = b.new_page(viewport={'width': RONG, 'height': TRANG}, device_scale_factor=2); k = b.new_page(viewport={'width': RONG, 'height': CAO}, device_scale_factor=2); t.goto('http://127.0.0.1:8799/'); t.wait_for_timeout(300)
        for i, _, _ in reversed(muc):
            t.click('#moi'); t.click(f"[data-kieu={'luat' if i[:2] in ('m2', 'de') else 'chung'}]"); t.fill('#chu', A.DE[i]); t.click('#gui')
            t.wait_for_function("() => !document.querySelector('#gui').disabled && document.querySelectorAll('.may').length === 1 && !document.querySelector('.cham')", timeout=60000)
        for n, (i, ten, mo) in enumerate(muc):
            t.click(f'#viec .muc >> nth={n}'); t.wait_for_timeout(150)
            if i[:2] in ('m2', 'de'): t.click('.may button:has-text("nguồn")'); t.wait_for_timeout(150)
            S = cat_man(t.evaluate(MOC)); mo = mo.split('|') + [''] * 20
            for m, s in enumerate(S, 1):
                t.evaluate("s => document.querySelector('#cuon').scrollTop = s", s); mn = t.evaluate(MO_NGUON, mo[m - 1]); t.mouse.move(5, 5); t.evaluate("() => document.activeElement.blur()"); t.wait_for_timeout(200); anh = Image.open(io.BytesIO(t.screenshot())).convert('RGB')
                k.set_content(KHUNG.replace('>CHU<', '>' + NGUON.get(i[:2], 'Mô hình 30B gốc, ghi ngày 30/12/2026') + '. Dựng lại trên giao diện của trợ lý, không phải quay lúc đang chạy.<').replace('>PHAN<', f'>Màn hình {m}/{len(S)}<' if len(S) > 1 else '><')); k.wait_for_timeout(60)
                nen = Image.open(io.BytesIO(k.screenshot())).convert('RGB'); nen.paste(anh, (0, DAU * 2)); f = os.path.join(ra, ten + (f' man {m}' if len(S) > 1 else '') + '.png'); nen.save(f, optimize=True, dpi=(144, 144)); print(f, nen.size, mn)
        b.close()


if __name__ == '__main__': main(*sys.argv[1:])
