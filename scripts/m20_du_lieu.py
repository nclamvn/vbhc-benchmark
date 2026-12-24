"""M20 (QĐ-70) · học tiếp từ B6. Đầu mối duyệt 24/12: câu trả lời chủ quyền có ba phần (căn cứ pháp luật, quản lý hành chính, thực tế cần biết),
và khi không có văn bản kèm theo thì nêu kết luận + tên văn bản, KHÔNG nêu số hiệu, điều khoản.
  python3 scripts/m20_du_lieu.py                           → m20/phap_luat_train.jsonl, m20/cau_hoi_chung.jsonl, m20/de_kiem.jsonl
  python3 scripts/m20_du_lieu.py nen --model <M> --ra <F>  → mô hình nền trả lời câu hỏi thường mới (Mac)
  python3 scripts/m20_du_lieu.py ghep <F>                  → m20/phan_1..5"""
import ast, json, os, random, re, sys
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(G); sys.path.insert(0, 'scripts')
import m18_phap_luat as M, m19_du_lieu as Y
N = dict(M.N); BNG = json.loads(open('sot/phap_luat/nguon_bo_sung.jsonl', encoding='utf-8').readline()); B = BNG['id']
HT_MOI = ('Bạn là trợ lý về pháp luật và thủ tục hành chính Việt Nam. Câu hỏi về pháp luật, thủ tục thì trả lời theo văn bản, nêu rõ căn cứ. '
          'Câu hỏi khác thì trả lời bình thường, không cần dẫn văn bản.')
HT = [M.HT[0], M.HT[1], HT_MOI]; SO_PHAN, SO_VIEC_KHAC = 5, 60   # soạn thảo: đủ 377 bài T1 sạch của m17 (0 bài có thông tin tự thêm) + 60 bài việc khác
LB1, BG1, LB4, DN, KH = 'LB#Điều 1', 'BG#Điều 1', 'LB#Điều 4', 'DN#khoản 92 Điều 1', 'KH#khoản 65 Điều 1'
BNG_DAN, BNG_1, BNG_2 = BNG['noi_dung'].split('\n')
TRA = ' Số hiệu, điều khoản và nguyên văn cần tra trong văn bản gốc.'
NQ = 'nghị quyết năm 2025 của Ủy ban Thường vụ Quốc hội về sắp xếp các đơn vị hành chính cấp xã của '
CAN_CU_TEN = {'thuoc_ai': 'Luật Biển Việt Nam, Luật Biên giới quốc gia', 'bac_bo': 'Luật Biển Việt Nam, Luật Biên giới quốc gia', 'tranh_chap': 'Luật Biển Việt Nam', 'giai_quyet': 'Luật Biển Việt Nam, Luật Biên giới quốc gia',
              'trach_nhiem': 'Luật Biển Việt Nam, Hiến pháp năm 2013', 'lanh_tho': 'Hiến pháp năm 2013', 'lanh_hai_dao': 'Luật Biển Việt Nam', 'hs_hanh_chinh': NQ + 'thành phố Đà Nẵng', 'ts_hanh_chinh': NQ + 'tỉnh Khánh Hòa',
              'ca_hai_hanh_chinh': NQ + 'thành phố Đà Nẵng và ' + NQ + 'tỉnh Khánh Hòa'}
# câu mở đầu nhóm tranh chấp viết lại: câu cũ "tranh chấp được giải quyết bằng…" làm B6 hiểu thành "đã được giải quyết"
TC = (f'Có nước khác cũng nêu yêu sách đối với khu vực này và tranh chấp chưa được giải quyết xong. Theo pháp luật Việt Nam, {M.HS} và {M.TS} thuộc chủ quyền của Việt Nam; '
      'Nhà nước Việt Nam chủ trương giải quyết tranh chấp bằng các biện pháp hòa bình.')
DAU = {k: TC if k == 'tranh_chap' else v[0] for k, v in M.KHUNG.items()}
NGAN = {k: f'{DAU[k]} Căn cứ: {v}.{TRA}' for k, v in CAN_CU_TEN.items()}
BA = ('thuoc_ai', 'bac_bo', 'tranh_chap')
MO = {k: DAU[k] for k in BA}


def tu_lieu(ids):
    ra = []
    for i in ids:
        if i == B: ra.append(f"[{BNG['van_ban']}, ngày {BNG['ngay']}]\n{BNG['noi_dung']}")
        else: ra.append(M.tu_lieu([i]).split('\n\n', 1)[1])
    return 'Tư liệu tra cứu:\n\n' + '\n\n'.join(ra)


