"""Dây chuyền xử lý một vụ việc (QĐ-77): đọc đề → phần mềm tính và tra luật → mô hình viết phần giải thích → phần mềm soát, chữa chỗ sai và điền bảng chia.
Bản đầu (27/12) để mô hình tự viết lại và tự kể phép chia: dài, hay quên cộng phần được hưởng từ người chết trước. Nên phần chia giao hẳn cho phần mềm.
Dùng được với bất kỳ mô hình nào có hàm sinh(tin, toi_da) → chữ. Không ra mạng."""
import datetime, json, re, unicodedata
import soat_luat, vu_viec as V

HT_DOC = 'Bạn đọc hồ sơ vụ việc và ghi dữ kiện thành JSON. Chỉ ghi điều có trong đề, không suy luận pháp lý, không tính toán. Thiếu thì để null. Chỉ trả về JSON.'
MAU_DOC = '''Khuôn JSON (ví dụ của một vụ KHÁC, chỉ để xem cách ghi):
{"ngay_hoi": "2025-03", "tai_san": {"ten": "thửa đất vườn", "loai": "bat_dong_san", "so_luong": 900, "don_vi": "m²", "co_duoc": "1988", "nguon_goc": "tiền chung", "chu_so_huu": ["Sáu", "Bảy"], "nguoi_quan_ly": "Lan", "giay_chung_nhan": {"nam": "1999", "ten_ghi": "ông Sáu"}},
"nguoi": [{"ten": "Sáu", "sinh": null, "mat": "2019-07-21", "vo_chong": "Bảy", "cha_me": [], "o_nuoc_ngoai": false, "mat_kha_nang_lao_dong": false}, {"ten": "Bảy", "sinh": null, "mat": null, "vo_chong": "Sáu", "cha_me": [], "o_nuoc_ngoai": false, "mat_kha_nang_lao_dong": false}, {"ten": "Lan", "sinh": "1990-02-03", "mat": null, "vo_chong": null, "cha_me": ["Sáu", "Bảy"], "o_nuoc_ngoai": false, "mat_kha_nang_lao_dong": true}],
"di_chuc": [{"nguoi_lap": "Sáu", "ngay": "2018-01", "hop_phap": true, "cho": {"Lan": 1}}],
"mua_ban": [{"ben_ban": ["Bảy"], "ben_mua": "Tư", "so_luong": 120, "ngay": "2020-11", "gia": 300, "da_tra": 100, "cong_chung": false, "da_giao": false, "co_so": false, "biet": [], "khong_biet": ["Lan"]}],
"the_chap": [{"nguoi_the_chap": "Bảy", "so_luong": 900, "ngay": "2021", "dang_ky": true, "tham_dinh": null}]}
Quy tắc: "ten" chỉ ghi tên, không ghi ông, bà. Ngày ghi năm-tháng-ngày; chỉ biết tháng thì 2016-06, chỉ biết năm thì 2016. "nguoi" gồm vợ chồng, con, cha mẹ, cháu trong gia đình; KHÔNG ghi bên mua, ngân hàng; cha mẹ đã chết trước thì không cần ghi. "loai" là bat_dong_san (đất, nhà) hoặc dong_san (tiền, vàng, xe). "chu_so_huu" là người sở hữu ban đầu (vợ chồng mua chung thì ghi cả hai). "nguoi_quan_ly" là người thừa kế đang giữ, sử dụng đất, đề không nói thì null. "cho" là phần di sản của người lập di chúc giao cho từng người: cho toàn bộ thì ghi 1, cho một nửa thì ghi 0.5. "ben_ban" ghi đủ mọi người cùng bán. "tham_dinh": điểm thiếu sót khi thẩm định, không có thì null. Không có di chúc, mua bán, thế chấp thì ghi []. "gia" và "da_tra" cùng đơn vị.'''
HT_VIET = ('Bạn là trợ lý pháp lý của cán bộ Việt Nam. Viết bằng tiếng Việt, rõ, đủ, có đề mục theo đúng các câu hỏi. Phần "Kết quả đã kiểm" do phần mềm tính và tra từ kho luật: dùng đúng các kết luận, con số, tên luật, số điều ở đó, không thêm điều luật hay án lệ nào khác, không tự tính lại. '
           'Chỗ ghi "chưa chắc" thì phải nói rõ là chưa chắc và nêu cả hai khả năng. Nói thẳng lập luận nào đúng, lập luận nào sai và vì sao. Án lệ thì diễn đạt bằng lời, không đặt trong ngoặc kép. Với câu hỏi mỗi người được bao nhiêu, chỉ viết đề mục rồi một dòng [BẢNG CHIA], phần mềm sẽ điền; không tự nêu con số chia. Viết gọn, cả bài không quá 900 từ, không lặp lại kết luận, không tóm tắt cuối bài.')


