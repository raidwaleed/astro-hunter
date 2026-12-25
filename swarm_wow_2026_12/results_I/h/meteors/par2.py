import sys; sys.path.insert(0,'.')
from lead import data,dsh,cm,sep
import pandas as pd,numpy as np,io,contextlib
d=data(); N=pd.read_parquet('neo.parquet')
import pyarrow.parquet as pq
A=pq.read_table('../../shared/sbdb.parquet',columns=['full_name','class','a','e','i','om','w','q','t_jup']).to_pandas()
C=A[(A['class'].isin(['JFc','COM','HTC','ETc','CTc','HYP','JFC','PAR']))&(A.q<2)&A.e.notna()]
P=pd.concat([C,N[~N['class'].isin(C['class'].unique())]]).reset_index(drop=True); print(len(C),len(P))
P['tj']=5.204/P.a+2*np.cos(np.radians(P.i))*np.sqrt((P.a/5.204).abs()*(1-P.e**2).abs())
D=pd.read_csv('mer_real_n.csv',keep_default_na=False); U=D[(D.mt=='')&(D.S>5)&D.sol.isin([344,63,24,79,240])]
rng=np.random.default_rng(3)
def med(m): return m.q.median(),min(m.e.median(),1.),m.i.median(),cm(m.node.astype(float)),cm(m.peri.astype(float))
def core(r,rad=2.,dv=.05,hw=1.5):
    k=(sep(r.scl,r.bet,d.scl.values.astype(float),d.bet.values.astype(float))<rad)&(np.abs(d.vg/r.vg-1)<dv)&(np.abs((d.sol-r.sol+180)%360-180)<=hw)&(d.iau<0); return d[k]
if __name__=='__main__':
  bg=d[(d.iau<0)&(d.e<1)].sample(150000,random_state=1)
  for r in U.itertuples():
    m=core(r); o=med(m)
    s=bg[(np.abs(bg.i-o[2])<15)&(np.abs(bg.q-o[0])<.15)&(np.abs(bg.e-o[1])<.15)]; s=s.sample(min(300,len(s)),random_state=2)
    for nm,Q in(('comets',C),('all',P)):
        v=dsh(o[0],o[1],o[2],o[3],o[4],Q.q.values,Q.e.values,Q.i.values,Q.om.values,Q.w.values); j=np.argsort(v)[:2]
        nul=np.array([np.min(dsh(x.q,min(x.e,1.),x.i,x.node,x.peri,Q.q.values,Q.e.values,Q.i.values,Q.om.values,Q.w.values)) for x in s.itertuples()])
        if nm=='comets' or v[j[0]]<.25: print(f'sol{r.sol:.0f} S{r.S:.1f} q{o[0]:.3f} e{o[1]:.3f} i{o[2]:.1f} O{o[3]:.1f} w{o[4]:.1f} {nm}:',', '.join(f'{Q.full_name.iloc[k].strip()} {v[k]:.3f}' for k in j),f'chance {np.mean(nul<=v[j[0]]):.3f} (n{len(nul)})',flush=True)
