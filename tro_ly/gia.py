"""Mô hình giả để thử giao diện và chạy phép kiểm ở máy không có MLX. KHÔNG phải mô hình: chỉ đọc lại vài kịch bản cố định."""
import json, re, time


class MoHinhGia:
    gia = True
    def __init__(self): self.dang_bat = None; self.goi = []
    def bat_bo_day(self, bat): self.dang_bat = bool(bat)
    def sinh(self, tin, bat, cong_cu=None, toi_da=0, nhiet_do=0.0, tien_do=None):
        self.bat_bo_day(bat); self.goi.append({'bat': bool(bat), 'cong_cu': [c['function']['name'] for c in cong_cu or []], 'tin': tin}); s = self._kich_ban(tin)
        for k in range(1, 7):
            time.sleep(0.05)
            if tien_do: tien_do(s[:len(s) * k // 6])
        return s
    def _kich_ban(self, tin):
        cuoi, u = tin[-1], next(m['content'] for m in reversed(tin) if m['role'] == 'user'); goi = lambda n, **a: '<tool_call>\n' + json.dumps({'name': n, 'arguments': a}, ensure_ascii=False) + '\n</tool_call>'
        if cuoi['role'] == 'tool':
            k = json.loads(cuoi['content'])
            if 'chia_nguyen' in k: return f"Mỗi tổ **{k['chia_nguyen']['thuong']} suất**, còn dư **{k['chia_nguyen']['du']} suất**.\n\nKiểm lại: 37 × 33 + 29 = 1.250."
            if 'ket_qua' in k and 'bieu_thuc' in k: return f"Kết quả là **{k['ket_qua']}**."
            if 'thu' in k: return f"Hôm nay là {k['thu']}, ngày {k['ngay']}."
            return 'Tôi không có tin mới về việc này. ' + k.get('loi', '')
        if re.search(r'1\.?250', u): return goi('tinh', bieu_thuc='1250 / 37')
        if 'vé tàu' in u.lower(): return goi('tim_mang', tu_khoa='vé tàu Hà Nội Vinh Tết 2027')
        if 'thứ mấy' in u: return goi('hom_nay')
        if 'Tư liệu tra cứu' in u and 'Hoàng Sa' in u:
            q = lambda t: re.search(t, u)[1]
            return ('Theo pháp luật Việt Nam, quần đảo Hoàng Sa và quần đảo Trường Sa thuộc chủ quyền của Việt Nam.\n\n**Căn cứ pháp luật**\n- Điều 1 Luật Biên giới quốc gia: “' + q(r'(Biên giới quốc gia của nước[^\n]+)')
                    + '”\n\n**Quản lý hành chính**\n- Khoản 92 Điều 1 Nghị quyết số 1659/NQ-UBTVQH15: “' + q(r'(Sắp xếp toàn bộ[^\n]*Hoàng Sa\.)') + '”\n\n**Thực tế cần biết**\n- Có nước khác cũng nêu yêu sách đối với khu vực này.')
        return 'Đây là chế độ thử giao diện, chưa có mô hình.'
