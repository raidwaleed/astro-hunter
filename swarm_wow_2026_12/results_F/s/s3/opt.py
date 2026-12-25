import requests,pandas as pd,io,sys,re
U={'User-Agent':'python-research-client'}
P={'P2447040':(196.57399,53.65201),'P2455498':(260.0219,53.9508),'P31715':(159.9288,-0.7079)}
for n,(a,d) in P.items():
    for t in range(2):
        try: r=requests.get('https://api.alerce.online/ztf/v1/objects/',params=dict(ra=a,dec=d,radius=4),timeout=25,headers=U).json(); print(n,'ZTF alerts',[(x['oid'],x['ndet'],round(x['firstmjd']),round(x['lastmjd'])) for x in r['items']],flush=True); break
        except Exception as e: print(n,'alerce fail',str(e)[:80])
    try:
        r=requests.get('https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/detection.csv',params=dict(ra=a,dec=d,radius=0.0006,columns='[obsTime,filterID,psfFlux,psfFluxErr,apFlux,kronFlux,kronFluxErr,apRadius]',pagesize=2000),timeout=50); p=pd.read_csv(io.StringIO(r.text)); p.to_csv(f'ps1_{n}.csv')
        p=p[p.psfFlux>0]; p['yr']=(2000+(p.obsTime-51544)/365.25).round(0); import numpy as np
        for c in('psfFlux','apFlux','kronFlux'): p[c]=8.9-2.5*np.log10(p[c].where(p[c]>0))
        print(p.groupby(['filterID','yr'])[['psfFlux','apFlux','kronFlux']].agg(['median','std','size']).round(2).to_string(),flush=True)
    except Exception as e: print(n,'PS1 fail',str(e)[:150],flush=True)
