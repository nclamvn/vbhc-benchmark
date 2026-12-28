"""QĐ-93 · Dựng phần nội dung của quyết định từ các câu đã viết lại và đã soát, không để mô hình viết lại lần nữa. Mô hình chỉ góp khung: phần đầu, căn cứ, Nơi nhận, khối ký.
Vì sao: ở quyết định mô hình hay thêm điều khoản không ai giao, gộp việc của cơ quan này vào cơ quan khác, dẫn điều luật đề không cho.
Bố cục: Điều 1 (việc chính, lấy từ trích yếu), điều về nhiệm vụ của hội đồng hoặc tổ chức thực hiện, điều cuối (hiệu lực, thi hành). Không dựng quyết định giải quyết khiếu nại, tố cáo.
dung(bài nháp, cơ quan, trích yếu, yêu cầu đã viết lại, câu dặn) → bài mới, hoặc '' nếu không đủ chắc. Tất định."""
import re
from dung_than import doc, _gon, _hoa, _cau, _loi_ghi, NN, HOA
import do_phu
_BO = re.compile(r'(?:Căn\s+cứ|Kính\s+gửi|Nơi\s+nhận|Đồng\s+gửi|Quyết\s+định\s+(?:của\s+tỉnh|gốc)|Quyết\s+định\s+số\s[^;]+;\s+Quyết\s+định\s+số|Hồ\s+sơ\s*:|Tên\s+dự\s+án|Xét\s)', re.I)
_CUOI = re.compile(r'^(?:Có\s+)?[Hh]iệu\s+lực|(?:^|[.;]\s+)Thi\s+hành\s*:|(?:chịu\s+trách\s+nhiệm|có\s+trách\s+nhiệm)\s+thi\s+hành(?:\s+[Qq]uyết\s+định)?|^Quyết\s+định\s+(?:này\s+)?có\s+hiệu\s+lực')
_TV = re.compile(r'(?:Chủ\s+tịch(?:\s+Hội\s+đồng)?\s*(?::|là)|Phó\s+Chủ\s+tịch|Tổ\s+trưởng|Trưởng\s+ban\s*(?::|là)|Thành\s+viên|(?:Các\s+)?[ỦUủu]y\s+viên|Thư\s+ký|(?:Hai|Các|02|2)?\s*[Pp]hản\s+biện|Thường\s+trực|Ông\s|Bà\s|Đại\s+diện|Mời\s|[^,;.:]{4,60}\s(?:cử\s+đại\s+diện\s+)?(?:là|làm)\s+ủy\s+viên)')
_SO_TV = re.compile(r'Hội\s+đồng\s+(?:có\s+|gồm\s+)?(\d+|\w+)\s+thành\s+viên\s*[:.]?$', re.I)
_NV = re.compile(r'(?:Nhiệm\s+vụ|(?:Hội\s+đồng|Tổ\s+công\s+tác|Ban\s+[Cc]hỉ\s+đạo)(?:\s+thẩm\s+định)?(?:\s+liên\s+ngành)?\s+(?:có|chịu|thẩm\s+định|sử\s+dụng|dùng|tự|làm|hoạt)|Việc\s+thành\s+lập\s+và\s+hoạt\s+động)')
_AI_LAM = re.compile(r'(?:Các\s+)?(?:Sở|Thuế|Công\s+ty|Ủy\s+ban|UBND|Chủ\s+tịch\s+(?:Ủy\s+ban|UBND)|Ban\s+[Qq]uản\s+lý|[Cc]ơ\s+quan|Chi\s+cục|Phòng|Công\s+an|Kho\s+bạc|Văn\s+phòng|Trung\s+tâm|Giám\s+đốc|Nhà\s+đầu\s+tư(?!\s+là)|Chủ\s+đầu\s+tư(?!\s+là)|Chủ\s+dự\s+án(?!\s+là)|Bộ\s|Phường\s|phường\s|[' + HOA + r'][\w&]+\s+[' + HOA + r'][\w&]+\s+(?:nhận|nộp|thực\s+hiện))')
_DE_NGHI = re.compile(r'(?:có\s+(?:văn\s+bản|Báo\s+cáo\s+số|Tờ\s+trình|công\s+văn)|đề\s+nghị\s+(?:thẩm\s+định|điều\s+chỉnh|thành\s+lập|tại|theo))', re.I)
_so = lambda t: set(re.findall(r'\d+[a-z]?/(?:\d{4}/)?[A-ZĐ][\w&Đ.-]*|\d{1,2}/\d{1,2}/\d{4}', t))


def de_nghi(t):
    return bool(_DE_NGHI.search(' '.join(t.split()[:36])) and _so(t) and not re.search(r'(?<![\wÀ-ỹ])(?:phải|được\s+giao|chủ\s+trì|đôn\s+đốc|hướng\s+dẫn|nộp|chỉnh\s+lý)(?![\wÀ-ỹ])', t))


