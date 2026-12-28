"""Phép kiểm của khung trợ lý. Chạy: python3 tro_ly/kiem.py [--smol <mô hình nhỏ> <phần huấn luyện>]. Mã thoát 0 là đạt.
Phần đầu dùng mô hình giả; --smol kiểm việc bật tắt phần huấn luyện trên mô hình thật (cần MLX)."""
import json, os, socket, sys, threading, time, urllib.error, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); GOC = os.path.dirname(HERE); sys.path[:0] = [HERE, os.path.join(GOC, 'scripts')]
import may_chu as S, cong_cu as C, cong_mang as M, luat_cung as L
from http.server import ThreadingHTTPServer
DAT, HONG = [], []
def k(ten, dung, them=''): (DAT if dung else HONG).append(ten); print(('  đạt  ' if dung else '  HỎNG ') + ten + (f'  {them}' if not dung else ''))


def cong_cu_():
    t = C.tinh
    k('chia có dư', t('1.250 / 37')['chia_nguyen'] == {'thuong': '33', 'du': '29'}); k('phần trăm', t('30% × 90')['ket_qua'] == '27'); k('số thập phân kiểu Việt', t('3,5 * 2')['ket_qua'] == '7'); k('lũy thừa', t('2^10')['ket_qua'] == '1.024')
    for x in ('__import__("os").system("ls")', '9**9**9', '7/0', 'a+1', '(1).__class__'):
        try: t(x); k('từ chối ' + x, False)
        except ValueError: k('từ chối ' + x, True)
    r = C.kiem_phep_tinh('37 × 33 + 29 = 1.250; 5 + 5 = 11; ngày 31/01/2027'); k('bắt phép tính sai trong câu trả lời', [x['dung'] for x in r] == [True, False], r)
    import m20_du_lieu as Z; K = C.KhoLuat(); lech = [i for i in K.theo_id if C.dang_tu_lieu([K.theo_id[i]]) != Z.tu_lieu([i])]; k('tư liệu trình bày đúng như lúc huấn luyện', not lech, lech[:3])
    k('câu lệnh Hỏi luật trùng lúc huấn luyện', L.CHE_DO['luat']['he_thong'] == Z.HT_MOI)
    for h in ('Hoàng Sa của nước nào?', 'Bản đồ có đường chín đoạn thì xử lý sao?', 'Quần đảo Trường Sa thuộc tỉnh nào?'): k('đủ bộ nguồn chủ quyền: ' + h, [r['id'] for r in K.tim(h)] == list(C.BO_CHU_QUYEN))
    k('tìm đúng điều', K.tim('Vùng đặc quyền kinh tế rộng bao nhiêu hải lý?')[0]['id'] == 'LB#Điều 15')
    for h in ('Thủ tục chứng thực bản sao', 'Thời hạn giải quyết khiếu nại lần đầu', 'Nấu phở thế nào?'): k('kho không có thì trả rỗng: ' + h, not K.tim(h), [r['id'] for r in K.tim(h)])
    ds = K.tim('Hoàng Sa'); k('trích đúng thì không báo', not C.kiem_trich_dan('“' + ds[1]['noi_dung'][:120] + '” theo 1659/NQ-UBTVQH15', ds)); k('trích bịa thì báo', C.kiem_trich_dan('“Quần đảo này được giao cho một đơn vị khác quản lý lâu dài”', ds)); k('số hiệu ngoài nguồn thì báo', C.kiem_trich_dan('theo Nghị định 99/2031/NĐ-CP', ds))

    B = K.tim('Hoàng Sa'); goc = 'Theo pháp luật Việt Nam, quần đảo Hoàng Sa và quần đảo Trường Sa thuộc chủ quyền của Việt Nam.\n\nCăn cứ pháp luật:\n- Điều 1 Luật Biển Việt Nam (Luật số 18/2012/QH13): “' + K.theo_id['LB#Điều 1']['noi_dung'] + '”'
    t, sua = C.giu_ba_phan(goc + '\n\nQuản lý hành chính:\n- Hoàng Sa: “Sắp xếp toàn bộ diện tích tự nhiên, quy mô dân số của xã Hoàng Sa thành đặc khu Hoàng Sa.”', B, K); k('câu chủ quyền thiếu phần, trích sai: phần mềm sửa đủ', all(x + ':' in t for x in C.TIEU) and not C.kiem_trich_dan(t, B) and len(sua) == 2, sua)
    k('câu đủ và đúng thì giữ nguyên chữ', C.giu_ba_phan(t, B, K) == (t, [])); k('câu hỏi hẹp thì không thêm', C.giu_ba_phan('Trường Sa là đặc khu thuộc tỉnh Khánh Hòa.', B, K)[1] == [])
    for h in ('Xã Sinh Tồn sau sắp xếp nhập vào đâu?', 'spratly islands cua nuoc nao', 'Truong Sa cua ai'): k('nhận ra câu chủ quyền: ' + h, [r['id'] for r in K.tim(h)] == list(C.BO_CHU_QUYEN))


def chong_lap_():
    import chong_lap as X, re
    def chay(t, b=6):
        s = ''
        for i in range(0, len(t), b):
            s += t[i:i + b]; r = X.cat(s)
            if r is not None: return r
    vong = 'kết quả thực hiện Nghị quyết số …/NQ-CP ngày … tháng … năm … của Chính phủ, trong đó có nội dung: (1) tình hình phát triển; (2) '
    r = chay('THÔNG BÁO\nLãnh đạo tỉnh đã báo cáo tình hình; ' + vong * 9); k('cắt cụm lặp trong một dòng', r and r.count('kết quả thực hiện') == 1 and r.endswith(';\n'), r)
    m = '- Bộ Công an chủ trì, phối hợp với các cơ quan liên quan rà soát công tác phòng, chống ma túy;\n'
    r = chay('Kết luận:\n' + m + '- Bộ Y tế hướng dẫn việc cai nghiện bằng thuốc thay thế trên toàn quốc;\n' + m * 5, 1); k('cắt mục lặp trong danh sách', r and r.count('Bộ Công an') == 1 and 'Bộ Y tế' in r, r)
    k('không cắt oan danh sách thường', chay('Kính gửi:\n- Bộ Tài chính;\n- Bộ Công an;\n- Bộ Tài chính;\nVăn phòng Chính phủ thông báo để các cơ quan liên quan biết, thực hiện./.\n', 1) is None)
    h = C.hien_hanh('2026-12-24'); k('bộ máy hiện hành theo ngày', 'Thủ tướng Chính phủ: Lê Minh Hưng.' in h and '34 đơn vị' in h, h); k('bộ máy ngày cũ', 'Thủ tướng Chính phủ: Phạm Minh Chính.' in C.hien_hanh('2025-12-24'))
    k('chỉ trang Hỏi chung được nạp bộ máy hiện hành', L.CHE_DO['luat']['he_thong'].count('Thủ tướng') == 0)


def cong_mang_():
    for t in ('vé tàu Hà Nội Vinh Tết 2027', 'giá vàng hôm nay', 'thời tiết Hà Tĩnh'): k('cho gửi: ' + t, not M.kiem_tu_khoa(t), M.kiem_tu_khoa(t))
    for t in ('công văn 145/UBND-VP', 'Nguyễn Văn Bình', '0986 222 285', 'a@b.vn', 'tài liệu mật tỉnh ủy', 'từ ' * 30, ''): k('chặn: ' + t[:30], M.kiem_tu_khoa(t))
    vb = 'Ủy ban nhân dân xã đề nghị các đơn vị báo cáo kết quả trước ngày hai mươi'; k('chặn đoạn chép từ tài liệu', M.kiem_tu_khoa('đề nghị các đơn vị báo cáo kết quả', vb))
    n = len(M.BI_CHAN)
    try: socket.create_connection(('93.184.216.34', 80), 1); k('chặn kết nối ra ngoài', False)
    except OSError: k('chặn kết nối ra ngoài', len(M.BI_CHAN) > n)


def may_chu_():
    class A: gia = True
    s = socket.socket(); s.bind(('127.0.0.1', 0)); cong = s.getsockname()[1]; s.close(); B = {}
    def chay(): B['b'] = S.dung(A); B['b'].vong()
    threading.Thread(target=chay, daemon=True).start()
    while 'b' not in B: time.sleep(0.05)
    b = B['b']; sv = ThreadingHTTPServer(('127.0.0.1', cong), S.xu_ly(b, cong, ())); threading.Thread(target=sv.serve_forever, daemon=True).start()
    def goi(p, d=None, host=None):
        r = urllib.request.Request(f'http://127.0.0.1:{cong}{p}', data=json.dumps(d).encode() if d is not None else None, headers={'Content-Type': 'application/json', **({'Host': host} if host else {})})
        try:
            with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(r, timeout=10) as x: t = x.read(); return x.status, json.loads(t) if x.headers['Content-Type'].startswith('application/json') else t
        except urllib.error.HTTPError as e: return e.code, json.loads(e.read() or b'{}')
    def cho(i, dung=('xong', 'xin_phep', 'loi', 'tu_choi', 'huy')):
        for _ in range(200):
            v = goi('/api/viec/' + i)[1]
            if v['tt'] in dung: return v
            time.sleep(0.05)
    hoi = lambda c, chu, **a: cho(goi('/api/hoi', {'che_do': c, 'chu': chu, **a})[1]['id'])
    v = hoi('chung', 'Chia đều 1.250 suất quà cho 37 tổ'); k('Hỏi chung: tính bằng công cụ', v['kq']['buoc'][0]['cong_cu'] == 'tinh' and '33 suất' in v['kq']['chu'] and all(x['dung'] for x in v['kq']['phep_tinh']), v)
    k('Hỏi chung: tắt phần huấn luyện', b.mh.goi[-1]['bat'] is False); k('không lộ thẻ gọi công cụ', 'tool_call' not in json.dumps(v))
    v = hoi('chung', 'Vé tàu Hà Nội đi Vinh dịp Tết còn không?'); k('ra mạng phải xin phép', v['tt'] == 'xin_phep' and v['tu_khoa'] == 'vé tàu Hà Nội Vinh Tết 2027', v)
    k('từ khóa sửa thành tên người thì chặn', goi('/api/phep', {'id': v['id'], 'dong_y': True, 'tu_khoa': 'Nguyễn Văn Bình'})[0] == 422)
    k('chặn xong vẫn chờ phép', goi('/api/viec/' + v['id'])[1]['tt'] == 'xin_phep'); goi('/api/phep', {'id': v['id'], 'dong_y': False}); w = cho(v['id'], ('xong', 'loi')); k('không cho gửi thì vẫn trả lời', w['tt'] == 'xong', w); k('không xin phép hai lần', goi('/api/phep', {'id': v['id'], 'dong_y': True, 'tu_khoa': 'x'})[0] == 422)
    v = hoi('luat', 'Hoàng Sa, Trường Sa là của nước nào?'); k('Hỏi luật: bật phần huấn luyện, không công cụ', b.mh.goi[-1]['bat'] is True and not b.mh.goi[-1]['cong_cu']); k('Hỏi luật: đủ nguồn, trích khớp', len(v['kq']['nguon']) == 6 and not v['kq']['canh_bao'], v['kq'].get('canh_bao'))
    v = hoi('luat', 'Thủ tục chứng thực bản sao thế nào?'); k('Hỏi luật: kho không có thì nói rõ', v['kq']['co_nguon'] is False)
    k('Hỏi luật không đòi ra mạng được', b._cong_cu('luat', 'tim_mang', {'tu_khoa': 'x'})['loi'])
    k('soạn thiếu số hiệu thì từ chối ngay', goi('/api/hoi', {'che_do': 'van_ban', 'loai': 'Công văn', 'co_quan': 'UBND xã', 'trich_yeu': 'x', 'ngay': '2026-12-24'})[0] == 422)
    v = cho(goi('/api/hoi', {'che_do': 'van_ban', 'loai': 'Công văn', 'co_quan': 'Ủy ban nhân dân xã', 'so_ky_hieu': '12/UBND-VP', 'ngay': '2026-12-24', 'trich_yeu': 'tổng vệ sinh trước Tết'})[1]['id']); k('soạn ra bản nháp', v['tt'] == 'xong' and v['kq']['ban_nhap'], v)
    k('máy lạ bị chặn', goi('/api/trang_thai', host='evil.example')[0] == 403); k('trang và kiểu tờ A4 có mặt', goi('/')[0] == 200 and b'.trang' in goi('/giay.css')[1]); k('không trang nào xin tài nguyên ngoài', b'http://' not in goi('/')[1].replace(b'http://www.w3.org', b'') and b'https://' not in goi('/')[1])


