import sys,os,time,numpy as np,pandas as pd,astropy.units as u
from astropy_healpix import HEALPix
from scipy.spatial import cKDTree
from concurrent.futures import ThreadPoolExecutor
from s3s import rd; from hec import hec; from binv import binv
H=HEALPix(32,order='nested'); h=hec(); h=h[(h.D<205)]
v=pd.read_csv('v_id.csv',low_memory=False); 
w=pd.read_csv('papers/wang26.csv'); 
T=pd.concat([pd.DataFrame(dict(id='P'+h.PGC.astype(int).astype(str),ra=h.RAJ2000,dec=h.DEJ2000,pr=1.0*(h.logLTIR>43.8)+0.02*h.W1mag.notna())),
 pd.DataFrame(dict(id=v.id,ra=v.ra,dec=v.dec,pr=1.0*((v.c12<.6)&(v.sep<20)&(v.blended_source<.5)&(v.latent_artifact<.5)&(v.plx.fillna(0)/v.e_plx.fillna(1)<4)))),
 pd.DataFrame(dict(id=['W_'+x for x in w.iloc[:,0]],ra=w.iloc[:,1],dec=w.iloc[:,2],pr=0.1))],ignore_index=True)
T['k']=H.lonlat_to_healpix(T.ra.values*u.deg,T.dec.values*u.deg)
rank=T.groupby('k').pr.sum().sort_values(ascending=False)
print(len(T),rank.head(200).iloc[[0,20,60,100,150,199]].to_dict(),flush=True)
xyz=lambda a,d:np.c_[np.cos(np.radians(d))*np.cos(np.radians(a)),np.cos(np.radians(d))*np.sin(np.radians(a)),np.sin(np.radians(d))]
t0=time.time(); ntot=0
done=set(int(x) for x in open('pix_done.txt').read().split()) if os.path.exists('pix_done.txt') else set()
with ThreadPoolExecutor(6) as ex:
  for j,k in enumerate(rank.index):
    if time.time()-t0>float(sys.argv[1]): break
    if int(k) in done: continue
    g=T[T.k==k]; tr=cKDTree(xyz(g.ra.values,g.dec.values)); 
    cd,cr=np.floor(g.dec.values*360).astype(np.int64),np.floor(g.ra.values*360).astype(np.int64)
    cells=np.unique(np.concatenate([(cd+p)*200000+cr+q for p in (-1,0,1) for q in (-1,0,1)]))
    def one(y):
        for a in range(3):
            try: 
                t=rd(y,int(k)); break
            except Exception as e:
                if a==2: print('S3fail',y,k,str(e)[:80],flush=True); return []
        ra,de=t['ra'].to_numpy(),t['dec'].to_numpy()
        c=np.floor(de*360).astype(np.int64)*200000+np.floor(ra*360).astype(np.int64)
        ix=np.where(np.isin(c,cells))[0]
        if not len(ix): return []
        s_=t.take(ix).to_pandas(); dd,ii=tr.query(xyz(ra[ix],de[ix]),k=min(3,len(g)))
        dd=dd.reshape(len(ix),-1); ii=ii.reshape(len(ix),-1); L=[]
        ok=dd*206265<3; 
        for i in np.unique(ii[ok]): L.append((i,s_[((ii==i)&ok).any(1)]))
        return L
    R=[x for r in ex.map(one,range(1,12)) for x in r]
    D={}
    for i,d in R: D.setdefault(i,[]).append(d)
    out=[]
    for i,L in D.items():
        b=binv(pd.concat(L,ignore_index=True))
        if b is not None: b.insert(0,'id',g.id.values[i]); out.append(b)
    if out: pd.concat(out).round(6).to_csv('lc_s3.csv',mode='a',header=not os.path.exists('lc_s3.csv'),index=False); ntot+=len(out)
    open('pix_done.txt','a').write(f'{k}\n')
    if j%5==0: print(j,k,round(time.time()-t0),ntot,flush=True)
print('END',j,ntot)
