import requests,pandas as pd,io
for s,ra,dec in [('506347305284704896',29.097554681,59.160277220),('430940392672798976',7.323290309,62.796112020),('465584286070056192',40.126,60.879)]:
    if s[:3]=='465':
        d=pd.read_csv('pre.csv').set_index('source_id').loc[int(s)]; ra,dec=d.ra,d.dec
    try:
        r=requests.get('https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/detection.csv',params=dict(ra=ra,dec=dec,radius=0.0004,pagesize=500),timeout=25)
        d=pd.read_csv(io.StringIO(r.text)); d.to_csv(f'ps1_{s}.csv',index=False)
        d=d[d.psfFlux>0]; import numpy as np
        d['m']=-2.5*np.log10(d.psfFlux)+8.90; d['f']=d.filterID.map(dict(zip(range(1,6),'grizy')))
        d['day']=d.obsTime.round(0); print(s,ra,dec); print(d.groupby(['f','day']).m.agg(['median','count']).round(2).reset_index().sort_values('day').to_string())
    except Exception as e: print(s,'FAIL',repr(e)[:200])
