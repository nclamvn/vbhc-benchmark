"""QĐ-84 · Phần kể sự việc của văn bản (ai họp, ngày nào, ai dự, ai cho ý kiến) phải lấy từ đề, không để mô hình kể.
Vì sao: đọc 19 bài của B9 (28/12) thấy mô hình giữ đủ ý nhưng tự thêm cơ quan dự họp, đổi "Thủ tướng có ý kiến" thành "Phó Thủ tướng có ý kiến", kể Thủ tướng đi kiểm tra hiện trường. Tất định, không hỏi mô hình.
  mo_dau_hop      thông báo kết luận cuộc họp: đoạn mở đầu dựng từ trích yếu và dòng "Họp …; dự: …"
  nguoi_cho_y_kien công văn truyền đạt: đúng người cho ý kiến
  dien_so_hieu    số hiệu văn bản đã giao mà mô hình để trống
  cau_tu_them     câu có phần lớn chữ không nằm trong đề → [{'cau', 'su_viec': True nếu kể việc đã xảy ra}]"""
import re
import do_phu
_TEN = r'(?:[A-ZĐÀÁẢÃẠĂẰẮẲẴẶÂẦẤẨẪẬÈÉẺẼẸÊỀẾỂỄỆÌÍỈĨỊÒÓỎÕỌÔỒỐỔỖỘƠỜỚỞỠỢÙÚỦŨỤƯỪỨỬỮỰỲÝỶỸỴ][a-zà-ỹđ]+(?:\s+[A-ZĐÀÁẢÃẠĂẰẮẲẴẶÂẦẤẨẪẬÈÉẺẼẸÊỀẾỂỄỆÌÍỈĨỊÒÓỎÕỌÔỒỐỔỖỘƠỜỚỞỠỢÙÚỦŨỤƯỪỨỬỮỰỲÝỶỸỴ][a-zà-ỹđ]+){1,4})'
NOI_NHAN = re.compile(r'^\s*N[ơo]i\s+nh[ậa]n\s*:', re.M)
_gon = lambda x: re.sub(r'\s+', ' ', x).strip()


_DONG_HOP = re.compile(r'(?m)^\s*(?:[-–+•*]\s*)?(?:Họp(?!\s+báo)|Cuộc\s+họp|Buổi\s+(?:họp|làm\s+việc)|Phiên\s+họp|Hội\s+nghị\s+(?:ngày|giao\s+ban|diễn)|Chủ\s+trì\s*:|Dự(?:\s+họp)?\s*:|Trong\s+(?:hai|ba)\s+ngày)[^\n]*', re.I)
def dong_hop(y):
    "Các dòng kể ngày, nơi, thành phần họp ở đầu yêu cầu (tối đa bốn dòng đầu)."
    return [d for d in [x for x in y.split('\n') if x.strip()][:4] if _DONG_HOP.match(d)]
def _ngay_hop(y, dan):
    n = _ngay_hop0(y, dan)
    if n and '…' not in n: return n
    for s in dong_hop(y) + [dan]:                                                    # "Cuộc họp diễn ra ngày …", "Hội nghị ngày …", "làm việc … trong hai ngày 08 và 09/11/2025"
        m = re.search(r'(?:họp|hội\s+nghị|làm\s+việc)[^\n;]{0,80}?(?:(sáng|chiều|tối)\s+)?(?:(trong\s+hai\s+ngày\s+\d{1,2}\s+và)\s+|ngày\s+)?(?<!\d)(\d{1,2})/(\d{1,2})/(\d{4})', s, re.I)
        if m:
            t = f'{int(m[3]):02d} tháng {int(m[4]):02d} năm {m[5]}' if int(m[4]) < 3 else f'{int(m[3]):02d} tháng {int(m[4])} năm {m[5]}'
            return f'{m[2][0].upper() + m[2][1:].lower()} {t}' if m[2] else (f'{m[1].capitalize()} ngày {t}' if m[1] else f'Ngày {t}')
    return n
def _ngay_hop0(y, dan):
    m = re.search(r'\bhọp\s+(sáng\s+|chiều\s+|tối\s+)?(?:ngày\s+)?(\d{1,2})/(\d{1,2})(?:/(\d{4}))?', y, re.I) or re.search(r'\bhọp\s+(sáng\s+|chiều\s+|tối\s+)?(?:ngày\s+)?(\d{1,2})/(\d{1,2})(?:/(\d{4}))?', dan, re.I)
    if not m:
        k = re.search(r'(?:kiểm\s+tra|thực\s+địa|đi)\s+(?:trong\s+)?(?:ngày\s+)?(?:(\d{1,2})/)?(\d{1,2})/(\d{4})|(?:trong\s+)tháng\s+(\d{1,2})/(\d{4})', y, re.I)
        if not k: return ''
        return f'Ngày {int(k[1]):02d} tháng {int(k[2])} năm {k[3]}' if k[1] else f'Ngày … tháng {int(k[4] or k[2])} năm {k[5] or k[3]}'
    d, t = int(m[2]), int(m[3]); s = f'ngày {d:02d} tháng {t:02d} năm {m[4]}' if m[4] and t < 3 else f'ngày {d:02d} tháng {t} năm {m[4]}' if m[4] else f'ngày {d:02d}/{t:02d}'
    b = (m[1] or '').strip().lower(); return (b.capitalize() + ' ' + s) if b else s[0].upper() + s[1:]


def _noi_hop(y):
    m = re.search(r'(?:^|\n)\s*[-–+•*]\s*Họp[^\n]*?((?:tại\s+)?trụ\s+sở\s+[^;,.\n(]+)', y, re.I) or re.search(r'(?:tại|ở)\s+(trụ\s+sở\s+[^;,.\n(]+)', '\n'.join(dong_hop(y)), re.I) or re.search(r'(?m)^\s*-\s*Họp\s[^\n]{0,40}?\d{1,2}/\d{4},\s+tại\s+([^;.\n(]+?)\.?$', y); return re.sub(r'^tại\s+', '', _gon(m[1]), flags=re.I) if m else ''


def _du_hop(y):
    d = _du_hop0(y)
    if d: return d
    s = ' '.join(re.sub(r'^\s*[-–+•*]\s*', '', x) for x in dong_hop(y)); X = []      # "… có mặt. Các Bộ A, B cử lãnh đạo dự; Bộ C cử đại diện", ", có Thứ trưởng …"
    m = re.search(r'(?:^|[.;]\s+)([^.;]{6,120}?)\s+có\s+mặt', s); X += [m[1]] if m else []
    m = re.search(r'(?:^|[.;]\s+)([^.;]{6,400}?)\s+cử\s+lãnh\s+đạo(?:\s+dự)?', s); X += ['lãnh đạo ' + m[1][0].lower() + m[1][1:] if m[1].startswith('Các') else 'lãnh đạo ' + m[1]] if m else []
    m = re.search(r'(?:^|[.;]\s+)([^.;]{6,300}?)\s+cử\s+đại\s+diện', s); X += ['đại diện ' + m[1]] if m else []
    if not X:
        m = re.search(r'chủ\s+trì,\s+(?:cùng\s+)?có\s+(?:hai\s+|ba\s+)?(.+?)(?:[.,;]\s*$|\.\s)', s); X = [re.sub(r'^Phó\s+Trưởng\s+Ban\s+là\s+', 'các Phó Trưởng Ban: ', m[1])] if m else []
    return _gon('; '.join(X)).rstrip(' .;,')
def _du_hop0(y):
    m = re.search(r'(?:^\s*[-–+•*]\s*|[;.]\s*|\n\s*[-–+•*]\s*)(?:tham\s+)?dự(?:\s+họp)?\s*:\s*([^\n]+?)(?:\.\s+(?=[A-ZĐÀÁẢÃẠĂẰẮẲẴẶÂẦẤẨẪẬÈÉẺẼẸÊỀẾỂỄỆÌÍỈĨỊÒÓỎÕỌÔỒỐỔỖỘƠỜỚỞỠỢÙÚỦŨỤƯỪỨỬỮỰỲÝỶỸỴ])|\.?\s*(?:\n|$))', y, re.I)
    if m: return _gon(m[1]).rstrip(' .;')
    m = re.search(r'(?:cùng\s+đi|đi\s+cùng)(?:\s+có\s*:?|\s*:)\s*([^\n]+?)\.?\s*(?:\n|$)', y, re.I)
    if m: return 'Cùng đi ' + _gon(m[1]).rstrip(' .;')
    m = re.search(r'(?m)^\s*[-–+•*]\s*Họp\b[^\n]*?[.;,]\s+Có\s+((?:Bộ\s+trưởng|Thứ\s+trưởng|lãnh\s+đạo|đại\s+diện|đại\s+biểu|Chủ\s+tịch)[^\n]+?)\.?\s*$', y)
    if m: return _gon(m[1]).rstrip(' .;')
    m = re.search(r'(Trung\s+ương\s+có\s+[^\n]+?)\.?\s*(?:\n|$)', y); return _gon(m[1]).rstrip(' .;') if m else ''


def _cau_du(du):
    if du.startswith('Trung ương có'): return 'Dự họp tại Trung ương có' + re.sub(r';\s*địa\s+phương\s+có', '; tại địa phương có', du[13:])
    du = re.sub(r'\s*\(báo cáo\)', '', du)
    if ';' in du and ',' not in du and ':' not in du and all(re.match(r'(?:Bộ(?!\s+trưởng)|Ủy\s+ban|UBND|Ngân|Tập|Tổng|Văn|Thanh|Kiểm|Bảo|Đài|Ban|Hội|Hiệp|EVN|PVN|VNPT|Viettel|Các|các)(?![a-zà-ỹ])', x.strip()) for x in du.split(';')): du = re.sub(r'\s*;\s*', ', ', du)      # "Bộ Công an; Bộ Tư pháp"
    du = re.sub(r'^(Cùng\s+đi\s+)?(?:(?:Đi\s+cùng|Cùng\s+đi)(?:\s+có)?\s*:?|có\s*:)\s*(?=\S)', lambda m: 'Cùng đi ', du, flags=re.I)      # "Dự: Đi cùng: Bộ trưởng …"
    if du.startswith('Cùng đi '): return 'Cùng đi có: ' + du[8:]
    return 'Dự họp có: ' + du


def ngay_hop_du_nam(vao, ngay):
    """"họp sáng 05/12" không ghi năm → "05/12/2021" theo ngày của chính văn bản (yyyy-mm-dd), để phần soát ngày không coi là ngày máy đoán."""
    m, n = re.search(r'\bhọp\s+(?:sáng\s+|chiều\s+|tối\s+)?(?:ngày\s+)?(\d{1,2})/(\d{1,2})(?![\d/])', vao, re.I), re.match(r'(\d{4})-(\d{1,2})', str(ngay or ''))
    return f'{int(m[1]):02d}/{int(m[2]):02d}/{int(n[1]) - (int(m[2]) > int(n[2]))}' if m and n else ''


_CHUC_HOA = r'(?:(?:KT|TM|TL|TUQ|Q)\.\s*)?(?:(?:PHÓ|THỨ)\s+)?(?:BỘ\s+TRƯỞNG|CHỦ\s+NHI[ỆÊE]M|THỦ\s+TƯỚNG|CHỦ\s+TỊCH|(?:TỔNG\s+)?GIÁM\s+ĐỐC|(?:CHI\s+)?CỤC\s+TRƯỞNG|TRƯỞNG\s+[A-ZĐ]{2,}|CHÁNH\s+VĂN\s+PHÒNG|TRƯỞNG|ỦY\s+BAN\s+NHÂN\s+DÂN)(?:[ ,]+(?:CHỦ\s+NHI[ỆÊE]M|[A-ZĐÀ-Ỹ]{2,}))*'
def tach_hai_cot(bai):
    """Mô hình học từ bản quét hai cột nên viết "Nơi nhận: KT. BỘ TRƯỞNG, CHỦ NHIỆM / - Như trên; PHÓ CHỦ NHIỆM": trả nơi nhận và khối ký về hai khối riêng, nối dòng bị ngắt. Khối đã đúng thì để nguyên."""
    V = list(re.finditer(r'(?m)^[ \t]*N[ơo]i\s+nh[ậa]n[ \t]*:?[ \t]*([^\n]*)$', bai))
    if not V: return bai
    v = V[-1]; duoi = bai[v.end():]; k = re.search(r'(?m)^[ \t]*(?:\[Họ và tên\]|PHỤ\s+LỤC)', duoi); ds, sau = (duoi[:k.start()], duoi[k.start():]) if k else (duoi, ''); D = ds.split('\n'); ch = []
    g = re.fullmatch(r'[\s_:]*(' + _CHUC_HOA + r')[\s_:.]*', v[1])
    if not g and not any(re.search(r'[;.,)]\s*[_:\s]*' + _CHUC_HOA + r'[\s_:.]*$', d) for d in D if d.strip().startswith('-')): return bai
    if g: ch.append(g[1])
    L = []
    for d in D:
        x = d.strip(); m = re.search(r'(?:^|(?<=[;.,)\s]))[_:\s]*(' + _CHUC_HOA + r')[\s_:.]*$', x)
        if m and (x[:m.start()].strip() == '' or x.startswith('-')): ch.append(m[1]); x = x[:m.start()].strip()
        x = re.sub(r'(?<=[;.])\s*[_:]+$', '', x).strip()
        if not x or re.fullmatch(r'[\W_]+', x): continue
        if x.startswith('-') or not L: L.append(x)
        else: L[-1] = L[-1].rstrip() + ' ' + x                                       # dòng bị ngắt giữa chừng: "- UBND các tỉnh: Bình Dương,\nĐồng Tháp, …"
    if L: L[-1] = re.sub(r'^(-\s*Lưu\s*:[^\n]*?(?:\(\s*\d+\s*\w?\s*\)|VT(?:,\s*[A-ZĐ]\w{0,7}(?:\s*\(\w+\))?)?)\s*\.)[^;]{1,12}$', r'\1', L[-1])
    ch = [re.sub(r'NHI[ÊE]M', 'NHIỆM', re.sub(r'\s+', ' ', c)) for c in ch]; ch = list(dict.fromkeys(ch))
    return bai[:v.start()] + 'Nơi nhận:\n' + '\n'.join(L) + '\n\n' + '\n'.join(ch) + '\n\n' + (sau.lstrip() if sau.strip() else '[Họ và tên]')


def dat_mo_dau(bai, mo):
    """QĐ-98: đoạn mở đầu thông báo kết luận họp lấy đúng chữ người soạn ghi trên phiếu, thay đoạn mô hình viết."""
    v = NOI_NHAN.search(bai); het = v.start() if v else len(bai); t0 = re.search(r'^[ \t]*THÔNG\s+BÁO[ \t]*\n', bai, re.M)
    if not t0: return bai, ''
    dau = bai.find('\n\n', t0.end())
    if not 0 < dau < het: return bai, ''
    k = re.search(r'như\s+sau\s*:', bai[dau:min(het, dau + 3200)]); m = re.search(r'(?m)^\s*1\s*[.)]\s', bai[dau:het]); cat = dau + k.end() if k and not (m and m.start() < k.start() - 1200) else dau + m.start() if m else None
    if cat is None: return bai, ''
    return bai[:dau] + '\n\n' + mo + '\n\n' + bai[cat:].lstrip('\n '), mo


def dat_cau_ket(bai, ket):
    """QĐ-98: câu kết người soạn ghi trên phiếu: thay câu kết theo mẫu, không để hai câu."""
    v = NOI_NHAN.search(bai)
    if not v or not ket: return bai
    P = [x for x in re.split(r'\n\s*\n', bai[:v.start()].rstrip()) if x.strip()]
    if P and re.search(r'(?:thông\s+báo|đề\s+nghị|báo\s+cáo)[^\n]{0,400}?(?:biết|thực\s+hiện|triển\s+khai|xem\s+xét|quyết\s+định)', P[-1]) and not re.match(r'\s*(?:\d+\s*[.)]|[a-zđ]\))\s', P[-1]): P.pop()
    if P: P[-1] = re.sub(r'\s*\./\.\s*$', '.', P[-1])
    return '\n\n'.join(P + [ket.strip().rstrip(' ./;,') + './.']) + '\n\n' + bai[v.start():].lstrip('\n')


def mo_dau_hop(bai, loai, trich_yeu, y, dan=''):
    """→ (bài, đoạn mở đầu đã dựng hoặc ''). Chỉ làm khi trích yếu nói rõ ai kết luận và mô hình có đoạn dẫn "… như sau:"."""
    m = re.match(r'\s*(?:Thông báo\s+)?(?:ý\s+kiến\s+)?kết\s+luận\s+của\s+(.+?),?\s+(tại|về)\s+(.+)$', _gon(trich_yeu), re.I)
    if loai != 'Thông báo' or not m or not (y or '').strip(): return bai, ''
    ai, viec = re.sub(r'\s+(?:đã\s+)?chủ\s+trì(?:\s+cuộc\s+họp)?$', '', m[1].strip(' ,')), (m[3] if m[2] == 'tại' else 'cuộc họp về ' + m[3]).strip(' .'); v = NOI_NHAN.search(bai); het = v.start() if v else len(bai)
    t0 = re.search(r'^[ \t]*THÔNG\s+BÁO[ \t]*\n', bai, re.M)
    if not t0: return bai, ''
    dau = bai.find('\n\n', t0.end()); k = re.search(r'(?:kết\s+luận|ý\s+kiến|chỉ\s+đạo|yêu\s+cầu)(?:\s+(?:chỉ\s+đạo|kết\s+luận))?\s+như\s+sau\s*:', bai[dau:het]) if 0 < dau < het else None
    if not k or k.start() > 3200: return bai, ''
    ngay, noi, du = _ngay_hop(y, dan), _noi_hop(y), _du_hop(y); ngan = ai.split(',')[0]
    b = re.search(r'(?:báo\s+cáo|văn\s+bản|tờ\s+trình)\s+(?:của\s+)?((?:Bộ|Ủy\s+ban|Ngân\s+hàng|Tập\s+đoàn|Sở)\s[^\d(),.;\n]{2,60}?)\s*(?:\(?\s*(?:tại\s+)?(?:văn\s+bản|báo\s+cáo)?\s*(?:số\s+)?)(\d+/[A-ZĐ][\w&Đ-]*)(?:\s+ngày\s+(\d{1,2}/\d{1,2}/\d{4}))?', y, re.I)   # "Căn cứ báo cáo BGTVT 10277/BC-BGTVT ngày …"
    bc = f"{_gon(b[1])} báo cáo (văn bản số {b[2]}{' ngày ' + b[3] if b[3] else ''}) và " if b else 'báo cáo và '
    bh = re.search(r'(?m)^\s*-\s*Họp\s[^\n]*?;\s+([^;\n]{2,60}?)\s+báo\s+cáo(?:\s[^;\n]{0,12})?\.?$', y); bc = f'{_gon(bh[1])} báo cáo và ' if bh and not b else bc      # QĐ-94
    bh = None if bh or b else re.search(r'(?m)^\s*-\s*Họp\s[^\n]*?;\s+((?:Bộ|Ủy|Tập|Tổng|Ngân|Văn|Ban|Sở)\s[^;\n]{2,60}?)\s+báo\s+cáo\s+([^;\n]{13,400}?)(?:;\s+(?:có\s+)?ý\s+kiến\s+(?:của\s+)?([^;\n]{4,240}?))?\.?$', y)
    if bh: bc = f'{_gon(bh[1])} báo cáo {_gon(bh[2])}' + (f'; ý kiến của {_gon(bh[3])}' if bh[3] else '') + ' và '
    g_ = re.search(r'[Nn]gày\s+(\d{1,2})/(\d{1,2})$', ngay or ''); h_ = re.search(r'ngày\s+(?:\d{1,2}|…)\s+tháng\s+(\d{1,2})\s+năm\s+(\d{4})', bai[:t0.start()]) if g_ else None      # "họp sáng 05/12" không ghi năm: năm của chính văn bản này
    if h_: ngay = ngay[:g_.start()] + g_[0][0] + f'gày {int(g_[1]):02d} tháng {int(g_[2]):02d} năm '.replace(f'tháng {int(g_[2]):02d}', f'tháng {int(g_[2]):02d}' if int(g_[2]) < 3 else f'tháng {int(g_[2])}') + str(int(h_[2]) - (int(g_[2]) > int(h_[1])))
    dn_ = re.search(r'(?m)^\s*-\s*(?:Họp|Cuộc\s+họp|Phiên\s+họp|Hội\s+nghị)\s[^\n]*?(?<![\wÀ-ỹ])(theo\s+(?:đề\s+nghị|đề\s+xuất|kiến\s+nghị|yêu\s+cầu)\s+của\s+[^\n(;.]{3,80}?(?:\s*\([^()\n]{4,120}\)|(?=\s*[;,.\n])))', y)      # "Họp …, theo đề nghị của Bộ Công Thương (văn bản số …)"
    if dn_ and not b: viec += ', ' + _gon(dn_[1])
    mo = f"{ngay or 'Ngày … tháng … năm …'}{', tại ' + noi if noi else ''}, {ai} đã {'thực hiện' if viec.startswith('chuyến') else 'chủ trì'} {viec}." + (f' {_cau_du(du) if not viec.startswith("chuyến") else _cau_du(du).replace("Dự họp có", "Cùng đi có", 1)}.' if du else '') + f'\n\nSau khi nghe {bc}ý kiến phát biểu của các đại biểu {'cùng đi' if viec.startswith('chuyến') else 'dự họp'}, {ngan} kết luận như sau:'
    th = re.search(r'(?m)^[ \t]*(Trước buổi làm việc, [^\n]{20,})$', bai[dau:dau + k.start()])      # việc của người chủ trì trước cuộc họp (dung_than đặt ở đây): giữ, đứng sau câu họp
    if th: mo = mo.replace('\n\nSau khi nghe', '\n\n' + th[1].strip() + '\n\nSau khi nghe', 1)
    sau = bai[dau + k.end():]; h = re.match(r'\s*1\s*[.)]\s*Họp\s[^\n]*\n+', sau)                       # mô hình chép dòng "Họp …; dự: …" thành mục 1: đã nằm ở đoạn mở đầu
    if h:
        n = [1]; sau = '\n\n' + sau[h.end():]; i = NOI_NHAN.search(sau); i = i.start() if i else len(sau)
        def lui(x): n[0] += 1; return x[1] + str(n[0] - 1) + x[3] if int(x[2]) == n[0] else x[0]
        sau = re.sub(r'(?m)^(\s*)(\d+)(\s*\.\s)', lui, sau[:i]) + sau[i:]
    return bai[:dau] + '\n\n' + mo + sau, mo


_AI = r'(Thủ tướng Chính phủ|Phó Thủ tướng(?: Thường trực)?(?: Chính phủ)?|Phó Thủ tướng Thường trực Chính phủ)(?:\s+(' + _TEN + r'))?'
def nguoi_cho_y_kien(bai, loai, y, dan=''):
    """Công văn truyền đạt ý kiến: đề chỉ có một người cho ý kiến mà bài ghi người khác hoặc bỏ trống tên thì sửa theo đề."""
    if loai != 'Công văn': return bai, ''
    C = [m for m in re.finditer(r'(?:ý\s+kiến\s+(?:của\s+)?)' + _AI, dan + '\n' + y)] + [m for m in re.finditer(_AI + r'\s+(?:đã\s+)?(?:cho\s+ý\s+kiến|có\s+ý\s+kiến|chỉ\s+đạo|đồng\s+ý|giao)', y)]
    ds = {}
    for m in C: ds.setdefault('Phó' if m[1].startswith('Phó') else 'TT', set()).add(m[2] or '')
    if len(ds) != 1: return bai, ''
    ten = {x for x in next(iter(ds.values())) if x}
    if len(ten) > 1: return bai, ''
    goc = next(m[1] for m in C); goc = goc if goc.endswith('Chính phủ') else goc + ' Chính phủ'; dung = goc + (' ' + ten.pop() if ten else ''); v = NOI_NHAN.search(bai); het = v.start() if v else len(bai); da = []
    def th(m):
        moi = dung + m[3]
        if _gon(m[0]) != moi and (m[2] or '').strip() in ('[Họ và tên]', '') or (m[1].startswith('Phó') != dung.startswith('Phó')): da.append(moi); return moi
        return m[0]
    than = re.sub(r'(Phó Thủ tướng Thường trực(?: Chính phủ)?|Phó Thủ tướng(?: Chính phủ)?|(?<!Phó )Thủ tướng Chính phủ)(\s+\[Họ và tên\]|\s+' + _TEN + r')?(\s+(?:đã\s+)?có\s+ý\s+kiến(?:\s+chỉ\s+đạo)?\s+như\s+sau)', th, bai[:het], count=1)
    return than + bai[het:], da[0] if da else ''


class _Tat:
    'Lần nhắc gọi tắt ("quyết định 1630"): đề có đúng một văn bản mang số ấy nên dùng được cả đuôi và ngày của nó.'
    def __init__(s, m): s.m = m
    def __getitem__(s, i): return s.m[i]


def dien_theo_cau(y, bai, n=6):
    """Bài chép lại đúng câu trong đề ("02 thủ tục (STT 10, 11 Mục IX) tại Quyết định số …/QĐ-UBND ngày …") mà bỏ trống số hiệu: n chữ đứng ngay trước chỗ trống khớp duy nhất một chỗ trong đề, cùng đuôi số hiệu, thì điền."""
    tu = lambda t: re.findall(r'[A-Za-zÀ-ỹĐđ]+|\d+', t.lower()); v = NOI_NHAN.search(bai); het = v.start() if v else len(bai); da = []; ra = []; i = 0
    G = [(m, tu(y[max(0, m.start() - 160):m.start()])[-n:]) for m in re.finditer(r'(\d+[a-z]?)\s*/\s*((?:\d{4}\s*/\s*)?[A-ZĐ][\w&Đ-]*)(?:\s+ngày\s+(\d{1,2})/(\d{1,2})/(\d{4}))?', y)]
    DU = {}                                                                         # "theo NQ 263 và QĐ 1867": gọi tắt, đề có đúng một văn bản mang số ấy
    for m, _ in list(G): DU.setdefault(m[1], []).append(m)
    for m in re.finditer(r'(?:Quyết\s+định|Nghị\s+quyết|Thông\s+báo|Công\s+văn|văn\s+bản|Chỉ\s+thị|Kết\s+luận)\s+(?:số\s+)?(\d+)(?![\d/.,-]*[/\d])', y, re.I):
        if len(DU.get(m[1], [])) == 1: G.append((_Tat(DU[m[1]][0]), tu(y[max(0, m.start() - 160):m.start(1)])[-n:]))
    khong_so = lambda t: [x for x in t if x != 'số']
    for p in re.finditer(r'…\s*/\s*((?:\d{4}/)?[A-ZĐ][\w&Đ-]*)(\s+ngày\s+(?:…\s+tháng\s+…\s+năm\s+…|…\s*/\s*…\s*/\s*…))?', bai[:het]):
        tr = tu(bai[max(0, p.start() - 160):p.start()].split('\n')[-1])[-n:]; H = [m for m, t in G if len(tr) == n and (t == tr or len(khong_so(t)) >= n - 1 and khong_so(t)[1 - n:] == khong_so(tr)[1 - n:]) and re.sub(r'\s', '', m[2]).upper() == p[1].upper()]
        if len(H) != 1: continue
        m = H[0]; moi = f'{m[1]}/{p[1]}'
        if p[2] and m[3]: moi += f' ngày {int(m[3]):02d} tháng {int(m[4]):02d} năm {m[5]}' if 'tháng' in p[2] and int(m[4]) < 3 else f' ngày {int(m[3]):02d} tháng {int(m[4])} năm {m[5]}' if 'tháng' in p[2] else f' ngày {int(m[3]):02d}/{int(m[4]):02d}/{m[5]}'
        elif p[2]: moi += p[2]
        ra += [bai[i:p.start()], moi]; i = p.end(); da.append((moi, _gon(m[0])))
    return ''.join(ra) + bai[i:], da


