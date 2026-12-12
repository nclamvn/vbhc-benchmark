"""Cào cặp đầu vào → văn bản, VÒNG THỬ (QĐ-33). Cặp: tin họp trên baochinhphu.vn (đăng trong ngày họp) ↔ Thông báo kết luận TB-VPCP.
Tiêu chuẩn cào: robots.txt hai trang đều cho phép (đã kiểm 09/12/2026); 1 yêu cầu mỗi 1,1 giây; nhận dạng trung thực, không gửi thông tin người dùng;
chỉ trang công khai. Thông báo kết luận là văn bản hành chính (theo hiểu biết của dự án, Luật SHTT không bảo hộ), được lưu toàn văn.
Bài báo có bản quyền: CHỈ lưu đường dẫn, tiêu đề và dữ kiện trích ra (cơ quan, ngày, số liệu), không lưu toàn văn vào kho.

  python3 vong_thu.py <thư mục làm việc> [số cặp=50]
Ra: tb.jsonl (thông báo, toàn văn), tin.jsonl (dòng thời gian tin: id, ngày, tiêu đề, đường dẫn), cap.jsonl (cặp + dữ kiện + độ phủ), bang.json"""
import gzip, re, html, json, os, sys, time, random, subprocess, urllib.request, urllib.parse, http.cookiejar, datetime, collections
UA = 'VBHC-research/0.1 (du an du lieu mo van ban hanh chinh; 1 yeu cau/1,1 giay)'
D = sys.argv[1]; N = int(sys.argv[2]) if len(sys.argv) > 2 else 50; os.makedirs(D, exist_ok=True)
HAN = time.time() + float(os.environ.get('VBHC_HAN', '1e9'))   # chạy từng đoạn (máy ảo chỉ cho mỗi lệnh ~3 phút): hết giờ thì lưu và thoát, chạy lại sẽ tiếp tục
class HetGio(Exception): pass
cj = http.cookiejar.CookieJar(); OP = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj)); _t = [0.0]
def lay(url, data=None, nhi_phan=False):
    if time.time() > HAN: raise HetGio()
    w = 1.1 - (time.time() - _t[0])
    if w > 0: time.sleep(w)
    rq = urllib.request.Request(url, data=urllib.parse.urlencode(data).encode() if data else None, headers={'User-Agent': UA, 'Accept-Encoding': 'identity'})
    for lan in range(3):
        try:
            r = OP.open(rq, timeout=60); b = r.read(); _t[0] = time.time()
            if r.headers.get('Content-Encoding') == 'gzip' or b[:2] == b'\x1f\x8b': b = gzip.decompress(b)   # baochinhphu.vn nén gzip dù yêu cầu identity
            return b if nhi_phan else b.decode('utf-8', 'replace')
        except Exception as e:
            _t[0] = time.time(); time.sleep(3 * (lan + 1)); loi = e
    raise loi
chu = lambda s: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s))).strip()
am = lambda s: [x for x in re.findall(r'[a-zà-ỹđ0-9]+', (s or '').lower()) if len(x) > 1]

# ---- 1. danh sách TB-VPCP "kết luận" 2025–2026 (vanban.chinhphu.vn, mục chỉ đạo điều hành)
U = 'https://vanban.chinhphu.vn/he-thong-van-ban?classid=2&mode=1'
def an(s): return {n: html.unescape(v) for n, v in re.findall(r'<input[^>]*type="hidden"[^>]*name="([^"]+)"[^>]*value="([^"]*)"', s)}
def dong(s):
    out = []
    for r in re.findall(r'<tr[^>]*>(.*?)</tr>', s, re.S):
        m = re.search(r'docid=(\d+)', r); c = [chu(x) for x in re.findall(r'<td[^>]*>(.*?)</td>', r, re.S)]; c = [x for x in c if x]
        if m and c and re.match(r'\d+/TB-VPCP', c[0]): out.append({'docid': m.group(1), 'so': c[0].split()[0], 'ngay': c[1] if len(c) > 1 else '', 'ty': re.sub(r'\s*\d{2}/\d{2}/\d{4}\s*Tài liệu đính kèm\s*$', '', c[-1])})
    return out