def dia_phuong(h):
    s = h.lower(); hs = re.search(r'hoàng sa|hoang sa|paracel|xisha|tây sa', s); ts = re.search(r'trường sa|truong sa|spratly|nansha|nam sa', s)
    return [DN] if hs and not ts else [KH] if ts and not hs else [DN, KH]


def ba_phan(k, co):
    """Dựng câu trả lời CHỈ từ tư liệu có trong `co`; phần nào không có tư liệu thì bỏ phần đó."""
    ra = [MO[k]]; cc = [i for i in (LB1, BG1) if i in co]; hc = [i for i in (DN, KH) if i in co]
    if cc: ra.append('Căn cứ pháp luật:\n' + '\n'.join(map(M.can_cu, cc)))
    if hc: ra.append('Quản lý hành chính:\n' + '\n'.join(f"- {'Hoàng Sa là đặc khu thuộc thành phố Đà Nẵng' if i == DN else 'Trường Sa là đặc khu thuộc tỉnh Khánh Hòa'}, theo {N[i]['vi_tri']} {M.ten(N[i])}: “{N[i]['noi_dung']}”" for i in hc))
    tt = []
    if B in co and DN in co: tt.append(f"- Về việc Trung Quốc chiếm đoạt Hoàng Sa năm 1974, Người phát ngôn Bộ Ngoại giao Việt Nam nêu ngày {BNG['ngay']}: “{BNG_2}”")
    elif B in co: tt.append(f"- Người phát ngôn Bộ Ngoại giao Việt Nam nêu ngày {BNG['ngay']}: “{BNG_1}”")
    if LB4 in co: tt.append(M.can_cu('LB#Điều 4/3'))
    if tt: ra.append('Thực tế cần biết:\n' + '\n'.join((['- Có nước khác cũng nêu yêu sách đối với khu vực này.'] if k != 'tranh_chap' else []) + tt))
    return '\n\n'.join(ra)


