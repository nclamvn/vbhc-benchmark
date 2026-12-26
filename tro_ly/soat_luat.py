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
    def loi(loai, nang, doan, vi, dung=''):
        if (loai, vi) not in co: co.add((loai, vi)); ra.append({'loai': loai, 'nang': nang, 'chu': re.sub(r'\s+', ' ', doan).strip()[:200], 'vi_sao': vi, 'dung_la': dung})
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
            if not re.search(r'không còn|thôi|bỏ|trước đây|trước ngày|giải thể|kết thúc', t[max(0, m.start() - 60):m.end()]) or 'cấp tỉnh' in m[0]: loi('sai_toa', 'nặng', m[0], 'từ 01/7/2025 không còn Tòa án nhân dân cấp huyện', 'Tòa án nhân dân khu vực (Điều 35 Bộ luật Tố tụng dân sự, sửa bởi Luật số 85/2025/QH15)')
    for m in re.finditer(r'[Áá]n lệ (?:số )?(\d+)(?:/(\d{4})/AL)?', t):
        r = next((k for k, s in kho.so.items() if k[:2] == 'AL' and int(k[2:]) == int(m[1])), None)
        if not r: loi('an_le_ngoai_kho', 'nhẹ', t[max(0, m.start() - 40):m.end() + 60], f'Án lệ số {m[1]} chưa có trong kho: cần người tra bản gốc')
        elif m[2] and m[2] != kho.so[r]['so'].split('/')[1]: loi('an_le_sai_nam', 'nặng', m[0], f"đúng là {kho.so[r]['ten']}")
    if sk:
        van, bang = V.phan_tich(sk, kho); hop = {V.so(v) for b in bang for v in b['phan'].values()} | {x for b in bang for s in b['buoc'] for x in re.findall(r'\d+(?:,\d+)?', s)} | set(re.findall(r'\d+(?:,\d+)?', sk.get('de', '')))
        for v in van: hop |= set(re.findall(r'\d+(?:,\d+)?', v['ket_luan']))
        gan = lambda x: any(abs(float(x.replace(',', '.')) - float(h.replace(',', '.'))) <= .1 for h in hop); dv = re.escape(sk['tai_san'].get('don_vi', 'm²')); lech = []
        for m in re.finditer(rf'(?<![\d/.])(\d+(?:[.,]\d+)?)\s*(?:{dv}|m2)', t):
            if not gan(m[1].replace('.', ',')): lech.append((m[1], t[max(0, m.start() - 70):m.end()]))
        for x, d in lech[:6]: loi('so_chia_sai', 'nặng', d, f'{x} {sk["tai_san"].get("don_vi", "m²")} không ra từ phép chia nào', 'xem bảng phần mềm tính')
        for v in van:
            if v['dau'] and not re.search(v['dau'], t): loi('bo_sot', 'nặng' if v['ma'].startswith(('bat_buoc', 'the_chap', 'ban_', 'toa')) else 'nhẹ', '', f"chưa nói tới: {v['ten']}", v['ket_luan'][:200])
    return ra