def la_vu_viec(chu):
    """Câu hỏi kể một vụ thừa kế có đủ dữ kiện để tính (người chết, tài sản có số lượng, vài mốc thời gian) hay chỉ hỏi luật chung."""
    t = chu.lower(); return len(chu) > 300 and bool(re.search(r'thừa kế|di sản|di chúc', t)) and bool(re.search(r'\b(?:mất|chết|qua đời)\b', t)) and bool(re.search(r'\d[\d.,]*\s*(?:m²|m2|mét vuông|ha|triệu|tỷ)', t)) and len(set(re.findall(r'\b(?:19|20)\d\d\b', t))) >= 3


def lay_json(s):
    s = re.sub(r'^.*?(?=\{)', '', s, count=1, flags=re.S); i = s.rfind('}'); s = s[:i + 1]
    try: return json.loads(s)
    except Exception: return json.loads(re.sub(r',\s*([}\]])', r'\1', re.sub(r'//[^\n]*', '', s)))


KHONG_DAU = lambda t: ''.join(c for c in unicodedata.normalize('NFD', t.lower().replace('đ', 'd')) if not unicodedata.combining(c))
def doi_chieu_de(sk, de):
    """Mỗi tên, ngày, con số mô hình ghi ra phải thấy được trong đề. Lệch nhỏ thì sửa theo đề, không thấy thì ghi vào danh sách nghi."""
    nghi = []; tu = dict((KHONG_DAU(w), w) for w in re.findall(r'(?<!\w)[A-ZĐÀ-Ỵ]\w*', de)); so_de = {x.replace('.', '').replace(',', '.') for x in re.findall(r'\d+(?:[.,]\d+)*', de)}
    def ten(t): return t if not t or re.search(rf'(?<!\w){re.escape(t)}(?!\w)', de) else ' '.join(tu.get(KHONG_DAU(w), w) for w in t.split())
    def ngay(n):
        if not n: return n
        p = str(n).split('-'); y, m, d = p[0], int(p[1]) if len(p) > 1 else 0, int(p[2]) if len(p) > 2 else 0
        if d and re.search(rf'(?<!\d)0?{d}[/.-]0?{m}[/.-]{y}|ngày 0?{d} tháng 0?{m} năm {y}', de): return n
        if m and re.search(rf'(?<![\d/])0?{m}[/.-]{y}|tháng 0?{m}(?: năm |/){y}', de): return f'{y}-{m:02d}'
        if re.search(rf'(?<!\d){y}(?!\d)', de): return y
        if any(int(str(sk.get('ngay_hoi') or 0)[:4] or 0) - int(a) == int(y) for a in re.findall(r'(\d{1,3}) tuổi', de)): return y   # tính ra từ số tuổi trong đề
        nghi.append(f'ngày {n} không thấy trong đề'); return n
    def so_(x, viec):
        if x is not None and str(x).rstrip('0').rstrip('.') not in {z.rstrip('0').rstrip('.') if '.' in z else z.rstrip('0') or z for z in so_de} | so_de and f'{float(x):g}' not in {f'{float(z):g}' for z in so_de if re.fullmatch(r'\d+(?:\.\d+)?', z)}: nghi.append(f'{viec} {x} không thấy trong đề')
        return x
    ts = sk['tai_san']; ts['chu_so_huu'] = [ten(x) for x in ts['chu_so_huu']]; ts['nguoi_quan_ly'] = ten(ts['nguoi_quan_ly']); ts['co_duoc'] = ngay(ts.get('co_duoc')); so_(ts['so_luong'], 'số lượng')
    for d in sk['nguoi']: d.update(ten=ten(d['ten']), vo_chong=ten(d['vo_chong']), cha_me=[ten(x) for x in d['cha_me']], sinh=ngay(d['sinh']), mat=ngay(d['mat']))
    mat = {d['ten']: d['mat'] for d in sk['nguoi']}; cau = re.split(r'(?<=[.!?])\s+|\n', de)
    for d in sk['di_chuc']: d['nguoi_lap'] = ten(d['nguoi_lap']); d['cho'] = {ten(a): b for a, b in d['cho'].items()}
    for b in sk['mua_ban']:
        b['ben_ban'] = [ten(x) for x in b['ben_ban']]; b['ben_mua'] = ten(b['ben_mua']); b['ngay'] = ngay(b['ngay']); so_(b['so_luong'], 'số lượng bán'); so_(b.get('gia'), 'giá'); so_(b.get('da_tra'), 'số tiền đã trả')
        TEN = '|'.join(sorted((re.escape(d['ten']) for d in sk['nguoi']), key=len, reverse=True)); XH = r'(?:[Cc]ụ|[ÔôÔ]ng|[Bb]à|[Aa]nh|[Cc]hị|[Ee]m|[Cc]ô|[Cc]hú)?\s*'
        for c in cau:   # "ông A và bà B cùng bán … cho Y": mô hình hay ghi thiếu người bán thứ hai
            m = re.search(rf'((?:{XH}(?:{TEN})(?:\s*,\s*|\s+và\s+))+{XH}(?:{TEN}))\s+(?:\w+\s+){{0,3}}?bán(?!\w)', c)
            if m and b['ben_mua'] in c[m.end():]: b['ben_ban'] = list(dict.fromkeys(b['ben_ban'] + re.findall(rf'(?<!\w)(?:{TEN})(?!\w)', m[1])))
        co = lambda n, r: any(re.search(rf'(?<!\w){re.escape(n)}(?!\w)', c) and re.search(r, c) for c in cau)   # chỉ giữ điều đề có nói, không giữ điều mô hình suy ra
        b['khong_biet'] = [n for n in map(ten, b['khong_biet']) if co(n, r'không (?:hề |được )?(?:biết|hỏi|đồng ý|hay|ký)|phản đối')]; b['biet'] = [n for n in map(ten, b['biet']) if co(n, r'(?<!không )(?<!hề )biết|làm chứng|đồng ý|ký')]
    for c in sk['the_chap']: c['nguoi_the_chap'] = ten(c['nguoi_the_chap']); c['ngay'] = ngay(c['ngay'])
    return nghi