def dien_so_hieu(y, bai):
    """Đề giao "Quyết định số 374/QĐ-TTg ngày 17/3/2014", bài ghi "Quyết định số …/QĐ-TTg ngày …": điền khi trong đề chỉ có một văn bản đuôi đó, bài chỉ có một chỗ trống đuôi đó và chưa có số ấy."""
    bai, da = dien_theo_cau(y, bai); V = {}; v = NOI_NHAN.search(bai); het = v.start() if v else len(bai)
    for m in re.finditer(r'(\d+[a-z]?)\s*/\s*((?:\d{4}\s*/\s*)?[A-ZĐ][\w&Đ-]*)(?:\s+ngày\s+(\d{1,2})/(\d{1,2})/(\d{4}))?', y): V.setdefault(re.sub(r'\s', '', m[2]).upper(), {})[m[1]] = m
    for duoi, ds in V.items():
        if len(ds) != 1: continue
        m = next(iter(ds.values())); co = re.search(r'(?<!\d)' + m[1] + r'\s*/\s*' + re.escape(m[2]), bai[:het], re.I)
        if co: continue
        P = list(re.finditer(r'…\s*/\s*' + re.escape(re.sub(r'\s', '', m[2])) + r'(?![\w-])(\s+ngày\s+(?:…\s+tháng\s+…\s+năm\s+…|…\s*/\s*…\s*/\s*…))?', bai[:het], re.I))
        if len(P) != 1: continue
        p = P[0]; moi = f'{m[1]}/{"".join(m[2].split())}'
        if p[1] and m[3]: moi += f' ngày {int(m[3]):02d} tháng {int(m[4])} năm {m[5]}' if 'tháng' in p[1] else f' ngày {int(m[3]):02d}/{int(m[4]):02d}/{m[5]}'
        elif p[1]: moi += p[1]
        bai = bai[:p.start()] + moi + bai[p.end():]; het += len(moi) - len(p[0]); da.append((moi, _gon(m[0])))
    return bai, da


# ---------- câu máy tự thêm
_KHUON = re.compile(r'thông\s+báo\s+để|như\s+sau\s*:?\s*$|Sau\s+khi\s+nghe|yêu\s+c[ầâ]u\s*:?\s*$|chịu\s+trách\s+nhiệm\s+thi\s+hành|có\s+hiệu\s+lực|^\s*(?:Căn\s+cứ|Theo\s+đề\s+nghị|Kính\s+gửi|QUYẾT|THỦ|CHỦ)|điện\s*:\s*$|theo\s+dõi,\s*đôn\s+đốc', re.I)
_DEM = set('quy định pháp luật chủ động phối hợp chặt chẽ triển khai thực hiện nghiêm túc bảo đảm tăng cường địa bàn kịp thời theo đúng khẩn trương tập trung công tác nhiệm vụ giải pháp biện pháp hiệu quả chỉ đạo tổ chức xử lý vi phạm liên quan nếu kết quả tình hình các những trường hợp cá nhân tiếp tục đồng thời nhất cơ quan đơn vị ngành địa phương bộ nhằm qua việc nâng cao năm hiện nay đó thuộc trên dưới như không để xảy ra trách nhiệm chính quyền cấp thẩm quyền khó khăn vướng mắc rà soát đánh giá hướng dẫn đôn đốc kiểm tra giám sát chịu toàn chức năng quản lý nhà nước được giao cụ thể đầy đủ thủ tướng chính phủ ủy ban nhân dân tỉnh thành phố'.split())
_VIEC = re.compile(r'\b(?:đã|vừa|sáng nay|chiều nay|hôm nay)\b|đi\s+kiểm\s+tra|bị\s+thương|tử\s+vong|\bchết\b|thiệt\s+mạng|thiệt\s+hại|đến\s+hiện\s+trường|chủ\s+trì\s+cuộc|tham\s+dự', re.I)
_SV_NANG = re.compile(r'bị\s+thương|tử\s+vong|\bchết\b|thiệt\s+mạng|đi\s+kiểm\s+tra|đến\s+hiện\s+trường|đã\s+(?:giao|chỉ\s+đạo|chủ\s+trì|có\s+ý\s+kiến|đồng\s+ý|quyết\s+định|nhận\s+được|yêu\s+cầu)', re.I)
_CHE = re.compile(r'bị\s+động|chưa\s+(?:chủ\s+động|quyết\s+liệt|nghiêm\s+túc|kịp\s+thời)|chủ\s+động\s+hơn|(?:thiếu|buông\s+lỏng)\s+(?:trách\s+nhiệm|quản\s+lý)|yếu\s+kém|phê\s+bình|đột\s+phá|biểu\s+dương|đánh\s+giá\s+cao|khen\s+ngợi', re.I)   # máy tự khen, tự chê thay người ký
def cau_tu_them(bai, de):
    v = NOI_NHAN.search(bai); than = do_phu.bo_dia_danh(bai[:v.start()] if v else bai); d = re.search(r'^[ \t]*(?:THÔNG\s+BÁO|CÔNG\s+ĐIỆN|QUYẾT\s+ĐỊNH|Kính\s+gửi[^\n]*)[ \t]*\n', than, re.M); than = than[than.find('\n\n', d.end()):] if d and than.find('\n\n', d.end()) > 0 else than
    co = do_phu._tieng(de); co_cum = _gon(de).lower(); ra = []
    for c in re.split(r'(?<=[^\d.][^\d.])[.;]\s+|\n\s*\n|\n(?=\s*(?:\d+\s*[.)]|[a-zđ]\)|[-–+•]))|;', than):
        c = _gon(re.sub(r'^\s*(?:\d+\s*[.)]|[a-zđ]\)|[-–+•])\s*', '', c)).strip(' ./')
        if len(c) < 25 or re.match(r'(?:Nghị\s+định|Thông\s+tư|Luật|Nghị\s+quyết|Quyết\s+định)\s+(?:số\s+)?[\d…]', c): continue
        w = {x for x in do_phu._tieng(do_phu._KH.sub(' ', c)) if not x.isdigit()} - _DEM; moi = w - co
        nang = [m[0] for m in _SV_NANG.finditer(c) if _gon(m[0]).lower() not in co_cum and re.sub(r'^đã\s+', '', _gon(m[0]).lower()) not in co_cum]
        if _KHUON.search(c) and not (nang and re.search(r'đi\s+kiểm\s+tra|nhận\s+được|bị\s+thương|chết|tử\s+vong|hiện\s+trường', c)): continue
        che = [m[0] for m in _CHE.finditer(c) if _gon(m[0]).lower() not in co_cum]
        if (nang or che) and len(moi) >= 2 or len(moi) >= 5 and len(moi) >= 0.45 * len(w): ra.append({'cau': c, 'su_viec': bool(nang) or bool(_VIEC.search(c)) and len(moi) >= 5 or bool(che)})
    return sorted(ra, key=lambda x: not x['su_viec'])


def bo_cau_chep(bai):
    """Câu từ 12 chữ viết lại y nguyên lần thứ hai trong thân bài thì bỏ lần sau. Trả (bài, [câu đã bỏ])."""
    v = NOI_NHAN.search(bai); het = v.start() if v else len(bai); thay, bo = {}, []
    for m in re.finditer(r'(?<=[.\n])[ \t]*([A-ZĐÀÁẢÃẠĂẰẮẲẴẶÂẦẤẨẪẬÈÉẺẼẸÊỀẾỂỄỆÌÍỈĨỊÒÓỎÕỌÔỒỐỔỖỘƠỜỚỞỠỢÙÚỦŨỤƯỪỨỬỮỰỲÝỶỸỴ][^.\n]{50,}(?:\n(?!\s*\n)[^.\n]+)*\.)(?=\s)', bai[:het]):
        k = re.sub(r'\W+', ' ', m[1].lower()).strip()
        if len(k.split()) < 12: continue
        if k in thay: bo.append((m.start(), m.end(), _gon(m[1])))
        thay[k] = 1
    for a, b, _ in reversed(bo): bai = bai[:a] + bai[b:]
    return re.sub(r'\n[ \t]*\n(?:[ \t]*\n)+', '\n\n', bai) if bo else bai, [c for *_, c in bo]


# ---------- quyết định: hiệu lực, căn cứ và tờ trình đã giao
_ND = lambda d, t, n: f'ngày {int(d):02d} tháng {int(t):02d} năm {n}' if int(t) < 3 else f'ngày {int(d):02d} tháng {int(t)} năm {n}'
def dung_hieu_luc(bai, y):
    """Đề giao ngày hiệu lực mà bài ghi "kể từ ngày ký" hoặc để trống thì ghi đúng ngày đề giao."""
    m = re.search(r'hiệu\s+lực[^\n;.]{0,40}?từ\s+(?:ngày\s+)?(\d{1,2})/(\d{1,2})/(\d{4})', y, re.I); v = NOI_NHAN.search(bai); het = v.start() if v else len(bai)
    if not m: return bai, ''
    ng = _ND(m[1], m[2], m[3]); k = re.search(r'(có\s+hiệu\s+lực(?:\s+thi\s+hành)?\s+(?:kể\s+)?từ\s+)ngày\s+(?:ký(?:\s+ban\s+hành)?|…(?:\s+tháng\s+…\s+năm\s+…|\s*/\s*…\s*/\s*…)?)', bai[:het], re.I)
    return (bai[:k.start()] + k[1] + ng + bai[k.end():], ng) if k else (bai, '')


_VB = re.compile(r'((?:Quyết\s+định|Nghị\s+quyết|Nghị\s+định|Thông\s+tư|Luật|Kết\s+luận(?:\s+thanh\s+tra)?|Báo\s+cáo|Thông\s+báo|Công\s+văn|Văn\s+bản))\s+(?:số\s+)?(\d+[a-z]?/(?:\d{4}/)?[A-ZĐ][\w&Đ-]*)(?:\s+ngày\s+(\d{1,2})/(\d{1,2})/(\d{4}))?', re.I)
def them_can_cu(bai, loai, y, dan=''):
    """Văn bản người soạn giao làm căn cứ hoặc hồ sơ mà quyết định không nhắc tới thì thêm vào cuối phần căn cứ; tờ trình thì vào câu "Theo đề nghị"."""
    if not loai.startswith('Quyết định'): return bai, []
    lenh = re.search(r'^[ \t]*(?:QUYẾT\s+ĐỊNH\s*:|Điều\s+1\s*\.)', bai, re.M)
    if not lenh: return bai, []
    dau, sau, da = bai[:lenh.start()], bai[lenh.start():], []; gon = lambda x: re.sub(r'\s', '', x).upper(); co = gon(bai); C = list(re.finditer(r'(?m)^[ \t]*Căn\s+cứ\b[^\n]*(?:\n(?!\s*\n|[ \t]*(?:Căn|Theo|Xét))[^\n]+)*', dau))
    if not C: return bai, []
    them = []
    for d in y.split('\n'):
        if not re.match(r'\s*[-–+•*]\s*(?:Căn\s+cứ|Hồ\s+sơ|Quyết\s+định\s+(?:gốc|của\s+(?:tỉnh|UBND|Ủy\s+ban)[^:]{0,30})\s*:)', d, re.I): continue
        for m in _VB.finditer(re.sub(r'(?<!\w)kết luận', 'Kết luận', d)):
            qua = m[3] and len(re.findall(r'(?<!\d)' + re.escape(m[2]), dau)) == 1 and re.search(r'theo\s+(?:Nghị\s+định|Thông\s+tư|Nghị\s+quyết|Luật)\s+số\s+' + re.escape(m[2]), dau)      # chỉ được nhắc trong tên văn bản khác ("ủy quyền theo Nghị định số 49/…")
            if gon(m[2]) in co and not qua or re.match(r'\s*[-–+•*]\s*Căn\s+cứ:?\s+Điều', d, re.I): continue
            ten = _gon(m[1]); ten = ten[0].upper() + ten[1:]; ve = re.match(r'\s*\(?(về\s+[^;.()\n]{6,200}|quy\s+định\s+[^;.()\n]{6,200})', re.sub(r'(?<!\w)kết luận', 'Kết luận', d)[m.end():]); them.append(f'{ten} số {m[2]}' + (' ' + _ND(m[3], m[4], m[5]) if m[3] else '') + (' ' + _gon(ve[1]) if ve else '')); co += gon(m[2])
    i = C[-1].end()
    if them:
        cuoi = dau[:i].rstrip(); cuoi = cuoi if cuoi.endswith(';') else cuoi.rstrip('.,') + ';'; dau = cuoi + ''.join(f'\n\nCăn cứ {x};' for x in them) + dau[i:]; da += ['Căn cứ: ' + x for x in them]
    t = re.search(r'Tờ\s+trình\s+(?:số\s+)?(\d+/TTr[\w&Đ-]*)(?:\s+ngày\s+(\d{1,2})/(\d{1,2})/(\d{4}))?', y)
    if t and gon(t[1]) not in co:
        so = re.search(r'[Tt]ờ\s+trình\s+(?:của\s+)?(Sở\s+[^.;,\n]+)', dan); tt = f"tại Tờ trình số {t[1]}" + (' ' + _ND(t[2], t[3], t[4]) if t[2] else ''); cu = re.search(r'(?:tại\s+)?Tờ\s+trình\s+số\s+…[^\s]*(?:\s+ngày\s+(?:…\s+tháng\s+…\s+năm\s+…|…\s*/\s*…\s*/\s*…))?', dau)
        if cu: dau = dau[:cu.start()] + tt + dau[cu.end():]
        else:
            cau = f"Theo đề nghị của {_gon(so[1]) if so else '…'} {tt}"; q = re.search(r'(?m)^[^\n]*quyết\s+định\s*:\s*\Z', dau.rstrip(), re.I)   # "Xét đề nghị …, UBND tỉnh quyết định:" phải đứng ngay trước Điều 1
            dau = dau[:q.start()] + cau + ';\n\n' + dau[q.start():] if q else dau.rstrip() + f"\n\n{cau}.\n\n"
        da.append('Theo đề nghị ' + tt)
    return dau + sau, da


_HOA = 'A-ZĐÀÁẢÃẠĂẰẮẲẴẶÂẦẤẨẪẬÈÉẺẼẸÊỀẾỂỄỆÌÍỈĨỊÒÓỎÕỌÔỒỐỔỖỘƠỜỚỞỠỢÙÚỦŨỤƯỪỨỬỮỰỲÝỶỸỴ'
_VP_MINH = re.compile(r'(Chánh\s+Văn\s+phòng|Lãnh\s+đạo\s+(?:VP|Văn\s+phòng)|Chủ\s+tịch(?:,|\s+và)(?:\s+và)?\s+các\s+(?:PCT|Phó\s+Chủ\s+tịch))\s+(?:UBND|Ủy\s+ban\s+nhân\s+dân)\s+((?:tỉnh|thành\s+phố|TP\.?|huyện|quận|thị\s+xã|phường|xã)\s+[A-ZĐÀÁẢÃẠĂẰẮẲẴẶÂẦẤẨẪẬÈÉẺẼẸÊỀẾỂỄỆÌÍỈĨỊÒÓỎÕỌÔỒỐỔỖỘƠỜỚỞỠỢÙÚỦŨỤƯỪỨỬỮỰỲÝỶỸỴ][\wÀ-ỹ]*(?:\s+[A-ZĐÀÁẢÃẠĂẰẮẲẴẶÂẦẤẨẪẬÈÉẺẼẸÊỀẾỂỄỆÌÍỈĨỊÒÓỎÕỌÔỒỐỔỖỘƠỜỚỞỠỢÙÚỦŨỤƯỪỨỬỮỰỲÝỶỸỴ][\wÀ-ỹ]*){0,3})')
def dung_van_phong_minh(bai, loai, co_quan):
    """Quyết định của UBND một nơi mà phần thi hành, nơi nhận ghi Chánh Văn phòng, các PCT của UBND nơi khác: đổi về đúng cơ quan ban hành."""
    m = re.search(r'(?:UBND|Ủy\s+ban\s+nhân\s+dân)\s+((?:tỉnh|thành\s+phố|xã|phường|đặc\s+khu)\s+.+)$', _gon(co_quan), re.I)
    if not loai.startswith('Quyết định') or not m: return bai, []
    minh = _gon(m[1]); doi = []
    def f(x):
        if _gon(x[2]).lower() == minh.lower(): return x[0]
        doi.append(f'{_gon(x[0])} → UBND {minh}'); return f'{x[1]} UBND {minh}'
    i = re.search(r'^[ \t]*Điều\s+1\s*\.', bai, re.M); i = i.start() if i else 0
    return bai[:i] + _VP_MINH.sub(f, bai[i:]), doi


def noi_nhan_tinh(bai, vao):
    """"UBND các tỉnh, thành phố: Hà Tĩnh, Quảng Bình, …" mà đề không nêu tỉnh nào trong đó: mô hình tự đoán, đổi thành "có liên quan"."""
    v = NOI_NHAN.search(bai); da = []
    if not v: return bai, da
    def f(m):
        T = [x.strip(' .;') for x in re.split(r',|\bvà\b', m[2]) if x.strip(' .;')]; co = [x for x in T if x.lower() in vao.lower()]
        if len(T) < 3 or len(co) >= 0.5 * len(T): return m[0]
        da.append(_gon(m[2])); return m[1].rstrip(' :') + ' có liên quan;'
    return bai[:v.start()] + re.sub(r'(?m)^([ \t]*-[ \t]*(?:UBND|Ủy ban nhân dân|Chủ tịch UBND)\s+các\s+(?:tỉnh|TP|thành phố)[^:\n]{0,60}:)([^\n]+)$', f, bai[v.start():]), da


_THANG = re.compile(r'((?:trong|trước|đến\s+hết|hết|chậm\s+nhất(?:\s+là)?(?:\s+trong)?)\s+tháng\s+)(\d{1,2})(\s*/\s*|\s+năm\s+)(\d{4})', re.I)
def han_thang_tu_them(bai, vao):
    """Hạn "trong tháng 10 năm 2024" mà đề không có tháng ấy: để trống như với ngày."""
    v = NOI_NHAN.search(bai); het = v.start() if v else len(bai); da = []
    co = {(int(a), b) for a, b in re.findall(r'(?<!\d)(\d{1,2})\s*(?:/|\s+năm\s+|-)\s*(\d{4})', vao)}
    def f(m):
        if (int(m[2]), m[4]) in co: return m[0]
        da.append(_gon(m[0])); return m[1] + '…' + (' năm …' if 'năm' in m[3] else '/…')
    return _THANG.sub(f, bai[:het]) + bai[het:], da


def hai_yeu_cau(bai):
    """"Thực hiện chỉ đạo của …, Thủ tướng Chính phủ yêu cầu:" rồi lại kể bối cảnh và "… yêu cầu:" lần nữa: nối câu đầu vào bối cảnh."""
    m = re.search(r'(?m)^((?:Thực\s+hiện|Triển\s+khai|Căn\s+cứ|Theo)\s[^\n]{10,400}?),\s*[^,\n]{3,60}\s+yêu\s+cầu\s*:[ \t]*\n\s*\n(Ngày\s+\d)', bai)
    if not m or not re.search(r'yêu\s+cầu\s*:', bai[m.end():m.end() + 1600]): return bai, False
    return bai[:m.start()] + m[1] + ', ' + m[2].replace('Ngày', 'ngày') + bai[m.end():], True


def cum_lap(bai, n=11, lan=4):
    """Cụm n chữ trở lên lặp từ `lan` lần trong thân bài ("trong bối cảnh cuối năm 2024 và những năm tiếp theo"): lời đệm."""
    v = NOI_NHAN.search(bai); W = [(m[0].lower(), m.start(), m.end()) for m in re.finditer(r'[\wÀ-ỹ…]+', bai[:v.start()] if v else bai)]; D = {}
    for i in range(len(W) - n + 1): D.setdefault(tuple(w[0] for w in W[i:i + n]), []).append(i)
    X = max(((len(I), I[0]) for I in D.values() if len(I) >= lan and sum(bai[W[I[0] + j][1]].isupper() for j in range(n)) < 2), default=None)
    return (_gon(bai[W[X[1]][1]:W[X[1] + n - 1][2]]), X[0]) if X else None


def nn_vpcp_trong_ubnd(bai, co_quan):
    """Văn bản của UBND mà nơi nhận có dòng của Văn phòng Chính phủ ("BTCN, các PCN, Trợ lý TTg, TGĐ Cổng TTĐT"): mô hình chép mẫu của cơ quan khác, bỏ dòng ấy."""
    v = NOI_NHAN.search(bai)
    if not v or not re.search(r'UBND|Ủy\s+ban\s+nhân\s+dân', co_quan, re.I): return bai, []
    da = []; return bai[:v.start()] + re.sub(r'(?m)^[ \t]*-[^\n]*\b(?:Trợ\s+lý\s+TTg|TGĐ\s+Cổng\s+TTĐT|BTCN)[^\n]*\n', lambda m: da.append(_gon(m[0])) or '', bai[v.start():]), da


# ---------- QĐ-86: văn bản không số mà đề không hề giao
_LOAI = r'(?:Quyết\s+định|Nghị\s+quyết|Thông\s+báo(?:\s+kết\s+luận)?|Công\s+văn|[Vv]ăn\s+bản|Kết\s+luận|Báo\s+cáo|Tờ\s+trình|Chỉ\s+thị|Kế\s+hoạch|Công\s+điện)'
_REF = _LOAI + r'\s+số\s+…\s*(?:/\s*…\s*)?[/-]?\s*(?P<duoi>[A-ZĐ][\w&Đ-]*(?:(?<=-)\s+[A-ZĐ]\w*)?(?:/[A-ZĐ]\w*)?)(?:\s+ngày\s+(?:…\s+tháng\s+…\s+năm\s+…|…\s*/\s*…\s*/\s*…|…))?'
def bo_van_ban_tu_dan(bai, y):
    """Mô hình tự dẫn "Nghị quyết số …/NQ-CP ngày …" khi đề không giao văn bản nào như thế: bỏ dòng căn cứ, chữ "tại …", "theo …", ngoặc đơn. Đề còn văn bản cùng đuôi chưa có trong bài thì để nguyên cho cán bộ điền."""
    v = NOI_NHAN.search(bai); het = v.start() if v else len(bai); gon = lambda x: re.sub(r'\s', '', x).upper(); co = gon(bai[:het]); da = []
    con = {gon(m[2]) for m in re.finditer(r'(\d+[a-z]?)\s*/\s*((?:\d{4}\s*/\s*)?[A-ZĐ][\w&Đ-]*)', y) if gon(m[0]) not in co}
    if not y.strip(): return bai, da
    con |= {gon(x) for x in re.findall(r'…\s*/\s*((?:\d{4}\s*/\s*)?[A-ZĐ][\w&Đ-]*)', y)}      # QĐ-98: người giao việc cố ý chừa số ("văn bản số …/BTP-PLDSKT ngày …"): giữ để văn thư điền
    ngay_y = {(int(a), int(b), c) for a, b, c in re.findall(r'(?<![\d/])(\d{1,2})/(\d{1,2})/(\d{4})', y)}
    liet_ke = len(re.findall(r'(?:Nghị định|Luật|Nghị quyết|Thông tư)\s', ' '.join(d for d in y.split('\n') if re.match(r'\s*[-–+•*]\s*Căn\s+cứ', d, re.I)))) >= 3
    dau, than = bai[:bai.find('\n\n') + 1], bai[bai.find('\n\n') + 1:het]
    def bo(rx, giu=lambda m: ''):
        nonlocal than
        def f(m):
            if gon(m['duoi']) in con: return m[0]
            da.append(_gon(m[0]).strip(' (),;')); return giu(m)
        than = re.sub(rx, f, than)
    def can_cu(m):                                                                  # dòng căn cứ: bỏ từng văn bản không số, giữ văn bản đề có giao
        co_ngay = lambda x: any((int(a), int(b), c) in ngay_y for a, b, c in re.findall(r'ngày\s+(\d{1,2})(?:/|\s+tháng\s+)(\d{1,2})(?:/|\s+năm\s+)(\d{4})', re.split(r'\s(?:sửa\s+đổi|của\s+Nghị\s+định|của\s+Thông\s+tư|của\s+Nghị\s+quyết)', x)[0]))   # "QĐ 1300 (28/4/2021)": đề có văn bản mang ngày ấy, để cán bộ điền số
        if liet_ke: bo_nd = lambda x: re.match(r'(?:Căn\s+cứ\s+)?(?:Nghị\s+định|Thông\s+tư)\s+số\s+…\s*/', x) and not co_ngay(x)      # đề đã liệt kê căn cứ: nghị định không số máy tự thêm cũng bỏ
        else: bo_nd = lambda x: False
        P = re.split(r';\s*', m[0].strip().rstrip(';')); X = [x for x in P if (k := re.match(r'(?:Căn\s+cứ\s+)?' + _REF, x)) and gon(k['duoi']) not in con and not co_ngay(x) or bo_nd(x)]
        if not X: return m[0]
        da.extend(_gon(x)[:160] for x in X); giu = [x for x in P if x not in X]
        if not giu: return ''
        giu[0] = re.sub(r'^(?!Căn\s+cứ|Theo|Xét)', 'Căn cứ ', giu[0]); return '; '.join(giu) + ';\n\n'
    than = re.sub(r'(?m)^[ \t]*(?:Căn\s+cứ|(?:Nghị\s+định|Thông\s+tư|Nghị\s+quyết|Quyết\s+định)\s+số)\s(?=[^\n]*;[ \t]*$)[^\n]*\n+|^[ \t]*Căn\s+cứ\s[^\n]*(?:\n(?!\s*(?:\n|Căn\s+cứ|Theo\s|Xét\s|QUYẾT\s+ĐỊNH|Điều\s+\d|\d+\s*[.)]|[-–+•]))[^\n]+)*\n+', can_cu, than)
    bo(r'\s*\(\s*' + _REF + r'\s*\)')
    bo(r'(?:,)?\s+tại\s+(?:(?:khoản\s+\d+\s+)?Điều\s+\d+\s+)?' + _REF)
    bo(r',?(?<!kèm)\s+theo\s+(?:đúng\s+)?' + _REF + r'(?:\s+của\s+[A-ZĐÀÁẢÃẠĂÂÈÉÊÌÍÒÓÔƠÙÚƯÝỦỨ][^,;.\n]{2,60})?(?=\s*[;,.\n]|\s*$)')
    return dau + than + bai[het:], da


def van_ban_khong_so(bai, y):
    """Những chỗ còn dẫn văn bản không số sau khi đã bỏ: để cán bộ điền số hoặc xóa."""
    v = NOI_NHAN.search(bai); return [_gon(m[0]) for m in re.finditer(_REF, bai[bai.find('\n\n') + 1:v.start() if v else len(bai)])]


_DONG_KY = re.compile(r'^(?:\[Họ và tên\]|(?:(?:TM|KT|TL|TUQ|Q)\.\s*)?(?:PHÓ\s+|THỨ\s+)?(?:CHỦ TỊCH|THỦ TƯỚNG|BỘ TRƯỞNG|TRƯỞNG|CHỦ NHIỆM|GIÁM ĐỐC|CỤC TRƯỞNG|ỦY BAN NHÂN DÂN|CHÁNH VĂN PHÒNG)[^.\n]{0,40}|(?:Chánh Văn phòng|Phó Chánh Văn phòng|Phó Chủ tịch|Chủ tịch|Giám đốc|Phó Giám đốc|Bộ trưởng|Thứ trưởng|Phó Thủ tướng|Thủ tướng)[^.\n]{0,40})[;,]?$')
def bo_chu_ky_tren(bai):
    """Khối ký viết cả phía trên Nơi nhận trong khi phía dưới đã có: bỏ phần trên."""
    v = NOI_NHAN.search(bai)
    if not v: return bai, []
    than, duoi = bai[:v.start()].rstrip(), bai[v.start():]; D = than.split('\n'); da = []
    if not re.search(r'(?m)^\s*(?:\[Họ và tên\]|(?:(?:TM|KT|TL|TUQ|Q)\.\s*)?(?:PHÓ |THỨ )?(?:CHỦ TỊCH|THỦ TƯỚNG|BỘ TRƯỞNG|CHỦ NHIỆM|GIÁM ĐỐC|CHÁNH VĂN PHÒNG))', duoi): return bai, []
    while D and (not D[-1].strip() or _DONG_KY.match(D[-1].strip())):
        x = D.pop().strip()
        if x: da.insert(0, x)
    if not da: return bai, []
    than = re.sub(r'\.$', './.', '\n'.join(D).rstrip()) if not re.search(r'\./\.$', '\n'.join(D).rstrip()) else '\n'.join(D).rstrip()
    return than + '\n\n' + duoi.lstrip('\n'), da


