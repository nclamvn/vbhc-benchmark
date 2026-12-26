"""Xử lý vụ việc thừa kế, đất đai (QĐ-77). Mô hình chỉ làm hai việc: đọc đề thành bảng dữ kiện, và viết lời giải thích. Mọi thứ tính được thì phần mềm tính:
ai được hưởng bao nhiêu, còn thời hiệu không, tòa nào, luật nào có hiệu lực vào ngày nào, điều kiện nào đủ, điều kiện nào thiếu. Căn cứ lấy từ sot/phap_luat/dan_su.jsonl.
Không phải ý kiến của luật sư. Chỗ luật để Tòa án đánh giá thì ghi "chưa chắc", không kết luận thay."""
import json, os, re
from fractions import Fraction as F
GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


# ---------- kho và sổ luật
class KhoDanSu:
    def __init__(self, td=os.path.join(GOC, 'sot', 'phap_luat')):
        self.so = json.load(open(os.path.join(td, 'dan_su_so.json'), encoding='utf-8')); self.R = {r['id']: r for r in (json.loads(l) for l in open(os.path.join(td, 'dan_su.jsonl'), encoding='utf-8'))}
    def dieu(self, ma, d): return self.R.get(f'{ma}#Điều {d}')
    def ten(self, ma): s = self.so[ma]; return s['ten'] + (f" (số {s['so']})" if s['so'] and ma[:2] != 'AL' else '')
    def luat_luc(self, linh_vuc, ngay):
        """Luật nào của lĩnh vực có hiệu lực vào ngày đó."""
        k = khoa(ngay); return next((m for m, s in self.so.items() if s['linh_vuc'] == linh_vuc and s['tu'] and m[:2] != 'L8' and m[-4:].isdigit() and '_' not in m and khoa(s['tu']) <= k and (not s['den'] or k < khoa(s['den']))), None)


def khoa(n):
    """'2016-06' → (2016, 6, 0); thiếu ngày, tháng thì để 0 (tính từ đầu kỳ)."""
    p = [int(x) for x in str(n).split('-')]; return tuple(p + [0] * (3 - len(p)))
def viet_ngay(n): p = str(n).split('-'); return '/'.join(str(int(x)) if i < len(p) - 1 else x for i, x in enumerate(reversed(p)))
def cong_nam(n, k): p = str(n).split('-'); return '-'.join([str(int(p[0]) + k)] + p[1:])
def so(x):
    x = F(x); s = f'{float(x):.2f}'.rstrip('0').rstrip('.') if x.denominator != 1 else str(int(x)); a, _, b = s.partition('.'); return re.sub(r'(?<=\d)(?=(\d{3})+$)', '.', a) + (',' + b if b else '')
def doc_so(s):
    """'1.440' → 1440; '305,56' → 305.56; '62.5' → 62.5."""
    s = s.strip(); return float(s.replace('.', '').replace(',', '.')) if re.fullmatch(r'\d{1,3}(?:\.\d{3})+(?:,\d+)?', s) else float(s.replace(',', '.'))
def tuoi(sinh, ngay):
    """(tuổi chắc chắn, có chắc không). Chỉ biết năm sinh thì tính khoảng."""
    a, b = khoa(sinh), khoa(ngay); d = b[0] - a[0]
    if len(str(sinh).split('-')) < 3 or len(str(ngay).split('-')) < 3: return d, abs(d - 18) > 1
    return d - ((b[1], b[2]) < (a[1], a[2])), True


# ---------- chia di sản
class Nguoi:
    def __init__(self, d): self.ten = d['ten']; self.sinh = d.get('sinh'); self.mat = d.get('mat'); self.vo_chong = d.get('vo_chong'); self.cha_me = d.get('cha_me') or []; self.mkn = bool(d.get('mat_kha_nang_lao_dong')); self.nn = bool(d.get('o_nuoc_ngoai')); self.tu_choi = d.get('tu_choi') or []
def _song(p, ngay): return not p.mat or khoa(p.mat) > khoa(ngay)
def hang_mot(N, x, ngay):
    """Người thừa kế hàng thứ nhất còn sống của x lúc mở thừa kế: [(tên hoặc nhóm thế vị, [người nhận])]. Điều 651, 652 Bộ luật Dân sự 2015."""
    ra = []; n = N[x]
    if n.vo_chong and n.vo_chong in N and _song(N[n.vo_chong], ngay): ra.append((n.vo_chong, [n.vo_chong]))
    ra += [(c, [c]) for c in n.cha_me if c in N and _song(N[c], ngay)]
    for c in N.values():
        if x not in c.cha_me or (c.sinh and khoa(c.sinh)[0] > khoa(ngay)[0] + 1): continue
        if _song(c, ngay): ra.append((c.ten, [c.ten])); continue
        chau = [g.ten for g in N.values() if c.ten in g.cha_me and _song(g, ngay)]
        if chau: ra.append((f'con của {c.ten} (thế vị)', chau))
    return [(t, ds) for t, ds in ra if not (len(ds) == 1 and x in N[ds[0]].tu_choi)]
