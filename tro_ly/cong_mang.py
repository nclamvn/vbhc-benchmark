"""Cổng ra mạng. Mô hình không tự ra mạng: nó chỉ được ĐỀ NGHỊ vài từ khóa, cán bộ xem và bấm gửi, cổng kiểm rồi mới cho đi.
Mọi kết nối khác từ tiến trình này bị chặn ở mức socket. Cổng hiện CHƯA nối công cụ tìm nào (TIM = None)."""
import json, os, re, socket, threading, time
MAY_NHA = ('127.0.0.1', '::1', 'localhost'); NOI_DUOC_RA = set(); BI_CHAN = []; _trong_cong = threading.local(); _goc = socket.socket.connect
TIM = None   # hàm tim(tu_khoa) → [{'ten', 'dia_chi', 'tom_tat', 'lay_luc'}]; chỉ gắn khi cơ quan duyệt nguồn


def _chan(self, addr, *a, **k):
    if isinstance(addr, tuple) and addr[0] not in MAY_NHA and not (getattr(_trong_cong, 'mo', False) and addr[0] in NOI_DUOC_RA):
        BI_CHAN.append(addr[0]); raise OSError(f'Trợ lý chặn kết nối ra ngoài: {addr[0]}')
    return _goc(self, addr, *a, **k)
def bat_chan(): socket.socket.connect = _chan


HO = 'Nguyễn|Trần|Lê|Phạm|Huỳnh|Hoàng|Phan|Vũ|Võ|Đặng|Bùi|Đỗ|Hồ|Ngô|Dương|Lý|Đinh|Đoàn|Trịnh|Mai|Cao|Lương|Tạ|Hà|Chu|Châu|Tô|Lưu|Quách|Thái'
DIA_DANH = re.compile(r'Hoàng Sa|Hoàng Mai|Hoàng Hà|Hoàng Thành|Hồ Chí Minh|Hồ Gươm|Hồ Tây|Hồ Tràm|Hà Nội|Hà Nam|Hà Tĩnh|Hà Giang|Hà Đông|Hà Tiên|Cao Bằng|Cao Lãnh|Châu Đốc|Châu Âu|Châu Á|Thái Nguyên|Thái Bình|Thái Lan|Lý Sơn|Mai Châu|Vũ Trụ|Dương Đông')


def kiem_tu_khoa(tu, van_ban_trong_viec=''):
    """Trả danh sách lý do không cho gửi. Rỗng là gửi được."""
    t = re.sub(r'\s+', ' ', tu or '').strip(); ly = []
    if not t: return ['Chưa có từ khóa.']
    if len(t) > 90 or len(t.split()) > 14: ly.append('Dài quá. Chỉ gửi vài từ khóa, không gửi cả câu hay đoạn văn bản.')
    if re.search(r'\d+\s*/\s*(?:\d{4}\s*/\s*)?[A-ZĐ]{2,}', t): ly.append('Có số, ký hiệu văn bản.')
    if re.search(r'(?:\d[\s.-]?){9,}', t): ly.append('Có dãy số dài, có thể là số điện thoại hoặc giấy tờ.')
    if re.search(r'\S+@\S+', t): ly.append('Có địa chỉ thư điện tử.')
    if re.search(r'\b(?:tuyệt mật|tối mật|tài liệu mật|văn bản mật|bí mật nhà nước)\b', t, re.I): ly.append('Có chữ chỉ tài liệu mật.')
    m = re.search(rf'\b(?:{HO})(?:\s+[A-ZÀ-ỸĐ][a-zà-ỹđ]*){{1,3}}', DIA_DANH.sub(' ', t))
    if m: ly.append(f'Có vẻ là tên người: {m[0]}.')
    w, v = re.findall(r'\w+', t.lower()), ' ' + ' '.join(re.findall(r'\w+', (van_ban_trong_viec or '').lower())) + ' '
    if len(w) >= 6 and any(' ' + ' '.join(w[i:i + 6]) + ' ' in v for i in range(len(w) - 5)): ly.append('Trùng nguyên văn một đoạn trong tài liệu đang mở.')
    return ly


def gui(tu, so_nhat_ky=None):
    """Chỉ gọi sau khi cán bộ bấm gửi và kiem_tu_khoa trả rỗng. Ghi lại đúng những chữ đã ra ngoài."""
    if kiem_tu_khoa(tu): raise ValueError('Từ khóa chưa qua kiểm.')
    if TIM is None: return {'da_gui': False, 'loi': 'Cổng mạng chưa nối công cụ tìm nào, nên chưa có gì được gửi đi.'}
    _trong_cong.mo = True
    try: kq = TIM(tu)
    finally: _trong_cong.mo = False
    if so_nhat_ky:
        with open(so_nhat_ky, 'a', encoding='utf-8') as f: f.write(json.dumps({'luc': time.strftime('%F %T'), 'tu_khoa': tu, 'so_ket_qua': len(kq)}, ensure_ascii=False) + '\n')
    return {'da_gui': True, 'ket_qua': kq}
