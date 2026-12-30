"""QĐ-102 · Thân bài dựng thẳng từ phiếu người soạn đã duyệt: đúng dòng, đúng thứ tự, đúng cấp, không qua các luật đoán dành cho lời giao việc viết tự do.
  than(vai, dong, loai, co_quan, phieu, mo_dau)  → các đoạn thân bài (chưa có câu kết), hoặc '' khi phiếu không đủ để dựng
  dat(bai, than, loai, trich_yeu, ket)           → thay cả phần từ sau khối đầu tới Nơi nhận bằng thân bài ấy
Chữ trong từng dòng chỉ khác phiếu ở chỗ mô hình viết lại đã qua kiểm (bam_goc) và chữ nói thường thay từng chữ (viet_lai.cau_tho)."""
import re
import dung_than as DT
_gon, _hoa, HOA = DT._gon, DT._hoa, DT.HOA
_BO_DAU = re.compile(r'^\s*(?:[-–+•*○]\s*)')
_CUT = r'(?:Xét|Căn\s+cứ|Trên\s+cơ\s+sở|Theo|Thực\s+hiện|Về|Để|Nhằm|Liên\s+quan|Sau\s+khi|Tiếp\s+theo|Qua)\s'
_VB_CUT = r'(?:Các\s+)?(?:Báo\s+cáo|Văn\s+bản|Công\s+văn|Tờ\s+trình)\s+(?:số\s|của\s)'      # "Báo cáo số … của Bộ A về việc …": thiếu vế chính, đứng trước câu dẫn thì là "Xét …"
_VE_CHINH = r',\s+[^,;]{3,140}?\s(?:đã|có|sẽ|đang|cần|phải|yêu\s+cầu|giao(?!\s+(?:thông|dịch|lưu|đất))|đề\s+nghị|kiến\s+nghị|đề\s+xuất|thông\s+báo|báo\s+cáo|ban\s+hành|chỉ\s+đạo|gửi|nhận|cho\s+biết|phản\s+ánh|hướng\s+dẫn|quyết\s+định|thống\s+nhất|đồng\s+ý|nhận\s+được|hỏi)\s'


def cau_cut(c):
    """Câu mới có phần căn cứ, mục đích, chưa có vế chính."""
    if re.match(_VB_CUT, c): return not re.search(r'(?<![\wÀ-ỹ])(?:cho\s+biết|nêu|đề\s+nghị|kiến\s+nghị|phản\s+ánh|đề\s+xuất|báo\s+cáo(?=\s+(?:về|việc|kết|tình|tiến))|xin|gửi|đã|có|cho\s+thấy|trình|là|yêu\s+cầu|được)(?![\wÀ-ỹ])', c[8:]) and len(c) < 500
    return bool(re.match(_CUT, c)) and len(c) < 700 and not c.rstrip().endswith(':') and not re.search(_VE_CHINH, re.sub(r'\([^()]*\)', '', c))


def _tach_cau(p): return re.split(r'(?<=[\wÀ-ỹ)”"…])(?<!\s[A-ZĐ])\.\s+(?=[' + HOA + r'])', p.rstrip(' .'))


def ten_co_quan(cq):
    """Tên cơ quan đứng làm chủ ngữ: "UBND tỉnh Thái Bình" → "Ủy ban nhân dân tỉnh"."""
    cq = re.sub(r'^UBND', 'Ủy ban nhân dân', _gon(cq)); m = re.match(r'(Ủy ban nhân dân (?:tỉnh|thành phố|xã|phường|huyện|quận|đặc khu))(?:\s|$)', cq); return m[1] if m else re.split(r'\s+(?:năm\s+\d{4}|theo\s+)', cq)[0]


def muc(viec, loai):
    """[(cấp, chữ)] → [{'t', 'con': [chữ, chữ\\x01chữ cấp ba …]}]"""
    N = []
    for c, t in viec:
        if c == 2 and N and N[-1]['con']: N[-1]['con'][-1] += '\x01' + t
        elif c and N: N[-1]['con'].append(t)
        else: N.append({'t': t, 'con': [], 'mo': t.endswith(':'), 'cap': 1})
    for n in N:
        if n['con'] and not n['t'].rstrip().endswith(':'): n['t'] = n['t'].rstrip(' .;') + ':'
        if len(n['con']) > 1 and re.match(r'(?:Thứ\s+nhất|Một\s+là)\s*,', n['con'][0]): n['con'] = [_hoa(re.sub(r'^(?:Thứ\s+(?:nhất|hai|ba|tư|năm|sáu|bảy)|(?:Một|Hai|Ba|Bốn|Năm|Sáu)\s+là)\s*,\s*', '', c)) for c in n['con']]
        g = re.search(DT._CQ + r'\s[^,(:]{2,60}', n['t']) if n['con'] else None      # đề mục "Bộ A:" thì từng việc không nhắc lại "Bộ A"
        if g: n['con'] = [_hoa(re.sub('^' + re.escape(g[0].strip()) + r'\s+(?=[^\W\d_A-ZĐ])', '', c)) if not re.match(re.escape(g[0].strip()) + r'\s+(?:và|,)', c) else c for c in n['con']]
    return DT.gom_y(N)


def viet_muc(N, loai):
    chu = 'abcdđeghiklmnopqrstuvxy'
    def cau3(c):
        D = [x for x in c.split('\x01') if x.strip()]; return DT._cau(c) if len(D) < 2 else _hoa(D[0]).rstrip(' .:;') + ':' + ''.join('\n\n- ' + DT._cau(x) for x in D[1:])
    def doan(n, so):
        p = f'{so}. ' if so else ''
        if not n['con']: return p + DT._cau(n['t'])
        if len(n['con']) == 1 and '\x01' not in n['con'][0]:                         # một ý con thì không gạch đầu dòng riêng
            c = DT._cau(n['con'][0]); t = _hoa(n['t']).rstrip(' .:;')
            return p + (t + ': ' + (c[:1].lower() + c[1:] if DT.re.match(DT._DONG, _hoa(c)) else c) if n.get('mo') else t + '. ' + c)
        return p + _hoa(n['t']).rstrip(' :') + ':\n\n' + '\n\n'.join((f'{chu[k]}) ' if so and 1 < len(n['con']) <= len(chu) else '- ') + cau3(c) for k, c in enumerate(n['con']))
    cq = {m[0] for n in N if (m := re.match(r'(?:Giao\s+|Yêu\s+cầu\s+|Đề\s+nghị\s+)?' + DT._CQ + r'\s\S+(?:\s\S+)?', n['t']))}
    so = len(N) >= 3 or len(N) == 2 and (len(cq) == 2 or any(n['con'] for n in N) or loai in ('Công điện', 'Thông báo'))
    return [doan(n, k if so else 0) for k, n in enumerate(N, 1)]