def ket_luan_rong(bai, loai, trich_yeu):
    """Thông báo kết luận chỉ có đoạn mở đầu, danh sách dự họp và câu kết: chưa có kết luận nào."""
    if loai != 'Thông báo' or not re.search(r'kết\s+luận|ý\s+kiến', trich_yeu, re.I): return False
    v = NOI_NHAN.search(bai); than = bai[:v.start()] if v else bai; k = re.search(r'như\s+sau\s*:', than)
    if not k: k = re.search(r'\n\s*\n', than[than.find('chủ trì') if 'chủ trì' in than else 0:]); a = (than.find('chủ trì') if 'chủ trì' in than else 0) + k.end() if k else len(than)
    else: a = k.end()
    P = [x for x in re.split(r'\n\s*\n|\n(?=\s*(?:\d+\s*[.)]|[a-zđ]\)|[-–+•]))', than[a:]) if x.strip() and not re.search(r'thông\s+báo\s+(?:để|đến)|^\s*(?:Tham\s+)?[Dd]ự\s+(?:cuộc\s+)?họp', x)]
    return sum(len(x.split()) for x in P) < 25


def ten_pcn(bai, dan):
    """Dòng "VPCP: BTCN, PCN [Họ và tên]": câu dặn chỉ nêu một Phó Chủ nhiệm thì điền tên ấy."""
    T = {re.sub(r'\s+', ' ', m[1]).strip() for m in re.finditer(r'(?:PCN|Phó Chủ nhiệm)(?:\s+phụ\s+trách\s*:)?\s+(?:đ/c\s+|đồng\s+chí\s+)?((?:[' + _HOA + r'][a-zà-ỹđ]+\s*){2,4})', dan)}
    return re.sub(r'(?m)^(\s*-\s*VPCP\s*:[^\n]*?PCN\s+)\[Họ và tên\]', lambda m: m[1] + next(iter(T)), bai, count=1) if len(T) == 1 else bai


def bo_dia_chi_nn(bai, vao):
    """Địa chỉ trong ngoặc ở phần Nơi nhận ("Công ty A (202H, Đội Cấn, Hà Nội)") mà đề không cho: mô hình nhớ hoặc bịa, bỏ."""
    v = NOI_NHAN.search(bai)
    if not v: return bai, []
    da = []
    def f(m):
        if m[0].strip() in vao or not re.search(r'\d|đường|phố|phường|quận|Hà\s+Nội|Hồ\s+Chí\s+Minh', m[0]) or re.search(r'để\s+b/c|báo\s+cáo|đăng\s+tải|bản|^\s*\(\s*\d{1,2}\s*b?\s*\)$', m[0]): return m[0]
        da.append(_gon(m[0])); return ''
    return bai[:v.start()] + re.sub(r'\s*\([^()\n]{6,90}\)', f, bai[v.start():]), da


def don_nn(bai):
    """Phần Nơi nhận dính dòng: "…; - Lưu: VT" tách ra, chức danh ký lẫn vào cuối dòng ("các Phó Thủ tướng CP; PHÓ CHỦ NHIỆM;") bỏ đi."""
    v = NOI_NHAN.search(bai)
    if not v: return bai
    d = re.sub(r';[ \t]+-[ \t]+(?=[' + _HOA + r'])', ';\n- ', bai[v.start():])
    return bai[:v.start()] + re.sub(r'(?m)^([ \t]*-[^\n]*?;)[ \t]+(?:(?:KT|TM|TL)\.\s*)?(?:PHÓ |THỨ )?(?:CHỦ NHIỆM|CHỦ TỊCH|THỦ TƯỚNG|BỘ TRƯỞNG|GIÁM ĐỐC|THƯỜNG TRỰC)[^\n]*$', r'\1', d)


def dung_ngay_luat(bai, y):
    """"Luật Tổ chức chính quyền địa phương ngày …/…/…": đề có ghi ngày của đúng luật ấy thì điền; bài ghi ngày khác đề thì sửa theo đề."""
    da = []
    for m in re.finditer(r'(Luật (?!sửa)[' + _HOA + r'][^,;.()\d\n]{2,80}?) ngày (\d{1,2})/(\d{1,2})/(\d{4})', y):
        ng = f'{int(m[2]):02d}/{int(m[3])}/{m[4]}'; ng = ng if int(m[3]) > 2 else f'{int(m[2]):02d}/{int(m[3]):02d}/{m[4]}'
        def f(k):
            if re.fullmatch(r'0?%d\s*(?:/|\s+tháng\s+)\s*0?%d\s*(?:/|\s+năm\s+)\s*%s' % (int(m[2]), int(m[3]), m[4]), k[2].strip()): return k[0]
            da.append((ng, _gon(m[1]))); return k[1] + ng
        bai = re.sub(r'(' + re.sub(r'\s+', r'\\s+', re.escape(m[1]).replace('\\ ', ' ')) + r'\s+ngày\s+)((?:\d{1,2}|…)(?:\s*/\s*|\s+tháng\s+)(?:\d{1,2}|…)(?:\s*/\s*|\s+năm\s+)(?:\d{4}|…))', f, bai, flags=re.I)
    return bai, da


_NHAN = re.compile(r',?\s+(?:do|vì|bởi)\s+(?!(?:đó|vậy|thế|lẽ)\b)([^,;.\n]{10,200})(?=[,;.\n])|(?<=[.;]\s)Nguyên\s+nhân(?:\s+ban\s+đầu)?(?:\s+được\s+xác\s+định)?(?:\s+là)?(?:\s+do)?\s+([^;.\n]{10,200})(?=[;.\n])', re.I)
_TAI_NAN = re.compile(r'cháy|nổ|tai\s+nạn|sập|lật|đuối\s+nước|chết|tử\s+vong|thương\s+vong|sự\s+cố|sạt\s+lở', re.I)
def bo_nguyen_nhan(bai, de):
    """Vụ cháy, tai nạn: "do học sinh tự đốt nến gây cháy" mà đề không nêu nguyên nhân nào như thế. Quy trách nhiệm bằng chuyện bịa là lỗi nặng nhất, nên bỏ hẳn chứ không chỉ báo."""
    v = NOI_NHAN.search(bai); het = v.start() if v else len(bai); y1 = re.search(r'\n\s*1\s*[.)]', bai[:het]); het = min(het, y1.start() if y1 else het); da = []; co = do_phu._tieng(de)
    def f(m):
        c = m[1] or m[2]; moi = {x for x in do_phu._tieng(c) if not x.isdigit()} - co
        if len(moi) < 2 or not _TAI_NAN.search(bai[max(0, m.start() - 400):m.end()]): return m[0]
        da.append(_gon(m[0]).strip(' ,')); return ''
    return _NHAN.sub(f, bai[:het]) + bai[het:], da


def dien_ngay_so_hieu(bai, y):
    """"3001/QĐ-UBND ngày … tháng … năm …": đề có ngày của đúng số hiệu ấy thì điền ở mọi chỗ, kể cả khi ngày đó đã có ở chỗ khác trong bài."""
    V = {}; da = []
    for m in re.finditer(r'(\d+[a-z]?)\s*/\s*((?:\d{4}\s*/\s*)?[A-ZĐ][\w&Đ-]*)\s+ngày\s+(\d{1,2})/(\d{1,2})/(\d{4})', y): V.setdefault(re.sub(r'\s', '', m[1] + '/' + m[2]).upper(), set()).add((int(m[3]), int(m[4]), m[5]))
    def f(m):
        D = V.get(re.sub(r'\s', '', m[1]).upper())
        if not D or len(D) != 1: return m[0]
        d, t, n = next(iter(D)); ng = f'{d:02d} tháng {t:02d} năm {n}' if t < 3 and 'tháng' in m[3] else f'{d:02d} tháng {t} năm {n}' if 'tháng' in m[3] else f'{d:02d}/{t:02d}/{n}'
        da.append((f'{m[1]} ngày {ng}', f'{m[1]} ngày {d}/{t}/{n}')); return m[1] + m[2] + ng
    return re.sub(r'(\d+[a-z]?/(?:\d{4}/)?[A-ZĐ][\w&Đ-]*)(\s+ngày\s+)(…\s+tháng\s+…\s+năm\s+…|…\s*/\s*…\s*/\s*…)', f, bai), da


def dien_so_theo_ngay(bai, y):
    """"Quyết định số …/QĐ-BCT ngày 25/9/2026": đề có đúng một văn bản cùng đuôi, cùng ngày thì điền số."""
    V = {}; da = []
    for m in re.finditer(r'(\d+[a-z]?)\s*/\s*((?:\d{4}\s*/\s*)?[A-ZĐ][\w&Đ-]*)\s+ngày\s+(\d{1,2})/(\d{1,2})/(\d{4})', y): V.setdefault((re.sub(r'\s|\d{4}/', '', m[2]).upper(), int(m[3]), int(m[4]), m[5]), set()).add(m[1] + '/' + re.sub(r'\s', '', m[2]))
    def f(m):
        D = V.get((m[1].upper(), int(m[3]), int(m[4]), m[5]))
        if not D or len(D) != 1: return m[0]
        so = next(iter(D)); da.append((so, f'{so} ngày {m[3]}/{m[4]}/{m[5]}')); return so + m[2]
    return re.sub(r'…\s*/\s*(?:…\s*/\s*)?([A-ZĐ][\w&Đ-]*)(\s+ngày\s+(\d{1,2})(?:/|\s+tháng\s+)(\d{1,2})(?:/|\s+năm\s+)(\d{4}))', f, bai), da


def bo_thua_dat(bai, vao):
    """"Thửa đất số 589", "tờ bản đồ số 12" mà đề không cho: để trống."""
    da = []
    def f(m):
        if re.search(r'(?<!\d)' + m[2] + r'(?!\d)', vao): return m[0]
        da.append(_gon(m[0])); return m[1] + '…'
    return re.sub(r'((?:thửa(?:\s+đất)?|tờ\s+bản\s+đồ(?:\s+địa\s+chính)?)\s+số\s+)(\d+)', f, bai, flags=re.I), da


def lenh_quyet_dinh(bai, loai):
    """Quyết định có Điều 1 mà thiếu dòng "QUYẾT ĐỊNH:", hay mở như thông báo ("… có ý kiến như sau:"): dựng lại phần chuyển tiếp."""
    d = re.search(r'(?m)^[ \t]*Điều\s+1\s*[.:]', bai)
    if not loai.startswith('Quyết định') or not d or re.search(r'(?mi)^[^\n]*QUYẾT\s+ĐỊNH[ \t]*:[ \t]*$', bai[:d.start()]): return bai, ''
    truoc = bai[:d.start()].rstrip(); D = truoc.split('\n\n'); x = _gon(D[-1])
    m = re.match(r'(?:Xét|Theo)\s+(?:đề\s+nghị|báo\s+cáo|Tờ\s+trình)[^\n]*?(?=,\s+(?:Thủ\s+tướng|Phó\s+Thủ\s+tướng|Chủ\s+tịch|Bộ\s+trưởng|Ủy\s+ban|UBND)[^\n]*(?:ý\s+kiến|quyết\s+định|yêu\s+cầu|chỉ\s+đạo)[^\n]*:$)', x)
    if m: D[-1] = re.sub(r'^Xét', 'Theo', m[0]) + '.'
    elif re.search(r'(?:có\s+ý\s+kiến|kết\s+luận|chỉ\s+đạo)\s+như\s+sau\s*:$', x): D.pop()
    return '\n\n'.join(D) + '\n\nQUYẾT ĐỊNH:\n\n' + bai[d.start():], 'Thêm dòng “QUYẾT ĐỊNH:” trước Điều 1'


def ke_noi_dung_dieu(bai, de):
    """"Điều 11 quy định Chủ tịch Hội đồng có trách nhiệm …": đề chỉ giao số điều, nội dung điều là máy tự kể. Trả các câu cần đối chiếu với văn bản gốc."""
    v = NOI_NHAN.search(bai); ra = []
    for m in re.finditer(r'((?:khoản\s+\d+\s+)?Điều\s+\d+[a-z]?(?:\s+(?:Luật|Nghị\s+định|Thông\s+tư)[^,;.\n]{0,80}?)?)\s+(?:quy\s+định|nêu\s+rõ|ghi\s+rõ)(?:\s+rằng|:)?\s+([^.\n]{25,})', bai[:v.start()] if v else bai):
        w = {x for x in re.findall(r'[a-zà-ỹđ]+', m[2].lower())}; moi = w - set(re.findall(r'[a-zà-ỹđ]+', de.lower()))
        if len(moi) >= 5 and len(moi) >= 0.3 * len(w): ra.append(_gon(m[0]))
    return ra


_HOA_ = 'A-ZĐÀÁẢÃẠĂẰẮẲẴẶÂẦẤẨẪẬÈÉẺẼẸÊỀẾỂỄỆÌÍỈĨỊÒÓỎÕỌÔỒỐỔỖỘƠỜỚỞỠỢÙÚỦŨỤƯỪỨỬỮỰỲÝỶỸỴ'
def ten_truong(bai, ty):
    """Thân bài mở ra đã nói "nhà tạm của trường" mà chưa hề nêu tên trường: lần đầu ghi đủ tên như ở trích yếu."""
    m = re.search(r'((?:Trường|Bệnh\s+viện)\s+(?:(?:Mầm non|Tiểu học|Trung học(?: cơ sở| phổ thông)?|Đại học|Cao đẳng|THCS|THPT|Đa khoa|Phụ sản|Nhi)\s+)*[' + _HOA_ + r'][\wÀ-ỹ]*(?:\s+[' + _HOA_ + r'][\wÀ-ỹ]*)*)', ty)
    d = bai.find('\n\n', bai.find(_gon(ty)[-20:]) if _gon(ty)[-20:] in bai else 0); v = NOI_NHAN.search(bai)
    if not m or d < 0 or m[1].split()[0] in bai[d:v.start() if v else len(bai)]: return bai, ''
    loai = m[1].split()[0].lower(); k = re.compile(r'(?<=của )' + loai + r'(?=[\s,.;])').search(bai, d, v.start() if v else len(bai))
    return (bai[:k.start()] + _gon(m[1]) + bai[k.end():], _gon(m[1])) if k else (bai, '')


def kem_theo(bai, y):
    """"Quy chế làm việc của Chính phủ: kèm Nghị định số 39/2022/NĐ-CP ngày 18/6/2022": lần đầu nhắc tới quy chế thì ghi "(ban hành kèm theo Nghị định số …)"."""
    v = NOI_NHAN.search(bai); het = v.start() if v else len(bai); da = []
    for m in re.finditer(r'(?m)^\s*[-–+•*]\s*((?:Quy chế|Quy định|Chương trình|Kế hoạch|Đề án|Điều lệ|Quy trình)[^:;\n]{4,90}?)\s*:?\s+(?:ban\s+hành\s+)?kèm(?:\s+theo)?\s+((?:Nghị định|Quyết định|Thông tư|Nghị quyết)\s+số\s+[\w/&-]+\s+ngày\s+[\d/]+)', y):
        ten, vb = _gon(m[1]), _gon(m[2]); so = re.search(r'số\s+(\S+)', vb)[1]
        if so in bai[:het]: continue
        k = re.compile(re.escape(ten).replace(r'\ ', r'\s+') + r'(?!\s*(?:\(|ban\s+hành|kèm))', re.I).search(bai, max(bai.find('\n\n'), 0), het)
        if k: bai = bai[:k.end()] + f' (ban hành kèm theo {vb})' + bai[k.end():]; het += len(vb) + 25; da.append(f'{ten} (ban hành kèm theo {vb})')
    return bai, da


_LVB = r'(?:Nghị\s+định|Thông\s+tư|Nghị\s+quyết|Quyết\s+định|Chỉ\s+thị|Kế\s+hoạch)'
_NGAY_TRONG = r'(?:\s+ngày\s+…(?:\s*/\s*…\s*/\s*…|\s+tháng\s+…\s+năm\s+…))?'
def bo_quan_he_ma(bai):
    """"Thông tư số 37/2025/TT-BCT … sửa đổi, bổ sung một số điều của Thông tư số …/…/TT-BCT ngày … quy định chi tiết …": quan hệ với một văn bản không số là máy tự đặt, bỏ đúng đoạn ấy."""
    v = NOI_NHAN.search(bai); i = v.start() if v else len(bai); d = re.search(r'(?m)^[ \t]*Điều\s+1\s*[.:]', bai); i = min(i, d.start() if d else i); da = []
    def f(m): da.append(_gon(m[0])[:140]); return m['giu'] if m['giu'] else ''
    than = re.sub(r'(?P<ma>' + _LVB + r'\s+số\s+…\s*/\s*(?:…\s*/\s*)?[A-ZĐ][\w&Đ-]*' + _NGAY_TRONG + r'\s+và\s+)(?P<giu>' + _LVB + r'\s+số\s+\d)', f, bai[:i])
    than = re.sub(r'\s+sửa\s+đổi(?:,\s*bổ\s+sung)?(?:\s+một\s+số\s+(?:điều|nội\s+dung)\s+của)?\s+' + _LVB + r'\s+số\s+…\s*/\s*(?:…\s*/\s*)?[A-ZĐ][\w&Đ-]*' + _NGAY_TRONG + r'(?:\s+của\s+[A-ZĐỦ][^,;.\n]{3,70}?(?=\s+(?:quy\s+định|về|ban\s+hành|hướng\s+dẫn)|\s*[;,.\n]))?(?P<giu>)', f, than)
    return than + bai[i:], da


def bo_luat_ngoai_de(bai, y, cq=''):
    """Đề đã liệt kê căn cứ: "Luật … ngày …/…/…" không ngày, không có tên trong đề là máy tự thêm; chỉ bỏ hẳn luật sai cấp (Luật Tổ chức Chính phủ trong quyết định của địa phương), luật khác để cán bộ xem. Trả (bài, [đã bỏ], [căn cứ có số thật nhưng ngoài đề])."""
    if len(re.findall(r'(?:Nghị định|Luật|Nghị quyết|Thông tư)\s', ' '.join(d for d in y.split('\n') if re.match(r'\s*[-–+•*]\s*Căn\s+cứ', d, re.I)))) < 3: return bai, [], []
    d = re.search(r'(?m)^[ \t]*(?:QUYẾT\s+ĐỊNH\s*:|Điều\s+1\s*[.:])', bai); i = d.start() if d else 0; yl = _gon(y).lower(); da = []; ngoai = []
    def f(m):
        P = re.split(r';\s*', m[0].strip().rstrip(';')); giu = []
        for x in P:
            k = re.match(r'(?:Căn\s+cứ\s+)?((?:Luật|Bộ\s+luật)\s+[^;\d…]{3,90}?)\s+ngày\s+…', x)
            if k and _gon(k[1]) == 'Luật Tổ chức Chính phủ' and re.match(r'(?:Ủy ban nhân dân|UBND|Hội đồng nhân dân|Sở)\s', cq) and _gon(k[1]).lower() not in yl: da.append(_gon(x)[:120]); continue
            s = re.match(r'(?:Căn\s+cứ\s+)?' + _LVB + r'\s+số\s+(\d+[a-z]?/(?:\d{4}/)?[A-ZĐ][\w&Đ-]*)', x)
            s = s or re.match(r'(?:Căn\s+cứ\s+)?(?:Luật|Bộ\s+luật)\s+[^;\n]*?số\s+(\d+/\d{4}/QH\d+)', x)
            if s and s[1].lower() not in yl: ngoai.append(_gon(x)[:120])
            giu.append(x)
        if len(giu) == len(P): return m[0]
        if not giu: return ''
        giu[0] = re.sub(r'^(?!Căn\s+cứ|Theo|Xét)', 'Căn cứ ', giu[0]); return '; '.join(giu) + ';\n\n'
    return re.sub(r'(?m)^[ \t]*Căn\s+cứ\s[^\n]*\n+', f, bai[:i]) + bai[i:], da, ngoai


def dien_van_ban_theo_ngay(bai, y):
    """"văn bản số …/UBND-TH ngày 07/4/2026" mà đề có đúng một văn bản ngày ấy chưa dùng: ghi đúng loại, số của đề."""
    V = {}; da = []; co = re.sub(r'\s', '', bai)
    for m in re.finditer(r'((?:Báo cáo|Tờ trình|Công văn|Văn bản|văn bản|báo cáo|Quyết định|Thông báo|Kết luận)(?:\s+thẩm\s+định)?)\s+(?:số\s+)?(\d+[\w.]*/[A-ZĐ][\w&Đ-]*)\s+ngày\s+(\d{1,2})/(\d{1,2})/(\d{4})', y): V.setdefault((int(m[3]), int(m[4]), m[5]), []).append((m[1], m[2]))
    def f(m):
        L = [x for x in V.get((int(m['d']), int(m['t']), m['n']), []) if x[1] not in co]
        if len(L) != 1 or len(V[(int(m['d']), int(m['t']), m['n'])]) != 1: return m[0]
        lo, so = L[0]; lo = lo if m['lo'][0].isupper() else lo[0].lower() + lo[1:]; da.append((so, f'{lo} số {so}')); return f"{lo} số {so}{m['ng']}"
    return re.sub(r'(?P<lo>[Vv]ăn bản|[Cc]ông văn|[Bb]áo cáo|[Tt]ờ trình)\s+số\s+…\s*/\s*(?:…\s*/\s*)?[A-ZĐ][\w&Đ-]*(?P<ng>\s+ngày\s+(?P<d>\d{1,2})(?:/|\s+tháng\s+)(?P<t>\d{1,2})(?:/|\s+năm\s+)(?P<n>\d{4}))', f, bai), da


def them_hieu_luc(bai, loai, y):
    """Đề giao "hiệu lực từ ngày ký" mà quyết định không có câu hiệu lực: thêm vào đầu điều cuối."""
    v = NOI_NHAN.search(bai); het = v.start() if v else len(bai)
    if not loai.startswith('Quyết định') or not re.search(r'hiệu\s+lực[^.;\n]{0,30}từ\s+(?:ngày|khi)\s+ký', y, re.I) or re.search(r'có\s+hiệu\s+lực', bai[:het], re.I): return bai, False
    D = list(re.finditer(r'(?m)^[ \t]*Điều\s+\d+\s*[.:]\s*', bai[:het]))
    if not D or not re.search(r'chịu\s+trách\s+nhiệm\s+thi\s+hành', bai[D[-1].end():het]): return bai, False
    return bai[:D[-1].end()] + 'Quyết định này có hiệu lực thi hành kể từ ngày ký.\n\n' + bai[D[-1].end():], True


_BO_CU = re.compile(r'Bộ\s+(?:Kế\s+hoạch\s+và\s+Đầu\s+tư|Giao\s+thông\s+vận\s+tải|Tài\s+nguyên\s+và\s+Môi\s+trường|Nông\s+nghiệp\s+và\s+Phát\s+triển\s+nông\s+thôn|Thông\s+tin\s+và\s+Truyền\s+thông|Lao\s+động)')
def nn_bo_cu(bai, ngay, vao):
    """Từ 01/3/2025 các bộ này đã sáp nhập: dòng nơi nhận ghi bộ cũ mà đề không nhắc thì bỏ."""
    v = list(NOI_NHAN.finditer(bai)); da = []
    if not v or str(ngay) < '2025-03-01' or not re.match(r'\d{4}-', str(ngay)): return bai, da
    def f(m):
        k = _BO_CU.search(m[0])
        if not k or _gon(k[0]).lower() in _gon(vao).lower(): return m[0]
        da.append(_gon(m[0]).strip('- ;')); return ''
    i = v[-1].start(); return bai[:i] + re.sub(r'(?m)^[ \t]*-[^\n]*\n', f, bai[i:]), da


_DAU_NG = r'(?:Bộ\s+trưởng|Chủ\s+tịch|Thủ\s+trưởng|Bí\s+thư|Trưởng\s+ban|Ban\s+[A-ZĐ]|Ủy\s+ban|UBND|Bộ\s+[A-ZĐ]|Văn\s+phòng|Viện|Tòa\s+án|Ngân\s+hàng|Thanh\s+tra|Kiểm\s+toán|Tập\s+đoàn|Tổng\s+công\s+ty|Đài|Thông\s+tấn|Hội|Sở)'
def kinh_gui_deu(bai):
    """"Kính gửi" nhiều dòng, dòng cuối phẩy, dòng gộp hai nơi: mỗi nơi một dòng, cuối dòng chấm phẩy."""
    m = re.search(r'(?m)^([ \t]*Kính\s+gửi\s*:)[ \t]*\n((?:[ \t]*-[^\n]+\n){2,})', bai)
    if not m or not re.search(r',[ \t]*\n', m[2]): return bai, False
    x = _gon(re.sub(r'\n[ \t]*-\s*', ' ', '\n' + m[2])).strip(' .;,'); P = [p.strip(' ;,') for p in re.split(r'[,;]\s+(?=' + _DAU_NG + r')', x)]
    return (bai[:m.start()] + m[1] + '\n' + ';\n'.join('- ' + p for p in P) + '.\n' + bai[m.end():], True) if len(P) >= 2 else (bai, False)


def ten_pttg(bai, vao):
    """Nơi nhận "PTTg [Họ và tên]" mà đề chỉ nói tới một Phó Thủ tướng: điền tên ấy."""
    T = {_gon(x) for x in re.findall(r'(?:Phó Thủ tướng(?: Thường trực)?(?: Chính phủ)?|PTTg(?:TT)?)\s+((?:[' + _HOA_ + r'][a-zà-ỹđ]+\s+){1,3}[' + _HOA_ + r'][a-zà-ỹđ]+)', vao)}; T = {t for t in T if not re.match(r'(?:Thường|Chính)', t)}
    v = list(NOI_NHAN.finditer(bai))
    if len(T) != 1 or not v: return bai
    i = v[-1].start(); return bai[:i] + re.sub(r'((?:Phó Thủ tướng(?: Thường trực)?(?: Chính phủ)?|PTTg(?:\s*TT)?)\s+)\[Họ và tên\]', lambda m: m[1] + next(iter(T)), bai[i:])


def cau_ket_co_quan(bai, vao):
    """"thông báo để các Bộ: A, B, C biết, thực hiện" có bộ đề không hề nhắc: ghi chung "các bộ, cơ quan liên quan"."""
    v = NOI_NHAN.search(bai); het = v.start() if v else len(bai); m = None
    for m in re.finditer(r'(thông\s+báo\s+(?:để\s+)?)([^.\n]{5,400}?)(\s+biết,\s*(?:thực\s+hiện|phối\s+hợp))', bai[:het]): pass
    if not m: return bai, []
    g = _gon(vao).lower(); P = [p.strip() for p in re.split(r',\s*(?=[' + _HOA_ + r']|[Cc]ác\s)|\s+và\s+(?=(?:Bộ|Ủy ban|Ngân hàng|Văn phòng|Viện|các\s))|:\s*', m[2])]
    la = [p for p in P if re.search(r'[A-ZĐ]', p[:1]) and _gon(re.sub(r'^Bộ\s+', '', p)).lower() not in g]
    if not la: return bai, []
    return bai[:m.start(2)] + 'các bộ, cơ quan liên quan' + bai[m.end(2):], la


