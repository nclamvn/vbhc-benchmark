"""Soát một câu trả lời pháp lý (QĐ-77), không dùng mô hình: luật có thật không, điều có thật không, điều đó có nói điều được gán cho nó không, lời trích có đúng chữ không,
luật có hiệu lực vào ngày của sự việc không, tòa có còn tồn tại không, số chia có khớp bảng phần mềm tính không, có bỏ sót vấn đề nào không.
soat(câu trả lời, kho, ngày hỏi, sự kiện=None) → [{'loai', 'nang', 'chu', 'vi_sao', 'dung_la'}]. Chỗ không chắc thì xếp "nhẹ"."""
import re
import vu_viec as V
TEN = (('to_tung', r'Bộ luật [Tt]ố tụng [Dd]ân sự|BLTTDS'), ('dan_su', r'Bộ luật [Dd]ân sự|BLDS'), ('dat_dai', r'Luật [Đđ]ất đai|LĐĐ'), ('hon_nhan', r'Luật [Hh]ôn nhân và [Gg]ia đình|Luật HNGĐ'))
RE_LUAT = re.compile('(?:' + '|'.join(f'(?P<{k}>{r})' for k, r in TEN) + r')(?:\s*(?:\(sửa đổi\)\s*)?(?:số\s*)?(?P<so>\d+/\d{4}/QH\d+))?(?:\s*,?\s*(?:năm\s*)?(?P<nam>(?:19|20)\d\d))?')
RE_DIEU = re.compile(r'(?:khoản\s+(?P<k>\d+)\s+)?[Đđ]iều\s+(?P<d>\d+[a-z]?)(?!\w)(?!\s*(?:kiện|tra))')
_tu = lambda s: re.findall(r'\w+', s.lower()); _cap = lambda s: {a + ' ' + b for a, b in zip(_tu(s), _tu(s)[1:])}; _gon = lambda s: ' '.join(_tu(s))


def nhan_luat(m, kho, hoi):
    """Kết quả khớp RE_LUAT → (mã, lỗi)."""
    lv = next(k for k, _ in TEN if m[k])
    if m['so']:
        ma = next((k for k, s in kho.so.items() if s['so'] == m['so']), None); return (ma, None) if ma else (None, f"không có luật nào số {m['so']} trong sổ")
    if m['nam']:
        co = [(k, s) for k, s in kho.so.items() if s['linh_vuc'] == lv and k[-4:].isdigit() and '_' not in k]; ma = next((k for k, _ in co if k.endswith(m['nam'])), None)
        if ma: return ma, None
        gan = min(co, key=lambda x: abs(int(x[0][-4:]) - int(m['nam']))); return None, (f"không có {m[lv]} năm {m['nam']}", kho.so[gan[0]]['ten'])
    return kho.luat_luc(lv, hoi), None


