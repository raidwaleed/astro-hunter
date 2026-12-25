import sys,numpy as np,pandas as pd,astropy.units as u,pyarrow.dataset as ds,pyarrow.fs as fs,pyarrow.compute as pc
from astropy_healpix import HEALPix
from concurrent.futures import ThreadPoolExecutor as T
P={'P2447040':(196.57399,53.65201),'P2455498':(260.0219,53.9508),'P31715':(159.9288,-0.7079)}
H=HEALPix(32,order='nested'); F=fs.S3FileSystem(anonymous=True,region='us-west-2')
def one(a):
    n,y=a; ra,de=P[n]; k=int(H.lonlat_to_healpix(ra*u.deg,de*u.deg)); 
    base=f'nasa-irsa-wise/wise/neowiser/catalogs/p1bs_psd/healpix_k5/year{y}/neowiser-healpix_k5-year{y}.parquet/healpix_k0={k//1024}/healpix_k5={k}'
    r=8/3600; c=np.cos(np.radians(de))
    for t in range(3):
        try:
            D=ds.dataset(base,filesystem=F,format='parquet'); f=(pc.field('dec')>de-r)&(pc.field('dec')<de+r)&(pc.field('ra')>ra-r/c)&(pc.field('ra')<ra+r/c)
            q=D.to_table(filter=f,columns=['ra','dec','mjd','w1mpro','w1sigmpro','w2mpro','w2sigmpro','w1rchi2','w2rchi2','cc_flags','qual_frame','qi_fact','saa_sep','moon_masked','nb','na','w1sat','w2sat','w1sky']).to_pandas(); q['id']=n; return q
        except Exception as e: er=str(e)
    print(a,er[:200],flush=True)
with T(2) as p: L=[x for x in p.map(one,[(n,y) for n in P for y in range(1,12)]) if x is not None]
d=pd.concat(L); d.to_csv('neo_raw.csv',index=False); print(len(d))
