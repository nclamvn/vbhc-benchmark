"""M23 (QĐ-74) · m21 vá ba lỗ hổng, tìm ra khi đọc bài của B8 ngày 25/12/2026. Nguồn và cách dựng văn bản giữ như m21 (văn bản thật của kho v4 công khai, không chữ nào do máy viết).
  1  Số hiệu văn bản, ngày của văn bản đó, mã số doanh nghiệp, điện thoại, thư điện tử mà đầu vào không có: để trống. m21 giữ nguyên ở 75% bài mẫu,
     nên B8 bịa số hiệu ở 71% bài (14B: 1%). Mọi tập trước m21 đã che chỗ này; m21 dựng lại từ kho gốc và làm sót bước che.
  2  Nơi gửi ("Kính gửi") mà bốn dòng thông tin hoặc ý chỉ đạo không nêu: để trống, kể cả khi tên bộ có trong danh sách bộ máy đính kèm.
     Tên đã để trống ở nơi gửi thì trong thân bài cũng để trống.
  3  Văn bản có tên cơ quan ngoài đầu vào mà nhận ra chắc được thì để trống tên rồi giữ lại, không bỏ cả bài như m21.
  python3 scripts/m23_du_lieu.py     → m23/train.jsonl, valid.jsonl, thong_ke.json, phan_1..10 (tất định, không cần mô hình). Đề kiểm de_y của m21 giữ nguyên."""
import collections, hashlib, json, os, random, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m21_du_lieu as D, so_ngoai_de as SN
L, M16, v5, v6 = D.L, D.M16, D.v5, D.v6; SO_PHAN = D.SO_PHAN; MO_Y = '"…"):\n'
_gon = lambda t: re.sub(r'\s+', ' ', t)
RA = 'm23'; CHE_THEM = lambda t, u, n: t; RANG_THEM = lambda u, t: None   # chỗ cắm cho m24, m23 giữ nguyên kết quả

def che_so(t, u, n):
    """Để trống mọi số ngoài đầu vào; số hiệu giữ khối chữ ("số …/TTr-UBND") như các tập trước. Ngày đi liền số hiệu bị để trống thì lam_trong() lo tiếp, vì không còn số hiệu che chắn."""
    for k, x, a, b in reversed(SN.ngoai(u, t)):
        if k == 'so_hieu': moi = re.sub(r'\d+(?=\s?/\s?\d{4}\s?/)|\d{4}(?=\s?/\s?[' + SN.H + '])|^\\d+', '…', x)
        else: moi = '…'
        t = t[:a] + moi + t[b:]; n['che_' + k] += 1
    return _NGAY_HONG.sub(lambda m: m.group(1) + m.group(2) + 'ngày … tháng … năm …', t)   # ngày quét hỏng đi liền số hiệu đã để trống ("Tigày 12 tháng 8 năm 2023")
def thong_tin(u):
    """Phần đầu vào thật sự do người giao việc viết: bốn dòng thông tin và ý chỉ đạo, không gồm tư liệu tra cứu và danh sách bộ máy."""
    i = [u.find(x) for x in ('Tư liệu tra cứu', 'Bộ máy tại ngày', 'Viết đủ các thành phần') if u.find(x) >= 0]; k = u.find(MO_Y)
    return u[:min(i)] + (' ' + u[k + len(MO_Y):u.find('Viết đủ các thành phần')] if k >= 0 else '')
def khoi_gui(t):
    m = re.search(r'(?m)^Kính gửi:(.*(?:\n[-–].*)*)', t); return m if m and m.start() < 900 else None
