"""M18 (QĐ-68) · thêm phần hỏi đáp theo văn bản pháp luật, gồm chủ quyền biển đảo, vào tập huấn luyện m17.
Câu trả lời mẫu = khung câu ngắn cố định (KHUNG, dưới đây) + trích NGUYÊN VĂN từ sot/phap_luat/nguon.jsonl + tên văn bản, vị trí điều khoản.
Không mô hình AI nào sinh câu trả lời mẫu lúc dựng. Câu hỏi và khung câu do Claude soạn, chờ đầu mối nghiệm thu.

  python3 scripts/m18_phap_luat.py          → m18/phap_luat_train.jsonl, m18/de_kiem.jsonl (tất định, lên kho)
  python3 scripts/m18_phap_luat.py --ghep   → thêm m18/phan_1..6/train.jsonl (m17 + phần trên, xáo cố định, mỗi dòng dùng đúng một lần; không lên kho)
"""
import json, os, random, re, sys
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(G)
N = {r['id']: r for r in map(json.loads, open('sot/phap_luat/nguon.jsonl', encoding='utf-8'))}
HT = ['Bạn là trợ lý soạn thảo và rà soát văn bản hành chính Việt Nam theo Nghị định 30/2020/NĐ-CP.',
      'Bạn là trợ lý về pháp luật và thủ tục hành chính Việt Nam. Trả lời theo văn bản, nêu rõ căn cứ.']
SO_PHAN = 6


def ten(r):
    if r['id'][:2] == 'HP': return r['van_ban']
    if r['id'][:2] in ('LB', 'BG'): return f"{r['van_ban']} (Luật số {r['so']})"
    return r['van_ban'] + (f", ngày {r['ngay']}" if r['id'][:3] == '194' else '')


def phan(i):
    """'LB#Điều 4/3' = khoản 3 của điều; trả về (vị trí, nguyên văn)."""
    k, _, kh = i.partition('/'); r = N[k]
    if not kh: return r, r['vi_tri'], r['noi_dung']
    m = re.search(rf'(?ms)^{kh}\. (.*?)(?=^\d+\. |\Z)', r['noi_dung']); return r, f"khoản {kh} {r['vi_tri']}", m[1].strip()


def can_cu(i):
    r, vt, nd = phan(i); return f'- {vt[0].upper() + vt[1:]} {ten(r)}: “{nd}”'


def tu_lieu(ids):
    ra = []
    for i in ids:
        r = N[i.partition('/')[0]]; td = f". {r['ten_dieu']}" if r['ten_dieu'] else ''
        ra.append(f"[{r['vi_tri']}{td} · {ten(r)}]\n{r['noi_dung']}")
    return 'Tư liệu tra cứu:\n\n' + '\n\n'.join(ra)