def bo_deu(t):
    """"Các Bộ Xây dựng, Bộ Tài chính, Tư pháp …" → "Bộ Xây dựng, Bộ Tài chính, Bộ Tư pháp …": chữ "Bộ" ghi đều, không ghi cả "Các Bộ" lẫn "Bộ"."""
    import chuan_yeu_cau as CY
    m_ = r'(?:Bộ\s+)?(?:' + CY._TB + r')(?![\wÀ-ỹ])'
    def f(m):
        L = re.findall(r'(?:Bộ\s+)?(' + CY._TB + r')(?![\wÀ-ỹ])', m[2]); return m[0] if not re.search(r',\s+Bộ\s', m[2]) else re.sub(r'(?:Bộ\s+)?((?:' + CY._TB + r'))(?![\wÀ-ỹ])', r'Bộ \1', m[2])
    return re.sub(r'(?<![\wÀ-ỹ])([Cc]ác\s+)?(Bộ\s+(?:' + CY._TB + r')(?:(?:,|\s+và)\s+' + m_ + r')+)', f, t)


def gui_cap_tren(gui, co_quan):
    """Nơi gửi có cấp trên của cơ quan ban hành: báo cáo, đề nghị chứ không phải "có ý kiến như sau"."""
    g = gui or ''; xa = re.search(r'(?:nhân dân|UBND)\s+(?:xã|phường|thị trấn|đặc khu|huyện|quận)', co_quan); so = co_quan.startswith('Sở')
    return bool(re.search(r'Thủ tướng|Chính phủ|Quốc hội|(?<![\wÀ-ỹ])Bộ\s+[A-ZĐ]|Trung ương Đảng', g) and not re.match(r'Bộ\s', co_quan) or (xa or so) and re.search(r'(?:Ủy ban nhân dân|UBND|Chủ tịch)\s+(?:nhân dân\s+)?(?:tỉnh|thành phố)', g) or xa and re.search(r'(?<![\wÀ-ỹ])Sở\s+[A-ZĐ]', g))


def than(vai, dong, loai, co_quan, trich_yeu='', mo_dau='', len_tren=False):
    D = [bo_deu(_BO_DAU.sub('', d).strip()) for d in dong]
    if len(vai) != len(D) or loai not in ('Công văn', 'Thông báo', 'Công điện'): return ''
    nen = [d for (v, _), d in zip(vai, D) if v == 'nen' and d]; dan = next((d for (v, _), d in zip(vai, D) if v == 'dan' and d), ''); viec = [(c, d) for (v, c), d in zip(vai, D) if v == 'viec' and d]
    mo_ta = False; ti = set(re.findall(r'[\wÀ-ỹ]+', _gon(trich_yeu).lower())); giong = lambda d: (w := set(re.findall(r'[\wÀ-ỹ]+', d.lower()))) and len(w & ti) >= .85 * len(w) and len(w & ti) >= .8 * len(ti)
    if len(viec) > 1 and viec[1][0] == 0 and giong(viec[0][1]): viec = viec[1:]          # dòng đầu chỉ chép lại trích yếu
    if not viec: return ''
    vai_nen = [c for (v, c), d in zip(vai, D) if v == 'nen' and d and (not giong(d) or re.match(r'(?:Căn\s+cứ|Xét|Thực\s+hiện|Theo)\s', d))]; nen = [x for x in nen if not giong(x) or re.match(r'(?:Căn\s+cứ|Xét|Thực\s+hiện|Theo)\s', x)]
    if loai == 'Công văn' and not dan and nen and not mo_dau and not len_tren and sum(c == 0 for c, _ in viec) >= 2 and re.match(r'(?:Ủy ban nhân dân|UBND|Sở|Văn phòng)\s', co_quan) and any(re.match(r'(?:(?:Giao|Đề nghị|Yêu cầu)\s+)?(?:Các\s+)?(?:Sở|Ủy ban|UBND|Công an|Phòng|Trưởng|Ban|Trạm|Bộ|Thủ trưởng|Tỉnh đoàn|Công ty|Đơn vị)', x, re.I) for c, x in viec if c == 0): dan = ten_co_quan(co_quan) + ' có ý kiến như sau'      # bối cảnh rồi vào thẳng mục 1 thì thiếu câu dẫn
    k_ = [i for i, x in enumerate(nen) if cau_cut(x)]
    if len(k_) == 1 and k_[0] < len(nen) - 1 and not any(vai_nen) and not any(x.endswith(':') for x in nen) and dan: i = k_[0]; nen = nen[:i] + nen[i + 1:] + [nen[i]]; vai_nen = [0] * len(nen)      # "Căn cứ văn bản số …" chưa thành câu: đưa xuống sát câu dẫn để nối
    P = []; cc = sum(bool(re.match(r'(?:Căn\s+cứ|Thực\s+hiện|Theo)\s', x)) for x in nen) >= 2      # nhiều căn cứ: mỗi căn cứ một dòng
    for i, x in enumerate(nen):                                                      # hai ba câu bối cảnh ngắn thì chung một đoạn
        if cc and re.match(r'(?:Căn\s+cứ|Thực\s+hiện|Theo)\s', x): P.append(x.rstrip(' .;,') + (';' if i + 1 < len(nen) else '.')); continue
        if P and P[-1].endswith(':') and vai_nen[i]: P[-1] += ' ' + DT._cau(x); continue      # "Theo tin của … về bão X:" rồi các ý con
        if P and not P[-1].endswith(';') and not x.endswith(':') and len(P[-1]) + len(x) <= 700: P[-1] = DT._cau(P[-1]) + ' ' + DT._cau(x)
        else: P.append(x if x.endswith(':') else DT._cau(x))
    if mo_dau:
        A = mo_dau.split('\n\n'); P = [A[0]] + P + A[1:]
    elif loai == 'Thông báo':
        kl = re.match(r'(?:Thông\s+báo\s+)?(?:ý\s+kiến\s+)?kết\s+luận\s+của\s+(.+?),?\s+(?:tại|về)\s', _gon(trich_yeu), re.I)
        mo_ta = not (dan or kl)
        if dan or kl: P.append((dan or kl[1] + ' kết luận như sau').rstrip(' .:') + ':')
        elif not re.search(r'thông\s+báo', viec[0][1][:160], re.I) and not any(re.search(r'(?<![\wÀ-ỹ])thông\s+báo\s', x) for x in nen): P.append(ten_co_quan(co_quan) + ' thông báo ' + (t := re.sub(r'^(?:V/v|Về\s+việc|Thông\s+báo)\s+', '', _gon(trich_yeu)).strip(' .'))[:1].lower() + t[1:] + ' như sau:')
    else:
        san = dan.rstrip(' .:'); san = re.sub(r'((?:Phó\s+)?Thủ\s+tướng(?:\s+Thường\s+trực)?)(?!\s+(?:Chính|Thường))(?=\s+(?:…|[' + HOA + r']))', r'\1 Chính phủ', san, count=1) if san else ''
        if san and not re.search(r'(?:như\s+sau|\ssau(?:\s+đây)?|cụ\s+thể|yêu\s+cầu|chỉ\s+đạo|giao|đề\s+nghị)$', san): san += ' như sau'
        C = _tach_cau(P[-1]) if P and not P[-1].endswith(':') else []; cut = C and cau_cut(C[-1])
        if not san: san = 'Thủ tướng Chính phủ yêu cầu' if 'Thủ tướng' in co_quan and loai == 'Công điện' else ten_co_quan(co_quan) + (' báo cáo như sau' if len_tren else ' có ý kiến như sau') if cut else ''
        if cut and san:
            v = C.pop().rstrip(' .;'); v = 'Xét ' + (v if v.startswith('Các ') is False else v[:1].lower() + v[1:]) if re.match(_VB_CUT, v) else v; P[-1:] = [DT._cau('. '.join(C))] if C else []
            san = re.sub(r'^Về\s+việc\s+này\s*,\s*', '', san); P.append(f'{v}, {san}:')
        elif san: P.append(('Về việc này, ' if P and re.match(r'(?:Phó\s+)?Thủ\s+tướng|(?:Phó\s+)?Chủ\s+tịch|(?:Phó\s+)?Giám\s+đốc|Ủy\s+ban|Bộ\s+trưởng|Thường\s+trực|Lãnh\s+đạo', san) and not (loai == 'Công điện' and san.endswith('yêu cầu')) else '') + san + ':')
    N = muc(viec, loai)
    if loai == 'Thông báo' and mo_ta and len(N) == 2 and not any(n['con'] for n in N): return '\n\n'.join(P + [DT._cau(n['t']) for n in N])      # thông báo thường, hai câu: không đánh số
    return '\n\n'.join(P + viet_muc(N, loai))