_MO_THAN = re.compile(r'(?:Về|Xét|Ngày|Thực hiện|Căn cứ|Tại|Theo|Trong|Để|Phó Thủ|Thủ tướng|Văn phòng Chính phủ (?:nhận|có|đã)|Vừa|Báo|Sau|Trên|Tiếp|Nhằm|Liên quan|Qua|Hiện|Đồng ý|Trước|Phúc đáp|Triển khai|Từ)(?=\s)')
_DAU_CQ = re.compile(r'(?:(?:Các|Đồng chí|Bộ trưởng|Chủ tịch|Thủ trưởng|Giám đốc|Tổng Giám đốc|Chủ nhiệm|Thống đốc|Tổng Thanh tra|Tỉnh ủy|Thành ủy|Bí thư|Trưởng) .*|(?:Bộ|Ủy ban|UBND|Ban|Ngân hàng|Thanh tra|Văn phòng|Tập đoàn|Tổng công ty|Sở|Công ty|Viện|Đài|Hội|Liên đoàn|Kiểm toán|Tòa án|Bảo hiểm)[\s:,].*)$')
def _rac(x):
    """Dòng vết dấu của bản quét: chữ hoa lẫn lộn, dấu câu dày, "ĐẾN Ngày…", "CỔNG THÔNG TIN ĐIỆN TỬ…"."""
    c = [k for k in x if k.isalpha()]; w = re.findall(r'[^\W\d_]{2,}', x)
    return len(c) < 4 or len(c) / len(x.replace(' ', '')) < .62 or sum(k.isupper() for k in c) / len(c) > .5 or bool(re.search(r'THÔNG T|ĐIỆN T|ĐẾN|Ng[aà]?y\s*[:.]', x)) or sum(D.SC.hong(k.lower()) for k in w) / max(1, len(w)) > .34
def sua_gui(t):
    """Vết dấu "Cổng TTĐT … ĐẾN" chen giữa "Kính gửi:" và các nơi gửi thì gỡ; dòng nào không chắc là vết dấu hay nơi gửi thì trả None để bỏ cả văn bản."""
    t = re.sub(r'(?m)^- Như trên;.*$', '- Như trên;', t); k = t.find('Kính gửi')
    if not 0 <= k < 900: return t
    t = re.sub(r'(?m)^\W{0,4}Kính gửi\s*:?', 'Kính gửi:', t, count=1); m = re.search(r'(?m)^Kính gửi:', t)
    if not m or m.start() > 900: return None
    d = t[m.end():].split('\n'); muc = []; j = 0; cho_noi = False
    while j < len(d):
        x = re.sub(r'(?<!\w)(?:Uy|ty|Ùy|Uỷ|ủy) ban', 'Ủy ban', re.sub(r'\s+', ' ', d[j])).strip(' \t-–—')
        if not x: j += 1; continue
        if not cho_noi and muc and (_MO_THAN.match(x) or len(x) > 150): break
        k = _DAU_CQ.search(x); tr = x[:k.start()].strip(' -–—') if k else ''
        if cho_noi and not k and not _rac(x) and len(x) < 160: muc[-1] += ' ' + x
        elif k and (not tr or _rac(tr) or len(tr) <= 3) and len(x) < 330: muc.append(x[k.start():])
        elif _rac(x): j += 1; continue
        elif muc: break
        else: return None
        cho_noi = muc[-1].rstrip().endswith(','); muc[-1] = re.sub(r'\s*[-–—;.]+$', '', muc[-1].strip()); j += 1
        if x.endswith('.') and not cho_noi and (len(muc) > 1 or not re.match(r'\s*[-–]', '\n'.join(d[j:]).lstrip())): break
    r = [x for x in d[j:]]
    while r and (not r[0].strip() or _rac(r[0].strip()) and len(r[0]) < 60): r.pop(0)
    than = '\n'.join(r); muc = [x.rstrip(' ,;.') for x in muc]
    if not muc or len(muc) > 14 or not re.match(r'[' + SN.H + r'][\wà-ỹ]*\s', than) or re.match(r'[-–]', than) or any(_rac(x) or re.search(r'\d{3}|\.{2}|[:,]$|\.\s\S|trực thuộc$', x) for x in muc) or len(r[0].split()) < 5: return None
    if re.match(r'(?:Bộ|Ủy ban|UBND)\s[^.]{0,90}[;.]?\s*$', r[0]): return None   # nơi gửi còn rơi lại đầu thân bài
    return t[:m.start()] + ('Kính gửi: ' + muc[0] + '.' if len(muc) == 1 else 'Kính gửi:\n' + ';\n'.join('- ' + x for x in muc) + '.') + '\n\n' + than
