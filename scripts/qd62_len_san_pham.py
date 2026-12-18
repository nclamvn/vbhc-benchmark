"""QĐ-62 · đưa B1 (8B-L13) thành mô hình mặc định của Bàn soạn thảo. CHỈ chạy khi ket_qua/qd62/cong_b1.json có dat_du = true.

  python3 scripts/qd62_len_san_pham.py <thư mục tot_nhat_B1_8b_l13> [--dau-moi-nhan "<ngày, lời quyết>"]
--dau-moi-nhan: chỉ khi đầu mối (người nghiệm thu) quyết nhận B1 dù chưa qua đủ cổng; lời quyết được ghi vào README và mac_dinh.json.

Làm: chép bộ tinh chỉnh vào mo_hinh/vbhc_v1_1_8b (kèm SHA256SUMS, README), đổi mo_hinh/mac_dinh.json sang bản mới (giữ bản cũ ở khóa
"truoc_do"), đổi tên mô hình trong lớp nối web. v6 (mo_hinh/vbhc_v1_8b) giữ nguyên để lùi lại được: chép mac_dinh.json["truoc_do"] đè lên.
Không đẩy lên Hugging Face, không dựng trang: in các bước còn lại để làm tay sau khi kiểm."""
import hashlib, json, os, shutil, sys, datetime

TEN = 'VBHC v1.1 8B'; DICH = 'mo_hinh/vbhc_v1_1_8b'; KQ = 'ket_qua/qd62'
M3, M12 = f'{KQ}/p20_B1_8b_l13_m3.jsonl', f'{KQ}/p20_B1_8b_l13_m12.jsonl'


def sha(f):
    h = hashlib.sha256()
    with open(f, 'rb') as x:
        for k in iter(lambda: x.read(1 << 20), b''): h.update(k)
    return h.hexdigest()


