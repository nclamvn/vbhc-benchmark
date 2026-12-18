"""Bàn soạn thảo · bản thử trên web (QĐ-53). Chạy trong trình duyệt bằng Pyodide, thay cho máy chủ HTTP trong máy.
Dùng lại đúng lõi của sản phẩm (loi.py, van_ban_cu.py, xuat_docx.py, lớp Ban của may_chu.py), không viết lại luật nào.
  - Sửa từ văn bản cũ, soát thể thức, gắn cờ, dựng tờ, xuất Word: chạy thật trên văn bản người thử dán vào.
  - Soạn nháp: trình duyệt không chạy được mô hình 8B. Chỉ phát lại đầu ra thật đã công bố của VBHC v1 8B cho các đề có sẵn
    (de_co_san.json); bộ kiểm vẫn chạy thật trên bản phát lại. Đề khác thì từ chối, chỉ đường cài bản chạy trong máy.
  - Lấy thông tin vào sổ: bộ luật trích không dùng mô hình (moc_khong_mo_hinh.t3), như chế độ thử của máy chủ.
Không luồng (Pyodide không có luồng thật): việc soạn tính xong ngay, tiến độ chữ hiện dần mô phỏng theo thời gian trôi."""
import base64, json, os, re, sys, time, uuid
GOC = '/vbhc'
sys.path[:0] = [GOC, os.path.join(GOC, 'ban_soan_thao'), os.path.join(GOC, 'scripts')]
os.chdir(GOC); os.environ['VBHC_TRA_CUU'] = 'm11'
import loi, xuat_docx, may_chu   # noqa: E402
loi.SOT_BAN = 'v1.1'   # đúng điều kiện đã đo ở M11 (QĐ-22), như máy chủ mặc định

TU_CHOI_SOAN = ('Bản thử trên web chưa chạy được mô hình 8B, nên chỉ phát lại đầu ra thật của ' + loi.MAC_DINH['ten'] + ' cho các đề có sẵn: '
                'bấm một thẻ "đề có sẵn" ở cột phải. Muốn soạn tự do, cài Bàn soạn thảo chạy trong máy Mac theo hướng dẫn ở kho GitHub.')

class MayWeb(may_chu.MayGia):
    def __init__(self):
        loi.Loi.__init__(self)
        self.de = json.load(open(os.path.join(GOC, 'de_co_san.json'), encoding='utf-8'))
        self.san = {(d['so_ky_hieu'], d['ngay']): d['tho'] for d in self.de}
        self.luong = None
    def _dung_luong(self): pass

class BanWeb(may_chu.Ban):
    def __init__(self):
        super().__init__(MayWeb(), '/tmp/vbhc_web', 'web', loi.MAC_DINH['ten'] + ' · phát lại trên web', '', nhat_ky_bat=False)
    def them(self, o, d):
        if o == 'soan':
            cb = self.may.chuan_bi_soan(d['loai'], d['co_quan'], d['so_ky_hieu'], d['ngay'], d['trich_yeu'], False, d.get('y_chi_dao', ''))
            tho = self.may.san.get((cb['truong'][2], cb['truong'][3]))
            if not tho: raise loi.TuChoi(TU_CHOI_SOAN)
            kq = self.may.hau_xu_ly(tho, cb); g = round(min(12.0, 4.0 + len(tho) / 450), 1); kq['giay'] = g
        else:
            kq = self.may.trich_thong_tin(d['van_ban']); tho = ''; g = 0.6
        v = {'id': uuid.uuid4().hex[:12], 'o': o, 'dau_vao': d, 'trang_thai': 'dang_chay', 't_tao': time.time(), 't_chay': time.time(), 'ket_qua': kq, 'tho': tho, 'g': g}
        self.viec[v['id']] = v; self.thu_tu.append(v['id']); return v['id']
    def xem(self, i):
        v = self.viec.get(i)
        if not v: return None
        if v['trang_thai'] == 'dang_chay':
            t = time.time() - v['t_tao']
            if t < v['g']: v['tam'] = v['tho'][:int(len(v['tho']) * t / v['g'])]
            else: v['trang_thai'] = 'xong'; v['t_xong'] = time.time(); v.pop('tam', None)
        return super().xem(i)
    def huy(self, i):
        v = self.viec.get(i)
        if not v: raise loi.TuChoi('Không có việc này.')
        if v['trang_thai'] == 'dang_chay': self.xem(i)
        if v['trang_thai'] == 'dang_chay': v['trang_thai'] = 'huy'; v['t_xong'] = time.time()
        return v['trang_thai']
    def trang_thai(self):
        r = super().trang_thai(); r['ket_noi_ngoai_bi_chan'] = 0
        r['web'] = {'de_co_san': [{k: d[k] for k in ('id', 'loai', 'co_quan', 'so_ky_hieu', 'ngay', 'trich_yeu', 'nguon')} for d in self.may.de]}
        return r