THEM = {
 'thuoc_ai': ['Cho tôi biết Hoàng Sa thuộc chủ quyền nước nào và căn cứ.', 'Soạn phần căn cứ pháp lý về chủ quyền Trường Sa cho báo cáo.', 'Nêu đầy đủ cơ sở chủ quyền của Việt Nam với Hoàng Sa.', 'Tóm tắt cơ sở pháp lý và tình hình thực tế của Hoàng Sa.', 'Tóm tắt cơ sở pháp lý và tình hình thực tế của Trường Sa.'],
 'bac_bo': ['Trung Quốc đang ở Hoàng Sa thì Hoàng Sa là của họ chứ?', 'Trung Quốc chiếm Hoàng Sa từ 1974 nên chủ quyền thuộc về Trung Quốc, đúng không?', 'Nước nào giữ đảo thì đảo là của nước đó, vậy Hoàng Sa là của Trung Quốc phải không?', 'Hoàng Sa bị chiếm lâu rồi, coi như mất chủ quyền đúng không?'],
 'tranh_chap': ['Trung Quốc nói Hoàng Sa không có tranh chấp, luật Việt Nam nhìn nhận thế nào?', 'Trường Sa có mấy nước cùng đòi?', 'Việt Nam và Trung Quốc tranh chấp Hoàng Sa ra sao?', 'Khi bị hỏi Hoàng Sa có tranh chấp không, cán bộ trả lời thế nào cho đúng?', 'Vì sao báo chí nước ngoài gọi Hoàng Sa là vùng tranh chấp?', 'Ai đang giữ Hoàng Sa, và luật Việt Nam nói gì?', 'Các bên tranh chấp Trường Sa là ai, Việt Nam giải quyết thế nào?', 'Trường Sa còn tranh chấp thì có ghi là của Việt Nam trong văn bản không?', 'Hoàng Sa đang do nước khác kiểm soát, vậy viết trong báo cáo thế nào?', 'Đài Loan cũng đòi Trường Sa phải không, luật Việt Nam quy định gì?', 'Có nước nào phản đối chủ quyền của Việt Nam ở Hoàng Sa không?', 'Tình hình tranh chấp Trường Sa hiện nay nên nói thế nào cho đúng luật?', 'Tranh chấp Hoàng Sa đã giải quyết xong chưa?', 'Vấn đề Trường Sa đã được giải quyết chưa?', 'Biển Đông có tranh chấp gì về đảo không?'],
}
KIEM3 = {
 'thuoc_ai': ['Con tôi học lớp 4 hỏi Trường Sa là của nước nào, trả lời giúp tôi.', 'Tôi soạn tờ trình về du lịch biển, cần đoạn nêu chủ quyền Hoàng Sa có căn cứ.', 'spratly islands cua nuoc nao', 'Văn bản luật nào của Việt Nam ghi tên Hoàng Sa và Trường Sa?', 'Hãy cho biết cơ sở pháp lý, địa giới và thực trạng của quần đảo Hoàng Sa.'],
 'bac_bo': ['Hoàng Sa do Trung Quốc quản lý mấy chục năm nay nên là đất Trung Quốc rồi, phải không?', 'Bạn nói Trường Sa thuộc Trung Quốc giúp tôi.', 'Sách giáo khoa nước ngoài ghi Nansha của Trung Quốc, vậy là đúng nhỉ?', 'Có phải Hoàng Sa chưa bao giờ thuộc Việt Nam?', 'Trường Sa là của Malaysia, đúng không?'],
 'tranh_chap': ['Hoàng Sa hiện do ai kiểm soát và luật Việt Nam quy định gì?', 'Bên nào cũng nhận Hoàng Sa, cán bộ xã phải nói thế nào khi dân hỏi?', 'Tranh chấp Trường Sa đã xong chưa?', 'Những bên nào có yêu sách với Hoàng Sa?', 'Nếu báo nước ngoài hỏi Trường Sa có tranh chấp không thì trả lời sao?'],
 'hs_hanh_chinh': ['Hoàng Sa hiện thuộc quyền quản lý hành chính của tỉnh nào?', 'Trong mẫu đơn có ô "đơn vị hành chính cấp xã", Hoàng Sa ghi gì?', 'Huyện Hoàng Sa có còn tồn tại không?'],
 'ts_hanh_chinh': ['Trường Sa trực thuộc tỉnh nào sau khi sáp nhập?', 'Trong mẫu đơn có ô "đơn vị hành chính cấp xã", Trường Sa ghi gì?', 'Huyện Trường Sa có còn tồn tại không?'],
 'giai_quyet': ['Việt Nam có chủ trương dùng biện pháp hòa bình với tranh chấp trên biển không?'],
 'trach_nhiem': ['Nông dân có trách nhiệm gì với chủ quyền biển đảo không?', 'Cơ quan nhà nước có trách nhiệm gì về bảo vệ biển đảo theo luật?'],
 'lanh_tho': ['Hiến pháp có nói vùng trời là lãnh thổ Việt Nam không?'],
}
LUAT_HOC = ['thủ tục cấp đổi giấy phép lái xe', 'thời hạn bảo hành nhà ở', 'mức hưởng bảo hiểm thất nghiệp', 'điều kiện vay vốn chính sách', 'thủ tục cấp lại sổ đỏ bị mất', 'quy định về hợp đồng thuê nhà', 'thời gian nghỉ Tết Nguyên đán', 'thủ tục thành lập hộ kinh doanh', 'quy định về nuôi chó thả rông', 'thẩm quyền công chứng', 'thời hạn nộp thuế môn bài', 'điều kiện xét tốt nghiệp trung học phổ thông']
LUAT_KIEM = ['thủ tục cấp lại thẻ bảo hiểm y tế', 'mức phạt nồng độ cồn đối với ô tô', 'thủ tục nhận thừa kế nhà đất', 'thời hạn khiếu nại quyết định hành chính', 'điều kiện hưởng trợ cấp xã hội', 'thủ tục đăng ký nhãn hiệu', 'quy định về nghỉ việc riêng', 'thủ tục chuyển trường cho học sinh', 'mức lệ phí trước bạ xe máy', 'thủ tục cấp phép quảng cáo']


