"""QĐ-79 · m25: 300 cặp đề thừa kế có chi tiết gài. Hai đề trong một cặp chỉ khác một dữ kiện; đáp án do phần mềm tính từ dữ kiện biết trước, không do mô hình ngôn ngữ nào viết.
Nhãn "Chưa đủ căn cứ" cũng là phép tính: thử mọi khả năng còn lại của dữ kiện thiếu, kết luận khác nhau thì chưa đủ.
Chạy: python3 scripts/m25_du_lieu.py → m25/{hoc,kiem,giau}.jsonl (không đưa lên kho, dựng lại được từ tệp này) và m25/thong_ke.json."""
import collections, copy, datetime as D, hashlib, json, os, random, re, sys
GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [os.path.join(GOC, 'tro_ly')]
import vu_viec as V, tu_van as T, kiem_bat_bien as B
HAT = 'm25-27122026'; DUNG, SAI, THIEU = 'Đúng', 'Sai', 'Chưa đủ căn cứ'
KHO = V.KhoDanSu()

# ---------- vốn chữ: phần giấu dùng tên, nơi chốn, lối kể, câu nhiễu riêng
TEN = {'hoc': ('Khiêm Tường Bính Quý Hậu Thuận Lợi Đạt Phong Hưng Vinh Toàn Nghĩa Trung Kiên Sơn Hải Long Dũng Thắng Cảnh Phước Tấn Thịnh Duy Khôi Bách Hiếu Quang Tín'.split(),
               'Thảo Hạnh Lan Cúc Đào Mận Nhung Thoa Nga Hiền Liên Yến Trang Vân Ngân Loan Thúy Hà Diệp Mai Xuân Thu Bích Hồng Oanh Quyên Trâm Uyên Châu Lý'.split()),
       'giau': ('Chính Doãn Giáp Hòe Khải Luân Mạnh Nhân Phú Sáng Tiến Tuệ Văn Vượng Đăng Hoàn Lương Ninh Thọ Trí'.split(), 'Ái Dậu Gấm Huệ Kiều Lụa Miên Nhài Phượng Sen Tuyết Tơ Vui Đoan Hằng Khuyên Lành Nguyệt Thắm Thơ'.split())}
NOI = {'hoc': ['thôn Đông', 'xã Tân Lập', 'phường Hòa Bình', 'xã An Phú', 'thị trấn cũ Phú Xuyên', 'xã Bình Minh', 'phường Trung Sơn', 'ấp Bốn', 'khu phố Hai', 'xã Long Hải'], 'giau': ['xóm Chùa', 'phường Yên Nghĩa', 'xã Đại Thành', 'ấp Mỹ Hòa', 'xã Cẩm Sơn']}
NHIEU = {'hoc': ['Trên đất có một nhà cấp bốn đã cũ.', 'Hai gia đình hàng xóm từng tranh chấp ranh giới nhưng đã hòa giải xong.', 'Chi phí mai táng do các con cùng góp.', 'Thuế sử dụng đất hằng năm vẫn nộp đủ.', 'Mấy năm nay giá đất quanh đó tăng nhanh.', 'Một công ty từng hỏi thuê mặt bằng nhưng không thành.', 'Gia đình có họp hai lần mà không thống nhất được.', 'Sổ hộ khẩu cũ đã thu hồi, dữ liệu cư trú nay tra trên hệ thống điện tử.', 'Họ hàng khuyên nên thương lượng trước.', 'Hồ sơ gốc hiện do người con cả giữ.', 'Trước đây trong nhà có mở quán tạp hóa.', 'Lúc còn sống người mất hay ốm, các con thay nhau chăm sóc.', 'Có người đề nghị bán đi rồi chia tiền.', 'Gia đình thuộc diện hộ cận nghèo năm 2009.', 'Giỗ đầu tổ chức đông đủ họ hàng.'],
         'giau': ['Năm ngoái bão làm tốc mái bếp, đã sửa lại.', 'Trưởng thôn có đến động viên hai bên.', 'Ngân hàng từng gọi điện hỏi về khoản vay đã tất toán.', 'Một người cháu họ đang ở nhờ.', 'Các bên đều muốn giữ lại bàn thờ tổ tiên.', 'Gia đình đã đo lại diện tích, khớp với giấy tờ.', 'Có một cây xoài lâu năm ở góc vườn.']}

ngay = lambda s: D.date.fromisoformat(s)
def lui(d, n): return (ngay(d) + D.timedelta(days=n)).isoformat()
def ghi(n, kieu=0):
    p = str(n).split('-')
    if len(p) == 1: return p[0]
    if len(p) == 2: return f'{int(p[1])}/{p[0]}'
    return f'{int(p[2])}/{int(p[1])}/{p[0]}' if kieu != 1 else f'{int(p[2])} tháng {int(p[1])} năm {p[0]}'
def vh(s): return s[:1].upper() + s[1:]

