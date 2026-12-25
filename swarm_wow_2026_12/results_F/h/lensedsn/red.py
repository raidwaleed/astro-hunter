import pandas as pd,requests,io,numpy as np
from astropy.cosmology import FlatLambdaCDM
C=FlatLambdaCDM(70,.3)
m=pd.read_csv('red_real.csv');print(m['class'].value_counts().to_dict());g=m[(m['class']=='GALAXY')&(m.z>.1)].drop_duplicates('oid')
r=requests.post('https://tap.alerce.online/tap/sync',data=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY="select oid,fid,magmin,ndet from ztf.magstat where oid in ("+','.join(f"'{o}'" for o in g.oid)+")"),timeout=50)
s=pd.read_csv(io.StringIO(r.text)).pivot_table(index='oid',columns='fid',values='magmin');g=g.join(s,on='oid')
g['sep']=np.hypot((g.sra-g.ra)*np.cos(np.radians(g.dec)),g.sdec-g.dec)*3600
g['M']=g[[c for c in s.columns]].min(axis=1)-C.distmod(g.z.values).value
print(g[['oid','ra','dec','z','subclass','ndet','firstmjd','deltajd','g_r_max','sep','M']+list(s.columns)].sort_values('M').round(3).to_string())
