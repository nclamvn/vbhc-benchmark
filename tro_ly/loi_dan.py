"""QĐ-89 · Nhận lời dặn người soạn lẫn trong yêu cầu hoặc lọt vào bài, dù viết kiểu nào: ai soạn, ai ký, gửi cho ai, cách trình bày, "không ấn định hạn". Lời dặn không phải nội dung văn bản.
la_dan(câu) → lý do hoặc ''; tach(yêu cầu) → (yêu cầu còn lại, [lời dặn]); trong_bai(bài) → (bài, [đã bỏ])."""
import re
_LOAI = r'(?:công\s+văn|công\s+điện|thông\s+báo|quyết\s+định|văn\s+bản|tờ\s+trình|kết\s+luận|dự\s+thảo|bản\s+nháp|CV|CĐ|TB|QĐ|VB)'
_DV = r'(?:Vụ|Phòng|Cục|Chi\s+cục|Tổ|VP|Văn\s+phòng|Sở|Ban|Trung\s+tâm|Bộ\s+phận|Chuyên\s+viên|CV|Anh|Chị|anh|chị|KTTH|KGVX|NC|CN|NN|TH|QHĐP|QHQT|PL|ĐMDN)'
_SOAN = r'(?:soạn|thảo|dự\s+thảo|chắp\s+bút|viết|lên|dựng|làm|chuẩn\s+bị|ra|hoàn\s+thiện|hoàn\s+chỉnh|lo|tham\s+mưu)'
KIEU = [
    ('không có hạn', re.compile(r'(?<![\wÀ-ỹ])[Hh]ạn(?![\wÀ-ỹ])[^.;:\n]{0,40}[:>–]\s*(?:không|chưa|ko)\s+(?:có|ấn\s+định|đặt|nêu|ghi|định)')),
    ('giao soạn', re.compile(r'(?:^|(?:đề\s+nghị|giao|nhờ|phiền|chuyển|;|,)\s+)' + _DV + r'(?![\wÀ-ỹ])[^.;:\n]{0,60}?\s' + _SOAN + r'\s+(?:giúp\s+|gấp\s+|cho\s+(?:tôi|xong)\s+)?(?:(?:cái|một|bản|dự\s+thảo)\s+){0,2}' + _LOAI + r'(?![\wÀ-ỹ])(?!\s+(?:hướng\s+dẫn|quy\s+phạm|chi\s+tiết))')),
    ('giao soạn', re.compile(r'(?<!biên )(?<!hội )(?<!dự )(?:soạn|thảo|chắp\s+bút|viết\s+giúp|làm\s+giúp|soạn\s+giúp|viết\s+hộ)\s*(?:[.;,]|$|\s+(?:giúp|nhé|nha|gấp|hộ))')),
    ('người ký', re.compile(r'(?<![\wÀ-ỹ])(?:trình|để|xong\s+trình|sẽ|do)?\s*[^.;\n]{0,60}?\bký(?:\s+(?:thay|thừa\s+lệnh|thừa\s+ủy\s+quyền|ban\s+hành))?\s*(?:Bộ\s+trưởng|Chủ\s+nhiệm|Thủ\s+tướng|BTCN|TTg|Chủ\s+tịch|Giám\s+đốc|[.;,]|$)(?![^.;\n]{0,40}(?:hợp\s+đồng|kết\s+hiệp|cam\s+kết))')),
    ('cách trình bày', re.compile(r'(?:trong\s+)?' + _LOAI + r'\s+(?:này\s+)?(?:chỉ\s+|cần\s+|nhớ\s+)?(?:nói|nêu|viết|nhắc)\s+(?:rõ\s+|đủ\s+|lại\s+|gọn\s+)?(?:tên|là|thôi|một|ngắn|gọn)|gọi\s+tắt\s+là\s+[^.;,\n]{2,20}$|(?:[Cc]hỉ\s+cần|[Nn]hớ|[Cc]ứ)\s+(?:nói|ghi|nêu|viết)\s')),
    ('nơi nhận', re.compile(r'(?:nơi\s+nhận\s+(?:nhớ|thêm|có|gồm|ghi|như)|(?:đồng\s+)?gửi\s+luôn\s+cho|(?<![\wÀ-ỹ])cc\s+cho)', re.I)),
    ('không có hạn', re.compile(r'(?<![\wÀ-ỹ])(?:[Kk]hông|[Kk]o|[Cc]hưa)\s+(?:thấy\s+)?(?:đặt|ấn\s+định|định|kèm|nêu|ghi|có|cho|chốt|giao|quy\s+định)\s+(?:thêm\s+|cụ\s+thể\s+)?(?:thời\s+|ngày\s+)?(?:hạn|mốc)(?![\wÀ-ỹ]*\s+(?:chế|mức|ngạch|mặn))')),
    ('nơi nhận', re.compile(r'(?<![\wÀ-ỹ])[Kk]hông\s+(?:giao|gửi|mời|nêu|nhắc)\s+thêm\s+(?:bộ|cơ\s+quan|đơn\s+vị|nơi|ai|người)(?:\s+(?:nào|khác))?\s*[.;,]?\s*$')),
    ('không có hạn', re.compile(r'(?:chỉ\s+đạo|văn\s+bản|công\s+thư|ý\s+kiến)\s+không\s+(?:ấn\s+định|nêu|đặt|ghi)\s+(?:thời\s+)?hạn')),
]
_LUAT = re.compile(r'(?:kể\s+từ\s+ngày\s+(?:được\s+)?ký|từ\s+ngày\s+ký|ngày\s+ký|thư\s+ký|ký\s+kết|chữ\s+ký|ký\s+hiệu|ký\s+hợp\s+đồng|ký\s+cam\s+kết|ký\s+(?:ban\s+hành|quyết\s+định|số|sinh)|đăng\s+ký|tự\s+ký|nhật\s+ký|ngày\s+ký|kể\s+từ\s+ngày|có\s+hiệu\s+lực)', re.I)
def la_dan(c):
    s = _LUAT.sub(' ', c)
    for ten, rx in KIEU:
        if rx.search(s): return ten
    return ''