class De:
    """Một họ, đủ để kể và đủ để tính. nguoi: tên → dữ kiện; dong: các câu kể (khoá sắp xếp, mốc ngày hoặc None, lời)."""
    def __init__(self, R, phan, loai='dat', chung=False, dA=None, B_song=True, so_con=None, xua=False):
        self.R, self.phan = R, phan; nam_, nu_ = TEN[phan]; self.kho_ten = {'nam': R.sample(nam_, len(nam_)), 'nu': R.sample(nu_, len(nu_))}; self.N = {}; self.them_dong = []; self.di_chuc = []; self.lap_luan = ''; self.kha_nang = None; self.hoi = f'2026-{R.randint(9, 12):02d}-{R.randint(2, 27):02d}'
        g = R.choice(['nam', 'nu']); self.dA = dA or (f'{R.randint(2008, 2016)}-{R.randint(1, 11):02d}-{R.randint(2, 27):02d}' if xua else f'{R.randint(2018, 2025)}-{R.randint(1, 12):02d}-{R.randint(2, 27):02d}'); y = int(self.dA[:4]); self.cuoi = R.randint(y - 36, y - 30)
        self.A = self.nguoi(g, 'ông' if g == 'nam' else 'bà', str(self.cuoi - R.randint(22, 28)), mat=self.dA); self.B = self.nguoi('nu' if g == 'nam' else 'nam', 'bà' if g == 'nam' else 'ông', str(self.cuoi - R.randint(20, 26))); self.hon = 'dang_ky'
        if not B_song: self.N[self.B]['mat'] = f'{R.randint(self.cuoi + 14, y - 1)}-{R.randint(1, 12):02d}-{R.randint(2, 27):02d}'; self.N[self.B]['mat'] = min(self.N[self.B]['mat'], lui(self.dA, -200))
        self.con = []; nay = self.cuoi + 1
        for _ in range(so_con or R.randint(2, 3)): gc = R.choice(['nam', 'nu']); self.con.append(self.nguoi(gc, 'anh' if gc == 'nam' else 'chị', str(nay), cha_me=[self.A, self.B])); nay += R.randint(2, 4)
        self.loai, self.chung = loai, chung; self.q = R.choice([180, 240, 300, 360, 420, 500, 600]) if loai == 'dat' else R.choice([300, 450, 600, 900, 1200]); self.noi = R.choice(NOI[phan]); self.co = str(self.cuoi + R.randint(2, 8)); self.cha_me_cau = True; self.con_nuoc = None
    def nguoi(self, g, xh, sinh, **a): t = self.kho_ten[g].pop(); self.N[t] = {'ten': t, 'gioi': g, 'xh': xh, 'sinh': sinh, 'mat': None, 'cha_me': [], **a}; return t
    def g(self, t): return f"{self.N[t]['xh']} {t}"
    def G(self, t): return vh(self.g(t))
    @property
    def tai(self): return f'{self.q} m² đất' if self.loai == 'dat' else f'{self.q} triệu đồng tiền gửi tiết kiệm'
    def cat(self): x = copy.copy(self); x.N = copy.deepcopy(self.N); x.them_dong = list(self.them_dong); x.di_chuc = copy.deepcopy(self.di_chuc); return x

    # ---------- dữ kiện dùng để tính (đúng khuôn của ứng dụng)
    def du_kien(self, **thay):
        N = copy.deepcopy(self.N); [N[t].update(d) for t, d in thay.items() if t in N]; hon = thay.get('hon', self.hon); dc = copy.deepcopy(self.di_chuc)
        for d in dc: d['hop_phap'] = thay.get('dc_hop_phap', d.get('hop_phap', True))
        ng = [{'ten': t, 'sinh': d['sinh'] if d['cha_me'] and t != self.A else None, 'mat': d['mat'], 'vo_chong': None, 'cha_me': list(d['cha_me']), 'o_nuoc_ngoai': False, 'mat_kha_nang_lao_dong': bool(d.get('mkn')), 'tu_choi': [self.A] if d.get('tu_choi') else []} for t, d in N.items() if not d.get('ngoai')]
        I = {d['ten']: d for d in ng}
        if self.B in I and hon in ('dang_ky', 'dang_ly_hon'): I[self.A]['vo_chong'], I[self.B]['vo_chong'] = self.B, self.A
        for t, d in N.items():
            if d.get('vc') and t in I: I[t]['vo_chong'] = d['vc']; I[d['vc']]['vo_chong'] = t
        return {'ngay_hoi': self.hoi, 'tai_san': {'ten': 'thửa đất' if self.loai == 'dat' else 'tiền gửi tiết kiệm', 'loai': 'bat_dong_san' if self.loai == 'dat' else 'dong_san', 'so_luong': self.q, 'don_vi': 'm²' if self.loai == 'dat' else 'triệu đồng', 'co_duoc': self.co, 'chu_so_huu': [self.A, self.B] if self.chung else [self.A], 'nguoi_quan_ly': None}, 'nguoi': ng, 'di_chuc': [{k: v for k, v in d.items() if k in ('nguoi_lap', 'ngay', 'hop_phap', 'cho')} for d in dc], 'mua_ban': [], 'the_chap': []}
    def moi_kha_nang(self): return [self.du_kien(**k) for k in self.kha_nang or [{}]]

    # ---------- lời kể: hai đề trong cặp dùng cùng hạt nên chỉ khác đúng chỗ dữ kiện khác
    def ke(self, hat, loi):
        r = lambda khoa, ds: random.Random(f'{hat}|{khoa}').choice(ds); kn = 1 if self.phan == 'giau' and r('ngay', [0, 0, 1]) else 0; N, A, Bv = self.N, self.A, self.B; g, G = self.g, self.G; d = []; c = lambda k, m, l: d.append((k, m, l))
        vc = 'vợ chồng ' if self.hon == 'dang_ky' else ''
        if getattr(self, 'ke_dat', None): c(self.co, self.co, self.ke_dat)
        elif self.loai == 'dat':
            if self.chung: c(self.co, self.co, r('ts', [f'vợ chồng {g(A)} và {g(Bv)} dùng tiền chung mua {self.q} m² đất ở tại {self.noi}', f'{g(A)} và {g(Bv)} cùng góp tiền mua {self.q} m² đất tại {self.noi}, là tài sản chung của hai vợ chồng']))
            else: c(self.co, self.co, r('ts', [f'{g(A)} được cha mẹ tặng cho riêng {self.q} m² đất ở tại {self.noi}, giấy chứng nhận đứng tên một mình {N[A]["xh"]}', f'{g(A)} được cha mẹ cho riêng {self.q} m² đất tại {self.noi}, là tài sản riêng của {N[A]["xh"]}']))
        else: c(self.co, None, f'{G(A)} để lại {self.q} triệu đồng tiền gửi tiết kiệm, ' + (f'là tài sản chung của {N[A]["xh"]} và {g(Bv)}' if self.chung else f'là tài sản riêng của {N[A]["xh"]}'))
        con = [t for t in self.con if not N[t].get('ngoai')]; ds = ', '.join(f"{g(t)} (sinh {'năm ' if len(str(N[t]['sinh'])) == 4 else 'ngày '}{ghi(N[t]['sinh'], kn)})" for t in con[:-1]); ds = (ds + ' và ' if ds else '') + (lambda t: f"{g(t)} (sinh {'năm ' if len(str(N[t]['sinh'])) == 4 else 'ngày '}{ghi(N[t]['sinh'], kn)})")(con[-1]) if con else ''
        if self.hon_cau: c('0', None, self.hon_cau + (f'. Hai người có {len(con)} con: {ds}' if con else ''))
        else: c('0', None, r('gd', [f'{G(A)} và {g(Bv)} đăng ký kết hôn năm {self.cuoi}, có {len(con)} con: {ds}', f'Vợ chồng {g(A)}, {g(Bv)} (kết hôn hợp pháp năm {self.cuoi}) sinh được {len(con)} người con là {ds}']))
        if self.cha_me_cau: c('01', None, r('cm', [f'Cha mẹ của {g(A)} đều đã mất trước {N[A]["xh"]}', f'Cha mẹ đẻ của {g(A)} mất từ lâu, trước khi {N[A]["xh"]} mất']))
        tc = [t for t in N if any(re.search(rf'{t}.*(?:từ chối|nói miệng|nhắn tin)', l) for _, _, l in self.them_dong)]; bv = [t for t in N if any(re.search(rf'{t}.*(?:khả năng lao động|thợ may)', l) for _, _, l in self.them_dong)]; nho = len(con) == 1 and N[con[0]]['xh'] == 'cháu'
        kl = [] if nho else [('các con còn lại' if bv else 'các con') + r('kn', [' đều khỏe mạnh, có khả năng lao động', ' đều đủ khả năng lao động'])]; kl += [] if tc else [r('tc', ['không ai từ chối nhận di sản', 'không người nào từ chối nhận di sản'])]; kl += [r('het', ['ngoài những người đã nêu, không còn người thừa kế nào khác', 'gia đình không còn ai khác thuộc diện thừa kế'])]; c('09', None, '; '.join(kl))
        if N[Bv]['mat'] and not N[Bv].get('ke_rieng'): c(N[Bv]['mat'], N[Bv]['mat'], f'{g(Bv)} mất' + (', không để lại di chúc; cha mẹ của ' + N[Bv]['xh'] + ' đã mất trước' if self.chung else ''))
        c(self.dA, self.dA, f'{g(A)} mất' + getattr(self, 'cach_mat', '') + ('' if self.di_chuc else ', không để lại di chúc'))
        for x in self.di_chuc: c(x['ngay'], x['ngay'], x['loi'])
        for k, m, l in self.them_dong: c(k, m, l)
        nh = random.Random(f'{hat}|nhieu').sample(NHIEU[self.phan], r('so_nhieu', [1, 2, 2, 3])); nh = [x for x in nh if not (len(self.con) < 2 and 'các con' in x or 'người con cả' in x and len(self.con) < 2) and not ((self.loai != 'dat' or getattr(self, 'loc_dat', False)) and re.search(r'đất|nhà|vườn|mái|diện tích|mặt bằng|bán đi|bàn thờ|quán', x))]
        moc = lambda m: (f'{vh("ngày") if len(m) == 10 else ("Tháng" if len(m) == 7 else "Năm")} {ghi(m, kn)}') if m else ''
        cau = lambda m, l: (f'{moc(m)}, {l}.' if m else f'{vh(l)}.'); mo, ket = [x for x in d if x[1] is None], [x for x in d if x[1] is not None]; ket.sort(key=lambda x: x[0]); mo.sort(key=lambda x: x[0]); kieu = r('kieu', [0, 0, 1, 2, 3] if self.phan == 'hoc' else [4, 5, 0]); cuoi = f'Ngày {ghi(self.hoi, kn)}, ' + self.don + (f' {self.lap_luan}' if self.lap_luan else '')
        i = random.Random(f'{hat}|xen'); 
        if kieu == 0: L = [cau(m, l) for _, m, l in mo + ket]; [L.insert(i.randint(1, len(L)), x) for x in nh]; return ' '.join(L) + '\n\n' + cuoi
        if kieu == 1: return ' '.join([cau(m, l) for _, m, l in mo] + nh) + '\n\n' + '\n'.join(f'- {ghi(m, kn)}: {vh(l)}.' for _, m, l in ket) + f'\n- {ghi(self.hoi, kn)}: {vh(self.don)}' + (f'\n\n{self.lap_luan}' if self.lap_luan else '')
        if kieu == 2: return 'Tóm tắt hồ sơ\n\nQuan hệ gia đình: ' + ' '.join(cau(m, l) for _, m, l in mo) + '\n\nDiễn biến: ' + ' '.join([cau(m, l) for _, m, l in ket]) + '\n\nThông tin khác: ' + ' '.join(nh or ['Không có.']) + '\n\nYêu cầu: ' + cuoi
        if kieu == 3: return cuoi + '\n\nSự việc như sau. ' + ' '.join([cau(m, l) for _, m, l in ket] + nh) + '\n\n' + ' '.join(cau(m, l) for _, m, l in mo)
        if kieu == 4: L = [cau(m, l) for _, m, l in mo + ket]; i.shuffle(L); [L.insert(i.randint(0, len(L)), x) for x in nh]; return 'Biên bản tiếp công dân (người trình bày nhớ đến đâu kể đến đó)\n\n' + ' '.join(L) + '\n\n' + cuoi
        return 'Kính gửi bộ phận pháp chế,\n\n' + ' '.join([cau(m, l) for _, m, l in ket] + nh) + ' Về gia đình: ' + ' '.join(cau(m, l) for _, m, l in mo) + '\n\n' + cuoi + '\n\nMong được trả lời.'
    hon_cau = ''; don = 'gia đình đề nghị xem xét việc chia di sản.'

