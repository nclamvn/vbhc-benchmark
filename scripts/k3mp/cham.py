"""K3 mô phỏng · chấm. Người dùng là agent AI đóng vai (KHÔNG phải người thật). Chấm tất định, không dùng AI chấm.
Nguồn: sổ nhật ký thật của bàn soạn thảo (k3mp/may/N*/nhat_ky.jsonl), sổ vai (k3mp/phien/N*/nhat_ky_vai.jsonl), văn bản thật (chỉ người chấm có).
Đo mỗi phiên đã chốt:
  muc_sua         bản bắt đầu → bản chốt (từ sổ nhật ký)
  thieu_that      tỷ lệ từ của văn bản thật mà bản chốt không có (như công ròng, không tính công gõ đầu vào)
  du_kien_dung    tỷ lệ con số, ngày tháng, số ký hiệu trong văn bản thật có mặt trong bản chốt
  du_kien_la      con số, ngày tháng, số ký hiệu trong bản chốt mà văn bản thật và hồ sơ việc đều không có (ứng viên bịa hoặc còn sót từ văn bản cũ)
  vien_dan_sai    viện dẫn bộ kiểm báo sai trong bản chốt; loi_the_thuc: số lỗi thể thức theo bộ luật
  python3 scripts/k3mp/cham.py <tệp văn bản thật json> → ket_qua/k3mp/bang.json, bang.md"""
import json, os, re, sys, statistics, difflib
GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); os.chdir(GOC); sys.path.insert(0, 'ban_soan_thao'); sys.path.insert(0, 'scripts')
os.environ.setdefault('VBHC_SOT_BAN', 'v1.1')
import nhat_ky, loi as L
KT = L.KT
TU = lambda s: re.findall(r'\S+', s or '')
RE_DK = re.compile(r'\d+[/.-]\d+[/.-]\d{2,4}|\d+/\d{4}/[A-ZĐ][\w-]*|\d+/[A-ZĐ][\w-]+|ngày\s+\d{1,2}\s+tháng\s+\d{1,2}\s+năm\s+\d{4}|\d[\d.,]{2,}')
def dk(t): return {re.sub(r'\s+', ' ', x).strip('.,') for x in RE_DK.findall(t or '')}
def thieu(chot, that):
    a, b = TU(chot), TU(that); k = sum(m.size for m in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks()); return round((len(b) - k) / max(1, len(b)), 4)
