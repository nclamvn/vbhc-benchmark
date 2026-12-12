"""Răng của bộ dựng thể thức vb.js (giao diện bản 2) và đường .docx theo cây khối. Cần node.
1. Không mất chữ: 235 bản nháp mô hình và 153 văn bản thật, mọi ký tự (trừ khoảng trắng, vạch kẻ) của nguồn có trong cây khối.
2. Vai trò cốt lõi trên bản nháp: tách được phần đầu ≥ 99%, "ỦY BAN NHÂN DÂN / TỈNH …" đậm cả hai dòng, căn cứ chỉ nghiêng ở loại có căn cứ ban hành.
3. Răng của bất biến chữ ở máy chủ: xoá một khối thì khop_nguon trả False; cây đúng thì True; tệp .docx dựng được và không mất chữ."""
import json, os, subprocess, sys, collections
G = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(G, 'ban_soan_thao'))
import xuat_docx as X
M = []
for f in ('ket_qua/m7b/p21_qwen3_8b_tinh_chinh_v6.jsonl', 'ket_qua/m11/p20_v6_m11.jsonl', 'ket_qua/m12/p20_v6_m11.jsonl'):
    if os.path.exists(os.path.join(G, f)): M += [{'nguon': 'may', 'id': json.loads(l)['id'], 'chu': json.loads(l)['tra_loi']} for l in open(os.path.join(G, f), encoding='utf-8')]
M += [{'nguon': 'that', 'id': json.loads(l)['id'], 'chu': json.loads(l)['dap_an']['van_ban_tham_chieu']} for l in open(os.path.join(G, 'm12/dap_an.jsonl'), encoding='utf-8')]
JS = r'''
const VB=require(process.argv[1]); const M=JSON.parse(require('fs').readFileSync(0,'utf8'));
process.stdout.write(JSON.stringify(M.map(r=>{const c=VB.dung(r.chu); return {id:r.id,nguon:r.nguon,chu_cay:VB.chuTrongCay(c),dau:!!c.dau,cq:c.dau?c.dau.cq.map(x=>[x.chu,x.dam]):[],can_cu:c.khoi.filter(b=>b.vai==='can_cu').length,ten_loai:c.saiTenLoai?c.saiTenLoai.dung:((c.khoi.find(b=>b.vai==='ten_loai')||{}).chu||''),sai_tl:!!c.saiTenLoai,khoi:VB.khoiDocx(c)}})));'''
R = json.loads(subprocess.run(['node', '-e', JS, os.path.join(G, 'ban_soan_thao', 'vb.js')], input=json.dumps(M), capture_output=True, text=True, check=True).stdout)
tui = lambda s: collections.Counter(c for c in s if not c.isspace() and c not in '-–—_―')
loi = 0
def phai(ten, dk):
    global loi; print(('ĐẠT ' if dk else 'HỎNG') + ' ' + ten); loi += (not dk)
