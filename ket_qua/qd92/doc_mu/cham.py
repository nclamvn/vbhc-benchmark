import json,collections
Q={}
for n in (1,2):
    K=json.load(open(f'ket_qua/qd92/doc_mu/khoa{n}.json')); R=[json.loads(l) for l in open(f'ket_qua/qd92/doc_mu/nguoi{n}.jsonl') if l.strip()]
    c=collections.Counter(); nang=collections.Counter(); so=collections.Counter(); dan=collections.defaultdict(set); vt=collections.defaultdict(set); han=[]
    for r in R:
        m=dict(zip('XY',K[r['id']])); h=r['hon']; c[m[h] if h in m else 'ngang']+=1; Q[(n,r['id'])]=m[h] if h in m else 'ngang'
        for x in 'XY':
            L=r['loi_nang_'+x]; nang[m[x]]+=bool(L); so[m[x]]+=len(L)
        for f,s in(('lot_dan',dan),('viet_tat',vt)):
            for z in r.get(f) or []: s[m[z.strip()[0]]].add(r['id'][-4:]) if z.strip()[0] in m else None
        for z in r.get('han_sai_cho') or []: han.append((r['id'],m.get(z.strip()[0]),z))
    print('NGƯỜI',n,len(R),dict(c),'| bài có lỗi nặng',dict(nang),'| tổng lỗi nặng',dict(so)); print('  lọt dặn',{k:(len(v),sorted(v)) for k,v in dan.items()}); print('  viết tắt',{k:(len(v),sorted(v)) for k,v in vt.items()})
    for h in han: print('  HẠN SAI CHỖ',h)
print('trùng nhau',sum(Q[(1,i)]==Q[(2,i)] for i in {k[1] for k in Q}))
