import pandas as pd,numpy as np,re,sys
from scipy.spatial.transform import Rotation as R
d=pd.read_parquet('cand.parquet').reset_index(drop=True)
P=d.a.where(d.a>0)**1.5
lp=d[((d.comet&((P>30)|P.isna()))|(~d.comet&(d.t_jup<2.2)&(P>25)))&(d.q>0.1)].copy().reset_index(drop=True)
# drop Kreutz/Meyer etc by q>0.1 ; base designation
def base(s):
    s=s.strip(); m=re.search(r'(\d{1,4}) ?([A-Z]{1,2}\d*)',s); return re.sub(r'-[A-Z0-9]+$','',s)
lp['base']=lp.pdes.map(base)
print('LP set',len(lp),'comets',lp.comet.sum(),'non-comet',(~lp.comet).sum())
def frames(i,om,w): return R.from_euler('ZXZ',np.c_[om,i,w],degrees=True).as_quat()
def ang(q1,q2=None):
    q2=q1 if q2 is None else q2
    return np.degrees(2*np.arccos(np.clip(np.abs(q1@q2.T),0,1)))
fr=frames(lp.i,lp.om,lp.w); A=ang(fr)
lq=np.log(lp.q.values); DL=np.abs(lq[:,None]-lq[None])
b=lp.base.to_numpy(dtype=object).astype(str)
same=b[:,None]==b[None]
D=np.sqrt((A/57.2958)**2+DL**2)   # combined
D[same]=99
iu=np.triu_indices(len(lp),1)
d1=D[iu]; o=np.argsort(d1)[:60]
lp['yr']=1858.88+(lp.tp-2400000.5)/365.25
th=[.02,.04,.06,.08,.1,.12,.15,.2,.25]
rng=np.random.default_rng(1); N=[]
for k in range(200):
    # null: keep (q,i,w) of each comet, random node -> shift; and shuffled (om,w)
    if k%2: om=rng.uniform(0,360,len(lp)); w=lp.w.values
    else:
        p=rng.permutation(len(lp)); om=lp.om.values[p]; w=lp.w.values[rng.permutation(len(lp))]
    AA=ang(frames(lp.i,om,w)); DD=np.sqrt((AA/57.2958)**2+DL**2)[iu]
    N.append([(DD<t).sum() for t in th])
N=np.array(N)
print('thr ',th);print('real',[(d1<t).sum() for t in th]);print('nullA shuffle',N[::2].mean(0),'max',N[::2].max(0));print('nullB node',N[1::2].mean(0),'max',N[1::2].max(0))
cum=lambda x: None
rows=[]
for k in o:
    i,j=iu[0][k],iu[1][k]; u,v=lp.iloc[i],lp.iloc[j]
    rows.append((round(d1[k],4),round(A[i,j],2),round(DL[i,j],3),u.full_name.strip(),v.full_name.strip(),round(u.q,3),round(v.q,3),round(u.e,4),round(v.e,4),round(u.i,2),round(v.i,2),round(u.yr,1),round(v.yr,1),u.data_arc,v.data_arc))
print(pd.DataFrame(rows,columns='D ang dlnq A B q1 q2 e1 e2 i1 i2 yr1 yr2 arc1 arc2'.split()).to_string())
lp.to_parquet('lp.parquet')
