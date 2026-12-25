import sys,json,pandas as pd,os
os.environ['OMP_NUM_THREADS']='1'
from corefast import *
from concurrent.futures import ThreadPoolExecutor
pool,part,np_,nth,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
i=pd.read_csv('idx.csv');i=i[~i.file.str.contains('fast')];G=i.groupby('tic').file.apply(list)
p=pd.read_csv(pool).iloc[part::np_]
o=open(f'{out}_{part}.jsonl','a')
def job(r):
    fs=G.get(r.tic,[]);n=len(fs);fs=[fs[k] for k in sorted({n-1,n//2 if n>2 else 0})] if n else []
    d=dict(tic=int(r.tic),P0=float(r.P),nsec=n,res=[])
    for q in fs:
        if d['res'] and len(d['res'][0]['pk'])<2: break
        try:
            t,y,h=load(fetch(q));t,x,P=clean(t,y,r.P)
            pk,T,s=peaks(t,x,P);S,m,pv,pr=pval(pk,1/P,T)
            d['h']=h;d['res'].append(dict(file=q,P=P,T=T,rms=s,S=float(S),m=m,p=float(pv),pr=pr[:8],pk=[[round(float(u),5) for u in v] for v in pk],lc=float(np.std(y))))
        except Exception as e: d.setdefault('err',[]).append(repr(e)[:150])
    return d
with ThreadPoolExecutor(nth) as ex:
    for d in ex.map(job,p.itertuples()): o.write(json.dumps(d)+'\n');o.flush()
print('finished')