def mo_coi(sk):
    """Người có trong danh sách mà chưa nối với ai: mô hình đọc sót quan hệ, chia theo đó sẽ sai."""
    N = sk['nguoi']; cha = {x for d in N for x in d['cha_me']}; vc = {d['vo_chong'] for d in N}
    return [d['ten'] for d in N if not d['cha_me'] and not d['vo_chong'] and d['ten'] not in cha | vc and not (len(N) == 1 or d['ten'] in sk['tai_san']['chu_so_huu'])]


def sua_du_kien(sk, de=''):
    """Chỉnh các lệch nhỏ về cách ghi; thiếu thứ bắt buộc thì ném lỗi nói rõ thiếu gì."""
    bo = lambda t: re.sub(r'^(?:ông|bà|anh|chị|cô|chú|em(?=\s)|cụ)\s+', '', str(t).strip(), flags=re.I)
    for k in ('di_chuc', 'mua_ban', 'the_chap', 'nguoi'): sk[k] = [x for x in sk.get(k) or [] if isinstance(x, dict)]
    ts = sk.get('tai_san') or {}
    if not ts.get('so_luong'): raise ValueError('thiếu số lượng tài sản')
    ts['so_luong'] = float(str(ts['so_luong']).replace(',', '.')) if not isinstance(ts['so_luong'], (int, float)) else ts['so_luong']; ts['don_vi'] = (ts.get('don_vi') or 'm²').replace('m2', 'm²'); ts.setdefault('loai', 'bat_dong_san'); ts['chu_so_huu'] = [bo(x) for x in ts.get('chu_so_huu') or []]; ts['nguoi_quan_ly'] = bo(ts['nguoi_quan_ly']) if isinstance(ts.get('nguoi_quan_ly'), str) and ts['nguoi_quan_ly'].strip() else None
    for d in sk['nguoi']:
        d['ten'] = bo(d['ten']); d['vo_chong'] = bo(d['vo_chong']) if d.get('vo_chong') else None; d['cha_me'] = [bo(x) for x in d.get('cha_me') or []]
        for k in ('sinh', 'mat'): d[k] = re.sub(r'^(\d\d?)[/-](\d\d?)[/-](\d{4})$', lambda m: f'{m[3]}-{int(m[2]):02d}-{int(m[1]):02d}', str(d[k])) if d.get(k) else None
    T = {d['ten']: d for d in sk['nguoi']}
    for d in list(T.values()):
        if d['vo_chong'] in T and not T[d['vo_chong']].get('vo_chong'): T[d['vo_chong']]['vo_chong'] = d['ten']
    thieu = [c for c in ts['chu_so_huu'] if c not in T]
    if not ts['chu_so_huu'] or thieu: raise ValueError('chủ tài sản chưa có trong danh sách người: ' + ', '.join(thieu))
    for d in sk['di_chuc']: d['nguoi_lap'] = bo(d['nguoi_lap']); d['cho'] = {bo(a): float(b if b is not None else 1) for a, b in (d.get('cho') or {}).items()}; d['hop_phap'] = d.get('hop_phap') is not False
    sk['di_chuc'] = [d for d in sk['di_chuc'] if d['nguoi_lap'] in T and T[d['nguoi_lap']].get('mat') and d['cho']]
    for b in sk['mua_ban']:
        nb = b.get('ben_ban') or []; b['ben_ban'] = [bo(x) for x in (nb if isinstance(nb, list) else re.split(r'\s*(?:,|;| và |&)\s*', str(nb))) if x]; b['ben_mua'] = bo(b['ben_mua'] if not isinstance(b['ben_mua'], list) else ' và '.join(b['ben_mua']))
        for k in ('biet', 'khong_biet'): b[k] = [bo(x) for x in b.get(k) or []]
    sk['mua_ban'] = [b for b in sk['mua_ban'] if b.get('ngay') and b.get('so_luong')]
    for c in sk['the_chap']: c['nguoi_the_chap'] = bo(c.get('nguoi_the_chap') or ''); c['so_luong'] = c.get('so_luong') or ts['so_luong']
    sk['the_chap'] = [c for c in sk['the_chap'] if c['nguoi_the_chap'] in T and c.get('ngay')]
    td = next((c.strip() for c in re.split(r'(?<=[.!?])\s+|\n', de) if re.search(r'thẩm định', c) and re.search(r'không|chưa|thiếu|sơ sài|bỏ qua', c)), None)
    for c in sk['the_chap']: c['tham_dinh'] = c.get('tham_dinh') or td   # mô hình đọc sót thì lấy nguyên câu trong đề
    sk['ngay_hoi'] = sk.get('ngay_hoi') or datetime.date.today().isoformat()
    sk['nghi'] = doi_chieu_de(sk, de) if de else []; return sk


