"""Trợ lý nội bộ VBHC · máy chủ trong máy (bản khung). Ba trang Hỏi chung, Hỏi luật, Soạn văn bản dùng chung MỘT mô hình.
  python3 tro_ly/may_chu.py --model <thư mục mô hình gốc> --adapter <phần huấn luyện>     chạy thật (Mac)
  python3 tro_ly/may_chu.py --gia                                                        thử giao diện, KHÔNG phải mô hình
Mở http://127.0.0.1:8770. Không ghi nội dung hỏi đáp xuống đĩa. Không dùng cho tài liệu bí mật nhà nước."""
import argparse, json, os, queue, re, sys, threading, time, traceback, uuid
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
HERE = os.path.dirname(os.path.abspath(__file__)); GOC = os.path.dirname(HERE)
for p in (os.path.join(GOC, 'ban_soan_thao'), HERE):
    if p not in sys.path: sys.path.insert(0, p)
os.chdir(GOC); os.environ.update(HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1'); os.environ.setdefault('VBHC_TRA_CUU', 'm11')
import bo_o, do_chac, chinh_ta, chong_lap, chu_tat, chuan_yeu_cau, cong_cu, cong_mang, de_trong, do_phu, doc_de, dung_quyet_dinh, dung_than, giong, loi_dan, luat_cung as L, phan_ket, phieu, sap_de, soat_cuoi, su_viec, than_phieu, viet_lai, tu_van, vu_viec
import loi, xuat_docx, kiem_trung_thuc as KT
loi.SOT_BAN = 'v1.1'; cong_mang.bat_chan()

MO_TA = {'tinh': ('Tính một biểu thức số học. Dùng cho mọi phép tính.', {'bieu_thuc': 'ví dụ: 1250 / 37'}), 'hom_nay': ('Cho biết hôm nay là ngày nào, thứ mấy.', {}),
         'thoi_tiet': ('Đọc bản tin thời tiết máy chủ đã tải sẵn.', {'dia_phuong': 'tên tỉnh, thành phố hoặc xã'}),
         'tim_mang': ('Xin phép cán bộ để tìm trên mạng. Chỉ đưa vài từ khóa, không đưa tên người hay nội dung văn bản.', {'tu_khoa': 'tối đa 10 từ'})}
def mo_ta(ten): m, d = MO_TA[ten]; return {'type': 'function', 'function': {'name': ten, 'description': m, 'parameters': {'type': 'object', 'properties': {k: {'type': 'string', 'description': v} for k, v in d.items()}, 'required': list(d)}}}
GOI = re.compile(r'<tool_call>\s*(\{.*?\})\s*(?:</tool_call>|$)', re.S)


def rut_y(y, muc):
    """Rút bản ghi về dưới muc ký tự: giữ mọi dòng, cắt đuôi các dòng dài nhất trước, ở ranh giới từ."""
    if len(re.sub(r'\s+\n', '\n', y).strip()) <= muc: return y
    D = y.split('\n'); n = max(map(len, D))
    while sum(min(len(d), n) + 1 for d in D) > muc and n > 40: n -= 10
    return '\n'.join(d if len(d) <= n else d[:n].rsplit(' ', 1)[0].rstrip(' ,;:') + '.' for d in D)[:muc]


class MaySoan(loi.May):
    """Đường soạn thảo đã đo của Bàn soạn thảo, dùng lại mô hình đang có trong bộ nhớ."""
    def __init__(self, mh):
        loi.Loi.__init__(self); from mlx_lm.sample_utils import make_logits_processors
        self.doc_de_bat = doc_de.bat_cho(getattr(mh, 'duong_dan', '')); self.mh = mh; self.model, self.tok, self.phat = mh.model, mh.tok, make_logits_processors(repetition_penalty=1.1, repetition_context_size=64) + [mh.chan_chu]


    def _sinh(self, loi_yeu_cau, max_tokens, tien_do=None, tien_to='', nhiet_do=0.0, hat=0, chong_chep=False):
        """Như loi.May._sinh, thêm bộ chặn lặp của trợ lý (QĐ-72): cắt ngay khi mô hình chép lại một dòng, một mục hay một cụm. Giao thức đo giữ bộ chặn cũ."""
        if (san := self._lay_khung()): return san
        from mlx_lm import stream_generate
        kw = {'logits_processors': self.phat + ([phan_ket.ChongChep(self.tok.encode(tien_to, add_special_tokens=False))] if chong_chep else [])}
        if nhiet_do > 0:
            import mlx.core as mx
            from mlx_lm.sample_utils import make_sampler
            mx.random.seed(hat); kw['sampler'] = make_sampler(temp=nhiet_do, top_p=0.9)
        t, lan, chu = tien_to, 0, 0
        for r in stream_generate(self.model, self.tok, self._loi(loi_yeu_cau) + tien_to, max_tokens=max_tokens, **kw):
            t += r.text; chu += 1
            if tien_do and time.time() - lan > 0.3: tien_do(t); lan = time.time()
            if '\n' in r.text or chu % 24 == 0:
                c = loi.chan_lap.khoi_lap(t) if '\n' in r.text else None; m = t[:c] if c is not None else chong_lap.cat(t[:t.rfind('\n') + 1] if '\n' in r.text else t)
                if m is not None and len(m) >= len(tien_to): t = m; break
                k = phan_ket.chay_lan(t, self._viec_giao) if '\n' in r.text else None
                if k is not None and k >= len(tien_to): t = t[:k] + '\n'; break
        return t[len(tien_to):]
    def _lay_khung(self):
        """QĐ-103: bản nháp đã dựng xong từ phiếu thì dùng luôn một lần, không gọi mô hình soạn."""
        san, self.khung_san = getattr(self, 'khung_san', ''), ''; return san
    cach = 'A'   # QĐ-81: 'A' dọn đuôi rồi viết câu kết; 'B' dọn đuôi, cho viết tiếp thân bài có cấm chép, rồi mới tới câu kết
    def viet_tiep_cuoi(self, cb, tho, cham_het=False, tien_do=None):
        """Bài chưa có "Nơi nhận" (thường do chặn lặp cắt): làm cho xong phần thân rồi mới viết Nơi nhận.
        Quyết định (QĐ-80): viết tiếp các điều còn thiếu. Loại khác (QĐ-81): dọn chỗ dở, viết câu kết đúng loại. Mô hình viết không đạt thì về đường cũ."""
        self._xoa_ghi()
        if phan_ket.NOI_NHAN.search(tho): return tho, False
        qd = cb['truong'][0].startswith('Quyết định'); tho = (self._cac_dieu if qd else self._than_va_ket)(cb, tho, tien_do)
        kq, da = super().viet_tiep_cuoi(cb, tho, cham_het, tien_do); return phan_ket.cat_sau_ky(kq), True
    dung_than_bat = True   # QĐ-90: dựng thân bài từ câu đã viết lại, không để mô hình viết lại lần nữa
    doc_de_bat = False   # QĐ-94: mô hình gốc đọc và xếp loại lời giao việc thay cho mẫu câu; bật khi đạt tiêu chuẩn đã ghi trong DECISIONS
    sap_de_bat = False   # QĐ-96: mô hình đọc cả bài rồi sắp vào các mục; bật khi đạt tiêu chuẩn đã ghi trong DECISIONS, không sắp được thì đọc theo QĐ-94
    def _doc_de(self, y, loai, trich_yeu, cq, nhan_sua=''):
        "→ bản ghi để bước sau dùng. Mô hình đọc không được, hoặc chưa bật, thì trả nguyên yêu cầu: bước sau đọc theo cách cũ."
        self.doc = None
        if not (y or '').strip() or not self.doc_de_bat or getattr(self, 'mh', None) is None or getattr(self.mh, 'gia', False): return y
        r = None
        for cach in ([sap_de] if self.sap_de_bat else []) + [doc_de]:
            try: r = cach.doc(self._sinh_goc, y, loai, trich_yeu, cq, nhan_sua=nhan_sua)
            except Exception: r = None
            if r: break
        if not r: return y
        s, self.doc = r; return s
    viet_lai_bat = True   # QĐ-87: viết bút phê thành câu đủ trước khi soạn
    def _sinh_goc(self, tin, toi_da, bo=None):
        "Mô hình gốc, tắt phần huấn luyện, không suy nghĩ thành lời: chỉ để viết lại câu chữ của yêu cầu."
        from mlx_lm import stream_generate
        self.mh.dat(bo) if bo else self.mh.bat_bo_day(False)
        try: return re.sub(r'<think>.*?</think>\s*', '', ''.join(r.text for r in stream_generate(self.model, self.tok, self.tok.apply_chat_template(tin, add_generation_prompt=True, tokenize=False, enable_thinking=False), max_tokens=toi_da, logits_processors=[self.mh.chan_chu])), flags=re.S)
        finally: self.mh.bat_bo_day(True)
    def _viec_giao(self, muc):
        "Mục này nói tới đơn vị người soạn có nhắc trong yêu cầu: là việc được giao, giống nhau cũng giữ."
        y = (getattr(self, 'yc', None) or {}).get('y') or ''; m = do_phu._TEN_CQ.search(muc); w = do_phu._ten_dv(m[0]) if m else set()
        return bool(y and w) and w <= do_phu._tieng(y)
    def _xoa_ghi(self): self.noi_dieu, self.thieu_thi_hanh, self.da_bo, self.noi_than, self.co_ket, self.qua_ngan = [], False, 0, False, False, False
    def _cac_dieu(self, cb, tho, tien_do):
        if phan_ket.DIEU.search(tho):
            sach, bo = phan_ket.don_duoi(tho, lambda x: not self._viec_giao(x))
            if sach: tho, self.da_bo = sach, bo
        t = phan_ket.khung(cb['truong'][0], tho)
        for _ in range(2):   # lần 1: chưa có điều nào; lần 2: chưa có điều thi hành
            if t is None: break
            so, dau = t; them = self._sinh(cb['loi_yeu_cau'], 1200 if so == 1 else 300, tien_do, tien_to=dau)
            if not phan_ket.hop_le(them): break
            tho = dau + ('' if them[:1].isspace() else ' ') + them; self.noi_dieu.append(so); t = phan_ket.khung(cb['truong'][0], tho)
        self.thieu_thi_hanh = phan_ket.khung(cb['truong'][0], tho) is not None; return phan_ket.bo_do_cuoi_dieu(tho)
    def _than_va_ket(self, cb, tho, tien_do):
        loai, cq, _, _, ty = cb['truong']; y, u = (cb.get('y_chi_dao') or '').strip(), cb['loi_yeu_cau']
        sot = lambda t: sum(x['mat'] + len(x['du_kien']) for x in do_phu.thieu(y, do_phu.dien_han(y, t)[0])) if y else 0      # số ý, hạn, số liệu trong yêu cầu mà bài chưa có, sau khi điền lại được bao nhiêu thì điền
        bo_duoc = (lambda x: not self._viec_giao(x)) if y else True; than, bo = phan_ket.don_duoi(tho, bo_duoc); trong = than is None; than = tho.rstrip() if trong else than
        if trong or self.cach == 'B' or sot(than):   # chưa có nội dung, hoặc còn việc được giao chưa đưa vào: viết tiếp thân bài
            moi = than + '\n' + self._sinh(u, 900, tien_do, tien_to=than + '\n', chong_chep=True); het = phan_ket.NOI_NHAN.search(moi)
            sau = moi if het else phan_ket.don_duoi(moi, bo_duoc)[0]
            if sau and len(sau) > len(than) + 40 and (not y or sot(sau) < sot(than) or trong): than, trong, self.noi_than = sau, False, True
            if self.noi_than and het: return than
        self.da_bo, self.qua_ngan = (0 if trong else bo), trong
        if trong: return tho
        k = phan_ket.khung_ket(loai, cq, ty, than)
        if k:
            c = None if k.startswith('Trên đây') else phan_ket.cau_ket(k, self._sinh(u, 110, tien_do, tien_to=than + '\n\n' + k)); c = c or phan_ket.cau_ket_san(k, cq, ty)
            than = re.sub(r'\s*(?:;|,|\./\.)$', '.', than) + '\n\n' + c; self.co_ket = True
        return than
    def hau_xu_ly(self, tho, cb):
        kq = self._hau_xu_ly(tho, cb)
        if (cb.get('y_chi_dao') or '').strip():                                       # QĐ-89: thước giọng ghi chú, dọn phần còn sót
            yg = getattr(self, 'y_goc', '') or cb['y_chi_dao']; moi_, gh = giong.don(kq['ban_nhap'], yg, cb['truong'][4], (getattr(self, 'doc', None) or {}).get('phieu', False))
            if gh: kq['ban_nhap'] = moi_; kq['theo_de'] = list(kq.get('theo_de') or []) + gh
        y = (cb.get('y_chi_dao') or '').strip(); yc_y = (getattr(self, 'yc', None) or {}).get('y') or y; T5 = cb['truong']; pl = su_viec.phu_luc(kq['ban_nhap'], yc_y, T5[0], T5[2], T5[3], T5[1]) if y else ''
        kq['chua_dua_vao'] = do_phu.thieu(yc_y, (kq['ban_nhap'].replace('Nơi nhận:', pl + '\nNơi nhận:', 1) if pl else kq['ban_nhap'])) if y else []; kq['co'] = [c for c in kq['co'] if c['nhom'] != 'bo_sot']   # danh sách từng ý thay cho cờ đếm cũ
        yc = getattr(self, 'yc', None) or {}; kq['theo_dan'] = list(kq.get('theo_de') or [])
        kq['tu_them'] = su_viec.cau_tu_them(kq['ban_nhap'], ' '.join([cb['truong'][1], cb['truong'][4], y, chuan_yeu_cau.mo_viet_tat(yc.get('dan') or '')])) if y else []      # đề chỉ có trích yếu thì cả thân bài là máy viết, đã báo riêng
        da_cho = (yc.get('dan') or '') + ' ' + (yc.get('y') or '') + ' ' + ' '.join(yc.get('noi_nhan') or []); kq['co'] = [c for c in kq['co'] if not (c['ma'] in ('ten_nguoi_tu_them', 'don_vi_tu_them') and c['doi_tuong'] and all(x.strip() in da_cho or (b_ := re.match(r'Bộ (?:' + chuan_yeu_cau._TB + r')', x.strip())) and b_[0] in da_cho for x in re.split(r',\s+|\s+và\s+(?=Bộ|Ủy|Văn|Ngân)', c['doi_tuong'].strip())) or c['ma'] == 'khong_co_trong_dau_vao' and (n_ := re.match(r'[Nn]gày\s+0?(\d+)\s+tháng\s+0?(\d+)\s+năm\s+(\d{4})$', (c['doi_tuong'] or '').strip())) and re.search(rf'(?<!\d)0?{n_[1]}/0?{n_[2]}/{n_[3]}(?!\d)', da_cho))]      # tên ở câu dặn cũng là đề cho
        kq['co'] = [c for c in kq['co'] if not (c['ma'] == 'sai_noi_dung' and c['nhom'] == 'vien_dan' and re.search(re.escape(c['doi_tuong'] or '#') + r'(?:\s+ngày\s+(?:\d{1,2}/\d{1,2}/\d{4}|\d{1,2}\s+tháng\s+\d{1,2}\s+năm\s+\d{4}))?(?:\s+của\s+[^);,]{3,30})?\)', kq['ban_nhap']) and (c['doi_tuong'] or '#') in (getattr(self, 'y_goc', '') or '') + yc_y)]      # số hiệu đề cho, nằm trọn trong ngoặc: chữ đứng sau ngoặc không phải mô tả văn bản ấy
        gg = giong.soi(kq['ban_nhap'], (getattr(self, 'y_goc', '') or '') + '\n' + yc_y) if y else {}
        for x in (gg.get('nhan') or [])[:8]: kq['co'].append({'nhom': 'chua_xong', 'ma': 'con_nhan', 'doi_tuong': x[:60], 'giai_thich': f'“{x[:60]}” là nhãn của người giao việc còn nằm trong bài; viết lại thành câu'})
        for x in (gg.get('tat') or [])[:8]: kq['co'].append({'nhom': 'chua_xong', 'ma': 'con_chu_tat', 'doi_tuong': x, 'giai_thich': f'chữ viết tắt “{x}” còn trong thân bài'})
        for x in (gg.get('noi') or [])[:6]: kq['co'].append({'nhom': 'chua_xong', 'ma': 'con_loi_noi', 'doi_tuong': x, 'giai_thich': f'“{x}” là lời nói thường, sửa thành văn hành chính'})
        hl_ = getattr(self, 'hieu_la', None) or []
        if hl_: kq['co'].append({'nhom': 'chua_xong', 'ma': 'hieu_chu_tat', 'doi_tuong': '', 'giai_thich': 'chữ viết tắt trong yêu cầu máy hiểu là: ' + '; '.join(f'{a_} là {b_}' for a_, b_ in hl_[:10]) + '. Sai thì sửa'})
        for x in yc.get('kiem_lai') or []: kq['co'].append({'nhom': 'chua_xong', 'ma': 'ban_dan_kiem_lai', 'doi_tuong': '', 'giai_thich': 'bạn tự nhắc trong yêu cầu, máy không đưa vào bài: ' + x})
        kq['da_de_trong'] = list(kq.get('da_de_trong') or []) + [{'loai': 'ngay', 'da_bo': x} for x in getattr(self, 'bo_thang', [])]
        for a_, b_ in (do_phu.so_lech(y, kq['ban_nhap']) if y else [])[:6]: kq['co'].append({'nhom': 'chua_xong', 'ma': 'so_lieu_doi_nghia', 'doi_tuong': b_[:120], 'giai_thich': f'con số đúng nhưng đi với việc khác: đề ghi “{a_[:120]}”, bài ghi “{b_[:120]}”'})
        for x in (su_viec.van_ban_khong_so(kq['ban_nhap'], y) if y else [])[:8]: kq['co'].append({'nhom': 'chua_xong', 'ma': 'van_ban_khong_so', 'doi_tuong': x[:100], 'giai_thich': f'“{x[:100]}”: đề không cho số; điền số thật hoặc xóa'})
        for x in (su_viec.ke_noi_dung_dieu(kq['ban_nhap'], y) if y else [])[:6]: kq['co'].append({'nhom': 'chua_xong', 'ma': 'tu_ke_dieu_luat', 'doi_tuong': x[:100], 'giai_thich': f'“{x[:140]}…”: đề không cho nội dung điều này; đối chiếu văn bản gốc hoặc xóa'})
        for x in (getattr(self, 'can_cu_ngoai', None) or [])[:4]: kq['co'].append({'nhom': 'chua_xong', 'ma': 'can_cu_ngoai_de', 'doi_tuong': x[:100], 'giai_thich': f'căn cứ máy tự thêm ngoài danh sách bạn giao: “{x[:120]}”; giữ hay bỏ tùy bạn'})
        cl = su_viec.cum_lap(kq['ban_nhap']) if y else None
        if cl: kq['co'].append({'nhom': 'chua_xong', 'ma': 'loi_dem_lap', 'doi_tuong': cl[0][:80], 'giai_thich': f'cụm “{cl[0]}…” lặp {cl[1]} lần: lời đệm, nên bỏ bớt'})
        if kq.get('cau_chep'): kq['co'].append({'nhom': 'chua_xong', 'ma': 'da_bo_cau_chep', 'doi_tuong': '', 'giai_thich': f"đã bỏ {len(kq['cau_chep'])} câu mô hình viết lại y nguyên"})
        if yc.get('dan') or yc.get('noi_nhan'):                                      # lời dặn nội bộ: người ký, nơi nhận do phần mềm đặt đúng chỗ
            b, k = chuan_yeu_cau.khoi_ky(kq['ban_nhap'], yc.get('ky')); b, nn = chuan_yeu_cau.them_noi_nhan(b, yc.get('noi_nhan') or [], yc.get('nn_du')); kq['ban_nhap'] = b
            kq['ban_nhap'] = su_viec.nn_thu_tu(su_viec.nn_bo_trung(su_viec.nn_gon(su_viec.nn_bo_trung(su_viec.ten_pcn(kq['ban_nhap'], yc.get('dan') or '')), cb['truong'][3])))
            kq['ban_nhap'], nl = su_viec.nn_la(kq['ban_nhap'], ' '.join([y or '', getattr(self, 'y_goc', '') or '', yc.get('dan') or '', yc.get('y') or '', *(yc.get('noi_nhan') or []), str(cb['truong'][4]) if len(cb.get('truong') or []) > 4 else '']), yc.get('noi_nhan') or ()); kq['theo_dan'] += ['Nơi nhận: bỏ vì yêu cầu không nhắc: ' + x for x in nl]
            kq['ban_nhap'] = su_viec.luu_theo_noi_soan(kq['ban_nhap'], getattr(self, 'y_goc', '') or '')
            kq['ban_nhap'], tdq = su_viec.theo_dan_quyet_dinh(kq['ban_nhap'], cb['truong'][0], yc.get('dan') or ''); kq['theo_dan'] += tdq
            kq['theo_dan'] += (['Khối ký: ' + k] if k else []) + ['Nơi nhận: ' + x for x in nn]
        else: kq['ban_nhap'] = chuan_yeu_cau.khoi_ky(kq['ban_nhap'])[0]
        kq['ban_nhap'], ck = su_viec.dat_chuc_ky(kq['ban_nhap'], cb['truong'][1], (yc or {}).get('ky') if y else None); kq.setdefault('theo_dan', []).extend('Khối ký: ' + x for x in ck)
        if y: kq['ban_nhap'] = su_viec.nn_pcn(su_viec.dau_ket(kq['ban_nhap'])); kq['co'] = su_viec.dem_cho_trong(kq['co'], kq['ban_nhap'])
        if yc.get('chua_ro'): kq['co'].append({'nhom': 'chua_xong', 'ma': 'viet_tat_chua_ro', 'doi_tuong': '', 'giai_thich': 'chữ viết tắt trong yêu cầu mà máy không chắc nghĩa, nên viết đủ: ' + ', '.join(x + (f' ({chuan_yeu_cau.HAI_NGHIA[x]})' if x in chuan_yeu_cau.HAI_NGHIA else '') for x in yc['chua_ro'])})
        if pl: kq['ban_nhap'] = su_viec.than_nhac_phu_luc(kq['ban_nhap'], pl).rstrip() + '\n\n' + pl; kq['theo_dan'].append('Phụ lục dựng nguyên văn từ yêu cầu, đặt sau chữ ký; xem lại cách trình bày')
        kq['da_viet_lai'] = [[x['goc'], x['moi']] for x in getattr(self, 'viet', []) if x['goc'] and not x['giu'] and x['goc'] != x['moi']]
        cbao = phan_ket.tu_quyet_ket_qua(cb['truong'][0], cb['truong'][4], cb.get('y_chi_dao'))
        if cbao: kq['co'].insert(0, {'nhom': 'chua_xong', 'ma': 'ket_qua_may_tu_viet', 'doi_tuong': '', 'giai_thich': cbao})
        if getattr(self, 'doc', None) and self.doc.get('hieu'):                        # QĐ-94: so từng ý của lời giao việc với bài đã dựng xong
            try: sc = soat_cuoi.soat(self.doc['hieu'], getattr(self, 'y_goc', '') or y, kq['ban_nhap'], cb['truong'][0], cb['truong'][1])
            except Exception: sc = []
            for a_, b_ in sc[:8]: kq['co'].append({'nhom': 'chua_xong', 'ma': 'soat_' + a_, 'doi_tuong': '', 'giai_thich': 'đọc lại chỗ này: ' + b_})
        return kq
    def _mo_than(self, t):
        "Chữ viết tắt kiểu bút phê (BYT, PTTg) còn sót trong thân bài thì viết đủ; phần Nơi nhận được phép viết tắt."
        v = phan_ket.NOI_NHAN.search(t); i = v.start() if v else len(t); d = t.find('\n\n', 0, i); d = max(d, 0); return t[:d] + chuan_yeu_cau.mo_viet_tat(t[d:i], than_bai=True) + t[i:]
    def _hau_xu_ly(self, tho, cb):
        """Luật cứng QĐ-76: chỗ nào đầu vào không có thì để trống và ghi lại đã bỏ gì; cờ được tính lại trên bản đã để trống."""
        goc = tho; tho, ct = chinh_ta.sua(su_viec.sua_chu_cuc(su_viec.tach_hai_cot(tho.replace('\x0c', ''))), ' '.join(map(str, cb['truong'])) + ' ' + (cb.get('y_chi_dao') or '')); y = (cb.get('y_chi_dao') or '').strip(); tho = self._mo_than(tho) if y else tho; tho, han = do_phu.dien_han(y, tho) if y else (tho, [])
        self.bo_thang = []; yc, sv = getattr(self, 'yc', None) or {}, []; self.da_dung = False; lo, ty, dan = cb['truong'][0], cb['truong'][4], chuan_yeu_cau.mo_viet_tat(yc.get('dan') or '')
        if y and self.dung_than_bat:                                                # QĐ-90: thân bài lấy thẳng từ câu đã viết lại và đã soát; mô hình chỉ góp khung
            d_ = dung_quyet_dinh.dung(su_viec.lenh_quyet_dinh(tho, lo)[0], cb['truong'][1], ty, y, dan, bool(su_viec.phu_luc(re.sub(r'(?m)^[ \t]*PHỤ\s+LỤC', 'Phụ lục', tho) + '\nPhụ lục', yc.get('y') or y, lo, cb['truong'][2], cb['truong'][3], cb['truong'][1]))) if lo.startswith('Quyết định') else dung_than.dung(tho, lo, cb['truong'][1], ty, y, dan, (getattr(self, 'doc', None) or {}).get('hieu'), giu_muc=(getattr(self, 'doc', None) or {}).get('phieu', False))
            if d_: tho, self.da_dung = d_, True; sv.append('Thân bài dựng thẳng từ yêu cầu của bạn đã viết thành câu, máy không tự thêm việc')
        if y:                                                                       # QĐ-84: phần kể sự việc lấy từ đề
            tho, kn = su_viec.khai_niem(tho, y + ' ' + ty); tho, sd = su_viec.dien_so_theo_dieu(tho, y); han = han + sd; tho, bv = su_viec.bo_ve_them(tho, ' '.join(map(str, cb['truong'])) + ' ' + y + ' ' + dan)
            tho, ls = su_viec.dien_luat_sua(tho, y); han = han + ls; tho, qh0 = su_viec.bo_quan_he_ma(tho); tho, _m = su_viec.mo_ta_theo_de(tho, y)
            tho, bu, dl = su_viec.bu_y_thieu(tho, lo, cb['truong'][1], ty, y) if not self.da_dung else (tho, [], False)
            t_mo, mo = su_viec.dat_mo_dau(tho, yc['mo_dau']) if yc.get('mo_dau') else ('', ''); tho, mo = (t_mo, mo) if mo else su_viec.mo_dau_hop(tho, lo, ty, y, yc.get('dan') or ''); tho, dk = su_viec.dan_y_kien(tho, lo, dan, y); tho, ng = su_viec.nguoi_cho_y_kien(tho, lo, y, dan); tho, sh = su_viec.dien_so_hieu(y, tho); han = han + sh
            tho, lq = su_viec.lenh_quyet_dinh(tho, lo); tho, cc = su_viec.them_can_cu(tho, lo, y, dan); tho, hl = su_viec.dung_hieu_luc(tho, y); tho, vp = su_viec.dung_van_phong_minh(tho, lo, cb['truong'][1])
            sv = ['Sửa khái niệm: ' + x for x in kn] + ['Bỏ vế máy tự thêm, đề không có: “' + x[:200] + '”' for x in bv] + ((['Mô hình lạc đề: phần mềm dựng lại thân bài từ yêu cầu, đọc kỹ cả bài'] if dl else ['Mô hình bỏ sót, phần mềm đưa thẳng vào: “' + x[:160] + '”' for x in bu]) if bu else []) + (['Đoạn mở đầu dựng lại từ trích yếu và dòng họp trong yêu cầu'] if mo else []) + (['Người cho ý kiến: ' + ng.split(' có ý')[0].split(' đã có')[0]] if ng else []) + cc + (['Hiệu lực: từ ' + hl] if hl else []) + ([lq] if lq else []) + (['Thêm câu dẫn: ' + dk] if dk else []) + ['Cơ quan ban hành: ' + x for x in vp]
            tho = su_viec.noi_dong_do(tho); tho, nt = su_viec.bo_cau_noi_them(tho, y, ty); sv += ['Bỏ câu máy tự thêm, đề không có: “' + x[:200] + '”' for x in nt]; tho, hl2 = su_viec.them_hieu_luc(tho, lo, y); sv += ['Thêm câu hiệu lực từ ngày ký theo yêu cầu'] if hl2 else []
            tho, tq_ = su_viec.tham_quyen_ban_hanh(tho, lo, cb['truong'][1]); tho, dq = su_viec.don_quyet_dinh(tho, lo, y); dq = tq_ + dq; tho, xd = su_viec.xet_de_nghi_cua(tho, lo, y); tho, dy = su_viec.them_dong_y(tho, y); sv += ['Quyết định: ' + x for x in dq] + ([xd] if xd else []) + (['Thêm ý kiến: ' + dy] if dy else [])
            tho, _k = su_viec.kinh_gui_deu(tho); vao0 = ' '.join(map(str, cb['truong'])) + ' ' + y + ' ' + dan; tho, bc = su_viec.nn_bo_cu(tho, cb['truong'][3], vao0); sv += ['Nơi nhận: bỏ bộ đã sáp nhập (' + x + ')' for x in bc]; tho, la = su_viec.cau_ket_co_quan(tho, vao0); sv += ['Câu kết: bỏ cơ quan đề không nhắc (' + ', '.join(la)[:120] + ')'] if la else []
            tho, ml = su_viec.bo_muc_lap(tho); sv += ['Bỏ mục nhắc lại việc đã nêu: “' + x[:120] + '”' for x in ml]; tho, vp2 = su_viec.van_phong(tho); tho, ds = su_viec.danh_so_muc(tho, y) if not self.da_dung else (tho, 0); sv += [f'Đánh số lại các mục ({ds} mục quên số)'] if ds else []
            tho, kt = su_viec.kem_theo(tho, y); sv += kt; tho, ck = su_viec.them_cau_ket(tho, lo, cb['truong'][1], ty); sv += ['Thêm câu kết: ' + ck] if ck else []; tho, tn = su_viec.ten_van_ban_nay(tho, ty); sv += ['Ghi đủ tên: ' + tn] if tn else []
            tho, tt = su_viec.ten_truong(tho, ty); sv += ['Ghi đủ tên: ' + tt] if tt else []
        tho, chep = su_viec.bo_cau_chep(tho)
        tho, _ = su_viec.bo_chu_ky_tren(tho)
        i = phan_ket.NOI_NHAN.search(tho); i = i.start() if i else len(tho); tho = re.sub(r'\.[ \t]+\.(?=\s)', '.', chuan_yeu_cau.TU_NHAC.sub('', tho[:i])) + tho[i:]      # lời tự nhắc mô hình chép vào thân bài
        if y:                                                                       # QĐ-85
            vao = ' '.join(map(str, cb['truong'])) + ' ' + y + ' ' + dan; tho, mu = do_phu.giu_muc(y, tho); tho, ti = su_viec.noi_nhan_tinh(tho, vao); tho, vc = su_viec.nn_vpcp_trong_ubnd(tho, cb['truong'][1]); tho, nl = su_viec.dung_ngay_luat(tho, y); tho, ns = su_viec.dien_ngay_so_hieu(tho, y); tho, sn = su_viec.dien_so_theo_ngay(tho, y); han = han + nl + ns + sn; tho, nn_ = su_viec.bo_nguyen_nhan(tho, vao + ' ' + yc.get('y', '')); tho, hy = su_viec.hai_yeu_cau(tho); tho, _dc = su_viec.bo_dia_chi_nn(su_viec.don_nn(tho), vao); tho, self.bo_thang = su_viec.han_thang_tu_them(tho, vao)
            sv += ['Bỏ nguyên nhân máy tự đặt ra, đề không có: “' + x[:150] + '”' for x in nn_] + ['Giữ đúng mức đề ghi: ' + x for x in mu] + ['Nơi nhận: bỏ danh sách tỉnh máy tự đoán (' + x[:80] + ')' for x in ti] + ['Nơi nhận: bỏ dòng của Văn phòng Chính phủ (' + x[:60] + ')' for x in vc] + (['Bỏ một câu "yêu cầu:" thừa ở đoạn mở đầu'] if hy else [])
        a = super().hau_xu_ly(tho, cb); a.update(ban_nhap_tho=goc, da_sua_chinh_ta=ct, da_dien_han=han, theo_de=sv, cau_chep=chep); moi, bo, hong = de_trong.goi(a['ban_nhap'], cb['loi_yeu_cau'] + ('\n' + y if y and y not in cb['loi_yeu_cau'] else '') + ('\n' + dan if dan else '') + ('\n' + '\n'.join(str(yc.get(x) or '') for x in ('mo_dau', 'ket')) if yc and yc.get('mo_dau') is not None else '') + '\n' + su_viec.ngay_hop_du_nam(y + '\n' + dan, cb['truong'][3]), cb['truong'][3])      # tên người trong câu dặn cũng là thông tin đã cho
        if hong: a['co'].append({'nhom': 'de_trong', 'ma': 'khong_chay', 'doi_tuong': '', 'giai_thich': 'phần tự để trống chỗ máy đoán không chạy được ở bài này; soát kỹ tên cơ quan, số hiệu, ngày'}); a['da_de_trong'] = []; return a
        if y: moi, sn2 = su_viec.dien_so_theo_ngay(moi, y); moi, sn3 = su_viec.dien_van_ban_theo_ngay(moi, y); moi, sn4 = su_viec.dien_so_theo_cau_de(moi, y); sn2 += sn3 + sn4; moi, ccd = su_viec.can_cu_theo_de(moi, lo, y, cb['truong'][1]); sv += ccd; moi, tt_ = su_viec.trich_yeu_that(moi, self.I, KT.chuan); sv += ['Căn cứ: ghi đúng trích yếu của ' + x for x in tt_]; moi, bl = su_viec.nn_cac_bo(moi, lo, y, vao + ' ' + '; '.join(yc.get('noi_nhan') or [])); sv += ['Nơi nhận: bỏ bộ đề không nhắc (' + ', '.join(bl) + ')'] if bl else []; moi, qh = su_viec.bo_quan_he_ma(moi); qh = qh0 + qh; moi, nt2 = su_viec.bo_cau_noi_them(moi, y, ty); sv += ['Bỏ câu máy tự thêm, đề không có: “' + x[:200] + '”' for x in nt2]; moi, lt, self.can_cu_ngoai = su_viec.bo_luat_ngoai_de(moi, y, cb['truong'][1]); moi = su_viec.ten_pttg(moi, vao); sv += ['Bỏ văn bản không số máy tự dẫn: ' + x for x in qh + lt]; moi, td = su_viec.bo_thua_dat(moi, vao); han += sn2; bo = list(bo) + [{'loai': 'so_lieu', 'da_bo': x} for x in td]
        if y and han:
            moi, han, tl = su_viec.soat_dien(moi, y, han); sv += ['Trả lại chỗ trống, số không hợp với câu: ' + x + ' (“' + c + '”)' for x, c in tl]
        moi, vb = su_viec.bo_van_ban_tu_dan(moi, y) if y else (moi, []); sv += ['Bỏ văn bản không số máy tự dẫn: ' + x[:150] for x in vb]      # QĐ-86: sau khi số máy tự đoán đã thành chỗ trống
        moi, dc = su_viec.don_can_cu(moi, lo, y) if y else (moi, []); sv += dc; moi, tv = su_viec.them_van_ban_can_cu(moi, lo, y) if y else (moi, []); moi, xv = su_viec.xet_van_ban_de_nghi(moi, lo, y) if y else (moi, []); tv += xv; sv += ['Thêm vào căn cứ văn bản đề có nhắc: ' + x for x in tv]; moi, tnn = su_viec.nn_ten_nguoi(moi, ' '.join(map(str, cb['truong'])) + ' ' + y + ' ' + dan, cb['truong'][1]) if y else (moi, []); sv += ['Nơi nhận: bỏ tên người máy tự đặt (' + x + ')' for x in tnn]; moi, tl = su_viec.nn_tinh_la(moi, ' '.join(map(str, cb['truong'])) + ' ' + y + ' ' + dan) if y else (moi, []); moi, cl = su_viec.dat_ten_co_quan(moi, cb['truong'][1]); sv += [x[:1].upper() + x[1:] for x in tl + cl]
        if y and yc.get('vai') and self.bam_goc_bat:                                # QĐ-102: người soạn đã duyệt phiếu thì thân bài đúng từng dòng của phiếu, không để các luật đoán ở trên thêm bớt
            m2, dat_ = than_phieu.dat(moi, than_phieu.than(yc['vai'], (getattr(self, 'dong_phieu', '') or y).split('\n'), lo, cb['truong'][1], ty, yc.get('mo_dau') or '', than_phieu.gui_cap_tren(self.doc_gui, cb['truong'][1])), lo, ty, yc.get('ket') or than_phieu.cau_ket(lo, cb['truong'][1], self.doc_gui))
            if dat_: moi = m2; sv = [x for x in sv if not x.startswith(('Mô hình bỏ sót', 'Bỏ câu', 'Bỏ mục', 'Bỏ nguyên nhân', 'Bỏ một câu', 'Bỏ vế', 'Đánh số', 'Thêm ý kiến', 'Thêm câu dẫn', 'Bỏ văn bản'))]; bo = [x for x in bo if str(x.get('da_bo') or '') not in m2]
        b = super().hau_xu_ly(moi, cb) if moi != a['ban_nhap'] else a; b.update(ban_nhap_tho=goc, da_sua_chinh_ta=ct, da_dien_han=han, theo_de=sv, cau_chep=chep, da_dien_can_cu=a['da_dien_can_cu'], da_de_trong=bo); return b
    def chuan_bi_soan(self, loai, co_quan, so_ky_hieu, ngay, trich_yeu, ngoai_pham_vi=False, y_chi_dao='', vi_du=''):
        """Yêu cầu dài hơn mức mô hình soạn thảo nhận (3.000 ký tự): mô hình đọc bản rút gọn, phần mềm vẫn dựng thân bài từ bản đủ."""
        du = (y_chi_dao or '').strip(); ngan = rut_y(du, loi.Y_CHI_DAO_TOI_DA - 60)
        cb = super().chuan_bi_soan(loai, co_quan, so_ky_hieu, ngay, trich_yeu, ngoai_pham_vi, ngan, vi_du)
        if ngan != du: cb['y_chi_dao'] = re.sub(r'\n{3,}', '\n\n', du)
        return cb
    nhan_phieu = True
    bam_goc_bat = True    # QĐ-102 đạt mốc ngày 30/12/2026 nên bật: soạn từ phiếu đã duyệt thì dựng cả bài từ phiếu, giữ nguyên câu đã đúng, câu viết lại đổi ý thì bỏ
    def doc_truoc(self, loai, co_quan, trich_yeu, y):
        "QĐ-98: chỉ đọc đề, chưa soạn → (bản ghi, phiếu cho người soạn xem)."
        chu_tat.NGHIA.clear(); chu_tat.CHON.clear(); chu_tat.CHAT[0] = False; self.chac = {}; that = self.doc_de_bat and getattr(self, 'mh', None) is not None and not getattr(self.mh, 'gia', False)
        if that and self.hoi_tat_bat and (tat := chu_tat.con_tat(y or '')):          # QĐ-112: nghĩa chữ tắt trong chính đề này; hỏng thì viết đủ theo bảng như cũ
            try: chu_tat.NGHIA.update(chu_tat.doc_nghia(self._sinh_goc(chu_tat.hoi(y, loai, co_quan, trich_yeu, tat), 16 * len(tat) + 30), tat))
            except Exception as e: print('chu_tat:', repr(e)[:200], flush=True)
            if self.chon_tat_bat:
                try: N, O = chu_tat.chot(*self._chon_tat(y, loai, co_quan, trich_yeu, dict(chu_tat.NGHIA), tat), chu_tat.NGUONG_CHON); chu_tat.NGHIA.update({**{w: '' for w in tat}, **N}); chu_tat.CHON.update(O); chu_tat.CHAT[0] = True
                except Exception as e: chu_tat.NGHIA.clear(); print('chon_tat:', repr(e)[:200], flush=True)
        yc = chuan_yeu_cau.chuan(self._doc_de(y, loai, trich_yeu, co_quan), loai); d = self.doc or {}
        p = phieu.tu(yc, loai, d.get('hieu') or [], d.get('ghi') or [])
        try: p = bo_o.bo(p, y, loai, co_quan, trich_yeu, d.get('tho') or [])          # QĐ-110: điền nốt các ô bị sót; hỏng thì dùng phiếu như cũ
        except Exception as e: print('bo_o:', repr(e)[:200], flush=True)
        if that and self.do_chac_bat and len(d.get('tho') or []) >= 2:
            try: self.chac = self._do_chac(y, loai, co_quan, trich_yeu, p, d['tho'])
            except Exception as e: print('do_chac:', repr(e)[:200], flush=True)
        return yc, p
    do_chac_bat = True       # QĐ-112 đạt ba mốc trên bộ P ngày 01/01/2027 (89%, 51%, nhầm 0,92 câu mỗi phiếu) nên bật
    hoi_tat_bat = True       # QĐ-113 đạt bốn mốc trên bộ Q ngày 01/01/2027 (viết đủ 273 chữ, sai 5 và 6 theo hai người chấm; cách cũ 67 chữ, sai 12) nên bật
    chon_tat_bat = True        # QĐ-113: chỉ có tác dụng khi hoi_tat_bat bật
    def _chon_tat(self, y, loai, co_quan, trich_yeu, nghia, tat):
        "→ (các câu hỏi chọn nghĩa, xác suất từng nghĩa)"
        Q = chu_tat.lua_chon(y, trich_yeu or '', nghia, tat); self.mh.bat_bo_day(False)
        try: return Q, do_chac.Cham(self.model, self.tok).chon({'y': y, 'loai': loai, 'co_quan': co_quan, 'trich_yeu': trich_yeu or ''}, Q) if Q else []
        finally: self.mh.bat_bo_day(True)
    def _do_chac(self, y, loai, co_quan, trich_yeu, p, tho):
        """→ {(ô, câu): mức nghi câu ấy là lời nói riêng với người soạn, trừ ngưỡng}"""
        L = [(o, c) for o in phieu.O_DONG for x in p[o] for c in phieu._cau(x['t'])]; v = {'y': y, 'loai': loai, 'co_quan': co_quan, 'trich_yeu': trich_yeu or ''}; self.mh.bat_bo_day(False)
        try:
            H = do_chac.Cham(self.model, self.tok); P = doc_de.cat(y); diem = H.cau(v, [c for _, c in L]); nh, ca = H.nhan(P, loai, trich_yeu, tho); b11 = None
            if 'doc' in getattr(self.mh, 'bo', {}): a = self._sinh_goc(doc_de.hoi_nhan(P, loai, trich_yeu), 6 * len(P) + 30, 'doc'); b = self._sinh_goc(doc_de.hoi_can(P, loai, trich_yeu), 7 * len(P) + 30, 'doc'); b11 = (doc_de.doc_nhan(a, len(P)), doc_de.doc_can(b, len(P)))      # phần học đọc đề: chỉ cho thêm ý kiến để tô, không quyết giữ hay bỏ
        finally: self.mh.bat_bo_day(True)
        self.b11 = b11
        self.diem_tho = {'cau': [c for _, c in L], 'o': [o for o, _ in L], 'diem': diem, 'nhan': nh, 'can': ca}; ng = do_chac.trong_so()['b11' if b11 else 'goc']['nguong']; return {k: round(x - ng, 4) for k, x in zip(L, do_chac.tinh(y, [c for _, c in L], diem, nh, ca, b11))}      # lớn hơn 0 là nghi
    def soan_nhap(self, *a, **k):
        chu_tat.NGHIA.clear(); chu_tat.CHON.clear(); chu_tat.CHAT[0] = False         # nghĩa chữ tắt chỉ đúng cho đề vừa đọc; phiếu đã viết đủ rồi
        if (ty_ := str((k.get('phieu') or {}).get('ty') or '').strip()):              # QĐ-102: trích yếu người soạn đã sửa trên phiếu
            if len(a) > 4: a = (*a[:4], ty_, *a[5:])
            else: k['trich_yeu'] = ty_
        goc_y = self.y_goc = k.get('y_chi_dao') or ''; lo_ = a[0] if a else k.get('loai', ''); ph, yc_ = k.pop('phieu', None), k.pop('yc', None); y_doc = goc_y if ph else self._doc_de(goc_y, lo_, str(a[4] if len(a) > 4 else k.get('trich_yeu', '')), str(a[1] if len(a) > 1 else k.get('co_quan', '')), k.get('nhan_sua', '') or ''); k.pop('nhan_sua', None); self.yc = phieu.ap(yc_, ph, lo_, str(a[4] if len(a) > 4 else k.get('trich_yeu', ''))) if ph else chuan_yeu_cau.chuan(y_doc, lo_) if goc_y.strip() else None
        if ph: self.doc = {'hieu': phieu.hieu(ph), 'ghi': [], 'phieu': True}      # người soạn đã xem phiếu: theo đúng phiếu, không đọc lại đề
        if self.yc: k['y_chi_dao'] = self.yc['y'] or goc_y
        self.viet, self.can_cu_ngoai, self.hieu_la = [], [], []
        if self.yc and self.yc['y'] and self.viet_lai_bat and getattr(self, 'mh', None) is not None and not getattr(self.mh, 'gia', False):
            ve_ = str(a[4] if len(a) > 4 else k.get('trich_yeu', '')); hl0 = []
            try: self.yc['y'], hl0 = viet_lai.giai_tat(self._sinh_goc, self.yc['y'], self.yc.get('ngo'), ve=ve_); self.yc['ngo'] = {w: L for w, L in (self.yc.get('ngo') or {}).items() if w not in dict(hl0)}; self.yc['chua_ro'] = [w for w in self.yc.get('chua_ro') or [] if w not in dict(hl0)]
            except Exception: hl0 = []
            try: k['y_chi_dao'], self.viet = viet_lai.viet_lai(self._sinh_goc, self.yc['y'], a[0] if a else k.get('loai', ''), toi_da=20000, nen=(self.yc.get('dan') or '') + ' ' + str(a[4] if len(a) > 4 else k.get('trich_yeu', '')), ve=str(a[4] if len(a) > 4 else k.get('trich_yeu', '')), ngo=self.yc.get('ngo'), giu=phieu.giu_nguyen(self.yc) if ph else (), bam=bool(ph) and self.bam_goc_bat)
            except Exception as e: self.viet = [{'goc': '', 'moi': '', 'giu': 'không viết lại được: ' + str(e)[:80]}]; k['y_chi_dao'] = self.yc['y']
            k['y_chi_dao'], self.hieu_la, _ = chu_tat.mo(k['y_chi_dao'], (self.yc.get('dan') or '') + ' ' + str(a[4] if len(a) > 4 else k.get('trich_yeu', '')), loai_tru=list(chuan_yeu_cau.HAI_NGHIA), ep=True); self.hieu_la = hl0 + self.hieu_la      # chữ viết tắt còn sót: viết đủ theo nghĩa hợp nhất, có báo
        elif self.yc and getattr(self, 'viet_san', None): k['y_chi_dao'], self.viet = viet_lai.ap(self.yc['y'], self.viet_san, bam=bool(ph) and self.bam_goc_bat), self.viet_san      # tính lại từ nhật ký, không cần mô hình
        self.dong_phieu = k.get('y_chi_dao') if ph else ''; self.doc_gui = str((ph or {}).get('gui') or ''); T5_ = [str(a[i] if len(a) > i else k.get(n, '')) for i, n in enumerate(('loai', 'co_quan', 'so_ky_hieu', 'ngay', 'trich_yeu'))]; self.khung_san = than_phieu.nhap_khung(*T5_, phieu.sach(ph), self.yc, self.dong_phieu.split('\n')) if ph and self.bam_goc_bat else ''; self._xoa_ghi(); kq = super().soan_nhap(*a, **k); them_co = lambda ma, dt, chu: kq['co'].append({'nhom': 'chua_xong', 'ma': ma, 'doi_tuong': dt, 'giai_thich': chu})
        for a_, b_ in phan_ket.muc_giong_nhau(kq['ban_nhap'])[:3]: them_co('muc_giong_nhau', '', f'hai mục gần như giống nhau, xem gộp hoặc bỏ một: “{a_}…” và “{b_}…”')
        self.qua_ngan = self.qua_ngan or su_viec.ket_luan_rong(kq['ban_nhap'], a[0] if a else k.get('loai', ''), a[4] if len(a) > 4 else k.get('trich_yeu', ''))
        if self.qua_ngan: them_co('bai_chua_co_noi_dung', '', 'máy không viết được nội dung chính; ghi các ý cần nêu vào ô Yêu cầu thêm rồi soạn lại')
        if self.da_bo: them_co('da_don_duoi', '', f'mô hình bắt đầu chép lại mục cũ nên máy dừng và bỏ {self.da_bo} đoạn cuối viết dở hoặc trùng; xem còn thiếu việc nào cần nêu không')
        if self.noi_than: them_co('da_viet_tiep_than', '', 'các mục cuối do máy viết tiếp sau khi bị dừng giữa chừng; đọc kỹ các mục này')
        if self.thieu_thi_hanh: kq['co'].append({'nhom': 'chua_xong', 'ma': 'thieu_dieu_thi_hanh', 'doi_tuong': '', 'giai_thich': 'quyết định chưa có điều giao trách nhiệm thi hành hoặc hiệu lực; người soạn viết thêm'})
        if self.noi_dieu: kq['co'].append({'nhom': 'chua_xong', 'ma': 'da_viet_tiep_dieu', 'doi_tuong': 'Điều ' + ', '.join(map(str, self.noi_dieu)), 'giai_thich': f'bản nháp bị dừng giữa chừng (máy chặn đoạn lặp); máy viết tiếp từ Điều {self.noi_dieu[0]}: đọc kỹ các điều từ đó trở đi và phần căn cứ ngay phía trên'})
        if ph: kq['ban_nhap'] = phieu.dat_chu(kq['ban_nhap'], self.yc)
        if ph and self.bam_goc_bat:                                                 # QĐ-102
            T_ = [str(a[i] if len(a) > i else k.get(n, '')) for i, n in enumerate(('loai', 'co_quan', 'so_ky_hieu', 'ngay', 'trich_yeu'))]; kq['ban_nhap'], x_ = than_phieu.khung(kq['ban_nhap'], *T_, phieu.sach(ph)); kq['theo_dan'] = list(kq.get('theo_dan') or []) + x_
        vao = ' '.join(str(x) for x in (*a, *k.values()) if isinstance(x, str)) + ' ' + goc_y
        kq['ban_nhap'] = re.sub(r'\[Họ và tên\]\s+((?:[' + loi.HOA_VIET + '][' + loi.THUONG_VIET + r']+\s?){2,4})', lambda m: m.group(1) if m.group(1).strip() in vao else m.group(0), kq['ban_nhap']); return kq


class Ban:
    def __init__(self, mh, soan, kho, che_do):
        self.mh, self.soan, self.kho, self.che_do = mh, soan, kho, che_do; self.viec, self.thoai, self.hang, self.khoa = {}, {}, queue.Queue(), threading.Lock()
    def them(self, d):
        v = {'id': uuid.uuid4().hex[:12], 'd': d, 'tt': 'cho', 't': time.time(), 'tam': '', 'buoc': []}; self.viec[v['id']] = v; self.hang.put(v['id']); return v['id']
    def vong(self):
        """Chạy ở luồng đã nạp mô hình (MLX gắn GPU với luồng)."""
        while True:
            try: v = self.viec[self.hang.get(timeout=0.5)]
            except queue.Empty: continue
            self.mot(v)
    def mot(self, v):
        v['tt'] = 'dang'
        try: getattr(self, '_' + v['d']['che_do'])(v)
        except loi.TuChoi as e: v.update(tt='tu_choi', loi=str(e))
        except InterruptedError: v['tt'] = 'huy'
        except Exception as e: v.update(tt='loi', loi=f'{type(e).__name__}: {str(e)[:200]}'); traceback.print_exc()
    def _tien(self, v):
        def f(s):
            v['tam'] = GOI.sub('', s.split('<tool_call>')[0]).strip()
            if v.get('huy'): raise InterruptedError
        return f
    def _nho(self, v):
        c = v['d']['che_do']; return [{'role': 'system', 'content': L.CHE_DO[c]['he_thong'] + (cong_cu.hien_hanh() if c == 'chung' else '')}] + [m for h, t in self.thoai.get((v['d'].get('thoai'), c), [])[-L.SO_LUOT_NHO:] for m in ({'role': 'user', 'content': h}, {'role': 'assistant', 'content': t})]
    def _xong(self, v, chu, **k):
        self.thoai.setdefault((v['d'].get('thoai'), v['d']['che_do']), []).append((v['d']['chu'], chu)); v.update(tt='xong', kq={'chu': chu, 'giay': round(time.time() - v['t'], 1), **k})
    def _chung(self, v):
        c = L.CHE_DO['chung']; tin = v.pop('tin', None) or self._nho(v) + [{'role': 'user', 'content': v['d']['chu']}]
        while True:
            s = self.mh.sinh(tin, c['bo_day'], [mo_ta(x) for x in c['cong_cu']], nhiet_do=0.5, tien_do=self._tien(v)); g = GOI.search(s)
            if not g or len(v['buoc']) >= L.SO_LUOT_CONG_CU: break
            try: j = json.loads(g[1]); ten, a = j['name'], j.get('arguments') or {}
            except Exception: ten, a = '', {}
            tin.append({'role': 'assistant', 'content': s})
            if ten == 'tim_mang' and L.duoc('chung', ten):   # dừng ở đây, chờ cán bộ bấm
                v.update(tt='xin_phep', tin=tin, tu_khoa=re.sub(r'\s+', ' ', str(a.get('tu_khoa', '')))[:120], tam=''); return
            kq = self._cong_cu('chung', ten, a); v['buoc'].append({'cong_cu': ten, 'vao': a, 'ra': kq}); tin.append({'role': 'tool', 'content': json.dumps(kq, ensure_ascii=False)})
        s = GOI.sub('', s).strip() or 'Tôi chưa trả lời được câu này.'
        self._xong(v, s, phep_tinh=cong_cu.kiem_phep_tinh(s), buoc=v['buoc'])
    def _cong_cu(self, che_do, ten, a):
        if not L.duoc(che_do, ten): return {'loi': 'Công cụ này không được dùng ở trang này.'}
        try: return {'tinh': lambda: cong_cu.tinh(str(a.get('bieu_thuc', ''))), 'hom_nay': cong_cu.hom_nay, 'thoi_tiet': lambda: cong_cu.thoi_tiet(str(a.get('dia_phuong', '')))}[ten]()
        except Exception as e: return {'loi': str(e)[:200]}
    def phep(self, i, dong_y, tu):
        v = self.viec.get(i)
        if not v or v['tt'] != 'xin_phep': raise loi.TuChoi('Yêu cầu này không còn chờ phép.')
        if dong_y:
            ly = cong_mang.kiem_tu_khoa(tu, v['d']['chu'] if len(v['d']['chu']) > 200 else '')
            if ly: raise loi.TuChoi(' '.join(ly))
            kq = cong_mang.gui(tu)
        else: kq = {'da_gui': False, 'loi': 'Cán bộ không cho gửi. Trả lời từ những gì đã biết và nói rõ có thể đã cũ.'}
        v['buoc'].append({'cong_cu': 'tim_mang', 'vao': {'tu_khoa': tu if dong_y else ''}, 'ra': kq}); v['tin'].append({'role': 'tool', 'content': json.dumps(kq, ensure_ascii=False)}); v['tt'] = 'cho'; self.hang.put(i)
    def _luat(self, v):
        if tu_van.la_vu_viec(v['d']['chu']): return self._vu_viec(v)
        c = L.CHE_DO['luat']; ds = self.kho.tim(v['d']['chu']); v['nguon'] = [{'ten': r['van_ban'], 'vi_tri': r['vi_tri'], 'so': r.get('so', ''), 'chu': r['noi_dung']} for r in ds]
        u = cong_cu.dang_tu_lieu(ds) + '\n\nCâu hỏi: ' + v['d']['chu'] if ds else v['d']['chu']
        s = self.mh.sinh(self._nho(v) + [{'role': 'user', 'content': u}], c['bo_day'], tien_do=self._tien(v))
        s, sua = cong_cu.giu_ba_phan(s, ds, self.kho); self._xong(v, s, nguon=v['nguon'], canh_bao=cong_cu.kiem_trich_dan(s, ds), co_nguon=bool(ds), bo_sung=sua)
    def _vu_viec(self, v):
        """Vụ thừa kế, đất đai kể đủ dữ kiện: đi dây chuyền QĐ-77, dùng mô hình gốc (phần huấn luyện tắt vì chỉ học soạn văn bản và chủ quyền)."""
        self.kho_ds = getattr(self, 'kho_ds', None) or vu_viec.KhoDanSu(); buoc = ['Đang đọc hồ sơ']; tien = self._tien(v); tien(buoc[0] + '…')
        def bao(b, x): buoc[0] = {'su_kien': 'Đã đọc xong hồ sơ, phần mềm đã tính phần chia. Đang viết', 'ban_dau': 'Đang soát lại căn cứ và con số'}[b]; tien(buoc[0] + '…')
        def sinh(tin, n): dau = buoc[0]; return self.mh.sinh(tin, False, toi_da=n, tien_do=lambda s: tien((dau + f'… ({len(s)} chữ cái)') if s.lstrip().startswith(('{', '```')) else s))
        r = tu_van.chay(sinh, v['d']['chu'], self.kho_ds, bao); ng = []
        for m, d in dict.fromkeys(c for x in r['van_de'] for c in x['can_cu']):
            q = self.kho_ds.R.get(f'{m}#Điều {d}') or self.kho_ds.R.get(f'{m}#{d}') or self.kho_ds.R.get(m)
            if q: ng.append({'ten': (f'Điều {d}. ' if d and d[0].isdigit() else '') + q['ten_dieu'], 'vi_tri': 'Tóm tắt, không phải nguyên văn' if q.get('tom_tat') else '', 'so': self.kho_ds.ten(m), 'chu': q['noi_dung']})
        v['nguon'] = ng; self._xong(v, r['tra_loi'], nguon=ng, co_nguon=True, vu_viec=True, bo_sung=[], canh_bao=[{'loai': e['loai'], 'chu': e['vi_sao']} for e in r['loi_con_lai'] if e['nang'] == 'nặng'],
            su_kien=[f"{x['ten']}: {x['ket_luan']}" for x in r['van_de']], nguoi=[f"{d['ten']}" + (f", sinh {vu_viec.viet_ngay(d['sinh'])}" if d.get('sinh') else '') + (f", mất {vu_viec.viet_ngay(d['mat'])}" if d.get('mat') else '') for d in r['su_kien']['nguoi']])
    def _doc_truoc(self, v):
        """QĐ-98: đọc đề rồi dừng, chờ người soạn xem và sửa phiếu. Không đọc được thì soạn luôn như cũ."""
        d = v['d']; y, lo, ty = d.get('y_chi_dao', ''), d.get('loai', ''), d.get('trich_yeu', ''); v['tam'] = 'Đang đọc đề…'
        if hasattr(self.soan, 'doc_truoc'): yc, p = self.soan.doc_truoc(lo, d.get('co_quan', ''), ty, y)
        else: yc = chuan_yeu_cau.chuan(y, lo); p = phieu.tu(yc, lo)
        if v.get('huy'): raise InterruptedError
        v.update(tt='xem_hieu', yc=yc, phieu={**p, 'ty': ty}, soat=phieu.soat(y, p, lo, ty, (getattr(self.soan, 'doc', None) or {}).get('mau') or (), getattr(self.soan, 'chac', None) or {}), tam=''); v['soat'].update(chu_tat.da_hieu(p))
    def soan_theo(self, i, p):
        """Người soạn bấm Soạn trên phiếu. Việc đang chờ thì làm tiếp; việc đã xong thì mở việc mới với cùng bản ghi."""
        v = self.viec.get(i)
        if not v or v['tt'] not in ('xem_hieu', 'xong') or 'yc' not in v: raise loi.TuChoi('Phiếu này không còn dùng được, gửi lại yêu cầu.')
        try: p = phieu.sach(p)
        except (ValueError, TypeError, AttributeError): raise loi.TuChoi('Phiếu không hợp lệ.')
        if not (p['viec'] or p['boi_canh']): raise loi.TuChoi('Phiếu chưa có nội dung nào để soạn.')
        if v['tt'] == 'xem_hieu': v.update(phieu_soan=p, tt='cho', t=time.time()); self.hang.put(i); return i
        n = {'id': uuid.uuid4().hex[:12], 'd': v['d'], 'tt': 'cho', 't': time.time(), 'tam': '', 'buoc': [], 'yc': v['yc'], 'phieu': v['phieu'], 'phieu_soan': p}; self.viec[n['id']] = n; self.hang.put(n['id']); return n['id']
    def _van_ban(self, v):
        d = v['d']; self.mh.bat_bo_day(True)
        if d.get('xem_truoc') and d.get('y_chi_dao', '').strip() and not d.get('nhan_sua') and 'phieu_soan' not in v: return self._doc_truoc(v)
        them = {'phieu': v['phieu_soan'], 'yc': v['yc']} if 'phieu_soan' in v and getattr(self.soan, 'nhan_phieu', False) else {}
        kq = self.soan.soan_nhap(d.get('loai', ''), d.get('co_quan', ''), d.get('so_ky_hieu', ''), d.get('ngay', ''), (v.get('phieu_soan') or {}).get('ty') or d.get('trich_yeu', ''), tien_do=self._tien(v), y_chi_dao=d.get('y_chi_dao', ''), **({'nhan_sua': d['nhan_sua']} if d.get('nhan_sua') else {}), **them)
        v.update(tt='xong', kq={'ban_nhap': kq['ban_nhap'], 'co': kq['co'], 'the_thuc': kq['the_thuc'], 'canh_bao': kq['canh_bao'], 'giay': kq['giay'], 'loai': d['loai'], 'da_de_trong': kq.get('da_de_trong', []), 'da_sua_chinh_ta': kq.get('da_sua_chinh_ta', []), 'da_dien_han': kq.get('da_dien_han', []), 'chua_dua_vao': kq.get('chua_dua_vao', []), 'theo_dan': kq.get('theo_dan', []), 'tu_them': kq.get('tu_them', []), 'da_viet_lai': kq.get('da_viet_lai', []), 'doc': (getattr(self.soan, 'doc', None) or {}).get('hieu', []), 'doc_ghi': (getattr(self.soan, 'doc', None) or {}).get('ghi', []), 'phieu': v.get('phieu_soan')})
    def xem(self, i):
        v = self.viec.get(i)
        return v and {k: v[k] for k in ('id', 'tt', 'tam', 'buoc', 'tu_khoa', 'nguon', 'kq', 'loi', 'phieu', 'soat') if k in v} | {'truoc': sum(x['tt'] in ('cho', 'dang') and x['t'] < v['t'] for x in self.viec.values()), 'da_cho': round(time.time() - v['t'], 1)}


def giay_css():
    """Kiểu tờ A4 lấy thẳng từ Bàn soạn thảo để hai nơi không lệch nhau."""
    t = open(os.path.join(GOC, 'ban_soan_thao', 'trang.html'), encoding='utf-8').read(); a = t.index('\n.trang{'); b = t.index('\n', t.index('\n.trang.chay .p{') + 1)
    return t[a:b].encode('utf-8')


def xu_ly(ban, cong, may_khac):
    DUOC = {f'127.0.0.1:{cong}', f'localhost:{cong}', *may_khac}
    class X(BaseHTTPRequestHandler):
        def log_message(self, *a): pass
        def _g(self, ma, b, kieu='application/json; charset=utf-8', ten=''):
            b = b if isinstance(b, bytes) else json.dumps(b, ensure_ascii=False).encode('utf-8'); self.send_response(ma)
            for k, x in {'Content-Type': kieu, 'Content-Length': str(len(b)), 'Cache-Control': 'no-store', 'X-Content-Type-Options': 'nosniff', 'Content-Security-Policy': "default-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'self'", **({'Content-Disposition': f'attachment; filename="{ten}"'} if ten else {})}.items(): self.send_header(k, x)
            self.end_headers(); self.wfile.write(b)
        def _nha(self):
            if self.headers.get('Host') in DUOC: return True
            self._g(403, {'loi': 'Máy này chưa được phép.'})
        def do_GET(self):
            if not self._nha(): return
            p = self.path.split('?')[0]; T = {'/': (os.path.join(HERE, 'trang.html'), 'text/html'), '/vb.js': (os.path.join(GOC, 'ban_soan_thao', 'vb.js'), 'text/javascript')}
            if p in T: return self._g(200, open(T[p][0], 'rb').read(), T[p][1] + '; charset=utf-8')
            if p == '/giay.css': return self._g(200, giay_css(), 'text/css; charset=utf-8')
            if p == '/api/trang_thai': return self._g(200, {'che_do': ban.che_do, 'loai_soan': list(loi.LOAI_SOAN), 'so_nguon': len(ban.kho.R), 'bi_chan': len(cong_mang.BI_CHAN), 'cong_mang': cong_mang.TIM is not None})
            if p.startswith('/api/viec/'): r = ban.xem(p[10:]); return self._g(200 if r else 404, r or {'loi': 'Không có việc này.'})
            self._g(404, {'loi': 'Không có trang này.'})
        def do_POST(self):
            if not self._nha(): return
            n = int(self.headers.get('Content-Length') or 0)
            if not (self.headers.get('Content-Type') or '').startswith('application/json') or n > 5_000_000: return self._g(415, {'loi': 'Yêu cầu không hợp lệ.'})
            try: d = json.loads(self.rfile.read(n) or b'{}'); assert isinstance(d, dict)
            except Exception: return self._g(400, {'loi': 'Yêu cầu không hợp lệ.'})
            try:
                if self.path == '/api/hoi':
                    c = d.get('che_do')
                    if c not in L.CHE_DO: raise loi.TuChoi('Không có trang này.')
                    if c == 'van_ban': loi.kiem_dau_vao(d.get('loai', ''), d.get('co_quan', ''), d.get('so_ky_hieu', ''), d.get('ngay', ''), d.get('trich_yeu', ''))
                    elif not str(d.get('chu') or '').strip(): raise loi.TuChoi('Chưa có câu hỏi.')
                    elif len(d['chu']) > 20000: raise loi.TuChoi('Dài quá 20.000 ký tự.')
                    return self._g(200, {'id': ban.them({k: str(d[k]) for k in ('che_do', 'thoai', 'chu', 'loai', 'co_quan', 'so_ky_hieu', 'ngay', 'trich_yeu', 'y_chi_dao', 'nhan_sua', 'xem_truoc') if d.get(k)})})
                if self.path == '/api/phep': ban.phep(str(d.get('id', '')), d.get('dong_y') is True, str(d.get('tu_khoa', ''))); return self._g(200, {'ok': True})
                if self.path == '/api/soan': return self._g(200, {'id': ban.soan_theo(str(d.get('id', '')), d.get('phieu'))})
                if self.path == '/api/huy':
                    v = ban.viec.get(str(d.get('id', '')))
                    if v: v['huy'] = True
                    return self._g(200, {'ok': bool(v)})
                if self.path == '/api/docx':
                    vb = str(d.get('van_ban') or '')
                    if not vb.strip() or not xuat_docx.kiem_khoi(d.get('khoi')): raise loi.TuChoi('Văn bản rỗng hoặc sai cấu trúc.')
                    if not xuat_docx.khop_nguon(d['khoi'], vb, ''): raise loi.TuChoi('Bản trên màn hình lệch chữ so với văn bản: không xuất tệp để tránh mất chữ.')
                    return self._g(200, xuat_docx.tao_khoi(d['khoi'], str(d.get('loai', '')), None), 'application/vnd.openxmlformats-officedocument.wordprocessingml.document', 'ban_nhap.docx')
            except loi.TuChoi as e: return self._g(422, {'tu_choi': str(e)})
            except Exception as e: traceback.print_exc(); return self._g(500, {'loi': type(e).__name__})
            self._g(404, {'loi': 'Không có trang này.'})
    return X


def dung(a):
    if a.gia: import gia; mh = gia.MoHinhGia(); from may_chu_soan_gia import MayGia; soan = MayGia(); cd = 'thu'
    else:
        import mo_hinh; print('đang nạp mô hình…', flush=True); mh = mo_hinh.MoHinh(os.path.expanduser(a.model), os.path.expanduser(a.adapter), os.path.expanduser(a.doc) if MaySoan.do_chac_bat and a.doc and os.path.isdir(os.path.expanduser(a.doc)) else ''); soan = MaySoan(mh); cd = 'that'
    return Ban(mh, soan, cong_cu.KhoLuat(), cd)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--model', default=''); ap.add_argument('--adapter', default=''); ap.add_argument('--doc', default=''); ap.add_argument('--gia', action='store_true'); ap.add_argument('--cong', type=int, default=8770); a = ap.parse_args()
    if not a.gia and not (os.path.isdir(os.path.expanduser(a.model)) and os.path.isdir(os.path.expanduser(a.adapter))): sys.exit('Cần --model và --adapter là hai thư mục trong máy, hoặc --gia để thử giao diện.')
    ban = dung(a); sv = ThreadingHTTPServer(('127.0.0.1', a.cong), xu_ly(ban, a.cong, ())); threading.Thread(target=sv.serve_forever, daemon=True).start()
    print(f'SẴN SÀNG http://127.0.0.1:{a.cong}  (Ctrl+C để dừng)', flush=True)
    try: ban.vong()
    except KeyboardInterrupt: print('đã dừng')
