"""Đo ô "Từ văn bản cũ" trên bộ đề 153 đề (QĐ-28). Mỗi đề lấy văn bản cũ gần nhất (cùng loại, cùng cơ quan, trước ngày, tập huấn luyện, đúng như đối chứng
của scripts/do_cong_rong.py), cho qua van_ban_cu.chuyen với số, ngày, trích yếu mới, rồi đếm: thay được số / ngày / trích yếu, cờ theo nhóm, công ròng của bản ra.
  python3 scripts/do_van_ban_cu.py [thư mục chứa ban_soan_thao để so bản khác] → in JSON (không ghi văn bản ra tệp: văn bản cũ có thể thuộc kho v7)"""
import json, sys, os, re, collections, statistics
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BST = os.path.join(sys.argv[1] if len(sys.argv) > 1 else G, 'ban_soan_thao')
sys.path.insert(0, BST); sys.path.insert(1, os.path.join(G, 'scripts'))
os.environ.setdefault('VBHC_DE', 'm12/de.jsonl'); os.environ.setdefault('VBHC_DA', 'm12/dap_an.jsonl')
import loi as L, van_ban_cu as V
os.chdir(G); import do_cong_rong as C
lo = L.Loi(); D = C.bo_de(); K = C.van_ban_cu()
KQ = collections.Counter(); NH = collections.Counter(); CR = []; n = 0; TRUNG = collections.Counter(); NHIEU = collections.Counter()
chuan = lambda x: re.sub(r'\s+', ' ', x or '').strip().lower()
for i, de, a in D:
    f = C.truong(de); cu = C.gan_nhat(K, a, f, a.get('_docid'))
    if not cu: continue
    m = re.match(r'(\d{1,2})/(\d{1,2})/(\d{4})', f['ngay']); ngay = f'{m.group(3)}-{int(m.group(2)):02d}-{int(m.group(1)):02d}' if m else a['ngay_ban_hanh']
    try: r = V.chuyen(lo, cu, f['loai'], f['so'], ngay, f['ty'])
    except L.TuChoi: KQ['tu_choi'] += 1; continue
    n += 1
    for x in r['da_thay']: KQ['thay_' + x] += 1
    for c in r['co']: NH[c['nhom']] += 1
    that = chuan(a['van_ban_tham_chieu'])
    for c in r['co']:   # cờ trỏ vào một chuỗi: chuỗi đó vắng trong văn bản thật (phải đổi thật) là cờ trúng; còn nguyên trong văn bản thật là cờ nhiễu
        o = chuan(c.get('doi_tuong'))
        if c['nhom'] in ('ngay_cu', 'viec_cu', 'bo_may', 'het_hieu_luc', 'so_cu') and len(o) >= 4: (NHIEU if o in that else TRUNG)[c['nhom']] += 1
    CR.append(C.cong(sum(len(C.TU(f[k])) for k in ('so', 'ngay', 'ty')), r['ban_nhap'], a['van_ban_tham_chieu'])['cong_rong'])
print(json.dumps({'so_de': n, 'thay_duoc': {k: f'{v}/{n}' for k, v in sorted(KQ.items())}, 'co_theo_nhom': dict(NH.most_common()), 'co_tb_moi_ban': round(sum(NH.values()) / n, 2),
                  'cong_rong_tb': round(statistics.mean(CR), 4),
                  'co_trung_tren_co_tro_chuoi': {k: f'{TRUNG[k]}/{TRUNG[k] + NHIEU[k]}' for k in sorted(set(TRUNG) | set(NHIEU))}}, ensure_ascii=False, indent=1))
