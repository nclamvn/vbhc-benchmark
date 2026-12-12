"""v8 · Bộ đo thứ hai: 50 việc soạn của m12 KHÔNG thuộc 30 việc K3, ghi chép dựng TẤT ĐỊNH theo kiểu khác hẳn tập dạy (QĐ-37).

Tập dạy dùng ghi chép do Qwen3-8B gốc viết thành câu. Ở đây ghi chép là danh sách dữ kiện bóc máy móc từ phần thân văn bản thật:
nội dung (trích yếu), cơ quan được nêu, mốc thời gian (không lấy ngày của văn bản được viện dẫn), số liệu, và vài chữ mở đầu mỗi mục.
Mục đích: v8 không thể qua cổng chỉ nhờ quen giọng của ghi chép ngược. Không đoạn nào dài quá 8 chữ liền của văn bản thật.

  python3 scripts/v8/de_m12_moi.py → v8/de_m12_moi.jsonl"""
import json, os, re, sys, random, collections
G = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); os.chdir(G)
sys.path.insert(0, os.path.join(G, 'ban_soan_thao')); sys.path.insert(0, os.path.join(G, 'scripts')); sys.path.insert(0, os.path.join(G, 'scripts', 'v8'))
import loi as L, do_cong_rong as C, ghi_chep_nguoc as GN

def ghi_chep(that, trich_yeu):
    t = GN.than(that); dong = []
    nd = re.sub(r'^\s*V/v\s*', '', trich_yeu).strip()
    dong.append('- Nội dung: ' + nd)
    cq = list(dict.fromkeys(re.sub(r'\s+', ' ', m.group(0)).strip() for m in GN.RE_TEN.finditer(t)))   # tên bộ viết đủ (RE_CQ_YCD cắt ở chữ thường: "Bộ Giao")
    if cq: dong.append('- Cơ quan liên quan: ' + '; '.join(cq[:6]))
    moc = []
    for m in L.RE_NGAY_ND.finditer(t):
        truoc = t[max(0, m.start() - 70):m.start()]
        if L.KT.RE_KH.search(truoc) or re.search(r'\bLuật\b|Bộ luật|số\s+\S*\d\S*\s*$', truoc): continue
        x = re.sub(r'\s+', ' ', m.group(0)); moc.append(x) if x not in moc else None
    if moc: dong.append('- Mốc thời gian: ' + '; '.join(moc[:4]))
    so = list(dict.fromkeys(re.sub(r'\s+', ' ', m.group(0)) for m in L.RE_SO_LIEU.finditer(t)))
    if so: dong.append('- Số liệu: ' + '; '.join(so[:5]))
    muc = [re.sub(r'\s+', ' ', m.group(1)) for m in re.finditer(r'(?m)^\s*(?:\d{1,2}[.)]|[a-đ]\))\s+(.{10,200})', t)]
    y = [' '.join(x.split()[:6]).rstrip(',;:.') + ' …' for x in muc[:6]]
    if y: dong.append('- Ý chính: ' + ' / '.join(y))
    return '\n'.join(dong)

def main():
    K3 = {x['viec'] for ds in json.load(open('k3mp/viec.json', encoding='utf-8')).values() for x in ds}
    DE = [json.loads(l) for l in open('m12/de.jsonl', encoding='utf-8')]; DA = {json.loads(l)['id']: json.loads(l)['dap_an'] for l in open('m12/dap_an.jsonl', encoding='utf-8')}
    ung = [d for d in DE if d['nhiem_vu'] == 'T1' and d['id'] not in K3]
    r = random.Random(20261209); theo = collections.defaultdict(list)
    for d in ung: theo[DA[d['id']]['loai_van_ban']].append(d)
    chon = []
    for loai, ds in sorted(theo.items()):   # chia theo tỷ lệ loại, tổng 50
        r.shuffle(ds); chon += ds[:round(50 * len(ds) / len(ung))]
    du = [d for ds in theo.values() for d in ds if d not in chon]; r.shuffle(du); chon = (chon + du)[:50]
    with open('v8/de_m12_moi.jsonl', 'w', encoding='utf-8') as o:
        for d in chon:
            a = DA[d['id']]; f = C.truong(d['de'])
            gc = ghi_chep(a['van_ban_tham_chieu'], a['trich_yeu'])
            assert not (GN.ngram('\n'.join(gc.split('\n')[1:])) & GN.ngram(a['van_ban_tham_chieu'])), d['id']   # dòng Nội dung là trích yếu, vốn đã có trong đề
            o.write(json.dumps({'id': d['id'], 'loai': a['loai_van_ban'], 'co_quan': f['cq'], 'so_ky_hieu': a['so_ky_hieu_chuan'], 'ngay': a['ngay_ban_hanh'],
                                'trich_yeu': a['trich_yeu'], 'y_chi_dao': gc}, ensure_ascii=False) + '\n')
    print(len(chon), 'việc;', collections.Counter(DA[d['id']]['loai_van_ban'] for d in chon))

if __name__ == '__main__': main()