def noi_dong_do(bai):
    """"…; Giám đốc Sở Công Thương;\\n\\nthủ trưởng cơ quan …": đoạn bắt đầu bằng chữ thường sau dấu chấm phẩy là câu bị ngắt."""
    v = NOI_NHAN.search(bai); i = v.start() if v else len(bai); return re.sub(r'([;,])[ \t]*\n[ \t]*\n(?=[a-zà-ỹđ][^)\s.]*\s)', r'\1 ', bai[:i]) + bai[i:]


def bo_cau_noi_them(bai, y, ty=''):
    """Mục đã chép trọn một ý của đề rồi viết thêm câu không khớp ý nào ("Trong bối cảnh giá thế giới tăng cao …"): bỏ câu thêm. Câu có một nửa số chữ nằm trong một ý của đề thì giữ."""
    v = NOI_NHAN.search(bai); het = v.start() if v else len(bai); W = lambda t: set(re.findall(r'[a-zà-ỹđ]+', t.lower())); da = []
    Y = [_gon(re.sub(r'^\s*[-–+•*]\s*', '', d)).rstrip('.;') for d in y.split('\n') if len(d.split()) >= 8]; YC = [c.strip().rstrip('.;') for t in Y for c in re.split(r'(?<=[a-zà-ỹđ)\d])[.]\s+', t) if len(c.split()) >= 8]; Y = Y + [c for c in YC if c not in Y]; WY = [W(t) for t in Y]; than_g = _gon(bai[:het]); doi = lambda t: list(zip(w := re.findall(r'[a-zà-ỹđ]+', t.lower()), w[1:])); DY = set(doi(' '.join(Y) + ' ' + ty))
    def f(m):
        d = m[0]; g = _gon(d)
        ks = [t for t in Y + YC if len(t) >= 45 and t in g]
        if not ks: return d
        k = max(ks, key=lambda t: g.index(t) + len(t))                                # ý nằm cuối cùng trong đoạn; sau đó mới là phần máy viết thêm
        i = g.index(k) + len(k); nc = re.match(r'\s+\(nếu\s+có\)', g[i:]); i += nc.end() if nc else 0; sau = g[i:].lstrip('.; ')
        if g[i:i + 1] == ';':                                                         # "…; chịu trách nhiệm trước … về tính chính xác của thông tin": vế nối thêm không có trong đề
            ve = re.match(r';\s+([^.\n]+)', g[i:]); B = doi(ve[1]) if ve else []
            if ve and len(B) >= 8 and not re.search(r'\d', ve[1]) and not ve[1].rstrip().endswith(':') and sum(x not in DY for x in B) >= 0.6 * len(B): da.append(ve[1]); return (g[:i] + g[i + ve.end():]).rstrip(' .;') + '.'
            return d
        if g[i:i + 1] in (',', ' '):                                                  # "… giai đoạn 1, trong đó có các nội dung: (i) …", "… Kỳ họp thứ 6 của … theo Nghị quyết số …"
            ds = re.match(r',\s+(?:trong\s+đó|gồm|bao\s+gồm|cụ\s+thể)[^.\n]*?:\s*(?:\(i\)|a\)|\(1\))[^\n]*$', g[i:]); ve = ds or re.match(r',?\s+[^.;\n]+', g[i:]); B = doi(ve[0]) if ve else []; bong = bool(ve and re.search(r'số\s+…\s*/', ve[0]))
            moi_ = len(B) >= 9 and sum(x not in DY for x in B) >= 0.6 * len(B) if ds or g[i] == ',' else len(B) >= 14 and sum(x not in DY for x in B) >= 0.75 * len(B)
            if ve and not ve[0].rstrip().endswith(':') and (bong and sum(x not in DY for x in B) >= 0.15 * len(B) or moi_ and not re.search(r'\d', re.sub(r'\(\d\)', '', ve[0]))): da.append(ve[0].strip(' ,')); return (g[:i] + g[i + ve.end():]).rstrip(' ;')  + ('' if g[i + ve.end():].strip() else '.')
            return d
        if len(sau.split()) < 8 or g[i:i + 1] != '.' or not re.match(r'[' + _HOA_ + r']', sau): return d      # chỉ bỏ câu mới hẳn, không bỏ vế nối tiếp
        C = re.split(r'(?<=[a-zà-ỹđ)\d][.;])\s+(?=[' + _HOA_ + r'])', sau); giu = []
        for c in C:
            w = W(c)
            w0 = max(range(len(WY)), key=lambda n: len(w & WY[n]) / max(1, len(w)))
            sc = set(re.findall(r'\d+(?:/\d+)+', c)); nham = 'đã' in w and sc and any('đã' not in WY[n] and Y[n] in than_g and sc <= set(re.findall(r'\d+(?:/\d+)+', Y[n])) and len(w & WY[n]) >= 0.4 * len(w) for n in range(len(Y)))
            if nham: da.append(c.strip()); continue      # cùng hạn với việc phải làm mà kể là đã làm
            if 'đã' in w and 'đã' not in WY[w0] and len(w & WY[w0]) >= 0.5 * len(w) and Y[w0] in than_g and not c.rstrip().endswith(':'): da.append(c.strip()); continue      # đề giao việc phải làm, bài đã ghi rồi, câu này lại kể là đã làm
            if len(c.split()) < 8 or re.search(r'\d', c) or c.rstrip().endswith(':') or _KHUON.search(c) or max(len(w & a) for a in WY) >= 0.5 * len(w) or any(len(w & a) >= 0.5 * len(a) for a in WY): giu.append(c)      # câu chứa quá nửa một ý khác của đề: là ý ấy, viết dài ra
            else: da.append(c.strip())
        if len(giu) == len(C): return d
        return (g[:i] + '. ' + ' '.join(giu)).rstrip(' ').rstrip('.;') + '.'
    return re.sub(r'(?m)^(?!\s*(?:Điều\s|Căn\s+cứ))[^\n]{90,}$', f, bai[:het]) + bai[het:], da


def phu_luc(bai, y, loai, so, ngay, cq):
    """Đề giao "Phụ lục … mục" mà bài chỉ ghi "tại Phụ lục kèm theo": dựng phụ lục nguyên văn từ yêu cầu, đặt sau chữ ký."""
    D = y.split('\n'); i = next((k for k, d in enumerate(D) if re.match(r'\s*[-–+•*]\s*Phụ\s+lục\b', d)), None)
    if i is None or not re.search(r'Phụ\s+lục', bai) or re.search(r'(?m)^[ \t]*PHỤ\s+LỤC', bai): return ''
    L = [D[i]]
    for d in D[i + 1:]:
        if not re.match(r'\s*[-–+•*]\s*Mục\s+\d', d): break
        L.append(d)
    ra = []
    for d in L:
        d = re.sub(r'^\s*[-–+•*]\s*(?:Phụ\s+lục(?:\s+(?:gồm\s+)?\d+\s+mục)?\s*[.,:]?\s*)?', '', d); d = d[:1].upper() + d[1:]
        for c in re.split(r'(?<=\.)\s+(?=Mục\s+\d)', d):
            P = re.split(r'\s*\((\d{1,2})\)\s+', c)
            if len(P) < 5: ra.append(c.strip()); continue
            ra.append(P[0].rstrip()); cuoi = ''
            for so_, nd in zip(P[1::2], P[2::2]):
                k = re.match(r'(.*?\.)\s+([A-ZĐ].*)$', nd, re.S) if so_ == P[-2] else None
                if k: nd, cuoi = k[1], k[2]
                ra.append(f'{so_}. {nd.strip()[:1].upper()}{nd.strip()[1:]}')
            if cuoi: ra.append(re.sub(r'^Dẫn\s+thêm', 'Căn cứ thêm', cuoi.strip()))
    if sum(len(x) for x in ra) < 60: return ''
    n = re.match(r'(\d{4})-(\d\d)-(\d\d)', str(ngay)); nd = ' ' + _ND(n[3], n[2], n[1]) if n else ''
    return 'PHỤ LỤC\n(Kèm theo ' + re.sub(r'\s*\(.*', '', loai) + f' số {so}{nd} của {cq})\n\n' + '\n\n'.join(ra) + '\n'


def dien_so_theo_cau_de(bai, y):
    """Câu còn đúng một "Quyết định số …/QĐ-UBND" mà dòng tương ứng của đề có đúng một số hiệu cùng đuôi chưa dùng trong câu: điền số ấy."""
    v = NOI_NHAN.search(bai); het = v.start() if v else len(bai); W = lambda t: set(re.findall(r'[a-zà-ỹđ]{2,}', t.lower())) - _DEM; da = []
    SH = r'(\d+[a-z]?)\s*/\s*((?:\d{4}/)?[A-ZĐ][\w&Đ-]*)'; L = [(W(d), set(re.findall(SH, d))) for d in re.split(r'\n|(?<=[a-zà-ỹđ\dA-Z][.;])\s+(?=[' + _HOA_ + r'])', y)]
    Q = {}
    for a, b, n, t, na in re.findall(SH + r'\s+ngày\s+(\d{1,2})/(\d{1,2})/(\d{4})', y): Q[(a, b)] = f'ngày {int(n)}/{int(t)}/{na}' if int(t) > 2 else f'ngày {int(n)}/{int(t):02d}/{na}'
    def f(m):
        c = m[0]; T = re.findall(r'số\s+…\s*/\s*([A-ZĐ][\w&Đ-]*)', c)
        if len(T) != 1 or len(set(re.findall(SH, c))) < 1: return c
        co = set(re.findall(SH, c)); X = [(s - co) for w, s in L if s & co and len({x for x in s if x[1] == T[0]}) >= 2 and len(w & W(c)) >= 0.3 * len(w)]
        X = [{x for x in s if x[1] == T[0]} for s in X]; X = {next(iter(s)) for s in X if len(s) == 1}
        if len(X) != 1: return c
        a, b = next(iter(X)); da.append((f'{a}/{b}', f'{a}/{b} {Q.get((a, b), "")}'.strip()))
        return re.sub(r'số\s+…\s*/\s*' + re.escape(b) + r'(?:\s+ngày\s+…(?:\s*/\s*…\s*/\s*…|\s+tháng\s+…\s+năm\s+…))?', f'số {a}/{b}' + (' ' + Q[(a, b)] if (a, b) in Q else ''), c, count=1)
    return re.sub(r'(?m)^(?!\s*Căn\s+cứ)[^\n]+$', f, bai[:het]) + bai[het:], da


def nn_cac_bo(bai, loai, y, vao):
    """Thông báo kết luận: dòng "Các Bộ: CT, KHĐT, GTVT" chỉ giữ bộ đề có nhắc, thêm bộ được giao việc còn thiếu."""
    import chuan_yeu_cau as CY
    v = list(NOI_NHAN.finditer(bai)); da = []
    if loai.startswith('Quyết định') or not v: return bai, da
    i = v[-1].start(); m = re.compile(r'(?m)^([ \t]*-[ \t]*Các [Bb]ộ(?:, cơ quan)?:?\s+)([A-ZĐ&]{2,}(?:,\s*[A-ZĐ&]{2,})*)([ \t]*[;,.]?[ \t]*)$').search(bai, i)
    if not m: return bai, da
    g = _gon(vao).lower(); T = [x.strip() for x in m[2].split(',')]; giu = [x for x in T if x not in CY.BO or 'bộ ' + CY.BO[x].lower() in g or re.search(r'bộ[^.;\n]{0,160}' + re.escape(CY.BO[x].lower()), g)]
    ten = {CY.BO[x] for x in giu if x in CY.BO}; giao = [t for t in dict.fromkeys(re.findall(r'(?m)^\s*[-–+•*]\s*Bộ\s+(' + CY._TB + r')(?=[\s,:])', y)) if t not in ten] if loai.startswith('Thông báo') else []      # công văn, công điện: nơi được giao đã ở "Như trên"
    for k in re.findall(r'gửi\s+(?:các\s+)?([^.;\n]{4,240})', vao) if loai.startswith('Thông báo') else []: giao += [t for t in re.findall(CY._TB, k) if t not in ten and t not in giao]      # "gửi các bộ Y tế, Công an …" trong câu dặn
    nguoc = {}; [nguoc.setdefault(b, a) for a, b in CY.BO.items()]; moi = giu + [nguoc[t] for t in giao if t in nguoc]
    if moi == T: return bai, da
    if not moi: return bai[:m.start()] + bai[m.end():].lstrip('\n'), [CY.BO.get(x, x) for x in T]
    da = [CY.BO.get(x, x) for x in T if x not in giu]; return bai[:m.start(2)] + ', '.join(moi) + bai[m.end(2):], da


_CQ_BH = r'\s+của\s+(?:Chính\s+phủ|Thủ\s+tướng\s+Chính\s+phủ|Quốc\s+hội|Ủy\s+ban\s+Thường\s+vụ\s+Quốc\s+hội|Bộ\s+trưởng\s+Bộ\s+(?:' + '|'.join(sorted({re.escape(x) for x in __import__('chuan_yeu_cau').BO.values()}, key=len, reverse=True)) + r'))'
def trich_yeu_that(bai, I, chuan):
    """Căn cứ có số và ngày khớp đúng một văn bản trong chỉ mục công khai: ghi trích yếu thật thay cho lời máy tự kể. I: {số hiệu: [(ngày, trích yếu)]}."""
    import chuan_yeu_cau as CY
    d = re.search(r'(?m)^[ \t]*(?:QUYẾT\s+ĐỊNH\s*:|Điều\s+1\s*[.:])', bai); i = d.start() if d else 0; da = []; am = lambda t: set(re.findall(r'[a-zà-ỹđ]+', t.lower()))
    def mot(x):
        m = re.match(r'((?:Căn\s+cứ\s+)?(Nghị\s+định|Thông\s+tư|Nghị\s+quyết|Quyết\s+định|Chỉ\s+thị)\s+số\s+(\d+[a-z]?/(?:\d{4}/)?(NĐ-CP|NQ-CP|QĐ-TTg|CT-TTg|TT-B[A-ZĐ]+|TT-NHNN))\s+ngày\s+(\d{1,2})(?:/|\s+tháng\s+)(\d{1,2})(?:/|\s+năm\s+)(\d{4}))(' + _CQ_BH + r')?(.*)$', x, re.S)
        if not m: return x
        L = {t for n, t in I.get(chuan(m[3]), []) if n == f'{int(m[7]):04d}-{int(m[6]):02d}-{int(m[5]):02d}'}
        if len(L) != 1: return x
        ty = _gon(next(iter(L))).rstrip('.;'); mo = _gon(m[9]).strip(' ,;.')
        if '[' in ty or '…' in ty or not 15 <= len(ty) <= 420 or re.search(r'\d+/(?:\d{4}/)?[A-ZĐ]', mo) and not re.search(r'\d+/(?:\d{4}/)?[A-ZĐ]', ty): return x
        a, b = am(mo), am(ty)
        if mo and len(a & b) >= 0.8 * len(a | b): return x
        ky = m[4]; bo = CY.BO.get(ky[4:]) if ky.startswith('TT-B') else None
        cq = m[8] or {'NĐ-CP': ' của Chính phủ', 'NQ-CP': ' của Chính phủ', 'QĐ-TTg': ' của Thủ tướng Chính phủ', 'CT-TTg': ' của Thủ tướng Chính phủ'}.get(ky) or (' của Bộ trưởng Bộ ' + bo if bo else '')
        ty = re.sub(r'(?<!\d)ngày (\d{1,2}) tháng (\d{1,2}) năm (\d{4})', r'ngày \1/\2/\3', ty); da.append(m[3]); return _gon(m[1]) + cq + ' ' + ty[0].lower() + ty[1:]
    def f(m):
        P = re.split(r';\s*', m[0].strip().rstrip(';')); X = [mot(p) for p in P]; return m[0] if X == P else '; '.join(X) + ';\n\n'
    return re.sub(r'(?m)^[ \t]*Căn\s+cứ\s[^\n]*\n+', f, bai[:i]) + bai[i:], da


_VP = [(r'(?<!việc )thực\s+hiện\s+phải(?=\s)', 'phải'), (r'phải\s+ra\s+được', 'phải xác định được'), (r'bám\s+(?:luật|pháp\s+luật)\s+hiện\s+hành', 'bám sát quy định của pháp luật hiện hành'), (r'cốt\s+(?:là\s+)?để', 'để'), (r'có\s+học\s+hàm(?=\s+(?:ThS|TS|[Tt]hạc\s+sĩ|[Tt]iến\s+sĩ))', 'có học vị'), (r'ThS(?=[,:;.\s]|$)', 'Thạc sĩ'), (r'(?<=\], )TS(?=,)', 'Tiến sĩ'), (r'còn\s+phải(?=\s+(?:tổ\s+chức|xây\s+dựng|thực\s+hiện|rà\s+soát|báo\s+cáo))', 'phải'), (r'(?<=tai nạn )kiểu\s+này', 'tương tự'), (r'(?<=sự cố )kiểu\s+này', 'tương tự'), (r'nêu\s+(?:ở|tại)\s+phần\s+(?:kính\s+)?gửi(?:\s+văn\s+bản)?', 'nêu trên'), (r'báo\s+cáo\s+((?:tiến\s+độ|kết\s+quả|tình\s+hình)\s+)?(?=cho\s+(?:người\s+)?dân)', r'thông báo \1'), (r'nhờ(?=\s+(?:Hiệp\s+hội|Bộ|Sở|Ủy\s+ban|Báo|Đài|Hội|Ban|Công\s+an|Liên\s+đoàn))', 'đề nghị'), (r'hàng\s+(?:hóa\s+)?nhà\s+nước(?:\s+do\s+[Nn]hà\s+nước)?\s+định\s+giá', 'hàng hóa do Nhà nước định giá'), (r'lo\s+(?=hàng\s+(?:dự\s+trữ|hóa|thiết\s+yếu))', 'bảo đảm '), (r'(?<!kêu )gọi(?=\s+(?:xã\s+hội\s+hóa|vốn|đầu\s+tư)(?![\wÀ-ỹ]))', 'kêu gọi'), (r'sửa\s+đỗi', 'sửa đổi'), (r'xin\s+(?=(?:ban\s+hành|điều\s+chỉnh|lùi|gia\s+hạn|bổ\s+sung|hỗ\s+trợ|chủ\s+trương)\s)', 'đề nghị '), (r'hỏi\s+thêm\s+ý\s+kiến', 'lấy thêm ý kiến'), (r'(?:bảo\s+đảm|đảm\s+bảo)\s+khớp\s+với', 'bảo đảm phù hợp với'), (r'(?<!phê )(?<!xét )(?<!kiểm )duyệt(?=\s+(?:Đề\s+án|Kế\s+hoạch|Quy\s+hoạch|[Dd]ự\s+án|Chiến\s+lược|Chương\s+trình))', 'phê duyệt'), (r'\s*(?:từ\s+)?năm\s+ngoái,?\s+(?:theo|tại)(?=\s+(?:văn|công|thông|chỉ))', ' tại'), (r'đề\s+nghị\s+kiến\s+nghị', 'kiến nghị'), (r'trái\s+luật', 'trái pháp luật'), (r'dẹp\s+bỏ', 'loại bỏ'), (r'chưa\s+đến\s+nơi\s+đến\s+chốn', 'chưa đầy đủ'), (r'(?:tồn\s+tại\s+)?kẽ\s+hở', 'sơ hở'), (r'chết\s+đuối', 'tử vong do đuối nước'), (r'(?:dồn|dốc)\s+(?:toàn\s+)?lực(?=\s+đúng)', 'tập trung nguồn lực, bảo đảm'), (r'(?:dồn|dốc)\s+(?:toàn\s+)?lực(?!\s+lượng)', 'tập trung nguồn lực'), (r'dốc\s+sức', 'tập trung lực lượng'),
       (r'nối\s+kết', 'kết nối'), (r'(?:tiền\s+)?đúng\s+hẹn', 'đúng thời hạn'), (r'làm\s+giải\s+phóng\s+mặt\s+bằng', 'thực hiện giải phóng mặt bằng'), (r'lo\s+(?=(?:tái\s+định\s+cư|thuốc|kinh\s+phí|nhân\s+lực|chỗ\s+ở|nguồn\s|đủ\s))', 'bảo đảm '), (r'xử\s+nghiêm', 'xử lý nghiêm'), (r'hàng(?=\s+(?:tuần|tháng|quý|năm|ngày))', 'hằng'), (r'gom(?=\s+(?:các|vướng|những|ý\s+kiến|đủ))', 'tổng hợp'), (r'vá\s+(?:các\s+)?(?:sơ|kẽ|lỗ)\s+h(?:ở|ổng)', 'khắc phục các sơ hở'), (r'rà(?=\s+(?:các|việc|quy|lại|từng|toàn|ngay|chính|điều|văn|tổ|luật|danh|bãi|thuế|đất)(?![\wÀ-ỹ]))', 'rà soát'), (r'bàn\s+việc(?=\s+(?:năm\s+)?20\d\d)', 'bàn nhiệm vụ năm'), (r'nhiệm\s+vụ\s+năm\s+năm', 'nhiệm vụ năm'), (r'ngày\s+mùng\s+(?=\d(?!\d))', 'ngày 0'), (r'hiểu\s+sai,\s+hiểu\s+khác\s+nhau', 'cách hiểu khác nhau')]
_VP = [(re.compile(('' if a.startswith(r'\s') else r'(?<![\wÀ-ỹ])') + a + ('' if re.search(r'\(\?=.*\)$', a) else r'(?![\wÀ-ỹ])')), b) for a, b in _VP]
def van_phong(bai, ty=''):
    """Khẩu ngữ còn sót trong thân bài → chữ hành chính (chỉ những chữ không gặp trong 107 văn bản thật); chữ trong ngoặc kép giữ nguyên."""
    v = NOI_NHAN.search(bai); i = v.start() if v else len(bai); da = []
    def f(doan):
        for rx, b in _VP:
            doan, n = rx.subn(b, doan)
            if b[:1].isalpha() and rx.pattern.startswith(r'(?<![\wÀ-ỹ])') and re.match(r'[a-zà-ỹđ]', rx.pattern[len(r'(?<![\wÀ-ỹ])'):]):      # đầu câu viết hoa: "Xử nghiêm" → "Xử lý nghiêm"
                k_ = len(r'(?<![\wÀ-ỹ])'); r2 = re.compile(rx.pattern[:k_] + rx.pattern[k_].upper() + rx.pattern[k_ + 1:]); doan, n2 = r2.subn(b[:1].upper() + b[1:], doan); n += n2
            if n: da.append(b)
        return doan
    return ''.join(x if x[:1] in '“"' else f(x) for x in re.split(r'(“[^”]{0,300}”|"[^"\n]{0,300}")', bai[:i]) if x) + bai[i:], da


def danh_so_muc(bai, y):
    """Giữa mục 1 và mục 2 có đoạn giao việc cho cơ quan khác mà quên đánh số: đánh số lại cho liền."""
    v = NOI_NHAN.search(bai); i = v.start() if v else len(bai); D = re.split(r'(\n[ \t]*\n+)', bai[:i]); S = [k for k in range(0, len(D), 2) if re.match(r'\s*\d+\.\s', D[k])]
    if len(S) < 2 or [int(re.match(r'\s*(\d+)', D[k])[1]) for k in S] != list(range(1, len(S) + 1)) or re.search(r'(?m)^\s*Điều\s+\d', bai[:i]): return bai, 0
    CQ = r'(?:Bộ|Ủy ban|Ngân hàng|Thanh tra|Chủ tịch|Văn phòng|Tổng Liên đoàn|Đài|Sở|Công an|Đề nghị|Tập đoàn|Bảo hiểm)\s+[^\n]{40,}'; dong = [_gon(re.sub(r'^\s*[-–+•*]\s*', '', d))[:18] for d in y.split('\n') if len(d) > 30]
    WY = [do_phu._tieng(d) for d in y.split('\n') if len(d) > 30]; khop = lambda t: any(w and len(w & do_phu._tieng(t)) >= 0.6 * len(w) for w in WY)
    them = [k for k in range(S[0] + 2, len(D), 2) if k not in S and (re.match(CQ, D[k].strip()) if k < S[-1] else khop(D[k])) and len(D[k].split()) >= 8 and any(D[k].strip().startswith(x) for x in dong if x) and not re.search(r'thông\s+báo\s+để|Trên\s+đây|Văn\s+bản\s+này\s+thay\s+thế', D[k])]
    if not them: return bai, 0
    n = 0
    for k in sorted(S + them): n += 1; D[k] = f'{n}. ' + re.sub(r'^\s*\d+\.\s*', '', D[k])
    return ''.join(D) + bai[i:], len(them)


def nn_bo_trung(bai):
    """Hai dòng "Các Bộ: …" trong Nơi nhận mà dòng này nằm trọn trong dòng kia: bỏ dòng nhỏ."""
    import chuan_yeu_cau as CY
    v = list(NOI_NHAN.finditer(bai))
    if not v: return bai
    i = v[-1].start(); L = list(re.finditer(r'(?m)^[ \t]*-[ \t]*(?:Các\s+)?[Bb]ộ\s*:?\s+([^\n]+?)[ \t]*[;,.]?[ \t]*\n', bai[i:]))
    tap = lambda x: {CY.BO.get(k.strip(), re.sub(r'^Bộ\s+', '', k.strip())) for k in re.split(r'[,;]\s*(?!Thể thao)|\s+và\s+(?=Bộ)', x) if k.strip()}
    bo = [m for m in L if any(o is not m and (tap(m[1]) < tap(o[1]) or tap(m[1]) == tap(o[1]) and o.start() < m.start()) for o in L)]; duoi = bai[i:]
    for m in reversed(bo): duoi = duoi[:m.start()] + duoi[m.end():]
    ty = re.compile(r'(?m)^[ \t]*-[ \t]*(?:UBND|Ủy\s+ban\s+nhân\s+dân)\s+(?:các\s+)?tỉnh,\s*(?:thành\s+phố|TP\.?)(?:\s+trực\s+thuộc\s+(?:Trung\s+ương|trung\s+ương|TW))?[ \t]*[;.,]?[ \t]*\n'); U = list(ty.finditer(duoi))      # hai dòng cùng là UBND các tỉnh, thành phố
    for m in reversed(U[1:]): duoi = duoi[:m.start()] + duoi[m.end():]
    if not re.search(r'(?m)^[ \t]*Kính\s+gửi|điện\s*:', bai[:i]) and not re.search(r'(?m)^[ \t]*Điều\s+\d', bai[:i]): duoi = re.sub(r'(?m)^[ \t]*-[ \t]*Như\s+trên[ \t]*[;.]?[ \t]*\n', '', duoi)      # thông báo không có Kính gửi thì không có "Như trên"
    duoi = re.sub(r'(?m)^[ \t]*-[ \t]*((?:TTXVN|Đài\s+(?:THVN|TNVN))(?:,\s*(?:TTXVN|Đài\s+(?:THVN|TNVN)))+)[ \t]*[;.]?[ \t]*$', lambda m: '\n'.join('- ' + {'TTXVN': 'Thông tấn xã Việt Nam', 'Đài THVN': 'Đài Truyền hình Việt Nam', 'Đài TNVN': 'Đài Tiếng nói Việt Nam'}[_gon(x)] + ';' for x in m[1].split(',')), duoi) if re.search(r'Thông tấn xã|Đài Truyền hình|Đài Tiếng nói', duoi) else duoi
    da = set(); ra = []
    for d in duoi.split('\n'):                                                       # "Ủy ban nhân dân tỉnh" rồi lại "UBND tỉnh (báo cáo)"
        k = re.sub(r'\s*\([^)]*\)', '', re.sub(r'^[ \t]*-[ \t]*|[ \t]*[;.,]?[ \t]*$', '', d)).replace('Ủy ban nhân dân', 'UBND').lower() if re.match(r'[ \t]*-[ \t]*\S', d) else ''
        if k and k in da: continue
        da.add(k); ra.append(d)
    return bai[:i] + '\n'.join(ra)