def ten_gon(x):
    """"Bộ trưởng Bộ A Nguyễn Văn B", "Công ty C (địa chỉ …)" → tên cơ quan, để nhắc ở câu kết và so với nơi nhận."""
    import chuan_yeu_cau as CY
    x = re.sub(r'\s*\([^()]*\)', '', re.sub(r'^(?:Đồng\s+chí\s+)?(?:Bộ\s+trưởng|Chủ\s+tịch)\s+(?=Bộ|Ủy\s+ban)', '', x)).strip(); m = re.match(r'Bộ\s+(?:' + CY._TB + r')(?=\s+[' + HOA + r'][\wÀ-ỹ]+\s+[' + HOA + '])', x); return m[0] if m else x


def cau_ket(loai, co_quan, gui):
    """Câu kết theo mẫu của Văn phòng Chính phủ khi phiếu để trống: chỉ nhắc nơi đã ghi ở "Kính gửi"."""
    if not re.match(r'Văn\s+phòng\s+Chính\s+phủ', co_quan) or loai not in ('Công văn', 'Thông báo'): return ''
    L = list(dict.fromkeys(ten_gon(x) for x in tach_noi(gui) if not re.match(r'đồng\s+kính', x, re.I))) if loai == 'Công văn' else []
    if L and (len(L) > 3 or any('…' in x or ':' in x or x.startswith(('Bộ trưởng', 'Chủ tịch')) for x in L)): L = ['các cơ quan nêu trên']
    return 'Văn phòng Chính phủ thông báo để ' + (', '.join(x if re.match(r'(?:Bộ|Ủy|Ngân|Công|Tập|Tổng|Thanh|Hội|Hiệp|các|Thành|Tỉnh|Đài|Văn|Tòa|Viện|Liên|Phòng|Ban|Kiểm)', x) else x[:1].lower() + x[1:] for x in L) + ('' if L == ['các cơ quan nêu trên'] else ' và các cơ quan liên quan') if L else 'các bộ, cơ quan liên quan') + ' biết, thực hiện.'


def dat(bai, th, loai, trich_yeu, ket=''):
    """Giữ khối đầu (quốc hiệu, số, trích yếu, nơi gửi), câu kết và phần từ Nơi nhận trở xuống; thay toàn bộ phần giữa."""
    v = list(DT.NN.finditer(bai)); v = v[-1] if v else None
    if not v or not th: return bai, False
    dau = bai[:v.start()]
    if loai == 'Thông báo':
        t = re.search(r'(?m)^[ \t]*THÔNG[ \t]+BÁO[ \t]*\n', dau); m = re.search(r'\s+'.join(re.escape(w) for w in _gon(trich_yeu).split()[-4:]), dau[t.end():] if t else dau); a = dau.find('\n\n', (t.end() if t else 0) + (m.end() if m else 0)) if t else -1
    else:
        k = re.search(r'(?m)^[ \t]*(?:Kính\s+gửi[^\n]*|[^\n]{0,170}\sđiện\s*:[^\n]*)(?:\n[ \t]*[-+•][^\n]*)*', dau); a = k.end() if k else -1
    if a < 0 and loai == 'Công điện' and (t_ := re.search(r'(?m)^[ \t]*CÔNG[ \t]+ĐIỆN[ \t]*\n', dau)): a = dau.find('\n\n', t_.end())      # dòng "… điện: …" đã rơi mất ở khâu trước: neo vào dưới tên công điện, khung sẽ dựng lại dòng ấy
    if a < 0: return bai, False
    ket = _gon(ket); het = lambda x: x.rstrip(' .;:/\n') + './.'; th = th.rstrip() if ket else het(th)
    return dau[:a].rstrip() + '\n\n' + th + ('\n\n' + het(ket) if ket else '') + '\n\n' + bai[v.start():], True


# ---------- khung văn bản: phần đầu, nơi gửi, nơi nhận, khối ký dựng từ ô đã nhập và phiếu đã duyệt (mẫu Phụ lục I Nghị định 30/2020/NĐ-CP)
_DAU_CQ = r'(?:Bộ|Sở|Ủy\s+ban|UBND|Cục|Chi\s+cục|Tổng|Ban|Văn\s+phòng|Ngân\s+hàng|Tập\s+đoàn|Công\s+ty|Công\s+an|Chủ\s+tịch|Bộ\s+trưởng|Thống\s+đốc|Tổng\s+Thanh\s+tra|Giám\s+đốc|Thành\s+ủy|Tỉnh\s+ủy|Bí\s+thư|Thanh\s+tra|Hiệp\s+hội|Hội|Liên\s+đoàn|Đài|Báo|Các|Viện|Trường|Tòa|Quân\s+khu|Phòng|Trung\s+tâm|Thông\s+tấn|Kho\s+bạc|Người|Ông|Bà)\s'