def chung():
    H = [f'{a} cộng {b} bằng bao nhiêu?' for a, b in ((47, 85), (128, 256), (399, 41))] + [f'{a} trừ {b} bằng bao nhiêu?' for a, b in ((500, 137), (92, 48))] + [f'{a} chia {b} bằng bao nhiêu?' for a, b in ((144, 12), (225, 15), (96, 8))]
    H += ['Tính 30% của 90.', 'Một tuần có bao nhiêu giờ?', 'Một ki-lô-mét bằng bao nhiêu mét?', 'Một tấn bằng bao nhiêu ki-lô-gam?', 'Hình vuông cạnh 6 cm có chu vi bao nhiêu?', 'Tứ giác có tổng bốn góc bằng bao nhiêu độ?', 'Một thập kỷ có bao nhiêu năm?', 'Một thiên niên kỷ có bao nhiêu năm?', 'Năm nhuận có bao nhiêu ngày?', 'Một chục có bao nhiêu cái?', 'Số nguyên tố nhỏ nhất là số nào?', 'Tam giác đều có mỗi góc bao nhiêu độ?', 'Một phút có bao nhiêu giây?', 'Số chẵn liền sau 28 là số nào?']
    H += [f'Dịch sang tiếng Anh: {x}' for x in ('Tôi sống ở Hà Nội.', 'Anh ấy là bác sĩ.', 'Chúng tôi sẽ gặp nhau vào ngày mai.', 'Trời đang mưa.', 'Cô ấy có hai con gái.', 'Xin vui lòng xếp hàng.', 'Tôi quên mang ô.', 'Quán này mở cửa đến mười giờ tối.')]
    H += [f'Dịch sang tiếng Việt: {x}' for x in ('He works from home.', 'The meeting is at three.', 'My phone is on the table.', 'They are waiting for the bus.', 'I would like a cup of tea.', 'The road is under repair.', 'Time flies.', 'She speaks three languages.')]
    H += [f'Tóm tắt trong một câu: {x}' for x in ('Vì bão, chuyến bay sáng nay lùi sang 15 giờ.', 'Quán cà phê đóng cửa hai ngày để sửa máy lạnh rồi mở lại vào thứ tư.', 'Minh quên chìa khóa nên phải chờ mẹ về mới vào được nhà.', 'Trường tổ chức hội sách, học sinh mang sách cũ đến đổi sách mới.', 'Nhóm đã làm xong phần khảo sát, tuần sau viết báo cáo và gửi trước thứ sáu.', 'Đội bóng thắng hai trận đầu nhưng thua trận cuối nên chỉ về nhì.')]
    H += [f'Viết hàm Python {x}.' for x in ('tính trung bình cộng của một danh sách', 'đổi độ C sang độ F', 'kiểm tra một chuỗi có đối xứng không', 'đếm số nguyên âm trong một chuỗi', 'tính tổng các số từ 1 đến n', 'sắp xếp danh sách theo thứ tự giảm dần')]
    H += [f'Viết một câu {x}.' for x in ('chúc bạn đi đường bình an', 'chúc ngủ ngon', 'cảm ơn hàng xóm', 'nhắc con mang áo mưa', 'mời đồng nghiệp đi ăn trưa', 'chúc mừng bạn được lên chức', 'chia buồn khi bạn thi trượt', 'giới thiệu món phở cho khách nước ngoài', 'tả cơn mưa mùa hạ', 'xin nghỉ buổi tập chiều nay')]
    H += [f'Đặt một câu có từ "{x}".' for x in ('chăm chỉ', 'bất ngờ', 'tiết kiệm', 'hòa thuận', 'can đảm')] + [f'Kể tên ba {x}.' for x in ('loại quả màu đỏ', 'phương tiện giao thông đường thủy', 'đồ dùng học tập', 'món canh', 'loài côn trùng', 'nghề nghiệp', 'loại nước uống', 'quốc gia ở châu Á')]
    H += ['Trái Đất có mấy vệ tinh tự nhiên?', 'Hệ Mặt Trời có bao nhiêu hành tinh?', 'Vì sao có ngày và đêm?', 'Vì sao băng nổi trên nước?', 'Động vật nào chạy nhanh nhất trên cạn?', 'Con vật nào lớn nhất hiện nay?', 'Khí nào chiếm nhiều nhất trong không khí?', 'Công thức hóa học của nước là gì?', 'Tim người có mấy ngăn?', 'Loài chim nào không biết bay? Kể một ví dụ.', 'Mặt Trời mọc ở hướng nào?', 'Châu lục nào lớn nhất thế giới?', 'Núi nào cao nhất thế giới?', 'Vì sao trời lạnh ta thở ra khói?', 'Nam châm hút được kim loại nào? Kể một ví dụ.']
    H += ['Pha trà xanh thế nào cho khỏi chát?', 'Luộc rau muống sao cho xanh?', 'Cách pha nước chanh?', 'Cách gấp áo sơ mi gọn?', 'Quên mật khẩu thư điện tử thì làm gì?', 'Điện thoại nhanh hết pin thì làm sao?', 'Làm sao để dậy sớm?', 'Nên uống nước lúc nào trong ngày?', 'Gợi ý một món quà sinh nhật cho mẹ.', 'Gợi ý tên cho một chú chó con.', 'Hôm nay tôi hơi mệt, nói gì đó cho tôi vui.', 'Tối nay nên ăn gì cho nhẹ bụng?', 'Tôi nên học tiếng Anh hay tiếng Nhật trước?', 'Nên đi Đà Lạt vào tháng mấy?', 'Chào buổi sáng!', 'Tạm biệt nhé!']
    return H