def soat(chu, kho, hoi='2026-12', sk=None):
    ra = []; co = set(); t = re.sub(r'[*_`]{1,3}', '', chu)
    def dong(i): return t[t.rfind('\n', 0, i) + 1:(t + '\n').find('\n', i)].strip()
    def loi(loai, nang, doan, vi, dung='', o=None):
        d = dong(o) if o is not None else next((x.strip() for x in t.split('\n') if doan and doan.strip()[:60] in x), '')
        if (loai, vi, d) not in co: co.add((loai, vi, d)); ra.append({'dong': d, 'loai': loai, 'nang': nang, 'chu': re.sub(r'\s+', ' ', doan).strip()[:200], 'vi_sao': vi, 'dung_la': dung})
    for cau in re.split(r'(?<=[.;!?])\s+(?=[A-ZĐÀ-Ỵ•\-"“])|\n+', t):
        L = list(RE_LUAT.finditer(cau)); ma_cuoi = None
        for m in L:
            ma, e = nhan_luat(m, kho, hoi)
            if e: loi('luat_khong_co', 'nặng', cau, e[0] if isinstance(e, tuple) else e, f"gần nhất là {e[1]}" if isinstance(e, tuple) else '')
        D = list(RE_DIEU.finditer(cau))
        for i, m in enumerate(D):
            sau = next((l for l in L if l.start() >= m.end() and not re.search(r'[.;]\s', cau[m.end():l.start()]) and l.start() - m.end() < 60), None); truoc = [l for l in L if l.end() <= m.start()]; l = sau or (truoc[-1] if truoc and m.start() - truoc[-1].end() < 60 else None)
            if not l: continue
            ma, e = nhan_luat(l, kho, hoi)
            if not ma or ma not in {r['ma'] for r in kho.R.values()}: continue
            r = kho.dieu(ma, m['d']); ten = kho.so[ma]['ten']
            if not r: loi('dieu_khong_co', 'nặng', cau, f"{ten} không có Điều {m['d']}"); continue
            if m['k'] and not re.search(rf"(?m)^\s*{m['k']}\. ", r['noi_dung']): loi('khoan_khong_co', 'nặng', cau, f"Điều {m['d']} {ten} không có khoản {m['k']}")
            het = D[i + 1].start() if i + 1 < len(D) else len(cau); c = re.search(r'quy định (?:về|rằng|:)?\s*([^.;:\n"“]{12,170})', cau[m.end():max(het, m.end())])
            if c:
                a = _cap(c[1]); noi = _cap(r['ten_dieu'] + ' ' + r['noi_dung'])
                if len(a) >= 3 and len(a & noi) / len(a) < .62:
                    tot = max((x for x in kho.R.values() if x['ma'] == ma), key=lambda x: (len(a & _cap(x['ten_dieu'])) / len(a), len(a & _cap(x['noi_dung'])))); p = len(a & _cap(tot['ten_dieu'] + ' ' + tot['noi_dung'])) / len(a)
                    loi('sai_noi_dung', 'nặng' if p >= .7 or len(a & noi) / len(a) < .3 else 'nhẹ', cau, f"Điều {m['d']} {ten} là \"{r['ten_dieu']}\", không phải \"{c[1].strip()[:90]}\"", f"nội dung đó ở Điều {tot['dieu']} ({tot['ten_dieu']})" if p >= .7 else '')
            elif re.search(r'[(\[][^()\[\]]{0,25}$', cau[:m.start()]) and i == 0:   # "… là 30 năm (Điều 620 …)": điều dẫn trong ngoặc phải nói về ý đứng trước nó
                a = _cap(re.split(r'[:→]\s', cau[:m.start()].rsplit('(', 1)[0])[-1]); noi = _cap(r['ten_dieu'] + ' ' + r['noi_dung'])
                if len(a) >= 6 and len(a & noi) / len(a) < .3:
                    tot = max((x for x in kho.R.values() if x['ma'] == ma), key=lambda x: len(a & _cap(x['ten_dieu'] + ' ' + x['noi_dung'])) / len(a) + .5 * len(a & _cap(x['ten_dieu'])) / len(a)); p = len(a & _cap(tot['ten_dieu'] + ' ' + tot['noi_dung'])) / len(a)
                    if p >= .55: loi('sai_noi_dung', 'nặng', cau, f"Điều {m['d']} {ten} là \"{r['ten_dieu']}\", không nói về ý này", f"xem Điều {tot['dieu']} ({tot['ten_dieu']})")
            if sk:   # luật chưa có hiệu lực lúc giao dịch
                for b in sk.get('mua_ban') or []:
                    if ma == 'BLDS2015' and V.khoa(b['ngay']) < (2017, 1, 1) and m['d'] in ('117', '122', '129', '500', '501', '502', '503') and not re.search(r'Điều 688|chuyển tiếp|[Áá]n lệ (?:số )?55', t):
                        loi('sai_thoi_diem', 'nặng', cau, f"{ten} có hiệu lực từ 01/01/2017, giao dịch lập tháng {V.viet_ngay(b['ngay'])}; muốn áp dụng phải qua Điều 688 hoặc Án lệ số 55/2022/AL")
            n = re.search(r'hiệu lực[^.;]{0,20}?thời điểm\s*(?:năm\s*)?(\d{4})', cau)
            if n and kho.so[ma]['tu'] and V.khoa(kho.so[ma]['tu'])[0] > int(n[1]): loi('sai_thoi_diem', 'nặng', cau, f"{ten} chưa có hiệu lực năm {n[1]}")
    kh = _gon(' '.join(r['noi_dung'] for r in kho.R.values() if not r.get('tom_tat')))
    for q in re.findall(r'[“"]([^”"\n]{40,})[”"]', t):
        a, d = _cap(re.sub('BLDS', 'Bộ luật Dân sự', q)), _cap((sk or {}).get('de', ''))
        if _gon(q) not in kh and len(a & d) < .6 * len(a): loi('trich_sai', 'nặng', q, 'lời đặt trong ngoặc kép không trùng chữ với văn bản nào trong kho')
    if V.khoa(hoi) >= (2025, 7, 0):
        for m in re.finditer(r'(?:Tòa án nhân dân|TAND|Tòa án)\s+(?:cấp\s+)?huyện[^.;\n]{0,90}', t):
            if not re.search(r'không còn|thôi|bỏ|trước đây|trước ngày|giải thể|kết thúc', t[max(0, m.start() - 60):m.end()]) or 'cấp tỉnh' in m[0]: loi('sai_toa', 'nặng', m[0], 'từ 01/7/2025 không còn Tòa án nhân dân cấp huyện', 'Tòa án nhân dân khu vực (Điều 35 Bộ luật Tố tụng dân sự, sửa bởi Luật số 85/2025/QH15)', m.start())
    for m in re.finditer(r'[Áá]n lệ (?:số )?(\d+)(?:/(\d{4})/AL)?', t):
        r = next((k for k, s in kho.so.items() if k[:2] == 'AL' and int(k[2:]) == int(m[1])), None)
        if not r: loi('an_le_ngoai_kho', 'nhẹ', t[max(0, m.start() - 40):m.end() + 60], f'Án lệ số {m[1]} chưa có trong kho: cần người tra bản gốc')
        elif m[2] and m[2] != kho.so[r]['so'].split('/')[1]: loi('an_le_sai_nam', 'nặng', m[0], f"đúng là {kho.so[r]['ten']}")
    for m in re.finditer(r'[Áá]n lệ (?:số )?26[^.\n]{0,160}', t):   # án lệ 26 chỉ nói về bất động sản
        if re.search(r'(?<!bất )động sản|10 năm|tiền gửi', m[0]): loi('an_le_sai_noi_dung', 'nặng', m[0], 'Án lệ số 26/2018/AL chỉ nói về thời hiệu chia di sản là bất động sản, không nói về động sản', '', m.start())
    if sk:
        van, bang = V.phan_tich(sk, kho); ten = {d['ten'] for d in sk['nguoi']} | {b['ben_mua'] for b in sk.get('mua_ban') or []}; SO = r'(?<![\d/.,])(\d{1,3}(?:\.\d{3})+(?:,\d+)?|\d+(?:[.,]\d+)?)\s*(?:' + re.escape(sk['tai_san'].get('don_vi', 'm²')) + '|m2)'
        # số nào được nói về ai: gom từ đề, kết luận của phần mềm và tổng phần được hưởng
        tong = {n: {V.so(b['phan'][n]) for b in bang if n in b['phan']} for n in ten}; cua = {n: {V.so(b['phan'][n]) for b in bang if n in b['phan']} for n in ten}; chung = set()
        for c in re.split(r'(?<=[.;])\s+|\n', ' '.join(v['ket_luan'] for v in van) + '\n' + sk.get('de', '') + '\n' + '\n'.join(x for b in bang if b['ma'] != 'chung' for x in b['buoc'])):
            for x in re.findall(SO, c):
                chung.add(x)
                for n in ten:
                    if re.search(rf'(?<!\w){re.escape(n)}(?!\w)', c): cua[n].add(x)
        gan = lambda x, tap: any(abs(V.doc_so(x) - V.doc_so(h)) <= .1 for h in tap); het = chung.union(*cua.values())
        for m in re.finditer(SO, t):
            x = m[1]; L = dong(m.start()); a = t[max(t.rfind('\n', 0, m.start()) + 1, m.start() - 60):m.start()]; ai = [(a.rfind(z[0]), n) for n in ten for z in [re.findall(rf'(?<!\w){re.escape(n)}(?!\w)', a)] if z]
            if not gan(x, het): loi('so_chia_sai', 'nặng', a + m[0], f'{x} {sk["tai_san"].get("don_vi", "m²")} không ra từ phép chia nào', 'xem bảng phần mềm tính', m.start())
            elif (z := re.match(r'^\W*(' + '|'.join(map(re.escape, sorted(ten, key=len, reverse=True))) + r')\W{0,8}[:=→]\W*' + re.escape(m[1]) + r'\s*\S{0,3}\W*(?:\([^)]*\))?\W*$', L)) and not gan(x, tong[z[1]]): loi('so_chia_sai', 'nặng', L, f'tổng phần của {z[1]} không phải {x} {sk["tai_san"].get("don_vi", "m²")}', 'xem bảng phần mềm tính', m.start())
            elif ai and re.fullmatch(r'\w+\W{1,4}(?:[^\d,;.:]{0,30}\s)?(?:chỉ có|có|được|sở hữu|hưởng|nhận)(?!\w)[^\d,;.:]{0,45}', a[max(ai)[0]:]) and not gan(x, cua[max(ai)[1]]): loi('so_chia_sai', 'nặng', a + m[0], f'{max(ai)[1]} không gắn với con số {x} {sk["tai_san"].get("don_vi", "m²")}', 'xem bảng phần mềm tính', m.start())
        co_ng = {(t, x) for b in bang for t, x, _, _ in b['nguon']}; chet = [d['ten'] for d in sk['nguoi'] if d.get('mat')]; tim = lambda n, c: re.search(rf'(?<!\w){re.escape(n)}(?!\w)', c)
        for m in re.finditer(r'không (?:được|có)(?: quyền)? (?:hưởng|phần|nhận|chia)|không phải (?:là )?(?:người|hàng) thừa kế', t):   # nói người có phần là không có phần
            d0 = max(t.rfind('\n', 0, m.start()), t.rfind('. ', 0, m.start())) + 1; d1 = min(x for x in (t.find('\n', m.end()), t.find('. ', m.end()), len(t)) if x >= 0); truoc, sau = t[d0:m.start()], t[m.end():d1]
            if truoc.count('"') % 2 or truoc.count('“') > truoc.count('”') or re.search(r'\bnói\b|cho rằng|lập luận', truoc): continue
            ai = [n for n in ten if tim(n, truoc)]
            if not ai: continue
            n = max(ai, key=lambda x: [z.start() for z in re.finditer(rf'(?<!\w){re.escape(x)}(?!\w)', truoc)][-1]) if not re.search(r'là (?:vợ|chồng|con|mẹ|cha)', truoc) else min(ai, key=lambda x: tim(x, truoc).start()); nguon = [x for x in chet if x != n and (tim(x, sau) or tim(x, truoc) and re.search(rf'di sản (?:của|từ) (?:ông |bà |cụ )?{re.escape(x)}', truoc))]
            if (any((n, x) in co_ng for x in nguon) if nguon else any(n in b['phan'] for b in bang)) and not re.search(r'theo di chúc|ngoài|trong di chúc', sau[:40]): loi('mau_thuan', 'nặng', t[d0:d1], f"{n} có phần theo phép chia, bài lại nói không có", 'xem phần của từng người do phần mềm tính', m.start())
        for v in van:
            if v['dau'] and not all(re.search(x, t, re.I) for x in ([v['dau']] if isinstance(v['dau'], str) else v['dau'])): loi('bo_sot', 'nặng' if v['ma'].startswith(('bat_buoc', 'the_chap', 'ban_', 'toa')) else 'nhẹ', '', f"chưa nêu điểm chính của: {v['ten']}", v['ket_luan'][:200]); ra[-1]['ma'] = v['ma']
    return ra