def tach_noi(gui):
    """Ô "Gửi ai" → từng nơi. Dấu chấm phẩy là chỗ tách chắc chắn; dấu phẩy chỉ tách khi hai bên đều là tên cơ quan đủ nghĩa."""
    s = re.sub(r'^Kính\s+gửi\s*:\s*', '', _gon(gui)).strip(' .;,'); L = [x.strip(' .,') for x in s.split(';') if x.strip(' .,')]; ra = []
    for x in L:
        P = re.split(r',\s+(?=' + _DAU_CQ + r')', x); nay = [P[0]]
        for p in P[1:]:
            t = nay[-1]
            if len(t.split()) <= 2 and not re.search(r'\s[' + HOA + ']', t) or re.fullmatch(r'(?:Phó\s+)?(?:Chủ\s+tịch|Tổng\s+Giám\s+đốc|Giám\s+đốc|Bí\s+thư)(?:\s+Hội\s+đồng\s+(?:thành\s+viên|quản\s+trị|nhân\s+dân))?', t) or re.match(r'(?:Bí\s+thư|Các|các|Bộ\s+trưởng\s+các)\s', t) and not re.search(r'\s(?:tỉnh|thành\s+phố)\s+[' + HOA + ']', t) or t.count('(') > t.count(')') or ':' in t and not re.match(r'(?:Chủ\s+tịch|Ủy\s+ban|UBND|Bộ\s+trưởng|Bộ\s)', p): nay[-1] = t + ', ' + p
            else: nay.append(p)
        ra += nay
    return [_hoa(re.sub(r'^UBND(?=\s)', 'Ủy ban nhân dân', x)) for x in ra]


def khoi_gui(gui, loai, co_quan):
    L = tach_noi(gui); dong = [re.sub(r'^Đồng\s+kính\s+gửi\s*:?\s*', '', x, flags=re.I) for x in L if re.match(r'đồng\s+kính\s+gửi', x, re.I)]; L = [x for x in L if not re.match(r'đồng\s+kính\s+gửi', x, re.I)]
    if not L: return ''
    dau = 'Kính gửi:' if loai != 'Công điện' else ('THỦ TƯỚNG CHÍNH PHỦ' if 'Thủ tướng' in co_quan else ten_co_quan(co_quan).upper()) + ' điện:'
    return dau + (' ' + L[0] + ('' if L[0].endswith('…') else '.') if len(L) == 1 else '\n' + ';\n'.join('- ' + x for x in L) + ('' if L[-1].endswith('…') else '.')) + (('\nĐồng kính gửi: ' + '; '.join(_hoa(x) for x in dong) + '.') if dong else '')


def chuc_ky(chuc, ten=''):
    """Chữ người soạn gõ ở ô chức vụ → các dòng của khối ký. "Phó …" luôn là ký thay cấp trưởng; "thường trực", "phụ trách" không ghi (Phụ lục I, mục II.7)."""
    import phieu as F
    c = _gon(chuc).strip(' ./'); c = re.sub(r'(?<![\wÀ-ỹ])(' + '|'.join(sorted(F.CHUC, key=len, reverse=True)) + r')(?![\wÀ-ỹ])', lambda m: F.CHUC[m[1]], c); c = re.sub(r'\bUBND\b', 'Ủy ban nhân dân', c); c = re.sub(r'(?:^|(?<=[,/]\s)|(?<=/))(thừa\s+lệnh|ký\s+thay|thay\s+mặt|thừa\s+ủy\s+quyền|quyền)\s+(?=[' + HOA + '])', lambda m: {'thừa lệnh': 'TL. ', 'ký thay': 'KT. ', 'thay mặt': 'TM. ', 'thừa ủy quyền': 'TUQ. ', 'quyền': 'Q. '}[re.sub(r'\s+', ' ', m[1].lower())], c, flags=re.I); ho = ten or '[Họ và tên]'
    if not c: return ''
    c = re.sub(r'^(TM\.\s[^,/]+),\s+(?=Chủ\s+tịch)', r'\1 / ', c)
    P = [x.strip(' .,') for x in re.split(r'\s*[/\n]\s*|,\s+(?=(?:KT|TL|TUQ|TM)\.|Phó\s|Giám\s+đốc\s)|\s+[–-]\s+(?=(?:Phó|Thứ|KT|TL|TUQ)\b)', c) if x.strip(' .,')]
    if len(P) > 1 and (g := re.fullmatch(r'((?:TL|TUQ)\.\s.+)', P[0])) and re.match(r'Phó\s', P[-1]) and not any(x.startswith('KT.') for x in P): P = [P[0], *P[1:-1], 'KT. ' + _hoa(P[-1][4:]), P[-1]]      # Phó Chánh Văn phòng ký thừa lệnh Chủ tịch
    if len(P) == 1 and (g := re.match(r'((?:TM|KT|TL|TUQ|Q)\.\s*.+?),\s*((?:Phó|Thứ|KT|TL|TUQ|Chánh|Vụ|Cục|Trưởng|Giám)\s?.*)$', P[0], re.I)): P = [g[1], g[2]]
    P = [re.sub(r'\s+(?:thường\s+trực|phụ\s+trách|điều\s+hành)$', '', x if x.startswith('TM.') else re.sub(r'\s+(?:Chính\s+phủ|Ủy\s+ban\s+nhân\s+dân.*|UBND.*)$', '', x), flags=re.I) for x in P]
    truong = lambda p: 'Bộ trưởng, Chủ nhiệm' if re.fullmatch(r'Phó\s+Chủ\s+nhiệm', p, re.I) else 'Bộ trưởng' if re.fullmatch(r'Thứ\s+trưởng', p, re.I) else _hoa(re.sub(r'^Phó\s+', '', p, flags=re.I)) if re.match(r'Phó\s', p, re.I) else ''
    pho = lambda t: 'Phó Chủ nhiệm' if re.search(r'Chủ\s+nhiệm$', t, re.I) else 'Thứ trưởng' if re.fullmatch(r'Bộ\s+trưởng', t, re.I) else 'Phó ' + t
    kt = next((x for x in P if re.match(r'KT\.', x, re.I)), ''); cuoi = P[-1]
    if kt and cuoi == kt: P.append(pho(re.sub(r'^KT\.\s*', '', kt, flags=re.I)))
    elif not kt and truong(cuoi) and not re.match(r'(?:TL|TUQ)\.', P[0], re.I): P.insert(len(P) - 1, 'KT. ' + truong(cuoi))
    return '\n'.join(x.upper() for x in P) + '\n\n' + ho