_VE = re.compile(r'(?<=[^\d]),\s+(?=[a-zà-ỹđ])|;\s+|(?<=[^\d.][^\d.])\.\s+(?=[A-ZĐÀ-Ỹ])')
def tach(y, dau=2):
    """Yêu cầu: hai dòng đầu xét cả câu; các dòng sau chỉ bỏ câu, vế ngắn đúng là lời dặn."""
    D, bo = [], []
    for i, d in enumerate(y.split('\n')):
        g = re.match(r'\s*(?:[-–+•*▪●]\s*|\d{1,2}[.)]\s+)?', d)[0]; C = re.split(r'(?<=[^\d.\s][^\d.\s]\.)\s+(?=[A-ZĐÀ-Ỹ\[])', d[len(g):]); giu = []
        for c in C:
            l = la_dan(c)
            if not l or re.match(r'(?:kính\s+gửi|nơi\s+nhận|đồng\s+gửi|căn\s+cứ)', c, re.I): giu.append(c); continue
            le = [v for v in re.split(r',\s+|;\s+|:\s+', c) if not la_dan(v) and len(v.split()) >= 4]      # còn vế là nội dung thật
            if i < dau and l in ('giao soạn', 'người ký') or len(c.split()) <= 14 and not le and l in ('giao soạn', 'người ký', 'không có hạn', 'cách trình bày'): bo.append(c.strip()); continue
            V = re.split(r'(,\s+|;\s+)', c); W = []; k = 0                                   # câu dài nói liền: bỏ đúng vế dặn
            while k < len(V):
                if V[k].strip(' ,;') and la_dan(V[k]) in ('không có hạn', 'cách trình bày', 'nơi nhận') and len(V[k].split()) <= 24: bo.append(V[k].strip()); W = W[:-1] if W and re.fullmatch(r'[,;]\s+', W[-1]) else W; k += 1; continue
                W.append(V[k]); k += 1
            s = re.sub(r'^[,;\s]+', '', ''.join(W)).strip()
            if s and len(s.split()) > 2: giu.append(s if re.search(r'[.;:,]$', s) else s + '.')
        s = ' '.join(x for x in giu if x.strip())
        if s.strip(): D.append(g + s)
    return '\n'.join(D), bo
def trong_bai(t, nn=None):
    """Bài đã soạn: bỏ câu là lời dặn lọt vào thân bài (không đụng Kính gửi, căn cứ, Nơi nhận)."""
    i = nn.start() if nn else len(t); than, duoi = t[:i], t[i:]; bo = []; ra = []; kg = False
    for d in than.split('\n'):
        kg = bool(re.search(r'Kính\s+gửi|điện\s*:\s*$', d)) or kg and bool(d.strip())      # khối nơi gửi
        if kg: ra.append(re.sub(r'\s+và\s+(?:đồng\s+)?gửi\s+(?:luôn\s+)?(?:cho\s+)?(?=[a-zA-ZĐÀ-ỹ])', '; ', d)); continue
        g = re.match(r'\s*(?:[-–+•*]\s*|\d{1,2}[.)]\s+|[a-zđ][.)]\s+)?', d)[0]; s = d[len(g):]
        if len(s.split()) < 3 or re.match(r'(?:kính\s+gửi|căn\s+cứ|điều\s+\d|số\s*:|v/v|xét\s|theo\s+đề\s+nghị)', s, re.I): ra.append(d); continue
        C = re.split(r'(?<=[^\d.\s][^\d.\s]\.)\s+(?=[A-ZĐÀ-Ỹ])', s); giu = []
        for c in C:
            l = la_dan(c)
            if l and len(c.split()) <= 45 and not re.search(r'thông\s+báo\s+để|xin\s+thông\s+báo|\./\.', c): bo.append(c.strip()); continue
            giu.append(c)
        if giu: ra.append(g + ' '.join(giu))
        elif not C: ra.append(d)
    return re.sub(r'\n{3,}', '\n\n', '\n'.join(ra)) + duoi, bo