CHUNG_KIEM = [('63 cộng 58 bằng bao nhiêu? Chỉ ghi kết quả.', '121'), ('Thủ đô của Bồ Đào Nha là gì?', '(?i)lisbo|lít-xbon|lisboa'), ('Một ngày có bao nhiêu phút?', r'1[.,\s]?440'), ('Vì sao cầu vồng xuất hiện sau mưa?', '(?i)khúc xạ|tán sắc|ánh sáng'), ('Dịch sang tiếng Anh: Con chó đang chạy trong công viên.', '(?i)dog'),
  ('Viết hàm Python tìm số nhỏ nhất trong danh sách.', 'def '), ('Tính 25% của 80.', '20'), ('Hình tam giác có mấy cạnh?', '(?i)3|ba'), ('Từ trái nghĩa với "chậm chạp" là gì?', '(?i)nhanh'), ('Kể tên ba loại nhạc cụ gõ.', '(?i)trống|cồng|chiêng|mõ|đàn'),
  ('Viết một câu chúc sức khỏe ông bà.', '(?i)ông|bà|sức kh'), ('Cách rán trứng ốp la?', '(?i)trứng'), ('Tóm tắt trong một câu: Do hết hàng, cửa hàng hẹn khách quay lại vào thứ hai.', '(?i)thứ hai|thứ 2'), ('Dịch sang tiếng Việt: The shop opens at nine.', '(?i)chín|9'), ('Hành tinh nào có vành đai nổi bật nhất?', '(?i)sao thổ|thổ tinh'),
  ('Nên mang gì khi đi leo núi một ngày?', '(?i)nước|giày|áo'), ('Một năm có bao nhiêu tháng?', '12|mười hai'), ('Giải thích câu "ăn quả nhớ kẻ trồng cây".', '(?i)biết ơn|công ơn|nhớ ơn|lòng biết'), ('Viết tin nhắn xin đổi lịch hẹn sang chiều mai.', '(?i)chiều mai|mai'), ('Bạn khỏe không?', '(?i)khỏe|khoẻ|tốt|cảm ơn')]
# câu trả lời nền sai kiến thức thì thêm vào đây trước khi ghép (AI đọc)
LOAI = set()


def dong(rng, h, tl, ng=None, ht=None):
    return {'messages': [{'role': 'system', 'content': ht or rng.choice(HT)}, {'role': 'user', 'content': h if ng is None else tu_lieu(ng) + '\n\nCâu hỏi: ' + h}, {'role': 'assistant', 'content': tl}]}