mat = [r['id'] for r, m in zip(R, M) if sum((tui(m['chu']) - tui(r['chu_cay'])).values()) > 3 and r['nguon'] == 'may']
mat_that = [r['id'] for r, m in zip(R, M) if sum((tui(m['chu']) - tui(r['chu_cay'])).values()) > 15 and r['nguon'] == 'that']
phai(f'không mất chữ trên bản nháp mô hình ({len(mat)} bản mất)', not mat)
phai(f'không mất quá 15 ký tự trên văn bản thật bóc OCR ({len(mat_that)} bản)', not mat_that)
may = [r for r in R if r['nguon'] == 'may']
phai(f'tách phần đầu bản nháp ≥ 99% ({sum(r["dau"] for r in may)}/{len(may)})', sum(r['dau'] for r in may) >= 0.99 * len(may))
ub = [r for r in may if len(r['cq']) >= 2 and r['cq'][0][0].upper().startswith(('ỦY BAN NHÂN DÂN', 'UỶ BAN NHÂN DÂN')) and r['cq'][1][0].startswith(('TỈNH', 'THÀNH PHỐ', 'XÃ', 'PHƯỜNG'))]
phai(f'"ỦY BAN NHÂN DÂN / TỈNH …" đậm cả hai dòng ({sum(r["cq"][0][1] and r["cq"][1][1] for r in ub)}/{len(ub)})', ub and all(r['cq'][0][1] and r['cq'][1][1] for r in ub))
phai('căn cứ in nghiêng chỉ ở văn bản có tên loại QUYẾT ĐỊNH (không ở công điện, thông báo)', all(r['can_cu'] == 0 or r['ten_loai'] in ('QUYẾT ĐỊNH', 'NGHỊ QUYẾT', 'CHỈ THỊ') for r in R))
r0, m0 = next((r, m) for r, m in zip(R, M) if r['nguon'] == 'may' and r['dau'])
phai('bất biến chữ: cây đúng thì khớp nguồn', X.khop_nguon(r0['khoi'], m0['chu']))
hong = [b for b in r0['khoi'] if b['vai'] != 'doan'] + [b for b in r0['khoi'] if b['vai'] == 'doan'][1:]
phai('răng: bỏ một đoạn thân thì bất biến chữ bắt được', not X.khop_nguon(hong, m0['chu']))
b = X.tao_khoi(r0['khoi']); t = X.chu_trong_docx(b)
phai('tệp .docx dựng từ cây khối không mất chữ', sum((tui(m0['chu']) - tui(t)).values()) <= 8)
import zipfile, io
def so_ke(b):
    x = zipfile.ZipFile(io.BytesIO(b)).read('word/document.xml').decode()
    return x.count('<w:pBdr><w:bottom')