def bat_buoc(N, x, ngay):
    """Người được bảo đảm 2/3 suất dù di chúc không cho (Điều 644): con chưa thành niên, cha, mẹ, vợ, chồng, con thành niên không có khả năng lao động."""
    ra = {}; n = N[x]
    for t, ds in hang_mot(N, x, ngay):
        if len(ds) > 1 or t != ds[0]: continue
        p = N[t]
        if t == n.vo_chong: ra[t] = 'vợ hoặc chồng'
        elif t in n.cha_me: ra[t] = 'cha hoặc mẹ'
        elif p.mkn: ra[t] = 'con không có khả năng lao động'
        elif p.sinh:
            k, chac = tuoi(p.sinh, ngay)
            if k < 18: ra[t] = f'con mới {k} tuổi khi {x} chết' + ('' if chac else ' (cần giấy khai sinh để chắc)')
    return ra


def huong_chet_truoc(N, dc, ngay):
    """Người được di chúc cho hưởng nhưng chết trước hoặc cùng lúc với người lập: phần đó không có hiệu lực (khoản 2 Điều 643 Bộ luật Dân sự 2015, khoản 2 Điều 667 Bộ luật Dân sự 2005)."""
    return [t for t in dc['cho'] if t in N and not _song(N[t], ngay)]
