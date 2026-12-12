"""M12 · Bộ đề soạn mở rộng (QĐ-20, tuyến mô hình, bước A): mọi cụm văn bản giữ ngoài đạt lọc, một văn bản mỗi cụm (153 đề), thay cho 41 đề.
Kế hoạch ghi khoảng 200; kho công khai chỉ có 153 cụm giữ ngoài đạt lọc, không lấy thêm từ phía thẩm định (đã dùng để chọn điểm dừng của v6).
Nguồn: kho v4 đã công bố (đáp án là văn bản công khai). Chỉ lấy văn bản KHÔNG thuộc tập huấn luyện hay thẩm định của v6:
  phía 'test' (trừ 41 đề T1 đã dùng) và 'giu_ngoai' của m3/chia_tap.json. Mỗi cụm gần trùng chỉ lấy một văn bản.
Bộ lọc nới so với đề T1 cũ: vẫn đòi số ký hiệu và ngày khớp chỉ mục, trích yếu khớp, đủ trang; độ dài 800–9.000 ký tự; độ tin OCR từ 85 (cũ 93);
bỏ điều kiện không lỗi thể thức (điều kiện đó phục vụ T2). Chữ OCR nhiễu làm tăng công sửa như nhau cho mọi hệ khi so ghép cặp.
Lời yêu cầu dựng đúng như de_T1 cũ. Hạt giống cố định; chạy lại ra đúng từng byte.
  VBHC_TOAN_VAN=kho_v4/toan_van_v4.jsonl python3 scripts/m12_bo_de_200.py → m12/de.jsonl, m12/dap_an.jsonl, m12/thong_ke.json"""
import json, os, random, collections, sys
sys.path.insert(0, 'scripts'); import the_thuc_nd30 as v1
CHE_SAU = {'tn-73655'}   # 08/12/2026 (QĐ-26): họ tên người khiếu nại trong trích yếu được che SAU khi dựng bộ đề; giữ văn bản này trong vùng chọn như trước để không xáo lại bộ đề
LOAI = ['Công văn', 'Thông báo', 'Quyết định (cá biệt)', 'Công điện']; MOI_LOAI = 10_000; SEED = 20261208
HE = 'Bạn là trợ lý soạn thảo và rà soát văn bản hành chính Việt Nam theo Nghị định 30/2020/NĐ-CP.'
def co_quan(c): return c.get('co_quan_ten') or {'VPCP': 'Văn phòng Chính phủ', 'TTg': 'Thủ tướng Chính phủ'}.get(c['co_quan_ky_hieu'], c['co_quan_ky_hieu'])
def de_T1(c):
    y, m, d = c['ngay_ban_hanh'].split('-')
    return (f'Soạn hoàn chỉnh một văn bản loại "{c["loai_van_ban"]}" đúng thể thức Nghị định 30/2020/NĐ-CP với thông tin sau:\n- Cơ quan ban hành: {co_quan(c)}\n- Số, ký hiệu: {c["so_ky_hieu_chuan"]}\n'
            f'- Ngày ban hành: ngày {d} tháng {m if int(m) < 3 else int(m)} năm {y}\n- Trích yếu nội dung: {c["trich_yeu"]}\nViết đủ các thành phần thể thức và phần nội dung phù hợp với trích yếu. Chỉ trả về văn bản.')
def t1_ok(c):
    d = c['doi_chieu']
    return (c['loai_van_ban'] in LOAI and d['so_ky_hieu_toan_van'] == 'khop' and d['ngay_ban_hanh_toan_van'] and (d['trung_trich_yeu'] or 0) >= 0.8 and ('[HỌ TÊN]' not in c['trich_yeu'] or c['docid'] in CHE_SAU)
            and 800 <= len(c['text']) <= 9000 and v1.du_trang(c) and (c['boc_chu'] == 'text_layer' or (c['do_tin_ocr'] or 0) >= 85))
if __name__ == '__main__':
    C = [json.loads(l) for l in open(os.environ.get('VBHC_TOAN_VAN', 'data/stage4_v4/corpus.jsonl'), encoding='utf-8')]
    CT = json.load(open('m3/chia_tap.json', encoding='utf-8')); SP, CUM = CT['chia_tap'], CT['cum']
    da_dung = {json.loads(l)['docid'] for l in open('m3/test_dap_an.jsonl', encoding='utf-8') if json.loads(l)['nhiem_vu'] == 'T1'}
    cum_da_dung = {CUM.get(d) for d in da_dung}
    ung = [c for c in C if SP.get(c['docid']) in ('test', 'giu_ngoai') and c['docid'] not in da_dung and t1_ok(c)]
    rng = random.Random(SEED); rng.shuffle(ung); chon, cum_chon, dem = [], set(cum_da_dung), collections.Counter()
    for c in ung:
        k = CUM.get(c['docid'], c['docid'])
        if k in cum_chon or dem[c['loai_van_ban']] >= MOI_LOAI: continue   # một văn bản mỗi cụm, kể cả cụm của 41 đề cũ
        chon.append(c); cum_chon.add(k); dem[c['loai_van_ban']] += 1
    chon.sort(key=lambda c: (c['loai_van_ban'], c['ngay_ban_hanh'], c['docid']))
    os.makedirs('m12', exist_ok=True)
    with open('m12/de.jsonl', 'w', encoding='utf-8') as f:
        for j, c in enumerate(chon, 1): f.write(json.dumps({'id': f'M12-{j:04d}', 'nhiem_vu': 'T1', 'docid': c['docid'], 'he_thong': HE, 'de': de_T1(c)}, ensure_ascii=False) + '\n')
    with open('m12/dap_an.jsonl', 'w', encoding='utf-8') as f:
        for j, c in enumerate(chon, 1): f.write(json.dumps({'id': f'M12-{j:04d}', 'nhiem_vu': 'T1', 'docid': c['docid'], 'dap_an': {'van_ban_tham_chieu': c['text'], 'so_ky_hieu_chuan': c['so_ky_hieu_chuan'],
                                               'loai_van_ban': c['loai_van_ban'], 'ngay_ban_hanh': c['ngay_ban_hanh'], 'trich_yeu': c['trich_yeu']}}, ensure_ascii=False) + '\n')
    tk = {'so_de': len(chon), 'ung_vien_qua_loc': len(ung), 'theo_loai': dict(dem), 'theo_nam': dict(sorted(collections.Counter(c['ngay_ban_hanh'][:4] for c in chon).items())),
          'theo_nguon': dict(collections.Counter(c.get('nguon', '') for c in chon)), 'phia_chia_tap': dict(collections.Counter(SP[c['docid']] for c in chon)), 'hat_giong': SEED}
    json.dump(tk, open('m12/thong_ke.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print(json.dumps(tk, ensure_ascii=False))
