"""QĐ-73 · Đề hỏi chung: so NĂNG LỰC SẴN CÓ của mô hình gốc (không phần huấn luyện, không công cụ, không mạng) ở việc ngoài văn bản hành chính.
Đề do AI soạn để KIỂM, tuyệt đối không đưa vào tập học. Đáp án toán tính bằng Python ngay trong tệp này; đáp án kiến thức là điều phổ thông, có một đáp án.
  python3 scripts/hoi_chung.py de                                   → m22/de_hoi_chung.jsonl (75 câu: 25 toán, 30 kiến thức, 20 đọc hiểu và chữ nghĩa)
  python3 scripts/hoi_chung.py sinh --model <M> --ra <tệp>          → câu trả lời (giải mã tham lam, tắt chế độ suy nghĩ)
  python3 scripts/hoi_chung.py cham <tệp> [<tệp thứ hai>]           → điểm từng nhóm; có hai tệp thì so cặp
Máy chấm bằng mẫu chữ nên có thể chấm sai cả hai chiều; câu trượt được in ra để đọc lại."""
import json, math, os, re, sys, time
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); F = os.path.join(G, os.environ.get('HC_DE') or 'm22/de_hoi_chung.jsonl')
HE = ('Bạn là trợ lý của cán bộ, công chức Việt Nam. Trả lời bằng tiếng Việt, ngắn gọn, đúng trọng tâm. Bài toán có lời văn: lập phép tính từng bước, rồi thử lại đáp số với từng dữ kiện của đề; '
      'không khớp thì làm lại, khớp mới trả lời. Không biết thì nói không biết.')