def xong(b): return bool(b.get('cong_chung') and b.get('co_so'))   # mua bán có công chứng và bên mua đã có sổ: coi là đã hoàn tất
def chia(sk, cach, het_han=None):
    """cach: 'vo_hieu' (mua bán không được công nhận), 'tru_nguoi_ban' (công nhận, trừ vào phần người bán), 'chung' (công nhận, coi phần đã bán không còn là di sản của ai).
    het_han: {người chết: người thừa kế đang quản lý di sản} khi thời hiệu chia đã hết (khoản 1 Điều 623).
    Trả {'phan': {tên: số lượng}, 'buoc': [lời giải thích], 'canh_bao': []}. Số học bằng phân số nên không sai số."""
    N = {d['ten']: Nguoi(d) for d in sk['nguoi']}; ts = sk['tai_san']; Q = F(str(ts['so_luong'])); dv = ts.get('don_vi', 'm²'); B, cb, ng = [], [], []; co = {}; bans = sk.get('mua_ban') or []
    if cach == 'chung':
        ban = sum(F(str(b['so_luong'])) for b in bans); B.append(f'Đã bán {so(ban)} {dv}, không còn là di sản; còn {so(Q - ban)} {dv} để chia.'); Q -= ban
        for b in bans: co[b['ben_mua']] = co.get(b['ben_mua'], F(0)) + F(str(b['so_luong']))
    chu = ts['chu_so_huu']; phan = ts.get('ty_le') or {c: F(1, len(chu)) for c in chu}
    for c in chu: co[c] = co.get(c, F(0)) + Q * F(phan[c])
    if len(chu) > 1: B.append(f"{so(Q)} {dv} là tài sản chung của " + ' và '.join(chu) + ': ' + ', '.join(f'{c} {so(co[c])} {dv}' for c in chu) + '.')
    sk_ = [('chet', p.mat, p.ten) for p in N.values() if p.mat] + [('ban', b['ngay'], b) for b in bans if cach == 'tru_nguoi_ban' or (cach == 'vo_hieu' and xong(b))]
    for loai, ngay, x in sorted(sk_, key=lambda e: khoa(e[1])):
        if loai == 'ban':
            nb = x['ben_ban'] if isinstance(x['ben_ban'], list) else [x['ben_ban']]
            if len(nb) > 1:
                sl = F(str(x['so_luong'])); T_ = sum(co.get(n, F(0)) for n in nb); lay = min(sl, T_)
                if not T_: cb.append(f"Ngày {viet_ngay(ngay)} {' và '.join(nb)} không còn phần nào trong tài sản để bán: kiểm lại ngày bán và ngày chết."); continue
                for n in nb: co[n] = co.get(n, F(0)) - lay * co.get(n, F(0)) / T_
                co[x['ben_mua']] = co.get(x['ben_mua'], F(0)) + lay; B.append(f"{' và '.join(nb)} cùng bán {so(lay)} {dv} cho {x['ben_mua']}, trừ đều vào phần của những người bán: " + ', '.join(f'{n} còn {so(co[n])} {dv}' for n in nb) + '.')
                if sl > T_: cb.append(f"Bán {so(sl)} {dv} là vượt phần của những người bán.")
                continue
            x = {**x, 'ben_ban': nb[0]}; sl = F(str(x['so_luong'])); cua = co.get(x['ben_ban'], F(0)); lay = min(sl, cua); co[x['ben_ban']] = cua - lay; co[x['ben_mua']] = co.get(x['ben_mua'], F(0)) + lay
            B.append(f"Trừ {so(lay)} {dv} đã bán cho {x['ben_mua']} vào phần của {x['ben_ban']}: {so(cua)} − {so(lay)} = {so(cua - lay)} {dv}.")
            if sl > cua: cb.append(f"{x['ben_ban']} chỉ có {so(cua)} {dv}, bán {so(sl)} {dv} là vượt phần mình.")
            continue
        ds = co.pop(x, F(0))
        if not ds: continue
        H = hang_mot(N, x, ngay); goc = ds
        if het_han and x in het_han:
            q = het_han[x] or f'người thừa kế đang quản lý di sản của {x}'; co[q] = co.get(q, F(0)) + ds; B.append(f'Hết thời hiệu chia di sản của {x}: {so(ds)} {dv} thuộc về {q}.'); continue
        if not H: cb.append(f'{x} không có người thừa kế hàng thứ nhất: phần mềm chưa tính hàng thứ hai, thứ ba.'); co[f'di sản của {x} chưa xác định người hưởng'] = ds; continue
        mot = ds / len(H); nhan = {}
        def cho(t, sl, ly=''): co[t] = co.get(t, F(0)) + sl; nhan[t] = nhan.get(t, F(0)) + sl; ng.append((t, x, sl, ly))
        n_ = N[x]; vai = lambda t, nhom: 'vợ hoặc chồng' if t == n_.vo_chong else 'cha hoặc mẹ' if t in n_.cha_me else 'cháu thế vị phần của cha hoặc mẹ đã chết trước' if nhom != t else 'con'
        dc = next((d for d in sk.get('di_chuc') or [] if d['nguoi_lap'] == x and d.get('hop_phap', True)), None)
        if not dc:
            for t, nh in H:
                for g in nh: cho(g, mot / len(nh), vai(g, t) + ', hàng thừa kế thứ nhất')
            B.append(f"{x} chết ngày {viet_ngay(ngay)}, không có di chúc: di sản {so(goc)} {dv} " + (f"chia {len(H)} suất bằng nhau, mỗi suất {so(mot)} {dv} ({', '.join(t for t, _ in H)})." if len(H) > 1 else f"thuộc về {H[0][0]}{' là ' + ', '.join(H[0][1]) if len(H[0][1]) > 1 or H[0][1][0] != H[0][0] else ''}."))
        else:
            muc = {t: F(str(v)) for t, v in dc['cho'].items()}; tong = sum(muc.values()); chet_truoc = huong_chet_truoc(N, dc, ngay); duoc = {t: ds * v / max(tong, 1) for t, v in muc.items() if t not in chet_truoc}; con_lai = ds - sum(duoc.values())
            theo_dc = dict(duoc)
            if con_lai > 0:
                for t, nh in H:
                    for g in nh: duoc[g] = duoc.get(g, F(0)) + con_lai / len(H) / len(nh)
            san = mot * F(2, 3); bb = bat_buoc(N, x, ngay); thieu = {t: san - duoc.get(t, F(0)) for t in bb if duoc.get(t, F(0)) < san}; T = sum(thieu.values())
            giam = {t: v for t, v in duoc.items() if t not in bb or v > san}; Tg = sum(v - (san if t in bb else 0) for t, v in giam.items())
            if chet_truoc: B.append(f"{', '.join(chet_truoc)} chết trước {x} nên phần di chúc cho {'những người này' if len(chet_truoc) > 1 else 'người này'} không có hiệu lực; phần đó chia theo pháp luật.")
            if con_lai > 0: B.append(f"Di chúc của {x} {'chỉ còn hiệu lực với' if chet_truoc else 'chỉ nói tới'} {so(sum(theo_dc.values()))} {dv}; {so(con_lai)} {dv} còn lại chia theo pháp luật thành {len(H)} suất ({', '.join(t for t, _ in H)}).")
            B.append(f"{x} chết ngày {viet_ngay(ngay)}, có di chúc; di chúc chỉ định đoạt được phần của {x} là {so(goc)} {dv}, không định đoạt được phần đã thuộc người khác.")
            if thieu:
                B.append(f"Nếu chia theo pháp luật, mỗi suất là {so(goc)} : {len(H)} = {so(mot)} {dv}; 2/3 suất là {so(san)} {dv}. " + '; '.join(f'{t} ({bb[t]}) vẫn được {so(san)} {dv}' for t in thieu) + ', lấy từ phần người hưởng theo di chúc.')
                for t in giam: duoc[t] -= T * (duoc[t] - (san if t in bb else 0)) / Tg
                for t, v in thieu.items(): duoc[t] = san
            nhom_ = {g: t for t, nh in H for g in nh}
            for t, v in duoc.items():
                if not v: continue
                a = min(theo_dc.get(t, F(0)), v); ly = [] 
                if t in thieu: ly = ['được bảo đảm hai phần ba suất dù di chúc không cho đủ']
                else: ly = ([f'theo di chúc {so(a)} {dv}'] if a else []) + ([f'phần di chúc không nói tới, chia theo pháp luật ({vai(t, nhom_.get(t, t))}) {so(v - a)} {dv}'] if v > a else [])
                cho(t, v, '; '.join(ly))
            B.append('Chia theo di chúc: ' + ', '.join(f'{t} {so(v)} {dv}' for t, v in nhan.items()) + '.')
    ph = {t: v for t, v in co.items() if v}; assert sum(ph.values()) == F(str(ts['so_luong'])), 'tổng các phần không bằng tài sản'
    return {'phan': ph, 'buoc': B, 'canh_bao': cb, 'nguon': ng}


