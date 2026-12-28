import json,random
U='/mnt/user-data/uploads/Documents/vbhc-ketqua/qd88/'
D={json.loads(l)['id']:json.loads(l) for l in open('/tmp/so_bo/k3c/ra/de.jsonl')}
A={json.loads(l)['id']:json.loads(l) for l in open(U+'B9_y.jsonl')}; B={json.loads(l)['id']:json.loads(l) for l in open(U+'v1.1_y.jsonl')}
print(len(A),len(B),[i for i in D if A.get(i,{}).get('tu_choi') or B.get(i,{}).get('tu_choi')])
for ng,hat in(('n1',2026122801),('n2',2026122802)):          # hai người: thứ tự bài và X/Y khác nhau
    rd=random.Random(hat); K={}; I=list(D); rd.shuffle(I); P=[I[k:k+10] for k in range(0,30,10)]
    for p,L in enumerate(P,1):
        with open(f'/tmp/so_bo/doc88/{ng}/phan{p}.txt','w') as f:
            for i in L:
                d=D[i]; x=[('B9',A[i]),('v1.1',B[i])]; rd.shuffle(x); K[i]=[x[0][0],x[1][0]]
                f.write(f"\n\n################ {i} · {d['loai']} · {d['co_quan']} · số {d['so_ky_hieu']} · ngày {d['ngay']}\nTRÍCH YẾU: {d['trich_yeu']}\nYÊU CẦU CỦA NGƯỜI SOẠN:\n{d['y_chi_dao']}\n")
                for n,(k,r) in zip('XY',x): f.write(f"\n===== BẢN {n} =====\n{r['moi'].strip()}\n")
    json.dump(K,open(f'/tmp/so_bo/doc88/khoa_{ng}.json','w'))