def va(chu, loi, van, soat_lai=None):
    """Chữa bằng phần mềm, không gọi lại mô hình: dòng sai tòa thì thay bằng kết luận đã kiểm; dòng sai luật, sai số thì bỏ; vấn đề bị bỏ sót thì thêm nguyên kết luận. Trả (bài mới, danh sách việc đã làm)."""
    V_ = {v['ma']: v for v in van}; L = chu.split('\n'); da = []; gon = lambda s: re.sub(r'\s+', ' ', re.sub(r'[*_`]{1,3}', '', s)).strip(); toa = False
    L = [None if re.match(r'\W*(?:\(?Phần mềm sẽ tự (?:điền|gắn)|Kết quả đã kiểm\W)', l) else l for l in L]; L = [l for l in L if l is not None and l.strip() not in ('---', '***')]   # lời nhắc nội bộ lọt ra bài
    if any(re.match(r'\s*\|.*\|\s*$', l) for l in L):   # bảng là việc của phần mềm: mô hình từng tự kẻ bảng sai dù đã dặn (đề 2, 27/12)
        L = [None if re.match(r'\s*\|.*\|\s*$', l) and '[BẢNG CHIA]' not in l else l for l in L]; da.append('bỏ: bảng mô hình tự kẻ')
    for e in loi:
        if e['nang'] != 'nặng' or not e.get('dong'): continue
        for i, l in enumerate(L):
            if l is None or gon(l) != gon(e['dong']): continue
            dau = re.match(r'\s*(?:>\s*)?(?:[-•*]\s+|\d+\.\s+)?', l)[0]
            if e['loai'] == 'sai_toa' and not toa and 'toa' in V_: L[i] = dau + V_['toa']['ket_luan']; toa = True
            else: L[i] = None
            da.append(('thay' if L[i] else 'bỏ') + f": {gon(e['dong'])[:120]} ({e['vi_sao']})"); break
    s = re.sub(r'\n{3,}', '\n\n', '\n'.join(l for l in L if l is not None)); loi = soat_lai(s) if soat_lai else loi; them = [e for e in loi if e['loai'] == 'bo_sot' and e.get('ma') in V_]
    if them: s += '\n\n**Điểm phần mềm bổ sung vì bài viết chưa nêu đủ**\n\n' + '\n'.join(f"- {V_[e['ma']]['ten']}: {V_[e['ma']]['ket_luan']} Căn cứ: {V_[e['ma']]['can_cu_ten']}." for e in them); da += [f"thêm: {V_[e['ma']]['ten']}" for e in them]
    return s, da