def _dieu_ngan(r, dat=True):
    """Chỉ đưa khoản liên quan để lời nhắc ngắn."""
    nd = r['noi_dung']
    if r['id'] in ('LDD2013#Điều 3', 'LDD2024#Điều 3'): return next((l.strip() for l in nd.split('\n') if 'Hộ gia đình sử dụng đất là' in l), nd[:300])
    if r['id'] == 'NQ04_2017#Điều 3': return nd[nd.find('Đối với tranh chấp khác'):]
    if r['id'] == 'BLTTDS2015#Điều 39': return next((l.strip() for l in nd.split('\n') if ('bất động sản' in l if dat else l.strip().startswith('a) Tòa án nơi bị đơn'))), nd[:300])
    if r['id'] == 'LDD2024#Điều 235': return next((l.strip() for l in nd.split('\n') if l.startswith('2.')), nd[:300])[:260]
    if r['id'] == 'BLDS2015#Điều 688': return '\n'.join(l.strip() for l in nd.split('\n') if re.match(r'\s*[bd]\) ', l))
    if r['id'] == 'CV02_2021#mục 1 phần II': return nd[nd.find('Sau khi nhận chuyển nhượng'):]
    if r['id'] == 'BLDS2015#Điều 133': return '\n'.join(l.strip() for l in nd.split('\n') if re.match(r'\s*[23]\. ', l))
    if r['id'] in ('BLDS2015#Điều 623', 'BLDS2015#Điều 644', 'BLDS2005#Điều 669'): return nd.split('\n2. ')[0].split('\nTrường hợp')[0]
    if r['id'] == 'BLDS2015#Điều 129': return nd[nd.find('2. Giao dịch'):]
    return nd if r.get('tom_tat') else ''