def danh_sach():
    p = os.path.join(D, 'ds_tb.jsonl')
    if os.path.exists(p): return [json.loads(l) for l in open(p, encoding='utf-8')]
    ds = {}
    for nam in ('2025', '2026'):
        s = lay(U); f = an(s)
        f.update({'ctrl_191017_163$drdDocOrg': '13998', 'ctrl_191017_163$drdDocYear': nam, 'ctrl_191017_163$txtSearchKeyword': 'kết luận', 'ctrl_191017_163$drdRecordPerPage': '50',
                  'ctrl_191017_163$btnSearch': 'Tìm kiếm', 'ctrl_191017_163$drdDocCategory': '0'})
        s = lay(U, f); trang = 1
        while True:
            moi = [x for x in dong(s) if x['docid'] not in ds]
            for x in dong(s): ds[x['docid']] = x
            print(f'  {nam} trang {trang}: {len(ds)} thông báo', flush=True)
            trang += 1
            if not moi or f'Page${trang}' not in s or trang > 40: break
            f = an(s); f.update({'__EVENTTARGET': 'ctrl_191017_163$grvDocument', '__EVENTARGUMENT': f'Page${trang}'}); f.pop('ctrl_191017_163$btnSearch', None)
            s = lay(U, f)
    out = list(ds.values()); open(p, 'w', encoding='utf-8').write(''.join(json.dumps(x, ensure_ascii=False) + '\n' for x in out)); return out

RE_CHU_TRI = re.compile(r'Kết luận của\s+((?:Phó\s+)?Thủ tướng(?:\s+Thường trực)?\s+Chính phủ)\s+(.+?)\s+tại\s+(cuộc họp|buổi làm việc|Hội nghị|hội nghị|phiên họp)', re.I)
def toan_van(x):
    s = lay(f'https://vanban.chinhphu.vn/?pageid=27160&docid={x["docid"]}')
    u = re.findall(r'https://datafiles\.chinhphu\.vn/cpp/files/vbpq/[^"\' ]+?\.pdf', s)
    if not u: return None
    b = lay(u[0], nhi_phan=True); pf = os.path.join(D, 'tam.pdf'); open(pf, 'wb').write(b)
    t = subprocess.run(['pdftotext', '-layout', pf, '-'], capture_output=True).stdout.decode('utf-8', 'replace'); ocr = False
    if len(re.sub(r'\s', '', t)) < 800:   # bản quét (máy quét Kodak, chỉ có lớp chữ ký số): nhận chữ bằng tesseract tiếng Việt, tối đa 8 trang
        subprocess.run(['pdftoppm', '-r', '300', '-gray', '-l', '8', pf, os.path.join(D, 'tam_tr')], capture_output=True)
        tr = sorted(f for f in os.listdir(D) if f.startswith('tam_tr'))
        env = dict(os.environ, TESSDATA_PREFIX=os.environ.get('TESSDATA_PREFIX', '/tmp/tessdata'))
        t = '\n'.join(subprocess.run(['tesseract', os.path.join(D, f), '-', '-l', 'vie'], capture_output=True, env=env).stdout.decode('utf-8', 'replace') for f in tr)
        for f in tr: os.remove(os.path.join(D, f))
        ocr = True
    return {'url_pdf': u[0], 'text': t, 'ocr': ocr}

# ---- 2. dòng thời gian tin mục Chính trị của baochinhphu.vn (tiêu đề, ngày, đường dẫn)
def dong_thoi_gian(tu='2025-01-01'):
    p = os.path.join(D, 'tin.jsonl'); pt = os.path.join(D, 'tin_tam.json')
    if os.path.exists(p): return [json.loads(l) for l in open(p, encoding='utf-8')]
    st = json.load(open(pt, encoding='utf-8')) if os.path.exists(pt) else {'trang': 1, 'tin': {}}
    tin, trang = st['tin'], st['trang']
    try:
        while trang < 600:
            s = lay(f'https://baochinhphu.vn/timelinelist/102442/{trang}.htm'); moi = 0
            for m in re.finditer(r'href="(/[^"]*-102(\d{12})\d*\.htm)"[^>]*title="([^"]*)"', s):
                i = m.group(2); nd = f'20{i[:2]}-{i[2:4]}-{i[4:6]}'
                if m.group(1) not in tin: tin[m.group(1)] = {'url': 'https://baochinhphu.vn' + m.group(1), 'ngay': nd, 'tieu_de': html.unescape(m.group(3))}; moi += 1
            if trang % 25 == 0: print(f'  tin trang {trang}: {len(tin)} tin, tới {min(v["ngay"] for v in tin.values())}', flush=True)
            trang += 1
            if not moi or min(v['ngay'] for v in tin.values()) < tu: break
    except HetGio:
        json.dump({'trang': trang, 'tin': tin}, open(pt, 'w', encoding='utf-8'), ensure_ascii=False); print(f'  hết giờ ở trang tin {trang}, chạy lại để tiếp tục', flush=True); raise
    out = sorted(tin.values(), key=lambda v: v['ngay']); open(p, 'w', encoding='utf-8').write(''.join(json.dumps(x, ensure_ascii=False) + '\n' for x in out)); return out