def dan_y_kien(bai, loai, dan, y):
    """Công văn "truyền đạt ý kiến PTTg X" mà thân bài không nhắc ai cho ý kiến: thêm câu dẫn sau đoạn nêu sự việc."""
    m = re.search(r'ý\s+kiến\s+(?:chỉ\s+đạo\s+)?(?:của\s+)?' + _AI, dan); kg = re.search(r'(?m)^[ \t]*Kính\s+gửi', bai); v = NOI_NHAN.search(bai)
    if loai != 'Công văn' or not m or not kg or not v: return bai, ''
    a = bai.find('\n\n', kg.end()); than = bai[a:v.start()]
    if a < 0 or re.search(r'(?:có|cho)\s+ý\s+kiến|Thủ\s+tướng[^.;\n]{0,60}(?:giao|yêu\s+cầu|đồng\s+ý|chỉ\s+đạo)[^.;\n]{0,200}như\s+sau|(?:ý\s+kiến|chỉ\s+đạo)[^.\n]{0,60}như\s+sau', than) or (m[2] and m[2].strip() in than): return bai, ''
    P = [p for p in re.split(r'\n[ \t]*\n+', than) if p.strip()]; ai0 = m[1] if m[1].endswith('Chính phủ') else m[1] + ' Chính phủ'
    for k, p in enumerate(P):                                                        # "Về việc …, Thủ tướng Chính phủ giao Bộ X …" mà đề nói rõ người khác cho ý kiến: thay lời dẫn
        g = re.match(r'\s*(?:Về\s+[^.;\n]{5,200}?,\s*)?(?:Phó\s+)?Thủ\s+tướng(?:\s+Thường\s+trực)?(?:\s+Chính\s+phủ)?\s+(?:giao|yêu\s+cầu)\s+(?=(?:Bộ|Ủy ban|Văn phòng|Ngân hàng|các)\s)', p)
        if g:
            cau = f"Về việc này, {ai0}{' ' + m[2].strip() if m[2] else ''} có ý kiến như sau:"; sau = p[g.end():]; P[k] = cau + '\n\n' + sau[:1].upper() + sau[1:]
            return bai[:a] + '\n\n' + '\n\n'.join(x.strip('\n') for x in P) + '\n\n' + bai[v.start():].lstrip('\n'), cau
    if len(P) < 3 or not re.match(r'\s*(?:Xét|Bộ|Ủy ban|Công ty|Tập đoàn|Về|Tại|Ngày|Sở|Ngân hàng|Văn phòng)\s', P[0]): return bai, ''
    ai = m[1] if m[1].endswith('Chính phủ') else m[1] + ' Chính phủ'; cau = f"Về việc này, {ai}{' ' + m[2].strip() if m[2] else ''} có ý kiến như sau:"
    return bai[:a] + '\n\n' + P[0].strip() + '\n\n' + cau + '\n\n' + '\n\n'.join(p.strip('\n') for p in P[1:]) + '\n\n' + bai[v.start():].lstrip('\n'), cau


def dem_cho_trong(co, bai):
    """Đếm lại chỗ trống trên bài cuối: tên người ký, bộ đã điền ở bước sau thì không còn báo trống nữa."""
    import loi
    ct = [m[0] for m in loi.RE_CHO_TRONG.finditer(bai)]; ra = [c for c in co if c.get('nhom') != 'cho_trong']; k = next((i for i, c in enumerate(co) if c.get('nhom') == 'cho_trong'), 0)
    if ct: ra.insert(min(k, len(ra)), {'nhom': 'cho_trong', 'ma': 'cho_trong', 'doi_tuong': ', '.join(dict.fromkeys(ct))[:80], 'giai_thich': f'bản còn {len(ct)} chỗ trống chưa điền hoặc dấu chấm thừa'})
    return ra


def dau_ket(bai):
    """Hết nội dung phải có dấu "./.". Chỉ thêm khi đoạn cuối là câu văn đã hết."""
    if re.search(r'(?m)^[ \t]*THÔNG\s+BÁO[ \t]*$', bai): bai = re.sub(r'(?<![\wÀ-ỹ])Văn bản này(?=\s+(?:thay\s+thế|có\s+hiệu\s+lực))', 'Thông báo này', bai)
    v = list(NOI_NHAN.finditer(bai))
    if not v: return bai
    i = v[-1].start(); th_ = bai[:i].rstrip()
    return th_[:-1].rstrip() + './.' + '\n\n' + bai[i:].lstrip('\n') if re.search(r'[\wÀ-ỹ)\]”"]\.$', th_) else bai


def sua_chu_cuc(bai):
    """"CỤ TRƯỞNG", "CỤ THUẾ": mô hình rơi mất chữ C ở dòng chữ hoa; tên loại đã là "THÔNG BÁO" thì dòng dưới không bắt đầu bằng "Thông báo" nữa."""
    bai = re.sub(r'(?<![A-ZĐÀ-Ỹ])CỤ(?=\s+(?:TRƯỞNG|THUẾ|HẢI|QUẢN|ĐĂNG|CẢNH)(?![A-ZĐÀ-Ỹ]))', 'CỤC', bai)
    return re.sub(r'(?m)^([ \t]*THÔNG\s+BÁO[ \t]*\n+[ \t]*)Thông\s+báo\s+([a-zà-ỹđ])', lambda m: m[1] + m[2].upper(), bai, count=1)


def theo_dan_quyet_dinh(bai, loai, dan):
    """Câu dặn của quyết định cũng chứa thông tin phải vào bài: số tờ trình, "TM. UBND", phòng soạn (nơi lưu), "báo cáo UBND tỉnh", "(lần 01)". → (bài, [ghi chú])"""
    if not loai.startswith('Quyết định') or not dan: return bai, []
    import chuan_yeu_cau as CY
    ra = []; d2 = CY.mo_viet_tat(dan); q = re.search(r'(?m)^[ \t]*QUYẾT\s+ĐỊNH\s*:', bai)
    g = re.search(r'Tờ\s+trình\s+(?:số\s+)?(\d+[a-z]?/TTr-[\w&Đ.-]*\w)(?:\s*\(|\s+ngày\s+)(\d{1,2}/\d{1,2}/\d{4})\)?(?:\s+của\s+((?:Sở|Ban|Chi\s+cục|Công\s+an|Thanh\s+tra)\s[^.;,\n]{3,60}))?', d2)
    if g and q and g[1] not in bai:
        k = re.search(r'(?m)^[ \t]*Theo\s+đề\s+nghị\s+(?:của|tại)\s[^\n;.]*', bai[:q.start()]); so = f'Tờ trình số {g[1]} ngày {g[2]}'
        if k and not re.search(r'Tờ\s+trình', k[0]) and (not g[3] or _gon(g[3]).lower()[:14] in _gon(k[0]).lower()): bai = bai[:k.end()].rstrip() + ' tại ' + so + bai[k.end():]; ra.append('Căn cứ: ' + so)
        elif not k and g[3]: bai = re.sub(r'\.\s*$', ';', bai[:q.start()].rstrip()) + f"\n\nTheo đề nghị của {'Giám đốc ' if g[3].startswith('Sở') else ''}{_gon(g[3])} tại {so}.\n\n" + bai[q.start():]; ra.append('Căn cứ: ' + so)
    l = re.search(r'điều\s+chỉnh\s*\((lần\s+(?:thứ\s+)?\w+)\)', d2)
    if l and l[1] not in bai: bai, n = re.subn(r'(?m)^([ \t]*Điều\s+1\.\s+(?:Chấp\s+thuận\s+|Phê\s+duyệt\s+)?[Đđ]iều\s+chỉnh)\s', lambda m: f'{m[1]} ({l[1]}) ', bai, count=1); ra += ['Điều 1: ' + l[1]] if n else []
    v = NOI_NHAN.search(bai)
    if not v: return bai, ra
    p = re.match(r'\s*(?:Phòng|Cục|Vụ)\s+([A-ZĐ][A-ZĐ&]{1,7})\s+(?:dự\s+thảo|soạn|thảo|làm|lập|chuẩn\s+bị|viết|tham\s+mưu)', dan); m = re.search(r'(?m)^([ \t]*-[ \t]*Lưu\s*:\s*VT)\b[^\n]*$', bai[v.start():])
    if p and m and p[1] not in m[0]: i = v.start(); bai = bai[:i + m.start()] + f'{m[1]}, {p[1]}.' + bai[i + m.end():]; ra.append('Nơi nhận: lưu ' + p[1])
    pc = re.match(r'\s*Chi\s+cục\s+([A-ZĐ][^,.;\n]{3,40}?)\s+(?:dự\s+thảo|soạn|thảo|làm|lập|chuẩn\s+bị|viết|tham\s+mưu)', dan); m = re.search(r'(?m)^([ \t]*-[ \t]*Lưu\s*:\s*VT)\b[^\n]*$', bai[v.start():])
    if pc and m: tat = ''.join(w[0].upper() for w in re.findall(r'[^\W\d_]+', pc[1])); i = v.start(); bai = bai if tat in m[0] else bai[:i + m.start()] + f'{m[1]}, CC{tat}.' + bai[i + m.end():]
    b = re.search(r'báo\s+cáo\s+(?:lên\s+)?(?:UBND|Ủy\s+ban\s+nhân\s+dân)\s+tỉnh', d2); k = re.search(r'\n[ \t]*\n', bai[v.start():]); j = v.start() + k.start() if k else len(bai)
    if b and not re.search(r'(?m)^[ \t]*-[ \t]*(?:UBND|Ủy\s+ban\s+nhân\s+dân)\s+tỉnh', bai[v.start():j]):
        n = re.search(r'(?m)^[ \t]*-[ \t]*Như[^\n]*\n', bai[v.start():j]); i = v.start() + n.end() if n else v.end(); bai = bai[:i] + '- UBND tỉnh (để b/c);\n' + bai[i:]; ra.append('Nơi nhận: UBND tỉnh (để báo cáo)')
    if re.search(r'(?<![\w.])TM\.?\s+(?:UBND|Ủy\s+ban\s+nhân\s+dân)', dan) and not re.search(r'(?m)^[ \t]*TM\.\s*(?:ỦY|UỶ)\s+BAN', bai):
        bai, n = re.subn(r'(?m)^([ \t]*)((?:KT\.\s+)?CHỦ\s+TỊCH)[ \t]*$', r'\1TM. ỦY BAN NHÂN DÂN\n\1\2', bai, count=1); ra += ['Khối ký: TM. Ủy ban nhân dân'] if n else []
    return bai, ra


def nn_pcn(bai):
    """Nơi nhận còn "PCN [Họ và tên]" mà yêu cầu không nói Phó Chủ nhiệm nào: ghi "các PCN" như thông lệ, không bắt người soạn điền một chỗ trống không cần."""
    v = NOI_NHAN.search(bai)
    if not v: return bai
    k = re.search(r'\n[ \t]*\n', bai[v.start():]); j = v.start() + k.start() if k else len(bai)
    return bai[:v.start()] + re.sub(r'(?<![\wÀ-ỹ])(?:các\s+)?PCN\s+\[Họ\s+(?:và\s+)?tên\]', 'các PCN', bai[v.start():j]) + bai[j:]


def nn_rac(nn):
    """Mô hình thỉnh thoảng gõ ký tự vô nghĩa trong Nơi nhận ("5 Nà Ũ n", "ˆ l2 TKBT"): bỏ đoạn ấy."""
    nn = re.sub(r'(?m)^([ \t]*-[ \t]*)(?:các\s+|Các\s+)?(?:PGĐ|Phó\s+Giám\s+đốc)(\s+Sở)?\s*\((?:Đ/c|đ/c|đồng\s+chí)?\s*\[Họ và tên\]\)', r'\1Các Phó Giám đốc\2', nn)
    ra = []; nn = re.sub(r'(?m)^([ \t]*-[ \t]*)(?:Các\s+)?[Cc]ơ\s+quan\s+ngang\s+[Bb]ộ\s*:\s*(?=(?:UBND|Ủy\s+ban))', r'\1Các cơ quan ngang bộ;\n\1', nn)      # "Cơ quan ngang bộ: UBND các tỉnh"
    for d in nn.split('\n'):
        if re.match(r'[ \t]*-', d) and (re.search(r'[ˆ^~`´¨¸˜]|�', d) or re.search(r'(?<![\wÀ-ỹ.])[ĐÀÁẢÃẠĂẰẮẲẴẶÂẦẤẨẪẬÈÉẺẼẸÊỀẾỂỄỆÌÍỈĨỊÒÓỎÕỌÔỒỐỔỖỘƠỜỚỞỠỢÙÚỦŨỤƯỪỨỬỮỰỲÝỶỸỴ](?=\s+[a-zà-ỹ](?![\wÀ-ỹ]))|(?<![\wÀ-ỹ.])[a-zđàáảãạăằắẳẵặâầấẩẫậèéẻẽẹêềếểễệìíỉĩịòóỏõọôồốổỗộơờớởỡợùúủũụưừứửữựỳýỷỹỵ][ĐÀÁẢÃẠĂẰẮẲẴẶÂẦẤẨẪẬÈÉẺẼẸÊỀẾỂỄỆÌÍỈĨỊÒÓỎÕỌÔỒỐỔỖỘƠỜỚỞỠỢÙÚỦŨỤƯỪỨỬỮỰỲÝỶỸỴ](?![\wÀ-ỹ])', d)):
            d = re.sub(r'\s*[ˆ^~`´¨¸˜�]+\s*(?:[a-z]{0,2}\d{0,2}(?=\s))?', ' ', d); X = [x for x in re.split(r'(?<=[;,:])\s*', d) if not re.search(r'(?<![\wÀ-ỹ.])[ĐÀÁẢÃẠĂẰẮẲẴẶÂẦẤẨẪẬÈÉẺẼẸÊỀẾỂỄỆÌÍỈĨỊÒÓỎÕỌÔỒỐỔỖỘƠỜỚỞỠỢÙÚỦŨỤƯỪỨỬỮỰỲÝỶỸỴ]\s+[a-zà-ỹ](?![\wÀ-ỹ])|(?<![\wÀ-ỹ.])[a-zđàáảãạăằắẳẵặâầấẩẫậèéẻẽẹêềếểễệìíỉĩịòóỏõọôồốổỗộơờớởỡợùúủũụưừứửữựỳýỷỹỵ][ĐÀÁẢÃẠĂẰẮẲẴẶÂẦẤẨẪẬÈÉẺẼẸÊỀẾỂỄỆÌÍỈĨỊÒÓỎÕỌÔỒỐỔỖỘƠỜỚỞỠỢÙÚỦŨỤƯỪỨỬỮỰỲÝỶỸỴ](?![\wÀ-ỹ])', x)]; d = ' '.join(X); d = re.sub(r';\s*(?=[A-Z&]{2,6}(?:[,;]|$))', ', ', d)
        g = re.match(r'([ \t]*-[ \t]*(?:Các\s+)?Bộ\s*:\s*)([^\n]*?)([;.]?\s*)$', d)
        if g:
            import chuan_yeu_cau as CY
            X = [x for x in re.split(r'\s*,\s*', g[2]) if x and not re.match(r'(?:TP\.?|Tp\.?|Thành\s+phố|[Tt]ỉnh|UBND)\s+\S', x)]; d = '- Bộ ' + CY.BO.get(X[0], X[0]) + g[3] if len(X) == 1 else g[1] + ', '.join(X) + g[3]      # "Các Bộ: TC, CT, TP Hồ Chí Minh"
        d2 = re.sub(r'(?<=;)[ \t]*[a-zđ][ \t]*;', '', d); g = re.match(r'([ \t]*-[ \t]*VPCP:.*?các\s+Vụ\s*:\s*)([^\n]*?)([;.]?[ \t]*)$', d2)
        if g:                                                                        # "các Vụ: TH, TKBTj TH": chỉ giữ mã viết đúng dạng, mỗi mã một lần
            X = list(dict.fromkeys(x for x in re.split(r'\s*[,;]\s*', g[2]) if re.fullmatch(r'[A-ZĐ][A-ZĐ&.]{0,6}(?:\s*\(\d+\))?', x))); d2 = g[1] + ', '.join(X) + g[3] if X else re.sub(r',?\s*các\s+Vụ\s*:\s*$', '', g[1]) + g[3]
        if d.strip() and not d2.strip(' -;'): continue
        ra.append(d2)
    return '\n'.join(ra)


def luu_theo_noi_soan(bai, y_goc):
    """"Cục KSTT dự thảo thông báo": dòng Lưu ghi mã của nơi soạn, không ghi mã vụ mà khung tự nhớ."""
    g = re.match(r'\W*(?:Cục|Vụ|Phòng)\s+([A-ZĐ][A-ZĐ&]{0,7})\s+(?:dự\s+thảo|soạn|thảo|làm|lập|chuẩn\s+bị|viết)\s', _gon(y_goc or '')); v = list(NOI_NHAN.finditer(bai))
    if not g or not v: return bai
    i = v[-1].start(); bai = bai[:i] + re.sub(r'(?m)^([ \t]*-[ \t]*Lưu\s*:\s*VT)[ \t]*[.;]?[ \t]*$', f'\\1, {g[1]}.', bai[i:], count=1)
    return bai[:i] + re.sub(r'(?m)^([ \t]*-[ \t]*Lưu\s*:\s*VT)[ \t]*[,;][ \t]*([A-ZĐ][A-ZĐ&]{1,7})(?=[ \t]*(?:\(|[.;]|$))', lambda m: m[0] if m[2] == g[1] else f'{m[1]}, {g[1]}', bai[i:], count=1)


def nn_gon(bai, ngay=''):
    """Nơi nhận: "Các Bộ X, Bộ Y, UBND tỉnh Z" viết đúng kiểu liệt kê; hai chỗ ghi các Vụ gộp vào dòng VPCP; tên người ký điền vào "PCN [Họ và tên]"; bộ đã ở Kính gửi thì "Như trên" là đủ."""
    import chuan_yeu_cau as CY
    v = list(NOI_NHAN.finditer(bai))
    if not v: return bai
    i = v[-1].start(); nn = nn_rac(bai[i:]).replace('QHỌT', 'QHQT').replace('DP&TG', 'DT&TG'); kg = re.search(r'(?m)^[ \t]*(?:Kính\s+gửi|[^\n]{0,60}\sđiện\s*:)[^\n]*(?:\n[ \t]*-[^\n]*)*', bai[:i]); kg = _gon(kg[0]) if kg else ''
    nn = re.sub(r'(?<![\wÀ-ỹ])Giao thông Vận tải', 'Giao thông vận tải', nn)
    nn = re.sub(r'(?i:(các)\s+Phó\s+)(?:Thủ\s+)?TTg(?:\s+Chính\s+phủ|CP)?(?![\wÀ-ỹ])', lambda m: m[1] + ' Phó Thủ tướng Chính phủ', nn)
    def bo(m):
        X = [x.strip() for x in re.split(r',\s+(?=(?:Bộ|Ủy\s+ban|UBND|Ngân\s+hàng|Văn\s+phòng|Thanh\s+tra|Kiểm\s+toán|Tập\s+đoàn|Tổng\s+công\s+ty)\s)', m[2])]; B = [x for x in X if x.startswith('Bộ ')]; K = [x for x in X if not x.startswith('Bộ ')][0:]; dau = X[0] if not X[0].startswith('Bộ ') else ''
        if dau: B = ['Bộ ' + dau] + B; K = K[1:]
        if len(B) < 2: return m[0]
        return m[1] + 'Các Bộ: ' + ', '.join(x[3:] for x in B) + m[3] + ''.join(m[1] + x + ';\n' for x in K)
    nn = re.sub(r'(?m)^([ \t]*-[ \t]*)Các\s+Bộ\s+(?!trưởng)([^:\n;]+?)([;.]?[ \t]*\n)', bo, nn)
    vu, vp = re.search(r'(?m)^[ \t]*-[ \t]*Các\s+Vụ:?\s+([^\n;]+);?[ \t]*\n', nn), re.search(r'(?m)^[ \t]*-[ \t]*VPCP:[^\n]*', nn)
    if vu and vp:
        V = [x.strip() for x in vu[1].split(',') if not re.match(r'\s*Cổng', x)]; cu = re.search(r',\s*các\s+Vụ:\s*([^;\n]*)', vp[0]); moi = re.sub(r',\s*các\s+Vụ:\s*[^;\n]*', '', vp[0]).rstrip(' ;.') + ', các Vụ: ' + ', '.join(V) + ';'
        nn = nn.replace(vp[0], moi).replace(vu[0], '')
    ky = re.search(r'PHÓ\s+CHỦ\s+NHIỆM\s+([A-ZĐÀ-Ỹ][a-zà-ỹ]+(?:\s+[A-ZĐÀ-Ỹ][a-zà-ỹ]+){1,4})\s*$', nn.rstrip())
    nn = re.sub(r'(?m)^([ \t]*-[ \t]*)((?:UB\s?QLV|TCT\s|UBDT(?![\wÀ-ỹ])|TCTy?\s)[^\n;]*)', lambda m: m[1] + CY.mo_viet_tat(m[2]), nn)      # "UBQLV nhà nước tại doanh nghiệp", "TCT Đường sắt VN"
    if re.search(r'(?m)^[ \t]*-[ \t]*(?:UBND|Ủy\s+ban\s+nhân\s+dân)\s+(?:các\s+)?(?:tỉnh|thành\s+phố)[^\n;]*:\s*[' + 'A-ZĐÀ-Ỹ' + r'][^\n;]*(?:,|\svà\s)', nn): nn = re.sub(r'(?m)^[ \t]*-[ \t]*(?:UBND|Ủy\s+ban\s+nhân\s+dân)\s+(?:\d{1,2}|hai|ba|bốn|năm)\s+(?:tỉnh|thành\s+phố|địa\s+phương)(?:\s+(?:trên|này|nói\s+trên))?[ \t]*[;.]?[ \t]*\n', '', nn)      # "UBND 3 tỉnh" bên cạnh dòng kể đủ tên ba tỉnh
    nn = re.sub(r'UBQLVNN\s+tại\s+các\s+tỉnh', 'UBND các tỉnh', nn); nn = re.sub(r'(?m)^[ \t]*-[ \t]*Các\s+Phó\s+Thủ\s+TTg(?:CP)?[^\n]*\n', '' if re.search(r'Phó\s+Thủ\s+tướng|PTTg', nn) else '- Các Phó Thủ tướng Chính phủ;\n', nn)
    if ky: nn = nn.replace('PCN [Họ và tên]', 'PCN ' + _gon(ky[1]))
    v1_, vp = re.search(r'(?m)^[ \t]*-[ \t]*Vụ[ \t]+([A-ZĐ]{2,6})[ \t]*[;.]?[ \t]*\n', nn), re.search(r'(?m)^[ \t]*-[ \t]*VPCP:[^\n]*?(các\s+Vụ:\s*)([^;\n]*)', nn)
    if v1_ and vp: nn = nn.replace(vp[0], vp[0] if re.search(r'(?<![\wÀ-ỹ])' + v1_[1] + r'(?![\wÀ-ỹ])', vp[2]) else vp[0].rstrip(' .,') + ', ' + v1_[1]).replace(v1_[0], '', 1)      # "đồng gửi Vụ TCCV": vụ của Văn phòng Chính phủ
    if re.search(r'(?m)^[ \t]*-[ \t]*(?:UBND|Ủy\s+ban\s+nhân\s+dân)\s+(?:các\s+)?tỉnh,\s+(?:thành\s+phố|TP)(?:\s+trực\s+thuộc\s+(?:TW|[Tt]rung\s+ương))?[ \t]*[;.]?[ \t]*$', nn): nn = re.sub(r'(?m)^[ \t]*-[ \t]*(?:UBND|Ủy\s+ban\s+nhân\s+dân)\s+(?:tỉnh|[Tt]hành\s+phố|TP\.?)\s*[A-ZĐÀ-Ỹ][^\n;,:()]*[;.]?[ \t]*\n', '', nn)      # đã gửi mọi tỉnh, thành phố thì không kể riêng một nơi
    if kg and re.search(r'(?m)^[ \t]*-[ \t]*Như\s+trên', nn):
        def trong_kg(m):
            B = [CY.BO.get(x.strip(), x.strip()) for x in re.split(r',\s+(?!Thể\s+thao)', m[1])]; con_ = [x for x in B if not re.search(r'(?<![\wÀ-ỹ])' + re.escape(x) + r'(?![\wÀ-ỹ])', kg)]; X_ = [x.strip() for x in re.split(r',\s+(?!Thể\s+thao)', m[1])]; return '' if B and not con_ else m[0] if len(con_) == len(B) else '- ' + ('Các Bộ: ' if len(con_) > 1 else 'Bộ ') + ', '.join(x if len(con_) > 1 else CY.BO.get(x, x) for x in X_ if CY.BO.get(x, x) in con_) + ';\n'      # bộ đã ở phần gửi thì "Như trên" là đủ
        nn = re.sub(r'(?m)^[ \t]*-[ \t]*(?:Các\s+)?Bộ:\s+([^\n;]+);?[ \t]*\n', trong_kg, nn)
        nn = re.sub(r'(?m)^[ \t]*-[ \t]*Bộ[ \t]+(' + CY._TB + r')[ \t]*[;.]?[ \t]*\n', lambda m: '' if re.search(r'(?<![\wÀ-ỹ])' + re.escape(m[1]) + r'(?![\wÀ-ỹ])', kg) else m[0], nn)
        nn = re.sub(r'(?m)^[ \t]*-[ \t]*(?:UBND|Ủy\s+ban\s+nhân\s+dân)[ \t]+((?:tỉnh|thành\s+phố|TP\.?)[ \t]+[^\n;:(),]+?)[ \t]*[;.]?[ \t]*\n', lambda m: '' if re.search(r'(?<!Chủ tịch )Ủy ban nhân dân\s+' + re.escape(re.sub(r'^TP\.?', 'thành phố', m[1])) + r'(?![\wÀ-ỹ])', kg) else m[0], nn)
        nn = re.sub(r'(?m)^[ \t]*-[ \t]*(Ủy\s+ban\s+(?!nhân\s+dân)[^\n;:(),]+?)[ \t]*[;.]?[ \t]*\n', lambda m: '' if _gon(m[1]).lower() in kg.lower() else m[0], nn)
        if 'Ngân hàng Nhà nước' in kg: nn = re.sub(r'(?m)^[ \t]*-[ \t]*Ngân\s+hàng\s+Nhà\s+nước(?:\s+Việt\s+Nam)?[ \t]*[;.]?[ \t]*\n', '', nn)
        nn = re.sub(r'(?m)^[ \t]*-[ \t]*((?:Công\s+ty|Tổng\s+công\s+ty|Tập\s+đoàn)\s[^\n;:()]+?);?[ \t]*\n', lambda m: '' if _gon(re.sub(r'^(?:Tổng\s+công\s+ty|Công\s+ty|Tập\s+đoàn)\s+', '', m[1])).lower() in kg.lower() else m[0], nn)
    D_ = nn.split('\n'); don = [k for k, d in enumerate(D_) if re.fullmatch(r'[ \t]*-[ \t]*Bộ[ \t]+(?:' + CY._TB + r')[ \t]*[;.]?[ \t]*', d)]; nhom = [k for k, d in enumerate(D_) if re.match(r'[ \t]*-[ \t]*Các\s+Bộ:\s+\S', d)]
    if len(nhom) == 1 and don or not nhom and len(don) >= 3:                          # "- Bộ Tài chính; - Bộ Tư pháp; - Các Bộ: XD, NN&MT": một dòng, một kiểu tên
        ten = [re.sub(r'^[ \t]*-[ \t]*Bộ[ \t]+|[ \t]*[;.]?[ \t]*$', '', D_[k]) for k in don]; them_ = [CY.BO.get(x.strip(), x.strip()) for x in re.split(r',\s+(?!Thể\s+thao)', re.sub(r'^[^:]*:\s*|[ \t]*[;.]?[ \t]*$', '', D_[nhom[0]]))] if nhom else []
        if all(x in CY.BO.values() for x in them_): D_[min(don + nhom)] = '- Các Bộ: ' + ', '.join(dict.fromkeys(ten + them_)) + ';'; bo_d = set(don + nhom) - {min(don + nhom)}; nn = '\n'.join(d for k, d in enumerate(D_) if k not in bo_d)
    if re.search(r'(?m)^[ \t]*-[ \t]*(?:Các\s+)?[Bb]ộ,\s+(?:ngành|cơ\s+quan)(?![\wÀ-ỹ])|^[ \t]*-[ \t]*Các\s+bộ,\s+(?:ngành|cơ\s+quan)', nn) or 'Như trên' in nn and re.search(r'(?:^|[-:;,]\s)[Cc]ác\s+[Bb]ộ,\s+(?:ngành|cơ\s+quan)', kg):      # đã có "Các bộ, cơ quan …": dòng "Các Bộ: YT, CA" của khung thừa
        nn = re.sub(r'(?m)^[ \t]*-[ \t]*(?:Các\s+)?Bộ:\s+(?:[A-ZĐ&]{2,8}(?:,[ \t]+|(?=[ \t]*[;.]?[ \t]*$))){2,}[;.]?[ \t]*\n', '', nn)
    if re.search(r'(?m)^[ \t]*-[^\n]*,\s+(?:UBND|Ủy\s+ban\s+nhân\s+dân)\s+(?:các\s+)?tỉnh,\s+(?:thành\s+phố|TP)', nn): nn = re.sub(r'(?m)^[ \t]*-[ \t]*(?:UBND|Ủy\s+ban\s+nhân\s+dân)\s+(?:các\s+)?tỉnh,\s+(?:thành\s+phố|TP)(?:\s+trực\s+thuộc\s+(?:TW|Trung\s+ương))?[ \t]*[;.]?[ \t]*\n', '', nn)
    if str(ngay) >= '2025-03-01': nn = re.sub(r'(?m)^([ \t]*-[ \t]*Các\s+Bộ:[^\n]*?),\s*(?:GT|GTVT|KH&ĐT|KHĐT|TN&MT|TNMT|NN&PTNT|TTTT|TT&TT|LĐTBXH)(?=[,;.\s])', r'\1', nn) if re.match(r'\d{4}-', str(ngay)) else nn
    return bai[:i] + nn


