import pandas as pd,numpy as np
from scipy.spatial.transform import Rotation as R
d=pd.read_parquet('cand.parquet')
s=d[(d.q<0.15)&d.comet].copy().reset_index(drop=True)
def fr(i,om,w): return R.from_euler('ZXZ',np.c_[om,i,w],degrees=True).as_quat()
def ang(a,b): return np.degrees(2*np.arccos(np.clip(np.abs(a@b.T),0,1)))
grp={'Kreutz':(143.2,2,82,0.0055),'Meyer':(72.6,73,57.4,0.036),'Marsden':(26.5,79,24,0.048),'Kracht':(13.4,45,58,0.045),'Kracht2':(13.6,11,49,0.054)}
F=fr(s.i,s.om,s.w)
g=np.array(['none']*len(s),dtype=object)
for k,(i,o,w,q) in grp.items():
    a=ang(F,fr([i],[o],[w]))[:,0]; lim=40 if k=='Kreutz' else 25
    m=(a<lim)&((s.q<0.02) if k=='Kreutz' else (np.abs(np.log(s.q/q))<0.6)); g[m.values]=k
s['g']=g;print(len(s),s.g.value_counts().to_dict())
r=s[s.g=='none'].reset_index(drop=True); r['yr']=1858.88+(r.tp-2400000.5)/365.25
lq=np.log(r.q.values);DL=np.abs(lq[:,None]-lq[None]);iu=np.triu_indices(len(r),1)
D=np.sqrt((ang(fr(r.i,r.om,r.w),fr(r.i,r.om,r.w))/57.2958)**2+DL**2)[iu]
rng=np.random.default_rng(2);th=[.05,.1,.15,.2,.3,.4]
N=[]
for k in range(500):
    p=rng.permutation(len(r));f=fr(r.i,r.om.values[p],r.w.values[rng.permutation(len(r))])
    N.append([(np.sqrt((ang(f,f)/57.2958)**2+DL**2)[iu]<t).sum() for t in th])
N=np.array(N);print(th,[(D<t).sum() for t in th],N.mean(0),np.percentile(N,95,axis=0))
for k in np.argsort(D)[:22]:
    a,b=r.iloc[iu[0][k]],r.iloc[iu[1][k]]
    print(round(D[k],3),a.full_name.strip(),'|',b.full_name.strip(),np.round([a.q,b.q,a.i,b.i,a.om,b.om,a.w,b.w,a.yr,b.yr],3))