def _dong_vpcp(L):
    """Các dòng "Văn phòng Chính phủ: …" → một dòng VPCP theo cách ghi quen dùng."""
    vu, khac = [], []
    for x in (y for x in L for y in re.split(r'\s*;\s*', x) if y.strip()):
        t = re.sub(r'^(?:Văn\s+phòng\s+Chính\s+phủ|VPCP)\s*:\s*', '', x).strip(' .;')
        for a, b in ((r'Bộ\s+trưởng,\s+Chủ\s+nhiệm', 'BTCN'), (r'(?:các\s+)?Phó\s+Chủ\s+nhiệm(?=$|,|;)', 'các PCN'), (r'Phó\s+Chủ\s+nhiệm', 'PCN'), (r'(?:các\s+)?trợ\s+lý,\s+thư\s+ký\s+(?:của\s+)?Thủ\s+tướng\s+Chính\s+phủ\s+và\s+các\s+Phó\s+Thủ\s+tướng\s+Chính\s+phủ', 'Trợ lý, Thư ký TTg và các PTTg'), (r'(?:các\s+)?trợ\s+lý\s+(?:của\s+)?Thủ\s+tướng(?:\s+Chính\s+phủ)?', 'Trợ lý TTg'), (r'Tổng\s+Giám\s+đốc\s+Cổng\s+Thông\s+tin\s+điện\s+tử(?:\s+Chính\s+phủ)?', 'TGĐ Cổng TTĐT'), (r'Cổng\s+Thông\s+tin\s+điện\s+tử(?:\s+Chính\s+phủ)?', 'Cổng TTĐT')): t = re.sub(a, b, t, flags=re.I)
        g = re.match(r'(?:các\s+)?(vụ(?:,\s*cục)?)\s*:?\s*(.*)$', t, re.I)
        if g: vu.append((re.sub(r'cục', 'Cục', 'Vụ' + g[1][2:]), g[2]))
        elif t and t not in khac: khac.append(t)
    ten = list(dict.fromkeys(re.sub(r'^(?:các\s+)?[Vv]ụ\s*:?\s+', '', n.strip()) for _, x in vu for n in x.split(',') if n.strip())); khac = khac or ['BTCN', 'các PCN', 'Trợ lý TTg', 'TGĐ Cổng TTĐT'] if vu else khac; loai_ = 'Vụ, Cục' if any('Cục' in a for a, _ in vu) else 'Vụ'
    if vu: khac.append(f'Vụ {ten[0]}' if len(ten) == 1 and re.fullmatch(r'[A-ZĐ&]+', ten[0]) and loai_ == 'Vụ' else f'các {loai_} ' + ', '.join(ten) if ten and ten[0].startswith('liên quan') else f'các {loai_}' + (': ' + ', '.join(ten) if ten else ''))
    return 'VPCP: ' + ', '.join(khac) if khac else ''


_SO = 'Nông nghiệp và Phát triển nông thôn|Nông nghiệp và Môi trường|Tài nguyên và Môi trường|Lao động - Thương binh và Xã hội|Văn hóa, Thể thao và Du lịch|Thông tin và Truyền thông|Kế hoạch và Đầu tư|Khoa học và Công nghệ|Giáo dục và Đào tạo|Dân tộc và Tôn giáo|Quy hoạch - Kiến trúc|Giao thông vận tải|Văn hóa và Thể thao|Công Thương|Tài chính|Xây dựng|Ngoại vụ|Du lịch|Nội vụ|Tư pháp|Y tế'.split('|')
def noi_tu_bai_tinh(than_):
    """Như noi_tu_bai, cho thông báo của Ủy ban nhân dân: các sở, công an, quân sự, ban quản lý, ủy ban cấp dưới có tên trong bài."""
    t = re.sub(r'\s+', ' ', than_ or ''); RI = r'[' + HOA + r']\w*(?:\s+[' + HOA + r']\w*){0,3}'; ra = []
    mau = '|'.join([r'Sở (?:' + '|'.join(re.escape(x) for x in _SO) + r')', r'Công an (?:tỉnh|thành phố)', r'Bộ Chỉ huy Quân sự tỉnh', r'Thanh tra tỉnh', r'Văn phòng (?:UBND|Ủy ban nhân dân) tỉnh', r'(?:UBND|Ủy ban nhân dân) các (?:xã, phường|huyện, thành phố|huyện, thị xã, thành phố|phường, xã|xã, phường, thị trấn)', r'(?:UBND|Ủy ban nhân dân) (?:huyện|quận|thị xã|thành phố|xã|phường|thị trấn) ' + RI])
    for m in re.finditer(r'(?<![\wÀ-ỹ])(?:' + mau + r')(?![\wÀ-ỹ])', t):
        x = re.sub(r'^UBND', 'Ủy ban nhân dân', m[0].replace('Văn phòng UBND', 'Văn phòng Ủy ban nhân dân'))
        if x not in ra: ra.append(x)
    S = [x[3:] for x in ra if x.startswith('Sở ')]
    return (['Các Sở: ' + ', '.join(S)] if len(S) >= 2 else ['Sở ' + x for x in S]) + [x for x in ra if not x.startswith(('Sở ', 'Ủy ban'))] + [x for x in ra if x.startswith('Ủy ban')]


def noi_tu_bai(than_):
    """Thông báo kết luận mà phiếu không ghi nơi nhận: lấy đúng các cơ quan có tên trong bài (cơ quan được giao việc phải nhận được văn bản), theo thứ tự xuất hiện. Không thêm nơi nào bài không nhắc."""
    import chuan_yeu_cau as CY
    bo = sorted(set(CY.BO.values()), key=len, reverse=True); RI = r'[' + HOA + r']\w*(?:\s+[' + HOA + r']\w*){0,3}'
    t = re.sub(r'\s+', ' ', than_ or ''); mau = '|'.join([r'Bộ (?:' + '|'.join(re.escape(x) for x in bo) + r')', r'Ngân hàng Nhà nước(?: Việt Nam)?', r'Thanh tra Chính phủ', r'Bảo hiểm xã hội Việt Nam', r'Ủy ban Dân tộc', r'(?:Ủy ban nhân dân|UBND) (?:tỉnh|thành phố) (?:Hồ Chí Minh|Bà Rịa - Vũng Tàu|Thừa Thiên Huế|' + RI + r')',
        r'(?:Tập đoàn|Tổng công ty) ' + RI + r'(?:\s+(?:lực|không|khí|sắt|hàng|và|bay|sản|tử|thông|cảng|quản|lý|nhà|nước|tư|phát|triển|đường|cao|tốc|[' + HOA + r']\w*)){0,8}(?<=Việt Nam)', r'Ủy ban nhân dân (?:các )?tỉnh, thành phố trực thuộc Trung ương', r'Ủy ban nhân dân các tỉnh, thành phố trực thuộc Trung ương'])
    ra = []
    for m in re.finditer(r'(?<![\wÀ-ỹ])(?:' + mau + r')(?![\wÀ-ỹ])', t):
        x = re.sub(r'^UBND', 'Ủy ban nhân dân', m[0]); x = 'Ngân hàng Nhà nước Việt Nam' if x.startswith('Ngân hàng Nhà nước') else re.sub(r'^Ủy ban nhân dân (?:các )?tỉnh, thành', 'Ủy ban nhân dân các tỉnh, thành', x)
        if x not in ra: ra.append(x)
    return [x for x in ra if x.startswith('Bộ ')] + [x for x in ra if not x.startswith(('Bộ ', 'Ủy ban nhân dân'))] + [x for x in ra if x.startswith('Ủy ban nhân dân')]


