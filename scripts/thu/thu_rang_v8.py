"""Răng cổng ghi chép ngược v8 (QĐ-37): mỗi lỗi tiêm vào phải bị cổng tất định bắt; ghi chép tốt phải qua."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'v8'))
import ghi_chep_nguoc as G
VB = """VĂN PHÒNG CHÍNH PHỦ
Số: 632/VPCP-CN Hà Nội, ngày 26 tháng 01 năm 2022
V/v Đề xuất phát triển ngành xe điện Việt Nam
Kính gửi: Bộ Công Thương.
Xét đề nghị của Hiệp hội các nhà sản xuất ô tô tại văn bản số 15/HH ngày 10 tháng 01 năm 2022 về phát triển ngành xe điện, Phó Thủ tướng Lê Văn Thành có ý kiến như sau:
Giao Bộ Công Thương chủ trì, phối hợp với Bộ Tài chính, Bộ Kế hoạch và Đầu tư nghiên cứu kiến nghị nêu trên, đề xuất chính sách phù hợp, báo cáo Thủ tướng Chính phủ trước ngày 30 tháng 3 năm 2022.
Văn phòng Chính phủ thông báo để các cơ quan biết, thực hiện./.
Nơi nhận:
- Như trên;"""
TOT = """- HH ô tô đề nghị (vb 15/HH, 10/01/2022) phát triển xe điện
- PTT Thành giao: Bộ Công Thương chủ trì xem xét kiến nghị; phối hợp: Bộ Tài chính, Bộ Kế hoạch và Đầu tư
- đề xuất chính sách, báo cáo TTg trước 30/3/2022
- VPCP thông báo các cơ quan thực hiện, Văn phòng Chính phủ gửi Bộ Công Thương làm đầu mối xử lý kiến nghị của hiệp hội về xe điện trong nước"""
loi = 0
def phai(ten, dk):
    global loi; print(('ĐẠT ' if dk else 'HỎNG') + ' ' + ten); loi += (not dk)
phai('ghi chép tốt qua cổng', G.kiem(TOT, VB, 'du') == [])
phai('bịa số bị bắt', any(x.startswith('so_la') for x in G.kiem(TOT.replace('30/3/2022', '15/4/2022'), VB, 'du')))
CHEP = ('- Giao Bộ Công Thương chủ trì, phối hợp với Bộ Tài chính, Bộ Kế hoạch và Đầu tư nghiên cứu kiến nghị nêu trên, đề xuất chính sách phù hợp, '
        'báo cáo Thủ tướng Chính phủ trước ngày 30/3/2022\n- Xét đề nghị của Hiệp hội các nhà sản xuất ô tô về phát triển ngành xe điện')
phai('ghi chép chép phần lớn văn bản bị bắt', any(x.startswith('chep') for x in G.kiem(CHEP, VB, 'du')))
phai('một cụm cố định trùng (dưới 30% chữ) không bị coi là chép', not any(x.startswith('chep') for x in G.kiem(TOT + '\n- phối hợp với Bộ Tài chính, Bộ Kế hoạch và Đầu tư nghiên cứu kiến nghị nêu trên', VB, 'du')))
phai('"Ngày 26 tháng 01" viết hoa vẫn nhận ra 26/1/2022', '26/1/2022' in G.so_trong('Ngày 26 tháng 01 năm 2022') and '26/01' in G.so_trong('Ngày 26 tháng 1'))
phai('quá ngắn bị bắt', any(x.startswith('do_dai') for x in G.kiem('- BCT xử lý', VB, 'du')))
phai('mức đủ thiếu cơ quan bị bắt', 'thieu_co_quan' in G.kiem(TOT.replace('phối hợp: Bộ Tài chính, Bộ Kế hoạch và Đầu tư', '').replace('Bộ Công Thương', 'cơ quan'), VB, 'du'))
phai('bút phê ngắn qua cổng', G.kiem('Giao BCT nghiên cứu kiến nghị xe điện của HH, báo cáo TTg trước 30/3/2022.', VB, 'but_phe') == [])
phai('than() bỏ phần đầu và Nơi nhận', 'Nơi nhận' not in G.than(VB) and 'Số: 632' not in G.than(VB))
# cổng v2 (QĐ-45): luật nghĩa kiem2
phai('kiem2: ghi chép tốt qua', G.kiem2(TOT, VB, 'du') == [])
phai('kiem2: lấy ngày của văn bản viện dẫn làm hạn bị bắt', 'han_trich_dan' in G.kiem2('- Giao Bộ Công Thương nghiên cứu kiến nghị xe điện\n- Hạn: trước 10/01/2022', VB, 'but_phe'))
phai('kiem2: hạn thật của văn bản không bị bắt', 'han_trich_dan' not in G.kiem2('- Bộ Công Thương báo cáo Thủ tướng trước 30/3/2022', VB, 'but_phe'))
phai('kiem2: bịa "cuộc họp" bị bắt', 'hop_bia' in G.kiem2(TOT + '\n- Cuộc họp thống nhất giao Bộ Công Thương', VB, 'du'))
phai('kiem2: đổi "trước" thành "trong" bị bắt', 'doi_moc' in G.kiem2(TOT.replace('trước 30/3/2022', 'trong ngày 30/3/2022'), VB, 'du'))
phai('kiem2: câu cụt bị bắt', 'cut' in G.kiem2(TOT + '\n- Bộ Công Thương phối hợp với các', VB, 'du'))
import tham_dinh as TD
phai('thẩm định: đọc CÓ/KHÔNG/lạ đúng', [TD.doc_tra_loi(x) for x in ('CÓ.', 'Không', 'KHÔNG phải', '<think></think>CÓ', 'Có lẽ', '???')] == ['CO', 'KHONG', 'KHONG', 'CO', 'KHAC:CÓ LẼ', 'KHAC:???'])
phai('thẩm định: dòng ngắn dưới 4 chữ không thẩm định', TD.dong_y('- BCT\n- Bộ Công Thương chủ trì nghiên cứu') == ['Bộ Công Thương chủ trì nghiên cứu'])
sys.exit(1 if loi else 0)
