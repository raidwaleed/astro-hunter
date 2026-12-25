import pandas as pd,re,numpy as np
from astropy.coordinates import SkyCoord
import astropy.units as u
R=[]
def rd(f):
    L=[l.split('\t') for l in open(f+'.tsv') if l.strip() and l[0]!='#'];h=[x.strip() for x in L[0]]
    return pd.DataFrame([[x.strip() for x in l] for l in L[3:]],columns=h)
for f in ['rk','vsxzand','vsxnl','vsxug','vsxn','vsxcv']:
    d=rd(f)
    d=d[pd.to_numeric(d._RAJ2000,errors='coerce').notna()]
    if f=='vsxcv': d=d[d.Type.str.contains(r'(?:^|\|)CV(?:$|[:|+/])',regex=True)]
    t=d.Type1 if f=='rk' else d.Type
    m=d.mag1 if f=='rk' else d['max']
    R.append(pd.DataFrame(dict(name=d.Name,ra=d._RAJ2000.astype(float),dec=d._DEJ2000.astype(float),type=t,mag=pd.to_numeric(m,errors='coerce'),src=f)))
g=pd.read_csv('gaia_cvsyst.csv')
R.append(pd.DataFrame(dict(name='DR3 '+g.source_id.astype(str),ra=g.ra,dec=g.dec,type=g.best_class_name,mag=g.gmag,src='gaia')))
a=pd.concat(R,ignore_index=True)
c=SkyCoord(a.ra.values*u.deg,a.dec.values*u.deg)
from astropy.coordinates import search_around_sky
i,j,_,_=search_around_sky(c,c,5*u.arcsec)
drop=set(j[i<j]);a=a.drop(index=list(drop)).reset_index(drop=True)
print(len(a),a.src.value_counts());a.sample(frac=1,random_state=1).to_csv('targets.csv',index=False)
