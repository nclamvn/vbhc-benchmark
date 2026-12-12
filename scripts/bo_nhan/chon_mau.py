"""Chọn mẫu kiểm cho bộ nhãn vai trò (QĐ-40). Chỉ đọc siêu dữ liệu và kiểm có lớp chữ hay không; không đọc nội dung.
Hạt giống công bố trước: 20261211. Loại khỏi mẫu: 15 văn bản phát triển, đề m12, văn bản về một cá nhân cụ thể.
Chạy: python3 scripts/bo_nhan/chon_mau.py /home/claude/vbhc > docs/bo_nhan/mau_kiem.json"""
import json, random, sys, os, hashlib, subprocess
GOC = sys.argv[1]; HAT = 20261211
LOAI = ['Công văn', 'Thông báo', 'Quyết định (cá biệt)', 'Công điện']
PHAT_TRIEN = {'hy-121_TB_UBND-24062025', 'hy-14_TB_UBND-28022024', 'hy-145_TB_UBND-29102024', 'hy-5147_UBND_NNTNMT-27122024', 'hy-4869_UBND_NNTNM-12122024',
              'hy-3207_UBND_KGVX-21082024', 'tn-77711', 'tn-80768', 'tn-81382'}   # 9 văn bản H_C đã mở; 6 văn bản pilot H_B tải mới (12449, 12394, 615, 599, 2367, 2353 năm 2026) không có trong kho
PHAT_TRIEN_SO = {'12449/VPCP-KGVX', '12394/VPCP-PL', '615/TB-VPCP', '599/TB-VPCP', '2367/QĐ-TTg', '2353/QĐ-TTg'}
m12 = set()
for l in open(os.path.join(os.path.dirname(__file__), '../../m12/dap_an.jsonl')):
    d = json.loads(l); a = d.get('dap_an', {}); m12.add(d.get('docid') or ''); m12.add(a.get('so_ky_hieu_chuan') or '')
    import re; mm = re.search(r'Số:\s*([0-9]+\s*/\s*[^\s,]+)', a.get('van_ban_tham_chieu') or '')   # văn bản cũ của đề (bộ dựng đã được chỉnh trên chữ OCR của chúng)
    if mm: m12.add(re.sub(r'\s+', '', mm.group(1)))
ca_nhan = {json.loads(l)['docid'] for l in open(f'{GOC}/data/prov/index_prov.jsonl') if json.loads(l).get('ve_ca_nhan_cu_the')}
ung = {}
for l in open(f'{GOC}/data/stage4_v7/corpus.jsonl'):
    d = json.loads(l)
    if d['loai_van_ban'] not in LOAI or d['boc_chu'] != 'text_layer': continue
    if d['docid'] in PHAT_TRIEN or d['so_ky_hieu'] in PHAT_TRIEN_SO or d['docid'] in m12 or d.get('so_ky_hieu_chuan') in m12 or d['docid'] in ca_nhan: continue
    tep = f"{GOC}/data/raw_pdf/{d['docid']}.pdf"
    if not os.path.exists(tep): continue
    cap = 'trung_uong' if d['cap'] == 'Trung ương' else 'dia_phuong'
    ung.setdefault((d['loai_van_ban'], cap), []).append((d['docid'], d['so_ky_hieu'], tep))
def tu_word(tep, loai=''):   # PDF sinh từ Word, có lớp chữ (không đọc chữ, chỉ siêu dữ liệu). Công điện ít bản từ Word: nhận mọi PDF có phông nhúng
    try: o = subprocess.run(['pdfinfo', tep], capture_output=True, text=True, timeout=20).stdout
    except Exception: return False
    if any(k in o for k in ('Microsoft', 'Word', 'LibreOffice', 'Writer')): return True
    if loai != 'Công điện': return False
    f = subprocess.run(['pdffonts', tep], capture_output=True, text=True, timeout=20).stdout.splitlines()
    return len(f) > 2
r = random.Random(HAT); ra = []
for loai in LOAI:
    for cap in ('trung_uong', 'dia_phuong'):
        ds = sorted(ung.get((loai, cap), [])); r.shuffle(ds); lay = []
        for x in ds:
            if tu_word(x[2], loai): lay.append(x)
            if len(lay) == 4: break
        for i, (docid, so, tep) in enumerate(lay):
            ra.append({'docid': docid, 'so_ky_hieu': so, 'loai': loai, 'cap': cap, 'vai_tro': 'cong' if i < 3 else 'du_phong', 'sha256': hashlib.sha256(open(tep, 'rb').read()).hexdigest()})
json.dump({'hat_giong': HAT, 'tong_ung_vien': {f'{k[0]}|{k[1]}': len(v) for k, v in sorted(ung.items())}, 'mau': ra}, sys.stdout, ensure_ascii=False, indent=1)
