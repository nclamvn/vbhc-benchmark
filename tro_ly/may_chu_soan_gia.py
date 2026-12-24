"""Đường soạn thảo ở chế độ thử: phát lại đầu ra thật đã chạy trên Mac (xem MayGia trong ban_soan_thao/may_chu.py)."""
import importlib.util, os, socket
_goc = socket.socket.connect; _s = importlib.util.spec_from_file_location('vbhc_ban_soan_thao', os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'ban_soan_thao', 'may_chu.py'))
_m = importlib.util.module_from_spec(_s); _s.loader.exec_module(_m); socket.socket.connect = _goc   # giữ bộ chặn mạng của trợ lý
MayGia = _m.MayGia