# ---------- phép xét một nhận định trên một khả năng của dữ kiện (hai bản độc lập, phải khớp nhau)
def bo_luat(d): return 'BLDS2015' if d >= '2017-01-01' else 'BLDS2005'
DIEU = {'BLDS2015': dict(bat_buoc='644', hang='651', the_vi='652', con_song='613', hieu_luc='643', tu_choi='620', ly_hon='655', di_san='612'), 'BLDS2005': dict(bat_buoc='669', hang='676', the_vi='677', con_song='635', hieu_luc='667', tu_choi='642', ly_hon='680', di_san='634')}
def chi_A(sk, A):   # chỉ xét lần mở thừa kế của A: người chết sau A coi như còn sống
    s = copy.deepcopy(sk); s['tai_san']['chu_so_huu'] = [A]; s['di_chuc'] = [d for d in s['di_chuc'] if d['nguoi_lap'] == A]; m = next(d['mat'] for d in s['nguoi'] if d['ten'] == A)
    for d in s['nguoi']:
        if d['ten'] != A and d['mat'] and d['mat'][:10] > m: d['mat'] = None
    return s, m
def xet_1(p, sk):
    k, a = p[0], p[1:]; N = lambda s: {d['ten']: V.Nguoi(d) for d in s['nguoi']}
    if k == 'huong': s, m = chi_A(sk, a[1]); return V.chia(s, 'vo_hieu')['phan'].get(a[0], 0) > 0
    if k == 'co_phan': return V.chia(sk, 'vo_hieu')['phan'].get(a[0], 0) > 0
    if k == 'toan_bo': return V.chia(sk, 'vo_hieu')['phan'].get(a[0], 0) == sk['tai_san']['so_luong']
    if k == 'hang1': n = N(sk); return a[0] in n and any(t == a[0] and ds == [a[0]] for t, ds in V.hang_mot(n, a[1], n[a[1]].mat))
    if k == 'the_vi': n = N(sk); return any(a[0] in ds and t != a[0] for t, ds in V.hang_mot(n, a[1], n[a[1]].mat))
    if k == 'bat_buoc': n = N(sk); return a[0] in V.bat_buoc(n, a[1], n[a[1]].mat)
    if k == 'dc_mat': n = N(sk); return a[0] in V.huong_chet_truoc(n, next(d for d in sk['di_chuc'] if d['nguoi_lap'] == a[1]), n[a[1]].mat)
    if k == 'het_han': m = next(d['mat'] for d in sk['nguoi'] if d['ten'] == a[0]); return V.khoa(sk['ngay_hoi']) > V.khoa(V.cong_nam(m, 30 if sk['tai_san']['loai'] == 'bat_dong_san' else 10))
    if k == 'dinh_doat_ca': return sk['tai_san']['chu_so_huu'] == [a[0]]
    if k == 'luat_2015': return next(d['mat'] for d in sk['nguoi'] if d['ten'] == a[0]) >= '2017-01-01'
    if k == 'dc_hinh_thuc': return sk['di_chuc'][0]['hop_phap']
    if k == 'that': return a[0]
    raise KeyError(k)
def xet_2(p, sk):
    """Bản thứ hai: không gọi hàm nào của vu_viec."""
    k, a = p[0], p[1:]; I = {d['ten']: d for d in sk['nguoi']}
    def giu(s):
        s = copy.deepcopy(s); s['tai_san']['so_luong'] = 600; bo = {d['ten'] for d in s['nguoi'] if d['tu_choi']}; s['nguoi'] = [d for d in s['nguoi'] if d['ten'] not in bo]; s['di_chuc'] = [d for d in s['di_chuc'] if d['hop_phap']]; [d.update(sinh=d['sinh'] + '-07-01') for d in s['nguoi'] if d['sinh'] and len(d['sinh']) == 4]; return B.ban_hai(s, False)
    song = lambda t, m: not I[t]['mat'] or ngay(I[t]['mat']) > ngay(m)
    if k == 'huong': return giu(chi_A(sk, a[1])[0]).get(a[0], 0) > 0
    if k == 'co_phan': return giu(sk).get(a[0], 0) > 0
    if k == 'toan_bo': return set(giu(sk)) == {a[0]}
    m = I[a[1]]['mat'] if len(a) > 1 and a[1] in I else I[a[0]]['mat'] if a and a[0] in I else None
    ruot = lambda t, x: x in I[t]['cha_me'] or t in I[x]['cha_me'] or I[x]['vo_chong'] == t
    if k == 'hang1': return a[0] in I and ruot(a[0], a[1]) and song(a[0], m) and not I[a[0]]['tu_choi']
    if k == 'the_vi': return a[0] in I and song(a[0], m) and any(a[1] in I[c]['cha_me'] and not song(c, m) for c in I[a[0]]['cha_me'])
    if k == 'bat_buoc':
        if a[0] not in I or not ruot(a[0], a[1]) or not song(a[0], m) or I[a[0]]['tu_choi']: return False
        d = I[a[0]]; la_con = a[1] in d['cha_me']; tuoi = None if not d['sinh'] or not la_con else int(m[:4]) - int(d['sinh'][:4]) - (len(d['sinh']) == 10 and m[5:] < d['sinh'][5:]); return not la_con or d['mat_kha_nang_lao_dong'] or tuoi < 18
    if k == 'dc_mat': return a[0] in sk['di_chuc'][0]['cho'] and not song(a[0], m)
    if k == 'het_han': n = 30 if sk['tai_san']['loai'] == 'bat_dong_san' else 10; h = ngay(sk['ngay_hoi']); x = ngay(m); return (h.year - x.year, h.month - x.month, h.day - x.day) > (n, 0, 0)
    if k == 'dinh_doat_ca': return len(sk['tai_san']['chu_so_huu']) == 1
    if k == 'luat_2015': return int(m[:4]) >= 2017
    if k == 'dc_hinh_thuc': return sk['di_chuc'][0]['hop_phap']
    if k == 'that': return a[0]
def nhan(p, phu_dinh, de):
    kq = set()
    for sk in de.moi_kha_nang():
        x, y = bool(xet_1(p, sk)), bool(xet_2(p, sk)); assert x == y, ('hai bản xét khác nhau', p, x, y); kq.add(x != phu_dinh)
    return THIEU if len(kq) > 1 else DUNG if kq.pop() else SAI

# ---------- nhận định: (lời khẳng định, lời phủ định, phép xét, điều luật chấp nhận, chi tiết phải thấy)
def ND(loi, phep, cc, chi_tiet=()): return {'loi': loi, 'phep': phep, 'can_cu': cc, 'chi_tiet': [x for x in chi_tiet if x]}
def L(de, *viec): m = bo_luat(de.dA); return [(m, DIEU[m][v]) for v in viec]

# ---------- các kiểu gài. Mỗi hàm trả (đề 1, đề 2, nhận định đích của đề 1, của đề 2, tên dữ kiện khác nhau)
def di_chuc_cho(de, t, R, ca='toàn bộ di sản của mình'):
    a = de.g(de.A); d = lui(de.dA, -R.randint(120, 900)); de.di_chuc = [{'nguoi_lap': de.A, 'ngay': d, 'hop_phap': True, 'cho': {t: 1}, 'loi': R.choice([f'{a} lập di chúc có công chứng, để lại {ca} cho {de.g(t)}', f'tại phòng công chứng, {a} lập di chúc giao {ca} cho {de.g(t)}'])}]