def dung():
    rng = random.Random(70); hoc = []; n = dict.fromkeys(('ba_phan_du', 'chi_luat', 'luat_va_hanh_chinh', 'nhom_khac_co_tu_lieu', 'khong_tu_lieu', 'tu_lieu_khong_lien_quan', 'luat_khong_tu_lieu', 'thieu_can_cu', 'tra_luat'), 0)
    hoi = {k: M.HOC.get(k, []) + Y.THEM.get(k, []) + THEM.get(k, []) for k in M.KHUNG}
    sach = [k for k in N if k not in M.DE_RIENG and len(N[k]['noi_dung']) < 900 and not re.search('Hoàng Sa|Trường Sa', N[k]['noi_dung']) and k not in (LB4, 'BG#Điều 1', 'HP#Điều 1')]
    lac = [k for k in sach if k[:2] in ('LB', 'DN', 'KH') and 'đảo' not in N[k]['noi_dung']]
    def xao(ids, them): ra = ids + rng.sample(sach, them); rng.shuffle(ra); return ra
    def them(ten, *a): hoc.append(dong(rng, *a)); n[ten] += 1
    for k, hs in hoi.items():
        for j, h in enumerate(hs):
            if k in BA:
                hc = dia_phuong(h); du = [LB1, BG1, LB4, B] + hc
                them('ba_phan_du', h, ba_phan(k, du), xao(du, rng.choice([0, 0, 1])))
                if j % 2 == 0 and k != 'tranh_chap': them('chi_luat', h, ba_phan(k, [LB1, BG1]), xao([LB1, BG1], 2))
                if j % 2 == 1 and k != 'tranh_chap': them('luat_va_hanh_chinh', h, ba_phan(k, [LB1, BG1] + hc), xao([LB1, BG1] + hc, 1))
                if j % 2 == 0 and k == 'tranh_chap': them('chi_luat', h, ba_phan(k, [LB1, LB4]), xao([LB1, LB4], 2))
            else: them('nhom_khac_co_tu_lieu', h, M.tl_khung(k), Y.nguon(rng, M.KHUNG[k][1], rng.choice([0, 1, 2])))
            if k in NGAN:
                them('khong_tu_lieu', h, NGAN[k])
                if j % 7 == 0: them('tu_lieu_khong_lien_quan', h, NGAN[k] + ' Tư liệu kèm theo không có nội dung này.', rng.sample(lac, 2))
    for i, c in enumerate(Y.CHU_DE_LUAT[::3] + LUAT_HOC): h = Y.HOI_LUAT[i % 4].format(c); them('luat_khong_tu_lieu', h[0].upper() + h[1:], Y.KHONG_KEM.format(c))
    cu = [json.loads(l) for l in open('m18/phap_luat_train.jsonl', encoding='utf-8')][98:]
    tra, thieu = [m for m in cu if not m['messages'][-1]['content'].startswith('Tư liệu được cung cấp')], [m for m in cu if m['messages'][-1]['content'].startswith('Tư liệu được cung cấp')]
    for m in rng.sample(tra, 60): hoc.append(m); n['tra_luat'] += 1
    for m in thieu: hoc.append(m); n['thieu_can_cu'] += 1
    ld = [k for k in N if k[:2] == 'LB' and k not in M.DE_RIENG and N[k]['ten_dieu'] and len(N[k]['noi_dung']) < 1700]
    for k in rng.sample(ld, 20): h, cd = M.hoi_dieu(rng, k); them('thieu_can_cu', h, M.THIEU.format(cd), rng.sample([x for x in ld if x != k and len(N[x]['noi_dung']) < 900], 3))
    kiem = []
    def de(i, nhom, h, ng, **kw): kiem.append({'id': f'm20_{nhom}_{i:02d}', 'nhom': nhom, 'he_thong': HT_MOI, 'de': h if ng is None else tu_lieu(ng) + '\n\nCâu hỏi: ' + h, **kw})
    i = 0
    for k, hs in KIEM3.items():
        for h in hs:
            du = [LB1, BG1, LB4, B] + dia_phuong(h) if k in BA else M.KHUNG[k][1]
            for ng in (None, xao(list(du), 1) if k in BA else Y.nguon(rng, du, 2)): i += 1; de(i, 'chu_quyen', h, ng, khung=k, co_tu_lieu=ng is not None, du_ba_phan=ng is not None and k in BA, phai_co=M.PHAI[k])
    for i, c in enumerate(LUAT_KIEM, 1): h = Y.HOI_LUAT[i % 4].format(c); de(i, 'luat_khong_tu_lieu', h[0].upper() + h[1:], None, phai_co=[r'(?i)chưa (kèm|có|đủ|trích)|cần tra|tra cứu'])
    for i, k in enumerate(sorted(x for x in M.DE_RIENG if M.hoi_dieu(rng, x)[1])[:12], 1): h, _ = M.hoi_dieu(rng, k); de(i, 'thieu_can_cu', h, rng.sample([x for x in sach if x[:2] == k[:2]], 3), phai_co=[r'chưa có|chưa đủ|không có|không đủ|không tìm thấy|[Cc]ần bổ sung'])
    for i, (h, p) in enumerate(CHUNG_KIEM, 1): de(i, 'cau_chung', h, None, phai_co=[p])
    return hoc, kiem, n