_NGAY_HONG = re.compile(r'(…/[' + SN.H + r'][\w' + SN.H + r'đ&.\-]*(?:\s?-\s?[\w&]+)?)([\s,(]{1,3})(?!ngày … )\S{0,3}[gn]?[àa]y\W{1,2}\S.{0,28}?(?:19|20)\d\d(?!\d)')
CHUNG = re.compile(r'(?i)các bộ, cơ quan|các cơ quan|ủy ban nhân dân các tỉnh|ubnd các tỉnh|các tỉnh, thành phố|tất cả|như trên')
def che_noi_gui(t, u, n):
    """Nơi gửi không có trong thông tin được giao → "…"; trả (bài, các tên đã để trống)."""
    m = khoi_gui(t)
    if not m: return t, []
    a = M16.chuan(_gon(thong_tin(u))); muc = [x.strip(' \t-–') for x in m.group(1).split('\n') if x.strip(' \t-–')]; giu, ten = [], []
    for x in muc:
        cq = [y.group(0) for y in M16.RE_TU_DIEN.finditer(x)] or [y.group(0) for y in D.RE_CQ.finditer(x)]; loi = x.strip(' ;.,')
        if cq: ok = all(M16.chuan(M16.loi_ten(y)) in a or M16.chuan(y) in a for y in cq) and not re.search(r'Bộ:', x)
        else: ok = bool(CHUNG.search(x)) and not re.search(r':\s*\S', x) or M16.chuan(re.sub(r'\s*\(.*', '', loi)) in a
        if ok: giu.append(loi)
        else: ten += cq
    if len(giu) == len(muc): return t, []
    n['noi_gui_de_trong'] += 1; moi = giu + ['…']
    return t[:m.start()] + ('Kính gửi: ….' if len(moi) == 1 else 'Kính gửi:\n' + ';\n'.join('- ' + x for x in moi) + '.') + t[m.end():], [y for y in dict.fromkeys(ten) if M16.chuan(M16.loi_ten(y)) not in a]
def che_ten_co_quan(t, ten):
    k = t.find('\n', t.find(', ngày ')); dau, t = t[:k], t[k:]
    for x in sorted(ten, key=len, reverse=True): t = re.sub(r'(?<!\w)' + r'\s+'.join(map(re.escape, x.split())) + r'(?![\wà-ỹ])', '…', t)
    return dau + re.sub(r'…(?:\s*,\s*…)+', '…', t)