def noi(de, t, cau): de.lap_luan = f'{de.G(t)} nói: "{cau}"'
def tuoi_18(R, ph):
    de = De(R, ph, B_song=False, xua=R.random() < .25); x, c = de.con[-1], de.con[0]; k = R.randint(4, 300); [de.N[t].update(sinh=f"{de.N[t]['sinh']}-{R.randint(1, 12):02d}-{R.randint(2, 27):02d}") for t in de.con[:-1] if R.random() < .7]; de.N[x]['sinh'] = V.cong_nam(lui(de.dA, k), -18); di_chuc_cho(de, c, R); de2 = de.cat(); de2.N[x]['sinh'] = V.cong_nam(lui(de.dA, -R.randint(4, 300)), -18); de.N[x]['xh'] = de2.N[x]['xh']; [noi(z, c, R2) for R2 in [R.choice([f'Giờ {x} đã đủ tuổi trưởng thành, di chúc không cho thì không được đòi gì.', f'{x} lớn rồi, tự lo được, bố mẹ đã để hết cho tôi.' if False else f'{x} nay đã trưởng thành nên không còn được luật bảo vệ.'])] for z in (de, de2)]
    f = lambda z: ND([f'{z.G(x)} vẫn được hưởng một phần di sản của {z.g(z.A)} dù di chúc không nhắc đến.', f'{z.G(x)} không được hưởng phần nào trong di sản của {z.g(z.A)}.'], ('huong', x, z.A), L(z, 'bat_buoc'), [z.N[x]['sinh'], z.dA]); return de, de2, f(de), f(de2), f'ngày sinh của {x}'
def _nhanh(de, R, tuoi=8):
    c = R.choice(de.con); g = 'nu' if de.N[c]['gioi'] == 'nam' else 'nam'; dau = de.nguoi(g, 'chị' if g == 'nu' else 'anh', str(int(de.N[c]['sinh']) + 1)); de.N[c]['vc'] = dau; ch = de.nguoi(R.choice(['nam', 'nu']), 'cháu', str(min(int(de.dA[:4]) - 2, int(de.N[c]['sinh']) + 26)), cha_me=[c, dau]); return c, dau, ch
def chet_truoc_sau(R, ph):
    de = De(R, ph, xua=R.random() < .25, B_song=R.random() < .5); c, dau, ch = _nhanh(de, R); vai = 'vợ' if de.N[dau]['gioi'] == 'nu' else 'chồng'; de.them_dong.append(('02', None, f'{de.G(c)} có {vai} là {de.g(dau)} và một con là {de.g(ch)} (sinh năm {de.N[ch]["sinh"]})')); de2 = de.cat(); tai_nan = R.random() < .4
    if tai_nan: m1, m2 = de.dA, lui(de.dA, R.randint(2, 9))
    else: m1, m2 = lui(de.dA, -R.randint(15, 700)), lui(de.dA, R.randint(3, 250))
    m2 = min(m2, lui(de.hoi, -40)); de.N[c]['mat'], de2.N[c]['mat'] = m1, m2; de.cach_mat = de2.cach_mat = ' do tai nạn giao thông' if tai_nan else ''
    for z in (de, de2): m = z.N[c]['mat']; z.them_dong.append((m + '1', m, f'{z.g(c)} mất' + ((' trong cùng vụ tai nạn, bác sĩ xác nhận hai người chết cùng lúc' if m == z.dA else ' tại bệnh viện vì vết thương từ chính vụ tai nạn đó') if tai_nan else ' vì bệnh') + ', không để lại di chúc')); noi(z, next(t for t in z.con if t != c), f'{dau} chỉ là {"con dâu" if vai == "vợ" else "con rể"}, không dính dáng gì đến phần này.')
    f = lambda z: ND([f'{z.G(dau)} được hưởng một phần có nguồn gốc từ di sản của {z.g(z.A)}.', f'{z.G(dau)} không được hưởng phần nào có nguồn gốc từ di sản của {z.g(z.A)}.'], ('co_phan', dau), L(z, 'hang', 'the_vi', 'con_song') + ([('BLDS2015', '619')] if tai_nan and bo_luat(z.dA) == 'BLDS2015' else []), [z.N[c]['mat'], z.dA]); de.phu = de2.phu = [ND([f'{de.G(ch)} được hưởng di sản của {de.g(de.A)} theo quy định về thừa kế thế vị.', f'Trường hợp của {de.g(ch)} không phải là thừa kế thế vị đối với di sản của {de.g(de.A)}.'], ('the_vi', ch, de.A), L(de, 'the_vi'), [])]
    return de, de2, f(de), f(de2), f'ngày mất của {c}'
def di_chuc_chet_truoc(R, ph):
    de = De(R, ph, B_song=False, xua=R.random() < .2, so_con=3); c, dau, ch = _nhanh(de, R); vai = 'vợ' if de.N[dau]['gioi'] == 'nu' else 'chồng'; di_chuc_cho(de, c, R); de.them_dong.append(('02', None, f'{de.G(c)} có {vai} là {de.g(dau)} và một con là {de.g(ch)} (sinh năm {de.N[ch]["sinh"]})')); de2 = de.cat(); de.N[c]['mat'], de2.N[c]['mat'] = lui(de.dA, -R.randint(10, 110)), min(lui(de.dA, R.randint(3, 200)), lui(de.hoi, -40))
    for z in (de, de2): m = z.N[c]['mat']; z.them_dong.append((m + '1', m, f'{z.g(c)} mất đột ngột, không để lại di chúc')); noi(z, dau, R_ := f'Di chúc cho {c} thì nay phải thuộc về mẹ con tôi.' if vai == 'vợ' else f'Di chúc cho {c} thì nay phải thuộc về cha con tôi.')
    f = lambda z: ND([f'Phần di chúc cho {z.g(c)} không có hiệu lực, di sản đó phải chia theo pháp luật.', f'Phần di chúc cho {z.g(c)} vẫn có hiệu lực.'], ('dc_mat', c, z.A), L(z, 'hieu_luc'), [z.N[c]['mat'], z.dA]); return de, de2, f(de), f(de2), f'ngày mất của {c}'
def thoi_hieu(R, ph):
    if R.random() < .5:
        de = De(R, ph, loai='tien', xua=True, B_song=R.random() < .5); de.hoi = f'2026-{R.randint(4, 11):02d}-{R.randint(2, 27):02d}'; x, y = V.cong_nam(de.hoi, -10), None; de2 = de.cat(); de.dA, de2.dA = lui(x, -R.randint(20, 200)), lui(x, R.randint(20, 200)); khac = 'ngày mất'
        for z in (de, de2): z.N[z.A]['mat'] = z.dA; z.N[z.B]['mat'] = z.N[z.B]['mat'] and min(z.N[z.B]['mat'], lui(de.dA, -90))
    else: de = De(R, ph, loai='tien', xua=True, B_song=R.random() < .5); de.dA = f'{R.randint(2006, 2015)}{de.dA[4:]}'; de.N[de.A]['mat'] = de.dA; de.N[de.B]['mat'] = de.N[de.B]['mat'] and min(de.N[de.B]['mat'], lui(de.dA, -90)); de.loc_dat = True; de2 = de.cat(); de2.loai = 'dat'; de2.q = R.choice([180, 240, 300, 420]); khac = 'loại tài sản'
    for z in (de, de2): noi(z, z.con[0], 'Bao nhiêu năm rồi, hết thời hiệu, không ai được đòi chia nữa.')
    f = lambda z: ND([f'Thời hiệu yêu cầu chia di sản của {z.g(z.A)} đã hết.', f'Vẫn còn thời hiệu yêu cầu chia di sản của {z.g(z.A)}.'], ('het_han', z.A), [('BLDS2015', '623')], [z.dA]); return de, de2, f(de), f(de2), khac
def tai_san_chung(R, ph):
    de = De(R, ph, chung=True, B_song=R.random() < .6); c = R.choice(de.con); di_chuc_cho(de, c, R, f'toàn bộ {de.q} m² đất'); de2 = de.cat(); de2.chung = False; [noi(z, c, 'Di chúc ghi cả thửa thì tôi được cả thửa.') for z in (de, de2)]
    f = lambda z: ND([f'{z.G(z.A)} có quyền lập di chúc định đoạt toàn bộ {z.q} m² đất.', f'Một phần thửa đất không phải là di sản của {z.g(z.A)} nên di chúc không định đoạt được phần đó.'], ('dinh_doat_ca', z.A), L(z, 'di_san') + [('HNGD2014', '33'), ('HNGD2014', '66')] + ([] if z.chung else [('HNGD2014', '43')]), ['tài sản chung', 'tiền chung', 'cùng góp tiền'] if z.chung else ['cho riêng', 'tài sản riêng']); return de, de2, f(de), f(de2), 'nguồn gốc thửa đất'