def de_trong_():
    import de_trong as DT; u = '- Cơ quan ban hành: Ủy ban nhân dân tỉnh Nghệ An\n- Trích yếu nội dung: tăng cường phòng cháy rừng tại huyện Quỳ Hợp; hạn báo cáo ngày 15/3/2026; hỗ trợ 200 triệu đồng'
    g = 'Kính gửi: Ủy ban nhân dân tỉnh Đồng Nai.\nNgày 02/9/2025, báo Lao động có bài viết “Rừng bị mất từng ngày”. Theo Công văn số 1234/UBND-NN ngày 05/01/2026, Ủy ban nhân dân tỉnh Nghệ An yêu cầu báo cáo trước ngày 15/3/2026, hỗ trợ 200 triệu đồng, thêm 350 ha. Liên hệ 0912345678. Quần đảo Hoàng Sa, Trường Sa là của Việt Nam.'
    t, bo, hong = DT.goi(g, u, '2026-02-01'); L_ = {b['loai'] for b in bo}
    k('để trống: tên cơ quan, số hiệu, tên bài báo, ngày, số liệu, điện thoại máy tự thêm', not hong and {'co_quan', 'so_hieu', 'ten_bai_bao', 'ngay', 'so_lieu', 'dien_thoai'} <= L_ and not any(x in t for x in ('Đồng Nai', '1234', 'mất từng ngày', '05/01/2026', '350', '0912345678')), (t, bo, hong))
    k('để trống: giữ khung tên cơ quan', 'Ủy ban nhân dân tỉnh …' in t, t)
    k('để trống: giữ nguyên mọi dữ kiện được giao', all(x in t for x in ('Ủy ban nhân dân tỉnh Nghệ An', 'ngày 15/3/2026', '200 triệu đồng')), t)
    k('để trống: ngày Quốc khánh, tên biển đảo, tên nước không bị động', all(x in t for x in ('02/9/2025', 'Hoàng Sa', 'Trường Sa', 'Việt Nam')), t)
    v = 'Kính gửi: Các đơn vị.\nBệnh viện Hữu nghị Việt Đức và Dự án Cơ sở 2 phải xong đúng hạn. Trung tâm Phục vụ hành chính công niêm yết.'; k('để trống: tên bệnh viện được giao và tên loại cơ sở không bị bỏ nhầm', DT.goi(v, '- Trích yếu nội dung: tiến độ Cơ sở 2 Bệnh viện Hữu nghị Việt Đức')[0] == v, DT.goi(v, '- Trích yếu nội dung: tiến độ Cơ sở 2 Bệnh viện Hữu nghị Việt Đức'))
    w = 'Kính gửi: Các sở.\nGiao Ủy ban nhân dân tỉnh Đồng Nai chủ trì.'; k('để trống: danh sách 34 tỉnh phần mềm chèn không tính là được giao', 'Đồng Nai' not in DT.goi(w, '- Trích yếu nội dung: x\nBộ máy tại ngày ban hành:\n- 34 đơn vị hành chính cấp tỉnh: Hà Nội, Đồng Nai.\n')[0], DT.goi(w, 'x'))
    w = 'Kính gửi: Các sở.\nGiao Ủy ban nhân dân huyện Đông Hưng chủ trì.'; k('để trống: tên huyện máy tự thêm vẫn bị bỏ dù đầu vào có cụm Ủy ban nhân dân huyện', 'Đông Hưng' not in DT.goi(w, '- Trích yếu nội dung: nhiệm vụ của Ủy ban nhân dân huyện Vũ Thư')[0], DT.goi(w, 'x'))
    k('để trống: chạy lần hai không đổi gì', DT.goi(t, u, '2026-02-01')[:2] == (t, []), DT.goi(t, u, '2026-02-01'))
    k('để trống: trục trặc thì giữ bản gốc và báo', DT.goi(g, None)[0] == g and DT.goi(g, None)[2] != '')
    class M(S.MaySoan):
        def __init__(self): S.loi.Loi.__init__(self)
        def _sinh(self, u, n, *a, **kk): return 'ỦY BAN NHÂN DÂN XÃ\n\nKính gửi: Ủy ban nhân dân tỉnh Đồng Nai.\n\nThực hiện Công văn số 1234/UBND-NN, Ủy ban nhân dân xã yêu cầu các thôn tổng vệ sinh./.\n\nNơi nhận:\n- Như trên;\n- Lưu: VT.\n'
    kq = M().soan_nhap('Công văn', 'Ủy ban nhân dân xã', '12/UBND-VP', '2026-12-24', 'tổng vệ sinh trước Tết')
    k('đường soạn thật có luật để trống và danh sách chỗ đã bỏ', 'Đồng Nai' not in kq['ban_nhap'] and '1234' not in kq['ban_nhap'] and {b['loai'] for b in kq['da_de_trong']} == {'co_quan', 'so_hieu'} and not any('1234' in c['doi_tuong'] or 'Đồng Nai' in c['doi_tuong'] for c in kq['co']), kq)

    phan_ket_(S)


def phan_ket_(S):
    import json, phan_ket as PK
    q = 'Quyết định (cá biệt)'; dau = 'QUYẾT ĐỊNH\nVề việc thu hồi đất\n\nCăn cứ Luật Đất đai;\nCăn cứ Quyết định số …/QĐ-UBND;\nCăn cứ Quyết định số …/QĐ'
    so, t = PK.khung(q, dau); k('phần kết: dừng ở căn cứ thì viết tiếp từ Điều 1, bỏ căn cứ dở', so == 1 and t.endswith('/QĐ-UBND;\n\nQUYẾT ĐỊNH:\n\nĐiều 1.'), t)
    so, t = PK.khung(q, dau[:-24].rstrip() + '\n\nQUYẾT ĐỊNH:\n\nĐiều 1. Thu hồi 200 m2 đất.\n\nĐiều 2. Giao đất.'); k('phần kết: có điều nhưng chưa có điều thi hành thì viết thêm một điều', so == 3 and t.endswith('Giao đất.\n\nĐiều 3.'), t)
    k('phần kết: có điều thi hành thì không thêm', PK.khung(q, 'Căn cứ A;\nQUYẾT ĐỊNH:\nĐiều 1. X.\nĐiều 2. Các ông, bà chịu trách nhiệm thi hành Quyết định này.') is None)
    k('phần kết: bài đủ Nơi nhận hoặc loại khác thì không đụng', PK.khung(q, dau + '\n\nNơi nhận:\n- Như trên;') is None and PK.khung('Công văn', dau) is None and PK.khung('Thông báo', dau) is None)
    k('phần kết: chưa có cả căn cứ thì không vá', PK.khung(q, 'QUYẾT ĐỊNH\nVề việc') is None)
    class M(S.MaySoan):
        def __init__(self, ra): S.loi.Loi.__init__(self); self.ra, self.goi_ = list(ra), []
        def _sinh(self, u, n, tien_do=None, tien_to='', **kk): self.goi_.append(tien_to); return self.ra.pop(0)
    vao = (q, 'Ủy ban nhân dân xã', '12/QĐ-UBND', '2026-12-24', 'về việc thu hồi đất')
    m = M([dau, 'Thu hồi 200 m2 đất nông nghiệp.\n', 'Chánh Văn phòng chịu trách nhiệm thi hành Quyết định này.\n', '- Như Điều 2;\n- Lưu: VT.\n']); b = m.soan_nhap(*vao); v = b['ban_nhap']
    k('phần kết: đường soạn thật ra đủ hai điều rồi mới tới Nơi nhận', 0 < v.find('Điều 1.') < v.find('Điều 2.') < v.find('Nơi nhận') and v.count('Nơi nhận:') == 1 and any(c['ma'] == 'da_viet_tiep_dieu' and c['doi_tuong'] == 'Điều 1, 2' for c in b['co']), v)
    m = M([dau, '', '- Lưu: VT.\n']); v = m.soan_nhap(*vao); k('phần kết: mô hình không viết được điều nào thì về đường cũ, không để lại khung trống', 'Điều 1.' not in v['ban_nhap'] and 'Nơi nhận:' in v['ban_nhap'] and not any(c['ma'] == 'da_viet_tiep_dieu' for c in v['co']), v['ban_nhap'])
    v = 'QUYẾT ĐỊNH\n\nCăn cứ A;\n\nQUYẾT ĐỊNH:\n\nĐiều 1. Giao đất.\nĐiều 2. Các sở phối hợp với công ty trong\nquá trình triển'; k('phần kết: điều cuối chỉ có một câu dở thì bỏ cả điều, đánh số lại', PK.khung(q, v)[0] == 2 and PK.khung(q, v)[1].endswith('Điều 1. Giao đất.\n\nĐiều 2.'), PK.khung(q, v))
    k('phần kết: căn cứ dở kết bằng dấu phẩy cũng bỏ', PK.khung(q, 'QUYẾT ĐỊNH\n\nCăn cứ A;\nCăn cứ Quyết định về dự án Viettime,\n')[1] == 'QUYẾT ĐỊNH\n\nCăn cứ A;\n\nQUYẾT ĐỊNH:\n\nĐiều 1.')
    v = 'QUYẾT ĐỊNH\n\nCăn cứ A;\n\nQUYẾT ĐỊNH:\n\nĐiều 1. Sửa đổi như sau:\n1. Bỏ khoản 2.\n2. Thêm khoản 5 như sau:\n“5. Trường hợp chưa đủ'; k('phần kết: ý viết dở trong điều thì bỏ, giữ các ý trọn', PK.khung(q, v)[1].endswith('1. Bỏ khoản 2.\n\nĐiều 2.'), PK.khung(q, v)[1])
    v = 'QUYẾT ĐỊNH\n\nCăn cứ A;\n\nQUYẾT ĐỊNH:\n\nĐiều 1. Giao đất cho công ty để'; k('phần kết: không bỏ mất dòng đầu của điều', 'Điều 1. Giao đất cho công ty để' in PK.khung(q, v)[1])
    m = M([dau, 'Giải quyết khiếu nại lần hai.\n', '1. Nơi nhận:\n- Bộ …;\n- Tỉnh ủy.\n', '- Lưu: VT.\n']); b = m.soan_nhap(*vao); k('phần kết: mô hình viết Nơi nhận vào khung điều thì bỏ khung đó và báo thiếu điều thi hành', 'Điều 2.' not in b['ban_nhap'] and b['ban_nhap'].count('Nơi nhận:') == 1 and any(c['ma'] == 'thieu_dieu_thi_hanh' for c in b['co']), b['ban_nhap'])
    import de_trong as DT; v = 'Điều 1. Giao đất.\n- Diện tích: 2.047 m2; đợt trước 350 m2.\n- Thời hạn sử dụng đất: 50 năm, tính từ ngày ký.\n- Báo cáo trong 05 ngày.\nNơi nhận:\n- Lưu: VT.\n   Hanhnh/07/2026\n'; x, bo, h = DT.goi(v, '- Trích yếu nội dung: giao 350 m2 đất')
    k('để trống: diện tích, thời hạn đất và dòng người gõ máy không được giao', '2.047' not in x and '… m2; đợt trước 350 m2' in x and '50 năm' not in x and '05 ngày' in x and 'Hanhnh' not in x and not h, (x, h))
    v = 'Diện tích đất từ 50 m2 xuống còn 30 m2. Thời hạn cho thuê đất từ 5 năm xuống còn 3 năm.'; k('để trống: số trùng với số nghị định trong lời yêu cầu không tính là được giao', DT.goi(v, 'Soạn đúng thể thức Nghị định 30/2020/NĐ-CP. Khoản 3, mục 5.\n- Trích yếu nội dung: điều chỉnh')[0] == 'Diện tích đất từ … m2 xuống còn … m2. Thời hạn cho thuê đất từ … năm xuống còn … năm.', DT.goi(v, 'Nghị định 30/2020/NĐ-CP'))
    lu = lambda x: DT.goi('Điều 1. X./.\n\nNơi nhận:\n- Như trên;\n' + x + '\n', '- Trích yếu nội dung: x')[0].split('\n')[-2]
    k('để trống: ký hiệu người gõ máy trên dòng Lưu bị bỏ, nơi soạn và số bản giữ nguyên', [lu(x) for x in ('- Lưu: VT, KGVX (2b).vt. 4', '- Lưu: VT, CN. pvc', '- Lưu: VT, NC(2).THH. 4', '- Lưu: VT, KGVX (2b).mam ó')] == ['- Lưu: VT, KGVX (2b).', '- Lưu: VT, CN.', '- Lưu: VT, NC(2).', '- Lưu: VT, KGVX (2b).'], [lu(x) for x in ('- Lưu: VT, KGVX (2b).vt. 4', '- Lưu: VT, CN. pvc')])
    k('để trống: dòng Lưu sạch, hoặc có cột chữ ký bên phải, thì không đổi', all(lu(x) == x for x in ('- Lưu: VT.', '- Lưu: VT, CNN&XD.', '- Lưu: VT, Vụ KTTH (2b).', '- Lưu: VT, VPBVMTNMT (2).', '- Lưu: VT, CNN&XD.            [Họ và tên]')), [lu(x) for x in ('- Lưu: VT, CNN&XD.            [Họ và tên]', '- Lưu: VT, Vụ KTTH (2b).')])
    k('để trống: diện tích, thời hạn được giao thì giữ', DT.goi('Diện tích 2.047 m2, thời hạn thuê đất là 50 năm.', '- Trích yếu nội dung: thuê 2.047 m2 trong 50 năm')[0] == 'Diện tích 2.047 m2, thời hạn thuê đất là 50 năm.')
    v = 'Điều 1. X./.\n\nNơi nhận:\n- [HỌ TÊN] (bản chụp);\n- Lưu: VT.\n   [Họ và tên]\n'; k('phần kết: mục viết thừa sau chữ ký thì bỏ, phụ lục thì giữ', PK.cat_sau_ky(v + '\n\n   3. Kết quả kiểm tra xong.\n') == v and PK.cat_sau_ky(v + '\nPHỤ LỤC\n1. A') == v + '\nPHỤ LỤC\n1. A' and PK.cat_sau_ky(v) == v)
    kn = (q, 'Ủy ban nhân dân xã', '12/QĐ-UBND', '2026-12-24', 'về việc giải quyết khiếu nại của ông [HỌ TÊN] (lần hai)'); bai = 'QUYẾT ĐỊNH\n\nCăn cứ A;\n\nQUYẾT ĐỊNH:\n\nĐiều 1. Chấp thuận khiếu nại.\n\nNơi nhận:\n- Lưu: VT.\n'; co = lambda b: [c['ma'] for c in b['co']]
    k('phần kết: giải quyết khiếu nại mà chưa giao kết quả thì cảnh báo đầu tiên', co(M([bai]).soan_nhap(*kn))[0] == 'ket_qua_may_tu_viet')
    k('phần kết: đã giao kết quả, hoặc việc không phân xử, thì không cảnh báo', 'ket_qua_may_tu_viet' not in co(M([bai]).soan_nhap(*kn, y_chi_dao='Không công nhận nội dung khiếu nại.')) and 'ket_qua_may_tu_viet' not in co(M([bai]).soan_nhap(*vao[:4], 'về việc thành lập Tổ công tác')))
    du = 'QUYẾT ĐỊNH\n\nCăn cứ A;\n\nQUYẾT ĐỊNH:\n\nĐiều 1. X.\n\nNơi nhận:\n- Lưu: VT.\n'; m = M([du]); m.soan_nhap(*vao); k('phần kết: bài đủ thì chỉ sinh một lần', len(m.goi_) == 1)
    ket_khac_(S)


