import sys; sys.path.insert(0,'.')
import pandas as pd,numpy as np
from match import merge,sep
from lead import data,cm
d=data(); A=merge(pd.concat([pd.read_csv('out_ctl_n_0.csv'),pd.read_csv('out_ctl_n_1.csv')])); A=A[A.S>5]
g=d[d.iau>0].groupby('code'); T=[]
for k,m in g:
    if not 30<=len(m)<=200: continue
    T.append((k,len(m),cm(m.sol.astype(float)),cm(m.scl.astype(float)),float(m.bet.median()),float(m.vg.median())))
def hit(t,sh): return ((sep(t[3],t[4],A.scl.values,A.bet.values)<4)&(np.abs(A.vg.values/t[5]-1)<.08)&(np.abs((A.sol.values-t[2]-sh+180)%360-180)<8)).any()
for lo,hi in((30,60),(60,100),(100,200)):
    q=[t for t in T if lo<=t[1]<hi]; print(lo,hi,'recovered',sum(hit(t,0) for t in q),'of',len(q),'| shifted sol +40/-40:',sum(hit(t,40) for t in q),sum(hit(t,-40) for t in q),[t[0] for t in q if hit(t,0)][:25])