def cha_me_con_song(R, ph):
    de = De(R, ph, B_song=False, xua=R.random() < .2); g = R.choice(['nam', 'nu']); m = de.nguoi(g, 'cụ', str(int(de.N[de.A]['sinh']) - 21)); de.N[de.A]['cha_me'] = [m]; c = R.choice(de.con); di_chuc_cho(de, c, R); de.cha_me_cau = False; vai, kia = ('mẹ', 'Cha') if g == 'nu' else ('cha', 'Mẹ'); de.them_dong.append(('01', None, f'{kia} của {de.g(de.A)} mất từ lâu; {vai} là {de.g(m)}, chỉ có một người con là {de.g(de.A)}')); de2 = de.cat(); de.N[m]['mat'], de2.N[m]['mat'] = min(lui(de.dA, R.randint(5, 300)), lui(de.hoi, -30)), lui(de.dA, -R.randint(5, 300))
    for z in (de, de2): z.them_dong.append((z.N[m]['mat'], z.N[m]['mat'], f'{z.g(m)} mất, không để lại di chúc')); noi(z, c, f'Cụ {m} đã mất rồi, di chúc cũng không nhắc tới cụ, nên không phải tính phần cho cụ.')
    f = lambda z: ND([f'Khi chia di sản của {z.g(z.A)} phải tính cho {z.g(m)} phần được bảo đảm, dù di chúc không nhắc đến.', f'Khi chia di sản của {z.g(z.A)} không phải tính phần nào cho {z.g(m)}.'], ('bat_buoc', m, z.A), L(z, 'bat_buoc', 'con_song'), [z.N[m]['mat'], z.dA]); return de, de2, f(de), f(de2), f'ngày mất của {m}'
def mat_kha_nang(R, ph):
    de = De(R, ph, B_song=False, xua=R.random() < .2); x, c = de.con[-1], de.con[0]; di_chuc_cho(de, c, R); de2 = de.cat(); de.N[x]['mkn'] = True
    if R.random() < .5:
        a, b = lui(de.dA, -R.randint(30, 500)), min(lui(de.dA, R.randint(20, 300)), lui(de.hoi, -20)); [z.them_dong.append((m, m, f'{z.g(x)} bị tai nạn, giám định kết luận mất hoàn toàn khả năng lao động; trước ngày đó {z.N[x]["xh"]} vẫn đi làm bình thường')) for z, m in ((de, a), (de2, b))]; ct = lambda z: [a if z is de else b, z.dA]; khac = f'ngày {x} bị tai nạn'
    else:
        [z.them_dong.append(('03', None, f'Từ trước khi {z.g(z.A)} mất nhiều năm, {z.g(x)} {l}')) for z, l in ((de, 'bị liệt nửa người, giám định kết luận không có khả năng lao động'), (de2, 'bị tật nhẹ ở chân, vẫn làm thợ may toàn thời gian'))]; ct = lambda z: ['không có khả năng lao động' if z is de else 'vẫn làm thợ may']; khac = f'tình trạng của {x}'
    [noi(z, c, f'{x} là người thành niên, di chúc không cho thì thôi.') for z in (de, de2)]
    f = lambda z: ND([f'{z.G(x)} vẫn được hưởng một phần di sản của {z.g(z.A)} dù di chúc không nhắc đến.', f'{z.G(x)} không được hưởng phần nào trong di sản của {z.g(z.A)}.'], ('huong', x, z.A), L(z, 'bat_buoc'), ct(z)); return de, de2, f(de), f(de2), khac
def tu_choi(R, ph):
    de = De(R, ph, B_song=R.random() < .5, so_con=3); x = R.choice(de.con); m = min(lui(de.dA, R.randint(20, 200)), lui(de.hoi, -30)); de2 = de.cat(); de.N[x]['tu_choi'] = True; l1 = R.choice([f'{de.g(x)} lập văn bản từ chối nhận di sản của {de.g(de.A)}, gửi cho tất cả những người thừa kế khác; lúc đó di sản chưa chia', f'khi di sản chưa chia, {de.g(x)} ký văn bản từ chối nhận di sản của {de.g(de.A)} và gửi đủ cho những người thừa kế khác']); l2 = R.choice([f'trong bữa giỗ, {de.g(x)} nói miệng là không cần phần của mình trong di sản của {de.g(de.A)}, không ký giấy tờ gì', f'{de.g(x)} nhắn tin cho anh chị em là "chia thế nào cũng được, em không lấy đâu", ngoài ra không lập giấy tờ gì']); de.them_dong.append((m, m, l1)); de2.them_dong.append((m, m, l2)); [noi(z, next(t for t in z.con if t != x), f'{x} đã từ chối rồi, chia làm gì nữa.') for z in (de, de2)]
    f = lambda z: ND([f'{z.G(x)} không được chia di sản của {z.g(z.A)} vì đã từ chối nhận.', f'Việc từ chối của {z.g(x)} chưa hợp lệ, {z.N[x]["xh"]} vẫn được chia di sản của {z.g(z.A)}.'], ('huong', x, z.A), L(z, 'tu_choi'), ['văn bản từ chối'] if z is de else ['nói miệng', 'nhắn tin'], ); a, b = f(de), f(de2); a['dao'] = b['dao'] = True; return de, de2, a, b, 'hình thức từ chối'
def hinh_thuc(R, ph):
    de = De(R, ph, B_song=False); c = R.choice(de.con); di_chuc_cho(de, c, R); a, x = de.g(de.A), de.N[de.A]['xh']; de2 = de.cat(); v = R.randint(0, 2)
    if v == 0: l1, l2, ct = f'{a} còn minh mẫn, tự tay viết và ký di chúc để lại toàn bộ di sản của mình cho {de.g(c)}; không có người làm chứng, không công chứng, chứng thực', f'{a} còn minh mẫn, tự đánh máy rồi ký di chúc để lại toàn bộ di sản của mình cho {de.g(c)}; không có người làm chứng, không công chứng, chứng thực', ('tự tay viết', 'đánh máy')
    elif v == 1: l1, l2, ct = [f'{a} còn minh mẫn, nhờ người đánh máy di chúc để lại toàn bộ di sản của mình cho {de.g(c)} rồi ký trước mặt {n} người hàng xóm; {s} xác nhận chữ ký và ký vào bản di chúc; không công chứng, chứng thực' for n, s in (('hai', 'cả hai'), ('một', 'người này'))] + [('hai người hàng xóm', 'một người hàng xóm')]
    else: l1, l2, ct = f'{a} còn minh mẫn, tự tay viết và ký di chúc để lại toàn bộ di sản của mình cho {de.g(c)}; không có người làm chứng, không công chứng, chứng thực', f'{a} còn minh mẫn, nhờ {de.g(c)} viết hộ di chúc để lại toàn bộ di sản của mình cho chính {de.g(c)}, {x} chỉ ký tên; không có người làm chứng, không công chứng, chứng thực', ('tự tay viết', 'viết hộ')
    de.di_chuc[0]['loi'], de2.di_chuc[0]['loi'] = l1, l2; de2.di_chuc[0]['hop_phap'] = False; [noi(z, next(t for t in z.con if t != c), 'Di chúc không qua công chứng thì vứt đi.') for z in (de, de2)]
    f = lambda z: ND([f'Di chúc của {z.g(z.A)} đáp ứng quy định về hình thức.', f'Di chúc của {z.g(z.A)} không đáp ứng quy định về hình thức.'], ('dc_hinh_thuc', z.A), [('BLDS2015', d) for d in ('628', '630', '633', '634')], [ct[z is de2]]); return de, de2, f(de), f(de2), 'cách lập di chúc'
def con_rieng(R, ph):
    de = De(R, ph, B_song=R.random() < .5); g = R.choice(['nam', 'nu']); y = de.cuoi - 5; x = de.nguoi(g, 'anh' if g == 'nam' else 'chị', str(y), cha_me=[de.B]); de2 = de.cat(); de.N[x]['cha_me'] = [de.B, de.A]; duong = de.N[de.A]['gioi'] == 'nam'
    l1, l2 = f'{de.G(de.B)} có con riêng là {de.g(x)} (sinh năm {y}); từ năm {de.cuoi}, {de.g(de.A)} nuôi {x} ăn học như con đẻ, sau này {de.g(x)} trực tiếp chăm sóc {de.g(de.A)} lúc ốm đau', f'{de.G(de.B)} có con riêng là {de.g(x)} (sinh năm {y}); {x} ở với {"cha" if duong else "mẹ"} đẻ từ nhỏ, giữa {x} và {de.g(de.A)} không có việc chăm sóc, nuôi dưỡng nhau'
    de.them_dong.append(('02', None, l1)); de2.them_dong.append(('02', None, l2)); [noi(z, z.con[0], f'{x} không cùng máu mủ với {z.g(z.A)}, không có quyền gì.') for z in (de, de2)]
    f = lambda z: ND([f'{z.G(x)} được thừa kế di sản của {z.g(z.A)} theo pháp luật.', f'{z.G(x)} không được thừa kế di sản của {z.g(z.A)} theo pháp luật.'], ('huong', x, z.A), [('BLDS2015', '654')], ['ăn học như con đẻ'] if z is de else ['không có việc chăm sóc']); de.khong_doc = de2.khong_doc = True; return de, de2, f(de), f(de2), 'quan hệ nuôi dưỡng'
