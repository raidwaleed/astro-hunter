import pandas as pd,numpy as np
from scipy.spatial.transform import Rotation as R
d=pd.read_parquet('orig.parquet');d=d[d.q0.notna()].reset_index(drop=True);print(len(d))
f=lambda i,o,w:R.from_euler('ZXZ',np.c_[o,i,w],degrees=True).as_quat()
A=lambda q:np.degrees(2*np.arccos(np.clip(np.abs(q@q.T),0,1)))
lq=np.log(d.q0.values);DL=np.abs(lq[:,None]-lq[None]);b=d.base.to_numpy(dtype=object).astype(str);iu=np.triu_indices(len(d),1);sm=(b[:,None]==b[None])[iu]
a=A(f(d.i0,d.om0,d.w0))[iu];dl=DL[iu];D=np.hypot(a/57.2958,dl);D[sm]=99
th=[.03,.06,.08,.1,.12,.15,.2,.25];rng=np.random.default_rng(1);N=[]
for k in range(60):
    p=rng.permutation(len(d));x=A(f(d.i0,d.om0.values[p],d.w0.values[rng.permutation(len(d))]))[iu];N.append([(np.hypot(x/57.2958,dl)<t).sum() for t in th])
N=np.array(N);print(th,[int((D<t).sum()) for t in th],N.mean(0).round(1),N.max(0))
for k in np.argsort(D)[:62]:
    u,v=d.iloc[iu[0][k]],d.iloc[iu[1][k]]
    if D[k]<.03: continue
    P=lambda x:round(x.ia**-1.5) if x.ia>1e-5 else 'unb'
    print(round(D[k],3),round(a[k],2),round(dl[k],3),u.full_name.strip(),'|',v.full_name.strip(),'yr',round(1858.88+(u.tp-2400000.5)/365.25,1),round(1858.88+(v.tp-2400000.5)/365.25,1),'P0',P(u),P(v),'arc',u.data_arc,v.data_arc)
