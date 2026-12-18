"""Bàn soạn thảo VBHC · máy chủ trong máy (mốc K2). Chỉ nghe ở 127.0.0.1, chặn mọi kết nối ra ngoài, một việc mô hình một lúc.
  python3 ban_soan_thao/may_chu.py --model <thư mục mô hình trong máy>     chạy thật (Mac)
  python3 ban_soan_thao/may_chu.py --gia                                   chế độ thử giao diện, KHÔNG phải mô hình
Mở http://127.0.0.1:8765 trên trình duyệt.
Nhật ký TẮT mặc định; --nhat-ky để bật (người dùng thử K3). Chỗ lưu: --du-lieu, mặc định thư mục dữ liệu ứng dụng của hệ điều hành
(macOS: ~/Library/Application Support/VBHC/ban_soan_thao), không phải Documents.
Tra cứu: --tra-cuu m11 (mặc định từ 08/12/2026, chỉ mục mở rộng, QĐ-22) hoặc --tra-cuu cu (đúng điều kiện tệp v6 đã công bố, dùng cho phép thử trùng khớp)."""
import argparse, json, os, queue, re, socket, sys, threading, time, traceback, uuid
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
NGOAI = []; _connect = socket.socket.connect
def _chan(self, addr, *a, **k):
    if isinstance(addr, tuple) and addr[0] not in ('127.0.0.1', '::1', 'localhost'): NGOAI.append(addr[0]); raise OSError(f'Bàn soạn thảo chặn kết nối ra ngoài: {addr[0]}')
    return _connect(self, addr, *a, **k)
socket.socket.connect = _chan
os.environ['HF_HUB_OFFLINE'] = '1'; os.environ['TRANSFORMERS_OFFLINE'] = '1'
import loi, nhat_ky, van_ban_cu, xuat_docx
# Tên sản phẩm của mô hình. Nguồn gốc luôn đi kèm: hiện khi rê chuột vào chân trang, và ghi trong README.
TEN_MO_HINH = loi.MAC_DINH['ten']; GOC_MO_HINH = loi.MAC_DINH['nguon_goc']   # mo_hinh/mac_dinh.json