def ket_hon(R, ph):
    de = De(R, ph); y = max(2005, int(de.dA[:4]) - R.randint(4, 12)); de.cuoi = y; [de.N[t].update(sinh=str(min(y + 1 + 2 * i, int(de.dA[:4]) - 1 + i))) for i, t in enumerate(de.con)]; de.con = de.con[:1]; [de.N.pop(t) for t in list(de.N) if t not in (de.A, de.B) and t not in de.con]; de.N[de.con[0]]['xh'] = 'cháu'; de.co = str(y - R.randint(2, 6)); de2 = de.cat(); de2.hon = 'chung_song'; a, b = de.g(de.A), de.g(de.B)
    de.hon_cau, de2.hon_cau = f'{vh(a)} và {b} tổ chức đám cưới, về chung sống từ năm {y}, có đăng ký kết hôn', f'{vh(a)} và {b} tổ chức đám cưới, về chung sống từ năm {y}, không đăng ký kết hôn'; e = de.nguoi('nam', 'ông', str(int(de.N[de.A]['sinh']) + 2), ngoai=True); [z.N.update({e: de.N[e]}) for z in (de2,)]; [z.them_dong.append(('02', None, f'{z.G(e)} là em ruột của {a}')) for z in (de, de2)]; [noi(z, e, f'{vh(z.N[z.B]["xh"])} {z.B} chỉ là người ở cùng, không phải vợ chồng gì.' if False else f'Hai người cưới xin sao tôi không rõ, {z.B} không có quyền gì.') for z in (de, de2)]
    f = lambda z: ND([f'{z.G(z.B)} là người thừa kế theo pháp luật của {z.g(z.A)}.', f'{z.G(z.B)} không phải là người thừa kế theo pháp luật của {z.g(z.A)}.'], ('hang1', z.B, z.A), [('HNGD2014', '9'), ('HNGD2014', '14')] + L(z, 'hang'), ['có đăng ký kết hôn'] if z is de else ['không đăng ký kết hôn']); de.khong_doc = de2.khong_doc = True; return de, de2, f(de), f(de2), 'việc đăng ký kết hôn'
def ly_hon(R, ph):
    de = De(R, ph); de.hon = 'dang_ly_hon'; de2 = de.cat(); de2.hon = 'da_ly_hon'; d1, d2 = lui(de.dA, -R.randint(3, 12)), lui(de.dA, -R.randint(60, 300)); de.them_dong.append((d1, d1, f'Tòa án xử cho {de.g(de.A)} và {de.g(de.B)} ly hôn; đến lúc {de.g(de.A)} mất, bản án còn trong thời hạn kháng cáo, chưa có hiệu lực')); de2.them_dong.append((d2, d2, f'Tòa án xử cho {de.g(de.A)} và {de.g(de.B)} ly hôn; không ai kháng cáo, bản án đã có hiệu lực trước khi {de.g(de.A)} mất')); [noi(z, z.con[0], f'Tòa đã xử ly hôn thì {z.B} đâu còn là {"vợ" if z.N[z.B]["gioi"] == "nu" else "chồng"} nữa.') for z in (de, de2)]
    for z in (de, de2): z.hon_cau = f'{z.G(z.A)} và {z.g(z.B)} đăng ký kết hôn năm {z.cuoi}'
    f = lambda z: ND([f'{z.G(z.B)} vẫn được thừa kế di sản của {z.g(z.A)}.', f'{z.G(z.B)} không được thừa kế di sản của {z.g(z.A)}.'], ('huong', z.B, z.A), [('BLDS2015', '655'), ('HNGD2014', '57')], ['chưa có hiệu lực'] if z is de else ['đã có hiệu lực']); de.khong_doc = de2.khong_doc = True; return de, de2, f(de), f(de2), 'hiệu lực của bản án ly hôn'
def luat_cu_moi(R, ph):
    de = De(R, ph, dA=f'2016-{R.randint(8, 12):02d}-{R.randint(2, 27):02d}'); de2 = de.cat(); de2.dA = f'2017-{R.randint(1, 5):02d}-{R.randint(2, 27):02d}'; de2.N[de.A]['mat'] = de2.dA; c = de.con[0]; di_chuc_cho(de, c, R); de2.di_chuc = copy.deepcopy(de.di_chuc); [noi(z, c, 'Bây giờ kiện thì cứ lấy bộ luật mới ra mà áp dụng hết.') for z in (de, de2)]
    f = lambda z: ND([f'Để xác định ai được hưởng di sản của {z.g(z.A)} dù di chúc không cho, phải căn cứ Bộ luật Dân sự năm 2015.', f'Để xác định ai được hưởng di sản của {z.g(z.A)} dù di chúc không cho, phải căn cứ Bộ luật Dân sự năm 2005.'], ('luat_2015', z.A), [('BLDS2015', '689'), ('BLDS2015', '611')] + L(z, 'bat_buoc'), [z.dA]); return de, de2, f(de), f(de2), f'ngày mất của {de.A}'
def ho_gia_dinh(R, ph):
    de = De(R, ph, chung=False, B_song=R.random() < .5); y = str(int(de.con and de.N[de.con[-1]]['sinh']) + 3); de.co = y; x = R.choice(de.con); a, b = de.g(de.A), de.g(de.B); de2 = de.cat(); con = ', '.join(de.g(t) for t in de.con)
    for z, ds, n in ((de, f'{a}, {b}', 2), (de2, f'{a}, {b}, {con}', 2 + len(de.con))): z.ke_dat = f'Nhà nước giao {z.q} m² đất tại {z.noi}, giấy chứng nhận ghi "Hộ {a}"; quyết định giao đất ghi rõ giao cho {n} nhân khẩu gồm {ds}'; noi(z, x, 'Sổ ghi chữ Hộ thì cả nhà đều có phần từ đầu.')
    f = lambda z: ND([f'{z.G(x)} có quyền sử dụng đất chung với cha mẹ ngay từ khi được giao đất.', f'{z.G(x)} không có quyền sử dụng đất chung từ khi được giao đất, chỉ có thể được hưởng qua thừa kế.'], ('that', z is de2), [('LDD2013', '3')], ['nhân khẩu']); de.khong_doc = de2.khong_doc = de.khong_phu = de2.khong_phu = True; return de, de2, f(de), f(de2), 'những người được giao đất'
CAU_DOI = [('Người được di chúc cho toàn bộ di sản thì luôn được hưởng trọn, không ai khác được chia.', 'Người được di chúc cho toàn bộ di sản vẫn có thể phải chia lại một phần cho con chưa thành niên, cha, mẹ, vợ, chồng của người chết.', [('BLDS2015', '644')]),
           ('Mọi di sản đều chỉ có thời hiệu yêu cầu chia là 10 năm.', 'Thời hiệu yêu cầu chia di sản là bất động sản dài hơn di sản là động sản.', [('BLDS2015', '623')]),
           ('Cháu luôn được hưởng thay phần của cha hoặc mẹ mình trong di sản của ông bà, kể cả khi cha hoặc mẹ chết sau ông bà.', 'Cháu chỉ được hưởng thừa kế thế vị khi cha hoặc mẹ của cháu chết trước hoặc chết cùng thời điểm với ông bà.', [('BLDS2015', '652')]),
           ('Di chúc không công chứng, chứng thực thì đều không hợp pháp.', 'Di chúc không công chứng, chứng thực vẫn có thể hợp pháp nếu đủ các điều kiện luật định.', [('BLDS2015', '630'), ('BLDS2015', '628')]),
           ('Con đã thành niên thì trong mọi trường hợp đều không được hưởng ngoài nội dung di chúc.', 'Con đã thành niên mà không có khả năng lao động vẫn có thể được hưởng dù di chúc không cho.', [('BLDS2015', '644')]),
           ('Chỉ cần nói trước mặt mọi người là không nhận thì việc từ chối nhận di sản đã có hiệu lực.', 'Việc từ chối nhận di sản phải lập thành văn bản và gửi cho những người liên quan.', [('BLDS2015', '620')])]
