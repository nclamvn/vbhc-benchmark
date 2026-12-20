"""QĐ-65 phiên 1 · dựng gói tài liệu cho hội đồng mô phỏng cán bộ dùng thử bản nháp (v1.1 vs B4, mù A/B).
  python3 scripts/hd65_phien1.py   → ket_qua/hd65/phien1/goi_<vai>.json (đưa agent đóng vai), khoa.json (KHÔNG đưa)
Tất định: thứ tự A/B theo hạt giống cố định."""
import json, os, random, sys, importlib.util
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(G); sys.path[:0] = ['scripts', 'ban_soan_thao']
import loi
s = importlib.util.spec_from_file_location('d', 'scripts/do_qd62.py'); d = importlib.util.module_from_spec(s); sys.argv = ['x']; s.loader.exec_module(d)

DE13 = ['T1-0005', 'T1-0008', 'T1-0009', 'T1-0010', 'T1-0012', 'T1-0018', 'T1-0019', 'T1-0020', 'T1-0025', 'T1-0026', 'T1-0028', 'T1-0035', 'T1-0041']
VAI = {
 'P1': 'Văn thư UBND cấp xã, 8 năm công tác, quen soạn công văn, thông báo, giấy mời; máy tính cũ, mạng chập chờn; sợ sai thể thức vì bị văn phòng huyện/tỉnh trả lại.',
 'P2': 'Công chức Văn phòng – Thống kê cấp xã, 4 năm công tác, kiêm nhiều việc, soạn báo cáo, kế hoạch; dùng điện thoại nhiều hơn máy tính.',
 'P3': 'Chuyên viên một Sở ở tỉnh, 10 năm công tác, soạn tờ trình, công văn gửi UBND tỉnh và các sở; thạo Word, hay dùng mẫu cũ.',
 'P4': 'Chánh Văn phòng một Sở, người duyệt và ký nháy văn bản trước khi trình Giám đốc; khắt khe về thể thức, thẩm quyền và trách nhiệm ký.',
 'P5': 'Chuyên viên Vụ Pháp chế một Bộ, chuyên soát căn cứ pháp lý và thẩm quyền ban hành; cẩn trọng với mọi thông tin chưa có nguồn.',
 'P6': 'Trưởng phòng chuyên môn cấp tỉnh, ít thời gian, đọc lướt; muốn bản nháp dùng được ngay; e ngại công cụ mới nếu cơ quan chưa cho phép.',
}
PHIEU = ['1. Chỗ máy đánh dấu (cờ) đúng là chỗ tôi cũng sẽ sửa (1–5)', '2. Máy đánh dấu nhầm nhiều, gây mất thời gian (1–5)',
         '3. Để trống có gạch chân an toàn hơn máy điền sẵn (1–5)', '4. Bản này tải về Word dùng được ngay, không phải sửa thể thức (1–5)',
         '5. Tôi sẽ dùng công cụ này nếu được phép dùng trong cơ quan (1–5)', '6. Chỗ máy bỏ sót mà tôi thấy (ghi cụ thể)',
         '7. Chỗ máy báo sai (ghi cụ thể)', '8. Điều cần nhất để dùng được thật', '9. Cơ quan tôi có cho dùng công cụ kiểu này không; vướng ở đâu']
F = {'v1.1': 'ket_qua/qd62/p20_B1_8b_l13_m3.jsonl', 'B4': 'ket_qua/qd62/p20_B4_14b_m17_m3.jsonl'}
DIEM = {'v1.1': 'ket_qua/qd62/p20_B1_8b_l13_m3_diem.json', 'B4': 'ket_qua/qd62/p20_B4_14b_m17_m3_diem.json'}
TEN_LUAT = {'L01': 'Quốc hiệu, tiêu ngữ', 'L02': 'Tên cơ quan ban hành', 'L03': 'Số, ký hiệu', 'L04': 'Địa danh, ngày tháng', 'L05': 'Tên loại, trích yếu',
            'L06': 'Căn cứ ban hành', 'L07': 'Nội dung', 'L08': 'Chữ ký', 'L09': 'Nơi nhận', 'L10': 'Lưu VT', 'L11': 'Quyền hạn, chức vụ người ký', 'L12': 'Kết thúc nội dung'}


def main():
    DE = {json.loads(l)['id']: json.loads(l) for l in open('m3/test_de.jsonl', encoding='utf-8')}
    bai = {h: {json.loads(l)['id']: json.loads(l)['tra_loi'] for l in open(f, encoding='utf-8')} for h, f in F.items()}
    diem = {h: json.load(open(f, encoding='utf-8'))['tung_muc'] for h, f in DIEM.items()}
    r = random.Random(65001)
    # 6 vai × 3 đề = 18 lượt trên 13 đề: mọi đề có ít nhất 1 vai, 5 đề có 2 vai
    thu_tu = DE13 + DE13[:5]; r.shuffle(thu_tu)
    phan = {v: [] for v in VAI}; i = 0
    for v in VAI:
        while len(phan[v]) < 3:
            if thu_tu[i] not in phan[v]: phan[v].append(thu_tu.pop(i)); i = 0
            else: i += 1
    khoa = {}; os.makedirs('ket_qua/hd65/phien1', exist_ok=True)
    for v, ds in phan.items():
        goi = {'nhan': 'Hội đồng mô phỏng QĐ-65 phiên 1 (AI đóng vai, không phải người thật)', 'vai': v, 'chan_dung': VAI[v], 'phieu': PHIEU, 'de': []}
        for de_id in ds:
            de = d.de_that(DE[de_id]['de']); cap = ['v1.1', 'B4']; r.shuffle(cap)
            muc = {'ma_de': de_id, 'yeu_cau': de, 'ban_nhap': {}}
            for nhan, h in zip('AB', cap):
                t = bai[h][de_id]
                co = [{'loai': c['ma'], 'cho': c['doi_tuong']} for c in loi.kiem_noi_dung(t, de, d.ngay_de(de), soan=True) if c['nhom'] == 'khong_co_trong_dau_vao']
                tt = [TEN_LUAT.get(x, x) for x in diem[h].get(de_id, {}).get('luat_sai', [])]
                muc['ban_nhap'][nhan] = {'van_ban': t, 'co_may_tu_them': co, 'loi_the_thuc_may_bao': tt}
                khoa[f'{v}/{de_id}/{nhan}'] = h
            goi['de'].append(muc)
        json.dump(goi, open(f'ket_qua/hd65/phien1/goi_{v}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    json.dump(khoa, open('ket_qua/hd65/phien1/khoa.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print({v: ds for v, ds in phan.items()})


if __name__ == '__main__':
    main()