if __name__ == '__main__':
    THAT = {x['viec']: x for v in json.load(open(sys.argv[1], encoding='utf-8')).values() for x in v}
    VIEC = json.load(open('k3mp/viec.json', encoding='utf-8')); theo_so = {(x['so_ky_hieu'], x['ngay']): (n, x['viec']) for n, v in VIEC.items() for x in v}
    I = KT.nap_chi_muc(); P = []
    for n in sorted(VIEC):
        f = f'k3mp/may/{n}'
        if not os.path.exists(f + '/nhat_ky.jsonl'): continue
        vai = {}
        if os.path.exists(f'k3mp/phien/{n}/nhat_ky_vai.jsonl'):
            for l in open(f'k3mp/phien/{n}/nhat_ky_vai.jsonl', encoding='utf-8'):
                try: r = json.loads(l); vai[r.get('viec')] = r
                except Exception: pass
        for p in nhat_ky.NhatKy(f).phien():
            if 'ban_chot' not in p or p.get('o') not in ('soan', 'cu'): continue
            d = p['dau_vao']; key = theo_so.get((d.get('so_ky_hieu'), d.get('ngay')))
            if not key: continue
            v = key[1]; that = THAT[v]['van_ban_that']; hs = open(f'k3mp/ho_so/{v}.md', encoding='utf-8').read() if os.path.exists(f'k3mp/ho_so/{v}.md') else ''
            D_that, D_chot, D_hs = dk(that), dk(p['ban_chot']), dk(hs)
            td = KT.kiem_trich_dan(p['ban_chot'], I, d['ngay'], d['so_ky_hieu'])
            P.append({'nguoi': n, 'viec': v, 'o': p['o'], 'loai': d.get('loai'), 'muc_sua': p['muc_sua'], 'thieu_that_bat_dau': thieu(p['ban_nhap'], that), 'thieu_that_chot': thieu(p['ban_chot'], that),
                      'du_kien_dung': round(len(D_that & D_chot) / max(1, len(D_that)), 4), 'du_kien_la': sorted(D_chot - D_that - D_hs)[:12], 'so_du_kien_la': len(D_chot - D_that - D_hs),
                      'vien_dan_sai': [kh for kh, kq in td if kq not in ('dung', 'khong_kiem_duoc')], 'loi_the_thuc': len(L.ra_the_thuc(p['ban_chot'], d['so_ky_hieu'], d.get('loai'))['loi']),
                      'phut_uoc': (vai.get(v) or {}).get('phut_uoc'), 'cach_vai_ghi': (vai.get(v) or {}).get('cach_bat_dau')})
    tv = lambda xs: round(statistics.median(xs), 3) if xs else None
    def tom(X): return {'phien': len(X), 'muc_sua_trung_vi': tv([p['muc_sua'] for p in X]), 'thieu_that_bat_dau_trung_vi': tv([p['thieu_that_bat_dau'] for p in X]), 'thieu_that_chot_trung_vi': tv([p['thieu_that_chot'] for p in X]),
                        'du_kien_dung_trung_vi': tv([p['du_kien_dung'] for p in X]), 'phien_co_du_kien_la': sum(p['so_du_kien_la'] > 0 for p in X), 'phien_co_vien_dan_sai': sum(bool(p['vien_dan_sai']) for p in X),
                        'loi_the_thuc_tb': round(statistics.mean([p['loi_the_thuc'] for p in X]), 2) if X else None, 'phut_uoc_trung_vi': tv([p['phut_uoc'] for p in X if isinstance(p['phut_uoc'], (int, float))])}
    KQ = {'nhan': 'K3 MÔ PHỎNG: người dùng là agent AI đóng vai, không phải người thật. Chấm tất định.', 'tong': tom(P), 'theo_cach': {o: tom([p for p in P if p['o'] == o]) for o in ('soan', 'cu')},
          'theo_nguoi': {n: tom([p for p in P if p['nguoi'] == n]) for n in sorted({p['nguoi'] for p in P})}, 'theo_loai': {l: tom([p for p in P if p['loai'] == l]) for l in sorted({p['loai'] for p in P})}, 'phien': P}
    os.makedirs('ket_qua/k3mp', exist_ok=True); json.dump(KQ, open('ket_qua/k3mp/bang.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    f1 = lambda x: '—' if x is None else str(x).replace('.', ',')
    H = ['Nhóm', 'Phiên chốt', 'Mức sửa', 'Thiếu so với văn bản thật: bắt đầu → chốt', 'Dữ kiện thật có mặt', 'Phiên có dữ kiện lạ', 'Phiên có viện dẫn sai', 'Lỗi thể thức/bài', 'Phút (vai tự ước)']
    def dong(ten, t): return f"| {ten} | {t['phien']} | {f1(t['muc_sua_trung_vi'])} | {f1(t['thieu_that_bat_dau_trung_vi'])} → {f1(t['thieu_that_chot_trung_vi'])} | {f1(t['du_kien_dung_trung_vi'])} | {t['phien_co_du_kien_la']} | {t['phien_co_vien_dan_sai']} | {f1(t['loi_the_thuc_tb'])} | {f1(t['phut_uoc_trung_vi'])} |"
    M = ['# K3 mô phỏng · bảng số (người dùng là agent AI đóng vai)', '', 'Trung vị theo phiên. "Thiếu so với văn bản thật" là tỷ lệ từ của văn bản thật mà bản đó không có.', '', '| ' + ' | '.join(H) + ' |', '|' + '---|' * len(H), dong('Tất cả', KQ['tong'])]
    M += [dong({'soan': 'Bắt đầu từ bản nháp', 'cu': 'Bắt đầu từ văn bản cũ'}[o], t) for o, t in KQ['theo_cach'].items() if t['phien']]
    M += [dong(n, t) for n, t in KQ['theo_nguoi'].items()] + [dong(l, t) for l, t in KQ['theo_loai'].items()]
    open('ket_qua/k3mp/bang.md', 'w', encoding='utf-8').write('\n'.join(M) + '\n'); print('\n'.join(M))