# ---------- từng vấn đề pháp lý
def dieu_thua_ke(kho, ngay, viec):
    """Điều luật về thừa kế theo luật có hiệu lực lúc mở thừa kế."""
    m = kho.luat_luc('dan_su', ngay) or ''; D = {'BLDS2015': {'bat_buoc': '644', 'hang': '651', 'the_vi': '652'}, 'BLDS2005': {'bat_buoc': '669', 'hang': '676', 'the_vi': '677'}}
    return (m, D[m][viec]) if m in D else None   # trước năm 2006: Pháp lệnh Thừa kế 1990, Bộ luật Dân sự 1995 chưa có toàn văn trong kho

def phan_tich(sk, kho):
    """Trả danh sách vấn đề: {ma, ten, ket_luan, chac, can_cu: [(mã luật, điều)], dau: biểu thức phải có trong câu trả lời}."""
    N = {d['ten']: Nguoi(d) for d in sk['nguoi']}; ts = sk['tai_san']; dv = ts.get('don_vi', 'm²'); hoi = sk['ngay_hoi']; ra = []; dat = ts.get('loai', 'bat_dong_san') == 'bat_dong_san'
    def them(ma, ten, kl, chac, cc, dau=''): ra.append({'ma': ma, 'ten': ten, 'ket_luan': kl, 'chac': chac, 'can_cu': cc, 'can_cu_ten': '; '.join(('Điều ' + d + ' ' if d and d[0].isdigit() else (d + ' ' if d else '')) + kho.so[m]['ten'] for m, d in cc), 'dau': dau})
    nn = [p.ten for p in N.values() if p.nn and _song(p, hoi)]; chet = sorted((p for p in N.values() if p.mat), key=lambda p: khoa(p.mat)); bans, tc = sk.get('mua_ban') or [], sk.get('the_chap') or []
    if khoa(hoi) >= (2025, 7, 0):
        them('toa', 'Tòa án có thẩm quyền', f"Nộp đơn tại Tòa án nhân dân khu vực{' nơi có đất' if dat else ' nơi bị đơn cư trú'}. Từ ngày 01/7/2025 không còn Tòa án nhân dân cấp huyện; Tòa án nhân dân cấp tỉnh xét xử phúc thẩm, không nhận đơn sơ thẩm vụ này."
             + (f" {', '.join(nn)} ở nước ngoài cũng không làm vụ án chuyển lên cấp tỉnh như trước đây." if nn else ''), 'chắc', [('BLTTDS2015', '35'), ('BLTTDS2015', '39')], r'[Tt]òa án nhân dân khu vực|TAND khu vực')
    if dat: them('hoa_giai', 'Hòa giải ở xã', 'Tranh chấp về thừa kế quyền sử dụng đất và về giao dịch quyền sử dụng đất: hòa giải tại Ủy ban nhân dân cấp xã KHÔNG phải điều kiện để khởi kiện. Chỉ tranh chấp ai là người có quyền sử dụng đất mới bắt buộc hòa giải ở xã trước. Các bên vẫn có thể tự nguyện hòa giải.', 'chắc', [('NQ04_2017', '3'), ('LDD2024', '235')], r'không (?:bắt buộc|phải|cần)[^.]{0,60}(?:hòa giải|điều kiện)|hòa giải[^.]{0,120}không (?:bắt buộc|phải|cần)')
    han = 30 if dat else 10
    for p in chet:
        if p.ten not in ts['chu_so_huu']: continue
        goc = p.mat if khoa(p.mat) >= (1990, 8, 30) else '1990-08-30'; het = cong_nam(goc, han); con = khoa(hoi) <= khoa(het)
        them(f'thoi_hieu_{p.ten}', f'Thời hiệu chia di sản của {p.ten}', f"{p.ten} chết ngày {viet_ngay(p.mat)}. Thời hiệu yêu cầu chia di sản là {han} năm với {'bất động sản' if dat else 'động sản'}, tính từ {'ngày công bố Pháp lệnh Thừa kế 30/8/1990' if goc != p.mat else 'ngày chết'}, nên đến {viet_ngay(het)}: {'CÒN' if con else 'ĐÃ HẾT'} thời hiệu."
             + ('' if con else f" Hết thời hiệu thì di sản thuộc về người thừa kế đang quản lý di sản đó{' (' + ts['nguoi_quan_ly'] + ')' if ts.get('nguoi_quan_ly') else ''}, nếu một bên yêu cầu áp dụng thời hiệu trước khi Tòa án sơ thẩm ra bản án.")
             + (' Người chết trước năm 2017 vẫn áp dụng mức này vì điểm d khoản 1 Điều 688 cho áp dụng thời hiệu của Bộ luật Dân sự năm 2015' + ('; Án lệ số 26/2018/AL về bất động sản cũng theo hướng đó (tình huống gốc của án lệ là người chết trước ngày 30/8/1990)' if dat else '') + '.' if khoa(p.mat) < (2017, 1, 1) else ''), 'chắc', [('BLDS2015', '623')] + ([] if con else [('BLDS2015', '149')]) + ([('BLDS2015', '688')] if khoa(p.mat) < (2017, 1, 1) else []) + ([('AL26', '')] if dat and khoa(p.mat) < (2017, 1, 1) else []), rf'{khoa(het)[0]}|30 năm' if con else 'hết thời hiệu')
    g = ts.get('giay_chung_nhan') or {}
    if 'hộ' in str(g.get('ten_ghi', '')).lower():
        sau = [p.ten for p in N.values() if p.sinh and g.get('nam') and khoa(p.sinh) > khoa(g['nam']) and khoa(p.sinh)[0] > khoa(g['nam'])[0]]
        them('ho', f"Giấy chứng nhận ghi \"{g['ten_ghi']}\"", f"Chữ \"Hộ\" không tự làm các con thành đồng sở hữu. Phải xét nguồn gốc: đất do {' và '.join(ts['chu_so_huu'])} tạo lập năm {khoa(ts.get('co_duoc') or 0)[0] or '…'} bằng {(ts.get('nguon_goc') if ' ' in str(ts.get('nguon_goc')) else None) or ('tiền chung' if len(ts['chu_so_huu']) > 1 else 'tiền của mình')}, nên là tài sản của {' và '.join(ts['chu_so_huu'])}." + (f" {', '.join(sau)} sinh sau năm cấp sổ {khoa(g['nam'])[0]} nên không thể là thành viên hộ lúc đó." if sau else '') + ' Nên xin hồ sơ cấp giấy để chứng minh.', 'khá chắc', [('LDD2024', '3'), ('LDD2013', '3')], r'[Hh]ộ')
    for d in sk.get('di_chuc') or []:
        x = d['nguoi_lap']; bb = bat_buoc(N, x, N[x].mat); huong = set(d['cho']); cbb = dieu_thua_ke(kho, N[x].mat, 'bat_buoc')
        ct = huong_chet_truoc(N, d, N[x].mat); m_ = kho.luat_luc('dan_su', N[x].mat)
        if ct and d.get('hop_phap', True): them(f'di_chuc_mat_truoc_{x}', f'Di chúc của {x} cho người đã chết trước', f"{', '.join(ct)} chết trước {x}, nên phần di chúc cho {'những người này' if len(ct) > 1 else 'người này'} không có hiệu lực; phần đó chia theo pháp luật, không tự chuyển cho con của người đã chết theo di chúc.", 'chắc', [(m_, {'BLDS2015': '643', 'BLDS2005': '667'}[m_])] if m_ in ('BLDS2015', 'BLDS2005') else [], r'không có hiệu lực|chết trước')
        for t, ly in bb.items():
            if t in huong and len(huong) == 1: continue
            nay = tuoi(N[t].sinh, hoi)[0] if N[t].sinh else None
            them(f'bat_buoc_{t}', f'Phần của {t} dù không có tên trong di chúc', f"{t} là {ly}, nên được ít nhất hai phần ba một suất theo pháp luật. Tuổi tính lúc {x} chết ({viet_ngay(N[x].mat)}), không tính lúc khởi kiện" + (f" ({t} nay {nay} tuổi cũng không mất quyền này)." if nay and nay >= 18 else '.'), 'chắc', [c for c in (cbb, ('BLDS2015', '611')) if c], cbb[1] if cbb else 'hai phần ba|2/3')
        kh = [t for t, _ in hang_mot(N, x, N[x].mat) if t not in bb and t not in huong]
        if kh: them(f'ngoai_dc_{x}', f'Người không có tên trong di chúc của {x}', f"{', '.join(kh)} đã thành niên và có khả năng lao động (theo dữ kiện đã cho) nên không được bảo đảm phần trong di sản của {x}, nhưng vẫn giữ phần đã được hưởng từ người chết trước.", 'chắc', [cbb] if cbb else [])
    for b in bans:
        NB = b['ben_ban'] if isinstance(b['ben_ban'], list) else [b['ben_ban']]; nb, nm = ' và '.join(NB), b['ben_mua']; truoc = khoa(b['ngay']) < (2017, 1, 1); kl = []; cc = []; tl = F(str(b['da_tra'])) / F(str(b['gia'])) if b.get('gia') and b.get('da_tra') is not None else None; l = kho.luat_luc('dan_su', b['ngay'])
        dck = [p for p in chet if p.ten in ts['chu_so_huu'] and p.ten not in NB and khoa(p.mat) < khoa(b['ngay'])]
        thieu_ban = [c for c in ts['chu_so_huu'] if c not in NB and _song(N[c], b['ngay'])]
        if xong(b) and not dck and not thieu_ban:
            them(f'ban_{nm}', f'Giao dịch với {nm}', f"Hợp đồng có công chứng, bên mua đã được cấp sổ, những người đứng tên lúc đó ({nb}) đều bán khi còn sống: giao dịch đã hoàn tất, phần {so(F(str(b['so_luong'])))} {dv} này không còn là tài sản chung hay di sản, việc chia thừa kế không ảnh hưởng tới {nm}.", 'chắc', [('BLDS2015', '502'), ('BLDS2015', '503')] if not truoc else [], [rf'{re.escape(nm)}[^\n]*(?:không (?:bị )?ảnh hưởng|có hiệu lực|hoàn tất|hợp pháp)|không (?:bị )?ảnh hưởng']); continue
        if thieu_ban: kl.append(f"{', '.join(thieu_ban)} cũng là chủ thửa đất mà không ký bán: cần xem người này có đồng ý không.")
        if not b.get('cong_chung'):
            kl.append(f"HÌNH THỨC: giấy bán tháng {viet_ngay(b['ngay'])} không công chứng, chứng thực là vi phạm hình thức." + (f" Lúc đó {kho.so[l]['ten']} đang có hiệu lực; Bộ luật Dân sự năm 2015 áp dụng được qua điều khoản chuyển tiếp Điều 688 và Án lệ số 55/2022/AL." if truoc else ''))
            if tl is not None: kl.append(f"{nm} đã trả {so(F(str(b['da_tra'])))}/{so(F(str(b['gia'])))} = {so(tl * 100)}% giá, {'vượt' if tl >= F(2, 3) else 'CHƯA đủ'} mức hai phần ba (66,67%), nên {'Tòa án có thể công nhận hiệu lực dù thiếu công chứng, nếu có bên yêu cầu' if tl >= F(2, 3) else 'chưa đủ điều kiện để được công nhận theo Điều 129'}.")
            cc += [('BLDS2015', '129'), ('BLDS2015', '502')] + ([('BLDS2015', '688'), ('AL55', '')] if truoc else [])
        if dck:
            kl.append(f"QUYỀN ĐỊNH ĐOẠT (chỗ vướng nhất): lúc bán, {', '.join(p.ten for p in dck)} đã chết nên một phần đất là di sản chung chưa chia; {nb} không có toàn quyền với cả thửa. Án lệ số 16/2017/AL chỉ công nhận khi các đồng thừa kế khác biết và không phản đối, tiền bán được lo cho họ, bên mua đã có sổ. Ở đây: " + '; '.join(filter(None, [f"biết: {', '.join(b['biet'])}" if b.get('biet') else '', f"nói không biết: {', '.join(b['khong_biet'])}" if b.get('khong_biet') else '', 'bên mua chưa có sổ' if not b.get('co_so') else 'bên mua đã có sổ', 'chưa rõ tiền bán dùng làm gì'])) + '. Vì vậy chưa thể áp dụng thẳng án lệ này.')
            tre = [p.ten for p in N.values() if p.sinh and tuoi(p.sinh, b['ngay'])[0] < 18 and any(c in [q.ten for q in dck] for c in p.cha_me)]
            if tre: kl.append(f"Lúc bán, {', '.join(tre)} còn chưa thành niên, không thể coi là đã đồng ý.")
            cc += [('AL16', ''), ('BLDS2015', '223')]
        kl.append('KẾT LUẬN: mới trả chưa đủ hai phần ba nên khó được công nhận; Tòa án quyết định theo chứng cứ.' if not b.get('cong_chung') and tl is not None and tl < F(2, 3) else 'KẾT LUẬN: có hai khả năng, Tòa án đánh giá chứng cứ rồi quyết định, không được khẳng định trước.'); them(f'ban_{nm}', f'Giao dịch với {nm}', ' '.join(kl), 'chưa chắc', cc + [('BLDS2015', '131')], ([r'hai phần ba|2/3|án lệ (?:số )?55|66,67'] if not b.get('cong_chung') and tl is not None else []) + ([r'toàn quyền|quyền định đoạt|án lệ (?:số )?16|di sản chung'] if dck else []) + ([r'688|chuyển tiếp|án lệ (?:số )?55'] if truoc and not b.get('cong_chung') else []) or r'hiệu lực')
    for t in tc:
        nt = t['nguoi_the_chap']; truoc = {**sk, 'nguoi': [{**d, 'mat': d.get('mat') if d.get('mat') and khoa(d['mat']) < khoa(t['ngay']) else None} for d in sk['nguoi']], 'mua_ban': [], 'di_chuc': [c for c in sk.get('di_chuc') or [] if N[c['nguoi_lap']].mat and khoa(N[c['nguoi_lap']].mat) < khoa(t['ngay'])]}
        co = chia(truoc, 'vo_hieu')['phan'].get(nt, F(0)); sl = F(str(t['so_luong'])); vuot = sl - co; kl = [f"Lúc thế chấp ({viet_ngay(t['ngay'])}), {nt} chỉ có {so(co)} {dv}; đem thế chấp {so(sl)} {dv}."]
        if vuot > 0: kl.append(f"{so(vuot)} {dv} thuộc người thừa kế khác, {nt} không có quyền thế chấp phần này.")
        kl.append('Điều 133 không "luôn" bảo vệ bên nhận thế chấp: khoản 2 chỉ bảo vệ người thứ ba NGAY TÌNH, khi một giao dịch trước đó vô hiệu mà tài sản đã được đăng ký.' + (f" Thẩm định thiếu sót ({t['tham_dinh'].rstrip('.')}) có thể làm ngân hàng không còn là bên ngay tình, theo cách giải đáp tại Công văn số 02/TANDTC-PC ngày 02/8/2021 (tình huống tương tự, không trùng hẳn)." if t.get('tham_dinh') else ''))
        if bans: kl.append(f"Trên đất có nhà của {', '.join(b['ben_mua'] for b in bans)}; đăng ký thế chấp không làm mất quyền của người này nếu giao dịch mua bán được công nhận.")
        kl.append('KẾT LUẬN: hợp đồng thế chấp có thể chỉ có hiệu lực trong phần của ' + nt + ', hoặc bị tuyên vô hiệu; Tòa án quyết định theo chứng cứ. Khoản vay vẫn là nợ của ' + nt + ', người hưởng di sản trả trong phạm vi di sản nhận được.')
        them('the_chap', 'Hợp đồng thế chấp và lập luận của ngân hàng', ' '.join(kl), 'chưa chắc', [('BLDS2015', '133'), ('CV02_2021', 'mục 1 phần II'), ('BLDS2015', '317'), ('BLDS2015', '615')], r'ngay tình')
    co_phan = {t for p in chet for t in ([p.ten] if p.ten in ts['chu_so_huu'] else [])}; co_phan |= {t for p in chet if p.ten in co_phan for _, g in hang_mot(N, p.ten, p.mat) for t in g}
    kdc = [p for p in chet if not any(d['nguoi_lap'] == p.ten for d in sk.get('di_chuc') or [])]
    for p in kdc:
        H = hang_mot(N, p.ten, p.mat); cu = dieu_thua_ke(kho, p.mat, 'hang')
        if H and p.ten in co_phan: them(f'hang_{p.ten}', f'Người thừa kế của {p.ten}', f"{p.ten} không để lại di chúc nên chia theo pháp luật: {len(H)} suất bằng nhau cho {', '.join(t for t, _ in H)} (hàng thừa kế thứ nhất, theo luật có hiệu lực ngày {viet_ngay(p.mat)})." + ('' if cu else ' Luật áp dụng lúc đó có trước Bộ luật Dân sự năm 2005, chưa có toàn văn trong kho: cần tra lại.') + (' Con chết trước thì cháu hưởng thay phần của cha hoặc mẹ mình (thừa kế thế vị).' if any(len(g) != 1 or g[0] != t for t, g in H) else ''), 'chắc' if cu else 'khá chắc', ([cu] if cu else []) + ([dieu_thua_ke(kho, p.mat, 'the_vi')] if cu and any(len(g) != 1 or g[0] != t for t, g in H) else []))
    tranh = [b for b in bans if not xong(b)]
    PA = [('vo_hieu', 'Mua bán vô hiệu' if tranh else 'Chia di sản')] + ([('tru_nguoi_ban', 'Công nhận mua bán, trừ phần người bán'), ('chung', 'Công nhận theo hướng Án lệ 16')] if tranh else [])
    hh = {p.ten: ts.get('nguoi_quan_ly') for p in chet if p.ten in ts['chu_so_huu'] and khoa(hoi) > khoa(cong_nam(p.mat if khoa(p.mat) >= (1990, 8, 30) else '1990-08-30', han))}
    if hh: PA = [(m, t + ' (chỉ khi không ai yêu cầu áp dụng thời hiệu)', None) for m, t in PA]; PA = [(m, 'Áp dụng thời hiệu: đã hết hạn chia', hh) for m, _, _ in PA[:1]] + PA
    else: PA = [(m, t, None) for m, t in PA]
    bang = [{'ma': m, 'ten': t, **chia(sk, m, h)} for m, t, h in PA]
    ng = viet_nguon(sk, bang[-1 if hh else 0], False)
    if ng: ra.append({'ma': 'nguon', 'ten': 'Mỗi người được hưởng từ đâu', 'ket_luan': '; '.join(f"{t} hưởng {' và '.join(v)}" for t, v in ng.items()) + '.', 'chac': 'chắc', 'can_cu': [], 'can_cu_ten': '', 'dau': ''})
    return ra, bang


