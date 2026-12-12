"""Công cụ cho người dùng mô phỏng (K3-MP): thao tác trang Bàn soạn thảo thật bằng trình duyệt không giao diện, chụp màn hình, chốt bản.
Máy chủ chạy chế độ phát lại: bản nháp là đầu ra thật của VBHC v1 8B đã chạy trên Mac cho bộ đề m12; ô Từ văn bản cũ, kiểm, xuất .docx là mã thật.
  python3 scripts/k3mp/phien.py mo N1                      mở máy chủ của người dùng N1 (nhật ký bật, thư mục k3mp/may/N1)
  python3 scripts/k3mp/phien.py soan N1 M12-0030           ô Soạn nháp với năm trường của việc → k3mp/phien/N1/M12-0030_soan.{txt,co.txt,png}
  python3 scripts/k3mp/phien.py cu N1 M12-0030             ô Từ văn bản cũ, dán văn bản cũ của việc → k3mp/phien/N1/M12-0030_cu.{txt,co.txt,png}
  python3 scripts/k3mp/phien.py chot N1 <mã phiên> <tệp>   chốt bản cuối (như bấm Chốt); ghi mức sửa
  python3 scripts/k3mp/phien.py docx N1 <tệp> <loại> <tên> tải .docx của bản cuối và dựng ảnh trang đầu để xem → k3mp/phien/N1/<tên>.{docx,png}
  python3 scripts/k3mp/phien.py tat N1
Không in văn bản thật của việc (chỉ dùng để chấm sau)."""
import json, os, subprocess, sys, time, urllib.request, asyncio
GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); os.chdir(GOC)
CONG = {'N1': 8811, 'N2': 8812, 'N3': 8813, 'N4': 8814, 'N5': 8815}
def viec(n, v):
    for x in json.load(open('k3mp/viec.json', encoding='utf-8'))[n]:
        if x['viec'] == v: return x
    sys.exit(f'{n} không có việc {v}')
def goi(n, duong, than=None):
    r = urllib.request.Request(f'http://127.0.0.1:{CONG[n]}{duong}', data=json.dumps(than).encode() if than is not None else None, headers={'Content-Type': 'application/json'} if than is not None else {})
    with urllib.request.urlopen(r, timeout=60) as f: b = f.read(); return f.status, b, f.headers.get('Content-Type', '')

async def lai(n, v, o):
    from playwright.async_api import async_playwright
    x = viec(n, v); ra = f'k3mp/phien/{n}'; os.makedirs(ra, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1440, 'height': 1000}, locale='vi-VN'); loi = []
        pg.on('pageerror', lambda e: loi.append(str(e)))
        await pg.goto(f'http://127.0.0.1:{CONG[n]}/'); await pg.wait_for_timeout(500)
        if o == 'soan':
            await pg.select_option('#loai', x['loai']); await pg.fill('#co_quan', x['co_quan']); await pg.fill('#so_ky_hieu', x['so_ky_hieu']); await pg.fill('#ngay', x['ngay']); await pg.fill('#trich_yeu', x['trich_yeu'])
            await pg.click('#nut_soan')
        else:
            await pg.click('aside nav button[data-o="cu"]'); await pg.select_option('#c_loai', x['loai']); await pg.fill('#c_so', x['so_ky_hieu']); await pg.fill('#c_ngay', x['ngay'])
            await pg.fill('#c_ty', x['trich_yeu']); await pg.fill('#c_vb', x['van_ban_cu']['text']); await pg.click('#nut_cu')
        await pg.wait_for_selector('#kiem:not([hidden])', timeout=30000); await pg.wait_for_timeout(400)
        ban = await pg.evaluate('ban_day_du()'); phien = await pg.evaluate('phien_soan'); kiem = await pg.inner_text('#kiem')
        await pg.screenshot(path=f'{ra}/{v}_{o}.png', full_page=False)
        open(f'{ra}/{v}_{o}.txt', 'w', encoding='utf-8').write(ban); open(f'{ra}/{v}_{o}.co.txt', 'w', encoding='utf-8').write(kiem)
        await b.close()
    print(f'mã phiên: {phien}\nbản bắt đầu: {ra}/{v}_{o}.txt ({len(ban.split())} từ)\nkhung kiểm: {ra}/{v}_{o}.co.txt\nảnh màn hình: {ra}/{v}_{o}.png' + (f'\nLỖI TRANG: {loi}' if loi else ''))

if __name__ == '__main__':
    lenh, n = sys.argv[1], sys.argv[2]
    if lenh == 'mo':
        dl = f'k3mp/may/{n}'; os.makedirs(dl, exist_ok=True)
        subprocess.Popen([sys.executable, 'ban_soan_thao/may_chu.py', '--phat-lai', '--nhat-ky', '--cong', str(CONG[n]), '--du-lieu', dl], stdout=open(f'{dl}/may_chu.log', 'a'), stderr=subprocess.STDOUT, start_new_session=True)
        for _ in range(60):
            try: goi(n, '/api/trang_thai'); print(f'máy chủ {n} sẵn sàng ở http://127.0.0.1:{CONG[n]}'); break
            except Exception: time.sleep(1)
        else: sys.exit('máy chủ không lên, xem ' + dl + '/may_chu.log')
    elif lenh in ('soan', 'cu'): asyncio.run(lai(n, sys.argv[3], lenh))
    elif lenh == 'chot':
        ma, b, _ = goi(n, '/api/chot', {'id': sys.argv[3], 'ban_chot': open(sys.argv[4], encoding='utf-8').read()}); print(ma, b.decode())
    elif lenh == 'docx':
        tep, loai, ten = sys.argv[3], sys.argv[4], sys.argv[5]; ra = f'k3mp/phien/{n}'
        ma, b, _ = goi(n, '/api/docx', {'van_ban': open(tep, encoding='utf-8').read(), 'loai': loai, 'ten': ten})
        open(f'{ra}/{ten}.docx', 'wb').write(b)
        subprocess.run(['soffice', '--headless', '--convert-to', 'pdf', '--outdir', ra, f'{ra}/{ten}.docx'], capture_output=True, timeout=120)
        subprocess.run(['pdftoppm', '-r', '70', '-png', '-f', '1', '-l', '1', f'{ra}/{ten}.pdf', f'{ra}/{ten}'], capture_output=True)
        print(f'tệp Word: {ra}/{ten}.docx; ảnh trang đầu: {ra}/{ten}-1.png')
    elif lenh == 'tat':
        subprocess.run(['pkill', '-f', f'may_chu.py --phat-lai --nhat-ky --cong {CONG[n]}']); print('đã tắt', n)