def _cat(t):
    """Tách câu, không tách ở "TS.", "số 1." """
    return [c.strip() for c in re.split(r'(?<=[\wÀ-ỹ)\]”"])(?<!\s[' + HOA + r'])(?<!TS)(?<!ThS)\.\s+(?=[\[' + HOA + r'a-zà-ỹđ])', t) if c.strip(' .')]


def _dau_dieu_1(trich_yeu):
    ty = _gon(re.sub(r'^(?:V/v|[Vv]ề\s+việc)\s+', '', _gon(trich_yeu))).rstrip('.;:')
    if re.match(r'(?:giải\s+quyết\s+(?:khiếu|tố)|xử\s+phạt|kỷ\s+luật)', ty, re.I): return ''
    return _hoa(ty) if re.match(r'(?:thành\s+lập|kiện\s+toàn|giao|chấp\s+thuận|ủy\s+quyền|công\s+bố|điều\s+chỉnh|cho\s+phép|cho\s+thuê|phê\s+duyệt|ban\s+hành|bãi\s+bỏ|thu\s+hồi|bổ\s+sung|sửa\s+đổi|gia\s+hạn|công\s+nhận|phân\s+công|bổ\s+nhiệm|miễn\s+nhiệm|điều\s+động|luân\s+chuyển|cử|tiếp\s+nhận|khen\s+thưởng|tặng|hủy\s+bỏ|chuyển\s+(?:mục\s+đích|đổi)|giải\s+thể|sáp\s+nhập|đổi\s+tên|tổ\s+chức\s+lại|phân\s+bổ|cấp|hỗ\s+trợ|quy\s+định|triển\s+khai|thực\s+hiện)\s', ty, re.I) else ''


def _dieu_cuoi(L, vao):
    """Câu hiệu lực, thi hành người giao viết gọn → câu đủ. → [các đoạn]"""
    hl, th, them = '', '', []
    for t in L:
        for c in _cat(t):
            g = re.match(r'(?:Có\s+)?[Hh]iệu\s+lực\s*(?::|kể\s+từ|từ|thi\s+hành)?\s*(?:kể\s+)?(?:từ\s+)?(.+)$', c) or re.match(r'Quyết\s+định\s+(?:này\s+)?có\s+hiệu\s+lực\s+(?:thi\s+hành\s+)?(?:kể\s+)?từ\s+(.+)$', c)
            t2 = ''
            if g:
                p = re.split(r'[;,]\s+(?=(?:thành\s+viên|các\s|thủ\s+trưởng|Chánh|Giám\s+đốc|là\s))', g[1], maxsplit=1); m = re.match(r'(?:ngày\s+)?(ký|\d{1,2}/\d{1,2}/\d{4})', p[0])
                if not m: return []
                hl = 'Quyết định này có hiệu lực kể từ ngày ' + m[1]; du = p[1] if len(p) > 1 else ''
                if du.startswith('là '): hl += ' và ' + du.rstrip('.')
                elif du: t2 = du
            elif re.match(r'Thi\s+hành\s*:', c): t2 = re.sub(r'^Thi\s+hành\s*:\s*', '', c)
            elif re.search(r'trách\s+nhiệm\s+thi\s+hành', c): t2 = c
            else: them.append(c); continue
            if t2: th = re.sub(r'\s*(?:chịu\s+trách\s+nhiệm|có\s+trách\s+nhiệm)?\s*thi\s+hành(?:\s+[Qq]uyết\s+định(?:\s+này)?)?\s*\.?$', '', t2).strip(' .;,')
    if not hl and re.search(r'hiệu\s+lực[^.;]{0,30}ngày\s+ký|ngày\s+ký', vao): hl = 'Quyết định này có hiệu lực kể từ ngày ký'
    if not hl: return []
    ra = [hl + '.']
    for c in them:
        c = re.sub(r'\s+đăng\s+(?:tải\s+)?(?:trên\s+)?(?=Cổng)', ' đăng tải Quyết định này trên ', c); ra.append(_cau(c))
    if th: ra.append(_hoa(th) + ' chịu trách nhiệm thi hành Quyết định này.')
    return ra