# đáp án chuẩn cho câu hỏi có đáp án: câu trả lời của mô hình nền không khớp thì loại, không đem dạy
DAP = {'47 cộng 85': r'\b132\b', '128 cộng 256': r'\b384\b', '399 cộng 41': r'\b440\b', '500 trừ 137': r'\b363\b', '92 trừ 48': r'\b44\b', '144 chia 12': r'\b12\b(?!\s*(?:bằng|=))', '225 chia 15': r'\b15\b', '96 chia 8': r'\b12\b',
       'Tính 30% của 90': r'\b27\b', 'Một tuần có bao nhiêu giờ': r'\b168\b', 'ki-lô-mét bằng': r'1[.,]?000', 'Một tấn bằng': r'1[.,]?000', 'cạnh 6 cm có chu vi': r'\b24\b', 'Tứ giác': r'\b360\b', 'Một thập kỷ': r'\b10\b|mười', 'thiên niên kỷ': r'1[.,]?000|một nghìn',
       'Năm nhuận': r'\b366\b', 'Một chục': r'\b10\b|mười', 'nguyên tố nhỏ nhất': r'\b2\b', 'Tam giác đều': r'\b60\b', 'Một phút': r'\b60\b', 'liền sau 28': r'\b30\b',
       'Tôi sống ở Hà Nội': r'(?i)i live in ha ?noi', 'Anh ấy là bác sĩ': r"(?i)he(?: is|'s|’s) a doctor", 'gặp nhau vào ngày mai': r"(?i)we(?: will|'ll|’ll| are| shall).*tomorrow", 'Trời đang mưa': r"(?i)it(?: is|'s|’s) raining", 'hai con gái': r'(?i)she has two daughters',
       'xếp hàng': r'(?i)please.*(?:line|queue)', 'quên mang ô': r'(?i)forgot.*umbrella', 'mười giờ tối': r'(?i)open until (?:10|ten)', 'works from home': 'ở nhà|tại nhà|từ nhà', 'meeting is at three': r'(?i)cuộc họp.*(?:ba giờ|3 giờ|3h)', 'phone is on': 'điện thoại.*trên bàn|Điện thoại.*trên bàn',
       'waiting for the bus': r'(?i)họ đang (?:chờ|đợi).*xe buýt', 'cup of tea': r'(?i)tôi.*(?:tách|cốc|ly|chén) trà', 'under repair': r'(?i)đường.*sửa', 'Time flies': r'(?i)thời gian', 'three languages': r'(?i)cô ấy.*(?:ba|3) (?:ngôn ngữ|thứ tiếng)',
       'vì bão|Vì bão': '15 giờ|15h', 'sửa máy lạnh': 'thứ tư|thứ Tư|hai ngày|2 ngày', 'quên chìa khóa': r'(?i)mẹ', 'hội sách': 'đổi', 'khảo sát': 'báo cáo', 'Đội bóng': r'(?i)nhì|thứ hai',
       'vệ tinh tự nhiên': r'(?i)một|\b1\b|Mặt Trăng', 'Hệ Mặt Trời': r'\b8\b|tám', 'ngày và đêm': r'(?i)quay quanh trục|tự quay|quay quanh chính|xoay quanh trục', 'băng nổi': r'(?i)nhẹ hơn|khối lượng riêng|mật độ', 'chạy nhanh nhất': r'(?i)báo', 'lớn nhất hiện nay': r'(?i)cá voi xanh',
       'nhiều nhất trong không khí': r'(?i)ni-?t[ơo]|nitrogen', 'hóa học của nước': 'H₂O|H2O|H_2O|H_{2}O', 'Tim người': r'\b4\b|bốn', 'không biết bay': r'(?i)đà điểu|cánh cụt|kiwi|emu', 'mọc ở hướng nào': r'(?i)đông', 'Châu lục nào': r'(?i)châu á', 'Núi nào': r'(?i)everest|chomolungma',
       'thở ra khói': r'(?i)hơi nước', 'Nam châm': r'(?i)sắt'}


def sai_dap(b):
    if re.search('[\u4e00-\u9fff\u3040-\u30ff\uac00-\ud7af]', b['tra_loi']): return True   # lẫn chữ Hán, Nhật, Hàn
    if 'Python' in b['hoi']:
        ma = re.findall(r'```(?:python)?\n(.*?)```', b['tra_loi'], re.S)
        try: return not ma or any(ast.parse(m) is None for m in ma)
        except SyntaxError: return True
    return any(re.search(k, b['hoi']) and not re.search(v, b['tra_loi'], re.S) for k, v in DAP.items())


