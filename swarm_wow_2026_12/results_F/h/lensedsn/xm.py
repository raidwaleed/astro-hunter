import requests,pandas as pd,io,sys,time
from concurrent.futures import ThreadPoolExecutor
a=pd.read_csv('lenses.csv');sh=float(sys.argv[1]);R=5/3600.;N=60
def q(k):
    b=a.iloc[k:k+N]
    w=' or '.join(f"1=CONTAINS(POINT('ICRS',meanra,meandec),CIRCLE('ICRS',{r:.6f},{d+sh:.6f},{R:.7f}))" for r,d in zip(b.ra,b.dec))
    for t in range(4):
        try:
            r=requests.post('https://tap.alerce.online/tap/sync',data=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY="select oid,sid,meanra,meandec,firstmjd,lastmjd,deltamjd,n_det from alerce_tap.object where "+w),timeout=100)
            if r.ok and r.text.startswith('oid'): return pd.read_csv(io.StringIO(r.text))
        except Exception as e: pass
        time.sleep(3)
    print('FAIL',k,flush=True)
out=[];t0=time.time()
with ThreadPoolExecutor(3) as p:
    for n,x in enumerate(p.map(q,range(0,len(a),N))):
        if x is not None: out.append(x)
        if n%50==0: print(n,sum(map(len,out)),round(time.time()-t0),flush=True)
o=pd.concat(out).drop_duplicates('oid');o.to_csv(sys.argv[2],index=False);print('done',len(o))