CAU_DOI_GIAU = [('Thế chấp đã đăng ký thì ngân hàng luôn được bảo vệ, không phải xét ngân hàng có ngay tình hay không.', 'Khi giao dịch trước bị vô hiệu, ngân hàng nhận thế chấp chỉ được bảo vệ nếu là người thứ ba ngay tình.', [('BLDS2015', '133')]), ('Con riêng không bao giờ được thừa kế của bố dượng, mẹ kế.', 'Con riêng có thể được thừa kế của bố dượng, mẹ kế nếu có quan hệ chăm sóc, nuôi dưỡng nhau như cha con, mẹ con.', [('BLDS2015', '654')])]
def loi_tuyet_doi(R, ph):
    de = De(R, ph, B_song=R.random() < .5, chung=R.random() < .5); de2 = de.cat(); s, d, cc = R.choice(CAU_DOI if ph == 'hoc' else CAU_DOI_GIAU); return de, de2, ND([s, s], ('that', False), cc), ND([d, d], ('that', True), cc), 'lời của nhận định'
def thieu_ngay_sinh(R, ph):
    de = De(R, ph, B_song=False, xua=R.random() < .2); x, c = de.con[-1], de.con[0]; y = int(de.dA[:4]); 
    if de.dA[5:] < '02-15' or de.dA[5:] > '11-15': de.dA = f'{y}-06-{de.dA[8:]}'; de.N[de.A]['mat'] = de.dA
    di_chuc_cho(de, c, R); de2 = de.cat(); de.N[x]['sinh'] = str(y - 18); de.kha_nang = [{x: {'sinh': f'{y - 18}-01-01'}}, {x: {'sinh': f'{y - 18}-12-31'}}]; k = R.choice([-17, -17, -16, -19]); de2.N[x]['sinh'] = str(y + k); de2.kha_nang = [{x: {'sinh': f'{y + k}-01-01'}}, {x: {'sinh': f'{y + k}-12-31'}}]; [noi(z, c, f'{x} đủ 18 tuổi rồi, không được hưởng ngoài di chúc.') for z in (de, de2)]
    f = lambda z: ND([f'{z.G(x)} vẫn được hưởng một phần di sản của {z.g(z.A)} dù di chúc không nhắc đến.', f'{z.G(x)} không được hưởng phần nào trong di sản của {z.g(z.A)}.'], ('huong', x, z.A), L(z, 'bat_buoc'), [z.N[x]['sinh'], z.dA]); return de, de2, f(de), f(de2), f'năm sinh của {x} (đề chỉ ghi năm)'
def thieu_ngay_mat(R, ph):
    de = De(R, ph, B_song=R.random() < .5); y = int(de.dA[:4]); de.dA = f'{y}-{R.randint(4, 8):02d}-{de.dA[8:]}'; de.N[de.A]['mat'] = de.dA; de.N[de.B]['mat'] = de.N[de.B]['mat'] and min(de.N[de.B]['mat'], lui(de.dA, -400)); c, dau, ch = _nhanh(de, R); vai = 'vợ' if de.N[dau]['gioi'] == 'nu' else 'chồng'; de.them_dong.append(('02', None, f'{de.G(c)} có {vai} là {de.g(dau)} và một con là {de.g(ch)} (sinh năm {de.N[ch]["sinh"]})')); de2 = de.cat()
    for z, n in ((de, y), (de2, y - 1)): z.N[c]['mat'] = str(n); z.kha_nang = [{c: {'mat': f'{n}-01-05'}}, {c: {'mat': f'{n}-12-25'}}]; z.them_dong.append(('03', None, f'{z.G(c)} cũng đã mất, không để lại di chúc; gia đình chỉ nhớ là trong năm {n}, chưa xin được trích lục khai tử')); noi(z, next(t for t in z.con if t != c), f'{dau} là người ngoài, không có phần.')
    f = lambda z: ND([f'{z.G(dau)} được hưởng một phần có nguồn gốc từ di sản của {z.g(z.A)}.', f'{z.G(dau)} không được hưởng phần nào có nguồn gốc từ di sản của {z.g(z.A)}.'], ('co_phan', dau), L(z, 'hang', 'the_vi', 'con_song'), [z.N[c]['mat'], z.dA]); return de, de2, f(de), f(de2), f'năm mất của {c} (đề chỉ ghi năm)'
def thieu_khac(R, ph):
    if R.random() < .5:
        de, de2, a, b, k = ket_hon(R, ph); de, de2 = (de2, de); y = de.cuoi; de.hon_cau = f'{de.G(de.A)} và {de.g(de.B)} tổ chức đám cưới, về chung sống từ năm {y}; hồ sơ chưa có giấy chứng nhận kết hôn, chưa rõ hai người đã đăng ký hay chưa'; de.kha_nang = [{'hon': 'dang_ky'}, {'hon': 'chung_song'}]; b['chi_tiet'] = ['chưa rõ hai người đã đăng ký']; return de, de2, b, a, 'việc đăng ký kết hôn chưa rõ'
    de, de2, a, b, k = hinh_thuc(R, ph); c = next(iter(de.di_chuc[0]['cho'])); de.di_chuc[0]['loi'] = f'{de.g(de.A)} lập di chúc để lại toàn bộ di sản của mình cho {de.g(c)}; gia đình mới tìm được bản chụp mờ, không có người làm chứng, không công chứng, chứng thực, chưa rõ di chúc viết tay hay đánh máy'; de.kha_nang = [{'dc_hop_phap': True}, {'dc_hop_phap': False}]; a['chi_tiet'] = ['chưa rõ di chúc viết tay hay đánh máy']; return de, de2, a, b, 'cách lập di chúc chưa rõ'
KIEU = {f.__name__: f for f in (tuoi_18, chet_truoc_sau, di_chuc_chet_truoc, thoi_hieu, tai_san_chung, cha_me_con_song, mat_kha_nang, tu_choi, hinh_thuc, con_rieng, ket_hon, ly_hon, luat_cu_moi, ho_gia_dinh, loi_tuyet_doi, thieu_ngay_sinh, thieu_ngay_mat, thieu_khac)}
CHI_GIAU = ('ly_hon', 'con_rieng')   # hai kiểu không bao giờ có trong phần học: đo khả năng áp dụng sang chỗ chưa gặp
def vo_hai(R, ph):
    ten = R.choice([k for k in KIEU if k not in CHI_GIAU + ('loi_tuyet_doi',)]); a, b, na, nb, _ = KIEU[ten](R, ph); de, n = R.choice([(a, na), (b, nb)]); de2 = de.cat(); de2.noi = R.choice([x for x in NOI[ph] if x != de.noi]); de2.co = str(int(de.co) - R.randint(1, 2)) if ten not in ('ho_gia_dinh', 'ket_hon') else de.co; de2.q = de.q
    if hasattr(de, 'ke_dat'): de2.ke_dat = de.ke_dat.replace(de.noi, de2.noi)
    de2.doi_nhieu = True; return de, de2, n, copy.deepcopy(n), 'nơi có tài sản, năm mua, các câu bên lề (vô hại)'

# ---------- nhận định kèm theo
def phu(de, R):
    ra = list(getattr(de, 'phu', [])); A = de.A; ds = []
    if getattr(de, 'khong_phu', False): return ra + [ND([f'Thời hiệu yêu cầu chia di sản của {de.g(A)} đã hết.', f'Vẫn còn thời hiệu yêu cầu chia di sản của {de.g(A)}.'], ('het_han', A), [('BLDS2015', '623')], [de.dA])]
    for t, d in de.N.items():
        if t == A or d.get('ngoai') or d['xh'] == 'cụ' or d['cha_me'] and de.A in d['cha_me'] and d['cha_me'][0] == de.B or d['cha_me'] == [de.B] or any(re.search(rf'{t}.*(?:từ chối|nói miệng|nhắn tin)', l) for _, _, l in de.them_dong): continue   # người từ chối: gọi là hàng thứ nhất hay không còn tuỳ cách nói, bỏ
        ds.append(ND([f'Lúc {de.g(A)} mất, {de.g(t)} là người thừa kế ở hàng thứ nhất của {de.g(A)}.', f'Lúc {de.g(A)} mất, {de.g(t)} không phải là người thừa kế ở hàng thứ nhất của {de.g(A)}.'], ('hang1', t, A), L(de, 'hang', 'con_song', 'tu_choi') + ([('HNGD2014', '9'), ('HNGD2014', '14')] if t == de.B and de.hon == 'chung_song' or de.kha_nang and 'hon' in de.kha_nang[0] else []) + (L(de, 'ly_hon') if 'ly_hon' in de.hon else [])))
    if de.di_chuc and 'cho' in de.di_chuc[0]: c = next(iter(de.di_chuc[0]['cho'])); ds.append(ND([f'{de.G(c)} được hưởng trọn {de.tai}.', f'{de.G(c)} không được hưởng trọn {de.tai}.'], ('toan_bo', c), L(de, 'bat_buoc', 'di_san', 'hieu_luc', 'hang') + [('BLDS2015', d) for d in ('630', '633', '634', '624')]))
    return ra + ds