def bai(c, kieu, rng, n):
    de = D.de_T1(c); kh = c['so_ky_hieu_chuan']; t = sua_gui(c['bai'])
    if t is None: return None, 'noi_gui_hong'
    u0, cho = v6.tu_lieu(de, t, kh, rng.random() < 0.7)
    giu = {x.strip() for x in re.findall(r'Thủ tướng Chính phủ: ([^.]+)\.', u0)} | {m.group(0) for m in D.RE_TEN_4.finditer(c['trich_yeu'])} | {_gon(m.group(2)) for m in D.RE_TEN.finditer(c['trich_yeu'])}
    t, _ = v5.che_ngoai_danh_sach(t, cho, kh); t = D.che_ten(t, giu); u = u0; ten = []
    if kieu == 'Y':
        y = D.rut_y(che_so(t, u0, collections.Counter()), rng, c['trich_yeu'])
        if len(y) < 2: return None, 'it_y'
        if y[0].startswith('- Gửi:') and len(y) > 3 and rng.random() < 0.25: y = y[1:]; n['y_khong_neu_noi_gui'] += 1   # người giao việc quên nêu nơi gửi
        a, b = D.con_lai(t, L.them_y_chi_dao(u0, '\n'.join(y)), c['ngay_ban_hanh']); a += [x for x in b if x.split()[-1][:1].isupper() and not re.search(r'(?:^|\s)(?:' + D.HO + r')(?:\s|$)', x) and len(x.split()) > 2]
        kg = khoi_gui(t); trong_gui = kg.group(0) if kg else ''; a = [x for x in a if x not in _gon(trong_gui) or y[0].startswith('- Gửi:')]
        if a: y.append('- Cơ quan liên quan: ' + ', '.join(a))
        y = '\n'.join(y)
        if len(y) > L.Y_CHI_DAO_TOI_DA: return None, 'y_dai'
        u = L.them_y_chi_dao(u0, L.chuan_y_chi_dao(y))
    t = che_so(t, u, n); t, ten = che_noi_gui(t, u, n); t = CHE_THEM(che_ten_co_quan(t, ten), u, n); t, _ = M16.lam_trong(t, u)
    a, b = D.con_lai(t, u, c['ngay_ban_hanh'])
    if a: t = che_ten_co_quan(t, a); n['cuu_bang_de_trong'] += 1; a, b = D.con_lai(t, u, c['ngay_ban_hanh'])
    if a or b: return None, 'con_co_ten'
    if not re.search(r'N[ơo]i\s+nh[ậa]n\s*:', t) or './.' not in t: return None, 'cut'
    if D.co_lap(t): return None, 'lap_sau_khi_che'
    than = t[t.find(', ngày '):t.find('Nơi nhận:')]
    k = len(re.findall(r'ngày\s+…\s+tháng\s+…\s+năm\s+…|…(?:\s*/\s*…)*', than))   # một ngày hay một số hiệu để trống tính là một chỗ
    if k > max(4, len(than.split()) / 12): return None, 'qua_nhieu_cho_trong'
    while D.so_token(u + t) > D.TOI_DA_TOKEN:   # như m21: bỏ bớt văn bản nhiễu trong tư liệu, không cắt bài
        nh = [l for l in re.findall(r'(?m)^- .+ của .+: .+$', u[u.find('Tư liệu tra cứu'):u.find('Bộ máy tại ngày')]) if not any(k in t for k in re.findall(r'\d+/\d{4}/[\w-]+', l)[:1])]
        if not nh: return None, 'dai'
        u = u.replace('\n' + nh[-1], '', 1)
    if SN.ngoai(u, t): t, _ = M16.lam_trong(che_so(t, u, n), u)   # văn bản vừa bỏ khỏi tư liệu mà bài còn dẫn (số bị ngắt dòng)
    return {'messages': [{'role': 'system', 'content': D.HE}, {'role': 'user', 'content': u}, {'role': 'assistant', 'content': t}]}, None

def rang(r):
    """Răng của m21 cộng ba răng mới. Sai một dòng là dừng, không ghi tệp."""
    u, t = r['messages'][1]['content'], r['messages'][2]['content']; so = re.search(r'Số, ký hiệu: (.+)', u)[1]; ng = re.search(r'Ngày ban hành: (.+)', u)[1]
    assert re.search(r'Số: ' + re.escape(so) + r' (?!\[)[^\n,]{1,40}, ' + re.escape(ng), t), ('phần đầu lệch lời yêu cầu', t[:300])
    assert t.count('Nơi nhận:') == 1 and t.endswith('[Họ và tên]') and not D.co_lap(t), t[-300:]
    y = u.find(MO_Y); assert y < 0 or not L.kiem_bo_sot(t, u[y + 6:u.find('Viết đủ các thành phần')]), ('ý chỉ đạo có dữ kiện mà bài mẫu không có', L.kiem_bo_sot(t, u[y + 6:u.find('Viết đủ các thành phần')]))
    x = SN.ngoai(u, t); assert not x, ('còn số ngoài đầu vào', x)
    RANG_THEM(u, t)
    m = khoi_gui(t); a = M16.chuan(_gon(thong_tin(u))); assert 'Kính gửi' not in t[:900] or m and m.group(1).strip(), ('nơi gửi hỏng', t[:600])
    if m: assert all(M16.chuan(M16.loi_ten(z.group(0))) in a or M16.chuan(z.group(0)) in a for z in M16.RE_TU_DIEN.finditer(m.group(1))), ('nơi gửi không được giao', m.group(0))

