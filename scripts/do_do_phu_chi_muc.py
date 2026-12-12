"""Đo độ phủ của chỉ mục viện dẫn: trong văn bản thật của 41 đề soạn (T1), bao nhiêu viện dẫn quy phạm KHÔNG có trong chỉ mục, nên bộ tra cứu không thể đưa ra dù xếp hạng giỏi đến đâu.
  python3 scripts/do_do_phu_chi_muc.py   → ket_qua/do_phu_chi_muc.json"""
import sys, json, os, re, collections
sys.path.insert(0, 'scripts'); os.environ['VBHC_SOT_BAN'] = 'v1.1'
import kiem_trung_thuc as k, tra_cuu as T
I = k.nap_chi_muc()
DE = {json.loads(l)['id']: json.loads(l) for l in open('m3/test_de.jsonl', encoding='utf-8')}; DA = {json.loads(l)['id']: json.loads(l) for l in open('m3/test_dap_an.jsonl', encoding='utf-8')}
co = ngoai = de = de_thieu = 0; nhom = collections.Counter(); ds = []
for i, d in DE.items():
    if d['nhiem_vu'] != 'T1': continue
    a = DA[i]['dap_an']; de += 1; thieu = 0
    for kh, kq in k.kiem_trich_dan(a['van_ban_tham_chieu'], I, a['ngay_ban_hanh'], a['so_ky_hieu_chuan']):
        if not T.QP.match(kh): continue
        co += 1
        if kq == 'khong_kiem_duoc':
            ngoai += 1; thieu += 1; m = re.search(r'/(\d{4})/', kh)
            loai = 'luật, nghị quyết của Quốc hội' if re.search(r'/QH\d+$|UBTVQH', kh) else 'nghị định, thông tư, quyết định'
            nhom[f'{loai} · {"trước 2020" if m and int(m.group(1)) < 2020 else "từ 2020"}'] += 1; ds.append([i, kh])
    de_thieu += thieu > 0
kq = {'ngay': '2026-12-08', 'so_de': de, 'chi_muc': len(I), 'vien_dan_quy_pham': co, 'ngoai_chi_muc': ngoai, 'ty_le_ngoai': round(100 * ngoai / co, 1), 'so_de_co_vien_dan_ngoai': de_thieu, 'theo_nhom': dict(nhom), 'danh_sach': ds}
json.dump(kq, open('ket_qua/do_phu_chi_muc.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print({x: kq[x] for x in kq if x != 'danh_sach'})