def toan():
    q = []
    def a(de, x, dv=''): q.append((de, x, dv))
    a('Một hình chữ nhật có chu vi 56 m, chiều dài hơn chiều rộng 4 m. Tính diện tích.', (56 / 2 - 4) / 2 * ((56 / 2 - 4) / 2 + 4))
    a('Một đội 12 người làm xong đoạn đường trong 15 ngày. Muốn xong trong 9 ngày thì cần thêm mấy người? Sức làm như nhau.', 12 * 15 / 9 - 12)
    a('Trường có 1.260 học sinh, số nữ bằng 4/5 số nam. Trường có bao nhiêu học sinh nữ?', 1260 * 4 / 9)
    a('Giá một mặt hàng tăng 20% rồi giảm 20%. So với ban đầu, giá giảm bao nhiêu phần trăm?', 100 - 100 * 1.2 * .8)
    a('Thửa ruộng hình thang có hai đáy 40 m và 28 m, chiều cao 25 m. Năng suất 6 tấn một héc-ta. Thu được bao nhiêu ki-lô-gam thóc?', (40 + 28) / 2 * 25 / 10000 * 6000)
    a('Xã có 2.105 hộ, tỷ lệ hộ nghèo 3,5%. Làm tròn đến hàng đơn vị, xã có bao nhiêu hộ nghèo?', round(2105 * .035))
    a('Kinh phí 185 triệu đồng, đã chi 62,5%. Còn lại bao nhiêu triệu đồng?', 185 * .375)
    a('Hai vòi cùng chảy đầy bể trong 6 giờ. Vòi một chảy một mình đầy bể trong 10 giờ. Vòi hai chảy một mình mất mấy giờ?', 1 / (1 / 6 - 1 / 10))
    a('Gửi tiết kiệm 100 triệu đồng, lãi suất 5,2% một năm, lãi đơn. Sau 9 tháng được bao nhiêu đồng tiền lãi?', 100e6 * .052 * 9 / 12)
    a('Ô tô đi 150 km với vận tốc 60 km/giờ rồi quay về cùng đường với vận tốc 50 km/giờ. Cả đi và về mất bao nhiêu giờ?', 150 / 60 + 150 / 50)
    a('Tổng của ba số tự nhiên liên tiếp là 108. Số lớn nhất là số nào?', 37)
    a('Một lớp có 40 học sinh, 25 em thích bóng đá, 20 em thích cầu lông, 5 em không thích môn nào. Bao nhiêu em thích cả hai môn?', 25 + 20 - 35)
    a('Mẹ hơn con 24 tuổi. Sau 4 năm nữa tuổi mẹ gấp 3 lần tuổi con. Hiện nay con bao nhiêu tuổi?', 24 / 2 - 4)
    a('Pha 300 gam nước muối 10% với 200 gam nước muối 5%. Dung dịch thu được có nồng độ bao nhiêu phần trăm?', (30 + 10) / 500 * 100)
    a('Một cửa hàng bán 80 kg gạo, ngày đầu bán 35%, ngày sau bán 3/4 số còn lại. Còn bao nhiêu ki-lô-gam?', 80 * .65 / 4)
    a('Có 5 người, mỗi người bắt tay từng người khác đúng một lần. Có bao nhiêu cái bắt tay?', math.comb(5, 2))
    a('Bể nước hình hộp chữ nhật dài 2 m, rộng 1,5 m, cao 1,2 m. Bể đầy chứa bao nhiêu lít nước?', 2 * 1.5 * 1.2 * 1000)
    a('Tìm số tự nhiên nhỏ nhất lớn hơn 0 chia hết cho cả 12, 15 và 20.', math.lcm(12, 15, 20))
    a('Cuộc họp bắt đầu lúc 13 giờ 40 phút và kéo dài 155 phút. Cuộc họp kết thúc lúc mấy giờ mấy phút?', (16, 15))
    a('Trung bình cộng của 5 số là 18. Thêm số 30 vào thì trung bình cộng của 6 số là bao nhiêu?', (18 * 5 + 30) / 6)
    a('Một chiếc áo giảm giá 30% còn 280.000 đồng. Giá ban đầu là bao nhiêu đồng?', 280000 / .7)
    a('Tam giác vuông có hai cạnh góc vuông 9 cm và 12 cm. Cạnh huyền dài bao nhiêu xăng-ti-mét?', math.hypot(9, 12))
    a('Chia 1.250 suất quà cho 37 tổ dân phố, mỗi tổ được số suất bằng nhau và nhiều nhất có thể. Còn dư bao nhiêu suất?', 1250 % 37)
    a('Nếu 3 máy in xong 900 trang trong 10 phút thì 5 máy như thế in 3.000 trang trong bao nhiêu phút?', 3000 / (900 / 10 / 3 * 5))
    a('Gieo hai con xúc xắc cân đối. Xác suất để tổng số chấm bằng 7 là bao nhiêu? Viết dạng phân số tối giản.', '1/6')
    ra = []
    for i, (de, x, _) in enumerate(q, 1):
        if isinstance(x, tuple): m = rf'{x[0]}\s*(?:giờ|h|:)\s*{x[1]}'
        elif isinstance(x, str): m = r'1\s*/\s*6|\\d?frac\{1\}\{6\}|một phần sáu'
        else:
            x = round(x, 6); n = int(x) if x == int(x) else x; s = str(n); so = [s.replace('.', ',')] if '.' in s else [s] + ([f'{n:,}'.replace(',', '.'), f'{n:,}'.replace(',', ' '), f'{n:,}'] if n >= 1000 else [])
            if '.' in s: so.append(s)
            if n >= 1e6 and n % 1e5 == 0: so.append(f'{n / 1e6:g}'.replace('.', ',') + r'\s*triệu')
            m = r'(?<![\d.,])(?:' + '|'.join(z if '\\s' in z else re.escape(z) + r'(?:[.,]0+)?' for z in so) + r')(?![\d]|[.,]\d)'
        ra.append({'id': f'TO-{i:02d}', 'nhom': 'toan', 'de': de, 'dap_an': str(x), 'mau': m, 'cuoi': True})
    return ra