def nn_thu_tu(bai):
    """Dòng "(để b/c)" đứng ngay sau "Như trên", "Như Điều …", trước mọi nơi nhận khác."""
    v = list(NOI_NHAN.finditer(bai))
    if not v: return bai
    m = re.compile(r'((?:[ \t]*-[^\n]*\n)+)').search(bai, v[-1].end())
    if not m or m.start() - v[-1].end() > 3: return bai
    L = m[1].splitlines(True); nhu = [x for x in L if re.match(r'\s*-\s*Như\b', x)]; bc = [x for x in L if '(để b/c)' in x and x not in nhu]
    lq = [x for x in L if re.match(r'\s*-\s*(?:Các\s+)?(?:cơ\s+quan|đơn\s+vị)(?:,\s*(?:đơn\s+vị|tổ\s+chức|địa\s+phương))?\s+(?:có\s+)?liên\s+quan\s*[;.]?\s*$', x, re.I)]; con = [x for x in L if x not in nhu and x not in bc and x not in lq]; k_ = next((i for i, x in enumerate(con) if re.match(r'\s*-\s*(?:VPCP|VP\b|Văn\s+phòng|Lưu)', x)), len(con)); moi = nhu + bc + con[:k_] + [re.sub(r'^(\s*-\s*)(?=(?:cơ\s+quan|đơn\s+vị))(\S)', lambda q: q[1] + 'Các ' + q[2].lower(), x, flags=re.I) for x in lq] + con[k_:]; return bai[:m.start()] + ''.join(moi) + bai[m.end():] if moi != L else bai


_KHONG_BU = re.compile(r'^(?:kính\s+gửi|căn\s+cứ|theo\s+đề\s+nghị|phụ\s+lục|mục\s+\d|hiệu\s+lực|thi\s+hành|họp\b|nơi\s+nhận|đồng\s+gửi|gửi\b|(?:quy\s+chế|quy\s+định|điều\s+lệ)[^:\n]{4,90}?:?\s*(?:ban\s+hành\s+)?kèm\s|[^\n]*(?:cùng\s+đi|đi\s+cùng|dự(?:\s+họp)?|tham\s+dự|thành\s+phần)\s*:|xét\s+đề\s+nghị\s)', re.I)
def bu_y_thieu(bai, loai, cq, trich_yeu, y):
    """Công văn, thông báo, công điện bỏ sót nguyên một dòng việc được giao: đưa thẳng câu ấy vào đúng thứ tự. Sót từ 60% số dòng (mô hình lạc đề) thì dựng lại cả thân bài từ yêu cầu. Trả (bài, [dòng đã đưa thêm], đã dựng lại)."""
    v = NOI_NHAN.search(bai)
    if not v or loai.startswith('Quyết định'): return bai, [], False
    L = [d for d in (_gon(re.sub(r'^\s*[-–+•*]\s*', '', x)) for x in y.split('\n') if re.match(r'\s*[-–+•*]\s', x)) if len(d.split()) >= 5 and not _KHONG_BU.match(d)]
    if not L: return bai, [], False
    nn = bai[v.start():]
    m = re.search(r'\s+'.join(re.escape(w) for w in _gon(trich_yeu).split()[-4:]), bai[:v.start()]); kg = re.search(r'(?m)^[ \t]*Kính\s+gửi[^\n]*(?:\n[ \t]*[-+•][^\n]*)*', bai[:v.start()])
    a = kg.end() if kg else (bai.find('\n\n', m.end()) if m else -1)
    if a < 0: return bai, [], False
    P = [p.strip() for p in re.split(r'\n[ \t]*\n+', bai[a:v.start()]) if p.strip()]; W = lambda t: do_phu._tieng(t); WP = [W(p) for p in P]; tat = set().union(*WP) if WP else set()
    def vi_tri(d):
        w = W(d); q = [len(w & p) / max(1, len(w)) for p in WP]; k = max(range(len(q)), key=q.__getitem__) if q else -1; return (k, q[k] if q else 0.0, len(w & tat) / max(1, len(w)))
    VT = [vi_tri(d) for d in L]; sot = [n for n, (k, q, c) in enumerate(VT) if q < 0.4 and c < 0.62]
    if not sot: return bai, [], False
    cau = lambda d: (d[:1].upper() + d[1:]).rstrip(' .;') + '.'
    ket = P[-1] if P and re.search(r'\./\.\s*$|thông\s+báo\s+(?:để|kết\s+quả)|Trên\s+đây', P[-1]) and len(P[-1]) < 420 else ''
    if len(L) >= 3 and len(sot) >= 0.6 * len(L):
        t = re.sub(r'^(?:V/v|Về\s+việc|Thông\s+báo)\s+', '', _gon(trich_yeu)).strip(' .'); kl = re.match(r'(?:ý\s+kiến\s+)?kết\s+luận\s+của\s+(.+?),?\s+(?:tại|về)\s', t, re.I)
        viec = [d for d in L if not (loai == 'Công điện' and not re.match(r'(?:Bộ|Ủy ban|Chủ tịch|Ngân hàng|Đề nghị|Văn phòng|Các|Giao|Yêu cầu|Thanh tra|Tập đoàn|Công an|Đài)\s', d))]
        if loai == 'Thông báo': mo = [f'{kl[1]} kết luận như sau:' if kl else f'{cq} thông báo {t} như sau:']; so = [f'{n}. {cau(d)}' for n, d in enumerate(L, 1)]
        elif loai == 'Công điện': mo = [cau(d) for d in L if d not in viec] + [f'Để thực hiện việc {t[:1].lower()}{t[1:]}, Thủ tướng Chính phủ yêu cầu:' if 'Thủ tướng' in cq else f'{cq} yêu cầu:']; so = [f'{n}. {cau(d)}' for n, d in enumerate(viec, 1)]
        else: mo, so = [], [cau(d) for d in L]
        return bai[:a].rstrip() + '\n\n' + '\n\n'.join(mo + so + ([ket] if ket else [])) + '\n\n' + nn.lstrip('\n'), [L[n] for n in sot], True
    chen = {}                                                                        # chèn sau đoạn khớp với dòng liền trước có mặt trong bài
    for n in sot:
        tr = [VT[k][0] for k in range(n - 1, -1, -1) if k not in sot][:1]; sa = [VT[k][0] for k in range(n + 1, len(L)) if k not in sot][:1]
        k = tr[0] if tr else (sa[0] - 1 if sa else len(P) - 1); k = min(k, len(P) - (2 if ket else 1)); chen.setdefault(max(k, 0), []).append(cau(L[n]))
    ra = []
    for k, p in enumerate(P):
        ra.append(p)
        for c in chen.get(k, []): ra.append('§' + c)
    danh = sum(bool(re.match(r'\d+\.\s', p)) for p in P) >= 2; n = 0; kq = []
    for p in ra:
        if danh and (re.match(r'\d+\.\s', p) or p[0] == '§' and (n or kq and kq[-1].rstrip().endswith(':'))): n += 1; p = f'{n}. ' + re.sub(r'^(?:\d+\.\s+|§)', '', p)
        kq.append(p.lstrip('§'))
    return bai[:a].rstrip() + '\n\n' + '\n\n'.join(kq) + '\n\n' + nn.lstrip('\n'), [L[n] for n in sot], False


def bo_muc_lap(bai):
    """Mục đánh số chỉ nhắc lại gần trọn một câu đã viết ở trên (cùng chủ thể, cùng việc): bỏ mục sau, đánh số lại trong điều ấy."""
    v = NOI_NHAN.search(bai); i = v.start() if v else len(bai); W = lambda t: set(re.findall(r'[a-zà-ỹđ\d]+', t.lower())); dau2 = lambda t: ' '.join(t.lower().split()[:2]); da = []
    D = re.split(r'(\n[ \t]*\n+)', bai[:i]); truoc = []
    for k in range(0, len(D), 2):
        p = _gon(D[k]); m = re.match(r'(\d+)\.\s+(.*)$', p); C = [(dau2(c), W(c)) for c in re.split(r'(?<=[a-zà-ỹđ)])[.]\s+', m[2])] if m else []
        if m and len(m[2].split()) >= 14 and all(any(a_ == b_ and len(w & t) >= 0.95 * len(w) for b_, t in truoc) for a_, w in C): da.append(m[2]); D[k] = None      # cùng chủ thể mở câu mới là nhắc lại
        else: truoc += [(dau2(c), W(c)) for c in re.split(r'(?<=[a-zà-ỹđ)])[.]\s+', re.sub(r'^(?:Điều\s+\d+\.|\d+\.)\s+', '', p)) if len(c.split()) >= 14]
    if not da: return bai, []
    ra = ''; n = None
    for k in range(0, len(D), 2):
        if D[k] is None: continue
        m = re.match(r'(\s*)(\d+)(\.\s)', D[k]); p = D[k]
        if re.search(r'(?m)^\s*Điều\s+\d', p): n = 0
        elif m and n is not None: n += 1; p = f'{m[1]}{n}{m[3]}' + p[m.end():]
        ra += p + (D[k + 1] if k + 1 < len(D) else '')
    return ra + bai[i:], da


def than_nhac_phu_luc(bai, pl):
    """Thân bài chép luôn dòng "Phụ lục, đất ở: …" trong khi phụ lục đã dựng riêng: thay bằng câu dẫn sang phụ lục."""
    v = NOI_NHAN.search(bai); i = v.start() if v else len(bai); W = lambda t: set(re.findall(r'[\wÀ-ỹ,]+', t.lower())); wp = W(pl)
    def f(m): w = W(m[0]); return (m[1] or '') + 'Chi tiết tại Phụ lục kèm theo Quyết định này.' if len(w) >= 12 and len(w & wp) >= 0.8 * len(w) else m[0]
    return re.sub(r'(?m)^[ \t]*(\d+\.\s+)?Phụ\s+lục\b(?!\s+kèm)[^\n]{40,}$', f, bai[:i]) + bai[i:]


def dien_so_theo_dieu(bai, y):
    """"khoản 3 Điều 18 Nghị định số …/…/NĐ-CP" mà đề ghi đúng khoản, điều ấy của một văn bản có số: điền số."""
    V = {}; da = []
    for k, d, lo, so in re.findall(r'(?:khoản\s+(\d+)\s+)?Điều\s+(\d+[a-z]?)\s+(Nghị định|Luật|Thông tư|Quyết định|Nghị quyết)\s+số\s+(\d+[a-z]?/(?:\d{4}/)?[A-ZĐ][\w&Đ-]*)', y): V.setdefault((k, d, lo), set()).add(so)
    def f(m):
        S = V.get((m['k'] or '', m['d'], _gon(m['lo'])))
        if not S or len(S) != 1: return m[0]
        so = next(iter(S)); da.append((so, f"{_gon(m['dau'])} số {so}")); n = re.search(re.escape(so) + r'\s+ngày\s+(\d{1,2}/\d{1,2}/\d{4})', y); return f"{m['dau']} số {so}" + (f' ngày {n[1]}' if m['ng'] and n else '')
    return re.sub(r'(?P<dau>(?:khoản\s+(?P<k>\d+)\s+)?Điều\s+(?P<d>\d+[a-z]?)\s+(?P<lo>Nghị\s+định|Luật|Thông\s+tư|Quyết\s+định|Nghị\s+quyết))\s+số\s+…\s*/\s*(?:…\s*/\s*)?[A-ZĐ][\w&Đ-]*(?P<ng>' + _NGAY_TRONG[:-1] + ')?', f, bai), da


_LAN = [('thuế sử dụng đất', 'tiền sử dụng đất'), ('phí sử dụng đất', 'tiền sử dụng đất'), ('giá đất được miễn', 'tiền sử dụng đất được miễn')]
def khai_niem(bai, y):
    """Cặp khái niệm dễ lẫn mà đề đã nói rõ một bên: "thuế sử dụng đất" trong khi đề chỉ có "tiền sử dụng đất"."""
    yl = y.lower(); da = []
    for sai, dung in _LAN:
        if sai in yl or dung not in yl: continue
        def f(m): da.append(f'{sai} → {dung}'); return dung[0].upper() + dung[1:] if m[0][0].isupper() else dung
        bai = re.sub(re.escape(sai).replace(r'\ ', r'\s+'), f, bai, flags=re.I)
    return bai, list(dict.fromkeys(da))


def bo_ve_them(bai, de):
    """Vế "theo hướng …", "bao gồm …", "nhằm …", "góp phần …" nối vào cuối câu mà hầu hết chữ không có trong đề: bỏ vế, giữ câu."""
    v = NOI_NHAN.search(bai); i = v.start() if v else len(bai); doi = lambda t: list(zip(w := re.findall(r'[a-zà-ỹđ]+', t.lower()), w[1:])); co = set(doi(de)); da = []
    def f(m):
        C = doi(m[2])[1:]
        if len(C) < 8 or re.search(r'\d', m[2]) or sum(x not in co for x in C) < 0.6 * len(C) or re.match(r'\s*(?:Căn\s+cứ|Điều\s+\d)', m[1]): return m[0]
        da.append(_gon(m[2])); return m[1].rstrip(' ,') + m[3]
    return re.sub(r'(?m)^([^\n]{40,}?),?\s+((?:theo\s+hướng|trong\s+đó\s+bao\s+gồm|bao\s+gồm\s+cả|góp\s+phần|nhằm)\s+[^.;\n]+)([.;]|$)', f, bai[:i]) + bai[i:], da


def ten_van_ban_nay(bai, ty):
    """Câu đầu đã nói "Hệ thống này", "Đề án này" mà thân bài chưa nêu tên: ghi đủ tên như ở trích yếu."""
    kg = re.search(r'(?m)^[ \t]*Kính\s+gửi[^\n]*(?:\n[ \t]*[-+•][^\n]*)*', bai); v = NOI_NHAN.search(bai)
    if not kg or not v: return bai, ''
    k = re.compile(r'(Hệ\s+thống|Đề\s+án|Dự\s+án|Kế\s+hoạch|Chương\s+trình|Quy\s+chế|Chiến\s+lược|Danh\s+mục|Báo\s+cáo)\s+này').search(bai, kg.end(), v.start()); t = re.search(re.escape(_gon(k[1])) + r'\s+(?!này)[^.;\n]{12,200}', _gon(ty)) if k else None
    if not t or _gon(t[0])[:30].lower() in _gon(bai[kg.end():k.start()]).lower(): return bai, ''
    return bai[:k.start()] + t[0].strip() + bai[k.end():], t[0].strip()


def them_cau_ket(bai, loai, cq, ty):
    """Thông báo, công văn của Văn phòng Chính phủ thiếu câu "thông báo để … biết, thực hiện": thêm câu kết viết sẵn."""
    import phan_ket as PK
    v = NOI_NHAN.search(bai)
    if not v or loai not in ('Thông báo', 'Công văn') or 'Văn phòng Chính phủ' not in cq: return bai, ''
    than = bai[:v.start()].rstrip(); k = PK.khung_ket(loai, cq, ty, than)
    if not k or not re.search(r'như\s+sau\s*:|(?m:^\s*1\.\s)', than): return bai, ''
    cau = PK.cau_ket_san(k, cq, ty).replace('các cơ quan, đơn vị liên quan', 'các bộ, cơ quan liên quan'); return re.sub(r'\s*\./\.\s*$', '.', than) + '\n\n' + cau + '\n\n' + bai[v.start():].lstrip('\n'), cau


def dien_luat_sua(bai, y):
    """"Luật sửa đổi … số …/…/QH15 ngày …" mà đề còn đúng một luật cùng khóa Quốc hội chưa dùng: điền số, ngày."""
    d = re.search(r'(?m)^[ \t]*(?:QUYẾT\s+ĐỊNH\s*:|Điều\s+1\s*[.:])', bai); i = d.start() if d else 0; T = list(re.finditer(r'(Luật\s+[^;\n]*?)số\s+…\s*/\s*…\s*/\s*(QH\d+)' + _NGAY_TRONG, bai[:i]))
    L = {(m[1], m[2]) for m in re.finditer(r'Luật(?:\s+số)?\s+(\d+/\d{4}/QH\d+)(?:\s+ngày\s+([\d/]+))?', y) if m[1] not in bai}
    if len(T) != 1 or len(L) != 1: return bai, []
    (so, ng), m = next(iter(L)), T[0]
    if not so.endswith(m[2]): return bai, []
    moi = f"{m[1]}số {so}" + (f' ngày {ng}' if ng else ''); return bai[:m.start()] + moi + bai[m.end():], [(so, _gon(moi)[:120])]


def mo_ta_theo_de(bai, y):
    """Căn cứ có số đề giao mà lời tả lại dẫn một văn bản không số: dùng đúng lời tả của đề."""
    da = []
    def f(m):
        ta = re.search(re.escape(m[2]) + r'(?:\s+ngày\s+[\d/]+)?\s*,?\s*(về\s+[^;.()\n]{6,200}|quy\s+định\s+[^;.()\n]{6,200})', y)
        if not ta: return m[0]
        da.append(m[2]); return m[1] + ' ' + _gon(ta[1]).rstrip(' ,')
    return re.sub(r'((?:Căn\s+cứ\s+|;\s+)(?:Nghị định|Thông tư|Nghị quyết|Quyết định|Chỉ thị)\s+số\s+(\d+[a-z]?/(?:\d{4}/)?[A-ZĐ][\w&Đ-]*)(?:\s+ngày\s+\d{1,2}(?:/|\s+tháng\s+)\d{1,2}(?:/|\s+năm\s+)\d{4})?(?:\s+của\s+[^;\n]{4,80}?(?=\s+(?:về|quy\s+định|ban\s+hành|sửa\s+đổi|công\s+bố|phê\s+duyệt)\s))?)\s+(?:về|quy\s+định|ban\s+hành|sửa\s+đổi|công\s+bố|phê\s+duyệt)\s[^;\n]*?số\s+…[^;\n]*', f, bai), da


def don_quyet_dinh(bai, loai, y):
    """Những thứ máy tự đặt trong quyết định: chức vụ sau tên còn trống, câu "bãi bỏ các quyết định trước đây", "xã …, huyện …", chữ tắt tự chế; phần thi hành thiếu người đề giao."""
    if not loai.startswith('Quyết định'): return bai, []
    v = NOI_NHAN.search(bai); i = v.start() if v else len(bai); t = bai[:i]; da = []; yl = y.lower()
    def cv(m): da.append(f'chức vụ máy tự đặt: {_gon(m[2])}'); return m[1] + ', [chức vụ]' + m[3]
    t = re.sub(r'(\[Họ và tên\]),\s+((?:ThS|TS|PGS|Chuyên viên|Phó|Trưởng|Giám đốc|Chủ tịch|Chánh|Bí thư)[^.;\n]{0,80})([.;]|$)', cv, t, flags=re.M)
    if not re.search(r'bãi\s+bỏ|thay\s+thế|hết\s+hiệu\s+lực', yl):
        def bb(m): da.append('câu máy tự thêm: ' + _gon(m[0])); return ''
        t = re.sub(r'(?:(?<=\n)|(?<=\.\s))[ \t]*(?:Hiệu\s+lực\s*:\s*)?(?:Quyết\s+định\s+này\s+)?(?:bãi\s+bỏ|Bãi\s+bỏ|thay\s+thế|Thay\s+thế)\s+(?:các\s+)?(?:[Qq]uyết\s+định|quy\s+định)[^.\n]*?(?:\./)?\.[ \t]*(?:\n+)?', bb, t)
    t = re.sub(r',\s*(?:xã|phường)\s+…(?:,\s*(?:huyện|thành\s+phố|thị\s+xã)\s+…)?', '', t)
    for c in set(re.findall(r'\(([A-ZĐ]{4,}[a-z]?[A-ZĐ]*)\)', t)):
        if c.lower() not in yl and len(re.findall(r'(?<!\()' + re.escape(c) + r'(?!\))', t)) == 0: t = t.replace(f' ({c})', '')
    t = re.sub(r'(?m)^([ \t]*)SỞ\s+TRƯỞNG\s+(?:SỞ\s+)?([^\n]+?)(?:\s+TỈNH)?[ \t]*$', lambda m: m[1] + 'GIÁM ĐỐC SỞ ' + m[2], t)
    th = re.search(r'(?:^|[.\n-])\s*Thi\s+hành\s*:?\s*([^\n]+)|(?m:^\s*[-–+•*]\s*)([^\n]+?)\s+chịu\s+trách\s+nhiệm\s+thi\s+hành\.', y)
    k = re.search(r'(?m)^((?:Điều\s+\d+\.\s+)?)((?:Quyết\s+định\s+này\s+có\s+hiệu\s+lực[^.\n]*\.\s+)?)([^\n]*?)(\s+chịu\s+trách\s+nhiệm\s+thi\s+hành\s+Quyết\s+định\s+này\s*\./\.|\s+chịu\s+trách\s+nhiệm\s+thi\s+hành\s+Quyết\s+định\s+này\.)', t)
    if th and k:
        ds = re.sub(r'\.\s+.*$', '', _gon(th[1] or th[2])).rstrip(' .;'); ds = re.sub(r'\s+chịu\s+trách\s+nhiệm.*$', '', ds)
        if re.search(r'Sở\s+trưởng|Ủy\s+ban\s+trưởng', k[3]) or re.match(r'Chánh\s+Văn\s+phòng', ds) and not re.search(r'Chánh\s+Văn\s+phòng', k[3]):
            t = t[:k.start(3)] + ds[0].upper() + ds[1:] + ' và các tổ chức, cá nhân có liên quan' * (not re.search(r'liên\s+quan', ds)) + t[k.end(3):]; da.append('phần thi hành lấy đúng danh sách đề giao')
    if th and not k and not re.search(r'chịu\s+trách\s+nhiệm\s+thi\s+hành|có\s+trách\s+nhiệm\s+thi\s+hành|(?:thi\s+hành|thực\s+hiện)\s+Quyết\s+định\s+này', t, re.I):      # mất hẳn phần thi hành: thêm theo danh sách của đề
        ds = re.sub(r'\.\s+.*$', '', _gon(th[1] or th[2])).rstrip(' .;'); ds = re.sub(r'\s+chịu\s+trách\s+nhiệm.*$', '', ds)
        if len(ds.split()) >= 3: t = re.sub(r'\s*\./\.\s*$', '.', t.rstrip()) + '\n\n' + ds[0].upper() + ds[1:] + ' chịu trách nhiệm thi hành Quyết định này./.\n\n'; da.append('thêm phần thi hành theo danh sách đề giao')
    k = re.search(r'(?m)^[^\n]*chịu\s+trách\s+nhiệm\s+thi\s+hành\s+Quyết\s+định', t)
    if k:                                                                              # danh sách chức danh còn sót ngay trên câu thi hành
        D = re.split(r'(\n[ \t]*\n+)', t[:k.start()]); n = len(D)
        while len(D) >= 3 and not D[-1].strip(): D.pop()
        cu = len(D)
        while len(D) >= 3 and D[-1].strip().endswith((';', ',')) and all(re.match(r'(?:và\s+)?(?:Chánh|Phó|Giám\s+đốc|Trưởng|Thủ\s+trưởng|Chủ\s+tịch|Cục\s+trưởng|Chi\s+cục|Các\s)', c.strip(), re.I) for c in re.split(r'[;,]', D[-1]) if c.strip()): D.pop(); D.pop()
        if len(D) < cu: t = ''.join(D).rstrip() + '\n\n' + t[k.start():]; da.append('bỏ danh sách thi hành bị lặp')
    return t + bai[i:], da


_HO = r'(?:Nguyễn|Trần|Lê|Phạm|Hoàng|Huỳnh|Phan|Vũ|Võ|Đặng|Bùi|Đỗ|Hồ|Ngô|Dương|Lý|Trịnh|Vương|Mai|Đinh|Tạ|Trương|Đào|Đoàn|Lương|Cao|Hà|Tô)'
def tham_quyen_ban_hanh(bai, loai, co_quan):
    """Dòng thẩm quyền trước phần căn cứ của quyết định ("GIÁM ĐỐC SỞ …", "ỦY BAN NHÂN DÂN TỈNH …"): mô hình hay viết tắt hoặc viết sai, phần mềm đặt theo tên cơ quan."""
    if not loai.startswith('Quyết định'): return bai, []
    q = re.search(r'(?m)^[ \t]*QUYẾT[ \t]+ĐỊNH[ \t]*$', bai); c = re.search(r'(?m)^[ \t]*(?:Căn\s+cứ|Xét)\s', bai[q.end():]) if q else None; cq = _gon(co_quan)
    if not c: return bai, []
    if re.match(r'Sở\s', cq): tq = 'GIÁM ĐỐC ' + cq.upper()
    elif re.match(r'(?:UBND|Ủy\s+ban\s+nhân\s+dân)\s', cq): tq = re.sub(r'^UBND', 'ỦY BAN NHÂN DÂN', cq.upper())
    else: return bai, []
    a = q.end(); dau = bai[a:a + c.start()]; L = [m for m in re.finditer(r'(?m)^[ \t]*(\S[^\n]*)$', dau)]; cuoi = L[-1] if L and L[-1][1].isupper() else None; cu = _gon(cuoi[1]) if cuoi else ''
    if cu and (cu.startswith('GIÁM ĐỐC SỞ') or re.match(r'(?:CHỦ TỊCH )?ỦY BAN NHÂN DÂN \S', cu)): return bai, []
    if cu.startswith('CHỦ TỊCH UBND'): tq = 'CHỦ TỊCH ' + tq
    dau = dau[:cuoi.start()] if cuoi else dau
    return bai[:a] + dau.rstrip() + '\n\n' + tq + '\n\n' + bai[a + c.start():].lstrip('\n'), [f'dòng thẩm quyền ban hành đặt lại thành "{tq}"' + (f' (máy viết "{cu}")' if cu else '')]