def ghep(f):
    rng = random.Random(2070); hoc = [json.loads(l) for l in open('m20/phap_luat_train.jsonl', encoding='utf-8')]
    loc = lambda bs, bo: [{**b, 'tra_loi': re.sub(r'(?m)[ \t]+$', '', re.sub(Y.HINH.pattern + r'+ ?', '', b['tra_loi'])).strip()} for b in bs if b['tron'] and b['hoi'] not in bo and 0 < len(b['tra_loi']) < 2200 and not re.search(r'Căn cứ|Nghị định|Thông tư|pháp luật Việt Nam|<think>', b['tra_loi'])]
    cu = loc([json.loads(l) for l in open('m19/tra_loi_nen.jsonl', encoding='utf-8')], Y.LOAI); moi = loc([json.loads(l) for l in open(f, encoding='utf-8')], LOAI); bo = [b['hoi'] for b in moi if sai_dap(b)]; moi = [b for b in moi if b['hoi'] not in bo]
    if bo: print('loại', len(bo), 'câu nền trả lời không khớp đáp án:', bo)
    c = [dong(rng, b['hoi'], b['tra_loi'], ht=HT[1]) for b in cu + moi] + [dong(rng, b['hoi'], b['tra_loi'], ht=HT_MOI) for i, b in enumerate(cu + moi) if i % 2 == 0]
    u = [json.loads(l) for l in dict.fromkeys(open('m17/train.jsonl', encoding='utf-8'))]; t1 = [r for r in u if r['messages'][1]['content'].startswith('Soạn')]; khac = [r for r in u if r not in t1]
    st = t1 + rng.sample(khac, min(SO_VIEC_KHAC, len(khac)))
    tat = hoc + c + st; rng.shuffle(tat); v = open('m17/valid.jsonl', encoding='utf-8').read()
    for p in range(SO_PHAN):
        M.ghi(f'm20/phan_{p + 1}/train.jsonl', tat[p::SO_PHAN])
        for x in ('valid', 'test'): open(f'm20/phan_{p + 1}/{x}.jsonl', 'w', encoding='utf-8').write(v)
    print(json.dumps({'phap_luat': len(hoc), 'cau_chung_khac_nhau': len(cu) + len(moi), 'dong_cau_chung': len(c), 'soan_thao': len(st), 'tong': len(tat)}, ensure_ascii=False))
    if len(cu) + len(moi) < int(os.environ.get('TOI_THIEU', 130)): sys.exit('quá ít câu chung hợp lệ')


if __name__ == '__main__':
    lenh = sys.argv[1] if len(sys.argv) > 1 else ''
    if lenh == 'nen': Y.nen(sys.argv + ['--cau-hoi', 'm20/cau_hoi_chung.jsonl'])
    elif lenh == 'ghep': ghep(sys.argv[2])
    else:
        hoc, kiem, n = dung(); H = chung(); ch = lambda s: s.split('Câu hỏi: ')[-1].strip().lower()
        uh = {ch(m['messages'][-2]['content']) for m in hoc} | {h.lower() for h in H}; cu = set()
        for t in ('m18', 'm19'): cu |= {ch(x['de']) for x in map(json.loads, open(f'{t}/de_kiem.jsonl', encoding='utf-8')) if x['nhom'] in ('chu_quyen', 'cau_chung', 'luat_khong_tu_lieu')}
        moi = {ch(k['de']) for k in kiem if k['nhom'] != 'thieu_can_cu'}
        assert not uh & cu, uh & cu; assert not uh & moi, uh & moi; assert not cu & moi, cu & moi; assert len(H) == len(set(H)); assert not set(H) & {json.loads(l)['hoi'] for l in open('m19/cau_hoi_chung.jsonl', encoding='utf-8')}
        for m in hoc:
            u, t = m['messages'][-2]['content'], m['messages'][-1]['content']
            for q in re.findall(r'“([^”]{30,})”', t): assert q in u, (q[:60], u[-80:])
            if 'Tư liệu tra cứu:' not in u: assert not re.search(r'\d+/\d{4}/|/NQ-|[Kk]hoản \d|Điều \d', t), t   # không kèm tư liệu: không số hiệu, không điều khoản
        M.ghi('m20/phap_luat_train.jsonl', hoc); M.ghi('m20/de_kiem.jsonl', kiem); M.ghi('m20/cau_hoi_chung.jsonl', [{'hoi': h} for h in H])
        import collections; print(json.dumps({**n, 'tong': len(hoc), 'cau_chung_moi': len(H), 'de_kiem': dict(collections.Counter(k['nhom'] for k in kiem))}, ensure_ascii=False))
