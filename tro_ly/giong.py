"""QĐ-89 · Thước "giọng ghi chú": tìm trong thân văn bản những dấu vết của lời giao việc chép thẳng vào, kể cả kiểu chưa từng gặp. Không so với danh sách chữ đã biết mà so với cách viết của văn bản thật.
soi(bài, yêu cầu gốc) → {'dan': [câu là lời dặn], 'tat': [chữ viết tắt], 'nhan': [nhãn đầu dòng của người giao], 'noi': [lời nói thường]}"""
import re
import chu_tat, loi_dan
NN = re.compile(r'(?:Nơi|NƠI)\s+(?:nhận|NHẬN)\s*[:;.]|-?\s*Như\s+(?:trên|kính\s+gửi|Điều\s+\d)\s*[;,]')
TAT_THAT = chu_tat.GIU | set('HĐND UBND MTTQ HTX THCS THPT TNCS KTTH BCĐ NĐ QĐ CP TTg NQ TT CT TB KH TW QH HĐTV HĐQT KCN KCX KTTĐ ATTP PCCC BHXH BHYT NSNN CSDL CNTT TTHC DNNN VBHN PGS TS ThS GS CN KS BS CKI CKII GTGT TNDN TNCN MST KT TM TL TUQ III VIII XIII'.split())
NOI = re.compile(r'(?i)(?<![\wÀ-ỹ])(?:nhé|nha|ơi|làm\s+giúp|viết\s+giúp|cái\s+(?:công\s+văn|thông\s+báo|này|kia|vụ)|mấy\s+(?:cái|năm\s+tới|báo|chỗ)|xem\s+(?:xong|rồi)|thế\s+nào\s+rồi|cứ\s+(?:đúng|thế|theo)|họ\s+còn|chỗ\s+này|dự\s+án\s+ở\s+đây|né\s+việc|soi\s+(?:gian|kỹ|hàng)|vá\s+(?:kẽ|lỗ|sơ)|gỡ\s+(?:khó|vướng)\s+(?:cho|về)|đùn\s+việc|lo\s+(?:nhân|tiền|chỗ)|xử\s+(?:nghiêm|người)|rà\s+(?:lại|việc|kết)|(?<!đôn )đốc\s+(?:các|thúc)|bớt\s+được|to\s+quá|luôn\s+cho|cốt\s+(?:để|là)|xem\s+xong|dặn\s+(?:thêm|là)|ở\s+đây\s+là|gom\s+(?:các|lại|về)|thấy\s+kẽ|cho\s+(?:nhanh|xong|hợp)|đâu\s+(?:ra|vào)|chỗ\s+(?:khó|vướng|yếu|nào)|làm\s+cho\s+(?:xong|rõ)|né\s+tránh\s+việc|bàn\s+việc|có\s+tiền\s+cho|đại\s+ý|bên\s+(?:họ|mình|bạn)|kêu\s+(?:cứu|ca|khó)|còn\s+kẹt|kéo\s+(?:các\s+)?cơ\s+quan|cái\s+(?:gì|nào)|kiểu\s+gì|ra\s+sao|đến\s+đâu|thế\s+nào|chuyện|đỡ\s+(?:tiền|tốn|phải)|(?<!xây )(?<!Xây )dựng\s+(?:đề|dự|kế)|chắp\s+bút|nhớ\s+(?:là|gửi|tính|ghi)|chia\s+nhau|đứng\s+ra|làm\s+luôn|đấy|thôi\s+không|tự\s+đẻ)(?![\wÀ-ỹ])')
def than(t):
    m = NN.search(t); t = t[:m.start()] if m else t; i = t.find('Kính gửi'); j = t.find('\n\n', i) if i >= 0 else -1
    if j < 0:
        k = re.search(r'(?m)^(?:Ngày|Tại|Sáng|Chiều|Thực\s+hiện|Xét|Căn|Để|Theo|Trong|\d+[.)])\s', t); j = k.start() if k else min(260, len(t))
    return t[j:]