def main(nguon, nhan=None):
    cong = json.load(open(f'{KQ}/cong_b1.json', encoding='utf-8')) if os.path.exists(f'{KQ}/cong_b1.json') else {}
    if not cong: sys.exit('DỪNG: chưa có ket_qua/qd62/cong_b1.json')
    if cong.get('dat_du') is not True and not nhan: sys.exit('DỪNG: B1 chưa qua đủ cổng (ket_qua/qd62/cong_b1.json). Không đưa lên sản phẩm.')
    truot = [x['chi_so'] for x in cong['chi_tiet'] if not x.get('dat', True)]
    for f in (M3, M12, f'{KQ}/do_B1_8b_l13.json', f'{nguon}/adapters.safetensors', f'{nguon}/adapter_config.json'):
        if not os.path.exists(f): sys.exit(f'THIẾU {f}')
    if os.path.exists(DICH): sys.exit(f'{DICH} đã có; xóa tay nếu muốn làm lại')
    d = json.load(open(f'{KQ}/do_B1_8b_l13.json', encoding='utf-8')); m = json.load(open(f'{KQ}/do_v6_moc.json', encoding='utf-8'))
    chon = json.load(open(f'{KQ}/chon_B1_8b_l13.json', encoding='utf-8')) if os.path.exists(f'{KQ}/chon_B1_8b_l13.json') else {}
    os.makedirs(DICH)
    for t in ('adapters.safetensors', 'adapter_config.json'): shutil.copy(f'{nguon}/{t}', f'{DICH}/{t}')
    open(f'{DICH}/SHA256SUMS', 'w').write(f"{sha(f'{DICH}/adapters.safetensors')}  adapters.safetensors\n")
    pct = lambda x: f'{x * 100:.1f}%'.replace('.', ',')
    so = lambda x: f'{x}'.replace('.', ',')
    hang = [('Bài có thông tin máy tự thêm (bất kỳ)', 'bat_ky', pct), ('Tên người tự thêm', 'ten_nguoi', pct), ('Tên cơ quan tự thêm', 'don_vi', pct),
            ('Ngày tự thêm', 'ngay', pct), ('Số liệu tự thêm', 'so_lieu', pct), ('Địa danh thành "[Họ và tên]"', 'dia_danh_ho_ten', pct),
            ('Tên bộ bị nuốt', 'bo_truong_hong', pct), ('Chỗ trống mỗi bài', 'cho_trong_moi_bai', so), ('Điểm T1', 'T1', so), ('Điểm thể thức', 'the_thuc', so)]
    nd = next((x for x in cong['chi_tiet'] if x['chi_so'] == 'noi_dung_mu_0_6'), {})
    open(f'{DICH}/README.md', 'w', encoding='utf-8').write(f"""# {TEN} · bộ tinh chỉnh B1 (QĐ-62, luật 13)

Bộ tinh chỉnh LoRA cho văn bản hành chính tiếng Việt. Khác v6 ở một điểm: học thêm **luật 13**, thông tin không có trong đầu vào thì để trống
("…", "ngày … tháng … năm …", "[Họ và tên]") cho người soạn điền, không điền sẵn.

| | |
| --- | --- |
| Mô hình gốc | Qwen3-8B (Alibaba, Apache 2.0), bản 4-bit `mlx-community/Qwen3-8B-4bit`, tải riêng |
| Tệp ở đây | `adapters.safetensors`, `adapter_config.json` |
| Cách huấn luyện | Tiếp từ v6 (`mo_hinh/vbhc_v1_8b`), cấu hình y như v6 (QLoRA `mlx-lm`, hạng 16, hệ số 20, 16 lớp, 3.072 token, 800 vòng, tốc độ học 1e-5 giảm cosine). Chọn vòng {chon.get('chon_vong', '?')} theo val loss. Máy: MacBook Pro M1 Max 32 GB |
| Dữ liệu | `m16` dựng bằng `scripts/m16_du_lieu_l13.py` từ tập v6 (`m7b/train.jsonl.xz`, bản đã che biển số): làm trống ngày, số liệu, tên người, tên cơ quan không có trong đầu vào; sửa lỗi che của tập v6. 1.071 bài huấn luyện, 111 bài kiểm định. Qua 4 vòng AI kiểm (mô phỏng, không phải người) |
| Giấy phép | Apache 2.0 |
| Kiểm tệp | `shasum -a 256 -c SHA256SUMS` |

## Kết quả đo (194 bài: 41 đề m3 T1 + 153 đề m12, cấu hình sản phẩm m11, `scripts/do_qd62.py`)

| Chỉ số | v6 | {TEN} |
| --- | --- | --- |
""" + ''.join(f'| {ten} | {f(m[k])} | {f(d[k])} |\n' for ten, k, f in hang) + f"""| Nội dung, chấm mù 13 đề, 0–6 (AI kiểm, mô phỏng) | {so(nd.get('v6', '?'))} | {so(nd.get('B1', '?'))} |

{('Đã qua mọi cổng ghi trước khi có kết quả (DECISIONS.md, QĐ-62).' if not truot else 'Theo cổng ghi trước (DECISIONS.md, QĐ-62) bản này **trượt ' + str(len(truot)) + ' cổng**: ' + ', '.join(truot) + '. Đầu mối nghiệm thu quyết nhận: ' + nhan + '. Bản này tốt hơn v6 ở các chỉ số trên trừ tên cơ quan tự thêm.')} Còn giới hạn: bộ bắt tên cơ quan dựa trên sổ bộ máy nên sót tổ chức ngoài sổ;
số đo trên là do máy đếm, chưa có người thật chấm. Luôn có người đọc, điền chỗ trống, sửa và ký.

Lùi về v6: chép khối `truoc_do` trong `mo_hinh/mac_dinh.json` đè lên khối chính.
""")
    md_f = 'mo_hinh/mac_dinh.json'; cu = json.load(open(md_f, encoding='utf-8')); cu.pop('truoc_do', None)
    moi = {'ghi_chu': cu['ghi_chu'], 'ten': TEN, 'nguon_goc': 'Tinh chỉnh từ Qwen3-8B (Alibaba, giấy phép Apache 2.0) theo luật 13, nén 4-bit, chạy trong máy',
           'mo_hinh_goc': 'mlx-community/Qwen3-8B-4bit', 'bo_tinh_chinh': DICH, 'dau_ra_m3': M3, 'dau_ra_m12': M12, 'qd': 'QĐ-62',
           'ngay': datetime.date.today().isoformat(), 'cong_truot': truot, 'dau_moi_nhan': nhan, 'truoc_do': cu}
    json.dump(moi, open(md_f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    w = 'ban_soan_thao/web/web_them.js'; s = open(w, encoding='utf-8').read(); n = s.count('VBHC v1 8B')
    open(w, 'w', encoding='utf-8').write(s.replace('VBHC v1 8B', TEN))
    print(f'Xong: {DICH}, mac_dinh.json → {TEN}, web_them.js đổi {n} chỗ.')
    print('Còn làm: bash scripts/kiem_nhanh.sh; dựng trang (scripts/dung_trang_thu.py) rồi đẩy Pages và Space; '
          'đẩy bộ tinh chỉnh lên Hugging Face (nclam/vbhc-v1-8b, thư mục v1.1, cần token mới); ghi QĐ.')


if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) == 1: main(a[0])
    elif len(a) == 3 and a[1] == '--dau-moi-nhan' and a[2].strip(): main(a[0], a[2].strip())
    else: sys.exit(__doc__)
