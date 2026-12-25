"""M24 (QĐ-75) · m23, che thêm chi tiết cụ thể mà đầu vào không có. Tìm ra khi đọc bài của B10 tối 25/12/2026: máy tự đặt tên bài báo ("Hàng chục nghìn ha rừng bị mất trắng") ở 8/194 bài,
vì bài mẫu m23 còn giữ tên bài báo, tên xã huyện, tên công ty thật mà lời yêu cầu không nêu.
  python3 scripts/m24_du_lieu.py     → m24/ (tất định, cùng văn bản và cùng hạt giống với m23, chỉ khác phần che)"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m23_du_lieu as M, so_ngoai_de as SN
H = M.SN.H
NOI = r'(?!(?:và|của|tại|với|do|để|theo|về|có|cho|trong|tới|đến|từ|là|các|được|trên|đã|ở|hoặc|cùng|phối|thuộc|cũng|sẽ|gửi|nghiên|khẩn|chủ|thực|tiếp|ký|làm|vào|khi|như|này|nêu|đang)\b)'
TEN = rf'[{H}][\wà-ỹ]*(?: (?:[{H}][\wà-ỹ]*|\d+|{NOI}[a-zà-ỹ]+(?= [{H}])|đội(?= \()))*'   # chỉ trong một dòng; nhận cả "Dầu khí Việt Nam", "Viễn thông Quân đội"
RE_XA = re.compile(rf'(?<!tấn )(?<!\w)((?:xã|phường|thị trấn|huyện|quận|thị xã) )([{H}][\wà-ỹ]*(?: (?:[{H}][\wà-ỹ]*|\d+))*)')
RE_CTY = re.compile(rf'(?<!\w)((?:Tổng công ty|Tập đoàn|Công ty) (?:(?:cổ phần|Cổ phần|CP|TNHH|trách nhiệm hữu hạn) )?(?:(?:MTV|một thành viên|đầu tư|Đầu tư|xây dựng|Xây dựng|và|thương mại|Thương mại) )*)({TEN})')
def che_them(t, u, n):
    uu = SN.chu(u); k = t.find('\n', t.find(', ngày ')); dau, t = t[:k], t[k:]
    for a, b in reversed(SN.bai_bao(uu, t)): t = t[:a] + '…' + t[b:]; n['che_ten_bai_bao'] += 1
    def f(loai):
        def g(m):
            if SN.chu(m.group(2)) in uu or re.match(r'(?:Bộ|Ủy ban|Kính|Căn|Điều|Sở|Cổ|cổ|TNHH|CP|Trách)(?!\w)', m.group(2)): return m.group(0)
            n['che_' + loai] += 1; return m.group(1) + '…'
        return g
    return dau + RE_CTY.sub(f('cong_ty'), RE_XA.sub(f('xa_huyen'), t))
def rang_them(u, t):
    x = SN.bai_bao(SN.chu(u), t); assert not x, ('còn tên bài báo ngoài đầu vào', [t[a:b] for a, b in x])
M.RA, M.CHE_THEM, M.RANG_THEM = 'm24', che_them, rang_them
if __name__ == '__main__': M.main()