def soi(t, de=''):
    b = than(t); D = [d for d in b.split('\n') if d.strip()]; bg = lambda d: re.sub(r'^\s*(?:[-–+•*]\s*|\d{1,2}[.)]\s*|[a-zđ][.)]\s*)*', '', d); chu_hoa = [d for d in D if not d.isupper()]; s = '\n'.join(chu_hoa)
    s2 = re.sub(r'\d+[a-z]?(?:-\d{4})?/(?:\d{4}/)?[A-ZĐ][\w&Đ.-]*(?:\s?-\s?[A-ZĐ][\w&Đ.]*)*|\([^()\n]{1,12}\)|[A-Z]?\d\w*[A-Z]\w*', ' ', s)
    tat = [m[0] for m in re.finditer(r'(?<![\wÀ-ỹ/&.-])[A-ZĐ]{2,7}(?:&[A-ZĐ]+)?(?![\wÀ-ỹ/&]|-[A-ZĐ])', s2) if m[0] not in TAT_THAT and not re.fullmatch('[IVXLC]+', m[0])]
    tat += [m[0] for m in chu_tat.NGAN.finditer(s2) if not re.fullmatch(r'(?:km|m|tỷ|kg|ha|v)/\w+', m[0], re.I) and len(m[2]) + len(m[1]) > 1 and not re.match(r'(?:và|km|m\d|h|s)$', m[2])] + re.findall(r'(?<![\wÀ-ỹ/])[Kk]o(?![\wÀ-ỹ/])', s2) + re.findall(r'(?<![\wÀ-ỹ])T\d{1,2}(?:/20\d\d)?(?![\w/])|(?<![\w.])Q\.\s?I[IV]*(?![\w])', s2)
    nhan = []
    for d in chu_hoa:
        x = bg(d); m = re.match(r'(\[[^\]\n]{2,30}\]|(?:KN|B|M)\s?\d{1,2}|[^:>\n;,.–]{2,30}?(?:,\s+(?:việc|ý|kiến\s+nghị)\s+\w+)?)\s*(?::|>|\s[–-]|,(?=\s))\s*(?=\S)', x)
        if not m or not de: continue
        n = m[1].strip(' [],'); dau = m[0].strip()[-1:]
        if dau in '–-' and re.search(r'(?:Lao\s+động|[Kk]inh\s+tế|[Cc]hính\s+trị|Than|Bắc|[Bb]ưu\s+chính)$', n): continue      # "Bộ Lao động - Thương binh và Xã hội": gạch nối trong tên, không phải nhãn
        if (dau in ':>–-' or re.match(r'(?:KN|B|M)\s?\d|Kiến nghị \d|\[', m[0])) and re.search(r'(?m)(?:^|[.;]\s|\n)\s*(?:[-–+•*]\s*|\d{1,2}[.)]\s*)?\[?' + re.escape(n) + r'\]?\s*(?:[:>–-]|,)', de) and not re.match(r'(?:Bộ|Sở|Ủy ban|Các|UBND|Chủ tịch|Văn phòng|Về|Đối với|Căn cứ|Trong đó|Cụ thể|Điều|Họ|Mục|\[?HỌ|\[?SỐ|Ông|Bà|Kính)(?![\wÀ-ỹ])', n): nhan.append(m[0].strip())
    # nhãn nằm giữa đoạn ("… Khen: 10 tháng …")
    if de: nhan += [m[1] for m in re.finditer(r'(?<=[.;] )([A-ZĐÀ-Ỹ][^:.;,\n]{2,24}?):\s', s) if re.search(r'(?m)(?:^|[.;]\s)\s*(?:[-–+•*]\s*)?' + re.escape(m[1]) + r'\s*:', de) and not re.match(r'(?:Bộ|Sở|Ủy|Các|Chủ|Văn|Về\s|Đối\s+với)', m[1]) and not re.search(r'(?:các\s+[Bb]ộ|có)$', m[1])]
    C = re.split(r'(?<=[^\d.\s][^\d.\s]\.)\s+(?=[A-ZĐÀ-Ỹ])|\n', b); dan = [c.strip()[:160] for c in C if loi_dan.la_dan(bg(c)) and not re.search(r'thông\s+báo\s+để|xin\s+thông\s+báo|^\s*(?:Căn\s+cứ|Theo\s+đề\s+nghị|Xét\s)|QUYẾT ĐỊNH|^\s*(?:KT|TM|TL|TUQ)\.', c)]
    return {'dan': dan, 'tat': sorted(set(tat)), 'nhan': nhan, 'noi': [m[0] for m in NOI.finditer(s)]}


_NHAN_MA = re.compile(r'(?m)^(\s*(?:(?:\d{1,2}[.)]|[a-zđ][.)]|[-–+•*])\s*)?)(?:(?:KN|B|M)\s?\d{1,2}|\[(?!Họ|HỌ|SỐ|ĐỊA|NGÀY|SĐT|BIỂN|NGƯỜI)[^\]\n]{2,30}\])\s*[,:>–-]?\s*([a-zà-ỹđA-ZĐÀ-Ỹ])')
def don(t, y, nen='', da_duyet=False):
    """Dọn phần còn sót trong bài: câu là lời dặn thì bỏ; nhãn đánh mã của người giao ("KN1,", "[Vì sao]") thì bỏ nhãn; chữ viết tắt chép từ yêu cầu thì viết đủ. → (bài, [ghi chú cho người soạn])"""
    # da_duyet: người soạn đã duyệt từng dòng trên phiếu, nên "Làm trong thẩm quyền, theo luật" là nội dung, không phải lời dặn
    ghi = []; nn = NN.search(t); t, bo = (t, []) if da_duyet else loi_dan.trong_bai(t, nn); ghi += ['Bỏ câu là lời dặn người soạn: “' + x[:160] + '”' for x in bo]
    nn = NN.search(t); i = nn.start() if nn else len(t); b, d = t[:i], t[i:]; b, n = _NHAN_MA.subn(lambda m: m[1] + m[2].upper(), b)
    if bo and (so_ := [int(x) for x in re.findall(r'(?m)^[ \t]*(\d{1,2})\.[ \t]+\S', b)]) and so_[0] in (1, 2) and all(0 < y_ - x_ <= 1 + len(bo) for x_, y_ in zip(so_, so_[1:])) and so_ != list(range(1, len(so_) + 1)):      # bỏ một mục thì đánh số lại cho liền
        dem_ = iter(range(1, 99)); b = re.sub(r'(?m)^([ \t]*)\d{1,2}(?=\.[ \t]+\S)', lambda m: m[1] + str(next(dem_)), b)
    if n: ghi.append(f'Bỏ {n} nhãn của người giao việc đầu dòng')
    k = b.find('Kính gửi'); k = k if k >= 0 else min(200, len(b)); con = [w for w in dict.fromkeys(soi(b)['tat']) if re.search(r'(?<![\wÀ-ỹ])' + re.escape(w) + r'(?![\wÀ-ỹ])', y)]
    if con:
        s, da, _ = chu_tat.mo(b[k:], nen, ep=True); b = b[:k] + s; ghi += [f'Viết đủ chữ tắt: {a} → {c}' for a, c in da]
    return b + d, ghi
