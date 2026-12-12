"""Chuẩn bị một lần, CÓ mạng: bảo đảm mô hình gốc nằm đủ trong máy rồi in ra đường dẫn thư mục trong máy.
Từ đó về sau ứng dụng nạp mô hình bằng đường dẫn này, không hỏi Hugging Face nữa (nạp bằng tên kho thì thư viện vẫn gọi mạng để đối chiếu).
Dùng: python3 ban_soan_thao/chuan_bi.py [tên kho]   → dòng cuối là đường dẫn"""
import os, sys
kho = sys.argv[1] if len(sys.argv) > 1 else 'mlx-community/Qwen3-8B-4bit'
try:
    from mlx_lm.utils import _download; p = str(_download(kho))        # đúng bộ tệp mlx_lm cần
except ImportError:
    from huggingface_hub import snapshot_download; p = snapshot_download(kho, allow_patterns=['*.json', 'model*.safetensors', '*.py', 'tokenizer.model', '*.tiktoken', '*.txt', '*.jsonl', '*.jinja'])
tep = sorted(os.listdir(p)); gb = sum(os.path.getsize(os.path.join(p, f)) for f in tep) / 1e9
print(f'mô hình gốc: {len(tep)} tệp, {gb:.2f} GB', file=sys.stderr)
if not any(f.endswith('.safetensors') for f in tep): sys.exit('LỖI: thư mục mô hình không có tệp trọng số')
print(p)
