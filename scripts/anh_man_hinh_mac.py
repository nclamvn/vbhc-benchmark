"""QĐ-108 · Ảnh hỏi đáp toàn màn hình theo cỡ MacBook Pro 16 inch (1728 × 1117 điểm, gấp đôi: 3456 × 2234 điểm ảnh, 144 dpi).
  python3 scripts/anh_man_hinh_mac.py <thư mục ra> "<mã câu>=<tên ảnh>[=<chữ trong tên nguồn luật cần mở, từng màn cách nhau dấu |>[=<phần trăm: chụp thêm lúc đang trả lời>]]" …
Chỉ phát lại câu trả lời ĐÃ GHI (anh_hoi_dap.Phat). Lúc đang trả lời: câu đã ghi được đưa ra dần qua đúng đường tiến độ của trợ lý rồi dừng ở phần trăm đã chọn để chụp.
Câu dài chụp thành nhiều màn hình khi cuộn, màn sau bắt đầu ở mẩu chưa hiện hết của màn trước. Theo yêu cầu của anh Lâm 31/12 19:35: không khung cửa sổ, không dải chú giải trên ảnh."""
import os, re, sys, threading
from http.server import ThreadingHTTPServer
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import anh_hoi_dap as A
RONG, CAO = 1728, 1117


class PhatDan(A.Phat):
    "Như Phat, thêm: đưa câu đã ghi ra dần rồi dừng ở phần trăm đã chọn, chờ chụp xong mới trả lời hết."
    def __init__(self): super().__init__(); self.dung, self.tiep, self.den = 0, threading.Event(), ''
    def sinh(self, tin, bat, cong_cu=None, toi_da=0, nhiet_do=0.0, tien_do=None):
        s = super().sinh(tin, bat, cong_cu, toi_da, nhiet_do, tien_do)
        if self.dung and tien_do and not s.lstrip().startswith('{'):
            d = s[:int(len(s) * self.dung / 100)].rsplit(' ', 1)[0]; self.dung = 0; self.tiep.clear(); tien_do(d); self.den = d; self.tiep.wait(60)
        return s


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
    muc = [(m.split('=') + ['', ''])[:4] for m in muc]; os.makedirs(ra, exist_ok=True); mh = PhatDan()
    ban = A.MC.Ban(mh, None, A.cong_cu.KhoLuat(), 'that'); sv = ThreadingHTTPServer(('127.0.0.1', 8799), A.MC.xu_ly(ban, 8799, ())); threading.Thread(target=sv.serve_forever, daemon=True).start(); threading.Thread(target=ban.vong, daemon=True).start()
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=os.environ.get('CHROME') or None)
        t = b.new_page(viewport={'width': RONG, 'height': CAO}, device_scale_factor=2); t.goto('http://127.0.0.1:8799/'); t.wait_for_timeout(300)

        def chup(ten, ghi=''):
            t.mouse.move(5, 5); t.evaluate("() => document.activeElement.blur()"); t.wait_for_timeout(200); f = os.path.join(ra, ten + '.png'); a = Image.open(io.BytesIO(t.screenshot())).convert('RGB'); a.save(f, optimize=True, dpi=(144, 144)); print(f, a.size, ghi)
        for i, ten, _, pt in reversed(muc):
            mh.dung, mh.den = int(pt or 0), ''; t.click('#moi'); t.click(f"[data-kieu={'luat' if i[:2] in ('m2', 'de') else 'chung'}]"); t.fill('#chu', A.DE[i]); t.click('#gui')
            if pt:
                while not mh.den: t.wait_for_timeout(100)
                t.wait_for_timeout(1500); t.evaluate("() => document.querySelector('#cuon').scrollTop = 1e9"); chup(ten + ' dang tra loi', mh.den[-40:].replace('\n', ' ')); mh.tiep.set()
            t.wait_for_function("() => !document.querySelector('#gui').disabled && document.querySelectorAll('.may').length === 1 && !document.querySelector('.cham')", timeout=60000)
        for n, (i, ten, mo, _) in enumerate(muc):
            t.click(f'#viec .muc >> nth={n}'); t.wait_for_timeout(150)
            if i[:2] in ('m2', 'de'): t.click('.may button:has-text("nguồn")'); t.wait_for_timeout(150)
            S = cat_man(t.evaluate(MOC)); mo = mo.split('|') + [''] * 20
            for m, s in enumerate(S, 1): t.evaluate("s => document.querySelector('#cuon').scrollTop = s", s); mn = t.evaluate(MO_NGUON, mo[m - 1]); chup(ten + (f' man {m}' if len(S) > 1 else ''), mn[:60])
        b.close()


if __name__ == '__main__': main(*sys.argv[1:])