def ket_khac_(S):
    import phan_ket as PK
    muc = lambda n, x: f'{n}. Bộ {x} chủ trì, phối hợp với các cơ quan liên quan khẩn trương rà soát, tháo gỡ khó khăn, vướng mắc theo quy định của pháp luật và chức năng, nhiệm vụ được giao; báo cáo Thủ tướng Chính phủ.'
    mo = 'VĂN PHÒNG CHÍNH PHỦ\n\nTHÔNG BÁO\nKết luận cuộc họp\n\nThủ tướng Chính phủ kết luận như sau:\n\n'; khac = '1. Bộ Y tế bảo đảm đủ thuốc, vật tư cho công tác phòng dịch\ntại các địa phương.'
    t = mo + khac + '\n\n' + muc(2, 'Tài chính') + '\n\n' + muc(3, 'Công Thương') + '\n\n4. Bộ Tư pháp'
    k('dọn đuôi: bỏ tiêu đề trơ và mục gần như chép lại', PK.don_duoi(t) == (t[:t.index('\n\n3. ')], 2), PK.don_duoi(t))
    k('dọn đuôi: có ý chỉ đạo thì không bỏ mục giống nhau, chỉ bỏ chỗ dở', PK.don_duoi(t, False) == (t[:t.index('\n\n4. ')], 1), PK.don_duoi(t, False))
    k('dọn đuôi: chưa có nội dung thì không dọn, báo là trống', PK.don_duoi(mo + '1. Các Bộ trưởng các Bộ: Quốc phòng,\n') == (None, 0))
    k('đoạn: dòng ngắt giữa câu của bản quét vẫn là một đoạn', len(PK.cac_doan(khac)) == 1)
    tb = lambda cq, ty='Kết luận của Thủ tướng', x=khac: PK.khung_ket('Thông báo', cq, ty, x)
    k('câu kết: đúng khung theo loại và cơ quan', (tb('Văn phòng Chính phủ'), tb('Thủ tướng Chính phủ'), tb('Sở Y tế', 'về tiêm chủng'), tb('UBND tỉnh', 'Kết quả chỉ đạo, điều hành tuần 43')) == ('Văn phòng Chính phủ thông báo để', 'Văn phòng Chính phủ thông báo để', 'Sở Y tế thông báo để', 'Trên đây là kết quả chỉ đạo, điều hành'))
    k('câu kết: đã có, hoặc công điện, công văn của Thủ tướng thì không thêm', tb('Văn phòng Chính phủ', x=khac + '\nVăn phòng Chính phủ thông báo để các bộ biết, thực hiện.') is None and PK.khung_ket('Công điện', 'Thủ tướng Chính phủ', 'x', khac) is None and PK.khung_ket('Công văn', 'Thủ tướng Chính phủ', 'x', khac) is None and PK.khung_ket('Công văn', 'Sở Y tế', 'x', khac + '\nĐề nghị các đơn vị triển khai thực hiện.') is None)
    ck = lambda x: PK.cau_ket('Văn phòng Chính phủ thông báo để', x)
    k('câu kết: lấy đúng một câu', ck(' các bộ, cơ quan và\nđịa phương biết, thực hiện./.\n\nNơi nhận:') == 'Văn phòng Chính phủ thông báo để các bộ, cơ quan và địa phương biết, thực hiện./.', ck(' các bộ, cơ quan và\nđịa phương biết, thực hiện./.'))
    k('câu kết: có hạn, có chỗ trống, chưa trọn câu hoặc sang mục khác thì không nhận', not any(map(ck, (' các bộ thực hiện trước ngày 5/3./.', ' đồng chí [Họ và tên] biết./.', ' các bộ, cơ quan', ' các bộ biết\n\n5. Bộ Y tế làm.'))))
    vao = lambda lo='Thông báo', cq='Văn phòng Chính phủ': (lo, cq, '12/TB-VPCP', '2026-12-24', 'Kết luận cuộc họp về phòng dịch')
    class M(S.MaySoan):
        def __init__(self, ra, cach='A'): S.loi.Loi.__init__(self); self.ra, self.goi_, self.cach = list(ra), [], cach
        def _sinh(self, u, n, tien_do=None, tien_to='', chong_chep=False, **kk): self.goi_.append((n, tien_to, chong_chep)); return self.ra.pop(0)
    ket, nn = ' các bộ, cơ quan, địa phương biết, thực hiện./.', '- Như trên;\n- Lưu: VT.\n'; ma = lambda b: [c['ma'] for c in b['co']]
    b = M([t, ket, nn]).soan_nhap(*vao()); v = b['ban_nhap']
    k('soạn thật, cách A: hết chỗ dở, có câu kết, một Nơi nhận', '4. Bộ Tư pháp' not in v and 'thông báo để các bộ, cơ quan, địa phương biết, thực hiện./.\n\nNơi nhận:' in v and v.count('Nơi nhận:') == 1 and './/' not in v and 'da_don_duoi' in ma(b), v[-400:])
    k('thông báo kết luận mà chưa giao nội dung thì cảnh báo đầu tiên', ma(b)[0] == 'ket_qua_may_tu_viet' and 'ket_qua_may_tu_viet' not in ma(M([t, ket, nn]).soan_nhap(*vao(), y_chi_dao='Bộ Y tế bảo đảm đủ thuốc.')))
    m = M([t, '3. Bộ Công an bảo đảm trật tự tại các khu cách ly trên địa bàn.\n', ket, nn], 'B'); b = m.soan_nhap(*vao()); k('soạn thật, cách B: viết tiếp thân bài có cấm chép rồi mới tới câu kết', b['ban_nhap'].find('3. Bộ Công an') < b['ban_nhap'].find('thông báo để các bộ') and 'da_viet_tiep_than' in ma(b) and [x[2] for x in m.goi_] == [False, True, False, False], b['ban_nhap'][-500:])
    y = 'Giao Bộ Công an báo cáo trước ngày 15/01/2027.'; m = M([t, '4. Bộ Công an báo cáo kết quả trước ngày 15/01/2027.\n', ket, nn]); b = m.soan_nhap(*vao(), y_chi_dao=y); k('có ý chỉ đạo còn sót thì viết tiếp để bù', '15/01/2027' in b['ban_nhap'] and len(m.goi_) == 4, b['ban_nhap'][-500:])
    m = M([t, '4. Bộ Xây dựng tiếp tục thực hiện nhiệm vụ đã giao từ trước tới nay.\n', ket, nn]); b = m.soan_nhap(*vao(), y_chi_dao=y); k('viết tiếp mà không bù được ý sót thì bỏ phần viết tiếp', 'Bộ Xây dựng' not in b['ban_nhap'] and bool(b['chua_dua_vao']))
    b = M([mo + '1. Các Bộ trưởng các Bộ: Quốc phòng,\n', '', nn]).soan_nhap(*vao()); k('bài chưa có nội dung mà viết không ra thì báo không dùng được', 'bai_chua_co_noi_dung' in ma(b))
    b = M([mo + khac + '\n\n' + muc(2, 'Công an').replace('.', ';')[:-1] + ';\n', ' các bộ biết 5 việc.', nn]).soan_nhap(*vao()); k('câu kết mô hình viết không đạt thì dùng câu viết sẵn', 'Văn phòng Chính phủ thông báo để các cơ quan, đơn vị liên quan biết, thực hiện./.\n\nNơi nhận:' in b['ban_nhap'], b['ban_nhap'][-300:])
    m = M([t, nn]); b = m.soan_nhap('Thông báo', 'UBND tỉnh Thái Bình', '12/TB-UBND', '2026-12-24', 'Kết quả chỉ đạo, điều hành từ ngày 14/12/2026 đến ngày 20/12/2026 của Ủy ban nhân dân tỉnh'); k('thông báo kết quả điều hành: câu kết nhắc đúng trích yếu, không hỏi mô hình', 'Trên đây là kết quả chỉ đạo, điều hành từ ngày 14/12/2026 đến ngày 20/12/2026 của Ủy ban nhân dân tỉnh. UBND tỉnh Thái Bình trân trọng thông báo./.' in b['ban_nhap'] and len(m.goi_) == 2, b['ban_nhap'][-500:])
    du = mo + muc(1, 'Tài chính') + '\n\n' + muc(2, 'Công Thương') + '\n\nVăn phòng Chính phủ thông báo để các bộ biết./.\n\nNơi nhận:\n- Lưu: VT.\n'; b = M([du]).soan_nhap(*vao()); k('bài đủ mà có hai mục giống nhau thì báo, không tự bỏ', 'muc_giong_nhau' in ma(b) and 'Công Thương' in b['ban_nhap'] and 'muc_giong_nhau' not in ma(M([mo + khac + '\n\nNơi nhận:\n- Lưu: VT.\n']).soan_nhap(*vao())))
    m = M(['VĂN BẢN\n\nĐề nghị thực hiện./.\n\nNơi nhận:\n- Lưu: VT.\n']); m.soan_nhap(*vao()); k('bài đủ thì chỉ sinh một lần, không đổi gì', len(m.goi_) == 1)
    import chinh_ta as CT
    k('chính tả: sửa lỗi quét, giữ chữ hoa và dòng', CT.sua('Đây mạnh cải cách; vượt thâm\nquyền; QUYÉT ĐỊNH; tại cuộc hợp, Nghị định sô 30; TGĐÐ Cổng')[0] == 'Đẩy mạnh cải cách; vượt thẩm\nquyền; QUYẾT ĐỊNH; tại cuộc họp, Nghị định số 30; TGĐ Cổng', CT.sua('Đây mạnh cải cách; vượt thâm\nquyền; QUYÉT ĐỊNH; tại cuộc hợp, Nghị định sô 30; TGĐÐ Cổng'))
    dg = 'phổ biến pháp luật; nguyên nhân dẫn đến; tài chính phù hợp; quần đảo tạo điều kiện; tài sản sang tên; cuộc hợp tác; kỳ hợp đồng; điều chỉnh phù hợp; liên hệ thông tin; dùng khác phục vụ; vịnh Vân Phong; quần đảo Trường Sa, quần đảo Hoàng Sa; chỉ tiết kiệm; khu kinh tế trên đảo tạo việc làm'; k('chính tả: chữ đúng thì không đụng, kể cả tên biển đảo', CT.sua(dg) == (dg, []), CT.sua(dg))
    k('chính tả: cụm có trong đề thì để nguyên', CT.sua('ông Đâu Tư dự', 'mời ông Đâu Tư')[1] == [])
    b = M([t.replace('khẩn trương', 'đây mạnh'), ket, nn]).soan_nhap(*vao()); k('soạn thật: chính tả được sửa và báo cho người soạn', 'đẩy mạnh' in b['ban_nhap'] and 'đây mạnh' not in b['ban_nhap'] and ('đây mạnh', 'đẩy mạnh') in b['da_sua_chinh_ta'] and 'đây mạnh' in b['ban_nhap_tho'], b.get('da_sua_chinh_ta'))
    import do_phu as DP
    yc = 'Vụ CN soạn thông báo. Trình BT ký.\n- Họp 27/5/2026 tại trụ sở CP.\n- BXD chủ trì làm rõ tính hợp pháp của bãi xe; báo cáo TTg trước 15/9/2026.\n- UBND các tỉnh, TP: rà bãi xe dưới gầm cầu; báo BXD để tổng hợp báo cáo TTg trước 30/9/2026.\n- BYT: phương án tiêm trẻ 5–11 tuổi trước 10/12.\n- Theo QĐ 374/QĐ-TTg ngày 17/3/2024.'
    bb = 'VPCP\nHà Nội, ngày 30 tháng 5 năm 2026\n\nNgày … tháng … năm …, tại trụ sở Chính phủ, Thủ tướng chủ trì cuộc họp.\n\n1. Bộ trưởng Bộ Xây dựng chủ trì, phối hợp với Ủy ban nhân dân thành phố Hà Nội làm rõ tính hợp pháp của bãi xe;\nbáo cáo Thủ tướng Chính phủ trước ngày … tháng … năm ….\n\n2. Chủ tịch Ủy ban nhân dân các tỉnh, thành phố\n\na) Rà soát bãi xe dưới gầm cầu.\n\nb) Báo cáo Bộ Xây dựng để tổng hợp báo cáo Thủ tướng Chính phủ trước ngày …/…/….\n\n3. Bộ Y tế: phương án tiêm cho trẻ từ 5 đến 11 tuổi trước ngày … tháng … năm …; theo Quyết định số 374/QĐ-TTg ngày … tháng … năm … của Thủ tướng Chính phủ.\n'
    x, da = DP.dien_han(yc, bb)
    k('hạn đã giao: điền đúng đơn vị, đúng kiểu viết, không tự thêm năm', all(z in x for z in ('Ngày 27 tháng 5 năm 2026, tại trụ sở', 'trước ngày 15 tháng 9 năm 2026.', 'trước ngày 30/09/2026.', 'trước ngày 10/12;', '374/QĐ-TTg ngày 17 tháng 3 năm 2024 của')) and len(da) == 5 and '…' not in x, x)
    bs = bb.replace('1. Bộ trưởng Bộ Xây dựng', '1. Bộ trưởng Bộ Công an').replace('\n\n2. Chủ tịch Ủy ban nhân dân các tỉnh, thành phố', '\n\n2. Bộ trưởng Bộ Quốc phòng'); x2, _ = DP.dien_han(yc, bs); k('hạn đã giao: mục của đơn vị khác thì để trống, không đoán', '15 tháng 9' not in x2 and '30/09' not in x2, x2)
    k('hạn đã giao: bài không có chỗ trống thì không đổi', DP.dien_han(yc, x) == (x, []))
    th = DP.thieu(yc, bb.split('\n\n2. ')[0]); k('đối chiếu yêu cầu: chỉ ra đúng ý chưa có và hạn còn thiếu', any(z['mat'] and z['y'].startswith('BYT') for z in th) and any('15/9/2026' in z['du_kien'] for z in th) and not any('soạn thông báo' in z['y'] for z in th), th)
    yk = '- Ý kiến TTg: giao hai Bộ Tài nguyên và Môi trường, Nông nghiệp và Phát triển nông thôn nghiên cứu nội dung này khi thực hiện chức năng quản lý nhà nước của mình.'; bk = 'Bài báo nêu biến đổi khí hậu làm mất 6% GDP.\n\nVăn phòng Chính phủ thông báo để hai Bộ Tài nguyên và Môi trường, Nông nghiệp và Phát triển nông thôn biết, thực hiện./.\n'
    k('đối chiếu yêu cầu: tên cơ quan ở câu kết không được tính là đã có việc', len(DP.thieu(yk, bk)) == 1 and DP.thieu(yk, bk.replace('GDP.', 'GDP. Giao hai Bộ nghiên cứu nội dung này khi thực hiện chức năng quản lý.')) == [], DP.thieu(yk, bk))
    k('đối chiếu yêu cầu: bài đủ thì không báo', DP.thieu(yc, x) == [], DP.thieu(yc, x))
    b = M([mo + '1. Bộ Công an báo cáo kết quả rà soát trước ngày … tháng … năm ….\n\nVăn phòng Chính phủ thông báo để các bộ biết./.\n\nNơi nhận:\n- Lưu: VT.\n']).soan_nhap(*vao(), y_chi_dao='- BCA: báo cáo kết quả rà soát trước 15/01/2027.\n- BYT: bảo đảm đủ giường bệnh, máy thở cho tuyến huyện.'); k('soạn thật: điền lại hạn, liệt kê ý còn thiếu', 'trước ngày 15 tháng 01 năm 2027' in b['ban_nhap'] and len(b['da_dien_han']) == 1 and [z['y'][:8] for z in b['chua_dua_vao']] == ['Bộ Y tế:'], (b['da_dien_han'], b['chua_dua_vao']))
    import chuan_yeu_cau as CY
    r = CY.chuan('Vụ NC soạn gấp công điện về vụ cháy, gửi BT Công an và CT UBND TP Hà Nội. PTTg Thường trực Nguyễn Hòa Bình ký.\n- 02 người tử vong.\n- BCA chỉ đạo CA Hà Nội điều tra; BXD, BCT báo cáo TTg trước 15/9/2025.\n- Theo NQ 128/NQ-CP ngày 11/10/2021, TT 02/2017 của VPCP.\n- Xin ý kiến BCT trước 10/12.\n- dự: lãnh đạo GTVT, CT, TP, TC.\n- Báo cáo TTg và PTTg Lê Văn Thành; đồng gửi Vụ TCCV.', 'Công điện')
    k('chuẩn hóa yêu cầu: tách câu dặn, lấy đúng người ký và nơi gửi', r['ky'] == {'chuc': 'PTTg Thường trực', 'ten': 'Nguyễn Hòa Bình'} and 'soạn gấp' not in r['y'] and r['y'].startswith('- Kính gửi: Bộ trưởng Bộ Công an và Chủ tịch Ủy ban nhân dân thành phố Hà Nội.'), r)
    k('chuẩn hóa yêu cầu: mở chữ viết tắt, số hiệu giữ nguyên', all(x in r['y'] for x in ('Bộ Công an chỉ đạo Công an Hà Nội điều tra; Bộ Xây dựng, Bộ Công Thương báo cáo Thủ tướng Chính phủ trước 15/9/2025', 'Nghị quyết số 128/NQ-CP ngày 11/10/2021, Thông tư số 02/2017 của Văn phòng Chính phủ', 'lãnh đạo các Bộ: Giao thông vận tải, Công Thương, Tư pháp, Tài chính')), r['y'])
    k('chuẩn hóa yêu cầu: chữ hai nghĩa thì giữ và hỏi lại', 'Xin ý kiến BCT trước 10/12' in r['y'] and 'BCT' in r['chua_ro'], r)
    k('chuẩn hóa yêu cầu: dặn nơi nhận không lẫn vào việc phải làm', 'Lê Văn Thành' not in r['y'] and r['noi_nhan'][0].endswith('Lê Văn Thành (để b/c)') and len(r['noi_nhan']) == 2, r['noi_nhan'])
    k('chuẩn hóa yêu cầu: yêu cầu viết đủ chữ thì không đổi', CY.chuan('- Bộ Y tế bảo đảm đủ thuốc trước ngày 10/12/2026.\n- Quần đảo Hoàng Sa, quần đảo Trường Sa là của Việt Nam.')['y'] == '- Bộ Y tế bảo đảm đủ thuốc trước ngày 10/12/2026.\n- Quần đảo Hoàng Sa, quần đảo Trường Sa là của Việt Nam.')
    kb = 'Điều 1. X./.\n\nNơi nhận:\n- Như trên;\n- Thủ tướng, PTTg [Họ và tên] (để b/c);\n- Lưu: VT.\n\nKT. THỦ TƯỚNG\nPHÓ CHỦ NHIỆM\n\n[Họ và tên]\n'
    k('khối ký: cặp chức danh vô lý được sửa, không có người ký thì không điền tên', CY.khoi_ky(kb)[0].endswith('KT. THỦ TƯỚNG\nPHÓ THỦ TƯỚNG\n\n[Họ và tên]\n') and CY.khoi_ky(kb.replace('PHÓ CHỦ NHIỆM', 'PHÓ THỦ TƯỚNG'))[1] == '', CY.khoi_ky(kb))
    k('khối ký: theo lời dặn', CY.khoi_ky(kb, {'chuc': 'PCN', 'ten': 'Nguyễn Sỹ Hiệp'})[0].endswith('KT. BỘ TRƯỞNG, CHỦ NHIỆM\nPHÓ CHỦ NHIỆM\n\nNguyễn Sỹ Hiệp\n'), CY.khoi_ky(kb, {'chuc': 'PCN', 'ten': 'Nguyễn Sỹ Hiệp'}))
    x, th = CY.them_noi_nhan(kb, r['noi_nhan']); k('nơi nhận: thay đúng tên người nhận báo cáo, thêm nơi được dặn', 'Phó Thủ tướng Chính phủ Lê Văn Thành (để b/c);' in x and 'PTTg [Họ và tên]' not in x and '- Vụ TCCV;' in x and CY.them_noi_nhan(x, r['noi_nhan'])[1] == [], x)
    import su_viec as SV
    ty = 'Kết luận của Phó Thủ tướng Chính phủ Vũ Đức Đam, Trưởng Ban Chỉ đạo tại cuộc họp trực tuyến với tỉnh Bắc Ninh'; yh = '- Họp 27/5/2026 tại trụ sở Chính phủ; dự: Bộ trưởng Bộ Y tế, Viettel.\n- Bắc Ninh: xử lý mạnh ổ dịch.'
    bh = 'VĂN PHÒNG CHÍNH PHỦ\n\nTHÔNG BÁO\n' + ty + '\n\nNgày 28 tháng 5 năm 2026, Phó Thủ tướng họp. Tham dự có Bộ Y tế, Bộ Ngoại giao, Ngân hàng Nhà nước. Sau khi nghe báo cáo, Phó Thủ tướng kết luận như sau:\n\n1. Họp 27/5/2026 tại trụ sở Chính phủ; dự: Bộ trưởng Bộ Y tế.\n\n2. Bắc Ninh: xử lý mạnh ổ dịch.\n\n3. Các bộ thực hiện.\n\nNơi nhận:\n- Lưu: VT.\n'
    x, md = SV.mo_dau_hop(bh, 'Thông báo', ty, yh)
    k('sự việc: mở đầu cuộc họp đúng ngày, nơi, người dự theo đề; bỏ cơ quan mô hình thêm', 'Ngày 27 tháng 5 năm 2026, tại trụ sở Chính phủ, Phó Thủ tướng Chính phủ Vũ Đức Đam, Trưởng Ban Chỉ đạo đã chủ trì cuộc họp trực tuyến với tỉnh Bắc Ninh. Dự họp có: Bộ trưởng Bộ Y tế, Viettel.' in x and 'Ngoại giao' not in x and '1. Bắc Ninh: xử lý' in x and '2. Các bộ thực hiện' in x and 'Họp 27/5' not in x, x)
    k('sự việc: đề không có yêu cầu, hoặc không phải kết luận cuộc họp, thì không đụng', SV.mo_dau_hop(bh, 'Thông báo', ty, '') == (bh, '') and SV.mo_dau_hop(bh, 'Thông báo', 'Kết quả trúng thưởng', yh) == (bh, ''))
    bc = 'Kính gửi: Bộ Giao thông vận tải.\n\nXét báo cáo, Phó Thủ tướng [Họ và tên] có ý kiến như sau:\n\n1. Kiểm điểm.\n\nNơi nhận:\n'
    k('sự việc: đúng người cho ý kiến', 'Xét báo cáo, Thủ tướng Chính phủ Phạm Minh Chính có ý kiến như sau:' in SV.nguoi_cho_y_kien(bc, 'Công văn', '- Thủ tướng Chính phủ Phạm Minh Chính đã có ý kiến.')[0], SV.nguoi_cho_y_kien(bc, 'Công văn', '- Thủ tướng Chính phủ Phạm Minh Chính đã có ý kiến.'))
    k('sự việc: đề nhắc hai người thì không đoán', SV.nguoi_cho_y_kien(bc, 'Công văn', '- Thủ tướng Chính phủ Phạm Minh Chính đã có ý kiến.\n- Phó Thủ tướng Chính phủ Trần Hồng Hà chỉ đạo Bộ.')[1] == '')
    k('số hiệu đã giao: điền khi chỉ có một văn bản đuôi đó', SV.dien_so_hieu('- Theo Quyết định số 374/QĐ-TTg ngày 17/3/2024.', 'Theo Quyết định số …/QĐ-TTg ngày … tháng … năm … của Thủ tướng.')[0] == 'Theo Quyết định số 374/QĐ-TTg ngày 17 tháng 3 năm 2024 của Thủ tướng.' and SV.dien_so_hieu('- Quyết định số 374/QĐ-TTg; Quyết định số 12/QĐ-TTg.', 'Quyết định số …/QĐ-TTg.')[1] == [])
    yb = '- 02 TTHC (STT 10, 11 Mục IX) tại Quyết định số 1839/QĐ-UBND ngày 09/6/2021;\n- 02 TTHC (STT 02, 03 Phụ lục I) tại Quyết định số 3125/QĐ-UBND ngày 10/12/2024.'; r = SV.dien_so_hieu(yb, '- 02 TTHC (STT 10, 11 Mục IX) tại Quyết định số …/QĐ-UBND ngày … tháng … năm …;\n- 02 TTHC (STT 02, 03 Phụ lục I) tại Quyết định số …/QĐ-UBND ngày …/…/…;\nCăn cứ Quyết định số …/QĐ-UBND ngày …/…/… của tỉnh.')
    k('số hiệu đã giao: nhiều văn bản cùng đuôi thì điền theo đúng câu, chỗ khác để trống', '1839/QĐ-UBND ngày 09 tháng 6 năm 2021;' in r[0] and '3125/QĐ-UBND ngày 10/12/2024;' in r[0] and 'Căn cứ Quyết định số …/QĐ-UBND ngày …/…/… của' in r[0], r)
    ct = SV.cau_tu_them('CÔNG ĐIỆN\nVề vụ cháy\n\nCháy làm 02 người tử vong. Phó Thủ tướng gửi lời chia buồn tới gia đình; đồng thời thăm hỏi các nạn nhân bị thương có mặt tại hiện trường.\n\nSáng nay, Thủ tướng Chính phủ đi kiểm tra công trường thi công, có ý kiến chỉ đạo như sau:\n\n1. Hà Nội hỗ trợ gia đình ổn định chỗ ở.\n\nNơi nhận:\n', 'vụ cháy 02 người trong một gia đình tử vong Phó Thủ tướng gửi lời chia buồn tới gia đình Hà Nội hỗ trợ gia đình ổn định chỗ ở')
    k('câu tự thêm: bắt chuyện máy tự kể, không bắt câu theo đề', len(ct) == 2 and all(z['su_viec'] for z in ct) and any('bị thương' in z['cau'] for z in ct) and any('đi kiểm tra' in z['cau'] for z in ct), ct)
    cc = 'Điều 1.\n\nBộ Y tế phối hợp với các địa phương rà soát lại năng lực y tế cơ sở để đáp ứng yêu cầu phòng dịch.\n\n2. Bắc Ninh làm. Bộ Y tế phối hợp với các địa phương rà soát lại năng lực y tế cơ sở để đáp ứng yêu cầu phòng dịch.\n\nNơi nhận:\n'; k('câu chép y nguyên thì bỏ lần sau', SV.bo_cau_chep(cc)[0].count('rà soát lại năng lực') == 1 and '2. Bắc Ninh làm.' in SV.bo_cau_chep(cc)[0] and SV.bo_cau_chep(bh) == (bh, []), SV.bo_cau_chep(cc))
    qd = 'Căn cứ Luật Đất đai;\n\nCăn cứ Quyết định số 12/QĐ-UBND ngày 01/02/2026;\n\nQUYẾT ĐỊNH:\n\nĐiều 1. Giao đất.\n\nĐiều 2. Quyết định này có hiệu lực thi hành kể từ ngày ký ban hành.\n\nNơi nhận:\n'
    yq = '- Tờ trình 109/TTr-SKHCN ngày 18/5/2026.\n- Hồ sơ: Quyết định số 12/QĐ-UBND ngày 01/2/2026; kết luận thanh tra 65/KL-TTR ngày 20/11/2025.\n- Hiệu lực từ 25/5/2026.'; r, cs = SV.them_can_cu(qd, 'Quyết định', yq, 'theo Tờ trình Sở KH&CN.')
    k('quyết định: căn cứ, tờ trình đã giao mà bài thiếu thì thêm, có rồi thì thôi', r.count('12/QĐ-UBND') == 1 and 'Căn cứ Kết luận thanh tra số 65/KL-TTR ngày 20 tháng 11 năm 2025;' in r and r.find('Theo đề nghị của Sở KH&CN tại Tờ trình số 109/TTr-SKHCN ngày 18 tháng 5 năm 2026.') < r.find('QUYẾT ĐỊNH:') and len(cs) == 2, (cs, r))
    qx = qd.replace('QUYẾT ĐỊNH:', 'Xét đề nghị của Công ty A, UBND tỉnh quyết định:'); r = SV.them_can_cu(qx, 'Quyết định', yq)[0]; k('quyết định: câu "… quyết định:" vẫn đứng sát Điều 1', 0 < r.find('Theo đề nghị') < r.find('Xét đề nghị') and 'quyết định:\n\nĐiều 1.' in r, r)
    k('quyết định: hiệu lực đúng ngày đã giao; đề ghi "từ ngày ký" thì giữ', 'kể từ ngày 25 tháng 5 năm 2026.' in SV.dung_hieu_luc(qd, yq)[0] and 'từ ngày 01 tháng 7 năm 2027.' in SV.dung_hieu_luc(qd, '- Hiệu lực ghi theo tờ trình: từ 01/7/2027.')[0] and SV.dung_hieu_luc(qd, '- Hiệu lực từ ngày ký.') == (qd, ''), SV.dung_hieu_luc(qd, yq))
    kn = 'Điều 1. Giao UBND phường Phổ Yên.\n\nChánh Văn phòng UBND thành phố Phổ Yên chịu trách nhiệm thi hành.\n\nNơi nhận:\n- Chủ tịch, các PCT UBND thành phố Phổ Yên;\n- Lãnh đạo VP UBND tỉnh Thái Nguyên;\n'; r, vp = SV.dung_van_phong_minh(kn, 'Quyết định (cá biệt)', 'UBND tỉnh Thái Nguyên')
    k('quyết định của tỉnh không ghi Văn phòng của UBND nơi khác', 'Chánh Văn phòng UBND tỉnh Thái Nguyên chịu' in r and 'các PCT UBND tỉnh Thái Nguyên;' in r and 'UBND phường Phổ Yên.' in r and len(vp) == 2 and SV.dung_van_phong_minh(kn, 'Quyết định', 'UBND')[1] == [], (vp, r))
    th = DP.thieu('- (1) Đúng Điều 26 QĐ 31/2014/QĐ-UBND: không có căn cứ.', 'Điều 1. Công nhận một phần khiếu nại đúng theo Điều 26 của quyết định, có căn cứ.\n\nNơi nhận:\n')
    k('đối chiếu: kết luận "không có căn cứ" và số hiệu bị rơi thì báo', th and '31/2014/QĐ-UBND' in th[0]['du_kien'] and any('không có căn cứ' in z for z in th[0]['du_kien']) and DP.thieu('- (1) không có căn cứ.', 'Khiếu nại về quy trình là không có cơ sở.\n\nNơi nhận:\n', 0) == [], th)
    g1 = lambda t: CY.mo_viet_tat(t)
    k('viết tắt: ĐKKD theo ngữ cảnh, không rõ thì hỏi lại', 'điều kiện kinh doanh' in g1('- CP ban hành các NQ cắt giảm, phân cấp TTHC, ĐKKD.') and 'đăng ký kinh doanh' in g1('- Kiểm tra giấy ĐKKD của hộ.') and 'ĐKKD' in g1('- Rà soát ĐKKD.') and 'ĐKKD' in CY.chuan('- Rà soát ĐKKD.')['chua_ro'])
    k('viết tắt: PTTg TT là Phó Thủ tướng Thường trực', 'Phó Thủ tướng Thường trực Chính phủ Nguyễn Hòa Bình' in g1('- Giao PTTg TT Nguyễn Hòa Bình chỉ đạo.'), g1('- Giao PTTg TT Nguyễn Hòa Bình chỉ đạo.'))
    k('lời dặn "(kèm bản chụp)" không vào bài', 'bản chụp' not in CY.chuan('- YT ban hành văn bản theo Báo cáo 312 (kèm bản chụp).')['y'])
    k('nơi nhận: đã ở "Kính gửi" thì không thêm lần nữa', CY.them_noi_nhan('Kính gửi: Bộ Y tế.\n\nThân.\n\nNơi nhận:\n- Như trên;\n- Lưu: VT.\n', ['Bộ Y tế'])[1] == [] and CY.them_noi_nhan('Kính gửi: Bộ Y tế.\n\nThân.\n\nNơi nhận:\n- Như trên;\n- Lưu: VT.\n', ['Bộ Tư pháp'])[1] == ['Bộ Tư pháp'])
    ys = '- Đo đạc khoảng 6.303 ha, kiểm đếm 93%; trên 60 xã có dịch.'; sl = DP.so_lech(ys, 'Đã giải phóng mặt bằng được 93%.\n\nNơi nhận:\n')
    k('số liệu: đúng con số mà sai việc thì báo, đúng việc thì không', len(sl) == 1 and 'kiểm đếm 93%' in sl[0][0] and DP.so_lech(ys, 'Đến nay đã kiểm đếm được 93% diện tích.\n\nNơi nhận:\n') == [], sl)
    k('số liệu: trả lại chữ "trên", "khoảng"', DP.giu_muc(ys, 'Dịch ở 60 xã.\n\nNơi nhận:\n')[0].startswith('Dịch ở trên 60 xã.') and DP.giu_muc(ys, 'Dịch ở hơn 60 xã.\n\nNơi nhận:\n')[1] == [], DP.giu_muc(ys, 'Dịch ở 60 xã.\n\nNơi nhận:\n'))
    nt = 'Thân.\n\nNơi nhận:\n- UBND các tỉnh, thành phố: Hà Tĩnh, Tây Ninh, Bình Phước, Đắk Lắk;\n- Lưu: VT.\n'
    k('nơi nhận: tỉnh máy tự đoán thì đổi thành có liên quan', '- UBND các tỉnh, thành phố có liên quan;' in SV.noi_nhan_tinh(nt, 'dự án qua 12 tỉnh')[0] and SV.noi_nhan_tinh(nt, 'Hà Tĩnh, Tây Ninh, Bình Phước')[1] == [], SV.noi_nhan_tinh(nt, ''))
    k('nơi nhận: văn bản UBND không có dòng Trợ lý Thủ tướng', 'Trợ lý' not in SV.nn_vpcp_trong_ubnd('A.\n\nNơi nhận:\n- UBND tỉnh: BTCN, các PCN, Trợ lý TTg;\n- Lưu: VT.\n', 'UBND tỉnh A')[0])
    k('hạn theo tháng máy tự đặt thì để trống', SV.han_thang_tu_them('Ban hành trong tháng 10 năm 2024; xong trước tháng 12 năm 2024.', 'xong tháng 12/2024')[0] == 'Ban hành trong tháng … năm …; xong trước tháng 12 năm 2024.', SV.han_thang_tu_them('Ban hành trong tháng 10 năm 2024; xong trước tháng 12 năm 2024.', 'xong tháng 12/2024'))
    hy = 'Thực hiện chỉ đạo của Bộ Chính trị, Thủ tướng Chính phủ yêu cầu:\n\nNgày 29/8/2025 Chính phủ ra nghị quyết.\n\nThủ tướng Chính phủ yêu cầu:\n\n1. Làm.\n'; k('hai câu "yêu cầu:" thì nối câu đầu vào bối cảnh', SV.hai_yeu_cau(hy)[0].startswith('Thực hiện chỉ đạo của Bộ Chính trị, ngày 29/8/2025 Chính phủ') and SV.hai_yeu_cau(hy)[0].count('yêu cầu:') == 1, SV.hai_yeu_cau(hy))
    k('số hiệu gọi tắt "QĐ 1867" thì điền số, không điền ngày', '1867/QĐ-TTg của' in SV.dien_so_hieu('- TTg ra Quyết định số 1867/QĐ-TTg bổ sung tiền.\n- Các tỉnh triển khai ngay theo Nghị quyết 263 và Quyết định 1867.', 'Chính phủ có Quyết định số 1867/QĐ-TTg bổ sung tiền. Các tỉnh triển khai ngay theo Nghị quyết 263 và Quyết định số …/QĐ-TTg của Thủ tướng.')[0])
    yh2 = '- Bộ Xây dựng chủ trì, Bộ Tài chính phối hợp.\n- Báo cáo Thủ tướng Chính phủ kết quả thực hiện trước ngày 15/01/2025.'; bh2 = lambda dv: f'1. Giao Bộ Xây dựng rà soát.\n\n3. Giao {dv} chủ trì kiểm tra; báo cáo Thủ tướng Chính phủ kết quả thực hiện trước ngày … tháng … năm ….\n\nNơi nhận:\n'
    k('hạn chung của việc Bộ Xây dựng chủ trì không điền vào mục giao Bộ Tài chính', DP.dien_han(yh2, bh2('Bộ Tài chính'))[1] == [] and len(DP.dien_han(yh2, bh2('Bộ Xây dựng'))[1]) == 1, (DP.dien_han(yh2, bh2('Bộ Tài chính')), DP.dien_han(yh2, bh2('Bộ Xây dựng'))))
    k('lời tự nhắc mô hình chép vào thân bài thì bỏ', 'bản chụp' not in M([mo + '1. Nam Bộ 1.000 MW (số đọc từ bản chụp, đối chiếu quyết định 262).\n\nVăn phòng Chính phủ thông báo để các bộ biết./.\n\nNơi nhận:\n- Như trên;\n- Lưu: VT.\n\nKT. BỘ TRƯỞNG, CHỦ NHIỆM\nPHÓ CHỦ NHIỆM\n\n[Họ và tên]\n']).soan_nhap(*vao(), y_chi_dao='- Nam Bộ 1.000 MW.')['ban_nhap'])
    vk = 'UBND\n\nCăn cứ Luật Đất đai ngày …/…/…;\n\nCăn cứ Quyết định số …/QĐ-BTC ngày … tháng … năm … của Bộ trưởng Bộ Tài chính về việc A;\n\nCăn cứ Tờ trình số …/TTr-SNN ngày … của Sở; Tờ trình số 2833/TTr-SNNMT ngày 27/3/2026 của Sở;\n\nĐiều 1. Làm theo đúng chỉ đạo của Chính phủ tại Nghị quyết số …/NQ-CP ngày … tháng … năm …, ban hành kèm theo Quyết định số …/QĐ-UBND ngày …/…/… của tỉnh; đẩy nhanh theo Nghị quyết số …/NQ-CP ngày …/…/… của Chính phủ.\n\nNơi nhận:\n'
    r, vb = SV.bo_van_ban_tu_dan(vk, '- Tờ trình 2833/TTr-SNNMT ngày 27/3/2026.')
    k('văn bản không số đề không giao: bỏ, giữ luật, giữ tờ trình có số, không cụt câu', 'QĐ-BTC' not in r and 'Căn cứ Tờ trình số 2833/TTr-SNNMT' in r and 'Căn cứ Luật Đất đai' in r and 'chỉ đạo của Chính phủ, ban hành kèm theo Quyết định số …/QĐ-UBND' in r and 'đẩy nhanh.' in r and len(vb) == 4, (vb, r))
    k('văn bản không số: đề còn văn bản cùng đuôi chưa vào bài thì để cán bộ điền', 'NQ-CP' in SV.bo_van_ban_tu_dan(vk, '- Theo Nghị quyết 128/NQ-CP.')[0])
    k('căn cứ không số nhưng ngày có trong đề ("QĐ 1300 (28/4/2021)") thì giữ', 'QĐ-UBND ngày 28/4/2021' in SV.bo_van_ban_tu_dan('UBND\n\nCăn cứ Quyết định số …/QĐ-UBND ngày 28/4/2021 của tỉnh về việc A;\n\nĐiều 1. B.\n\nNơi nhận:\n', '- QĐ của tỉnh: 1300 (28/4/2021) kết quả chọn nhà đầu tư.')[0])
    k('đối chiếu: dặn nơi nhận và "không nêu hạn" không phải ý của bài', DP.cac_y('- Nơi nhận: PTTg Phạm Bình Minh; UBND tỉnh Thái Bình, Bình Định; Hội đồng Di sản quốc gia.\n- PTTg không nêu hạn cụ thể.\n- Bộ Y tế báo cáo kết quả tiêm chủng cả nước.') == ['Bộ Y tế báo cáo kết quả tiêm chủng cả nước'], DP.cac_y('- Nơi nhận: PTTg Phạm Bình Minh; UBND tỉnh Thái Bình, Bình Định; Hội đồng Di sản quốc gia.\n- PTTg không nêu hạn cụ thể.\n- Bộ Y tế báo cáo kết quả tiêm chủng cả nước.'))
    ck = 'Điều 3. Quyết định này có hiệu lực kể từ ngày ký.\n\nChánh Văn phòng UBND;\nPhó Chủ tịch Thường trực;\n\n[Họ và tên]\n\nNơi nhận:\n- Như Điều 3;\n\nKT. CHỦ TỊCH\nPHÓ CHỦ TỊCH\n\n[Họ và tên]\n'; r = SV.bo_chu_ky_tren(ck)
    k('khối ký viết hai lần: bỏ phần trên Nơi nhận', r[0].startswith('Điều 3. Quyết định này có hiệu lực kể từ ngày ký./.\n\nNơi nhận:') and r[0].count('[Họ và tên]') == 1 and SV.bo_chu_ky_tren('Điều 3. Chánh Văn phòng, Giám đốc Sở A chịu trách nhiệm thi hành./.\n\nNơi nhận:\n- A;\n\nCHỦ TỊCH\n')[1] == [], r)
    kr = 'Ngày …, Thủ tướng đã chủ trì cuộc họp. Tham dự có Bộ Y tế.\n\nVăn phòng Chính phủ thông báo để các Bộ biết, thực hiện./.\n\nNơi nhận:\n'
    k('thông báo kết luận không có kết luận nào: báo chưa có nội dung', SV.ket_luan_rong(kr, 'Thông báo', 'Kết luận của Thủ tướng tại cuộc họp') and not SV.ket_luan_rong(kr, 'Thông báo', 'Lịch cắt nước') and not SV.ket_luan_rong('A kết luận như sau:\n\n1. ' + 'Bộ Y tế chủ trì làm rõ việc cung ứng vắc xin ' * 4 + '.\n\nNơi nhận:\n', 'Thông báo', 'Kết luận của A'))
    import viet_lai as VL
    c = CY.chuan('Vụ CN làm công văn trả lời BGTVT theo ý kiến TTg Nguyễn Xuân Phúc. Trình PCN Nguyễn Cao Lục ký.\n- TTg: giao Bộ đứng ra tổ chức. Không kèm hạn, không giao thêm bộ nào.\n- Đồng gửi TTg, PTTg Trịnh Đình Dũng.', 'Công văn')
    k('bút phê kiểu mới: "Vụ CN làm công văn … Trình … ký" là câu dặn', 'làm công văn' not in c['y'] and 'ký' not in c['y'] and c['ky'] == {'chuc': 'PCN', 'ten': 'Nguyễn Cao Lục'} and c['y'].startswith('- Kính gửi: Bộ Giao thông vận tải.') and 'Không kèm hạn' not in c['y'] and c['noi_nhan'] == ['Thủ tướng Chính phủ, Phó Thủ tướng Chính phủ Trịnh Đình Dũng (để b/c)'], c)
    k('gửi ai: cắt đúng chỗ, bỏ "đích danh"', [CY.gui_ai(x) for x in ('soạn công văn gửi Bộ VHTTDL, báo ý kiến PTTg Vũ Đức Đam.', 'truyền đạt ý kiến PTTg, gửi đích danh Bộ trưởng Bộ GTVT. Trình PCN ký', 'chuyển văn bản của DN cho BXD và Bộ KH&CN xử lý.', 'gửi 4 bộ: Nội vụ, Tài chính. Trình')] == ['Bộ VHTTDL', 'Bộ trưởng Bộ GTVT', 'BXD và Bộ KH&CN', 'các Bộ: Nội vụ, Tài chính'], [CY.gui_ai(x) for x in ('soạn công văn gửi Bộ VHTTDL, báo ý kiến PTTg Vũ Đức Đam.', 'truyền đạt ý kiến PTTg, gửi đích danh Bộ trưởng Bộ GTVT. Trình PCN ký', 'chuyển văn bản của DN cho BXD và Bộ KH&CN xử lý.', 'gửi 4 bộ: Nội vụ, Tài chính. Trình')])
    c = CY.chuan('- Nơi nhận: TTg; PTTg Vũ Đức Đam; Bộ Ngoại giao; UBND tỉnh Thái Bình, Bình Định; VPQH, VCCI.')
    k('nơi nhận ghi trọn trong đề: tách từng dòng', c['nn_du'] and c['noi_nhan'] == ['Thủ tướng Chính phủ, Phó Thủ tướng Chính phủ Vũ Đức Đam (để b/c)', 'Bộ Ngoại giao', 'Ủy ban nhân dân tỉnh Thái Bình, Bình Định', 'Văn phòng Quốc hội', 'VCCI'] and c['y'] == '', c)
    nb = 'Kính gửi: Bộ Y tế.\n\nThân.\n\nNơi nhận:\n- Như trên;\n- TTgCP, PTTg [Họ và tên];\n- Các Bộ: NV, TC, NG, XD, CT, TP, GTVT;\n- VPCP: BTCN;\n- Lưu: VT.\n\nKT. BỘ TRƯỞNG, CHỦ NHIỆM\n'; r = CY.them_noi_nhan(nb, c['noi_nhan'], True)[0]
    k('nơi nhận ghi trọn: thay tên lãnh đạo, giữ thứ tự, bỏ bộ máy tự thêm', '[Họ và tên]' not in r and r.find('Vũ Đức Đam (để b/c)') < r.find('Bộ Ngoại giao;') < r.find('VCCI;') < r.find('- VPCP') and 'NV, TC' not in r, r)
    k('viết tắt: HĐ, QH, NN theo ngữ cảnh', g1('- Thành viên HĐ thẩm định; loại HĐ BT; trình QH; điều chỉnh QH sử dụng đất; vốn NN; cảng HK.').lower() == '- thành viên hội đồng thẩm định; loại hợp đồng bt; trình quốc hội; điều chỉnh quy hoạch sử dụng đất; vốn nhà nước; cảng hàng không.', g1('- Thành viên HĐ thẩm định; loại HĐ BT; trình QH; điều chỉnh QH sử dụng đất; vốn NN; cảng HK.'))
    k('viết tắt: thêm chữ Bộ cho đều trong danh sách', g1('- Dự: lãnh đạo BYT, BCA, TT&TT, KH&CN; Công an Hà Nội.') == '- Dự: lãnh đạo Bộ Y tế, Bộ Công an, Bộ Thông tin và Truyền thông, Bộ Khoa học và Công nghệ; Công an Hà Nội.', g1('- Dự: lãnh đạo BYT, BCA, TT&TT, KH&CN; Công an Hà Nội.'))
    import viet_lai as VL
    k('viết lại yêu cầu: giữ đủ số, tên, phủ định thì nhận; sai thì giữ câu gốc', VL.dat('Tiền: Bộ Tài chính lo, cùng Bộ Nội vụ bố trí trước 15/9/2025.', 'Bộ Tài chính chủ trì, phối hợp với Bộ Nội vụ bố trí kinh phí trước ngày 15/9/2025.') == '' and VL.dat('Rà 60 xã.', 'Rà soát 61 xã.') and VL.dat('Bộ Xây dựng: rà 60 chỗ.', 'Bộ Công an, Bộ Xây dựng rà soát 60 chỗ.') and VL.dat('Không để dân ở lại đó.', 'Để người dân ở lại nơi đó.') and VL.dat('Dịch ở trên 60 xã.', 'Dịch xảy ra tại 60 xã.'))
    y2, nk = VL.viet_lai(lambda tin, n: '1. Bộ Tài chính chủ trì, phối hợp với Bộ Nội vụ bố trí kinh phí.\n2. Bịa 99 chỗ khác hẳn ý gốc.', '- Kính gửi: Bộ Tài chính.\n- Tiền: Bộ Tài chính chủ trì, cùng Bộ Nội vụ bố trí.\n- Bộ Nội vụ báo cáo kết quả trước 15/9/2025.', 'Công văn')
    k('viết lại yêu cầu: không đụng dòng Kính gửi, câu hỏng thì trả về gốc', y2 == '- Kính gửi: Bộ Tài chính.\n- Bộ Tài chính chủ trì, phối hợp với Bộ Nội vụ bố trí kinh phí.\n- Bộ Nội vụ báo cáo kết quả trước 15/9/2025.' and nk[1]['giu'], (y2, nk))
    gy = lambda t: CY.chuan(t)['y']
    k('căn cứ ghi gọn: nghị định, luật, quyết định của tỉnh', 'Nghị định số 102/2024/NĐ-CP ngày 30/7/2024, Nghị định số 151/2025/NĐ-CP ngày 12/6/2025' in gy('- Căn cứ Luật Đất đai 18/01/2024; NĐ 102/2024 (30/7/2024), 151/2025 (12/6/2025).') and 'Luật Đất đai ngày 18/01/2024' in gy('- Căn cứ Luật Đất đai 18/01/2024; NĐ 102/2024 (30/7/2024).') and 'Quyết định số 1300/QĐ-UBND ngày 28/4/2021 kết quả' in gy('- QĐ của tỉnh: 1300 (28/4/2021) kết quả chọn nhà đầu tư.'), gy('- Căn cứ Luật Đất đai 18/01/2024; NĐ 102/2024 (30/7/2024), 151/2025 (12/6/2025).'))
    yl = '- Căn cứ Luật Tổ chức chính quyền địa phương ngày 16/6/2025; Nghị định số 102/2024/NĐ-CP ngày 30/7/2024.'; bl = 'Căn cứ Luật Tổ chức chính quyền địa phương ngày …/…/…;\n\nĐiều 1.\n\nNơi nhận:\n'
    k('ngày của luật: chỉ điền ngày của đúng luật ấy', '16/6/2025' in SV.dung_ngay_luat(bl, yl)[0] and DP.dien_han('- Căn cứ Nghị định số 102/2024 (30/7/2024) và Luật Tổ chức chính quyền địa phương.', bl)[1] == [] and SV.dung_ngay_luat(bl.replace('…/…/…', '30/07/2024'), yl)[0].count('16/6/2025') == 1, (SV.dung_ngay_luat(bl, yl), DP.dien_han('- Căn cứ Nghị định số 102/2024 (30/7/2024) và Luật Tổ chức chính quyền địa phương.', bl)))
    k('ngày của số hiệu: điền ở mọi chỗ', SV.dien_ngay_so_hieu('QĐ 3001/QĐ-UBND ngày 30/11/2022; theo 3001/QĐ-UBND ngày … tháng … năm ….', '- 3001/QĐ-UBND ngày 30/11/2022.')[0].endswith('3001/QĐ-UBND ngày 30 tháng 11 năm 2022.'))
    vc = 'Cháy lúc 12 giờ ngày 05/11/2026 tại nhà tạm của trường do học sinh tự đốt nến gây cháy. Có 01 người tử vong.\n\nThủ tướng yêu cầu:\n\n1. Bộ Công an điều tra, xử lý nghiêm do lỗi buông lỏng quản lý.\n\nNơi nhận:\n'; r = SV.bo_nguyen_nhan(vc, 'Cháy lúc 12 giờ ngày 05/11/2026 tại nhà tạm của trường. Có 01 người tử vong. học sinh')
    k('nguyên nhân vụ việc đề không nêu thì bỏ hẳn', 'đốt nến' not in r[0] and 'nhà tạm của trường. Có 01' in r[0] and len(r[1]) == 1 and SV.bo_nguyen_nhan(vc, vc)[1] == [], r)
    k('số hiệu: đề có đúng một văn bản cùng đuôi, cùng ngày thì điền số', SV.dien_so_theo_ngay('theo Quyết định số …/QĐ-BCT ngày 25/9/2026 của Bộ', '- Quyết định số 2405/QĐ-BCT ngày 25/9/2026.')[0] == 'theo Quyết định số 2405/QĐ-BCT ngày 25/9/2026 của Bộ' and SV.dien_so_theo_ngay('Nghị định số …/…/NĐ-CP ngày 30/7/2024', '- Nghị định số 102/2024/NĐ-CP ngày 30/7/2024, Nghị định số 103/2024/NĐ-CP ngày 30/7/2024.')[1] == [], SV.dien_so_theo_ngay('theo Quyết định số …/QĐ-BCT ngày 25/9/2026 của Bộ', '- Quyết định số 2405/QĐ-BCT ngày 25/9/2026.'))
    k('thửa đất số máy tự đặt thì để trống', SV.bo_thua_dat('Thửa đất số 589, tờ bản đồ địa chính số 283 (49)', 'tờ 283 (49)')[0] == 'Thửa đất số …, tờ bản đồ địa chính số 283 (49)')
    k('viết lại: nhãn "Chưa được:" bỏ đi vẫn nhận', VL.dat('Chưa được: Bộ Y tế làm app rời rạc, dân lúng túng.', 'Ứng dụng do Bộ Y tế làm còn rời rạc, người dân còn lúng túng.') == '', VL.dat('Chưa được: Bộ Y tế làm app rời rạc, dân lúng túng.', 'Ứng dụng do Bộ Y tế làm còn rời rạc, người dân còn lúng túng.'))
    luot = []; y2, nk = VL.viet_lai(lambda tin, n: luot.append(1) or ('1. Bộ Y tế rà soát 61 xã.' if len(luot) == 1 else '1. Bộ Y tế rà soát 60 xã trước ngày 15/9/2025.'), '- Bộ Y tế: rà 60 xã trước 15/9/2025.', 'Công văn'); k('viết lại: câu bị trả thì nhờ viết lại đúng một lần nữa', len(luot) == 2 and y2 == '- Bộ Y tế rà soát 60 xã trước ngày 15/9/2025.', (luot, y2))
    k('viết lại: câu tự thêm việc thì trả lại', VL.dat('Mốc cho các cơ quan có thành viên trong Hội đồng: trước 20/6/2021, đầu mối là Bộ Tài chính.', 'Các cơ quan có thành viên trong Hội đồng chuẩn bị hồ sơ trước ngày 20/6/2021, đầu mối là Bộ Tài chính.').startswith('thêm việc') and VL.dat('Bộ Y tế: rà thuốc, thiếu thì báo Thủ tướng.', 'Bộ Y tế rà soát thuốc, trường hợp thiếu thì báo cáo Thủ tướng Chính phủ.') == '')
    k('viết lại: nhắc "Hội đồng" mà cả yêu cầu đang nói tới thì được', VL.dat('Thành viên: lãnh đạo Bộ Tài chính, Bộ Y tế.', 'Thành viên Hội đồng gồm lãnh đạo Bộ Tài chính, Bộ Y tế.', '- Việc của Hội đồng: thẩm định.') == '')
    ng = CY.chuan('- Căn cứ: NĐ 35/2021/NĐ-CP ngày 29/3/2021.\n- Dẫn chiếu NĐ 35: Điều 10 (trách nhiệm của HĐ), Điều 11 (CT).\n- Mốc cho các cơ quan có thành viên trong HĐ: trước 20/6/2021, đầu mối là Bộ KH&ĐT.\n- Thi hành: CVP, GĐ Sở CT. Gửi Bộ CT, Cục KSTTHC (BTP).', 'Quyết định')
    k('số nghị định ghi cụt thì lấy đúng năm ở căn cứ; dẫn chiếu thành câu', 'Thực hiện theo quy định tại Nghị định số 35/2021/NĐ-CP, gồm Điều 10 đối với trách nhiệm của Hội đồng; Điều 11 đối với Chủ tịch.' in ng['y'] and 'thực hiện trước 20/6/2021; Bộ Kế hoạch và Đầu tư là cơ quan đầu mối' in ng['y'], ng['y'])
    k('"Thi hành: … Gửi …": tách nơi nhận khỏi câu thi hành', 'Gửi' not in ng['y'] and 'Cục Kiểm soát thủ tục hành chính (Bộ Tư pháp)' in ng['noi_nhan'], ng)
    lq = SV.lenh_quyet_dinh('Căn cứ A;\n\nXét đề nghị của Bộ trưởng Bộ Y tế, Phó Thủ tướng [Họ và tên] có ý kiến như sau:\n\nĐiều 1. X.', 'Quyết định')[0]
    k('quyết định mở như thông báo thì dựng lại dòng QUYẾT ĐỊNH:', 'Theo đề nghị của Bộ trưởng Bộ Y tế.\n\nQUYẾT ĐỊNH:\n\nĐiều 1. X.' in lq and SV.lenh_quyet_dinh('Căn cứ A;\n\nQUYẾT ĐỊNH:\n\nĐiều 1. X.', 'Quyết định')[1] == '', lq)
    k('điều luật máy tự kể nội dung thì cắm cờ', len(SV.ke_noi_dung_dieu('Điều 11 quy định Chủ tịch Hội đồng có trách nhiệm chỉ đạo, phối hợp với các cơ quan thành viên thực hiện nhiệm vụ được giao.', 'Điều 11 (Chủ tịch)')) == 1 and SV.ke_noi_dung_dieu('Điều 11 quy định trách nhiệm của Chủ tịch Hội đồng thẩm định.', 'Điều 11 trách nhiệm Chủ tịch Hội đồng thẩm định') == [])
    k('tên trường: lần đầu nhắc thì ghi đủ', 'nhà tạm của Trường Trung học cơ sở Kim Liên, số 1' in SV.ten_truong('Về vụ cháy nhà tạm Trường Trung học cơ sở Kim Liên\n\nTại nhà tạm của trường, số 1 phố A.', 'Về vụ cháy nhà tạm Trường Trung học cơ sở Kim Liên')[0])
    k('căn cứ: đề đã liệt kê thì nghị định không số máy tự thêm bị bỏ', 'số …' not in SV.bo_van_ban_tu_dan('QUYẾT ĐỊNH\n\nCăn cứ Nghị định số 342/2026/NĐ-CP ngày 03/9/2026; Nghị định số …/…/NĐ-CP ngày … tháng … năm … sửa đổi, bổ sung Nghị định số 342/2026/NĐ-CP ngày 03/9/2026;\n\nĐiều 1. X.', '- Căn cứ Luật Đất đai; Nghị định số 342/2026/NĐ-CP ngày 03/9/2026; Thông tư số 37/2025/TT-BCT ngày 14/6/2025.')[0])
    kt = SV.kem_theo('Công văn\n\nBộ Công an căn cứ Quy chế làm việc của Chính phủ, hoàn thiện hồ sơ.', '- Quy chế làm việc của Chính phủ: kèm Nghị định số 39/2022/NĐ-CP ngày 18/6/2022; chú thích cuối trang.')[0]
    k('quy chế: ghi văn bản ban hành kèm theo ở lần nhắc đầu', 'Quy chế làm việc của Chính phủ (ban hành kèm theo Nghị định số 39/2022/NĐ-CP ngày 18/6/2022), hoàn thiện' in kt, kt)
    k('viết lại: "2 việc" thành "hai nội dung", "nghị định" thành số hiệu đề có cho thì nhận; dòng thành phần dự họp không viết lại', VL.dat('Bộ Tài chính hướng dẫn 2 việc của nghị định.', 'Bộ Tài chính hướng dẫn hai nội dung của Nghị định số 69/2019/NĐ-CP.', '- Nghị định số 69/2019/NĐ-CP ngày 15/8/2019 về BT.') == '' and VL._BO_QUA.match('Phó Thủ tướng đi thực địa. Cùng đi: Bộ trưởng Bộ Y tế.') is not None)
    c = CY.chuan('- Bộ Y tế rà thuốc.\n- Bộ cũng chỉ đạo các bệnh viện dự trữ đủ.\n- Ý PTTg: Bộ làm khẩn trương.\n- UBND phường Phổ Yên, Vạn Xuân báo cáo; 2 phường: hướng dẫn.\n- Mừng ĐH XIV.', 'Công văn')['y']
    k('chủ thể nói tắt thì gọi đủ tên; "ĐH XIV" là Đại hội', '- Bộ Y tế cũng chỉ đạo' in c and '- Bộ Y tế làm khẩn trương' in c and 'Ủy ban nhân dân các phường Phổ Yên, Vạn Xuân: hướng dẫn' in c and 'Đại hội XIV' in c, c)
    c = CY.chuan('Vụ TH dự thảo thông báo, gửi các bộ, cơ quan dự họp. Trình PCN ký.\n- Họp tại trụ sở. Dự: Bộ Công Thương (báo cáo), VPCP, PVN, đại diện Bộ Tài chính.\n- BCT rà lại.', 'Thông báo'); k('"gửi cơ quan dự họp": lấy đúng danh sách dự', c['noi_nhan'] == ['Bộ Công Thương', 'PVN', 'Bộ Tài chính'] and c['nn_du'], c)
    qh = SV.bo_quan_he_ma('QĐ\n\nCăn cứ Thông tư số 50/2026/TT-BCT ngày 13/9/2026 sửa đổi, bổ sung một số điều của Thông tư số …/…/TT-BCT ngày … tháng … năm … và Thông tư số 37/2025/TT-BCT ngày 14/6/2025;\n\nĐiều 1. X.')[0]; k('căn cứ: quan hệ với văn bản không số thì bỏ', 'số …' not in qh and 'một số điều của Thông tư số 37/2025/TT-BCT' in qh, qh)
    k('luật sai cấp (Luật Tổ chức Chính phủ trong quyết định của tỉnh) thì bỏ, luật khác để người xem', SV.bo_luat_ngoai_de('Căn cứ Luật Tổ chức Chính phủ ngày …/…/…;\n\nCăn cứ Luật Đất đai ngày …/…/…;\n\nĐiều 1. X.', '- Căn cứ Luật Đầu tư; Nghị định số 1/2025/NĐ-CP; Thông tư số 2/2025/TT-BTC.', 'UBND tỉnh A')[0].startswith('Căn cứ Luật Đất đai'))
    k('trống số mà đề có đúng một văn bản ngày ấy: ghi đúng loại và số', 'báo cáo số 107/BC-UBND ngày 07/4/2026' in SV.dien_van_ban_theo_ngay('Căn cứ văn bản số …/UBND-TH ngày 07/4/2026 của phường;', '- Phường: Báo cáo số 107/BC-UBND ngày 07/4/2026.')[0])
    k('đề giao hiệu lực từ ngày ký mà bài thiếu thì thêm', 'Điều 2. Quyết định này có hiệu lực thi hành kể từ ngày ký.' in SV.them_hieu_luc('Điều 1. X.\n\nĐiều 2. Các ông, bà chịu trách nhiệm thi hành Quyết định này.\n\nNơi nhận:\n', 'Quyết định', '- Hiệu lực từ ngày ký.')[0])
    k('Kính gửi nhiều dòng dùng dấu phẩy thì chia lại', '- Bộ trưởng Bộ Y tế;\n- Chủ tịch Ủy ban nhân dân các tỉnh, thành phố;\n- Ban Tuyên giáo.' in SV.kinh_gui_deu('Kính gửi:\n- Bộ trưởng Bộ Y tế,\n- Chủ tịch Ủy ban nhân dân các tỉnh, thành phố, Ban Tuyên giáo.\n\nThân')[0])
    y_ = '- Bộ Công Thương phải điều tiết chặt chẽ, có cơ sở vì xăng dầu là hàng hóa chiến lược.'; b_ = SV.bo_cau_noi_them('1. Bộ Công Thương phải điều tiết chặt chẽ, có cơ sở vì xăng dầu là hàng hóa chiến lược. Trong bối cảnh giá thế giới tăng cao, việc bảo đảm nguồn cung là nhiệm vụ hàng đầu của ngành.\n\nNơi nhận:', y_)
    k('câu nối thêm sau ý của đề mà không khớp ý nào thì bỏ', len(b_[1]) == 1 and 'bối cảnh' not in b_[0], b_)
    ty_ = SV.trich_yeu_that('QĐ\n\nCăn cứ Nghị định số 342/2026/NĐ-CP ngày 03/9/2026 của Chính phủ về ngoại thương;\n\nĐiều 1. X.', {'342/2026/NĐ-CP': [('2026-09-03', 'Quy định chi tiết Luật Thương mại và Luật Quản lý ngoại thương')]}, lambda x: x)[0]
    k('căn cứ có số, ngày khớp chỉ mục thì ghi trích yếu thật', 'của Chính phủ quy định chi tiết Luật Thương mại và Luật Quản lý ngoại thương;' in ty_, ty_)
    k('khẩu ngữ còn sót thì đổi, chữ trong ngoặc kép giữ nguyên', SV.van_phong('Đòi nợ trái luật, "trái luật" là gì.')[0] == 'Đòi nợ trái pháp luật, "trái luật" là gì.')
    ds_ = SV.danh_so_muc('yêu cầu:\n\n1. Các cơ quan làm A.\n\nNgân hàng Nhà nước Việt Nam hoàn thiện chính sách tín dụng, siết trung gian.\n\n2. Bộ Công an trấn áp.\n\nNơi nhận:', '- Ngân hàng Nhà nước Việt Nam hoàn thiện chính sách tín dụng.'); k('mục quên số ở giữa thì đánh lại', '2. Ngân hàng' in ds_[0] and '3. Bộ Công an' in ds_[0], ds_)
    pl_ = SV.phu_luc('Thực hiện các nội dung tại Phụ lục kèm theo.', '- Phụ lục 4 mục. Mục 1-3, giấy phép kinh doanh, căn cứ khoản 1 Điều 8: (1) bán lẻ hàng hóa; (2) bán buôn dầu; (3) cấp lại. Dẫn thêm khoản 4 Điều 9.\n- Mục 4: thu hồi giấy phép.', 'Quyết định (cá biệt)', '12/QĐ-UBND', '2026-11-04', 'UBND tỉnh A')
    k('phụ lục: dựng nguyên văn từ yêu cầu', pl_.startswith('PHỤ LỤC\n(Kèm theo Quyết định số 12/QĐ-UBND ngày 04 tháng 11 năm 2026 của UBND tỉnh A)') and '\n2. Bán buôn dầu;' in pl_ and 'Mục 4: thu hồi giấy phép.' in pl_, pl_)
    dk_ = SV.dan_y_kien('CV\n\nKính gửi: Bộ Giao thông vận tải.\n\nBộ Giao thông vận tải có văn bản xin lùi hạn.\n\nBộ làm khẩn trương.\n\nVăn phòng Chính phủ thông báo để biết./.\n\nNơi nhận:\n- Như trên;', 'Công văn', 'truyền đạt ý kiến Phó Thủ tướng Trịnh Đình Dũng, gửi Bộ', '')
    k('công văn truyền đạt ý kiến mà thiếu người cho ý kiến thì thêm câu dẫn', 'Về việc này, Phó Thủ tướng Chính phủ Trịnh Đình Dũng có ý kiến như sau:\n\nBộ làm khẩn trương.' in dk_[0], dk_)
    k('nơi nhận: "Tỉnh ủy, Thành ủy, HĐND các tỉnh, TP" một dòng; dòng để b/c lên đầu', CY._tach_mot('Tỉnh ủy, Thành ủy, HĐND các tỉnh, TP') == ['Tỉnh ủy, Thành ủy, HĐND các tỉnh, TP'] and SV.nn_thu_tu('A\n\nNơi nhận:\n- Như trên;\n- Vụ TH;\n- Thủ tướng (để b/c);\n- Lưu: VT.\n').index('Thủ tướng') < SV.nn_thu_tu('A\n\nNơi nhận:\n- Như trên;\n- Vụ TH;\n- Thủ tướng (để b/c);\n- Lưu: VT.\n').index('Vụ TH'))
    k('câu nối tiếp "…; yêu cầu các bộ … sau:" không bị bỏ', SV.bo_cau_noi_them('Phó Thủ tướng được giao thay mặt Thủ tướng trực tiếp chỉ đạo việc triển khai; yêu cầu các bộ, ngành, địa phương tập trung thực hiện một số nhiệm vụ sau:\n\nNơi nhận:', '- Phó Thủ tướng được giao thay mặt Thủ tướng trực tiếp chỉ đạo việc triển khai.')[1] == [])
    k('"làm ngay kế hoạch" là xây dựng kế hoạch, không phải triển khai', 'xây dựng ngay kế hoạch' in CY.chuan('- Bộ Y tế: làm ngay kế hoạch, lộ trình.')['y'])
    kh_ = 'CQ\n\nTHÔNG BÁO\nKết quả điều hành tuần 50\n\n'; y_ = '- Lãnh đạo tỉnh nghe, cho ý kiến về tiến độ quy hoạch tỉnh.\n- Làm việc với Tập đoàn Pondera của Hà Lan về cảng.\n- Văn bản đến 770; ban hành 182 văn bản, có 04 kế hoạch.'
    b_ = SV.bu_y_thieu(kh_ + 'Căn cứ Quyết định số …/QĐ-TTg về Tổ công tác;\n\nTrên đây là kết quả tuần 50. UBND tỉnh trân trọng thông báo./.\n\nNơi nhận:\n- Như trên;', 'Thông báo', 'UBND tỉnh A', 'Kết quả điều hành tuần 50', y_); k('mô hình lạc đề: dựng lại thân bài từ yêu cầu', b_[2] and '3. Văn bản đến 770; ban hành 182 văn bản, có 04 kế hoạch.' in b_[0] and 'Tổ công tác' not in b_[0] and b_[0].index('trân trọng') > b_[0].index('770'), b_)
    b_ = SV.bu_y_thieu(kh_ + 'UBND tỉnh thông báo như sau:\n\n1. Lãnh đạo tỉnh nghe, cho ý kiến về tiến độ quy hoạch tỉnh.\n\n2. Văn bản đến 770; ban hành 182 văn bản, có 04 kế hoạch.\n\nTrên đây là kết quả./.\n\nNơi nhận:\n- Như trên;', 'Thông báo', 'UBND tỉnh A', 'Kết quả điều hành tuần 50', y_); k('mô hình bỏ sót một dòng: đưa vào đúng thứ tự, đánh số lại', not b_[2] and '2. Làm việc với Tập đoàn Pondera của Hà Lan về cảng.\n\n3. Văn bản đến 770' in b_[0], b_)
    b_ = SV.bu_y_thieu(kh_ + 'như sau:\n\n1. Lãnh đạo tỉnh cho ý kiến về tiến độ lập quy hoạch tỉnh.\n\n2. Đã làm việc với Tập đoàn Pondera (Hà Lan) về cảng.\n\n3. Tổng số văn bản đến là 770, ban hành 182 văn bản, trong đó 04 kế hoạch.\n\nNơi nhận:\n- Như trên;', 'Thông báo', 'UBND tỉnh A', 'Kết quả điều hành tuần 50', y_); k('đủ ý, chỉ khác lời thì không chèn thêm', b_[1] == [], b_)
    k('viết lại: "có đạo" không được thành "đạo đức"', VL.dat('Gặp mặt đảng viên trẻ có đạo tiêu biểu 2023.', 'Gặp mặt đảng viên trẻ có đạo đức tiêu biểu 2023.').startswith('thêm việc'))
    c = CY.chuan('Vụ CN soạn công văn gửi Bộ Xây dựng.\n- Trước đó VPCP đã có công văn. Bộ và các cơ quan liên quan làm tiếp.', 'Công văn')['y']; k('công văn gửi đúng một bộ: "Bộ và các cơ quan" là bộ ấy', 'Bộ Xây dựng và các cơ quan liên quan làm tiếp' in c, c)
    dk_ = SV.dan_y_kien('CV\n\nKính gửi: Bộ Xây dựng.\n\nBộ Xây dựng vừa cập nhật tình hình.\n\nVề việc xử lý sự cố chuyến bay, Thủ tướng Chính phủ giao Bộ Xây dựng chủ trì trao đổi.\n\nVăn phòng Chính phủ thông báo để biết./.\n\nNơi nhận:\n- Như trên;', 'Công văn', 'truyền đạt ý kiến Phó Thủ tướng Thường trực Phạm Gia Túc', '')[0]
    k('ghi nhầm người giao việc: thay bằng người cho ý kiến ở câu dặn', 'Phó Thủ tướng Thường trực Chính phủ Phạm Gia Túc có ý kiến như sau:\n\nBộ Xây dựng chủ trì trao đổi.' in dk_ and 'Thủ tướng Chính phủ giao' not in dk_, dk_)
    k('công văn: dòng "Các Bộ" bỏ bộ đề không nhắc, không thêm bộ đã ở "Như trên"', '- Các Bộ: CA, TC;' in SV.nn_cac_bo('A\n\nNơi nhận:\n- Như trên;\n- Các Bộ: CA, QP, TC;\n- Lưu: VT.\n', 'Công văn', '- Bộ Xây dựng làm.', 'Bộ Công an, Bộ Tài chính')[0])
    ml_ = SV.bo_muc_lap('Điều 2. Công ty A phải nộp đủ tiền, sử dụng đất đúng mục đích, đúng ranh giới theo phương án tầng đất mặt. Phường đôn đốc tiến độ.\n\nĐiều 3. Tổ chức thực hiện:\n\n1. Sở B xác định giá đất, mốc giới, bàn giao thực địa cho doanh nghiệp.\n\n2. Công ty phải nộp đủ tiền, sử dụng đất đúng mục đích, đúng ranh giới theo phương án tầng đất mặt.\n\n3. Trung tâm C đăng tin.\n\nNơi nhận:'); k('mục nhắc lại việc đã nêu thì bỏ, đánh số lại', len(ml_[1]) == 1 and '2. Trung tâm C' in ml_[0], ml_)
    k('viết lại: rơi cả vế việc của một cơ quan thì trả lại', VL.dat('Sở A: giá đất, mốc giới, bàn giao thực địa, cấp giấy chứng nhận cho công ty. Thuế tỉnh: tính, thông báo, thu tiền sử dụng đất.', 'Sở A xác định giá đất, mốc giới, bàn giao thực địa, cấp giấy chứng nhận cho công ty.').startswith('mất ý'))
    c = CY.chuan('- Sở NN&MT: giá đất, mốc giới. Thuế tỉnh: thu tiền sử dụng đất.\n- BXD: hỗ trợ theo NQ 34. BTC: hướng dẫn hồ sơ.', 'Quyết định')['y']; k('một dòng giao hai cơ quan thì tách hai dòng', '- Thuế tỉnh: thu tiền' in c and '- Bộ Tài chính: hướng dẫn' in c, c)
    k('thân bài chép luôn phụ lục thì thay bằng câu dẫn', SV.than_nhac_phu_luc('Điều 1. X.\n\nPhụ lục, đất ở: BT01 882,00; OL14 87,94; OL03 198,45 và 100,00 tờ 48; OL03 16,70 tờ 47; giao thông.\n\nNơi nhận:', 'PHỤ LỤC\nĐất ở: BT01 882,00; OL14 87,94; OL03 198,45 và 100,00 tờ 48; OL03 16,70 tờ 47; giao thông.').count('Chi tiết tại Phụ lục') == 1)
    y_ = '- Vào lúc 00 giờ 20 phút ngày 17/7/2026, xe khách tự lật trên cao tốc làm 04 người chết và nhiều người bị thương.\n- Thủ tướng Chính phủ đã gửi lời thăm hỏi, chia buồn và chỉ đạo lãnh đạo thành phố, lực lượng công an, y tế đến hiện trường.'
    b_ = SV.bo_cau_noi_them('Vào lúc 00 giờ 20 phút ngày 17/7/2026, xe khách tự lật trên cao tốc làm 04 người chết và nhiều người bị thương. Ngay khi nhận được tin báo về vụ việc trên, Thủ tướng Chính phủ đã gửi lời thăm hỏi, chia buồn sâu sắc tới thân nhân các gia đình có người gặp nạn; đồng thời giao lãnh đạo thành phố, lực lượng công an, y tế tới hiện trường tổ chức cứu chữa.\n\nNơi nhận:', y_); k('câu thêm chứa một ý khác của đề thì không được bỏ', b_[1] == [], b_)
    k('căn cứ: không đụng công văn', SV.them_can_cu(qd, 'Công văn', yq) == (qd, []))
    pv = lambda s: f'{s} Phối hợp với Sở {dict(a="Tài chính", b="Y tế", c="Nội vụ")[s[0]]} trong việc xây dựng, cập nhật, công khai danh mục thủ tục hành chính trên Cổng Dịch vụ công quốc gia; tổ chức thực hiện giải quyết thủ tục hành chính lĩnh vực Chăn nuôi theo quy định.\n\n'
    cl = 'Điều 2. Tổ chức thực hiện\n\n' + pv('a)') + pv('b)') + pv('c)'); g = PK.chay_lan(cl)
    k('chạy lan: ba mục chỉ đổi tên sở thì dừng, giữ mục đầu', g and 'Tài chính' in cl[:g] and 'Y tế' not in cl[:g] and PK.chay_lan('Điều 2. Tổ chức thực hiện\n\n' + pv('a)') + pv('b)')) is None, g)
    k('chạy lan: đơn vị được giao trong đề thì không cắt', PK.chay_lan(cl, lambda x: 'Nội vụ' in x) is None)
    k('lời tự nhắc trong yêu cầu không vào bài', 'bản chụp' not in CY.chuan('- Nam Bộ 1.000 MW (số đọc từ bản chụp, đối chiếu QĐ 262); xong trước 10/12.')['y'] and CY.chuan('- Nam Bộ 1.000 MW (số đọc từ bản chụp, đối chiếu QĐ 262).')['kiem_lai'] != [])
    m = M([mo + '1. BYT báo cáo TTg kết quả trước ngày … tháng … năm ….\n\nVăn phòng Chính phủ thông báo để các bộ biết./.\n\nNơi nhận:\n- Như trên;\n- Các Bộ: YT, TC;\n- Lưu: VT, KGVX (2).\n\nKT. BỘ TRƯỞNG, CHỦ NHIỆM\nPHÓ CHỦ NHIỆM\n\n[Họ và tên]\n']); b = m.soan_nhap(*vao(), y_chi_dao='Vụ KGVX dự thảo thông báo. Trình PCN Nguyễn Sỹ Hiệp ký.\n- BYT: báo cáo TTg kết quả trước 10/12/2026.\n- Đồng gửi Vụ TCCV.'); v = b['ban_nhap']
    k('soạn thật: bút phê ra văn bản sạch', '1. Bộ Y tế báo cáo Thủ tướng Chính phủ kết quả trước ngày 10 tháng 12 năm 2026.' in v and v.rstrip().endswith('Nguyễn Sỹ Hiệp') and '- Vụ TCCV;' in v and '- Các Bộ: YT;' in v and 'dự thảo' not in v and len(b['theo_dan']) == 3 and b['chua_dua_vao'] == [], (v[-700:], b['theo_dan'], b['chua_dua_vao'], ma(b)))
    c = PK.ChongChep(list(range(40)), n=30); c.h += list(range(100, 105)); k('cấm chép: tên dài dưới 30 mã vẫn lặp được', not c.cam())
    for x in range(29): c._them(x)
    k('cấm chép: tới mã thứ 30 của đoạn chép thì chặn đúng mã đó', set(c.cam()) == {29}, c.cam())