def ho_so(sk, kho, van, bang):
    dong = ['KẾT QUẢ ĐÃ KIỂM (phần mềm tính và tra từ kho luật)'] ; cc = []
    for i, v in enumerate(van, 1):
        ten = [('Điều ' + d + ' ' if d and d[0].isdigit() else (d + ' ' if d else '')) + kho.ten(m) for m, d in v['can_cu']]; cc += [c for c in v['can_cu'] if c not in cc]
        dong.append(f"{i}. {v['ten']} [{v['chac']}]: {v['ket_luan']}" + (f" Căn cứ: {'; '.join(ten)}." if ten else ''))
    dong.append('\nCHIA DI SẢN: phần mềm đã tính ' + str(len(bang)) + ' phương án (' + '; '.join(b['ten'] for b in bang) + '), sẽ tự điền vào dòng [BẢNG CHIA].')
    dong.append('\nNGUYÊN VĂN CĂN CỨ')
    for m, d in cc:
        r = kho.R.get(f'{m}#Điều {d}') or kho.R.get(f'{m}#{d}') or kho.R.get(m)
        if r: dong.append(f"[{'Điều ' + d + ' ' if d and d[0].isdigit() else (d + ' ' if d else '')}{kho.ten(m)}{' · tóm tắt, không phải nguyên văn' if r.get('tom_tat') else ''}. {r['ten_dieu']}]" + (f"\n{x}" if (x := _dieu_ngan(r, sk['tai_san'].get('loai') == 'bat_dong_san')) else ''))
    return '\n'.join(dong)