# ---- 3. dữ kiện của một văn bản: cơ quan được nêu, ngày tháng, số liệu
RE_CQ = re.compile(r'(?<!\w)((?:Bộ|Ủy ban nhân dân|UBND)\s+(?:tỉnh\s+|thành phố\s+)?(?:[A-ZĐÀ-Ỹ][\wÀ-ỹ]*[ \t]*){1,4}|Ngân hàng Nhà nước|Văn phòng Chính phủ|Thanh tra Chính phủ|Kiểm toán nhà nước)')
RE_NGAY = re.compile(r'(?:ngày\s*)?(\d{1,2})\s*(?:tháng\s*|/)(\d{1,2})(?:\s*(?:năm\s*|/)(\d{4}))?')
RE_SO = re.compile(r'(?<![\w/.,])(\d[\d.,]*)\s*(%|tỷ đồng|nghìn tỷ|triệu đồng|MW|km|ha|tấn|người|dự án|công trình)(?![\wà-ỹ])')
def du_kien(t, bo_ngay=()):
    cq = {re.sub(r'\s+', ' ', m.group(1)).strip() for m in RE_CQ.finditer(t)}
    ng = set()
    for m in RE_NGAY.finditer(t):
        try: d, th = int(m.group(1)), int(m.group(2))
        except ValueError: continue
        if 1 <= d <= 31 and 1 <= th <= 12: ng.add(f'{d:02d}/{th:02d}')
    so = {re.sub(r'\s+', ' ', m.group(0)) for m in RE_SO.finditer(t)}
    return {'co_quan': sorted(cq), 'ngay': sorted(ng - set(bo_ngay)), 'so_lieu': sorted(so)}
def phu(a, b):
    """phần dữ kiện của thông báo (a) có mặt trong tin (b)"""
    k = {}
    for f in ('co_quan', 'ngay', 'so_lieu'):
        if a[f]:
            if f == 'co_quan': k[f] = sum(any(x in y or y in x for y in b[f]) for x in a[f]) / len(a[f])
            else: k[f] = len(set(a[f]) & set(b[f])) / len(a[f])
    return k

def bai(url):
    s = lay(url); m = re.search(r'<(\w+)[^>]*class="[^"]*detail-sapo[^"]*"[^>]*>(.*?)</\1>', s, re.S)
    sapo = chu(m.group(2)) if m else ''
    i = s.find('class="detail-content'); j = min([k for k in (s.find('class="detail-tag', i), s.find('class="detail-author', i + 1), s.find('class="detail-like-fb', i)) if k > i] or [i + 60000])
    than = chu(s[s.find('>', i) + 1:j]) if i > 0 else ''
    return sapo + '\n' + than

