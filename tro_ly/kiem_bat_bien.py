"""Dò máy tính thừa kế bằng vụ ngẫu nhiên: vài tính chất luật luôn đòi, cộng một bản tính thứ hai viết theo cách khác.
Không phải chứng minh: chỉ nói "không thấy ca vỡ trong N vụ đã thử". Chạy: python3 tro_ly/kiem_bat_bien.py [số vụ]"""
import collections, os, random, sys
from fractions import Fraction as F
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vu_viec as V, tu_van as T

def vu(R):
    ngay = lambda a, b: f'{R.randint(a, b)}-{R.randint(1, 12):02d}-{R.randint(1, 28):02d}'; N = []
    def P(t, **a): N.append({'ten': t, **a})
    P('An', sinh=ngay(1940, 1960), mat=ngay(2006, 2024), vo_chong='Bình'); P('Bình', sinh=ngay(1940, 1960), mat=ngay(2006, 2024) if R.random() < .6 else None, vo_chong='An')
    if R.random() < .35: P('Cha', mat=ngay(2006, 2024) if R.random() < .5 else None); N[0]['cha_me'] = ['Cha']
    con = []
    for i in range(R.randint(1, 4)):
        s = ngay(1975, 2015); m = ngay(2006, 2024) if R.random() < .3 else None; con.append(f'Con{i}'); P(f'Con{i}', sinh=s, mat=m if m and m > s else None, cha_me=['An', 'Bình'], mat_kha_nang_lao_dong=R.random() < .12)
        if R.random() < .4: [P(f'Chau{i}{j}', sinh=ngay(2000, 2015), cha_me=[f'Con{i}']) for j in range(R.randint(1, 2))]
    dc = []
    for d in N[:2]:
        if d['mat'] and R.random() < .55: h = R.sample(con + ['Ngoài'], R.randint(1, 2)); dc.append({'nguoi_lap': d['ten'], 'cho': {t: R.choice([.25, .5]) if len(h) > 1 else R.choice([.5, 1]) for t in h}})
    ban = [{'ben_ban': R.choice([['An'], ['An', 'Bình']]), 'ben_mua': 'Mua', 'so_luong': R.choice([50, 100, 250]), 'ngay': ngay(2006, 2023), 'gia': 100, 'da_tra': 90}] if R.random() < .4 else []
    return T.sua_du_kien({'ngay_hoi': '2026-12', 'tai_san': {'so_luong': 600, 'chu_so_huu': ['An', 'Bình']}, 'nguoi': N, 'di_chuc': dc, 'mua_ban': ban})

def ban_hai(sk, tru_ban):
    """Bản tính thứ hai, viết thẳng từ lời luật, không gọi hàm nào của vu_viec."""
    A = {p['ten']: p for p in sk['nguoi']}; giu = collections.defaultdict(F); song = lambda t, n: t not in A or not A[t].get('mat') or A[t]['mat'] > n
    for c in sk['tai_san']['chu_so_huu']: giu[c] += F(600, len(sk['tai_san']['chu_so_huu']))
    def chua_18(s, n): y, m, d = map(int, s.split('-')); return f'{y + 18:04d}-{m:02d}-{d:02d}' > n
    def suat(x, n):   # {người: phần của di sản theo pháp luật}
        nhom = [[t] for t in {A[x].get('vo_chong')} | set(A[x].get('cha_me') or []) if t in A and song(t, n)]
        for c in A:
            if x in (A[c].get('cha_me') or []) and int((A[c].get('sinh') or '0')[:4]) <= int(n[:4]) + 1: nhom.append([c] if song(c, n) else [g for g in A if c in (A[g].get('cha_me') or []) and song(g, n)])
        nhom = [g for g in nhom if g]; return {t: F(1, len(nhom) * len(g)) for g in nhom for t in g}, len(nhom), {g[0] for g in nhom if len(g) == 1}
    viec = [(p['mat'], 0, p['ten']) for p in sk['nguoi'] if p.get('mat')] + ([(b['ngay'], 1, b) for b in sk['mua_ban']] if tru_ban else [])
    for n, loai, x in sorted(viec, key=lambda v: v[:2]):
        if loai:
            ban = x['ben_ban'] if isinstance(x['ben_ban'], list) else [x['ben_ban']]; co = sum(giu[b] for b in ban); l = min(co, F(x['so_luong']))
            for b in ban: giu[b] -= l * giu[b] / co if co else 0
            giu[x['ben_mua']] += l; continue
        ds, giu[x] = giu[x], F(0)
        if not ds: continue
        luat, k, le = suat(x, n); d = [d for d in sk['di_chuc'] if d['nguoi_lap'] == x]
        if not luat: giu[f'di sản của {x} chưa xác định người hưởng'] += ds; continue
        w = {t: F(str(v)) for t, v in d[0]['cho'].items() if song(t, n)} if d else {}; du = 1 - sum(w.values()); nhan = {t: w.get(t, 0) + du * luat.get(t, 0) for t in {*w, *luat}}
        bv = [t for t in luat if t in le and (t == A[x].get('vo_chong') or t in (A[x].get('cha_me') or []) or x in (A[t].get('cha_me') or []) and (A[t].get('mat_kha_nang_lao_dong') or A[t].get('sinh') and chua_18(A[t]['sinh'], n)))] if w else []
        san = {t: F(2, 3 * k) for t in bv}; hut = sum(max(F(0), san[t] - nhan[t]) for t in bv); thua = {t: max(F(0), v - san.get(t, 0)) for t, v in nhan.items()}; tt = sum(thua.values())
        for t, v in nhan.items(): giu[t] += ds * (max(v, san.get(t, F(0))) - (hut * thua[t] / tt if tt else 0))
    return {t: v for t, v in giu.items() if v}

def do(so=20000, hat=20261227):
    R = random.Random(hat); vo = collections.defaultdict(list)
    for i in range(so):
        sk = vu(R); A = {p['ten']: p for p in sk['nguoi']}
        for cach in ('vo_hieu', 'tru_nguoi_ban') if sk['mua_ban'] else ('vo_hieu',):
            try: r = V.chia(sk, cach)
            except Exception as e: vo[f'chương trình dừng: {type(e).__name__}'].append((i, cach, sk)); continue
            ph = r['phan']
            if sum(ph.values()) != 600 or any(v < 0 for v in ph.values()): vo['tổng khác tài sản hoặc có phần âm'].append((i, cach, sk))
            if any(t in A and A[t].get('mat') for t in ph): vo['người đã chết vẫn giữ phần'].append((i, cach, sk))
            if ph != ban_hai(sk, cach == 'tru_nguoi_ban'): vo['hai bản tính ra khác nhau'].append((i, cach, sk))
    return vo
if __name__ == '__main__':
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 20000; vo = do(n); print(f'{n} vụ ngẫu nhiên;', {k: len({i for i, _, _ in v}) for k, v in vo.items()} or 'không thấy ca vỡ')
    for k, v in vo.items():
        i, c, sk = v[0]; print('---', k, i, c, {p['ten']: (p.get('sinh'), p.get('mat'), p.get('cha_me')) for p in sk['nguoi']}, sk['di_chuc'], [(b['ben_ban'], b['so_luong'], b['ngay']) for b in sk['mua_ban']])
        try: print({t: V.so(x) for t, x in V.chia(sk, c)['phan'].items()})
        except Exception as e: print(repr(e))
        print({t: V.so(x) for t, x in ban_hai(sk, c == 'tru_nguoi_ban').items()})
    sys.exit(1 if vo else 0)