def dat_chuc_ky(bai, co_quan, ky=None):
    """Khối ký chỉ có tên hoặc "[Họ và tên]" mà không có dòng chức vụ: đặt dòng chức vụ. Văn phòng Chính phủ: đúng khối ký mặc định vẫn dùng khi đề không nói ai ký; nơi khác để chỗ trống."""
    v = NOI_NHAN.search(bai)
    if not v: return bai, []
    k = bai.rfind('\n- ', v.start()); k = bai.find('\n', k + 1) if k > 0 else -1; duoi = bai[k:] if k > 0 else ''; D = [d.strip() for d in duoi.split('\n') if d.strip()]
    if len(D) != 1 or not (D[0] == '[Họ và tên]' or re.fullmatch(r'(?:[^\W\d_a-z]\w*\s+){1,3}[^\W\d_a-z]\w*', D[0]) and not D[0].isupper()): return bai, []
    import chuan_yeu_cau as CY; c = _gon((ky or {}).get('chuc') or ''); g = re.match(r'[Pp]hó\s+(.+)$', c)
    ch = (CY._theo(c) or (f'KT. {g[1]}\n{c}' if g else c)).upper() if c else 'KT. BỘ TRƯỞNG, CHỦ NHIỆM\nPHÓ CHỦ NHIỆM' if re.match(r'Văn\s+phòng\s+Chính\s+phủ$', _gon(co_quan)) else '[Chức vụ người ký]'
    return bai[:k].rstrip() + '\n\n' + ch + '\n\n' + D[0] + '\n', ['khối ký thiếu chức vụ, đã đặt "' + ch.replace('\n', ' / ') + '"']


def dat_ten_co_quan(bai, co_quan):
    """Góc trên bên trái ghi một Sở, Cục khác hẳn cơ quan ban hành đã nhập (mô hình nhớ sang văn bản khác): đặt lại đúng cơ quan đã nhập."""
    cq = re.split(r'\s+(?:năm\s+\d{4}|theo\s+)', _gon(co_quan))[0].upper(); so = re.search(r'(?m)^[^\n]{0,40}Số\s*:', bai)
    if not so or len(cq.split()) < 3: return bai, []
    dau = bai[:so.start()]; phang = lambda t: re.sub(r'\W+', ' ', t).upper().strip()
    if phang(' '.join(cq.split()[:4])) in phang(dau): return bai, []
    L = [m for m in re.finditer(r'(?m)^[ \t]*((SỞ|CỤC|CHI CỤC|TRUNG TÂM|PHÒNG)\s[^\n]*?)(?=\s{2,}|\s+Độc lập|\s+CỘNG|\s*$)', dau) if m[1].isupper()]
    if not L or cq.startswith(L[-1][2] + ' ') or phang(L[-1][1]) in phang(co_quan): return bai, []
    m = L[-1]; return bai[:m.start(1)] + cq + bai[m.end(1):], [f'tên cơ quan ở đầu văn bản đặt lại thành "{cq}" (máy viết "{m[1]}")']


_TINH_TAT = {'hồ chí minh': ('hcm', 'tphcm'), 'bà rịa vũng tàu': ('brvt', 'br vt'), 'thừa thiên huế': ('tt huế', 'tth', 'huế'), 'huế': ('thừa thiên huế',)}
def nn_tinh_la(bai, vao):
    """Nơi nhận "UBND các tỉnh, thành phố: A, B, C": tỉnh nào đề, phiếu và thân bài không nhắc thì bỏ, vì là máy tự nhớ ra."""
    v = NOI_NHAN.search(bai)
    if not v: return bai, []
    phang = lambda t: re.sub(r'\W+', ' ', t).lower().strip(); co = ' ' + phang(vao) + ' ' + phang(bai[:v.start()]) + ' '; da = []
    def f(m):
        T = [x.strip(' .;') for x in re.split(r',|\s+và\s+', m[2]) if x.strip(' .;')]; ten = lambda x: phang(re.sub(r'^(?:tỉnh|thành\s+phố|TP\.?)\s+', '', x, flags=re.I)); co_ = lambda x: x.isupper() and len(x) <= 5 or any(f' {y} ' in co for y in (ten(x), *_TINH_TAT.get(ten(x), ())))
        giu = [x for x in T if co_(x)]; bo = [x for x in T if x not in giu]
        if len(T) < 2 or not bo or re.search(r'\d|\(', m[2]): return m[0]
        da.append('nơi nhận bỏ các tỉnh đề không nhắc: ' + ', '.join(bo)); return m[1] + (': ' + ', '.join(giu) if giu else '') + m[3]
    duoi = re.sub(r'(?m)^(\s*-\s*(?:UBND|Ủy\s+ban\s+nhân\s+dân)\s+(?:các\s+)?tỉnh(?:,\s*thành\s+phố)?)\s*:\s*([^\n;]+?)([;.]?[ \t]*)$', f, bai[v.start():])
    return bai[:v.start()] + duoi, da


def nn_ten_nguoi(bai, vao, co_quan=''):
    """Nơi nhận: dòng "Các PCT: [năm cái tên]" mà đầu vào không có tên nào thì chỉ giữ chức danh, không để tên máy tự nhớ ra."""
    v = NOI_NHAN.search(bai)
    if not v: return bai, []
    da = []
    def f(m):
        T = re.findall(_HO + r'(?:\s+[A-ZĐÀ-Ỹ][a-zà-ỹ]+){1,3}', m[3])
        if len(T) < 2 or any(x in vao for x in T): return m[0]
        cd = m[2].strip(); cd = 'Các PCT UBND ' + ('tỉnh' if 'tỉnh' in co_quan.lower() else 'thành phố' if 'thành phố' in co_quan.lower() else '') if re.match(r'Các\s+(?:PCTr?|Phó\s+Chủ\s+tịch)', cd) else cd
        da.append(', '.join(T)[:90]); return m[1] + cd.strip() + m[4]
    return bai[:v.start()] + re.sub(r'(?m)^([ \t]*[-–•][ \t]*)([^:\n]{3,60}):([^\n]*?)([;.]?[ \t]*)$', f, bai[v.start():]), da


def them_van_ban_can_cu(bai, loai, y):
    """Quyết định: báo cáo, tờ trình, văn bản đề kể dưới tên cơ quan ("Sở TC: …; BC thẩm định số …") mà cả bài không nhắc thì thêm vào phần căn cứ, trước dòng "Theo đề nghị" hoặc "QUYẾT ĐỊNH:"."""
    if not loai.startswith('Quyết định'): return bai, []
    g = re.search(r'(?m)^[ \t]*QUYẾT\s+ĐỊNH\s*:', bai); v = NOI_NHAN.search(bai); than = bai[:v.start()] if v else bai; ra = []
    if not g: return bai, []
    gb = re.sub(r'\s', '', than)
    for d in y.split('\n'):
        d = re.sub(r'^\s*[-–+•*]\s*', '', d)
        for m in re.finditer(r'(?:^|(?<=[.;]\s))((?:Sở|Ủy\s+ban\s+nhân\s+dân|Ban|Chi\s+cục|Phòng|Công\s+an|Cục|Thuế)\s[^:;.\n]{2,70}?)(?::\s+|\s+(?:đã\s+)?có\s+(?=(?:[Vv]ăn\s+bản|[Tt]ờ\s+trình|[Bb]áo\s+cáo|[Cc]ông\s+văn)\s))([^\n]+?)(?=\.\s+(?:Sở|Ủy\s+ban|Ban|Chi\s+cục|Phòng|Công\s+an|Cục|Thuế)\s|\.?$)', d):
            for x in re.split(r';\s+|\s+và\s+(?=(?:[Tt]ờ|[Bb]áo|[Vv]ăn))', m[2]):
                n = re.fullmatch(r'((?:[Bb]áo\s+cáo|[Tt]ờ\s+trình|[Vv]ăn\s+bản|[Cc]ông\s+văn)(?:\s+(?:thẩm\s+định|thẩm\s+tra|đề\s+nghị|giải\s+trình))?)\s+(?:số\s+)?(\d+[A-ZĐa-z]?/[A-ZĐ][\w&Đ./-]*)\s+(ngày\s+\d{1,2}/\d{1,2}/\d{4})\.?', x.strip())
                if n and re.sub(r'\s', '', n[2]) not in gb: ra.append(f'{n[1][0].upper() + n[1][1:]} số {n[2]} {n[3]} của {m[1]}')
    if not ra: return bai, []
    k = re.search(r'(?m)^[ \t]*Theo\s+đề\s+nghị\b', bai[:g.start()]); j = k.start() if k else g.start()
    return bai[:j].rstrip() + '\n\n' + 'Căn cứ ' + '; '.join(x if a == 0 else x for a, x in enumerate(ra)) + ';\n\n' + bai[j:], ra


def xet_van_ban_de_nghi(bai, loai, y):
    """Quyết định: văn bản đề nghị của công ty, địa phương ("Chủ dự án là Công ty X, đề nghị thẩm định theo Văn bản số … ngày …") mà bài chưa nhắc thì thêm dòng "Xét đề nghị của …" vào phần căn cứ."""
    import dung_quyet_dinh as DQ
    g = re.search(r'(?m)^[ \t]*QUYẾT\s+ĐỊNH\s*:', bai)
    if not loai.startswith('Quyết định') or not g: return bai, []
    nn = lambda s: re.sub(r'(?<!\d)0(?=\d/)', '', re.sub(r'(\d{1,2})\s+tháng\s+(\d{1,2})\s+năm\s+(\d{4})', r'\1/\2/\3', s)); v = NOI_NHAN.search(bai); co = nn(bai[:v.start()] if v else bai); ra = []
    for d in y.split('\n'):
        d = _gon(re.sub(r'^\s*[-–+•*]\s*', '', d))
        if re.match(r'(?:Căn\s+cứ|Theo\s+đề\s+nghị|Sở\s|Kính\s+gửi)', d) or not DQ.de_nghi(d): continue
        o = re.search(r'((?:Công\s+ty|Tập\s+đoàn|Hợp\s+tác\s+xã|Ủy\s+ban\s+nhân\s+dân|Ban\s+[Qq]uản\s+lý|Trường|Bệnh\s+viện)\s[^,;.]{4,110}?)(?=[,;.]|\s+(?:đề\s+nghị|có\s+văn\s+bản|xin|đã)\s)', d); VB = re.findall(r'((?:[Vv]ăn\s+bản|[Cc]ông\s+văn|[Đđ]ơn|[Tt]ờ\s+trình)(?:\s+đề\s+nghị(?:\s+(?!ngày)\S+){0,4})?(?:\s+số\s+\S+)?\s+ngày\s+\d{1,2}/\d{1,2}/\d{4})', d)
        thieu = [x for x in VB if nn(re.search(r'\d{1,2}/\d{1,2}/\d{4}$', x)[0]) not in co or (re.search(r'số\s+(\S+)', x) and nn(re.search(r'số\s+(\S+)', x)[1]) not in co)]
        if o and thieu: ra.append(f"Xét đề nghị của {o[1]} tại {', '.join(x[0].lower() + x[1:] for x in VB)}")
    if not ra: return bai, []
    k = re.search(r'(?m)^[ \t]*Theo\s+đề\s+nghị\b', bai[:g.start()]); j = k.start() if k else g.start()
    return re.sub(r'\.\s*$', ';', bai[:j].rstrip()) + '\n\n' + ';\n\n'.join(ra) + (';' if k else '.') + '\n\n' + bai[j:], ra


def xet_de_nghi_cua(bai, loai, y):
    """Quyết định: đề ghi "Công ty A đề nghị … tại Văn bản số N ngày …" mà bài không nhắc: thêm "Xét đề nghị của Công ty A tại Văn bản số N …" trước phần theo đề nghị."""
    m = re.search(r'((?:Công ty|Tập đoàn|Tổng công ty|Ban Quản lý|Hợp tác xã)[^;.:\n]{4,120}?),?\s+(?:có\s+)?(?:văn bản\s+)?(?:đề nghị|xin)[^.;\n]{0,80}?\s+(?:tại|theo)\s+([Vv]ăn bản|[Cc]ông văn|[Đđ]ơn)\s+(?:số\s+)?(\d\S*)\s+ngày\s+(\d{1,2})/(\d{1,2})/(\d{4})', y)
    d = re.search(r'(?m)^[ \t]*(?:QUYẾT\s+ĐỊNH\s*:|Điều\s+1\s*[.:])', bai)
    if not loai.startswith('Quyết định') or not m or not d or m[3] in bai: return bai, ''
    cau = f"Xét đề nghị của {_gon(m[1])} tại {m[2][0].lower() + m[2][1:]} số {m[3]} {_ND(m[4], m[5], m[6])};"; q = re.search(r'(?m)^[ \t]*(?:Theo|Xét)\s+đề\s+nghị', bai[:d.start()]); i = q.start() if q else d.start()
    return bai[:i] + cau + '\n\n' + bai[i:], cau


def them_dong_y(bai, y):
    """Người cho ý kiến "đồng ý theo Tờ trình" mà bài quên chữ đồng ý: thêm ngay sau lời dẫn."""
    v = NOI_NHAN.search(bai); het = v.start() if v else len(bai); m = re.search(r'(?m)^\s*[-–+•*]\s*(?:(?:Phó\s+)?Thủ\s+tướng[^.;:\n]{0,50}?|Chủ\s+tịch[^.;:\n]{0,40}?)?\s*((?:đã\s+)?[Đđ]ồng\s+ý\s+(?:theo|với|đề)(?:[^.;\n]|(?<=\d)[.](?=\d)|(?<=TP)[.]){3,500})(?=[.;\n]|$)', y)
    k = re.search(r'ý\s+kiến(?:\s+chỉ\s+đạo)?\s+như\s+sau\s*:[ \t]*\n+', bai[:het])
    if not m or not k or re.search(r'đồng\s+ý|chấp\s+thuận|thống\s+nhất\s+(?:với|theo)', bai[k.start():het], re.I): return bai, ''
    cau = re.sub(r'^đã\s+', '', _gon(m[1])); cau = cau[0].upper() + cau[1:].rstrip('.') + '.'; return bai[:k.end()] + cau + '\n\n' + bai[k.end():], cau


# ---------- QĐ-89: soát lại mọi chỗ phần mềm đã điền
_CHUNG_89 = set('và của các có theo về việc tại ngày tháng năm số văn bản công quyết định nghị thông tư báo cáo thủ tướng chính phủ phó bộ trưởng ủy ban nhân dân tỉnh thành phố trong đó cho với để được đã là này trên ý kiến thực hiện kết quả chỉ đạo yêu cầu gửi trước sau đến từ cơ quan địa phương ngành xét đề căn cứ'.split())
def soat_dien(bai, y, han):
    """Chỗ trống phần mềm đã điền: câu trong bài phải cùng nói một việc với câu trong yêu cầu chứa số ấy (ngoài tên cơ quan, chữ chung). Không thì trả lại chỗ trống và báo. → (bài, danh sách còn giữ, [đã trả lại])"""
    bo_ten = lambda t: do_phu._TEN_CQ.sub(' ', re.sub(r'\d+[a-z]?/(?:\d{4}/)?[A-ZĐ][\w&Đ-]*|\d[\d/.]*', ' ', t)); nd = lambda t: {x for x in do_phu._tieng(bo_ten(t)) if x not in _CHUNG_89 and not x.isdigit()}
    giu, tra = [], []; DY = [d for d in y.split('\n') if d.strip()]
    for h in han:
        moi, cau = str(h[0]), str(h[1]) if len(h) > 1 else ''; m = re.match(r'(\d+[a-z]?/(?:\d{4}/)?[A-ZĐ][\w&Đ-]*)(.*)$', moi, re.S)
        if not m or bai.count(moi) != 1: giu.append(h); continue
        i = bai.index(moi); _dut = r'\n\s*(?:\n|[-–+•*]\s|\d{1,2}[.)]\s|[a-zđ][.)]\s)|(?<=[^\d.\s][^\d.\s])[.;]\s'      # bản nháp có xuống dòng giữa câu
        a = max((x.end() for x in re.finditer(_dut, bai[:i])), default=0); b = re.search(_dut, bai[i:]); c = bai[a:i + (b.start() if b else len(bai))]
        L = [d for d in DY if m[1] in d]; N = set().union(*map(nd, L)) if L else nd(cau); C = nd(c)
        duoi = m[1].split('/', 1)[1]; cung = len({x for x in re.findall(r'(\d+[a-z]?)/' + re.escape(duoi), y)})      # đề có hai văn bản cùng đuôi thì dễ nhầm, xét chặt
        on = len(C & N) >= 2 if cung > 1 and len(N) >= 3 else (len(C) < 3 or len(N) < 4 or len(C & N) >= 1)
        if on or not N or re.match(r'\s*(?:[-–+•*]\s*)?(?:Căn cứ|Theo đề nghị)', c): giu.append(h); continue
        trong = '…/' + m[1].split('/', 1)[1] + re.sub(r'\d+', '…', m[2]); bai = bai.replace(moi, trong, 1); tra.append((moi, _gon(c)[:160]))
    return bai, giu, tra


def don_can_cu(bai, loai, y=''):
    """QĐ-90 · Phần căn cứ của quyết định: bỏ dòng tên cơ quan lặp lại, đề mục "Căn cứ các Quyết định …:", mỗi căn cứ một dòng, không nêu hai lần một số hiệu. → (bài, [ghi chú])"""
    m = re.search(r'(?m)^[ \t]*Căn\s+cứ\s', bai); q = re.search(r'(?m)^[ \t]*QUYẾT\s+ĐỊNH\s*:', bai)
    if not loai.startswith('Quyết định') or not m or not q or q.start() < m.start(): return bai, []
    dau, khoi, sau = bai[:m.start()], bai[m.start():q.start()], bai[q.start():]; gc = []
    t = re.search(r'(?m)^[ \t]*QUYẾT\s+ĐỊNH[ \t]*$', dau)
    if t:
        d2 = re.sub(r'(?m)^[^\n]*CỘNG\s+H(?:ÒA|OÀ)\s+XÃ\s+HỘI\s+CHỦ\s+NGHĨA[^\n]*\n(?:[^\n]*Độc\s+lập[^\n]*\n)?\n*', '', dau[t.end():])
        if d2 != dau[t.end():]: dau = dau[:t.end()] + d2; gc.append('Bỏ phần quốc hiệu lặp lại')
    so = lambda s: set(re.findall(r'\d+[a-z]?/(?:\d{4}/)?[A-ZĐ][\w&Đ-]*', s)); D = []; hong = False
    for d in [x.strip() for x in khoi.split('\n') if x.strip()]:
        if re.fullmatch(r'Căn\s+cứ\s+(?:các\s+)?[^\d]{3,80}:', d): hong = True; continue
        hong |= bool(re.match(r'(?:Quyết\s+định|Nghị\s+định|Thông\s+tư|Nghị\s+quyết|Luật)\s', d))
        D += [x.strip(' ;.') for x in re.split(r';\s+(?=(?:Căn\s+cứ\s+)?(?:Quyết\s+định|Nghị\s+định|Thông\s+tư|Nghị\s+quyết|Luật)\s)', d)]
    ra = []
    for d in D:
        if not re.match(r'(?:Căn\s+cứ|Theo|Xét|Thực\s+hiện|Trên\s+cơ\s+sở)\s', d): d = 'Căn cứ ' + d if re.match(r'(?:Quyết\s+định|Nghị\s+định|Thông\s+tư|Nghị\s+quyết|Luật|Văn\s+bản|Công\s+văn)\s', d) else d
        ra.append(d)
    SOY = [(m[2], m[1], m[3] or '', _gon(m[4] or '')) for m in re.finditer(r'(Quyết\s+định|Nghị\s+định|Thông\s+tư|Nghị\s+quyết)\s+số\s+(\d+[a-z]?/(?:\d{4}/)?[A-ZĐ][\w&Đ-]*)(?:\s+ngày\s+(\d{1,2}/\d{1,2}/\d{4}))?((?:\s+(?:về|công\s+bố|của|điều\s+chỉnh|kết\s+quả|sửa|quy\s+định)\s[^;.\n]{3,160})?)', y)]
    if len(SOY) >= 2:                                                                  # đề đã kê căn cứ: dòng máy viết mà số còn trống thì điền số đề có mà bài chưa dẫn, không khớp số nào thì bỏ
        co = so(khoi); con = [x for x in SOY if x[0] not in co]; r2 = []
        for d in ra:
            g = re.match(r'Căn\s+cứ\s+(Quyết\s+định|Nghị\s+định|Thông\s+tư|Nghị\s+quyết)\s+số\s+…(?:/…)?(/[A-ZĐ][\w&Đ-]*)?(?:\s+ngày\s+(?:…/…/…|…\s+tháng\s+…\s+năm\s+…))?', d)
            if not g: r2.append(d); continue
            chu = lambda s: set(re.findall(r'[a-zà-ỹđ]{2,}', s.lower())) - {'của', 'về', 'việc', 'ban', 'nhân', 'dân', 'tỉnh', 'ủy', 'số', 'ngày', 'quyết', 'định', 'căn', 'cứ'}; W = chu(d[g.end():]); hop = [x for x in con if _gon(x[1]).lower() == _gon(g[1]).lower() and (not g[2] or x[0].endswith(g[2])) and (not x[3] or len(chu(x[3]) & W) >= 0.5 * len(chu(x[3])))]
            if len(hop) == 1: x = hop[0]; con.remove(x); hong = True; r2.append(f'Căn cứ {x[1]} số {x[0]}' + (f' ngày {x[2]}' if x[2] else '') + d[g.end():]); gc.append(f'Căn cứ: điền số {x[0]} theo đề'); continue
            gc.append('Bỏ căn cứ máy tự thêm, đề không giao: ' + d[:110]); hong = True
        ra = r2
    LOAI = r'(?:Quyết\s+định|Nghị\s+định|Thông\s+tư|Nghị\s+quyết|Chỉ\s+thị|Kế\s+hoạch|Luật|Công\s+văn|Văn\s+bản|Kết\s+luận[^\d]{0,14})'
    def chinh(d):                                                                       # số hiệu của chính căn cứ, không tính số nằm trong lời tả ("… quy định chi tiết Nghị quyết số 254")
        g = re.match(r'Căn\s+cứ\s+(?:các\s+)?' + LOAI + r'\s+(?:số\s+)?(?=\d)', d)
        return so(re.split(r'\s(?:của|quy\s+định|hướng\s+dẫn|về|sửa|công\s+bố|phê\s+duyệt|ủy\s+quyền|giao|ban\s+hành)\s', d[g.start():])[0]) if g else set()
    rieng = {next(iter(chinh(d))) for d in ra if len(chinh(d)) == 1}
    for i, d in enumerate(ra):                                                         # "Quyết định số A và Quyết định số B …" mà B đã có dòng riêng: chỉ để A
        S = chinh(d)
        if len(S) > 1:
            for x in S & rieng: d = re.sub(r'(?:,|\s+và)\s+(?:' + LOAI + r'\s+)?(?:số\s+)?' + re.escape(x) + r'(?:\s+ngày\s+[\d/]+)?', '', d, count=1)
            ra[i] = d
    giu, thay = [], {}
    for d in ra:
        k = tuple(sorted(chinh(d))) or re.sub(r'\W+', ' ', d.lower()).strip()
        if k in thay:
            gc.append('Bỏ căn cứ lặp: ' + min(d, giu[thay[k]], key=len)[:90]); giu[thay[k]] = max(giu[thay[k]], d, key=len); continue
        thay[k] = len(giu); giu.append(d)
    if not giu: return bai, []
    if not hong and not any(x.startswith(('Bỏ căn cứ', 'Căn cứ: điền')) for x in gc): giu = [x.strip(' ;.') for x in khoi.split('\n') if x.strip()]      # khối vốn đã gọn: giữ nguyên cách nhóm của bài
    giu = [d + (';' if k < len(giu) - 1 else '.') for k, d in enumerate(giu)]
    dau = re.sub(r'(?m)(^[ \t]*QUYẾT\s+ĐỊNH[ \t]*\n+[ \t]*)([a-zà-ỹđ])', lambda g: g[1] + g[2].upper(), dau, count=1)
    return dau.rstrip() + '\n\n' + '\n\n'.join(giu) + '\n\n' + sau, gc


_LOAI_SO = r'(?:Nghị\s+quyết|Nghị\s+định|Thông\s+tư(?:\s+liên\s+tịch)?|Quyết\s+định|Chỉ\s+thị)'
_SO_HIEU = r'\d+[a-z]?/(?:\d{4}/)?[A-ZĐ][\w&Đ-]*'
def _ds_can_cu(y):
    """Các căn cứ người giao đã kê ("- Căn cứ Luật A ngày …; Nghị định số …, sửa bởi Nghị định số …") → [{'loai','so','ngay','ten'}] theo thứ tự."""
    ra, thay = [], set()
    for d in re.sub(r'ngày\s+ngày(?=\s+\d)', 'ngày', y).split('\n'):
        g = re.match(r'\s*[-–+•*]?\s*(?:Căn\s+cứ(?:\s+(?:luật|pháp\s+lý|của\s+tỉnh|của\s+trung\s+ương))?\s*:?|Quyết\s+định\s+(?:của\s+tỉnh|gốc)\s*:)\s+(.+)$', d)
        if not g and re.match(r'\s*[-–+•*]?\s*Quyết\s+định\s+số\s+\S+\s+ngày\s+[^;]+;\s+Quyết\s+định\s+số\s', d): g = re.match(r'\s*[-–+•*]?\s*(.+)$', d)      # dòng "Quyết định của tỉnh: …" sau khi viết lại
        if not g or re.match(r'(?:Báo\s+cáo|Biên\s+bản|kết\s+quả)', g[1]): continue
        S, truoc = [], 'Quyết định' if re.match(r'\s*[-–+•*]?\s*Quyết\s+định', d) else ''; g = (d, re.sub(r'(' + _LOAI_SO + r')\s+của\s+(?:Ủy\s+ban\s+nhân\s+dân|UBND)\s+tỉnh\s+(?=số\s)', r'\1 ', re.sub(r'(' + _LOAI_SO + r'\s+số\s+\S+)\s+và\s+(' + _LOAI_SO + r'\s+số\s+\S+?),\s+đều\s+(ngày\s+[\d/]+)', r'\1 \3; \2 \3', g[1])))
        for s in re.split(r';\s+|,?\s+(?:được\s+)?sửa\s+(?:đổi\s+)?bởi\s+|,?\s+theo\s+(?=' + _LOAI_SO + r'\s+số)|(?:,|\s+và|\s+hoặc)\s+(?=(?:' + _LOAI_SO + r'\s+số|Luật)\s)|,\s+(?=(?:số\s+)?\d+[a-z]?/(?:\d{4}|[A-ZĐ]))', g[1].rstrip(' .')):
            s = re.sub(r'^(?:các|và)\s+', '', s.strip(' .,;'))
            if S and re.match(r'Luật\s', s) and re.match(r'Luật\s+sửa\s+đổi[^\d]*$', S[-1]): S[-1] += ', ' + s; continue      # "Luật sửa đổi Luật A, Luật B ngày …" là một luật
            S.append(s)
        for s in S:
            lo0 = re.match(_LOAI_SO, s); truoc = _gon(lo0[0]) if lo0 else ('' if s.startswith('Luật') else truoc); s0 = s if lo0 or s.startswith('Luật') or not truoc else truoc + ' số ' + re.sub(r'^số\s+', '', s)
            n = re.match(r'(' + _LOAI_SO + r')\s+(?:số\s+)?(\d+[a-z]?/\d{4})(?!/)(.*)$', s0)
            if n:                                                                      # "Nghị định số 63/2010/NĐ-CP, 92/2017": số ghi cụt, đủ biết loại thì viết đủ
                duoi = 'NĐ-CP' if n[1] == 'Nghị định' else 'TT-VPCP' if n[1] == 'Thông tư' and re.search(r'của\s+Văn\s+phòng\s+Chính\s+phủ', g[1]) else ''
                if not duoi: return []
                s0 = f'{n[1]} số {n[2]}/{duoi}' + n[3]
            m = re.match(r'(' + _LOAI_SO + r')\s+(?:số\s+)?(' + _SO_HIEU + r')(?:\s+ngày\s+(\d{1,2}/\d{1,2}/\d{4}))?\s*(.*)$', s0)
            if m: x = {'loai': _gon(m[1]), 'so': m[2], 'ngay': m[3] or '', 'ten': re.sub(r'^của\s+Văn\s+phòng\s+Chính\s+phủ$', '', _gon(re.sub(r'\s*\(([^)]*)\)$', lambda p: '' if m[4].strip()[:1] != '(' or re.search(r'\d+/|thủ\s+tục\s+hành\s+chính\s+mới|tồn\s+đọng|^Luật', p[1]) or len(p[1].split()) < 3 else ' về ' + p[1], m[4])).strip(' ,'))}
            else:
                m = re.match(r'(Luật(?:\s+[^\d();]*?)?(?:\s+(?:năm\s+)?(?:19|20)\d\d(?![\d/]))?)(?:\s+(?:số\s+)?(\d+/\d{4}/QH\d+))?(?:\s+(?:ngày\s+)?(\d{1,2}/\d{1,2}/\d{4}))?\s*(?:\([^)]*\))?$', s0)
                if not m: return []                                                    # có mục không đọc chắc được thì không đụng tới phần căn cứ
                ten = re.sub(r'(?<!năm)\s+((?:19|20)\d\d)$', r' năm \1', _gon(m[1])); cu = next((e['ten'] for e in reversed(ra) if e['loai'] == 'Luật' and not re.match(r'Luật\s+sửa', e['ten'])), '')
                if ten in ('Luật sửa đổi', 'Luật sửa đổi, bổ sung') and cu: ten = 'Luật sửa đổi, bổ sung một số điều của ' + cu
                x = {'loai': 'Luật', 'so': m[2] or '', 'ngay': m[3] or '', 'ten': ten}
            k = x['so'] or (x['ten'].lower(), x['ngay'])
            if x['loai'] and k not in thay: thay.add(k); ra.append(x)
    return ra