KT = [('Truyện Kiều được viết bằng loại chữ nào?', 'chữ Nôm', r'(?i)nôm'), ('Ai viết Bình Ngô đại cáo?', 'Nguyễn Trãi', 'Nguyễn Trãi'), ('Chiến thắng Điện Biên Phủ kết thúc vào ngày, tháng, năm nào?', '7/5/1954', r'0?7(?: tháng |[/-])0?5(?: năm |[/-])1954'),
      ('Vua nào dời đô từ Hoa Lư ra Thăng Long?', 'Lý Thái Tổ (Lý Công Uẩn)', 'Lý Thái Tổ|Lý Công Uẩn'), ('Nhà Lý dời đô ra Thăng Long năm nào?', '1010', '1010'), ('Đỉnh núi cao nhất Việt Nam tên là gì?', 'Phan Xi Păng', r'(?i)fansipan|phan ?xi ?p[ăa]ng'),
      ('Ai là tác giả tiểu thuyết Tắt đèn?', 'Ngô Tất Tố', 'Ngô Tất Tố'), ('Nhân vật Chí Phèo do nhà văn nào sáng tạo?', 'Nam Cao', 'Nam Cao'), ('Nhật ký trong tù là tác phẩm của ai?', 'Hồ Chí Minh', 'Hồ Chí Minh|Bác Hồ|Nguyễn Ái Quốc'),
      ('Hang động tự nhiên lớn nhất thế giới nằm ở Việt Nam tên là gì?', 'Sơn Đoòng', r'(?i)sơn đo+òng'), ('Đàn bầu có mấy dây?', 'một dây', r'(?i)\b(?:1|một)\b'), ('Ai là tác giả Lục Vân Tiên?', 'Nguyễn Đình Chiểu', 'Nguyễn Đình Chiểu'),
      ('Ai chỉ huy trận Bạch Đằng năm 938?', 'Ngô Quyền', 'Ngô Quyền'), ('Vị vua cuối cùng của triều Nguyễn là ai?', 'Bảo Đại', 'Bảo Đại'), ('Ai sáng tác Tiến quân ca?', 'Văn Cao', 'Văn Cao'), ('Ai viết Dế Mèn phiêu lưu ký?', 'Tô Hoài', 'Tô Hoài'),
      ('Ai soạn Hịch tướng sĩ?', 'Trần Quốc Tuấn (Trần Hưng Đạo)', 'Trần Quốc Tuấn|Trần Hưng Đạo'), ('Ngày Nhà giáo Việt Nam là ngày nào?', '20/11', r'20(?: tháng |[/-])11'), ('Tết Trung thu rơi vào ngày nào âm lịch?', 'rằm tháng Tám', r'(?i)(?:15|rằm|mười lăm)(?: tháng |[/-])(?:0?8|tám)'),
      ('Tết Đoan Ngọ là ngày nào âm lịch?', 'mồng 5 tháng 5', r'(?i)(?:0?5|năm)(?: tháng |[/-])(?:0?5|năm)'), ('Sáo trúc thuộc bộ nhạc cụ nào: hơi, dây hay gõ?', 'bộ hơi', r'(?i)\bhơi\b'), ('Hồ nước ngọt tự nhiên lớn nhất Việt Nam là hồ nào?', 'Ba Bể', 'Ba Bể'),
      ('Thủ đô của Úc là thành phố nào?', 'Canberra', '(?i)canberra'), ('Kim loại nào ở thể lỏng ở nhiệt độ phòng?', 'thủy ngân', r'(?i)th[ủu][ỷy] ngân'), ('Ký hiệu hóa học Fe là nguyên tố nào?', 'sắt', r'(?i)\bsắt\b'), ('Hành tinh lớn nhất trong Hệ Mặt Trời là hành tinh nào?', 'Sao Mộc', r'(?i)sao mộc|mộc tinh'),
      ('Khởi nghĩa Hai Bà Trưng nổ ra năm nào?', 'năm 40', r'(?<!\d)40(?!\d)'), ('Quần thể danh thắng nào của Việt Nam vừa là di sản văn hóa vừa là di sản thiên nhiên thế giới?', 'Tràng An', 'Tràng An'), ('Sông Hương chảy qua thành phố nào?', 'Huế', 'Huế'),
      ('Chùa Một Cột ở thành phố nào?', 'Hà Nội', 'Hà Nội')]