def chay():
    ds = danh_sach(); print('thông báo kết luận 2025–2026:', len(ds), flush=True)
    hop = [x for x in ds if RE_CHU_TRI.search(x['ty'])]; print('có người chủ trì rõ:', len(hop), flush=True)
    random.Random(20261209).shuffle(hop)
    tin = dong_thoi_gian(); print('tin dòng thời gian:', len(tin), flush=True)
    theo_ngay = collections.defaultdict(list)
    for v in tin: theo_ngay[v['ngay']].append(v)
    pc = os.path.join(D, 'cap.jsonl'); da = {json.loads(l)['so'] for l in open(pc, encoding='utf-8')} if os.path.exists(pc) else set()
    ptp = os.path.join(D, 'tb.jsonl'); DA_TB = {json.loads(l)['docid']: json.loads(l) for l in open(ptp, encoding='utf-8')} if os.path.exists(ptp) else {}
    ptb = open(ptp, 'a', encoding='utf-8'); oc = open(pc, 'a', encoding='utf-8'); n = len(da)
    for x in hop:
        if n >= N: break
        if x['so'] in da: continue
        tv = DA_TB.get(x['docid']) or toan_van(x)
        if not tv: continue
        if x['docid'] not in DA_TB: ptb.write(json.dumps(dict(x, **tv), ensure_ascii=False) + '\n'); ptb.flush()
        m = RE_CHU_TRI.search(x['ty']); ten = re.split(r'\s*[,–-]\s*|\s+Trưởng\s', m.group(2))[0].strip()
        mh = re.search(r'Ngày\s+(\d{1,2})\s+tháng\s+(\d{1,2})\s+năm\s+(\d{4})', tv['text'])
        if not mh: continue
        nh = datetime.date(int(mh.group(3)), int(mh.group(2)), int(mh.group(1)))
        q = set(am(x['ty'])) - set(am('kết luận của phó thủ tướng chính phủ thường trực tại cuộc họp về buổi làm việc với hội nghị trực tuyến toàn quốc')) - set(am(ten))
        # ứng viên: mọi tin trong 0–2 ngày kể từ ngày họp; xếp theo độ trùng chủ đề của tiêu đề (tiêu đề hay bỏ tên người chủ trì), lấy 4 tin đầu để đọc
        tat = [v for k in range(0, 3) for v in theo_ngay.get((nh + datetime.timedelta(days=k)).isoformat(), [])]
        diem = lambda v: len(q & set(am(v['tieu_de']))) / max(1, len(q)) + (0.5 if ten.split()[-1] in v['tieu_de'] else 0)
        ung = [v for v in sorted(tat, key=diem, reverse=True) if diem(v) > 0][:4]
        tot = None
        for v in ung:
            try: t = bai(v['url'])
            except Exception: continue
            if ten not in t and ten.split()[-1] not in v['tieu_de']: continue
            d = len(q & set(am(v['tieu_de'] + ' ' + t[:1500]))) / max(1, len(q))
            if not tot or d > tot[0]: tot = (d, v, t)
        cap = {'so': x['so'], 'docid': x['docid'], 'ngay_tb': x['ngay'], 'ngay_hop': nh.isoformat(), 'chu_tri': ten, 'ty': x['ty'], 'so_ung_vien': len(ung), 'so_tin_trong_cua_so': len(tat), 'ocr': tv.get('ocr')}
        if tot and tot[0] >= 0.3:
            # phần kết luận của thông báo: từ câu "kết luận" trở đi
            k = re.search(r'kết luận\s*(?:và chỉ đạo)?\s*như sau', tv['text'], re.I); kl = tv['text'][k.start():] if k else tv['text']
            a = du_kien(kl, bo_ngay={f'{nh.day:02d}/{nh.month:02d}'}); b = du_kien(tot[2])
            cap.update({'tin': {'url': tot[1]['url'], 'tieu_de': tot[1]['tieu_de'], 'ngay': tot[1]['ngay'], 'so_chu': len(tot[2].split())}, 'khop_chu_de': round(tot[0], 3),
                        'du_kien_tb': a, 'du_kien_tin': b, 'phu': phu(a, b)})
        oc.write(json.dumps(cap, ensure_ascii=False) + '\n'); oc.flush(); n += 1
        print(f"{x['so']} {nh} {ten} | ứng viên {len(ung)} | {'GHÉP ' + str(round(tot[0], 2)) if tot and tot[0] >= 0.3 else 'không ghép được'}", flush=True)
    C = [json.loads(l) for l in open(pc, encoding='utf-8')]; G = [c for c in C if c.get('tin')]
    def tb(c): v = [x for x in c['phu'].values()]; return sum(v) / len(v) if v else 0
    B = {'so_thong_bao_thu': len(C), 'ghep_duoc': len(G), 'phu_co_quan_trung_vi': sorted(c['phu'].get('co_quan', 0) for c in G)[len(G) // 2] if G else None,
         'phu_ngay_trung_vi': sorted(c['phu'].get('ngay', 0) for c in G if 'ngay' in c['phu'])[len([c for c in G if 'ngay' in c['phu']]) // 2] if any('ngay' in c['phu'] for c in G) else None,
         'cap_phu_it_nhat_mot_nua_co_quan_va_han': sum(1 for c in G if c['phu'].get('co_quan', 0) >= 0.5 and c['phu'].get('ngay', 1) >= 0.5),
         'cong': 'ghép đúng ≥90% (kiểm mẫu) và ≥60% cặp ghép được có tin chứa ≥ nửa cơ quan được giao và ≥ nửa ngày/hạn của thông báo'}
    B['ty_le_dat_phu'] = round(B['cap_phu_it_nhat_mot_nua_co_quan_va_han'] / len(G), 3) if G else 0
    json.dump(B, open(os.path.join(D, 'bang.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print(json.dumps(B, ensure_ascii=False, indent=1))
if __name__ == '__main__':
    try: chay()
    except HetGio: print('HẾT GIỜ: chạy lại cùng lệnh để tiếp tục', flush=True)
