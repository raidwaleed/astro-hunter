import requests,json,pandas as pd,time
from concurrent.futures import ThreadPoolExecutor
have=set(pd.read_csv('idx.csv').tic);done=set(pd.read_csv('pool.csv').tic)
def q(a):
    lo,hi,t0,t1=a
    rq={"service":"Mast.Catalogs.Filtered.Tic","format":"json","params":{"columns":"ID,ra,dec,Tmag,Teff,rad,plx,objType","filters":[{"paramName":"Tmag","values":[{"min":lo,"max":hi}]},{"paramName":"Teff","values":[{"min":t0,"max":t1}]}]},"pagesize":60000,"page":1}
    for k in range(3):
        try:
            r=requests.post("https://mast.stsci.edu/api/v0/invoke",data={"request":json.dumps(rq)},timeout=100).json();return a,r.get('data',[]),r.get('status')
        except Exception as e: x=repr(e)[:100];time.sleep(3)
    return a,[],x
J=[(a,b,t,u) for a,b in ((0,7),(7,8),(8,8.7),(8.7,9.2),(9.2,9.6),(9.6,10)) for t,u in ((6600,7500),(7500,10500))]
R=[]
with ThreadPoolExecutor(3) as p:
    for a,d,s in p.map(q,J): print(a,len(d),s,flush=True);R+=d
t=pd.DataFrame(R).drop_duplicates('ID');t['tic']=t.ID.astype(int);t=t[t.tic.isin(have)&~t.tic.isin(done)]
t.to_csv('hot.csv',index=False);print(len(t))
