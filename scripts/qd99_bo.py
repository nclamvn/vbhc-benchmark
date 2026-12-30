"""QĐ-99 · Chỉ đường tới bộ đề nằm ngoài kho (đề chưa ai đọc thì không đưa lên kho công khai trước khi đo).
Thư mục bộ đề có tệp thay_de.json thì đọc theo tệp ấy:
  {"doc": {"de": "~/…/de.jsonl", "sha": "…", "cach": "nhan"}, "soan": {"de": "…", "sha": "…", "ban_hai": {"model": "…", "adapter": "…"}}}
Sai mã SHA-256 thì dừng: không đo nhầm bộ."""
import hashlib, json, os


def _doc(de, viec):
    f = os.path.join(os.path.dirname(os.path.abspath(de)), 'thay_de.json'); return json.load(open(f, encoding='utf-8')).get(viec) if os.path.exists(f) else None


def _dung(t, de):
    if not t or not t.get('de'): return de
    f = os.path.abspath(os.path.expanduser(t['de'])); ma = hashlib.sha256(open(f, 'rb').read()).hexdigest()
    if ma != t['sha']: raise SystemExit(f'bộ đề khác bản đã khóa mã: {ma[:12]} thay vì {t["sha"][:12]}')
    print('bộ đề:', os.path.basename(f), ma[:12], flush=True); return f


def doc(de, cach): t = _doc(de, 'doc'); return _dung(t, de), (t or {}).get('cach') or cach


def soan(de, ra):
    """→ (lệnh cho lượt thứ hai hoặc None, tệp đề, cấu hình lượt này). Tệp thay_de có "ban_dau": lượt đầu dùng mô hình ghi ở đó thay cho mô hình trong lệnh.
    "bam": true/false bật tắt cách viết lại của QĐ-100, để so hai cách trên cùng một mô hình."""
    t = _doc(de, 'soan') or {}
    if t.get('chay'): import sys; sys.stdout.flush(); os.execv(sys.executable, [sys.executable, 'scripts/qd105_chay.py', t['chay']['viec'], ra[:-6], os.path.join(os.path.dirname(os.path.abspath(de)), 'thay_de.json')])      # QĐ-105: một việc gồm nhiều lượt
    if os.environ.get('QD99_BAN_HAI'): return None, de, t.get('ban_hai') or json.loads(os.environ['QD99_BAN_HAI'])
    de = _dung(t, de); h = t.get('ban_hai')
    if not h: return None, de, t.get('ban_dau') or {}
    if h.get('hoi_chung'): return ['scripts/hoi_chung.py', 'sinh', '--model', h['hoi_chung'], '--ra', ra[:-6] + '_hoi_chung.jsonl'], de, t.get('ban_dau') or {}      # lượt sau: 75 câu hỏi chung bằng mô hình gốc
    os.environ['QD99_BAN_HAI'] = json.dumps(h); return ['scripts/qd81_do.py', 'y', '--de', de, '--model', h['model'], '--adapter', os.path.expanduser(h['adapter']), '--ra', ra[:-6] + '_ban_hai.jsonl', '--doc', '0'], de, t.get('ban_dau') or {}