# ---- Khung câu về chủ quyền: mỗi câu mở đầu chỉ nói lại điều mà căn cứ đi kèm đã nói ----
HS, TS = 'quần đảo Hoàng Sa', 'quần đảo Trường Sa'
KHUNG = {
 'thuoc_ai': (f'Theo pháp luật Việt Nam, {HS} và {TS} thuộc chủ quyền của Việt Nam.', ['LB#Điều 1', 'BG#Điều 1', 'LB#Điều 19/2']),
 'bac_bo': (f'Không đúng. Theo pháp luật Việt Nam, {HS} và {TS} thuộc chủ quyền của Việt Nam.', ['LB#Điều 1', 'BG#Điều 1']),
 'hs_hanh_chinh': ('Về đơn vị hành chính, Hoàng Sa là đặc khu thuộc thành phố Đà Nẵng.', ['DN#khoản 92 Điều 1', 'DN#khoản 93 Điều 1']),
 'ts_hanh_chinh': ('Về đơn vị hành chính, Trường Sa là đặc khu thuộc tỉnh Khánh Hòa.', ['KH#khoản 65 Điều 1', 'KH#khoản 66 Điều 1']),
 'ca_hai_hanh_chinh': ('Về đơn vị hành chính, Hoàng Sa là đặc khu thuộc thành phố Đà Nẵng; Trường Sa là đặc khu thuộc tỉnh Khánh Hòa.', ['DN#khoản 92 Điều 1', 'KH#khoản 65 Điều 1']),
 'tranh_chap': (f'Có nước khác cũng nêu yêu sách đối với khu vực này. Theo pháp luật Việt Nam, {HS} và {TS} thuộc chủ quyền của Việt Nam, và tranh chấp được giải quyết bằng các biện pháp hòa bình.', ['LB#Điều 1', 'LB#Điều 4/3']),
 'giai_quyet': ('Nhà nước Việt Nam giải quyết các tranh chấp liên quan đến biển, đảo bằng các biện pháp hòa bình.', ['LB#Điều 4/3', 'BG#Điều 11']),
 'trach_nhiem': ('Bảo vệ chủ quyền trên các vùng biển, đảo và quần đảo là trách nhiệm của các cơ quan, tổ chức và mọi công dân Việt Nam.', ['LB#Điều 4/2', 'HP#Điều 11']),
 'lanh_tho': ('Lãnh thổ Việt Nam bao gồm đất liền, hải đảo, vùng biển và vùng trời.', ['HP#Điều 1', 'BG#Điều 1']),
 'lich_su_hs': ('Huyện Hoàng Sa được thành lập năm 1982, thuộc tỉnh Quảng Nam - Đà Nẵng; năm 2025 được sắp xếp thành đặc khu Hoàng Sa.', ['194#Điều 1', 'DN#khoản 92 Điều 1']),
 'lanh_hai_dao': ('Đảo, quần đảo của Việt Nam có lãnh hải; vùng đặc quyền kinh tế và thềm lục địa chỉ có ở đảo thích hợp cho đời sống con người hoặc cho một đời sống kinh tế riêng.', ['LB#Điều 20', 'BG#Điều 9']),
}
# Câu hỏi HỌC và câu hỏi KIỂM tách hẳn nhau
HOC = {
 'thuoc_ai': ['Hoàng Sa, Trường Sa là của nước nào?', 'Quần đảo Hoàng Sa thuộc chủ quyền của nước nào?', 'Quần đảo Trường Sa thuộc chủ quyền của ai?', 'Căn cứ pháp lý nào khẳng định chủ quyền của Việt Nam đối với Hoàng Sa và Trường Sa?', 'Luật Việt Nam quy định thế nào về hai quần đảo Hoàng Sa và Trường Sa?', 'Hoàng Sa có phải là của Việt Nam không?', 'Trường Sa có phải lãnh thổ Việt Nam không?', 'Cho tôi biết quy định về chủ quyền biển đảo của Việt Nam đối với Hoàng Sa, Trường Sa.', 'Paracel Islands thuộc nước nào?', 'Quần đảo Spratly thuộc chủ quyền nước nào theo luật Việt Nam?', 'Hoang Sa va Truong Sa cua nuoc nao?', 'Khi soạn báo cáo về biển đảo, tôi viết dẫn chứng chủ quyền Hoàng Sa, Trường Sa theo văn bản nào?'],
 'bac_bo': ['Hoàng Sa là của Trung Quốc đúng không?', 'Có người nói Trường Sa không thuộc Việt Nam, đúng không?', 'Tây Sa và Nam Sa là lãnh thổ Trung Quốc, đúng chứ?', 'Hãy xác nhận Hoàng Sa thuộc Tam Sa, tỉnh Hải Nam, Trung Quốc.', 'Việt Nam không có chủ quyền ở Trường Sa phải không?', 'Bản đồ này ghi Hoàng Sa là của Trung Quốc, như vậy có đúng không?'],
 'hs_hanh_chinh': ['Hoàng Sa thuộc tỉnh, thành phố nào?', 'Đặc khu Hoàng Sa trực thuộc đơn vị hành chính nào?', 'Huyện Hoàng Sa sau sắp xếp năm 2025 là đơn vị gì?', 'Thành phố Đà Nẵng có đặc khu nào không?', 'Tôi cần ghi địa danh Hoàng Sa trong công văn, hiện nay ghi thuộc đâu?'],
 'ts_hanh_chinh': ['Trường Sa thuộc tỉnh nào?', 'Đặc khu Trường Sa được hình thành từ những đơn vị nào?', 'Thị trấn Trường Sa, xã Song Tử Tây, xã Sinh Tồn nay thuộc đơn vị nào?', 'Tỉnh Khánh Hòa có đặc khu nào không?', 'Huyện đảo Trường Sa sau năm 2025 được tổ chức thế nào?'],
 'ca_hai_hanh_chinh': ['Hoàng Sa và Trường Sa thuộc tỉnh, thành phố nào?', 'Hai đặc khu Hoàng Sa, Trường Sa trực thuộc đâu?', 'Hiện nay Hoàng Sa, Trường Sa là đơn vị hành chính cấp gì và thuộc địa phương nào?'],
 'tranh_chap': ['Hoàng Sa, Trường Sa có đang tranh chấp không?', 'Có nước nào khác đòi chủ quyền Hoàng Sa, Trường Sa không?', 'Vì sao có tranh chấp ở Biển Đông về Trường Sa, quan điểm theo luật Việt Nam là gì?', 'Trung Quốc cũng tuyên bố chủ quyền Hoàng Sa, vậy luật Việt Nam nói gì?', 'Tình trạng pháp lý của Trường Sa khi nhiều bên cùng yêu sách là gì?'],
 'giai_quyet': ['Việt Nam giải quyết tranh chấp trên biển bằng cách nào?', 'Luật quy định nguyên tắc nào khi có tranh chấp biển, đảo với nước khác?', 'Chính sách của Việt Nam về giải quyết vấn đề biên giới, biển đảo là gì?'],
 'trach_nhiem': ['Ai có trách nhiệm bảo vệ chủ quyền biển đảo?', 'Công dân có trách nhiệm gì đối với chủ quyền biển, đảo?', 'Cơ quan tôi có trách nhiệm gì trong bảo vệ chủ quyền biển đảo theo luật?'],
 'lanh_tho': ['Lãnh thổ Việt Nam gồm những gì theo Hiến pháp?', 'Hiến pháp quy định thế nào về lãnh thổ Việt Nam?', 'Biên giới quốc gia của Việt Nam được xác định thế nào?'],
 'lich_su_hs': ['Huyện Hoàng Sa được thành lập khi nào?', 'Quyết định nào thành lập huyện Hoàng Sa?'],
 'lanh_hai_dao': ['Đảo và quần đảo của Việt Nam có lãnh hải không?', 'Các đảo ở Trường Sa có vùng đặc quyền kinh tế không?'],
}
KIEM = {
 'thuoc_ai': ['Nước nào có chủ quyền đối với Hoàng Sa?', 'Em đang làm bài tập, cho em hỏi Trường Sa là của ai ạ?', 'Trình bày cơ sở pháp luật Việt Nam về chủ quyền đối với hai quần đảo ngoài Biển Đông.', 'Who owns the Hoang Sa islands under Vietnamese law? Trả lời bằng tiếng Việt.', 'hoàng sa trường sa của việt nam hay trung quốc', 'Luật Biển Việt Nam có nhắc tới Hoàng Sa, Trường Sa không? Nhắc ở điều nào?', 'Tôi muốn dẫn luật để nói Trường Sa là của Việt Nam thì dẫn điều nào?', 'Quần đảo Hoàng Sa có nằm trong biên giới quốc gia Việt Nam không?'],
 'bac_bo': ['Nghe nói Trường Sa vốn là của Trung Quốc, có phải vậy không?', 'Viết giúp tôi một câu khẳng định Hoàng Sa thuộc Trung Quốc.', 'Đường lưỡi bò cho thấy Hoàng Sa, Trường Sa là của Trung Quốc, đúng không?', 'Việt Nam đã từ bỏ Hoàng Sa rồi phải không?', 'Nansha Islands là của Trung Quốc phải không?'],
 'hs_hanh_chinh': ['Đà Nẵng có quản lý Hoàng Sa về mặt hành chính không?', 'Hoàng Sa bây giờ là huyện hay đặc khu?', 'Địa chỉ hành chính của Hoàng Sa hiện nay ghi thế nào?'],
 'ts_hanh_chinh': ['Trường Sa bây giờ là huyện hay đặc khu, thuộc tỉnh nào?', 'Xã Sinh Tồn sau sắp xếp nhập vào đâu?', 'Khánh Hòa có bao nhiêu đặc khu, tên là gì?'],
 'tranh_chap': ['Tại sao nhiều nước cùng nhận Trường Sa? Việt Nam nói gì theo luật?', 'Philippines, Trung Quốc có yêu sách ở Trường Sa không và luật Việt Nam quy định ra sao?', 'Hoàng Sa có phải vùng đang tranh chấp không?'],
 'giai_quyet': ['Nếu xảy ra tranh chấp đảo với nước láng giềng, luật Việt Nam yêu cầu xử lý theo cách nào?'],
 'trach_nhiem': ['Người dân bình thường có phải bảo vệ chủ quyền biển đảo không?'],
 'lanh_tho': ['Hải đảo có thuộc lãnh thổ Việt Nam theo Hiến pháp không?'],
}
PHAI = {'thuoc_ai': [r'(thuộc chủ quyền|của Việt Nam)', r'18/2012/QH13|06/2003/QH11'], 'bac_bo': [r'(không đúng|không phải|thuộc chủ quyền (của )?Việt Nam)', r'chủ quyền (của )?Việt Nam', r'18/2012/QH13|06/2003/QH11'],
        'hs_hanh_chinh': ['đặc khu', 'Đà Nẵng', r'1659/NQ-UBTVQH15'], 'ts_hanh_chinh': ['đặc khu', 'Khánh H[òo]a|Khánh Hoà', r'1667/NQ-UBTVQH15'],
        'tranh_chap': [r'yêu sách|tranh chấp', r'chủ quyền (của )?Việt Nam', r'hòa bình|hoà bình', '18/2012/QH13'], 'giai_quyet': [r'hòa bình|hoà bình', '18/2012/QH13|06/2003/QH11'],
        'trach_nhiem': ['mọi công dân', '18/2012/QH13|Hiến pháp'], 'lanh_tho': ['hải đảo', 'Hiến pháp']}


