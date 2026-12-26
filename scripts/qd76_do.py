"""QĐ-76 · Đo luật cứng để trống (tro_ly/de_trong.py) trên các bài đã sinh. Bộ bắt trước và sau là một nên số "sau" thấp là đương nhiên; điều cần xem là CÁI GIÁ:
số chỗ trống tăng bao nhiêu, thể thức có giảm không, có xoá nhầm dữ kiện được giao không, và còn sót gì.
  python3 scripts/qd76_do.py <nhãn> <m3> <m12> [de_y]     → ket_qua/qd76/<nhãn>.json và bài đã xử lý ở ket_qua/qd76/tam/ (không đưa lên kho mã)"""
import collections, json, os, re, subprocess, sys
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(G); sys.path[:0] = ['scripts', 'ban_soan_thao', 'tro_ly']
os.environ.setdefault('VBHC_SOT_BAN', 'v1.1'); os.environ.setdefault('VBHC_TRA_CUU', 'm11')
import de_trong as DT, do_qd62 as Q
def cho(t): return len(re.findall(r'ngày\s+…\s+tháng\s+…\s+năm\s+…|…(?:\s*/\s*…)*|\[Họ và tên\]', t[t.find(', ngày '):]))
def dia(t, u):   # tên cơ quan địa phương không có trong phần được giao (không tính danh sách 34 tỉnh phần mềm chèn, chỗ bộ kiểm cũ bỏ lọt)
    th = t[len((DT.loi.tach_phan_dau(t) or {}).get('dau_tho', '')):]; return any(DT.DIA.search(DT.gon(x)) for x in DT.loi.don_vi_tu_them(th, DT.gon(DT.duoc_giao(u))))
nhan, *F = sys.argv[1:]; os.makedirs('ket_qua/qd76/tam', exist_ok=True); DE = {}
for f in ('m3/test_de.jsonl', 'm12/de.jsonl'):
    for r in map(json.loads, open(f, encoding='utf-8')):
        if r.get('nhiem_vu', 'T1') == 'T1': DE[r['id']] = Q.de_that(r['de'])
DE |= {r['id']: r['de'] for r in map(json.loads, open('m21/de_y.jsonl', encoding='utf-8'))}
ra = []; loai = collections.Counter(); bai = collections.Counter(); n = c0 = c1 = 0; ds = []
for f in F:
    o = f'ket_qua/qd76/tam/{os.path.basename(f)}'; ra.append(o)
    with open(o, 'w', encoding='utf-8') as g:
        for r in map(json.loads, open(f, encoding='utf-8')):
            if r['id'] in DE:
                u = DE[r['id']]; m = re.search(r'Ngày ban hành:\s*ngày\s+(\d+)\s+tháng\s+(\d+)\s+năm\s+(\d+)', u); t, bo = DT.de_trong(r['tra_loi'], u, f'{m[3]}-{int(m[2]):02d}-{int(m[1]):02d}' if m else '')
                n += 1; c0 += cho(r['tra_loi']); c1 += cho(t); loai.update(b['loai'] for b in bo); bai['co_bo'] += bool(bo); y = r['id'].startswith('Y-'); bai['dia_truoc'] += not y and dia(r['tra_loi'], u); bai['dia_sau'] += not y and dia(t, u); ds += [(r['id'], b['loai'], b['da_bo']) for b in bo]; r['tra_loi'] = t
            g.write(json.dumps(r, ensure_ascii=False) + '\n')
kq = {'nhan': nhan, 'so_bai': n, 'bai_co_cho_bi_bo': bai['co_bo'], 'cho_bi_bo': dict(loai), 'bai_co_dia_phuong_khong_duoc_giao_tren_194': {'truoc': bai['dia_truoc'], 'sau': bai['dia_sau']}, 'cho_trong_moi_bai': {'truoc': round(c0 / n, 1), 'sau': round(c1 / n, 1)}}
for x in ('qd72_do', 'so_ngoai_de'): subprocess.run([sys.executable, f'scripts/{x}.py', 'do', nhan + '_dt', *ra], check=True, stdout=subprocess.DEVNULL)
kq['sau'] = json.load(open(f'ket_qua/qd72/do_{nhan}_dt.json')); kq['truoc'] = json.load(open(f'ket_qua/qd72/do_{nhan}.json')); kq['so_ngoai_de'] = {k: json.load(open(f'ket_qua/qd74/so_{nhan}{h}.json')) for k, h in (('truoc', ''), ('sau', '_dt'))}
json.dump(kq, open(f'ket_qua/qd76/{nhan}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1); json.dump(ds, open(f'ket_qua/qd76/tam/bo_{nhan}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print(json.dumps({k: v for k, v in kq.items() if k not in ('truoc', 'sau', 'so_ngoai_de')}, ensure_ascii=False))
for h in ('truoc', 'sau'): print(h, {k: v for k, v in kq[h].items() if k != 'nhan'}, '| số ngoài đề', [kq['so_ngoai_de'][h][k]['bai_co_so_ngoai_de'] for k in ('chi_trich_yeu', 'co_y') if k in kq['so_ngoai_de'][h]], '| bài báo', kq['so_ngoai_de'][h]['chi_trich_yeu']['bai_co_ten_bai_bao_bia'])