def noi_nhan(nhan, loai, co_quan, so_ky_hieu, cu=(), gui='', bai=''):
    """nhan: các dòng người soạn đã duyệt. cu: các dòng đang có ở bản nháp, chỉ lấy lại phần khuôn mẫu (gửi Thủ tướng, dòng VPCP, dòng Lưu) khi người soạn không ghi."""
    sach = lambda x: re.sub(r'\s*\(để\s+b/c\)(?=\s*\(để)|(?<=\))\s*\(để\s+b/c\)', '', _gon(x).strip(' .;,-')); U = [x for x in dict.fromkeys(sach(x) for x in nhan) if x]; C = [sach(x) for x in cu]; C = [x for x in C if x]
    cp = bool(re.match(r'(?:Văn\s+phòng\s+Chính\s+phủ|Thủ\s+tướng|Chính\s+phủ)', co_quan)); vp = lambda x: cp and bool(re.match(r'(?:VPCP|Văn\s+phòng\s+Chính\s+phủ)\s*(?::|$)', x) or cp and re.match(r'(?:các\s+)?(?:Vụ|Cục)(?:\s*:|\s+)\s*[A-ZĐ]{2,}|BTCN|(?:các\s+)?PCN|Trợ\s+lý|TGĐ\s+Cổng|Cổng\s+TTĐT', x, re.I)); luu = lambda x: x.startswith('Lưu'); tt = lambda x: bool(re.match(r'(?:Các\s+|các\s+)?(?:Phó\s+)?(?:Thủ\s+tướng|TTg|PTTg)', x)); nhu = lambda x: bool(re.match(r'Như\s+(?:trên|kính\s+gửi)', x))
    import chuan_yeu_cau as CY; TAT = {k.replace('&', ''): v for k, v in CY.BO.items()}; C = [m[1] + ', '.join(TAT.get(y.strip().replace('&', ''), y.strip()) for y in m[2].split(',')) if (m := re.fullmatch(r'((?:Các\s+)?Bộ:?\s+)([A-ZĐ&]{2,7}(?:,\s*[A-ZĐ&]{2,7})*)', x)) else x for x in C]
    ra = [] if loai == 'Thông báo' else [next((x for x in U if nhu(x)), 'Như trên')]
    T = [x for x in U if tt(x)] or (['Thủ tướng Chính phủ', 'Các Phó Thủ tướng Chính phủ'] if cp else []); bc = lambda x: re.sub(r'\s*\(để\s+(?:báo\s+cáo|b/c)\)', '', x); du = lambda x: re.sub(r'(?<![\wÀ-ỹ])TTg(?:\s?CP)?(?![\wÀ-ỹ])', 'Thủ tướng Chính phủ', re.sub(r'(?<![\wÀ-ỹ])PTTg(?:\s?CP)?(?![\wÀ-ỹ])', 'Phó Thủ tướng Chính phủ', x)); T = [re.sub(r'^((?:Các\s+)?(?:Phó\s+)?Thủ\s+tướng)(?:\s+CP)?(?!\s+(?:Chính|CP))', r'\1 Chính phủ', _hoa(du(y))) for x in T for y in re.split(r',\s+(?=(?:các\s+)?(?:Phó|PTTg))', bc(x))]
    T = sorted(dict.fromkeys(re.sub(r'\s+', ' ', x) for x in T), key=lambda x: bool(re.match(r'(?:Các\s+)?Phó', x))); ra += [x + ('' if re.match(r'Thủ\s+tướng', co_quan) else ' (để b/c)') for x in T]
    giua = [x for x in (U if any(not (nhu(x) or tt(x) or vp(x) or luu(x)) for x in U) else (noi_tu_bai(bai) if cp and loai == 'Thông báo' and bai else noi_tu_bai_tinh(bai) if loai == 'Thông báo' and bai and re.match(r'(?:Chủ tịch\s+)?(?:Ủy ban nhân dân|UBND|Văn phòng UBND|Văn phòng Ủy ban)', co_quan) else C)) if not (nhu(x) or tt(x) or vp(x) or luu(x))]; i = 0
    G = {ten_gon(x) for x in tach_noi(gui)} if loai != 'Thông báo' else set(); giua = [x for x in giua if x not in G]      # đã ở "Kính gửi" thì "Như trên" là đủ
    while i < len(giua):                                                             # các dòng "Bộ A", "Bộ B" liền nhau gộp thành một dòng
        j = i; bo = lambda x: re.fullmatch(r'Bộ\s+[' + HOA + r'][^():]*', x) and not x.startswith('Bộ trưởng')
        while j < len(giua) and bo(giua[j]): j += 1
        if j - i >= 2: ra.append('Các Bộ: ' + ', '.join(x[3:] for x in giua[i:j])); i = j
        else:                                                                        # ba tỉnh trở lên liền nhau: gộp "Ủy ban nhân dân các tỉnh: A, B, C"
            j = i; T3 = []
            while j < len(giua) and (m := re.fullmatch(r'(?:Ủy\s+ban\s+nhân\s+dân|UBND)\s+tỉnh\s+([' + HOA + r'][^,:();]*)', giua[j])): T3.append(m[1]); j += 1
            if len(T3) >= 3: ra.append('Ủy ban nhân dân các tỉnh: ' + ', '.join(T3)); i = j
            else: ra.append(giua[i]); i += 1
    V = [x for x in U if vp(x)]
    if V: ra.append(_dong_vpcp(V))
    elif cp: ra.append('VPCP: BTCN, các PCN, Trợ lý TTg, TGĐ Cổng TTĐT, các Vụ liên quan')
    dv = re.search(r'/(?:VPCP|TTg|UBND|CP|[A-ZĐ]+)-([A-ZĐ][A-ZĐ&.]*)$', so_ky_hieu or ''); dv = dv[1] if dv and dv[1] not in ('VPCP', 'TTg', 'UBND') and not re.search(r'/(?:TB|CĐ|KH|BC|QĐ|CT|TTr|KL|HD|GM)-', so_ky_hieu or '') else ''; ra.append(next((x for x in U if luu(x)), '') or ('Lưu: VT, ' + dv if dv else re.sub(r'\s*\(\w{1,3}\)$', '', next((x for x in reversed(C) if luu(x)), 'Lưu: VT'))))
    ra = [x for x in dict.fromkeys(ra) if x]; return 'Nơi nhận:\n' + ';\n'.join('- ' + x for x in ra) + '.'