def viet_nguon(sk, b, con_so=True):
    """Phần của từng người đến từ đâu, theo một phương án."""
    dv = sk['tai_san'].get('don_vi', 'm²'); d = {}
    for t, x, sl, ly in b['nguon']: d.setdefault(t, []).append(f"từ di sản của {x}" + (f": {so(sl)} {dv}" if con_so else '') + (f" ({ly if con_so else re.sub(r' ?[0-9,]+ ' + re.escape(dv), '', ly)})" if ly else ''))
    return {t: v for t, v in d.items() if t in b['phan']}


def viet_cach_tinh(bang):
    """Các bước chung của mọi phương án kể một lần, phần khác nhau kể riêng."""
    c = [b for b in bang if b['ma'] != 'chung']; n = 0
    while len(c) > 1 and all(len(b['buoc']) > n and b['buoc'][n] == c[0]['buoc'][n] for b in c): n += 1
    d = (['Cách tính:'] + ['- ' + x for x in c[0]['buoc'][:n]] + ['']) if n else []
    for b in bang: d += [f"{b['ten']}:"] + ['- ' + x for x in (b['buoc'][n:] or ['Không trừ gì thêm, giữ nguyên các phần ở trên.'] if b['ma'] != 'chung' else b['buoc']) + b['canh_bao']] + ['']
    return '\n'.join(d).strip()


def viet_bang(sk, bang):
    ten = list(dict.fromkeys(t for b in bang for t in b['phan'])); ten.sort(key=lambda t: (t in [b['ben_mua'] for b in sk.get('mua_ban') or []], [d['ten'] for d in sk['nguoi']].index(t) if t in [d['ten'] for d in sk['nguoi']] else 99)); dv = sk['tai_san'].get('don_vi', 'm²')
    d = [f"| Phần được hưởng ({dv}) | " + ' | '.join(b['ten'] for b in bang) + ' |', '|---' * (len(bang) + 1) + '|']
    for t in ten: d.append(f'| {t} | ' + ' | '.join(so(b['phan'].get(t, 0)) for b in bang) + ' |')
    return '\n'.join(d)
