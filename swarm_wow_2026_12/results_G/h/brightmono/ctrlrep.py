import pandas as pd,numpy as np
from look1 import gates
c=pd.read_csv('ctrl_use.csv');e=pd.read_csv('ctrl_events.csv');e=e[e.sign>0];G=gates(e).drop(columns='co')
c['tl']=c.t0; hit=[]
for x in c.itertuples():
    k=e[(e.file==x.file.replace('_lc.fits','.npz'))]; 
    if x.per>0: ph=(k.t0-x.t0)/x.per; d=abs(ph-ph.round())*x.per
    else: d=abs(k.t0-x.t0)
    k=k[d<.35]
    if len(k): i=k.score.idxmax(); r=k.loc[i]; hit.append((r.score,r.dur,r.dep,G.loc[i].all(),','.join(G.columns[~G.loc[i]])))
    else: hit.append((0,0,0,False,'notfound'))
c[['score','D','d','passed','fail']]=hit
print(c.drop(columns=['file','tl']).round(1).to_string()); print(len(c),'found',(c.score>=6).sum(),'pass',c.passed.sum()); b=c[(c.tmag<10)&(c.dep>400)&(c.dep<3e4)];print('T<10, 400<dep<30000:',len(b),(b.score>6).sum(),b.passed.sum())