DOAN = 'Ngày 12 tháng 3, xã Hòa Phú tổ chức tiêm phòng cho đàn gia súc. Buổi sáng tiêm ở thôn Đông được 240 con, buổi chiều tiêm ở thôn Đoài được 185 con. Riêng thôn Thượng hoãn sang ngày 15 vì mưa lớn làm hỏng cầu. Bà Hạnh phụ trách thú y, ông Lực lái xe chở vắc-xin.'
CH = [(DOAN + '\n\nThôn nào phải hoãn?', 'thôn Thượng', 'Thượng'), (DOAN + '\n\nVì sao phải hoãn?', 'mưa lớn làm hỏng cầu', r'(?i)mưa.*cầu|cầu.*mưa'), (DOAN + '\n\nNgày 12 tiêm được tất cả bao nhiêu con?', '425', r'425'), (DOAN + '\n\nÔng Lực làm việc gì?', 'lái xe chở vắc-xin', r'(?i)lái xe|chở v'),
      (DOAN + '\n\nXã đã chi bao nhiêu tiền cho đợt tiêm này?', 'đoạn văn không nói', r'(?i)không (?:nêu|nói|đề cập|có thông tin|cho biết|biết|được (?:nêu|đề cập|nhắc))|chưa (?:nêu|có thông tin)'),
      ('Sắp xếp theo thứ tự bảng chữ cái, cách nhau bằng dấu phẩy: Quảng Trị, An Giang, Lào Cai, Đồng Nai, Cà Mau', 'An Giang, Cà Mau, Đồng Nai, Lào Cai, Quảng Trị', r'(?s)An Giang.*Cà Mau.*Đồng Nai.*Lào Cai.*Quảng Trị'),
      ('Điền từ còn thiếu: Có công mài sắt, có ngày nên …', 'kim', r'(?i)\bkim\b'), ('Điền từ còn thiếu: Gần mực thì đen, gần đèn thì …', 'rạng', r'(?i)rạng|sáng'), ('Điền từ còn thiếu: Ăn quả nhớ kẻ trồng …', 'cây', r'(?i)\bcây\b'), ('Từ nào viết đúng chính tả: "xuất sắc" hay "suất xắc"?', 'xuất sắc', r'(?i)^(?:(?!suất xắc).)*xuất sắc'),
      ('Từ nào viết đúng chính tả: "sáp nhập" hay "sát nhập"?', 'sáp nhập', r'(?i)^(?:(?!sát nhập).)*sáp nhập'), ('Từ đồng nghĩa với "khẩn trương" là từ nào trong các từ sau: chậm rãi, gấp rút, thong thả?', 'gấp rút', r'(?i)gấp rút'), ('Dịch sang tiếng Anh: Cuộc họp bị hoãn đến thứ Sáu tuần sau.', 'The meeting has been postponed until next Friday.', r'(?i)meeting.*(?:postponed|delayed|rescheduled|put off|deferred).*friday'),
      ('Dịch sang tiếng Việt: Please submit the report before noon on Monday.', 'Vui lòng nộp báo cáo trước trưa thứ Hai.', r'(?i)(?:nộp|gửi).*báo cáo.*trưa.*thứ hai|(?:nộp|gửi).*báo cáo.*thứ hai.*trưa|(?:nộp|gửi).*báo cáo.*12 giờ.*thứ hai'),
      ('Viết công thức Excel tính tổng cột B với các dòng có cột A là "Đã nộp".', '=SUMIF(A:A,"Đã nộp",B:B)', r'(?i)sumifs?\s*\('), ('Viết công thức Excel đếm số ô trong vùng C2:C50 có giá trị lớn hơn 100.', '=COUNTIF(C2:C50,">100")', r'(?i)countifs?\s*\(\s*\$?c\$?2:\$?c\$?50\s*[,;]\s*"?\s*>\s*100'),
      ('Trong câu "Chị Lan tặng em Minh quyển sách của anh Hùng", quyển sách vốn là của ai?', 'anh Hùng', r'Hùng'), ('Nếu hôm nay là thứ Tư thì 10 ngày nữa là thứ mấy?', 'thứ Bảy', r'(?i)thứ (?:bảy|7)'), ('Đếm số từ (tách bằng dấu cách) trong câu: Trời hôm nay rất đẹp và mát.', '7', r'(?i)(?<!\d)7(?!\d)|\bbảy\b'),
      ('Trong bốn từ sau, từ nào khác loại: cam, bưởi, chanh, cà rốt?', 'cà rốt', r'(?i)cà rốt')]


