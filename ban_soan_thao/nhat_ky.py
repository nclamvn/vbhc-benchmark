"""Sổ nhật ký của Bàn soạn thảo: một tệp JSONL trong máy, không gửi đi đâu.
Mỗi phiên có hai sự kiện: 'tao' (đầu vào, căn cứ đã đưa, bản nháp, cờ kiểm, thời gian) và 'chot' (bản người dùng chốt).
Mức sửa = 1 − tỷ lệ giống nhau theo từ giữa bản nháp và bản chốt (0 là giữ nguyên, 1 là viết lại hết)."""
import difflib, json, os, re, statistics, sys, threading, time
def thu_muc_mac_dinh():
    """Chỗ lưu sổ: thư mục dữ liệu ứng dụng của hệ điều hành, không phải Documents hay Desktop (hai chỗ hay được iCloud, OneDrive đồng bộ lên mạng)."""
    if sys.platform == 'darwin': return os.path.expanduser('~/Library/Application Support/VBHC/ban_soan_thao')
    if os.name == 'nt': return os.path.join(os.environ.get('LOCALAPPDATA') or os.path.expanduser('~'), 'VBHC', 'ban_soan_thao')
    return os.path.join(os.environ.get('XDG_DATA_HOME') or os.path.expanduser('~/.local/share'), 'vbhc', 'ban_soan_thao')
DONG_BO = ('/Library/Mobile Documents/', '/Library/CloudStorage/', 'Dropbox', 'OneDrive', 'Google Drive', 'GoogleDrive', 'iCloud', 'pCloud', 'Box Sync')
def canh_bao_dong_bo(p):
    """Trả lời cảnh báo nếu thư mục có thể bị dịch vụ đám mây đồng bộ đi, không thì None."""
    r = os.path.realpath(os.path.expanduser(p)); h = os.path.realpath(os.path.expanduser('~'))
    if any(x in r for x in DONG_BO): return 'Thư mục này nằm trong vùng của một dịch vụ đồng bộ đám mây: nội dung nhật ký có thể bị tải lên mạng.'
    if sys.platform == 'darwin' and any(r == os.path.join(h, x) or r.startswith(os.path.join(h, x) + os.sep) for x in ('Documents', 'Desktop')):
        return 'Thư mục này nằm trong Documents hoặc Desktop. Nếu máy bật iCloud cho Desktop và Documents, nhật ký sẽ được đồng bộ lên mạng.'
    return None
SAU_MUC = ('dau_vao', 'can_cu_dua', 'ban_nhap', 'co', 'ban_chot', 'thoi_gian')
def muc_sua(a, b):
    wa, wb = re.findall(r'\S+', a or ''), re.findall(r'\S+', b or '')
    if not wa and not wb: return 0.0
    return round(1 - difflib.SequenceMatcher(None, wa, wb, autojunk=False).ratio(), 4)
def tom_tat(p):
    d = p.get('dau_vao') or {}
    if p.get('o') in ('soan', 'cu'): return f"{d.get('so_ky_hieu', '')} · {d.get('trich_yeu', '')}"[:160]
    try: t = json.loads(p.get('ban_nhap') or ''); return f"{t.get('so_ky_hieu', '')} · {t.get('trich_yeu', '')}"[:160]
    except Exception: return 'Văn bản dán, ' + str(len(d.get('van_ban') or '')) + ' ký tự'
class NhatKy:
    """bat=False (mặc định của máy chủ): không ghi gì xuống đĩa. Chỉ bật khi người dùng đồng ý, ví dụ người dùng thử trong K3."""
    def __init__(self, thu_muc, bat=True):
        self.bat = bat; self.noi = thu_muc; self.canh_bao = canh_bao_dong_bo(thu_muc) if bat else None
        if bat: os.makedirs(thu_muc, exist_ok=True)
        self.f = os.path.join(thu_muc, 'nhat_ky.jsonl'); self.khoa = threading.Lock()
    def ghi(self, rec):
        if not self.bat: return
        rec = dict(rec, luc=time.strftime('%Y-%m-%dT%H:%M:%S'))
        with self.khoa, open(self.f, 'a', encoding='utf-8') as o: o.write(json.dumps(rec, ensure_ascii=False) + '\n')
    def phien(self):
        P = {}
        if os.path.exists(self.f):
            for l in open(self.f, encoding='utf-8'):
                r = json.loads(l)
                if r['su_kien'] not in ('tao', 'chot'): continue   # tu_choi, bao_nham: không phải phiên
                p = P.setdefault(r['id'], {'id': r['id']})
                if r['su_kien'] == 'tao': p.update({k: r.get(k) for k in ('o', 'dau_vao', 'can_cu_dua', 'ban_nhap', 'co', 'sach', 'thoi_gian')}, luc_tao=r['luc'])
                else: p.update(ban_chot=r['ban_chot'], muc_sua=r['muc_sua'], giay_sua=r.get('giay_sua'), luc_chot=r['luc'])
        return list(P.values())
    def tu_choi(self):
        return [json.loads(l) for l in open(self.f, encoding='utf-8') if '"tu_choi"' in l and json.loads(l)['su_kien'] == 'tu_choi'] if os.path.exists(self.f) else []
    def bao_nham(self):
        """Số lần người dùng bấm "Báo nhầm", theo nhóm cờ: số đo độ đúng của cờ do người xác nhận."""
        if not os.path.exists(self.f): return {}
        import collections
        return dict(collections.Counter(json.loads(l).get('nhom', '') for l in open(self.f, encoding='utf-8') if '"bao_nham"' in l and json.loads(l)['su_kien'] == 'bao_nham'))
    def thong_ke(self):
        P = self.phien(); C = [p for p in P if 'ban_chot' in p]
        def tk(o):
            X = [p for p in P if p.get('o') == o]; Y = [p for p in X if 'ban_chot' in p]
            return {'phien': len(X), 'da_chot': len(Y), 'muc_sua_trung_vi': round(statistics.median(p['muc_sua'] for p in Y), 4) if Y else None,
                    'giu_nguyen': sum(p['muc_sua'] == 0 for p in Y), 'thoi_gian_trung_vi': round(statistics.median(p['thoi_gian'] for p in X), 1) if X else None}
        return {'bat': self.bat, 'soan': tk('soan'), 'trich': tk('trich'), 'cu': tk('cu'), 'tu_choi': len(self.tu_choi()), 'bao_nham': self.bao_nham(), 'du_sau_muc': sum(all(k in p and p[k] is not None for k in SAU_MUC) for p in C), 'da_chot': len(C),
                'gan_day': [{k: p.get(k) for k in ('id', 'o', 'luc_tao', 'sach', 'thoi_gian', 'muc_sua')} | {'so_co': len(p.get('co') or []), 'tom_tat': tom_tat(p)} for p in P[-30:][::-1]]}