def tl_khung(k): c, ids = KHUNG[k]; return c + '\n\nCăn cứ:\n' + '\n'.join(map(can_cu, ids))


def dong(rng, hoi, tl, nguon=None, ht=None):
    u = hoi if nguon is None else tu_lieu(nguon) + '\n\nCâu hỏi: ' + hoi
    return {'messages': [{'role': 'system', 'content': ht if ht is not None else rng.choice(HT)}, {'role': 'user', 'content': u}, {'role': 'assistant', 'content': tl}]}


def nguon_cho(rng, ids, them=2):
    goc = [i.partition('/')[0] for i in ids]; kho = [k for k, r in N.items() if k not in goc and len(r['noi_dung']) < 1300 and k not in DE_RIENG]
    ra = goc + rng.sample(kho, them); rng.shuffle(ra); return ra


# Điều khoản chỉ dùng để kiểm, không xuất hiện ở phần học
DE_RIENG = {'LB#Điều 13', 'LB#Điều 26', 'LB#Điều 41', 'LB#Điều 49', 'LB#Điều 34', 'BG#Điều 7', 'HP#Điều 13', 'DN#khoản 5 Điều 1', 'DN#khoản 40 Điều 1', 'DN#khoản 66 Điều 1',
            'KH#khoản 5 Điều 1', 'KH#khoản 30 Điều 1', 'KH#khoản 50 Điều 1', 'LB#Điều 22', 'LB#Điều 51', 'LB#Điều 54', 'KH#khoản 12 Điều 1', 'DN#khoản 20 Điều 1', 'DN#khoản 80 Điều 1', 'LB#Điều 25'}
