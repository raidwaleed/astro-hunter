import requests,pandas as pd,io,time
from concurrent.futures import ThreadPoolExecutor
def g(m):
    q=f"select oid,meanra as ra,meandec as dec,ndet,firstmjd,deltajd,g_r_max from ztf.object where firstmjd between {m} and {m+100} and deltajd between 15 and 130 and ndet between 14 and 120 and meandec>-12"
    try:
        r=requests.post('https://tap.alerce.online/tap/sync',data=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=q,MAXREC='100000'),timeout=70)
        if r.text.startswith('oid'):return pd.read_csv(io.StringIO(r.text))
        print(m,r.text[:150],flush=True)
    except Exception as e:print('FAIL',m,str(e)[:60],flush=True)
t=time.time();R=[]
with ThreadPoolExecutor(3) as p:
    for x in p.map(g,range(58200,61400,100)):
        if x is not None:R.append(x);print(len(x),round(time.time()-t),flush=True);pd.concat(R).to_csv('obj_snap.csv',index=False)
