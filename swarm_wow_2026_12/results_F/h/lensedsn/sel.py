import pandas as pd
from sdx import sx
from concurrent.futures import ThreadPoolExecutor
d=pd.read_csv('obj_snap.csv');d['g_r_max']=pd.to_numeric(d.g_r_max,errors='coerce');b=set(pd.read_csv('bts2.csv').ZTFID)
print('all',len(d));d=d[(d.deltajd.between(20,110))&(d.g_r_max.between(.25,2))&(d.ndet>=16)&(~d.oid.isin(b))];print('red, not BTS',len(d))
from astropy.coordinates import SkyCoord
import astropy.units as u
g=SkyCoord(d.ra.values*u.deg,d.dec.values*u.deg).galactic.b.deg;d=d[abs(g)>20];print('|b|>20',len(d),flush=True)
d=d.sample(frac=1,random_state=1)
for sh,f in((0,'red_real.csv'),(1/60,'red_null.csv')):
    n,m=sx(d,sh);m.to_csv(f,index=False);g=m[m['class']=='GALAXY'];print(f,n,m.oid.nunique(),'gal z>.12',g[g.z>.12].oid.nunique(),flush=True)