def chay(sinh, de, kho, bao=lambda b, x: None):
    ra = {'de': de}; tin = [{'role': 'system', 'content': HT_DOC}, {'role': 'user', 'content': MAU_DOC + '\n\nVỤ VIỆC CẦN ĐỌC:\n' + de}]
    for lan in range(2):
        s = sinh(tin, 1600); ra['doc_tho'] = s
        try: sk = sua_du_kien(lay_json(s), de); break
        except Exception as e:
            if lan: raise ValueError(f'Chưa đọc được đề thành dữ kiện: {e}')
            tin += [{'role': 'assistant', 'content': s}, {'role': 'user', 'content': f'JSON chưa dùng được ({e}). Ghi lại đầy đủ, đúng khuôn.'}]
    for t in mo_coi(sk):   # hỏi lại đúng một câu hẹp; vẫn không rõ thì dừng, không chia bừa
        s = sinh([{'role': 'system', 'content': HT_DOC}, {'role': 'user', 'content': f'{de}\n\nTrong đề trên, {t} là gì của ai? Chỉ trả JSON: {{"la": "cha" hoặc "mẹ" hoặc "con" hoặc "vợ" hoặc "chồng" hoặc "khác", "cua": "tên người"}}'}], 60); T = {d['ten']: d for d in sk['nguoi']}
        try: q = lay_json(s); la, cua = str(q.get('la', '')).lower(), re.sub(r'^(?:ông|bà|anh|chị|em|cụ|cô|chú)\s+', '', str(q.get('cua', '')), flags=re.I)
        except Exception: la, cua = '', ''
        if cua in T and cua != t:
            if la in ('cha', 'mẹ', 'bố'): T[cua]['cha_me'] = T[cua]['cha_me'] + [t]
            elif la == 'con': T[t]['cha_me'] = T[t]['cha_me'] + [cua]
            elif la in ('vợ', 'chồng'): T[t]['vo_chong'] = cua; T[cua]['vo_chong'] = T[cua]['vo_chong'] or t
    if mo_coi(sk): raise ValueError('Chưa rõ quan hệ của ' + ', '.join(mo_coi(sk)) + ' với những người khác. Xin ghi rõ rồi hỏi lại; phần mềm không chia khi còn chỗ này.')
    sk['de'] = de; van, bang = V.phan_tich(sk, kho); ra.update(su_kien=sk, van_de=van, bang=[{**{k: v for k, v in b.items() if k != 'nguon'}, 'phan': {t: V.so(x) for t, x in b['phan'].items()}} for b in bang]); bao('su_kien', sk); hs = ho_so(sk, kho, van, bang); ra['ho_so'] = hs
    tin = [{'role': 'system', 'content': HT_VIET}, {'role': 'user', 'content': hs + '\n\nVỤ VIỆC VÀ CÂU HỎI:\n' + de}]; s = sinh(tin, 2200); ra['ban_dau'] = s
    loi = soat_luat.soat(s, kho, sk['ngay_hoi'], sk); ra['loi_ban_dau'] = loi; bao('ban_dau', loi); s, da = soat_luat.va(s, loi, van, lambda x: soat_luat.soat(x, kho, sk['ngay_hoi'], sk)); ra['da_sua'] = da
    k_ = -1 if 'thời hiệu' in bang[0]['ten'] else 0; b = V.viet_bang(sk, bang) + '\n\n' + V.viet_cach_tinh(bang) + '\n\n' + f'Phần của từng người đến từ đâu (phương án {bang[k_]["ten"]}):\n' + '\n'.join(f"- {t}: {'; '.join(v)}." for t, v in V.viet_nguon(sk, bang[k_]).items()) + '\n\nCác phần trên chưa trừ nợ; nợ của người chết trả trước từ phần di sản của người đó.'
    s = re.sub(r'(?m)^.*\[BẢNG CHIA\].*$', lambda m: b + '\n', s, count=1) if '[BẢNG CHIA]' in s else s.strip() + '\n\n**Phần chia do phần mềm tính**\n\n' + b
    if sk['nghi']: s += '\n\n**Cần xem lại dữ kiện:** ' + '; '.join(sk['nghi']) + '.'
    ra['loi_con_lai'] = soat_luat.soat(s.replace(b, ''), kho, sk['ngay_hoi'], sk); ra['tra_loi'] = s.strip(); return ra