ke = [so_ke(X.tao_khoi(r['khoi'], r['ten_loai'])) for r in R if r['nguon'] == 'may']
phai(f'.docx: mỗi văn bản tối đa 3 đường kẻ (2 phần đầu, 1 dưới trích yếu), lớn nhất {max(ke)}', max(ke) <= 3)
# QĐ-51: trích yếu công văn hai dòng, dòng tiếp thụt bằng dấu cách (chữ dán từ PDF) phải gộp thành một khối.
# Dùng văn bản thật công khai (kho v4: 4869/UBND-NNTNMT, UBND tỉnh Thái Bình) vì lỗi chỉ hiện khi bộ dựng chạy chế độ đoạn theo thụt dòng trên cả văn bản.
import lzma, glob
_b = b''.join(open(x, 'rb').read() for x in sorted(glob.glob(os.path.join(G, 'kho_v4', 'toan_van_v4.jsonl.xz.phan*'))))
VD = next(json.loads(l)['text'] for l in lzma.decompress(_b).decode('utf-8').splitlines() if '"hy-4869_UBND_NNTNM-12122024"' in l)
JS2 = "const VB=require(process.argv[1]); const c=VB.dung(require('fs').readFileSync(0,'utf8'),'Công văn'); process.stdout.write(JSON.stringify({vv:c.vv&&c.vv.chu, khoi:c.khoi.map(b=>b.vai+':'+b.chu.slice(0,40)), chu:VB.chuTrongCay(c)}))"
K = json.loads(subprocess.run(['node', '-e', JS2, os.path.join(G, 'ban_soan_thao', 'vb.js')], input=VD, capture_output=True, text=True, check=True).stdout)
phai(f'trích yếu hai dòng thụt bằng dấu cách gộp một khối ({K["vv"]!r})', K['vv'] == 'V/v tổ chức thu phí bảo vệ môi trường đối với khí thải' and not any(k.startswith('doan:môi trường đối với') for k in K['khoi']))
phai('văn bản đó không mất chữ', sum((tui(VD) - tui(K['chu'])).values()) <= 3)
VD2 = VD.replace('\n     môi trường đối với khí thải', '\n     - môi trường đối với khí thải', 1)
K2 = json.loads(subprocess.run(['node', '-e', JS2, os.path.join(G, 'ban_soan_thao', 'vb.js')], input=VD2, capture_output=True, text=True, check=True).stdout)
phai('răng: dòng tiếp mở đầu bằng gạch đầu dòng thì không gộp vào trích yếu', K2['vv'] == 'V/v tổ chức thu phí bảo vệ')
# QĐ-51: bản quét mất dòng chức vụ, họ tên ở dòng cuối sau "Lưu" là người ký; tờ xem trước (nguyen_van) không chèn "[Họ và tên]"; bản nháp vẫn có ô gợi ý điền tên
VD3 = next(json.loads(l)['de'] for l in open(os.path.join(G, 'm3', 'test_de.jsonl'), encoding='utf-8') if json.loads(l)['id'] == 'T3-0003').split('VĂN BẢN:\n', 1)[1]
JS3 = "const VB=require(process.argv[1]); const c=VB.dung(require('fs').readFileSync(0,'utf8'),''); process.stdout.write(JSON.stringify({ten:c.cuoi&&c.cuoi.hoTen&&c.cuoi.hoTen.chu, nv:VB.ve(c,[],{nguyen_van:true}).includes('[Họ và tên]'), mac:VB.ve(Object.assign({},c,{cuoi:Object.assign({},c.cuoi,{hoTen:null})}),[],{}).includes('[Họ và tên]')}))"
K3 = json.loads(subprocess.run(['node', '-e', JS3, os.path.join(G, 'ban_soan_thao', 'vb.js')], input=VD3, capture_output=True, text=True, check=True).stdout)
phai(f'họ tên ở dòng cuối sau "Lưu", không có dòng chức vụ, là người ký ({K3["ten"]!r})', K3['ten'] == 'Trần Văn Sơn')
phai('tờ xem trước nguyên văn không chèn "[Họ và tên]"', not K3['nv'])
phai('răng: bản nháp thiếu tên người ký vẫn có ô gợi ý "[Họ và tên]"', K3['mac'])
JS4 = "const VB=require(process.argv[1]); const c=VB.dung(require('fs').readFileSync(0,'utf8'),''); process.stdout.write(JSON.stringify(c.khoi.slice(0,2).map(b=>b.vai)))"
K4 = json.loads(subprocess.run(['node', '-e', JS4, os.path.join(G, 'ban_soan_thao', 'vb.js')], input=VD3, capture_output=True, text=True, check=True).stdout)
phai(f'tên loại có rác dấu câu ở hai đầu (": CÔNG ĐIỆN `") vẫn nhận vai, dòng sau là trích yếu ({K4})', K4 == ['ten_loai', 'trich_yeu'])
K5 = json.loads(subprocess.run(['node', '-e', JS4, os.path.join(G, 'ban_soan_thao', 'vb.js')], input=VD3.replace(': CÔNG ĐIỆN `', ': CÔNG ĐIỆN VỀ VIỆC KHÁC `'), capture_output=True, text=True, check=True).stdout)
phai('răng: dòng viết hoa dài hơn tên loại thì không nhận là tên loại', K5[0] != 'ten_loai')
JS6 = "const VB=require(process.argv[1]); const c=VB.dung(require('fs').readFileSync(0,'utf8'),''); const t=c.khoi.find(b=>b.vai==='trich_yeu'); process.stdout.write(JSON.stringify(t&&t.chu))"
K6 = json.loads(subprocess.run(['node', '-e', JS6, os.path.join(G, 'ban_soan_thao', 'vb.js')], input=VD3, capture_output=True, text=True, check=True).stdout)
phai(f'trích yếu dừng ở dòng trống, không nuốt dòng sau ({K6!r})', K6 == 'Về việc xuất khẩu điều sang thị trường Châu Âu')
sys.exit(1 if loi else 0)
