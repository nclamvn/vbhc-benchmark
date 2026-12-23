"""Tải một mô hình Hugging Face vào thư mục thường và kiểm SHA-256 từng tệp trọng số.
  python3 scripts/tai_mo_hinh.py <repo> <thư mục đích> [thư mục đệm cũ để tận dụng]
Lý do (23/12/2026): huggingface_hub 2.4.0 + hf_xet 1.8.0 báo tải xong khi một mảnh còn 0 byte, hai mảnh kia kẹt ở *.incomplete.
Vì vậy tắt Xet, không dùng bộ đệm chung, và chỉ trả mã 0 khi mọi tệp đúng kích thước và mã băm."""
import glob, hashlib, os, sys
os.environ['HF_HUB_DISABLE_XET'] = '1'; os.environ['HF_HUB_DISABLE_SHARED_BLOBS'] = '1'
from huggingface_hub import HfApi, hf_hub_download

def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        while b := f.read(1 << 24): h.update(b)
    return h.hexdigest()

repo, dich = sys.argv[1:3]; dem = sys.argv[3] if len(sys.argv) > 3 else None
os.makedirs(dich, exist_ok=True)
tt = HfApi().model_info(repo, files_metadata=True)
loi = []
for s in tt.siblings:
    ten, lfs, p = s.rfilename, s.lfs, os.path.join(dich, s.rfilename)
    if ten.endswith('.md') or ten == '.gitattributes': continue
    dau = p + '.sha256'
    def dung():
        if not os.path.isfile(p) or os.path.getsize(p) != s.size: return False
        if not lfs: return True
        if os.path.isfile(dau) and open(dau).read() == f'{lfs.sha256} {os.path.getmtime(p)}': return True
        if sha(p) != lfs.sha256: return False
        open(dau, 'w').write(f'{lfs.sha256} {os.path.getmtime(p)}'); return True
    if not dung() and lfs and dem:   # tận dụng tệp dở của lượt trước nếu nội dung đã đủ
        for c in glob.glob(os.path.join(dem, 'hub', 'models--' + repo.replace('/', '--'), 'blobs', lfs.sha256 + '.*.incomplete')):
            if os.path.getsize(c) == s.size and sha(c) == lfs.sha256:
                os.replace(c, p); print('  dùng lại', ten, flush=True); break
    for lan in range(3):
        if dung(): break
        print(f'  tải {ten} ({(s.size or 0)/1e9:.2f} GB), lần {lan+1}', flush=True)
        try: hf_hub_download(repo, ten, revision=tt.sha, local_dir=dich, force_download=lan > 0)
        except Exception as e: print('   ', type(e).__name__, str(e)[:200], flush=True)
    if not dung(): loi.append(ten)
print('LỖI, tệp chưa đúng: ' + ', '.join(loi) if loi else f'ĐỦ và đúng mã băm: {repo}', flush=True)
sys.exit(1 if loi else 0)
