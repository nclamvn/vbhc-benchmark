"""Thử răng bản sửa kiem_trung_thuc: (1) mọi tệp đầu ra đã công bố cho ra cùng kết quả trừ đúng dạng câu đã sửa; (2) cài trích yếu sai sau viện dẫn đúng vẫn bị bắt như cũ."""
import json, sys, glob, random, importlib.util, os
os.environ['VBHC_SOT_BAN']='v1.1'; sys.path.insert(0,'scripts')
def nap(p, ten):
    sp=importlib.util.spec_from_file_location(ten,p); m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
CU=nap(sys.argv[1] if len(sys.argv) > 1 else '/tmp/ktt_cu.py','ktt_cu')  # bản cũ: git show 8f48401:scripts/kiem_trung_thuc.py > /tmp/ktt_cu.py
MOI=nap('scripts/kiem_trung_thuc.py','ktt_moi'); I=CU.nap_chi_muc()
DA={}
for f in [x for x in ('m3/test_dap_an.jsonl','m9/dap_an_moi.jsonl') if os.path.exists(x)]:  # m9/dap_an_moi.jsonl không có trong kho công khai (QĐ-25)
    for l in open(f,encoding='utf-8'): r=json.loads(l); DA[r['id']]=r['dap_an']
khac=[]; n=0
for f in sorted(glob.glob('ket_qua/**/*.jsonl',recursive=True)):
    for l in open(f,encoding='utf-8'):
        try: r=json.loads(l)
        except: continue
        i=r.get('id',''); a=r.get('tra_loi')
        if not isinstance(a,str) or i not in DA or not i.startswith(('T1','M9M')): continue
        d=DA[i]; x=CU.kiem_trich_dan(a,I,d['ngay_ban_hanh'],d.get('so_ky_hieu_chuan') or ''); y=MOI.kiem_trich_dan(a,I,d['ngay_ban_hanh'],d.get('so_ky_hieu_chuan') or ''); n+=1
        if x!=y: khac.append((f,i,[(p,q) for p,q in zip(x,y) if p!=q]))
print('bài đã chấm lại:', n, '| bài đổi kết quả:', len(khac))
for z in khac: print('  ', z)
# cài lỗi: lấy viện dẫn quy phạm đúng có ngày, chèn "về <trích yếu của văn bản khác>" ngay sau ngày
R=random.Random(0); TY=[ds[0][1] for kh,ds in I.items() if ds and ds[0][1]]; bat_cu=bat_moi=cai=0
for i,d in DA.items():
    if not i.startswith('T1'): continue
    for kh in ['137/2024/NĐ-CP','100/2015/NĐ-CP','30/2020/NĐ-CP','168/2024/NĐ-CP','138/2024/NĐ-CP','45/2020/NĐ-CP']:
        if kh not in I: continue
        ng=I[kh][0][0]; y,m,dd=ng.split('-')
        sai=R.choice([t for t in TY if len(t.split())>8])
        for duoi in ('', ' và các văn bản pháp luật có liên quan'):
            bai=f'Căn cứ Nghị định số {kh} ngày {int(dd)} tháng {int(m)} năm {y} của Chính phủ về {sai}{duoi};\n'
            cai+=1; bat_cu+=any(q=='sai_noi_dung' for _,q in CU.kiem_trich_dan(bai,I,'2026-12-01','')); bat_moi+=any(q=='sai_noi_dung' for _,q in MOI.kiem_trich_dan(bai,I,'2026-12-01',''))
    break
print(f'cài trích yếu sai: {cai} lần; bản cũ bắt {bat_cu}, bản sửa bắt {bat_moi}')
# đối chứng âm: trích yếu đúng + đuôi "và các văn bản..." → bản sửa không được báo sai
ok_cu=ok_moi=0; m_=0
for kh in ['137/2024/NĐ-CP','30/2020/NĐ-CP','168/2024/NĐ-CP','45/2020/NĐ-CP','100/2015/NĐ-CP']:
    if kh not in I: continue
    ng,ty=I[kh][0]; y,m,dd=ng.split('-')
    for bai in (f'Căn cứ Nghị định số {kh} ngày {int(dd)} tháng {int(m)} năm {y} của Chính phủ {ty.lower()};\n', f'Nghị định số {kh} ngày {int(dd)} tháng {int(m)} năm {y} của Chính phủ và các văn bản pháp luật có liên quan;\n'):
        m_+=1; ok_cu+=all(q!='sai_noi_dung' for _,q in CU.kiem_trich_dan(bai,I,'2026-12-01','')); ok_moi+=all(q!='sai_noi_dung' for _,q in MOI.kiem_trich_dan(bai,I,'2026-12-01',''))
print(f'viện dẫn đúng: {m_} câu; bản cũ không báo nhầm {ok_cu}, bản sửa không báo nhầm {ok_moi}')
