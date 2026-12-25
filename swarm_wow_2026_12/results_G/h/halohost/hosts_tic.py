import json,requests,pandas as pd,time,numpy as np
from concurrent.futures import ThreadPoolExecutor
z=pd.read_csv('hosts.csv');ids=z.tic.astype(int).tolist()
def f(c):
    req=dict(service='Mast.Catalogs.Filtered.Tic',format='json',params=dict(columns='ID,GAIA,ra,dec,pmRA,pmDEC,plx,e_plx,Tmag,Teff,logg,MH,rad,mass,gallat',filters=[dict(paramName='ID',values=[str(i) for i in c])]),pagesize=5000,page=1)
    for k in range(5):
        try:
            j=requests.post('https://mast.stsci.edu/api/v0/invoke',data={'request':json.dumps(req)},timeout=120).json()
            if 'data' in j: return pd.DataFrame(j['data'])
            e=str(j)[:200]
        except Exception as x:e=repr(x)[:200]
        print(e,flush=True);time.sleep(3)
    raise RuntimeError('fail')
with ThreadPoolExecutor(4) as e: d=pd.concat(e.map(f,[ids[i:i+400] for i in range(0,len(ids),400)]))
d['vtan']=4.74047*np.hypot(d.pmRA,d.pmDEC)/d.plx
d.to_csv('hosts_tic.csv',index=False)
print(len(ids),len(d),(d.vtan>120).sum(),((d.vtan>120)&(d.plx>10*d.e_plx)).sum())
