"""M17 (QĐ-64) · tập huấn luyện tiếp cho 14B: tập m16 bỏ các bài T1 mà câu trả lời mẫu VẪN còn tên người hoặc tên cơ quan không có
trong đầu vào (bộ bắt QĐ-61 còn cờ), rồi nhân đôi các bài T1 còn lại. Không thêm chữ mới nào: chỉ lọc và lặp bài m16 đã qua AI kiểm.

Lý do: m16 ghi "bai_bo_cat_rong_con_co_ten_nguoi_hoac_don_vi_ngoai_tu_dien" = 294/671 bài T1, tức gần nửa số bài mẫu vẫn dạy mô hình
viết tên cơ quan, tên người không có trong đầu vào; B2 (14B) còn 27,8% bài có tên cơ quan tự thêm. Luật đầu mối: "nếu cái gì không có
dữ liệu chuẩn đủ tin cậy thì loại bỏ". Nhân đôi để tỷ lệ bài T1 không tụt khi bỏ.

  python3 scripts/m17_du_lieu.py      → m17/train.jsonl, m17/valid.jsonl (= m16/valid.jsonl), m17/thong_ke.json (tất định)
Cần m16 đã dựng (scripts/m16_du_lieu_l13.py)."""
import json, os, sys, shutil
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(G); sys.path[:0] = ['scripts', 'ban_soan_thao']
import loi


def la_t1(vd): return vd['messages'][-2]['role'] == 'user' and vd['messages'][-2]['content'].startswith('Soạn hoàn chỉnh')


def con_co(vd):
    dv, bai = vd['messages'][-2]['content'], vd['messages'][-1]['content']
    return [c['ma'] for c in loi.kiem_noi_dung(bai, dv, '', soan=True)
            if c['nhom'] == 'khong_co_trong_dau_vao' and c['ma'] in ('ten_nguoi_tu_them', 'don_vi_tu_them')]


def main():
    tk = {'bai_m16': 0, 'T1_m16': 0, 'T1_bo_vi_con_ten_nguoi': 0, 'T1_bo_vi_con_don_vi': 0, 'T1_giu': 0, 'khac_giu': 0}
    giu_t1, khac = [], []
    for l in open('m16/train.jsonl', encoding='utf-8'):
        vd = json.loads(l); tk['bai_m16'] += 1
        if not la_t1(vd): khac.append(l); continue
        tk['T1_m16'] += 1; c = con_co(vd)
        if c:
            tk['T1_bo_vi_con_ten_nguoi'] += 'ten_nguoi_tu_them' in c; tk['T1_bo_vi_con_don_vi'] += 'don_vi_tu_them' in c; continue
        giu_t1.append(l)
    tk['T1_giu'] = len(giu_t1); tk['khac_giu'] = len(khac)
    os.makedirs('m17', exist_ok=True)
    # thứ tự tất định: bài gốc theo thứ tự m16, rồi bản lặp của bài T1 theo thứ tự m16 (mlx-lm tự xáo khi huấn luyện)
    hang = []
    for l in open('m16/train.jsonl', encoding='utf-8'):
        if l in khac or l in giu_t1: hang.append(l)
    hang += giu_t1
    open('m17/train.jsonl', 'w', encoding='utf-8').write(''.join(hang))
    shutil.copy('m16/valid.jsonl', 'm17/valid.jsonl')
    tk['bai_m17'] = len(hang); tk['quy_tac'] = 'QĐ-64: bỏ bài T1 còn cờ tên người/tên cơ quan không có trong đầu vào; nhân đôi bài T1 còn lại'
    json.dump(tk, open('m17/thong_ke.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps(tk, ensure_ascii=False))


if __name__ == '__main__':
    main()
