import os,sys; os.environ['WOW_WORK']='/tmp/claude-0/s/552795760201/scratchpad/wow'; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *; import pandas as pd,numpy as np
r=pd.read_pickle('li_odp.pkl'); r=r[(r.lDn>9)&r.GaiaDR3.notna()&r.InvRGaia.notna()]
i=r.GaiaDR3.tolist()
g=pd.concat([gaia("select source_id,parallax from gaiadr3.gaia_source where source_id in (%s)"%','.join(i[j:j+900]),big=True) for j in range(0,len(i),900)])
g['GaiaDR3']=g.source_id.astype(str); g=g.rename(columns=dict(parallax='p3'))[['GaiaDR3','p3']]
p=pd.concat([pd.read_csv(f) for f in __import__('glob').glob('chunks/gs_*.csv')]); p['GaiaDR3']=p.dr3_source_id.astype(str); p=p.sort_values('angular_distance').drop_duplicates('GaiaDR3').rename(columns=dict(parallax='p4',parallax_error='e4',ruwe='rw',rv_renormalised_gof='gof'))[['GaiaDR3','p4','e4','rw','gof']]
r=r.merge(g,on='GaiaDR3').merge(p,on='GaiaDR3')
r['R4']=(1/r.InvRGaia)*(r.p3+.035)/(r.p4+.015); r['Tq']=(r.Teff/5772)
r['M4']=r.lNu/3076*r.R4**2*r.Tq**.5; r['eM4']=r.M4*2*np.hypot(r.e4/r.p4,.02)
k=(r.M4/r.Mass); c=k.median(); r['M4']/=c; print('n',len(r),'cal',c,'scatter',1.48*(r.M4/r.Mass-1).abs().median(), 'p4-p3 med',(r.p4-r.p3).median())
r.to_pickle('m4.pkl')
print(r[r.oDP>7][['KIC','oDP','Mass','lM','M4','eM4','p3','p4','rw','gof']].sort_values('M4').round(3).to_string())
