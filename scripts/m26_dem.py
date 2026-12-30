"""QĐ-107 · Việc cả đêm trên máy Mac, một lần gọi làm hết, bị ngắt thì gọi lại sẽ làm tiếp chỗ dở:
  1 viết ngược 60 đề kiểm → 2 30B gốc đọc đề kiểm → 3 viết nốt bài học (tới số đề đã định hoặc hết giờ dành cho việc viết) → 4 ghép, kiểm máy → 5 huấn luyện B11 → 6 B11 đọc đề kiểm → 7 chấm.
  python3 scripts/m26_dem.py <cấu hình json>
Dữ liệu không qua được phép kiểm ở bước 4 thì dừng, không huấn luyện. Mọi tệp để ở ~/Documents/vbhc-ketqua/m26_30b."""
import hashlib, json, os, subprocess, sys, time
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(G); sys.path[:0] = [os.path.join(G, x) for x in ('scripts', 'tro_ly', 'ban_soan_thao')]; R = os.path.expanduser('~/Documents/vbhc-ketqua'); K = os.environ.get('M26_K') or f'{R}/m26_30b'; Q30 = f'{R}/m23_30b/nen'; PY = sys.executable
sha = lambda f: hashlib.sha256(open(f, 'rb').read()).hexdigest()


def noi(*x): print(time.strftime('%T'), *x, flush=True)


def dung(x): noi('=== ĐÊM DỪNG:', x, '| không mất gì, dán lại lệnh để làm tiếp hoặc báo Claude'); sys.exit(1)


def lam(ten, lenh, **moi):
    noi('---', ten); r = subprocess.run(lenh, env={**os.environ, **moi}, stdin=subprocess.DEVNULL).returncode; time.sleep(5 if 'M26_K' not in os.environ else 0)
    if r: dung(f'{ten}, mã {r}')


def nguon(c):
    f = os.path.expanduser(c['de'])
    if sha(f) != c['sha']: dung('tệp nguồn khác bản đã khóa mã: ' + f)
    return f


def dong(f): return [l for l in open(f, encoding='utf-8') if l.endswith('\n') and l.strip().endswith('}')] if os.path.exists(f) else []


def ghep(de, tho, ten):
    """→ số đề dùng được; dừng nếu không qua phép kiểm của mốc (a), (b)."""
    import m26_kiem
    lam('ghép ' + ten, [PY, 'scripts/m26_ghep.py', de, tho, f'{K}/{ten}_de.jsonl', f'{K}/{ten}_cau.jsonl']); n, m = len(dong(f'{K}/{ten}_de.jsonl')), len(dong(tho)); d = m26_kiem.main(f'{K}/{ten}_de.jsonl')
    if n < .8 * m: dung(f'{ten}: chỉ ghép được {n}/{m} đề')
    if d['nội dung có'] < .95 * d['nội dung'] or d['lời dặn lọt'] + d['mẩu lẫn lọt phần dặn'] > .005 * (d['lời dặn'] + d['mẩu lẫn']): dung(f'{ten}: không qua phép kiểm nội dung')
    return n


def main(f):
    c = json.load(open(f, encoding='utf-8'))['soan']['chay']; k = c['kiem']; os.makedirs(K, exist_ok=True); t0 = time.time(); noi('=== ĐÊM bắt đầu', time.strftime('%F')); doc = lambda ra, *x: [PY, 'scripts/qd94_doc.py', '--de', f'{K}/kiem_de.jsonl', '--model', Q30, '--cach', 'nhan', '--ra', ra, *x]; dk = nguon(k); n_k = len(dong(dk))
    if len(dong(f'{K}/kiem_tho.jsonl')) < n_k: lam('1. viết ngược đề kiểm', [PY, 'scripts/m26_viet.py', dk, Q30, f'{K}/kiem_tho.jsonl', k['hat']])
    if not os.path.exists(f'{K}/kiem_xong'): ghep(dk, f'{K}/kiem_tho.jsonl', 'kiem'); open(f'{K}/kiem_xong', 'w').write(sha(f'{K}/kiem_de.jsonl'))
    if sha(f'{K}/kiem_de.jsonl') != open(f'{K}/kiem_xong').read(): dung('đề kiểm đã bị đổi')
    n = len(dong(f'{K}/kiem_de.jsonl'))
    if len(dong(f'{K}/kiem_doc_30b.jsonl')) < n: lam('2. 30B gốc đọc đề kiểm', doc(f'{K}/kiem_doc_30b.jsonl'))
    if not os.path.exists(f'{K}/cau_xong'):                                            # bài học chốt một lần, chạy lại không đổi nữa
        du, cu = nguon(c), [os.path.expanduser(x) for x in c['bo'].split(',')]; lam('3. viết nốt bài học', [PY, 'scripts/m26_viet.py', du, Q30, f'{K}/du_tho.jsonl', c['hat'], ','.join(cu), str(c['toi_da']), str(t0 + 3600 * c['gio_viet'])]); da, L = set(), []
        for l in [x for g in (*cu, f'{K}/du_tho.jsonl') for x in dong(g)]:
            i = json.loads(l)['id']
            if i not in da: da.add(i); L.append(l)
        open(f'{K}/du_gop.jsonl', 'w', encoding='utf-8').write(''.join(L)); t3 = nguon(c['lan3']); g3 = os.path.expanduser(c['lan3']['tho']); tong = ghep(du, f'{K}/du_gop.jsonl', 'du') + ghep(t3, g3, 'lan3')
        if tong < c['it_nhat']: dung(f'mới có {tong} đề, chưa đủ {c["it_nhat"]} để huấn luyện')
        open(f'{K}/cau.jsonl', 'w', encoding='utf-8').write(''.join(dong(f'{K}/lan3_cau.jsonl') + dong(f'{K}/du_cau.jsonl'))); lam('4. dựng bài học', [PY, 'scripts/m26_du_lieu.py', f'{K}/cau.jsonl']); json.dump({'de': tong, 'cau': sha(f'{K}/cau.jsonl'), 'hoc': sha('m26/train.jsonl')[:16]}, open(f'{K}/cau_xong', 'w'))
    x = json.load(open(f'{K}/cau_xong')); noi('bài học:', x)
    if not os.path.exists(f'{K}/tot_nhat/adapters.safetensors') or not os.path.exists(f'{K}/tot_nhat.loss'): lam('5. huấn luyện B11', ['bash', 'scripts/chay_30b_b11_mac.sh'], CAU=f'{K}/cau.jsonl', CAU_SHA=x['cau'], HOC_SHA=x['hoc'], KQ=K)
    if len(dong(f'{K}/kiem_doc_b11.jsonl')) < n: lam('6. B11 đọc đề kiểm', doc(f'{K}/kiem_doc_b11.jsonl', '--adapter', f'{K}/tot_nhat'))
    import m26_cham
    for t in ('30b', 'b11'): noi('7. chấm', t); m26_cham.main(f'{K}/kiem_de.jsonl', f'{K}/kiem_doc_{t}.jsonl', '0', f'{K}/cham_{t}.json')
    noi('=== ĐÊM XONG', time.strftime('%F'))


if __name__ == '__main__': main(sys.argv[1])
