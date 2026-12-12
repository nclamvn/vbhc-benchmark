"""Mẫu kiểm vòng 2 (QĐ-41). Hạt giống công bố trước: 20261213. Chỉ đọc siêu dữ liệu.
Loại: mọi văn bản đã nhìn thấy (tập phát triển 18, toàn bộ mẫu vòng 1 kể cả dự phòng), đề m12, văn bản về một cá nhân.
Công văn, thông báo, quyết định: 3 trung ương + 3 địa phương + 1 dự phòng mỗi cấp, từ kho /home/claude/vbhc.
Công điện: kho gần như chỉ có bản quét, nên lấy đúng 6 công điện PDF số chưa ai mở: 219267 (dự phòng vòng 1, chưa chạy), 219505, 219448 (trong kho, chưa dùng)
và 220539, 220381, 220353 (tải mới từ vanban.chinhphu.vn ngày 10/12/2026, data/raw_pdf_moi/manifest.jsonl). Không có dự phòng: công cụ sập trên văn bản nào thì văn bản đó tính 0%.
Chạy: python3 scripts/bo_nhan/chon_mau_v2.py /home/claude/vbhc > docs/bo_nhan/mau_kiem_v2.json"""
import json, random, sys, os, hashlib, subprocess, re
GOC = sys.argv[1]; HAT = 20261213; G = os.path.join(os.path.dirname(__file__), '..', '..')
da_thay = {x['docid'] for x in json.load(open(f'{G}/docs/bo_nhan/mau_kiem.json'))['mau']}
da_thay |= {x['docid'] for x in json.load(open(f'{G}/scripts/bo_nhan/tap_phat_trien.json'))['van_ban']}
m12 = set()
for l in open(f'{G}/m12/dap_an.jsonl'):
    d = json.loads(l); a = d['dap_an']; m12 |= {d['docid'], a.get('so_ky_hieu_chuan') or ''}
    mm = re.search(r'Số:\s*([0-9]+\s*/\s*[^\s,]+)', a.get('van_ban_tham_chieu') or '')
    if mm: m12.add(re.sub(r'\s+', '', mm.group(1)))
ca_nhan = {json.loads(l)['docid'] for l in open(f'{GOC}/data/prov/index_prov.jsonl') if json.loads(l).get('ve_ca_nhan_cu_the')}
def tu_word(p):
    o = subprocess.run(['pdfinfo', p], capture_output=True, text=True, timeout=20).stdout
    return any(k in o for k in ('Microsoft', 'Word', 'LibreOffice', 'Writer'))
ung = {}
for l in open(f'{GOC}/data/stage4_v7/corpus.jsonl'):
    d = json.loads(l)
    if d['loai_van_ban'] not in ('Công văn', 'Thông báo', 'Quyết định (cá biệt)') or d['boc_chu'] != 'text_layer': continue
    if d['docid'] in da_thay or d['docid'] in m12 or d['so_ky_hieu'] in m12 or d.get('so_ky_hieu_chuan') in m12 or d['docid'] in ca_nhan: continue
    p = f"{GOC}/data/raw_pdf/{d['docid']}.pdf"
    if os.path.exists(p): ung.setdefault((d['loai_van_ban'], 'trung_uong' if d['cap'] == 'Trung ương' else 'dia_phuong'), []).append((d['docid'], d['so_ky_hieu'], p))
r = random.Random(HAT); ra = []
for loai in ('Công văn', 'Thông báo', 'Quyết định (cá biệt)'):
    for cap in ('trung_uong', 'dia_phuong'):
        ds = sorted(ung.get((loai, cap), [])); r.shuffle(ds); lay = [x for x in ds if tu_word(x[2])][:4]
        for i, (docid, so, p) in enumerate(lay):
            ra.append({'docid': docid, 'so_ky_hieu': so, 'loai': loai, 'cap': cap, 'vai_tro': 'cong' if i < 3 else 'du_phong', 'duong_dan': p, 'sha256': hashlib.sha256(open(p, 'rb').read()).hexdigest()})
for docid, kho in (('219267', 'raw_pdf'), ('219505', 'raw_pdf'), ('219448', 'raw_pdf'), ('220539', 'raw_pdf_moi'), ('220381', 'raw_pdf_moi'), ('220353', 'raw_pdf_moi')):
    p = f'{GOC}/data/{kho}/{docid}.pdf'
    ra.append({'docid': docid, 'so_ky_hieu': '', 'loai': 'Công điện', 'cap': 'trung_uong', 'vai_tro': 'cong', 'duong_dan': p, 'sha256': hashlib.sha256(open(p, 'rb').read()).hexdigest()})
json.dump({'hat_giong': HAT, 'mau': ra}, sys.stdout, ensure_ascii=False, indent=1)
