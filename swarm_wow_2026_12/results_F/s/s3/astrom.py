import requests,json,numpy as np,pandas as pd,sys
from concurrent.futures import ThreadPoolExecutor as T
A='https://api.lsst.fink-portal.org/api/v1/'
tag,ra,de=sys.argv[1],sys.argv[2],sys.argv[3]
r=requests.post(A+'conesearch',json={'ra':ra,'dec':de,'radius':1500,'output-format':'json'},timeout=90)
o=pd.DataFrame(r.json()); o.columns=[c.split(':')[-1] for c in o]; o.to_pickle(f'cone_{tag}.pkl')
n=pd.to_numeric(o.nDiaSources); f0=pd.to_numeric(o.firstDiaSourceMjdTai)
print(len(o),(n>=12).sum()); sel=o[(n>=10)&(f0<61236)].copy(); sel['n']=n[sel.index]; sel=sel.sort_values('n',ascending=False).head(150); print(len(sel),flush=True)
def f(i):
    for _ in range(3):
        try: return requests.post(A+'sources',json={'diaObjectId':str(i),'columns':'r:diaObjectId,r:ra,r:dec,r:raErr,r:decErr,r:band,r:visit,r:midpointMjdTai,r:snr,r:psfFlux,r:templateFlux,r:isDipole,r:reliability,r:detector','output-format':'json'},timeout=50).json()
        except Exception: pass
    return []
with T(2) as p: L=sum(p.map(f,sel.diaObjectId),[])
d=pd.DataFrame(L); d.columns=[c.split(':')[-1] for c in d]; d.to_pickle(f'ast_{tag}.pkl'); print(len(d),d.diaObjectId.nunique())