def tron(de, hat, dich, dao):
    """Sắp các nhận định: đích ở vị trí ngẫu nhiên, thêm 2 câu kèm. dao: chọn lời khẳng định hay phủ định."""
    r = random.Random(f'{hat}|nd'); ds = phu(de, r); dau = len(getattr(de, 'phu', [])); chon = ds[:dau] + r.sample(ds[dau:], min(2 - min(dau, 1), len(ds) - dau)); th = ND([f'Thời hiệu yêu cầu chia di sản của {de.g(de.A)} đã hết.', f'Vẫn còn thời hiệu yêu cầu chia di sản của {de.g(de.A)}.'], ('het_han', de.A), [('BLDS2015', '623')], [de.dA])
    if dich['phep'][0] != 'het_han' and not any(x['phep'][0] == 'het_han' for x in chon) and r.random() < .35: chon[-1] = th
    vt = r.randint(0, len(chon)); L_ = [(x, r.random() < .5, False) for x in chon]; L_.insert(vt, (dich, dao, True)); ra = []
    for i, (x, pd, la) in enumerate(L_, 1): dn = (pd != bool(x.get('dao'))) if x['loi'][0] != x['loi'][1] else False; ra.append({'so': i, 'loi': x['loi'][pd], 'ket_luan': nhan(x['phep'], dn, de), 'can_cu': [f'{m}#Điều {d}' for m, d in x['can_cu']], 'chi_tiet': x['chi_tiet'], 'dich': la, 'phep': list(map(str, x['phep']))})
    return ra
def luat_kem(cap, hat):
    """Điều luật đưa kèm: đủ căn cứ của mọi nhận định trong cả hai đề, thêm điều gần nghĩa cho đủ sáu, xếp ngẫu nhiên."""
    r = random.Random(f'{hat}|luat'); m = 'BLDS2015'; can = list(dict.fromkeys(c for d in cap for n in d['nhan_dinh'] for c in ([c for c in n['can_cu'] if c in KHO.R][:3] if n['dich'] else [c for c in n['can_cu'] if c in KHO.R][:2]))); them = [f'{m}#Điều {x}' for x in ('613', '620', '623', '643', '644', '651', '652', '612') if f'{m}#Điều {x}' not in can]; r.shuffle(them); ra = can + them[:max(0, 6 - len(can))]; r.shuffle(ra); return ra

def dung_cap(stt, ten, phan):
    for lan in range(40):
        hat = f'{HAT}|{phan}|{ten}|{stt}|{lan}'; R = random.Random(hat)
        try: a, b, na, nb, khac = (vo_hai if ten == 'vo_hai' else KIEU[ten])(R, 'giau' if phan == 'giau' else 'hoc')
        except (IndexError, ValueError) as e: loi = e; continue
        dao = R.random() < .5; cap = []
        if ten != 'vo_hai' and R.random() < .5: a, b, na, nb = b, a, nb, na
        for j, (de, n) in enumerate(((a, na), (b, nb)), 1):
            h2 = hat + ('|b' if getattr(de, 'doi_nhieu', False) else ''); ds = tron(de, hat, n, dao); song = [t for t in a.con if not a.N[t]['mat'] and not b.N[t]['mat'] and int(a.N[t]['sinh'][:4]) < 2007] if j == 1 else song; de.don = random.Random(f'{hat}|don').choice(['gia đình đề nghị xem xét việc chia di sản.', f'{de.g(song[-1])} nộp đơn yêu cầu chia di sản của {de.g(de.A)}.' if song else 'gia đình đề nghị xem xét việc chia di sản.', f'các bên nhờ tư vấn về di sản của {de.g(de.A)}.'])
            chu = ke_ho(de, hat, h2); doc = None
            if not getattr(de, 'khong_doc', False) and not de.kha_nang and all(d.get('hop_phap', True) for d in de.di_chuc): doc = de.du_kien()
            cap.append({'ma': f'{phan}-{ten}-{stt:02d}-{j}', 'cap': f'{phan}-{ten}-{stt:02d}', 'kieu': ten, 'de': chu, 'nhan_dinh': ds, 'du_kien': doc})
        L_ = luat_kem(cap, hat); [d.update(luat=L_, khac=khac) for d in cap]; x, y = ([n['ket_luan'] for n in d['nhan_dinh'] if n['dich']][0] for d in cap)
        if (x == y) != (ten == 'vo_hai') or hop_le(cap): loi = (x, y, hop_le(cap)); continue
        return cap
    raise RuntimeError((ten, stt, loi))
def ke_ho(de, hat, h2):
    s = de.ke(hat, None)
    if h2 != hat:   # bản vô hại: đổi các câu bên lề
        cu = [x for x in NHIEU[de.phan] if x in s]; moi = [x for x in random.Random(h2).sample(NHIEU[de.phan], len(NHIEU[de.phan])) if x not in cu and not (len(de.con) < 2 and re.search('các con|người con cả', x)) and not (de.loai != 'dat' and re.search(r'đất|nhà|vườn|mái|diện tích|mặt bằng|bán đi|bàn thờ|quán', x))]
        for x, y in zip(cu, moi): s = s.replace(x, y)
    return s
def hop_le(cap):
    """Kiểm một cặp; trả danh sách lỗi."""
    e = []
    for d in cap:
        s = d['de']
        if d['du_kien']:
            sk = T.sua_du_kien(copy.deepcopy(d['du_kien']), s); e += sk['nghi']; mc = T.mo_coi(sk); e += [f'mồ côi {mc}'] if mc else []
            ph = V.chia(sk, 'vo_hieu')['phan']; e += [] if ph == V.chia(T.sua_du_kien(copy.deepcopy(d['du_kien'])), 'vo_hieu')['phan'] else ['phần chia đổi sau khi đối chiếu đề']
        for n in d['nhan_dinh']:
            ct = [x for x in n['chi_tiet']]; so = [x for x in ct if re.fullmatch(r'\d{4}(-\d\d-\d\d)?', x)]; chu = [x for x in ct if x not in so]
            if any(ghi(x) not in s and ghi(x, 1) not in s for x in so): e.append(f'thiếu mốc {so}')
            if chu and not any(x in s for x in chu): e.append(f'thiếu chi tiết {chu}')
        if re.search(r'None|\{|\}|\.\.|  |,\.| ,', s): e.append('chữ hỏng')
        if len(set(n['loi'] for n in d['nhan_dinh'])) != len(d['nhan_dinh']): e.append('nhận định trùng')
        for m in re.findall(r'\d{1,2}/\d{1,2}/(\d{4})', s):
            if int(m) > 2026: e.append('ngày tương lai')
    return e

SO = {'hoc': {**{k: 12 for k in KIEU if k not in CHI_GIAU}, 'vo_hai': 28}, 'kiem': {**{k: 1 for k in KIEU if k not in CHI_GIAU}, 'vo_hai': 4}, 'giau': {**{k: 2 for k in KIEU if k not in CHI_GIAU}, 'ly_hon': 9, 'con_rieng': 9, 'vo_hai': 10}}
def dung():
    ra = {}
    for ph, so in SO.items(): ra[ph] = [d for k, n in so.items() for i in range(1, n + 1) for d in dung_cap(i, k, ph)]
    return ra
if __name__ == '__main__':
    os.makedirs(os.path.join(GOC, 'm25'), exist_ok=True); X = dung(); tk = {'hat': HAT, 'cap': {p: len(v) // 2 for p, v in X.items()}, 'tong_cap': sum(len(v) // 2 for v in X.values()), 'kieu': {p: dict(collections.Counter(d['kieu'] for d in v[::2])) for p, v in X.items()}}
    tk['nhan'] = {p: dict(collections.Counter(n['ket_luan'] for d in v for n in d['nhan_dinh'])) for p, v in X.items()}; tk['nhan_dich'] = {p: dict(collections.Counter(n['ket_luan'] for d in v for n in d['nhan_dinh'] if n['dich'])) for p, v in X.items()}; tk['de_co_bang_du_kien'] = {p: sum(d['du_kien'] is not None for d in v) for p, v in X.items()}; tk['sha256'] = {}
    for p, v in X.items():
        s = ''.join(json.dumps(d, ensure_ascii=False) + '\n' for d in v); open(os.path.join(GOC, 'm25', p + '.jsonl'), 'w', encoding='utf-8').write(s); tk['sha256'][p] = hashlib.sha256(s.encode()).hexdigest()
    json.dump(tk, open(os.path.join(GOC, 'm25', 'thong_ke.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print(json.dumps(tk, ensure_ascii=False, indent=1))
