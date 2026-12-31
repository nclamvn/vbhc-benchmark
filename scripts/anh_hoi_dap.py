"""QĐ-108 · Chụp trang trợ lý thật với câu trả lời ĐÃ GHI LẠI của mô hình (không chạy mô hình, không viết tay câu trả lời nào).
  python3 scripts/anh_hoi_dap.py <thư mục ra> [mã câu …]
Hỏi chung: ket_qua/qd105/hoi_chung_30b.jsonl (30B gốc, 30/12/2026). Hỏi luật: ket_qua/m20/kiem_B7_de_m20.jsonl (30B, phần huấn luyện B7, 24/12/2026).
Vụ việc: ket_qua/qd77 (30B gốc, bản nén 4 bit, 27/12/2026). Tra kho luật, soát trích dẫn, kiểm phép tính, chia di sản là phần mềm chạy thật lúc chụp."""
import json, os, sys, threading, time
from http.server import ThreadingHTTPServer
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(G); sys.path[:0] = [os.path.join(G, x) for x in ('tro_ly', 'ban_soan_thao')]
import may_chu as MC, cong_cu
J = lambda f: {r['id']: r for r in map(json.loads, open(f, encoding='utf-8'))}; chuan = lambda s: ' '.join(s.split())
HC, LU = J('ket_qua/qd105/hoi_chung_30b.jsonl'), J('ket_qua/m20/kiem_B7_de_m20.jsonl'); DE = {i: d['de'] for i, d in J('m105/de_hoi_chung.jsonl').items()} | {i: d['de'].split('Câu hỏi: ')[-1] for i, d in J('m20/de_kiem.jsonl').items() if 'Câu hỏi: ' in d['de']} | {f'de0{k}': open(f'kiem_vu_viec/de0{k}.txt', encoding='utf-8').read().strip() for k in range(1, 7)}
VU = {f'de0{k}': json.load(open(f'ket_qua/qd77/de0{k}_ma_cuoi.json', encoding='utf-8')) for k in (1, 2, 3, 5, 6)}; TIM = {chuan(v): k for k, v in DE.items()}


class Phat:
    "Đưa lại đúng câu trả lời đã ghi. Câu nào chưa ghi thì báo lỗi, không bịa."
    gia = True
    def __init__(self): self.lan = {}
    def bat_bo_day(self, bat): pass
    def sinh(self, tin, bat, cong_cu=None, toi_da=0, nhiet_do=0.0, tien_do=None):
        u = chuan(tin[-1]['content'].split('Câu hỏi: ')[-1]); i = next((k for c, k in TIM.items() if c == u or c in u), None)
        if i is None: raise ValueError('không có câu trả lời đã ghi')
        if i.startswith('de0'): n = self.lan[i] = self.lan.get(i, 0) + 1; v = VU[i]; return json.dumps(v['su_kien'], ensure_ascii=False) if n % 2 else v['ban_dau']
        return (HC.get(i) or LU[i])['tra_loi']


NGUON = {'TO': 'Mô hình 30B gốc, ghi ngày 30/12/2026', 'm2': 'Mô hình 30B có phần huấn luyện B7, ghi ngày 24/12/2026', 'de': 'Mô hình 30B gốc đọc đề và viết, phần mềm chia di sản và soát luật, ghi ngày 27/12/2026'}


def ghi_chan(f, chu, rong):
    """Dải chữ dưới ảnh: ảnh gửi đi đâu cũng còn ghi rõ nguồn câu trả lời."""
    from PIL import Image, ImageDraw, ImageFont
    a = Image.open(f).convert('RGB'); k = a.width / rong; F = ImageFont.truetype(os.environ.get('CHU') or '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', round(12.5 * k)); D = ImageDraw.Draw(a); dong, cu = [], ''
    for w in (chu + '. Dựng lại trên giao diện của trợ lý, không phải quay lúc đang chạy.').split():
        if D.textlength((cu + ' ' + w).strip(), font=F) > a.width - 40 * k: dong.append(cu); cu = w
        else: cu = (cu + ' ' + w).strip()
    dong.append(cu); cao = round((14 + 19 * len(dong)) * k); b = Image.new('RGB', (a.width, a.height + cao), '#16202A'); b.paste(a, (0, 0)); D = ImageDraw.Draw(b)
    for n, t in enumerate(dong): D.text((20 * k, a.height + (7 + 19 * n) * k), t, font=F, fill='#E6EEF6')
    b.save(f, optimize=True)


def main(ra, *chon):
    """Mỗi mục: mã[+mã…][@bề rộng][n: mở bảng nguồn][/số tiêu đề để cắt ảnh, cách nhau dấu phẩy]"""
    from playwright.sync_api import sync_playwright
    from PIL import Image
    os.makedirs(ra, exist_ok=True); ban = MC.Ban(Phat(), None, cong_cu.KhoLuat(), 'that'); sv = ThreadingHTTPServer(('127.0.0.1', 8799), MC.xu_ly(ban, 8799, ())); threading.Thread(target=sv.serve_forever, daemon=True).start(); threading.Thread(target=ban.vong, daemon=True).start()
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=os.environ.get('CHROME') or None)
        for muc in chon:
            muc, _, cat = muc.partition('/'); ds, _, co = muc.partition('@'); rong, nguon = int(co.rstrip('n') or 620), co.endswith('n'); I = ds.split('+'); luat = I[0][:2] in ('m2', 'de')
            t = b.new_page(viewport={'width': rong, 'height': 900}, device_scale_factor=2); t.goto('http://127.0.0.1:8799/'); t.wait_for_timeout(300)
            if luat: t.click('[data-kieu=luat]')
            for n, i in enumerate(I, 1):
                t.fill('#chu', DE[i]); t.click('#gui'); t.wait_for_function(f"() => !document.querySelector('#gui').disabled && document.querySelectorAll('.may').length === {n} && !document.querySelector('.cham')", timeout=60000)
            if not nguon: t.evaluate('() => dongPhai()')
            h = t.evaluate("() => document.body.clientHeight - document.querySelector('#cuon').clientHeight + document.querySelector('#cot').scrollHeight + 8"); t.set_viewport_size({'width': rong, 'height': max(560, min(h, 12000))}); t.evaluate("() => document.querySelector('#cuon').scrollTop = 0"); t.wait_for_timeout(300)
            f = os.path.join(ra, f"{I[0]}{'_nguon' if nguon else ''}.png"); t.screenshot(path=f); H = t.evaluate("() => [...document.querySelectorAll('.may h3')].map(x => [x.getBoundingClientRect().top, x.textContent])"); R = [f]
            if cat:
                a = Image.open(f); Y = [0] + [round((H[int(x)][0] - 12) * 2) for x in cat.split(',')] + [a.height]; R = []
                for n, (u, v) in enumerate(zip(Y, Y[1:]), 1): g = f[:-4] + f'_{n}.png'; a.crop((0, u, a.width, v)).save(g); R.append(g)
                os.remove(f)
            for g in R: ghi_chan(g, NGUON.get(I[0][:2], NGUON['TO']), rong); print(g, Image.open(g).size)
            print('   tiêu đề:', [f'{n}:{x[1][:40]}' for n, x in enumerate(H)]); t.close()
        b.close()


if __name__ == '__main__': main(*sys.argv[1:])
