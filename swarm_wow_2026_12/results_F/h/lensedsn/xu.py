import requests,pandas as pd,io,sys,time
from concurrent.futures import ThreadPoolExecutor
from astropy.table import Table
a=pd.read_csv('lenses.csv',low_memory=False);N=800
def q(arg):
    sh,k=arg;b=a.iloc[k:k+N]
    t=Table({'lid':b.index.values.astype(int),'ra':b.ra.values,'dec':b.dec.values+sh});f=io.BytesIO();t.write(f,format='votable')
    Q="select l.lid,o.oid,o.sid,o.meanra,o.meandec,o.firstmjd,o.lastmjd,o.deltamjd,o.n_det from alerce_tap.object o join TAP_UPLOAD.l as l on 1=CONTAINS(POINT('ICRS',o.meanra,o.meandec),CIRCLE('ICRS',l.ra,l.dec,0.0013889))"
    e=''
    for _ in range(3):
        try:
            r=requests.post('https://tap.alerce.online/tap/sync',data=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=Q,UPLOAD='l,param:t',MAXREC='100000'),files={'t':f.getvalue()},timeout=110)
            if r.ok and r.text.startswith('lid'): return pd.read_csv(io.StringIO(r.text))
            e=r.text[:200]
        except Exception as x: e=str(x)[:100]
        time.sleep(2)
    print('FAIL',arg,e,flush=True)
t0=time.time()
for sh,fn in [(0,'xm_real.csv'),(1/60,'xm_null.csv')]:
    out=[]
    with ThreadPoolExecutor(3) as p:
        for n,x in enumerate(p.map(q,[(sh,k) for k in range(0,len(a),N)])):
            if x is not None: out.append(x)
            if n%5==0: print(fn,n,sum(map(len,out)),round(time.time()-t0),flush=True)
    o=pd.concat(out);o.to_csv(fn,index=False);print('done',fn,len(o),flush=True)