def dau_van_ban(bai, co_quan, so_ky_hieu, ngay):
    """Quốc hiệu, tên cơ quan, số, địa danh và ngày. Cơ quan chủ quản và địa danh lấy từ bản nháp khi hợp lệ, không thì suy từ tên cơ quan."""
    import loi
    pd = loi.tach_phan_dau(bai.lstrip('\n')) or {}; cq = re.sub(r'^UBND(?=\s)', 'Ủy ban nhân dân', re.split(r'\s+(?:năm\s+\d{4}|theo\s+)', _gon(co_quan))[0]); C = [x for x in pd.get('co_quan') or [] if x.isupper()]
    tinh = re.search(r'(?:tỉnh|thành\s+phố|Thành\s+phố)\s+([' + HOA + r']\w*(?:\s+-?\s*[' + HOA + r']\w*)*)', cq); L = []
    mau = r'(?:UBND|ỦY\s+BAN\s+NHÂN\s+DÂN)\s+(?:TỈNH|THÀNH\s+PHỐ|TP\.?)\s' if cq.startswith('Sở ') else r'TỔNG\s+CỤC\s+THUẾ$' if re.match(r'Cục\s+[Tt]huế', cq) else r'(?:BỘ|TỔNG\s+CỤC)\s' if cq.startswith(('Cục ', 'Tổng cục ')) else r'(?:SỞ|CỤC|TỔNG\s+CỤC)\s' if cq.startswith('Chi cục ') else r'(?!)'
    L += [x for x in C if re.match(mau, x)][:1] or (['TỔNG CỤC THUẾ'] if re.match(r'Cục\s+[Tt]huế\s+(?:tỉnh|thành)', cq) and str(ngay)[:7] < '2025-03' else [f'ỦY BAN NHÂN DÂN {tinh[0].upper()}'] if cq.startswith('Sở ') and tinh else [])
    m = re.match(r'(Ủy ban nhân dân)\s+(.+)$', cq); g = re.match(r'(.{12,}?)\s+((?:tỉnh|thành\s+phố|Thành\s+phố)\s.+)$', cq); L += [m[1].upper(), m[2].upper()] if m and not L else [g[1].upper(), g[2].upper()] if g and len(cq) > 34 and not L else [cq.upper()]; L += ['—————'] if len(L) == 1 else []
    if re.match(r'Văn\s+phòng\s+Ủy\s+ban\s+nhân\s+dân|Văn\s+phòng\s+UBND', cq):       # Văn phòng của Ủy ban nhân dân tỉnh: cơ quan chủ quản là Ủy ban
        t_ = tinh[1] if tinh else re.sub(r',\s*ngày.*$', '', pd.get('dia_danh_ngay') or '').strip(); L = [f'ỦY BAN NHÂN DÂN TỈNH {t_.upper()}', 'VĂN PHÒNG'] if t_ and 'tỉnh' in cq else [cq.replace('UBND', 'Ủy ban nhân dân').upper(), '—————']
    n = re.match(r'(\d{4})-(\d{2})-(\d{2})', str(ngay)); dd = re.sub(r',\s*ngày.*$', '', pd.get('dia_danh_ngay') or '').strip()
    xa = re.match(r'(?:Chủ\s+tịch\s+)?Ủy\s+ban\s+nhân\s+dân\s+((?:xã|phường|thị\s+trấn|đặc\s+khu|huyện|quận|thị\s+xã)\s+[^,]+?)\s*(?:,|\s+(?=(?:huyện|quận|thị\s+xã|thành\s+phố|tỉnh)\s)|$)', cq)
    if xa: L = ['ỦY BAN NHÂN DÂN', xa[1].upper()]; ten_ = re.sub(r'^(?:xã|phường|thị\s+trấn|đặc\s+khu|huyện|quận|thị\s+xã)\s+', '', xa[1]); dd = ('Phường ' if xa[1].startswith('phường') else 'Quận ' if xa[1].startswith('quận') else '') * ten_.isdigit() + ten_
    if cq.startswith('Sở ') and tinh and len(L) == 2 and L[1].endswith(' ' + tinh[0].upper()): L[1] = L[1][:-len(tinh[0]) - 1]
    dd = 'Hà Nội' if re.match(r'(?:Văn\s+phòng\s+Chính\s+phủ|Thủ\s+tướng|Chính\s+phủ|Bộ\s)', cq) else dd if xa else tinh[1] if tinh and not (dd and dd[:1].isupper() and len(dd.split()) <= 4) else dd
    if not n or not dd or not so_ky_hieu: return ''
    r = max(len(x) for x in L[:2]) + 6; o = lambda a, b: a.ljust(r) + b; so = 'Số: ' + _gon(so_ky_hieu)
    return '\n'.join([o(L[0], 'CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM'), o(L[1], '    Độc lập - Tự do - Hạnh phúc')] + L[2:] + ['', o(so, f'{dd}, ngày {n[3]} tháng {n[2] if n[2] in ('01', '02') else int(n[2])} năm {n[1]}')])


