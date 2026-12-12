"""Bước C của v8 (QĐ-37): chọn mẫu 50 ghi chép cho AI kiểm độc lập. Hạt giống công bố trước 20261210, phân tầng theo mức
(đủ 20, thiếu 20, bút phê 10), lấy kèm toàn văn văn bản đích từ kho v4. Chạy: python3 scripts/v8/chon_mau_kiem_ai.py <ghi_chep.jsonl> <ra.jsonl>"""
import json, sys, random, lzma
G = [json.loads(l) for l in open(sys.argv[1], encoding='utf-8')]
raw = lzma.decompress(b''.join(open(f'kho_v4/toan_van_v4.jsonl.xz.phan0{i}', 'rb').read() for i in range(3))).decode('utf-8')
K = {}
for l in raw.splitlines():
    if l.strip(): d = json.loads(l); K[d['docid']] = d
r = random.Random(20261210); ra = []
for muc, n in (('du', 20), ('thieu', 20), ('but_phe', 10)):
    ds = sorted((x for x in G if x['muc'] == muc), key=lambda x: x['ma']); r.shuffle(ds); ra += ds[:n]
with open(sys.argv[2], 'w', encoding='utf-8') as o:
    for x in ra: o.write(json.dumps({'ma': x['ma'], 'loai': x['loai'], 'muc': x['muc'], 'luot': x['luot'], 'ghi_chep': x['ghi_chep'], 'van_ban': K[x['docid']]['text']}, ensure_ascii=False) + '\n')
print(len(ra))