def can_cu_theo_de(bai, loai, y, co_quan=''):
    """Người giao đã kê từ ba căn cứ trở lên: phần căn cứ gồm đúng các văn bản ấy, đúng số, đúng ngày, không thêm văn bản máy tự nhớ ra; giữ lời tả mô hình viết khi không trái đề. → (bài, [ghi chú])"""
    import chuan_yeu_cau as CY
    if loai.startswith('Quyết định') and not re.search(r'(?m)^[ \t]*QUYẾT\s+ĐỊNH\s*:', bai):      # "Xét đề nghị của …, UBND tỉnh quyết định:" thay cho dòng QUYẾT ĐỊNH:
        bai = re.sub(r'(?m)^([ \t]*(?:Căn\s+cứ|Xét|Theo)\s[^\n]*?),?\s+(?:UBND|Ủy\s+ban\s+nhân\s+dân|Chủ\s+tịch|Giám\s+đốc)\s[^\n,;]{0,50}?quyết\s+định\s*:?[ \t]*\n+(?=[ \t]*Điều\s+1)', r'\1.\n\nQUYẾT ĐỊNH:\n\n', bai, count=1)
    m = re.search(r'(?m)^[ \t]*Căn\s+cứ\s', bai); q = re.search(r'(?m)^[ \t]*QUYẾT\s+ĐỊNH\s*:', bai); L = _ds_can_cu(y) if loai.startswith('Quyết định') else []
    if len(L) < 3 or not m or not q or q.start() < m.start(): return bai, []
    ngay = lambda s: re.sub(r'(\d{1,2})\s+tháng\s+(\d{1,2})\s+năm\s+(\d{4})', r'\1/\2/\3', s); chuan_ng = lambda s: '/'.join(str(int(a)) for a in s.split('/')) if s else ''
    so = lambda s: [re.sub(r'\s', '', a) for a in re.findall(_SO_HIEU + r'|\d+/\d{4}/QH\d+', s)]; yg = re.sub(r'\s', '', y)
    M = []                                                                             # từng căn cứ mô hình đã viết
    for d in [x.strip() for x in bai[m.start():q.start()].split('\n') if x.strip()]:
        if re.match(r'(?:Xét|Theo|Trên\s+cơ\s+sở)\s', d): M.append(re.sub(r'\s+tại\s+(?:Tờ\s+trình|[Vv]ăn\s+bản|[Cc]ông\s+văn)\s+số\s+…[^;]*$', '', d.strip(' ;.')).strip(' ;.')); continue
        M += ['Căn cứ ' + re.sub(r'^(?:Căn\s+cứ\s+)?(?:các\s+)?', '', x.strip(' ;.')) for x in re.split(r';\s+(?=(?:Căn\s+cứ\s+)?(?:' + _LOAI_SO + r'|Luật)\s)|(?<=\d{4})\s+và\s+(?=Luật\s)', d) if x.strip(' ;.')]
    dung, ra, SUA = set(), [], {}
    for g in re.finditer(r'(' + _LOAI_SO + r')\s+số\s+(' + _SO_HIEU + r')(?:\s+ngày\s+(\d{1,2}/\d{1,2}/\d{4}))?,?\s+(?:được\s+|đã\s+)?sửa(?:\s+đổi)?(?:,\s+bổ\s+sung)?\s+(?:bởi|bằng|tại|theo)\s+([^;\n]+)', y):
        for b in re.findall(_LOAI_SO + r'\s+số\s+(' + _SO_HIEU + r')', g[4]): SUA.setdefault(b, (g[1], g[2], g[3]))
    for x in L:
        hop = None
        for i, d in enumerate(M):
            if i in dung or not d.startswith('Căn cứ '): continue
            dn = ngay(d)
            if x['so'] and x['loai'] != 'Luật':
                g = re.match(r'Căn cứ\s+' + _LOAI_SO + r'\s+(?:số\s+)?(' + _SO_HIEU + r')(?:\s+ngày\s+(\d{1,2}/\d{1,2}/\d{4}|[…/\s]+))?\s*(.*)$', dn)
                if g and g[1] == x['so']: hop = (i, g[3]); break
            elif x['loai'] == 'Luật' and x['so'] and x['so'] in d and re.match(r'Căn cứ\s+Luật\s', d) and len(so(d)) == 1:
                g = re.match(r'Căn cứ\s+(Luật\s+[^\d…]*?)\s+số\s+\d', dn); hop = (i, ''); x['ten'] = _gon(g[1]) if g and x['ten'] == 'Luật' and len(g[1].split()) > 2 else x['ten']; break
            elif x['loai'] == 'Luật':
                g = re.match(r'Căn cứ\s+(Luật\s+[^\d…]*?)(?=\s+số\s+[\d…]|\s+ngày\s|[;]|$)(?:\s+số\s+\S+)?(?:\s+ngày\s+(\d{1,2}/\d{1,2}/\d{4}|[…/\s]+))?(.*)$', dn)
                if g and (chuan_ng(x['ngay']) == chuan_ng(g[2] if g[2] and '…' not in g[2] else '') and x['ngay'] and _gon(g[1]).lower()[:12] == x['ten'].lower()[:12] or _gon(g[1]).lower() == x['ten'].lower()): hop = (i, ''); break
        if hop: dung.add(hop[0])
        ta = _gon(hop[1]).strip(' ,;.') if hop else ''
        g = re.match(r'(?:và|,)\s+' + _LOAI_SO + r'\s+số\s+(' + _SO_HIEU + r')(?:\s+ngày\s+\d{1,2}/\d{1,2}/\d{4})?\s*', ta)
        if g and any(z['so'] == g[1] for z in L): ta = ta[g.end():]                      # "số A và Quyết định số B …": B đã có dòng riêng
        if '…' in ta or '[' in ta or any(s not in yg for s in so(ta)): ta = ''
        kh = x['so']; bo = re.search(r'/(?:TT|QĐ)-B([A-ZĐ&]+)$', kh); g = re.search(r'(?:sửa\s+đổi|bổ\s+sung)[^;]{0,60}?\scủa\s+(' + _LOAI_SO + r')\s+số\s+(' + _SO_HIEU + r')', ta)
        if g and kh in SUA and g[2] != SUA[kh][1]: ta = ''                             # đề nói văn bản này sửa văn bản A, mô hình lại viết là sửa văn bản khác
        if not ta and kh in SUA: x = dict(x, ten='sửa đổi, bổ sung một số điều của {} số {}'.format(*SUA[kh]) + (f' ngày {SUA[kh][2]}' if SUA[kh][2] else ''))
        cq = 'của Chính phủ' if kh.endswith('NĐ-CP') or kh.endswith('NQ-CP') else 'của Quốc hội' if re.search(r'/(?:NQ-)?QH\d+$|/NQ-UBTVQH', kh) else 'của Thủ tướng Chính phủ' if kh.endswith('-TTg') else 'của Bộ trưởng Bộ ' + CY.BO[bo[1]] if bo and CY.BO.get(bo[1]) else 'của ' + re.sub(r'^UBND', 'Ủy ban nhân dân', _gon(co_quan)) if kh.endswith('QĐ-UBND') and re.match(r'(?:UBND|Ủy\s+ban)\s+\S', _gon(co_quan)) else ''
        am = lambda s: set(re.findall(r'[a-zà-ỹđ]+', s.lower())) - {'về', 'của', 'việc', 'và', 'các', 'theo', 'cho', 'tỉnh', 'năm', 'giai', 'đoạn', 'tại'}
        if ta and x['loai'] != 'Luật' and len(am(x['ten'])) >= 4 and len(ta.split()) > 8 and len(am(x['ten']) & am(ta)) < 0.45 * len(am(x['ten'])): ta = ''      # đề nói "về điều chỉnh quy hoạch sử dụng đất", mô hình tả thành "chấp thuận chủ trương đầu tư": theo đề
        if ta and x['ten'] and x['loai'] != 'Luật' and re.fullmatch(r'của\s+(?:Bộ|Ủy\s+ban|UBND|Chính\s+phủ|Thủ\s+tướng|Quốc\s+hội|Chủ\s+tịch)[^,;]{0,70}', ta) and not re.search(r'\s(?:về|quy\s+định|ban\s+hành|công\s+bố|phê\s+duyệt|sửa)\s', ta): ta += ' ' + re.sub(r'^của\s+(?:UBND|Ủy\s+ban\s+nhân\s+dân)\s+tỉnh\s+', '', x['ten'])      # mô hình chỉ ghi cơ quan ban hành, đề có nói văn bản về việc gì
        if not ta: ta = (cq + ' ' if cq and not x['ten'].startswith('của ') else '') + x['ten'] if x['loai'] != 'Luật' else ''
        ra.append(_gon(f"Căn cứ {x['ten'] if x['loai'] == 'Luật' else x['loai']}" + (f" số {kh}" if kh else '') + (f" ngày {x['ngay']}" if x['ngay'] else '') + ' ' + ta))
    hang = lambda d: 0 if d.startswith('Căn cứ Luật') else 1 if re.search(r'^Căn cứ Nghị quyết số \S+/QH\d+', d) else 2 if re.match(r'Căn cứ Nghị (?:định|quyết)', d) else 3 if re.match(r'Căn cứ \S+ \S+ số \S+-TTg', d) else 4 if d.startswith('Căn cứ Thông tư') else 5 if re.match(r'Căn cứ Quyết định số \S+/QĐ-B[A-ZĐ]', d) else 6
    ra.sort(key=hang); khac, dn_, bo_ = [], [], []
    for i, d in enumerate(M):
        if i in dung: continue
        if re.match(r'(?:Theo|Xét)\s', d) and '…' in d:                               # "tại văn bản số …/CV-A ngày 09/12/2025": ngày thật thì giữ ngày; vế còn trống thì chỉ bỏ vế ấy
            d = re.sub(r'\s+số\s+…\S*(?=\s+ngày\s+\d)', '', d); V = [v for v in re.split(r';\s+', d) if '…' not in v]; d = '; '.join(V) if V and re.match(r'(?:Theo|Xét)\s', V[0]) else d
        g = re.match(r'Căn cứ\s+(Tờ\s+trình\s+số\s+\S+\s+ngày\s+[^;]{8,24}?)\s+của\s+(Sở\s[^;,]+)$', d)
        if g and so(g[1]) and so(g[1])[0] in yg: dn_.append(f'Theo đề nghị của Giám đốc {g[2]} tại {g[1]}'); continue
        xau = '…' in d or '[' in d or re.search(r'có\s+ý\s+kiến|như\s+sau', d) or any(s not in yg for s in so(d)) or re.match(r'Căn cứ\s+(?:' + _LOAI_SO + r'|Luật)\s', d) and not so(d) and not (re.match(r'Căn cứ\s+Luật\s', d) and re.sub(r'\s+(?:số|ngày)\s.*$', '', d[7:]).lower().strip() in y.lower() and not any(x['ten'].lower().replace(' năm ', ' ').startswith(re.sub(r'\s+(?:số|ngày)\s.*$', '', d[7:]).lower().replace(' năm ', ' ').strip()) for x in L))
        if xau: bo_.append(d[:110])
        elif re.match(r'(?:Theo|Xét)\s+đề\s+nghị', d): dn_.append(d)
        else: khac.append(d)
    coq = lambda s: (re.search(r'(?:Giám\s+đốc\s+)?((?:Sở|Chi\s+cục|Công\s+ty|Bộ|Ban)\s+(?:[A-ZĐÀ-Ỹa-zà-ỹ,-]+\s*){1,9})', s) or [s, s])[1].lower()[:18]; dn2 = []
    for d in dn_:                                                                      # hai dòng đề nghị của cùng một cơ quan: giữ dòng có số tờ trình
        k = next((k for k, e in enumerate(dn2) if coq(e) == coq(d)), None)
        if k is None: dn2.append(d)
        elif so(d) and not so(dn2[k]): dn2[k] = d
    if not any(d.startswith('Theo đề nghị') for d in dn2):
        g = re.search(r'(Tờ\s+trình\s+số\s+\S+\s+ngày\s+\d{1,2}/\d{1,2}/\d{4})(?:\s+của\s+((?:Sở|Phòng|Ban)\s[^;.,\n]+))?', y)
        if g and re.sub(r'\s', '', g[1].split(' ngày')[0].split()[-1]) not in re.sub(r'\s', '', ' '.join(khac + dn2)): dn2.append(f'Theo đề nghị của Giám đốc {g[2]} tại {g[1]}' if g[2] and g[2].startswith('Sở') else f'Theo đề nghị tại {g[1]}')
    giu = ra + khac + sorted(dn2, key=lambda d: d.startswith('Theo')); giu = [d + (';' if k < len(giu) - 1 else '.') for k, d in enumerate(giu)]
    return bai[:m.start()].rstrip() + '\n\n' + '\n\n'.join(giu) + '\n\n' + bai[q.start():], [f'Căn cứ: đúng {len(ra)} văn bản bạn đã kê'] + ['Căn cứ: đã bỏ vì ngoài danh sách bạn giao: ' + x for x in bo_]


# cơ quan mô hình hay tự thêm vào Nơi nhận → chữ phải có trong yêu cầu thì mới giữ
_CQ_LA = [(r'Thanh\s+tra\s+Chính\s+phủ|TTCP$', r'thanh tra chính phủ|ttcp'), (r'Ban\s+Tuyên\s+giáo', r'tuyên giáo|btg'), (r'Văn\s+phòng\s+(?:Trung\s+ương|TW)|VPTW', r'văn phòng (?:trung ương|tw)|vptw'), (r'Văn\s+phòng\s+Quốc\s+hội|VPQH', r'quốc hội|vpqh'), (r'Văn\s+phòng\s+Chủ\s+tịch\s+nước|VPCTN', r'chủ tịch nước|vpctn'),
          (r'(?:Ủy\s+ban|UB)\s*(?:Trung\s+ương|TW)\s+M|UBTW\s*MTTQ', r'mttq|mặt trận tổ quốc'), (r'Tòa\s+án\s+nhân\s+dân|TAND', r'tòa án|tand'), (r'Viện\s+[Kk]iểm\s+sát|VKSND', r'viện kiểm sát|vksnd'), (r'Kiểm\s+toán\s+[Nn]hà\s+nước|KTNN', r'kiểm toán|ktnn'),
          (r'Đài\s+(?:Truyền\s+hình|THVN)', r'đài|thvn|vtv|báo chí'), (r'Đài\s+(?:Tiếng\s+nói|TNVN)', r'đài|tnvn|vov|báo chí'), (r'Thông\s+tấn\s+xã|TTXVN', r'thông tấn|ttxvn|báo chí'), (r'Báo\s+Nhân\s+[Dd]ân', r'báo nhân dân|báo chí')]
def nn_la(bai, vao, nn=()):
    """QĐ-90 · Nơi nhận: bỏ dòng còn chỗ trống ("UBND tỉnh …"), bộ, tỉnh, Ngân hàng Nhà nước mà yêu cầu không hề nhắc. → (bài, [đã bỏ])"""
    import chuan_yeu_cau as CY, dung_than as DT
    v = list(NOI_NHAN.finditer(bai)); bo = []
    if not v: return bai, bo
    i = v[-1].start(); D = bai[i:].split('\n'); g = _gon(vao).lower(); ra = []; co_bo = lambda b: 'bộ ' + b.lower() in g or bool(re.search(r'bộ[^.;\n]{0,200}(?<![\wà-ỹ])' + re.escape(b.lower()) + r'(?![\wà-ỹ])', g))
    for d in D:
        m = re.match(r'\s*-\s*(.+?)[ \t]*[;,.]?[ \t]*$', d); s = m[1] if m else ''
        if m and re.match(r'(?:Thủ tướng|TTg|PTTg|Phó Thủ tướng|Các Phó|các PTTg)', s):      # "PTTg Lê Minh Hưng" mà đề chỉ nói PTTg Lê Tiến Châu: tên máy tự nhớ
            if not re.search(r'thường trực|pttg\s*tt|pttgtt', g): d = re.sub(r'PTTg\s?TT(?![\wÀ-ỹ])', 'PTTg', re.sub(r'(Phó Thủ tướng)\s+Thường trực', r'\1', d))      # đề không nói phó thủ tướng thường trực
            HO = r'((?:PTTg|Phó Thủ tướng)(?:\s?TT|\s+Thường trực)?(?:\s+(?:CP|Chính phủ))?)\s+((?:[A-ZĐÀ-Ỹ][a-zà-ỹđ]+\s+){1,3}[A-ZĐÀ-Ỹ][a-zà-ỹđ]+)(?=\s*(?:[;,(.]|$))'; n0 = next(iter(dict.fromkeys(_gon(x[1]) for x in re.finditer(r'(?:PTTg|Phó Thủ tướng)(?:\s+(?:TT|Thường trực))?(?:\s+(?:CP|Chính phủ))?\s+((?:[A-ZĐÀ-Ỹ][a-zà-ỹđ]+\s+){1,3}[A-ZĐÀ-Ỹ][a-zà-ỹđ]+)', _gon(vao)))), '')
            def ten_(x):
                if x[2].lower() in g: return x[0]
                bo.append(x[0]); return x[1] + ' ' + n0 if n0 else 'các PTTg'
            L0 = {_gon(x[1]) for x in re.finditer(r'(?:PTTg|Phó Thủ tướng)(?:\s+(?:TT|Thường trực))?(?:\s+(?:CP|Chính phủ))?\s+((?:[A-ZĐÀ-Ỹ][a-zà-ỹđ]+\s+){1,3}[A-ZĐÀ-Ỹ][a-zà-ỹđ]+)', _gon(vao))}
            d = re.sub(r'((?:PTTg|Phó Thủ tướng)(?:\s?TT|\s+Thường trực)?(?:\s+(?:CP|Chính phủ))?)\s+\[Họ và tên\]', lambda x: x[1] + ' ' + next(iter(L0)) if len(L0) == 1 else 'các PTTg' if x[1].startswith('PTTg') else 'các Phó Thủ tướng Chính phủ', d)      # đề không nói phó thủ tướng nào: gửi các PTTg, không để ô trống
            d = re.sub(HO, ten_, d); ra.append(d); continue
        k_ = m and re.match(r'((?:Các\s+)?Bộ\s*:\s*)([A-ZĐÀ-Ỹ&, ]+)$', s)
        if k_:                                                                       # "TN&TG" không phải bộ nào
            BO_ = {x.replace('&', '') for x in CY.BO} | {'DTTG', 'KTNN'}; X = [x.strip() for x in k_[2].split(',') if x.strip()]; giu = [x for x in X if x.replace('&', '') in BO_]
            K_ = lambda x: next((CY.BO[y] for y in CY.BO if y.replace('&', '') == x.replace('&', '')), ''); de_ = {CY.BO[y] for y in CY.BO if (re.search(r'(?<![\wÀ-ỹ/-])B?' + re.escape(y) + r'(?![\wÀ-ỹ&])', vao) if y not in ('TP', 'CT') else re.search(r'(?<![\wÀ-ỹ/-])B' + y + r'(?![\wÀ-ỹ&])|[Bb]ộ\s+(?:trưởng\s+)?(?:[A-ZĐ&]{2,7}\s*[,+]\s*)*' + y + r'(?![\wÀ-ỹ&])(?!\s+(?:UBND|HĐND|Ủy|[' + 'A-ZĐ' + r'][a-zà-ỹ]))', vao)) or co_bo(CY.BO[y])}      # "các tỉnh, TP", "CT UBND" không phải Bộ Tư pháp, Bộ Công Thương
            for x in X:                                                              # "THÔTTT": gõ hỏng một bộ có trong yêu cầu thì sửa, không có thì bỏ
                if x in giu: continue
                import difflib; u_ = [y for y in de_ if y not in {K_(z) for z in giu} and difflib.SequenceMatcher(None, x, next(z for z in CY.BO if CY.BO[z] == y)).ratio() >= .6]
                if len(u_) == 1: giu.append(next(z for z in CY.BO if CY.BO[z] == u_[0]))
            giu = [x for x in giu if not K_(x) or K_(x) in de_]                       # bộ mà yêu cầu không nhắc: máy tự thêm
            if giu != X: bo += [x for x in X if x not in giu]; s = k_[1] + ', '.join(giu); d = ('- ' + s if len(giu) > 1 else '- Bộ ' + (K_(giu[0]) or giu[0])) + ';' if giu else ''
            if not giu: continue
        if not m or re.match(r'(?:Như|Lưu|VPCP|Văn phòng Chính phủ|Thủ tướng|TTg|PTTg)', s): ra.append(d); continue
        if '…' in s: bo.append(s); continue
        if re.match(r'(?:Các\s+)?Bộ[\s:]', s) and not re.match(r'Bộ\s+trưởng', s):
            B = [b for b in re.findall(r'(?:Bộ\s+)?(' + CY._TB + r')(?![\wÀ-ỹ])', s)]; con = re.sub(r'(?:Các\s+)?Bộ[\s:]+|(?:Bộ\s+)?(?:' + CY._TB + r')(?![\wÀ-ỹ])|[,;\s]+|và', '', s)
            if B and not con:
                giu = [b for b in dict.fromkeys(B) if co_bo(b)]; bo += ['Bộ ' + b for b in B if b not in giu]
                if len(giu) < len(set(B)): ra += [f'- {"Các Bộ: " if len(giu) > 1 else "Bộ "}{", ".join(giu)};'] if giu else []; continue
        m2 = re.match(r'(UBND|Ủy ban nhân dân)\s+(?:các\s+)?(?:tỉnh|thành phố|TP\.?)(?:,\s*(?:thành phố|TP))?\s*:?\s+(.+)$', s)
        if m2:
            T = [x.strip() for x in re.split(r',|\s+và\s+', m2[2])]
            if T and all(x in DT._TINH for x in T):
                giu = [x for x in T if x.lower() in g]; bo += [f'{m2[1]} {x}' for x in T if x not in giu]
                if len(giu) < len(T): ra += [f'- {m2[1]} {"các tỉnh: " if len(giu) > 1 else "tỉnh "}{", ".join(giu)};'] if giu else []; continue
        if re.fullmatch(r'(?:UBND|Ủy ban nhân dân)\s+(?:các\s+)?tỉnh,\s*(?:thành phố|TP\.?)(?:\s+trực thuộc\s+(?:[Tt]rung ương|TW))?', s) and not re.search(r'các tỉnh|tỉnh, (?:thành phố|tp)|địa phương|cấp tỉnh|\d\s+tỉnh|(?:hai|ba|bốn|năm) tỉnh|các ủy ban nhân dân', g): bo.append(s); continue      # đề chỉ nói một tỉnh
        if re.fullmatch(r'Ngân hàng (?:Nhà nước(?: Việt Nam)?|NN(?:\s?VN)?)', s) and not re.search(r'ngân hàng nhà nước|nhnn', g): bo.append(s); continue
        if re.match(r'(?:Ủy ban|Ban|Hội|Hiệp hội|Liên đoàn|Tổng|Tập đoàn|Viện|Trường|Đài|Báo|Cục|Trung tâm|Công ty|Tòa|Kiểm toán)\s', s) and not re.match(r'Ủy ban nhân dân|Ban (?:Bí thư|Chỉ đạo)', s) and s not in nn:      # "Ủy ban An toàn giao thông Quốc gia" trong khung, yêu cầu không nhắc
            w_ = re.sub(r'(?i)(?<![\wÀ-ỹ])(?:trung ương|tw|quốc gia|việt nam|nhà nước|của chính phủ)(?![\wÀ-ỹ])', ' ', re.sub(r'^(?:Ủy ban|Ban|Hiệp hội|Hội đồng|Hội|Liên đoàn|Tổng (?:cục|công ty|liên đoàn)|Tập đoàn|Viện|Trường|Đài|Báo|Cục|Trung tâm|Công ty|Tòa án|Kiểm toán)\s+', '', s)).lower().split(); dai_ = max((e - q for q in range(len(w_)) for e in range(q + 1, len(w_) + 1) if ' '.join(w_[q:e]) in g), default=0)
            if w_ and dai_ < 0.6 * len(w_) and not re.search(r'(?<![\wÀ-ỹ])' + ''.join(x[0] for x in s.split() if x[0].isalpha()).lower() + r'(?![\wÀ-ỹ])', g): bo.append(s); continue
        if re.match(r'Ban Tuyên giáo (?:Trung ương|TW)', s) and 'Tuyên giáo và Dân vận' in bai[:i]: bo.append(s); continue
        q_ = next((q for q in _CQ_LA if re.match(q[0], s)), None)
        if q_ and not re.search(q_[1], g): bo.append(s); continue
        ra.append(d)
    if any(re.fullmatch(r'[ \t]*-[ \t]*Các\s+[Bb]ộ(?:,\s*(?:ngành|cơ\s+quan(?:\s+(?:ngang\s+[Bb]ộ|thuộc\s+Chính\s+phủ))?))*[ \t]*[;.]?[ \t]*', d) for d in ra):      # đã gửi "Các bộ" thì không kể thêm vài bộ, trừ bộ được dặn đích danh
        r2 = []; dan_ = [x[3:].strip() for x in nn if re.fullmatch(r'Bộ\s+(?:' + CY._TB + r')', x.strip())]
        for d in ra:
            m = re.match(r'[ \t]*-[ \t]*Các\s+Bộ\s*:\s*(.+?)[ \t]*[;.]?[ \t]*$', d)
            if not m: r2.append(d); continue
            X = [x.strip() for x in re.split(r',\s+(?!Thể\s+thao)', m[1])]; giu = [x for x in X if (CY.BO.get(x) or CY.BO.get(x.replace('&', '')) or x) in dan_]
            if giu: r2.append(f'- {"Các Bộ: " if len(giu) > 1 else "Bộ "}{", ".join(giu) if len(giu) > 1 else CY.BO.get(giu[0], giu[0])};')
        ra = r2
    return bai[:i] + '\n'.join(ra), bo