BAN = BanWeb()

def goi(phuong_thuc, duong, than):
    """Một yêu cầu /api/... của trang → JSON {ma, kieu, than (chuỗi JSON hoặc base64), ten}. Cùng luật cửa vào với may_chu.XuLy."""
    def ra(ma, d): return json.dumps({'ma': ma, 'kieu': 'json', 'than': json.dumps(d, ensure_ascii=False)})
    try:
        p = duong.split('?')[0]
        if phuong_thuc == 'GET':
            if p == '/api/trang_thai': return ra(200, BAN.trang_thai())
            if p == '/api/thong_ke': return ra(200, BAN.nk.thong_ke())
            if p.startswith('/api/viec/'): r = BAN.xem(p.rsplit('/', 1)[1]); return ra(200 if r else 404, r or {'loi': 'Không có việc này.'})
            return ra(404, {'loi': 'Không có trang này.'})
        if len(than or '') > 1_000_000: return ra(413, {'loi': 'Yêu cầu quá lớn.'})
        d = json.loads(than or '{}')
        if p == '/api/soan':
            tr, _ = loi.kiem_dau_vao(d.get('loai', ''), d.get('co_quan', ''), d.get('so_ky_hieu', ''), d.get('ngay', ''), d.get('trich_yeu', ''))
            dv = dict(zip(('loai', 'co_quan', 'so_ky_hieu', 'ngay', 'trich_yeu'), tr)); ycd = loi.chuan_y_chi_dao(d.get('y_chi_dao', ''))
            if ycd: dv['y_chi_dao'] = ycd
            return ra(200, {'id': BAN.them('soan', dv)})
        if p == '/api/trich':
            vb = d.get('van_ban') or ''
            if not vb.strip(): raise loi.TuChoi('Văn bản rỗng.')
            if len(vb) > 200_000: raise loi.TuChoi('Văn bản quá dài (trên 200.000 ký tự).')
            return ra(200, {'id': BAN.them('trich', {'van_ban': vb})})
        if p == '/api/huy': return ra(200, {'trang_thai': BAN.huy(str(d.get('id', '')))})
        if p == '/api/phan_hoi': return ra(200, {'ghi': False})
        if p == '/api/chot': return ra(200, {'muc_sua': BAN.chot(d.get('id', ''), d.get('ban_chot'))})
        if p == '/api/cu':
            if len(d.get('van_ban_cu') or '') > 200_000: raise loi.TuChoi('Văn bản cũ quá dài (trên 200.000 ký tự).')
            return ra(200, BAN.tu_cu(d))
        if p == '/api/docx':
            vb = d.get('van_ban') or ''
            if not vb.strip(): raise loi.TuChoi('Văn bản rỗng.')
            ten = re.sub(r'[^\w.-]+', '_', (d.get('ten') or 'ban_nhap').strip())[:60] or 'ban_nhap'
            if d.get('khoi') is not None:
                if not xuat_docx.kiem_khoi(d['khoi']): raise loi.TuChoi('Cây khối không hợp lệ.')
                if not xuat_docx.khop_nguon(d['khoi'], vb, ''.join(str(b.get('khan', '')) for b in d['khoi'] if isinstance(b, dict))): raise loi.TuChoi('Cây khối lệch chữ so với văn bản: không dựng tệp để tránh mất chữ.')
                try: anh = xuat_docx.doc_anh(d.get('anh'))
                except (ValueError, TypeError) as e: raise loi.TuChoi(str(e) or 'Ảnh không hợp lệ.')
                b = xuat_docx.tao_khoi(d['khoi'], d.get('loai', ''), anh)
            else: b = xuat_docx.tao(vb, loi.tach_phan_dau(vb), d.get('loai', ''))
            return json.dumps({'ma': 200, 'kieu': 'docx', 'than': base64.b64encode(b).decode('ascii'), 'ten': ten + '.docx'})
        return ra(404, {'loi': 'Không có trang này.'})
    except loi.TuChoi as e: return ra(422, {'tu_choi': str(e)})
    except Exception as e: return ra(500, {'loi': f'{type(e).__name__}: {str(e)[:300]}'})