def dung(bai, cq, trich_yeu, y, dan='', phu_luc=False):
    q = re.search(r'(?m)^[ \t]*QUYẾT\s+ĐỊNH\s*:[ \t]*\n?', bai); v = NN.search(bai); mo = _dau_dieu_1(trich_yeu)
    if not q or not v or v.start() < q.end() or not mo: return ''
    dau, duoi = bai[:q.end()], bai[v.start():]; hd = re.match(r'(?:Thành\s+lập|Kiện\s+toàn)\s+(?:Hội\s+đồng|Tổ|Ban)', mo); co_pl = phu_luc or re.search(r'(?m)^[ \t]*PHỤ\s+LỤC', duoi)
    chinh, tv, nv, lam, cuoi, so_tv = [], [], [], [], [], ''; pl = False
    for n in doc(y):
        t, con = n['t'], n['con']; g = re.match(r'Theo\s+đề\s+nghị\s+(?:tại|của)\s[^.;]*(?:[.;]\s*|$)', t)
        if g: t = t[g.end():]                                                          # tờ trình đã ở phần căn cứ; chuyện kể thêm phía sau thì giữ
        if not t.strip(' .;'): continue
        if _BO.match(t) and not con: continue
        if re.match(r'(?:Phụ\s+lục|Mục\s+\d)', t) and co_pl: pl = True; continue
        if _CUOI.search(t): cuoi.append(t); continue
        if hd and _SO_TV.match(t): so_tv = _SO_TV.match(t)[1]; tv += [(c, []) for c in con]; continue
        if hd and _TV.match(t):
            C = _cat(t) if len(_cat(t)) > 1 else re.split(r';\s+(?=(?:Phó\s+Chủ\s+tịch|Thường\s+trực|Thành\s+viên|Ủy\s+viên|Thư\s+ký)\s)', t); tv += [(c, con if k == len(C) - 1 else []) for k, c in enumerate(C)]; continue
        if hd and _NV.match(t): nv.append((t, con)); continue
        if de_nghi(t): continue                                                         # văn bản đề nghị, báo cáo thẩm định: thuộc phần căn cứ (su_viec.xet_van_ban_de_nghi thêm nếu bài thiếu)
        if _AI_LAM.match(t) and not re.match(r'[^,;.]{4,90}\s(?:là|có\s+(?:giấy|địa|văn|Báo|trụ))\s', t): lam.append((re.sub(r'^([^:]{5,200}):\s+(?=[a-zà-ỹđ])', r'\1 ', t), con)); continue
        chinh += [(c, con if k == len(_cat(t)) - 1 else []) for k, c in enumerate(_cat(t))] if g else [(t, con)]
    ket = _dieu_cuoi(cuoi, y)
    if not ket or not (chinh or tv or lam): return ''
    chu = 'abcdđeghiklmnopqrstuvxy'; D = []
    def khoan(L):
        def mot(t, con, k):
            p = f'{k}. ' if k else ''
            return p + _cau(t) if not con else p + _hoa(t).rstrip(' :.') + ':\n\n' + '\n\n'.join(f'{chu[i]}) ' + _cau(c) for i, c in enumerate(con[:len(chu)]))
        return '\n\n'.join(mot(t, con, k if len(L) > 1 else 0) for k, (t, con) in enumerate(L, 1))
    lap = lambda t: len(do_phu._tieng(t) & do_phu._tieng(mo)) >= 0.85 * max(1, len(do_phu._tieng(t))) and not _so(t) and len(t.split()) > 5      # câu chỉ nhắc lại trích yếu
    chinh = [x for x in chinh if x[1] or not lap(x[0])]; tv = [(_loi_ghi(c), con) for c, con in tv]
    moi = [c for c, con in tv if re.match(r'Mời\s', c) and not con]; tv = [x for x in tv if x[0] not in moi]                 # khách mời không phải thành viên
    nv = [(re.sub(r'^Hội\s+đồng\s+thẩm\s+định\s+(?=(?:Báo\s+cáo|hồ\s+sơ|dự\s+án|đề\s+án)\s)', 'Hội đồng có nhiệm vụ thẩm định ', c), con) for c, con in nv]
    if hd:
        D.append(mo + (f' gồm {so_tv} thành viên sau:' if so_tv else ' gồm các thành viên sau:' if tv else '.') + ('\n\n' + khoan(tv) if tv else '') + ''.join('\n\n' + _cau(re.sub(r'^Mời\s+dự\s*:\s*', 'Mời tham dự: ', c)) for c in moi))
        if nv: D.append('Nhiệm vụ và hoạt động của ' + _gon(hd[0].split(' ', 2)[2]) + '\n\n' + khoan(nv) if len(nv) > 1 else khoan(nv))
        lam = chinh + lam
    elif len(chinh) == 1 and not chinh[0][1]: D.append(mo + '.\n\n' + _cau(chinh[0][0]))
    else: D.append(mo + (', cụ thể như sau:\n\n' + khoan(chinh) if chinh else '.'))
    if pl: D[0] += '\n\nChi tiết tại Phụ lục kèm theo Quyết định này.'
    if lam: D.append('Tổ chức thực hiện\n\n' + khoan(lam) if len(lam) > 1 else khoan(lam))
    D.append(ket[0] if len(ket) == 1 else 'Hiệu lực và trách nhiệm thi hành\n\n' + '\n\n'.join(f'{k}. {c}' for k, c in enumerate(ket, 1)))
    than = '\n\n'.join(f'Điều {k}. {d}' for k, d in enumerate(D, 1)); than = re.sub(r'\.$', './.', than)
    duoi = re.sub(r'(?m)^([ \t]*-[ \t]*Như\s+Điều)\s+\d+', lambda m: f'{m[1]} {len(D)}', duoi, count=1)
    return dau.rstrip() + '\n\n' + than + '\n\n' + duoi
