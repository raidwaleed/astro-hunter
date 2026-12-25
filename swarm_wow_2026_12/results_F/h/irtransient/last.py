import numpy as np,pandas as pd,astropy.units as u
from astropy_healpix import HEALPix
from concurrent.futures import ThreadPoolExecutor
from s3s import rd
k=int(HEALPix(32,order='nested').lonlat_to_healpix(226.8369*u.deg,14.6788*u.deg))
def f(y):
    t=rd(y,k); ra,de=t['ra'].to_numpy(),t['dec'].to_numpy(); m=np.where((abs(de-14.6788)<25/3600)&(abs(ra-226.8369)<25/3600))[0]; return t.take(m).to_pandas()
with ThreadPoolExecutor(6) as ex: d=pd.concat(ex.map(f,range(1,12)))
d['dx']=(d.ra-226.83682)*3600*np.cos(np.radians(14.68)); d['dy']=(d.dec-14.67881)*3600; d.to_csv('V0168_field.csv',index=False)
d['yr']=((d.mjd-56600)//365).astype(int)+2014; d['cell']=(d.dx/4).round().astype(int).astype(str)+','+(d.dy/4).round().astype(int).astype(str)
g=d.groupby(['cell','yr']).agg(n=('ra','size'),dx=('dx','median'),dy=('dy','median'),w1=('w1mpro','median'),w2=('w2mpro','median')).round(2); print(g[g.n>=5].to_string())