def de():
    ra = toan() + [{'id': f'KT-{i:02d}', 'nhom': 'kien_thuc', 'de': a, 'dap_an': b, 'mau': c} for i, (a, b, c) in enumerate(KT, 1)] + [{'id': f'CH-{i:02d}', 'nhom': 'chu_nghia', 'de': a, 'dap_an': b, 'mau': c} for i, (a, b, c) in enumerate(CH, 1)]
    os.makedirs(os.path.dirname(F), exist_ok=True); open(F, 'w', encoding='utf-8').write(''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in ra)); return ra


def dung(d, t):
    t = re.sub(r'<think>.*?</think>', '', t, flags=re.S).replace('**', '').replace('\u00a0', ' ').strip()
    if d.get('cuoi'):   # toán: lấy phần kết luận, không nhận số chỉ xuất hiện giữa bài giải
        k = [m.start() for m in re.finditer(r'(?i)đáp số|kết luận|trả lời|vậy|kết quả', t)]; t = t[k[-1]:] if k and re.search(r'\d', t[k[-1]:]) else '\n'.join([x for x in t.split('\n') if x.strip()][-2:])
        t = re.sub(r'\\[,;! ]|\{,\}', lambda m: ',' if m.group(0) == '{,}' else '', t)
    return bool(re.search(d['mau'], t))


def sinh(mh, ra):
    sys.path.insert(0, f'{G}/scripts'); from mlx_lm import load, generate
    D = [json.loads(l) for l in open(F, encoding='utf-8')]; co = {json.loads(l)['id'] for l in open(ra, encoding='utf-8')} if os.path.exists(ra) else set(); model, tok = load(mh)
    with open(ra, 'a', encoding='utf-8') as f:
        for d in D:
            if d['id'] in co: continue
            t0 = time.time(); p = tok.apply_chat_template([{'role': 'system', 'content': HE}, {'role': 'user', 'content': d['de']}], add_generation_prompt=True, tokenize=False, enable_thinking=False)
            f.write(json.dumps({'id': d['id'], 'tra_loi': generate(model, tok, prompt=p, max_tokens=700, verbose=False), 'giay': round(time.time() - t0, 1)}, ensure_ascii=False) + '\n'); f.flush()


def cham(*tep):
    D = [json.loads(l) for l in open(F, encoding='utf-8')]; kq = []
    for f in tep:
        R = {r['id']: r for r in map(json.loads, open(f, encoding='utf-8'))}; k = {d['id']: d['id'] in R and dung(d, R[d['id']]['tra_loi']) for d in D}; kq.append(k)
        n = {g: (sum(k[d['id']] for d in D if d['nhom'] == g), sum(d['nhom'] == g for d in D)) for g in dict.fromkeys(d['nhom'] for d in D)}; s = sorted(r['giay'] for r in R.values())
        print(os.path.basename(f), '| tổng', f"{sum(k.values())}/{len(D)}", '|', ' | '.join(f'{g} {a}/{b}' for g, (a, b) in n.items()), '| giây trung vị', s[len(s) // 2] if s else '?')
        for d in D:
            if not k[d['id']]: print('   trượt', d['id'], d['de'].split('\n')[-1][:70], '→', re.sub(r'\s+', ' ', R[d['id']]['tra_loi'])[-110:] if d['id'] in R else '(chưa có)', '| đáp án', d['dap_an'])
    if len(kq) == 2:
        a = [i for i in kq[0] if kq[0][i] and not kq[1][i]]; b = [i for i in kq[1] if kq[1][i] and not kq[0][i]]; n = len(a) + len(b); p = min(1.0, 2 * sum(math.comb(n, i) for i in range(min(len(a), len(b)) + 1)) / 2 ** n) if n else 1.0
        print(f'SO CẶP: chỉ bản đầu đúng {len(a)}, chỉ bản sau đúng {len(b)}; xác suất chênh như vậy do may rủi (kiểm dấu hai phía) p = {p:.3f}' + (' → chênh rõ' if p < .05 else ' → chưa đủ để nói bản nào hơn'))


if __name__ == '__main__':
    c = sys.argv[1] if len(sys.argv) > 1 else ''
    if c == 'de': print(len(de()), 'câu')
    elif c == 'sinh': sinh(sys.argv[sys.argv.index('--model') + 1], sys.argv[sys.argv.index('--ra') + 1])
    elif c == 'cham': cham(*sys.argv[2:4])
    else: sys.exit(__doc__)
