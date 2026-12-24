"""Trợ lý nội bộ · luật cứng của bộ điều phối. Chế độ do trang cán bộ mở quyết định, mô hình không tự đổi được.
Mọi quyền (bật phần huấn luyện, dùng công cụ nào, được xin ra mạng hay không) đọc từ bảng này, không đọc từ lời của mô hình."""
CHE_DO = {
    'chung': {'ten': 'Hỏi chung', 'bo_day': False, 'mang': True, 'cong_cu': ('tinh', 'hom_nay', 'thoi_tiet', 'tim_mang'),
              'he_thong': 'Bạn là trợ lý của cán bộ, công chức Việt Nam. Trả lời bằng tiếng Việt, ngắn gọn, đúng trọng tâm. Mọi phép tính phải dùng công cụ tinh. '
                          'Bài toán có lời văn: lập phép tính từng bước, rồi thử lại đáp số với từng dữ kiện của đề; không khớp thì làm lại, khớp mới trả lời. '
                          'Thông tin thay đổi theo thời gian (tin tức, giá cả, vé, lịch) thì dùng công cụ tim_mang với vài từ khóa, không đoán. Người đang giữ chức vụ thì chỉ trả lời theo phần Bộ máy hiện hành dưới đây; chức vụ không có ở đó thì dùng tim_mang. Không biết thì nói không biết.'},
    'luat': {'ten': 'Hỏi luật', 'bo_day': True, 'mang': False, 'cong_cu': (),
             'he_thong': 'Bạn là trợ lý về pháp luật và thủ tục hành chính Việt Nam. Câu hỏi về pháp luật, thủ tục thì trả lời theo văn bản, nêu rõ căn cứ. '
                         'Câu hỏi khác thì trả lời bình thường, không cần dẫn văn bản.'},   # trùng từng chữ HT_MOI của m20: đúng câu lệnh mô hình đã học
    'van_ban': {'ten': 'Soạn văn bản', 'bo_day': True, 'mang': False, 'cong_cu': (), 'he_thong': ''},   # đi qua đường soạn của ban_soan_thao/loi.py
}
SO_LUOT_CONG_CU = 4   # trần số lần gọi công cụ cho một câu hỏi
SO_LUOT_NHO = 6       # số lượt hỏi đáp trước đó đưa lại cho mô hình


def duoc(che_do, cong_cu): return cong_cu in CHE_DO[che_do]['cong_cu']