class MayGia(loi.Loi):
    """Thay mô hình khi thử giao diện ở máy không có MLX. Trả bản 2.0 đã công bố nếu đầu vào trùng một đề, còn lại trả một bản mẫu cố định."""
    def __init__(self):
        super().__init__(); DA = [json.loads(l) for l in open('m3/test_dap_an.jsonl', encoding='utf-8')]
        P = {json.loads(l)['id']: json.loads(l)['tra_loi'] for l in open(os.environ.get('VBHC_GIA_M3') or loi.MAC_DINH['dau_ra_m3'], encoding='utf-8')}   # VBHC_GIA_M3: phép kiểm K2 ghim tệp v6 để so đường ống 2.1
        self.san = {(d['dap_an']['so_ky_hieu_chuan'], d['dap_an']['ngay_ban_hanh']): P[d['id']] for d in DA if d['id'] in P}
        if os.path.exists(loi.MAC_DINH['dau_ra_m12']):   # K3 mô phỏng: phát lại đầu ra thật của mô hình mặc định trên bộ đề m12 (đã chạy trên Mac)
            P12 = {json.loads(l)['id']: json.loads(l)['tra_loi'] for l in open(loi.MAC_DINH['dau_ra_m12'], encoding='utf-8')}
            for l in open('m12/dap_an.jsonl', encoding='utf-8'):
                d = json.loads(l)
                if d['id'] in P12: self.san.setdefault((d['dap_an']['so_ky_hieu_chuan'], d['dap_an']['ngay_ban_hanh']), P12[d['id']])
        self.luong = threading.get_ident()      # bắt chước MLX: chỉ chạy được ở luồng đã nạp, để phép thử máy chứa bắt được lỗi gọi sai luồng
    def _dung_luong(self):
        if threading.get_ident() != self.luong: raise RuntimeError('mô hình bị gọi từ luồng khác luồng đã nạp')
    def soan_nhap(self, loai, co_quan, so_ky_hieu, ngay, trich_yeu, ngoai_pham_vi=False, tien_do=None, y_chi_dao=''):
        self._dung_luong(); cb = self.chuan_bi_soan(loai, co_quan, so_ky_hieu, ngay, trich_yeu, ngoai_pham_vi, y_chi_dao)
        tho = self.san.get((cb['truong'][2], cb['truong'][3])) or f'{cb["truong"][1].upper()}\n\nSố: {cb["truong"][2]}\n\n{loai.upper()}\n{cb["truong"][4]}\n\n[BẢN MẪU CỦA CHẾ ĐỘ THỬ, KHÔNG PHẢI MÔ HÌNH]\n\nNơi nhận:\n- Như trên;\n- Lưu: VT.'
        for k in range(1, 9):   # bắt chước chữ hiện dần: tám nhịp trong khoảng 1,2 giây
            time.sleep(0.15)
            if tien_do: tien_do(tho[:len(tho) * k // 8])
        kq = self.hau_xu_ly(tho, cb); kq['giay'] = 1.2; return kq
    def trich_thong_tin(self, van_ban):
        self._dung_luong()
        if not (van_ban or '').strip(): raise loi.TuChoi('Văn bản rỗng.')
        j = loi.MOC.t3(van_ban); return {'tho': json.dumps(j, ensure_ascii=False), 'truong': j, 'giay': 0.1}

class DaHuy(Exception):
    """Người dùng dừng việc đang viết."""

class Ban:
    def __init__(self, may, du_lieu, che_do, ten_mo_hinh, goc='', nhat_ky_bat=False):
        self.may, self.che_do, self.ten, self.goc = may, che_do, ten_mo_hinh, goc; self.nk = nhat_ky.NhatKy(du_lieu, bat=nhat_ky_bat)
        self.viec = {}; self.hang = queue.Queue(); self.thu_tu = []; self.khoa = threading.Lock()
        self.f_loi = os.path.join(du_lieu if nhat_ky_bat else os.path.join(os.path.expanduser('~'), '.vbhc_tam'), 'loi.txt'); os.makedirs(os.path.dirname(self.f_loi), exist_ok=True)   # tệp lỗi chỉ ghi dấu vết kỹ thuật, không ghi nội dung
    def them(self, o, dau_vao):
        v = {'id': uuid.uuid4().hex[:12], 'o': o, 'dau_vao': dau_vao, 'trang_thai': 'cho', 't_tao': time.time()}
        with self.khoa: self.viec[v['id']] = v; self.thu_tu.append(v['id'])
        self.hang.put(v['id']); return v['id']
    def chay_viec(self):
        """Vòng làm việc. PHẢI chạy ở đúng luồng đã nạp mô hình: MLX gắn luồng tính GPU với luồng hệ điều hành, gọi sinh chữ từ luồng khác sẽ lỗi
        'There is no Stream(gpu, 0) in current thread'. Vì vậy luồng chính nạp mô hình rồi chạy vòng này, còn máy chủ HTTP chạy ở luồng phụ."""
        while True:
            try: i = self.hang.get(timeout=0.5)
            except queue.Empty: continue
            v = self.viec[i]
            if v['trang_thai'] == 'huy': continue   # huỷ khi còn chờ lượt
            v['trang_thai'] = 'dang_chay'; v['t_chay'] = time.time()
            try:
                d = v['dau_vao']
                kq = self.may.soan_nhap(d['loai'], d['co_quan'], d['so_ky_hieu'], d['ngay'], d['trich_yeu'], tien_do=lambda s, v=v: self._tien_do(v, s), y_chi_dao=d.get('y_chi_dao', '')) if v['o'] == 'soan' else self.may.trich_thong_tin(d['van_ban'])
                v['ket_qua'] = kq; v['trang_thai'] = 'xong'
                if v['o'] == 'soan': self.nk.ghi({'su_kien': 'tao', 'id': v['id'], 'o': 'soan', 'dau_vao': d, 'can_cu_dua': kq['can_cu_dua'], 'ban_nhap': kq['ban_nhap'], 'ban_nhap_tho': kq['ban_nhap_tho'],
                                                  'co': kq['co'] + [{'nhom': 'the_thuc', 'ma': x['ma']} for x in kq['the_thuc']['loi']], 'sach': kq['sach'], 'thoi_gian': kq['giay']})
                else: self.nk.ghi({'su_kien': 'tao', 'id': v['id'], 'o': 'trich', 'dau_vao': d, 'can_cu_dua': [], 'ban_nhap': json.dumps(kq['truong'], ensure_ascii=False) if kq['truong'] else kq['tho'],
                                   'co': [] if kq['truong'] else [{'nhom': 'trich', 'ma': 'khong_ra_du_bon_truong'}], 'sach': kq['truong'] is not None, 'thoi_gian': kq['giay']})
            except loi.TuChoi as e: v['trang_thai'] = 'tu_choi'; v['loi'] = str(e)
            except DaHuy: v['trang_thai'] = 'huy'
            except Exception as e:
                v['trang_thai'] = 'loi'; v['loi'] = f'{type(e).__name__}: {str(e)[:300]}'; print('LỖI khi chạy việc:', v['loi'], flush=True)
                with open(self.f_loi, 'a', encoding='utf-8') as o: o.write(time.strftime('%F %T ') + v['o'] + '\n' + traceback.format_exc() + '\n')
            v['t_xong'] = time.time()
    def _tien_do(self, v, s):
        v['tam'] = s
        if v.get('huy'): raise DaHuy()   # dừng giữa chừng: ném ra từ trong vòng sinh chữ, ở đúng luồng mô hình
    def huy(self, i):
        """Người dùng bấm Dừng. Việc đang chờ thì bỏ lượt; việc đang chạy thì dừng ở nhịp chữ hiện dần kế tiếp, giữ phần chữ đã viết."""
        v = self.viec.get(i)
        if not v: raise loi.TuChoi('Không có việc này.')
        if v['trang_thai'] == 'cho': v['trang_thai'] = 'huy'; v['t_xong'] = time.time()
        elif v['trang_thai'] == 'dang_chay': v['huy'] = True
        return v['trang_thai']
    def xem(self, i):
        v = self.viec.get(i)
        if not v: return None
        with self.khoa: truoc = sum(self.viec[j]['trang_thai'] in ('cho', 'dang_chay') for j in self.thu_tu[:self.thu_tu.index(i)])
        r = {'id': i, 'o': v['o'], 'trang_thai': v['trang_thai'], 'truoc': truoc, 'da_cho': round(time.time() - v['t_tao'], 1)}
        if v['trang_thai'] in ('dang_chay', 'huy') and v.get('tam'): r['tam'] = v['tam']
        if v['trang_thai'] == 'xong': r['ket_qua'] = {k: x for k, x in v['ket_qua'].items() if k not in ('ban_nhap_tho',)}
        if 'loi' in v: r['loi'] = v['loi']
        return r
    def tu_cu(self, d):
        """Bắt đầu từ văn bản cũ: không qua hàng đợi mô hình, trả kết quả ngay và mở phiên để chốt như bản nháp."""
        kq = van_ban_cu.chuyen(self.may, d.get('van_ban_cu', ''), d.get('loai', ''), d.get('so_ky_hieu', ''), d.get('ngay', ''), d.get('trich_yeu', ''))
        dv = {k: str(d.get(k, ''))[:400] for k in ('loai', 'so_ky_hieu', 'ngay', 'trich_yeu')}
        v = {'id': uuid.uuid4().hex[:12], 'o': 'cu', 'dau_vao': dv, 'trang_thai': 'xong', 't_tao': time.time(), 't_xong': time.time(), 'ket_qua': kq}
        with self.khoa: self.viec[v['id']] = v; self.thu_tu.append(v['id'])
        self.nk.ghi({'su_kien': 'tao', 'id': v['id'], 'o': 'cu', 'dau_vao': dv, 'can_cu_dua': [], 'ban_nhap': kq['ban_nhap'], 'co': kq['co'] + [{'nhom': 'the_thuc', 'ma': x['ma']} for x in kq['the_thuc']['loi']],
                     'sach': kq['sach'], 'thoi_gian': kq['giay']})
        return {'id': v['id'], 'ket_qua': {k: x for k, x in kq.items() if k != 'ban_nhap_tho'}}
    def chot(self, i, ban_chot):
        v = self.viec.get(i)
        if not v or v['trang_thai'] != 'xong': raise loi.TuChoi('Không có phiên đã xong với mã này.')
        goc = v['ket_qua']['ban_nhap'] if v['o'] in ('soan', 'cu') else json.dumps(v['ket_qua']['truong'], ensure_ascii=False)
        if v['o'] == 'trich': ban_chot = json.dumps({k: str((ban_chot or {}).get(k, '')) for k in ('so_ky_hieu', 'ngay_ban_hanh', 'loai_van_ban', 'trich_yeu')}, ensure_ascii=False)
        ms = nhat_ky.muc_sua(goc, ban_chot); self.nk.ghi({'su_kien': 'chot', 'id': i, 'ban_chot': ban_chot, 'muc_sua': ms, 'giay_sua': round(time.time() - v['t_xong'], 1)}); return ms
    def trang_thai(self):
        try: hs = json.load(open(os.path.join(HERE, 'ho_so_the_thuc.json'), encoding='utf-8'))
        except Exception: hs = {}
        return {'the_thuc': {k: hs.get(k) for k in ('ma', 'can_cu', 'kiem_hieu_luc', 'kiem_lai_sau_ngay', 'khong_ap_dung')}, 'che_do': self.che_do, 'mo_hinh': self.ten, 'goc': self.goc, 'loai_soan': list(loi.LOAI_SOAN), 'loai_chua': loi.LOAI_CHUA, 'loai_cu_them': list(van_ban_cu.LOAI_CU_THEM),
                'dang_cho': sum(v['trang_thai'] in ('cho', 'dang_chay') for v in self.viec.values()), 'ket_noi_ngoai_bi_chan': len(NGOAI),
                'nhat_ky': {'bat': self.nk.bat, 'noi': self.nk.noi if self.nk.bat else '', 'canh_bao': self.nk.canh_bao}, 'tra_cuu': os.environ.get('VBHC_TRA_CUU') or 'cu'}

def tao_xu_ly(ban, cong):
    DUOC = {f'127.0.0.1:{cong}', f'localhost:{cong}'}
    class XuLy(BaseHTTPRequestHandler):
        def log_message(self, *a): pass
        def _gui(self, ma, than, kieu='application/json; charset=utf-8', ten_tep=None):
            b = than if isinstance(than, bytes) else json.dumps(than, ensure_ascii=False).encode('utf-8')
            self.send_response(ma); self.send_header('Content-Type', kieu); self.send_header('Content-Length', str(len(b))); self.send_header('Cache-Control', 'no-store')
            if ten_tep:   # tên tệp tiếng Việt (QĐ, Đ…): header HTTP chỉ nhận latin-1, nên kèm bản ASCII và bản UTF-8 theo RFC 6266/5987
                import unicodedata, urllib.parse
                ascii_ten = unicodedata.normalize('NFKD', ten_tep.replace('Đ', 'D').replace('đ', 'd')).encode('ascii', 'ignore').decode() or 'ban_nhap.docx'
                self.send_header('Content-Disposition', f"attachment; filename=\"{ascii_ten}\"; filename*=UTF-8''{urllib.parse.quote(ten_tep)}")
            self.send_header('Content-Security-Policy', "default-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'self'"); self.end_headers(); self.wfile.write(b)
        def _host(self):
            if self.headers.get('Host') not in DUOC: self._gui(403, {'loi': 'Chỉ nhận yêu cầu tới 127.0.0.1.'}); return False
            return True
        def do_GET(self):
            if not self._host(): return
            p = self.path.split('?')[0]
            if p == '/': return self._gui(200, open(os.path.join(HERE, 'trang.html'), 'rb').read(), 'text/html; charset=utf-8')
            if p == '/api/trang_thai': return self._gui(200, ban.trang_thai())
            if p == '/api/thong_ke': return self._gui(200, ban.nk.thong_ke())
            if p.startswith('/api/viec/'):
                r = ban.xem(p.rsplit('/', 1)[1]); return self._gui(200 if r else 404, r or {'loi': 'Không có việc này.'})
            if p == '/vb.js': return self._gui(200, open(os.path.join(HERE, 'vb.js'), 'rb').read(), 'text/javascript; charset=utf-8')
            if p == '/favicon.ico': return self._gui(204, b'', 'image/x-icon')
            self._gui(404, {'loi': 'Không có trang này.'})
        def do_POST(self):
            if not self._host(): return
            if not (self.headers.get('Content-Type') or '').startswith('application/json'): return self._gui(415, {'loi': 'Chỉ nhận JSON.'})
            n = int(self.headers.get('Content-Length') or 0)
            if n > (40_000_000 if self.path in ('/api/docx', '/api/pdf') else 1_000_000): return self._gui(413, {'loi': 'Yêu cầu quá lớn.'})   # QĐ-56: tệp Word, PDF có thể kèm ảnh
            try: d = json.loads(self.rfile.read(n) or b'{}')
            except Exception: return self._gui(400, {'loi': 'JSON không hợp lệ.'})
            try:
                if self.path == '/api/soan':
                    tr, _ = loi.kiem_dau_vao(d.get('loai', ''), d.get('co_quan', ''), d.get('so_ky_hieu', ''), d.get('ngay', ''), d.get('trich_yeu', ''))   # từ chối ngay, không xếp hàng
                    dv = dict(zip(('loai', 'co_quan', 'so_ky_hieu', 'ngay', 'trich_yeu'), tr)); ycd = loi.chuan_y_chi_dao(d.get('y_chi_dao', ''))
                    if ycd: dv['y_chi_dao'] = ycd   # để trống thì đầu vào và nhật ký giữ đúng dạng cũ
                    return self._gui(200, {'id': ban.them('soan', dv)})
                if self.path == '/api/trich':
                    vb = d.get('van_ban') or ''
                    if not vb.strip(): raise loi.TuChoi('Văn bản rỗng.')
                    if len(vb) > 200_000: raise loi.TuChoi('Văn bản quá dài (trên 200.000 ký tự).')
                    return self._gui(200, {'id': ban.them('trich', {'van_ban': vb})})
                if self.path == '/api/huy': return self._gui(200, {'trang_thai': ban.huy(str(d.get('id', '')))})
                if self.path == '/api/phan_hoi':   # "Báo nhầm" một cờ: chỉ ghi mã cờ, không ghi chữ; nhật ký tắt thì không ghi gì
                    if d.get('loai') != 'bao_nham': raise loi.TuChoi('Phản hồi không hợp lệ.')
                    ban.nk.ghi({'su_kien': 'bao_nham', 'id': str(d.get('id', ''))[:20], 'nhom': str(d.get('nhom', ''))[:40], 'ma': str(d.get('ma', ''))[:60]})
                    return self._gui(200, {'ghi': ban.nk.bat})
                if self.path == '/api/chot': return self._gui(200, {'muc_sua': ban.chot(d.get('id', ''), d.get('ban_chot'))})
                if self.path == '/api/cu': return self._gui(200, ban.tu_cu(d))
                if self.path == '/api/pdf':   # QĐ-56: PDF dựng từ chính tệp Word bằng LibreOffice (nếu máy có); không có thì 501 để trang mở hộp in
                    vb = d.get('van_ban') or ''
                    if not vb.strip(): raise loi.TuChoi('Văn bản rỗng.')
                    if not xuat_docx.kiem_khoi(d.get('khoi')): raise loi.TuChoi('Cây khối không hợp lệ.')
                    if not xuat_docx.khop_nguon(d['khoi'], vb, ''.join(str(b.get('khan', '')) for b in d['khoi'] if isinstance(b, dict))): raise loi.TuChoi('Cây khối lệch chữ so với văn bản: không dựng tệp để tránh mất chữ.')
                    ten = re.sub(r'[^\w.-]+', '_', (d.get('ten') or 'ban_nhap').strip())[:60] or 'ban_nhap'
                    try: anh = xuat_docx.doc_anh(d.get('anh'))
                    except (ValueError, TypeError) as e: raise loi.TuChoi(str(e) or 'Ảnh không hợp lệ.')
                    pdf = xuat_docx.sang_pdf(xuat_docx.tao_khoi(d['khoi'], d.get('loai', ''), anh))
                    if pdf is None: return self._gui(501, {'loi': 'Máy chưa có LibreOffice để dựng PDF.'})
                    return self._gui(200, pdf, 'application/pdf', ten + '.pdf')
                if self.path == '/api/docx':
                    vb = d.get('van_ban') or ''
                    if not vb.strip(): raise loi.TuChoi('Văn bản rỗng.')
                    ten = re.sub(r'[^\w.-]+', '_', (d.get('ten') or 'ban_nhap').strip())[:60] or 'ban_nhap'
                    if d.get('khoi') is not None:   # bản 2: trang gửi cây khối đã dựng (vb.js), tệp Word trùng vai trò từng khối với màn hình
                        if not xuat_docx.kiem_khoi(d['khoi']): raise loi.TuChoi('Cây khối không hợp lệ.')
                        if not xuat_docx.khop_nguon(d['khoi'], vb, ''.join(str(b.get('khan', '')) for b in d['khoi'] if isinstance(b, dict))): raise loi.TuChoi('Cây khối lệch chữ so với văn bản: không dựng tệp để tránh mất chữ.')
                        try: anh = xuat_docx.doc_anh(d.get('anh'))
                        except (ValueError, TypeError) as e: raise loi.TuChoi(str(e) or 'Ảnh không hợp lệ.')
                        return self._gui(200, xuat_docx.tao_khoi(d['khoi'], d.get('loai', ''), anh), 'application/vnd.openxmlformats-officedocument.wordprocessingml.document', ten + '.docx')
                    return self._gui(200, xuat_docx.tao(vb, loi.tach_phan_dau(vb), d.get('loai', '')), 'application/vnd.openxmlformats-officedocument.wordprocessingml.document', ten + '.docx')
            except loi.TuChoi as e:
                if self.path in ('/api/soan', '/api/trich', '/api/cu'):      # ghi lần bị từ chối ở cửa: chỉ loại và lý do, không ghi nội dung. Đây là số đo nhu cầu ngoài phạm vi bản 1.
                    ban.nk.ghi({'su_kien': 'tu_choi', 'id': uuid.uuid4().hex[:12], 'o': self.path.rsplit('/', 1)[1], 'loai': str(d.get('loai', ''))[:40] if self.path in ('/api/soan', '/api/cu') else '', 'ly_do': str(e)[:200]})
                return self._gui(422, {'tu_choi': str(e)})
            self._gui(404, {'loi': 'Không có trang này.'})
    return XuLy

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--model', default=''); ap.add_argument('--adapter', default=None); ap.add_argument('--gia', action='store_true'); ap.add_argument('--phat-lai', action='store_true', help='K3 mô phỏng: trả đầu ra thật đã chạy trên Mac cho các đề m3, m12')
    ap.add_argument('--cong', type=int, default=8765); ap.add_argument('--du-lieu', default=nhat_ky.thu_muc_mac_dinh()); ap.add_argument('--nhat-ky', action='store_true', help='bật sổ nhật ký (mặc định tắt)')
    ap.add_argument('--tra-cuu', choices=('m11', 'cu'), default='m11'); a = ap.parse_args()
    if a.tra_cuu == 'm11': os.environ['VBHC_TRA_CUU'] = 'm11'; loi.SOT_BAN = 'v1.1'   # đúng điều kiện đã đo ở M11 (QĐ-22)
    else: os.environ.pop('VBHC_TRA_CUU', None)
    if a.gia: may, che_do, ten = MayGia(), 'thu', 'chế độ thử, không phải mô hình'
    if a.phat_lai: may, che_do, ten = MayGia(), 'phat_lai', 'VBHC v1 8B · phát lại đầu ra đã chạy trên Mac (K3 mô phỏng)'
    if not (a.gia or a.phat_lai):
        if not a.model or not os.path.isdir(a.model): sys.exit('Cần --model là thư mục mô hình trong máy (chạy ban_soan_thao/chuan_bi.py một lần khi có mạng).')
        print('đang nạp mô hình…', flush=True); may, che_do, ten = loi.May(model=a.model, adapter=a.adapter), 'that', TEN_MO_HINH
    ban = Ban(may, os.path.expanduser(a.du_lieu), che_do, ten, GOC_MO_HINH if che_do == 'that' else '', nhat_ky_bat=a.nhat_ky)
    if ban.nk.bat: print('nhật ký BẬT:', ban.nk.f, ('\nCẢNH BÁO: ' + ban.nk.canh_bao) if ban.nk.canh_bao else '', flush=True)
    else: print('nhật ký tắt (bật bằng --nhat-ky)', flush=True)
    sv = ThreadingHTTPServer(('127.0.0.1', a.cong), tao_xu_ly(ban, a.cong))
    print(f'SẴN SÀNG http://127.0.0.1:{a.cong}  (Ctrl+C để dừng)', flush=True)
    threading.Thread(target=sv.serve_forever, daemon=True).start()
    try: ban.chay_viec()
    except KeyboardInterrupt: print('đã dừng')