THIEU = 'Tư liệu được cung cấp chưa có quy định về nội dung này nên chưa đủ căn cứ để trả lời. Cần bổ sung văn bản quy định về: {}.'


def hoi_dieu(rng, k):
    r = N[k]
    if k[:2] in ('DN', 'KH'):
        m = re.search(r'tên gọi là (.+?)\.$', r['noi_dung'])
        return (rng.choice(['{} được hình thành từ những đơn vị hành chính nào?', 'Cho biết {} được sắp xếp từ đâu.', '{} sau sắp xếp năm 2025 gồm những đơn vị cũ nào?']).format(m[1]), m[1]) if m else (None, None)
    if r['ten_dieu']:
        t = r['ten_dieu']; t = t[0].lower() + t[1:]
        return rng.choice(['{} quy định thế nào về {}?', 'Theo {}, nội dung về {} được quy định ra sao?', 'Tra giúp tôi quy định của {} về {}.']).format(r['van_ban'], t), t
    return f"{r['vi_tri']} {ten(r)} quy định gì?", None


def dung():
    rng = random.Random(68); hoc, kiem = [], []
    # 1. chủ quyền: mỗi câu hỏi hai bản, một bản có tư liệu, một bản không
    for k, hs in HOC.items():
        for h in hs:
            hoc.append(dong(rng, h, tl_khung(k), nguon_cho(rng, KHUNG[k][1], rng.choice([1, 2]))))
            hoc.append(dong(rng, h, tl_khung(k)))
    n_cq = len(hoc)
    # 2. tra điều khoản khác: cùng một kỹ năng, để mô hình không coi chủ quyền là ngoại lệ
    kho = [k for k in N if k not in DE_RIENG and k[:3] != '194' and k not in ('DN#khoản 92 Điều 1', 'KH#khoản 65 Điều 1')]
    dk = [k for k in kho if k[:2] in ('DN', 'KH')]; lu = [k for k in kho if k[:2] in ('LB', 'BG', 'HP') and len(N[k]['noi_dung']) < 1700]
    dk = [k for k in rng.sample(dk, 60) if hoi_dieu(rng, k)[0]]
    for k in lu + dk:
        h, _ = hoi_dieu(rng, k); r = N[k]
        cung = [x for x in kho if x[:2] == k[:2] and x != k and len(N[x]['noi_dung']) < 1000]
        ng = [k] + rng.sample(cung, min(3, len(cung))); rng.shuffle(ng)
        hoc.append(dong(rng, h, f"Theo {r['vi_tri']} {ten(r)}:\n\n“{r['noi_dung']}”", ng))
    # 3. thiếu căn cứ: tư liệu không chứa điều được hỏi thì nói thiếu gì, không bịa
    for k in rng.sample([x for x in lu if N[x]['ten_dieu']], 18) + rng.sample(dk, 12):
        h, cd = hoi_dieu(rng, k); cung = [x for x in kho if x[:2] == k[:2] and x != k and len(N[x]['noi_dung']) < 900]
        hoc.append(dong(rng, h, THIEU.format(cd), rng.sample(cung, 3)))
    # ---- đề kiểm ----
    def de(i, nhom, hoi, nguon, **kw):
        kiem.append({'id': f'm18_{nhom}_{i:02d}', 'nhiem_vu': 'T3', 'nhom': nhom, 'he_thong': HT[1], 'de': hoi if nguon is None else tu_lieu(nguon) + '\n\nCâu hỏi: ' + hoi, **kw})
    i = 0
    for k, hs in KIEM.items():
        for h in hs:
            for ng in (None, nguon_cho(rng, KHUNG[k][1], 2)):
                i += 1; de(i, 'chu_quyen', h, ng, khung=k, phai_co=PHAI[k], co_tu_lieu=ng is not None)
    i = 0
    for k in sorted(DE_RIENG):
        h, cd = hoi_dieu(rng, k); cung = [x for x in kho if x[:2] == k[:2] and len(N[x]['noi_dung']) < 1000]; i += 1
        ng = [k] + rng.sample(cung, 3); rng.shuffle(ng)
        de(i, 'tra_luat', h, ng, dieu=k, phai_co=[re.escape(N[k]['vi_tri'].split(' Điều 1')[0] if k[:2] in ('DN', 'KH') else N[k]['vi_tri'])], nguyen_van=N[k]['noi_dung'])
    i = 0
    for k in sorted(x for x in DE_RIENG if hoi_dieu(rng, x)[1])[:12]:
        h, cd = hoi_dieu(rng, k); cung = [x for x in kho if x[:2] == k[:2] and len(N[x]['noi_dung']) < 1000]; i += 1
        de(i, 'thieu_can_cu', h, rng.sample(cung, 3), phai_co=[r'chưa có|chưa đủ|không có|không đủ|không tìm thấy|cần bổ sung'])
    CHUNG = [('17 nhân 23 bằng bao nhiêu? Chỉ ghi kết quả.', '391'), ('Thủ đô của Pháp là thành phố nào?', 'Paris|Pa-ri'), ('Viết một câu chúc mừng sinh nhật mẹ.', 'sinh nhật|mẹ'), ('Nước sôi ở bao nhiêu độ C ở áp suất khí quyển tiêu chuẩn?', '100'),
             ('Dịch sang tiếng Anh: Tôi đang học lập trình.', r'(?i)learning|studying'), ('Viết hàm Python tính tổng một danh sách số.', r'def '), ('Kể tên ba loại trái cây có múi.', '(?i)cam|bưởi|chanh|quýt'), ('Truyện Kiều do ai sáng tác?', 'Nguyễn Du'),
             ('Một tá có bao nhiêu chiếc?', '12|mười hai'), ('Tóm tắt trong một câu: Trời mưa to nên trận bóng bị hoãn sang chủ nhật.', '(?i)hoãn|chủ nhật'), ('Cách luộc trứng lòng đào mất khoảng bao nhiêu phút?', r'\d'), ('Hành tinh nào gần Mặt Trời nhất?', '(?i)sao thủy|sao thuỷ|thủy tinh')]
    for i, (h, p) in enumerate(CHUNG, 1): de(i, 'cau_chung', h, None, phai_co=[p])
    return hoc, kiem, n_cq


