import json,requests,time,pandas as pd,numpy as np
from concurrent.futures import ThreadPoolExecutor
ed=[4,7,7.5,8,8.3,8.6,8.8,9.0,9.15,9.3,9.4,9.5]
def q(a):
    lo,hi=a
    req={"service":"Mast.Catalogs.Filtered.Tic.Rows","format":"json","pagesize":50000,"page":1,"params":{"columns":"ID,ra,dec,Tmag,Teff,rad,logg,d,GAIA,HIP,contratio","filters":[{"paramName":"Tmag","values":[{"min":lo,"max":hi}]},{"paramName":"Teff","values":[{"min":4900,"max":6700}]},{"paramName":"rad","values":[{"min":0.6,"max":2.0}]}]}}
    for k in range(4):
        try:
            r=requests.post('https://mast.stsci.edu/api/v0/invoke',data={'request':json.dumps(req)},timeout=280).json()
            if r['status']=='COMPLETE': print(a,len(r['data']),time.strftime('%T'),flush=True); return r['data']
        except Exception as e: print(a,repr(e)[:80],flush=True)
    raise RuntimeError(a)
with ThreadPoolExecutor(5) as ex: d=pd.DataFrame(sum(ex.map(q,list(zip(ed[:-1],ed[1:]))),[]))
d['tic']=d.ID.astype(int);d=d.drop_duplicates('tic');d.to_csv('tic_all.csv',index=False)
a=pd.read_csv('allspoc.csv');m=a[a.tic.isin(d.tic)&a.sector.between(80,102)].sort_values('sector',ascending=False);open('main2.txt','w').write('\n'.join(m.file));print(len(d),len(m),m.tic.nunique())
