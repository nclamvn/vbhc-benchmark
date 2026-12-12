"""Máy chủ phát lại để quay phim: giao diện và lõi là của sản phẩm, mô hình được thay bằng bản phát lại đầu ra thật đã công bố của v6,
chờ đúng thời gian đã đo trên Mac (K1). Chân trang ghi rõ 'phát lại'.
Dùng: python3 ban_soan_thao/quay_phim/may_chu_phat_lai.py <cổng> <thư mục nhật ký tạm>"""
import json, os, sys, threading, time
GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, GOC + '/ban_soan_thao'); cong = int(sys.argv[1]); dl = sys.argv[2]; sys.argv = ['x']
import may_chu
from http.server import ThreadingHTTPServer
# Số đo K1 trên M1 Max (~/Documents/vbhc-ketqua/k1/soan.jsonl và trich.jsonl), giây
GIAY = {'T1-0002': 15.1, 'T1-0009': 24.2, 'T1-0021': 47.0, 'T1-0024': 46.1, 'T1-0025': 41.0, 'T3-0001': 8.6, 'T3-0003': 5.0}
DA = {json.loads(l)['id']: json.loads(l)['dap_an'] for l in open('m3/test_dap_an.jsonl', encoding='utf-8')}
V6 = {json.loads(l)['id']: json.loads(l)['tra_loi'] for l in open('ket_qua/m7b/qwen3_8b_tinh_chinh_v6.jsonl', encoding='utf-8')}
MA = {(DA[i]['so_ky_hieu_chuan'], DA[i]['ngay_ban_hanh']): i for i in GIAY if i.startswith('T1')}
class PhatLai(may_chu.MayGia):
    def soan_nhap(self, loai, co_quan, so_ky_hieu, ngay, trich_yeu, ngoai_pham_vi=False, tien_do=None, y_chi_dao='', **_):
        # 10/12/2026: khớp chữ ký hàm của lõi hiện hành (chữ hiện dần, ý chỉ đạo); chữ hiện dần đều trong đúng thời gian đã đo
        self._dung_luong(); t0 = time.time(); cb = self.chuan_bi_soan(loai, co_quan, so_ky_hieu, ngay, trich_yeu, ngoai_pham_vi, y_chi_dao)
        k = (cb['truong'][2], cb['truong'][3]); g = GIAY[MA[k]]; tho = self.san[k]
        for n in range(1, 41):
            time.sleep(max(0, t0 + g * n / 40 - time.time()))
            if tien_do: tien_do(tho[:len(tho) * n // 40])
        kq = self.hau_xu_ly(tho, cb); kq['giay'] = g; return kq
    def trich_thong_tin(self, van_ban):
        self._dung_luong(); i = next(i for i in GIAY if i.startswith('T3') and json.loads(V6[i])['so_ky_hieu'] in van_ban); time.sleep(GIAY[i]); return {'tho': V6[i], 'truong': json.loads(V6[i]), 'giay': GIAY[i]}
ban = may_chu.Ban(PhatLai(), dl, 'phat_lai', may_chu.TEN_MO_HINH + ' · phát lại', may_chu.GOC_MO_HINH)
sv = ThreadingHTTPServer(('127.0.0.1', cong), may_chu.tao_xu_ly(ban, cong)); threading.Thread(target=sv.serve_forever, daemon=True).start()
print('SẴN SÀNG', flush=True); ban.chay_viec()