def _xuong_dong(t, rong):
    def chia(rong):
        D, nay = [], ''
        for w in t.split():
            if nay and len(nay) + 1 + len(w) > rong: D.append(nay); nay = w
            else: nay = (nay + ' ' + w).strip()
        return D + [nay]
    n = len(chia(rong)); return '\n'.join(chia(next(r for r in range(max(8, len(t) // n), rong + 1) if len(chia(r)) == n)))      # cùng số dòng thì chia cho đều


def khung(bai, loai, co_quan, so_ky_hieu, ngay, trich_yeu, p):
    """p: phiếu đã duyệt (gui, nhan, ky_chuc, ky_ten). → (văn bản, [đã dựng gì]). Thân bài và câu kết giữ nguyên chữ; phần nào không đủ dữ kiện thì để như bản nháp."""
    v = list(DT.NN.finditer(bai)); v = v[-1] if v else None
    if not v or loai not in ('Công văn', 'Thông báo', 'Công điện'): return bai, []
    dau, duoi = bai[:v.start()], bai[v.start():]; ty = _gon(trich_yeu).strip(' .'); k = None
    if loai == 'Thông báo': t = re.search(r'(?m)^[ \t]*THÔNG[ \t]+BÁO[ \t]*\n', dau); a = dau.find('\n\n', t.end()) if t else -1
    else: k = re.search(r'(?m)^[ \t]*(?:Kính\s+gửi[^\n]*|[^\n]{0,170}\sđiện\s*:[^\n]*)(?:\n[ \t]*[-+•][^\n]*)*(?:\nĐồng\s+kính\s+gửi[^\n]*)?', dau); a = k.end() if k else -1
    if a < 0 and loai == 'Công điện' and (t := re.search(r'(?m)^[ \t]*CÔNG[ \t]+ĐIỆN[ \t]*\n', dau)): a = dau.find('\n\n', t.end())
    d = dau_van_ban(bai, co_quan, so_ky_hieu, ngay); g = khoi_gui(p.get('gui') or '', loai, co_quan) if loai != 'Thông báo' else ''
    if a < 0 or not d or loai != 'Thông báo' and not (g or k): return bai, []
    than_ = dau[a:].strip('\n'); g = g or (k[0].strip() if k else '')
    if loai == 'Công văn': D = d + '\n' + _xuong_dong('V/v ' + re.sub(r'^(?:V/v|[Vv]ề\s+việc)\s*:?\s+', '', ty), 46) + '\n\n' + g
    else: D = d + '\n\n' + ('THÔNG BÁO' if loai == 'Thông báo' else 'CÔNG ĐIỆN') + '\n' + _xuong_dong(re.sub(r'^V/v\s+', 'Về việc ', _hoa(re.sub(r'^Thông\s+báo\s+(?=[^\W\d_A-ZĐ])', '', ty) if loai == 'Thông báo' else ty)), 90) + ('\n\n' + g if g else '')
    cu = [re.sub(r'\s*\n\s*', ' ', x) for x in re.findall(r'(?m)^[ \t]*-[ \t]+([^\n]+(?:\n(?![ \t]*-|\s*\n|[ \t]*(?:KT|TM|TL|TUQ|Q)\.|[ \t]*[' + HOA + r'\s,]{6,}$)[^\n]+)*)', duoi)]
    ky = chuc_ky(p.get('ky_chuc') or '', _gon(p.get('ky_ten') or '')); s = duoi.rfind('\n- '); s = duoi.find('\n', s + 1) if s >= 0 else -1; duoi_ky = duoi[s:].strip('\n') if s >= 0 else ''
    if not ky and re.match(r'Văn\s+phòng\s+Chính\s+phủ', co_quan) and not re.match(r'(?:KT\.\s+)?BỘ TRƯỞNG, CHỦ NHIỆM\n', duoi_ky): ky = 'KT. BỘ TRƯỞNG, CHỦ NHIỆM\nPHÓ CHỦ NHIỆM\n\n' + (_gon(p.get('ky_ten') or '') or '[Họ và tên]')
    elif not ky: x = re.search(r'(?ms)^[ \t]*(?:(?:TM|KT|TL|TUQ|Q)\.|(?:PHÓ\s+|THỨ\s+)?(?:THỦ TƯỚNG|CHỦ TỊCH|CHỦ NHIỆM|BỘ TRƯỞNG|TRƯỞNG|GIÁM ĐỐC|CỤC TRƯỞNG|CHI CỤC TRƯỞNG|CHÁNH)).*$', duoi_ky); ky = x[0].strip() if x else 'KT. BỘ TRƯỞNG, CHỦ NHIỆM\nPHÓ CHỦ NHIỆM\n\n[Họ và tên]' if re.match(r'Văn\s+phòng\s+Chính\s+phủ', co_quan) else '[Chức vụ người ký]\n\n[Họ và tên]'
    elif (tm := re.search(r'(?m)^[ \t]*(TM\.\s[^\n]+)$', duoi_ky)) and not re.match(r'(?:TM|TL|TUQ)\.', ky): ky = tm[1].strip() + '\n' + ky
    return D + '\n\n' + than_ + '\n\n' + noi_nhan(p.get('nhan') or [], loai, co_quan, so_ky_hieu, cu, p.get('gui') or '', than_) + '\n\n' + ky + '\n', ['Phần đầu, nơi gửi, nơi nhận và khối ký dựng đúng theo ô bạn nhập và phiếu bạn đã duyệt'] + (['Phiếu chưa ghi nơi nhận: máy lấy các cơ quan có tên trong bài, xem lại mục "Nơi nhận" trước khi trình'] if loai == 'Thông báo' and not p.get('nhan') and re.match(r'(?:Văn\s+phòng\s+(?:Chính\s+phủ|UBND|Ủy\s+ban)|Thủ\s+tướng|Chính\s+phủ|(?:Chủ\s+tịch\s+)?(?:UBND|Ủy\s+ban\s+nhân\s+dân))', co_quan) else [])


def nhap_khung(loai, co_quan, so_ky_hieu, ngay, trich_yeu, p, yc, dong):
    """Bản nháp đủ khung dựng ngay từ phiếu, để khỏi gọi mô hình soạn một bản rồi bỏ đi. Trả '' khi còn thiếu điều phải nhờ mô hình (địa danh, cơ quan chủ quản không suy ra được từ tên cơ quan)."""
    cq = _gon(co_quan)
    if loai not in ('Công văn', 'Thông báo', 'Công điện') or re.match(r'(?:Tổng\s+cục|Chi\s+cục|Cục\s+(?![Tt]huế))', cq): return ''
    d = dau_van_ban('', co_quan, so_ky_hieu, ngay); g = khoi_gui(p.get('gui') or '', loai, co_quan) if loai != 'Thông báo' else ''; th = than(yc.get('vai') or [], dong, loai, co_quan, trich_yeu, yc.get('mo_dau') or '', gui_cap_tren(p.get('gui'), cq))
    if not d or not th or loai != 'Thông báo' and not g: return ''
    ty = _gon(trich_yeu).strip(' .'); ky = chuc_ky(p.get('ky_chuc') or '', _gon(p.get('ky_ten') or '')) or ('KT. BỘ TRƯỞNG, CHỦ NHIỆM\nPHÓ CHỦ NHIỆM' if re.match(r'Văn\s+phòng\s+Chính\s+phủ', cq) else 'KT. THỦ TƯỚNG\nPHÓ THỦ TƯỚNG' if re.match(r'Thủ\s+tướng', cq) else '[Chức vụ người ký]') + '\n\n' + (_gon(p.get('ky_ten') or '') or '[Họ và tên]')
    dau = d + ('\nV/v ' + re.sub(r'^(?:V/v|[Vv]ề\s+việc)\s*:?\s+', '', ty) + '\n\n' + g if loai == 'Công văn' else '\n\nTHÔNG BÁO\n' + ty if loai == 'Thông báo' else '\n\nCÔNG ĐIỆN\n' + ty + '\n\n' + g)
    ket = yc.get('ket') or cau_ket(loai, co_quan, p.get('gui') or ''); return dau + '\n\n' + th + ('\n\n' + ket.rstrip(' ./;') + './.' if ket else '') + '\n\n' + noi_nhan(p.get('nhan') or [], loai, co_quan, so_ky_hieu, (), p.get('gui') or '', th) + '\n\n' + ky + '\n'
