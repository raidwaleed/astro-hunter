import re,json,requests,sys,time
import pandas as pd
from concurrent.futures import ThreadPoolExecutor
S=range(80,103); L=[]
for s in S:
    for m in re.finditer(r'-o (tess\d+-s(\d{4})-(\d{16})-\d+-s_lc\.fits)',open(f'dl/spoc{s}.sh').read()): L.append((m[1],int(m[2]),int(m[3])))
f=pd.DataFrame(L,columns=['file','sector','tic']);print(f.groupby('sector').size().to_dict(),f.tic.nunique())
ids=sorted(f.tic.unique())
def q(c):
    req={"service":"Mast.Catalogs.Filtered.Tic.Rows","format":"json","pagesize":5000,"page":1,"params":{"columns":"ID,ra,dec,Tmag,Teff,rad,logg,lumclass,plx,GAIA,contratio,pmRA,pmDEC,Vmag,HIP,d","filters":[{"paramName":"ID","values":[str(i) for i in c]},{"paramName":"Tmag","values":[{"min":3,"max":9.5}]}]}}
    for k in range(5):
        try:
            r=requests.post('https://mast.stsci.edu/api/v0/invoke',data={'request':json.dumps(req)},timeout=90).json()
            if r['status']=='COMPLETE': return r['data']
        except Exception as e: err=e
        time.sleep(3)
    raise RuntimeError(str(r)[:300])
ch=[ids[i:i+1500] for i in range(0,len(ids),1500)]
with ThreadPoolExecutor(5) as ex: d=pd.DataFrame(sum(ex.map(q,ch),[]))
d['tic']=d.ID.astype(int); d.to_csv('tic_bright2.csv',index=False); f.to_csv('spocfiles2.csv',index=False)
print(len(d)); w=d[(d.Teff.between(4900,6700))&(d.rad.between(.6,2.0))]
print('dwarfs',len(w)); m=f[f.tic.isin(w.tic)]; print(m.groupby('sector').size())