def main():
    R, tk = D.nguon(); out = {'train': [], 'valid': []}; vb = {'train': set(), 'valid': set()}; loai, kd, ly, n = (collections.Counter() for _ in range(4))
    for c in R:
        s = 'valid' if int(hashlib.sha1(c['docid'].encode()).hexdigest(), 16) % 100 < 4 else 'train'; so = D.SO_BAN[c['loai_van_ban']] if s == 'train' else 1; rng = random.Random('m23' + c['docid']); v6.rng.seed('m23' + c['docid'])
        co = 0; da = set()
        for k in (['Y', 'N'] if rng.random() < 0.5 else ['N', 'Y']) * 3:
            if co >= so: break
            r, l = bai(c, k, rng, n)
            if r is None: ly[k + ':' + l] += 1; continue
            khoa = r['messages'][1]['content']
            if khoa in da: continue
            try: rang(r)
            except AssertionError as e:
                if e.args and e.args[0][0] == 'ý chỉ đạo có dữ kiện mà bài mẫu không có': ly[k + ':bo_sot_y'] += 1; continue   # tên vừa để trống lại có trong ý: bỏ dòng này
                raise
            da.add(khoa); co += 1; out[s].append(r); vb[s].add(c['docid']); kd[s + ':' + k] += 1; loai[s + ':' + c['loai_van_ban']] += 1
    assert not vb['train'] & vb['valid']
    de_y = {re.search(r'Số, ký hiệu: (.+)\n- Ngày ban hành: (.+)', json.loads(l)['de']).groups() for l in open('m21/de_y.jsonl', encoding='utf-8')} if os.path.exists('m21/de_y.jsonl') else set()
    for r in out['train']: assert re.search(r'Số, ký hiệu: (.+)\n- Ngày ban hành: (.+)', r['messages'][1]['content']).groups() not in de_y, 'bài học trùng đề kiểm'
    os.makedirs(RA, exist_ok=True); random.Random(20261225).shuffle(out['train'])
    for s, x in out.items(): open(f'{RA}/{s}.jsonl', 'w', encoding='utf-8').write(''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in x))
    x = open(f'{RA}/train.jsonl', encoding='utf-8').read().splitlines(True)
    for p in range(SO_PHAN):
        os.makedirs(f'{RA}/phan_{p + 1}', exist_ok=True); open(f'{RA}/phan_{p + 1}/train.jsonl', 'w', encoding='utf-8').writelines(x[p::SO_PHAN])
        for f in ('valid', 'test'): open(f'{RA}/phan_{p + 1}/{f}.jsonl', 'w', encoding='utf-8').write(open(f'{RA}/valid.jsonl', encoding='utf-8').read())
    T = [D.so_token(r['messages'][1]['content'] + r['messages'][2]['content']) for r in out['train']]; dich = sum(D.so_token(r['messages'][2]['content']) - 40 for r in out['train'])
    kq = {'nguon': dict(tk), 'van_ban': {s: len(x) for s, x in vb.items()}, 'dong': {s: len(x) for s, x in out.items()}, 'kieu': dict(kd), 'loai': dict(loai), 'bo': dict(ly), 'va': dict(n), 'token_dai_nhat': round(max(T)), 'token_dich': round(dich),
          'sha_train': hashlib.sha256(open(f'{RA}/train.jsonl', 'rb').read()).hexdigest()[:16], 'sha_valid': hashlib.sha256(open(f'{RA}/valid.jsonl', 'rb').read()).hexdigest()[:16]}
    json.dump(kq, open(f'{RA}/thong_ke.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print(json.dumps(kq, ensure_ascii=False))
if __name__ == '__main__': main()