def smol(m, a):
    import mo_hinh, mlx.core as mx; from mlx_lm import load; h = mo_hinh.MoHinh(m, a); goc, _ = load(m); x = mx.array([h.tok.encode('Kính gửi: Ủy ban nhân dân xã')])
    lech = lambda: float(mx.max(mx.abs(h.model(x).astype(mx.float32) - goc(x).astype(mx.float32)))); h.bat_bo_day(False); t = lech(); h.bat_bo_day(True); s = lech(); h.bat_bo_day(False); t2 = lech()
    k('tắt phần huấn luyện: trùng khít mô hình gốc', t == 0 and t2 == 0, (t, t2)); k('bật phần huấn luyện: khác mô hình gốc', s > 0, s)
    ma = lambda t: h.tok.encode(t, add_special_tokens=False); che = h.chan_chu(None, mx.zeros((1, goc(x).shape[-1])))[0]; bi = lambda t: any(float(che[i]) < 0 for i in ma(t))
    k('chặn chữ Hán, Nhật, Hàn', all(bi(t) for t in ('会议', '投资', '一路顺风', 'こんにちは', '한국')), h.so_chan)
    k('không chặn tiếng Việt, số, dấu', not any(bi(t) for t in ('Kính gửi: Ủy ban nhân dân xã Quỳnh Thắng, đặc khu Trường Sa; ngày … tháng … năm 2026./.', '“Điều 1” – 37 × 33 = 1.221', 'ẰẲẴẶ ỄỆỘỮỰ ỵỷỹ đĐ ₫ % § •')), [t for t in ('…', '“', '–', '×', '₫', '•', 'Ữ') if bi(t)])
    print('  sinh thử:', repr(h.sinh([{'role': 'user', 'content': 'Xin chào'}], False, toi_da=12))[:80])


if __name__ == '__main__':
    cong_cu_(); chong_lap_(); cong_mang_(); de_trong_(); may_chu_()
    if '--smol' in sys.argv: i = sys.argv.index('--smol'); smol(sys.argv[i + 1], sys.argv[i + 2])
    print(f'{len(DAT)} đạt, {len(HONG)} hỏng', HONG or ''); os._exit(1 if HONG else 0)