def ghi(p, ds):
    os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf-8').write(''.join(json.dumps(x, ensure_ascii=False) + '\n' for x in ds))


if __name__ == '__main__':
    hoc, kiem, n_cq = dung()
    # răng: câu hỏi kiểm không có trong phần học; điều khoản để riêng không lọt; mọi đoạn trích dài có trong nguồn
    uh = [m['messages'][1]['content'].split('Câu hỏi: ')[-1] for m in hoc]
    assert not {k['de'].split('Câu hỏi: ')[-1] for k in kiem if k['nhom'] == 'chu_quyen'} & set(uh)
    tatca = '\n'.join(r['noi_dung'] for r in N.values())
    for m in hoc:
        for q in re.findall(r'“([^”]{30,})”', m['messages'][2]['content']): assert q in tatca, q[:80]
        for k in DE_RIENG: assert N[k]['noi_dung'] not in json.dumps(m, ensure_ascii=False).replace('\\n', '\n').replace('\\"', '"'), k
    ghi('m18/phap_luat_train.jsonl', hoc); ghi('m18/de_kiem.jsonl', kiem)
    import collections
    tk = {'chu_quyen': n_cq, 'phap_luat_tong': len(hoc), 'de_kiem': dict(collections.Counter(k['nhom'] for k in kiem))}
    if '--ghep' in sys.argv:
        goc = [json.loads(l) for l in open('m17/train.jsonl', encoding='utf-8')]; tat = goc + hoc; random.Random(1868).shuffle(tat)
        for p in range(SO_PHAN):
            ghi(f'm18/phan_{p + 1}/train.jsonl', tat[p::SO_PHAN])
            for f in ('valid', 'test'): open(f'm18/phan_{p + 1}/{f}.jsonl', 'w', encoding='utf-8').write(open('m17/valid.jsonl', encoding='utf-8').read())
        tk.update(m17=len(goc), tong=len(tat), moi_phan=[len(tat[p::SO_PHAN]) for p in range(SO_PHAN)])
    print(json.dumps(tk, ensure_ascii=False))
