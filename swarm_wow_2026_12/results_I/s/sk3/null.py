import pandas as pd,numpy as np
exec(open('ana.py').read().split("for k,(s,sl,b,v)")[0])
from scipy.stats import poisson,norm
rng=np.random.default_rng(3); R=2.5
MD=pd.read_csv
import math
def fl(s):
    try:return float(s)
    except:return np.nan
m=[]
for l in open('mdc/streamfulldata2026.txt',encoding='latin1'):
    if l[:1]!='"':continue
    c=[x.strip() for x in l.strip().strip('"').split('"|"')]; m.append((fl(c[10]),fl(c[17]),fl(c[18]),fl(c[15])))
m=np.array(m); m=m[~np.isnan(m).any(1)]
for k,(s,sl,b,v) in L.items():
    e=q.copy(); e['ds']=(e.sol-s+180)%360-180; e=e[abs(e.ds)<30]; e=e[e.south if k=='D' else ~e.south]
    on=e[abs(e.ds)<2.5]; off=e[(abs(e.ds)>5)&(abs(e.ds)<14)]; T1=on.yr.value_counts();T2=off.yr.value_counts(); w=off.yr.map((T1/T2).fillna(0)).to_numpy()
    def z(sl0,b0,v0,ds0=0):
        A=((sep(on.scl,on.bet,sl0,b0)<R)&(abs(on.vg/v0-1)<.06)).sum(); B=w[((sep(off.scl,off.bet,sl0,b0)<R)&(abs(off.vg/v0-1)<.06)).to_numpy()].sum()
        return A,B
    a0,b0=z(sl,b,v); out=[]
    # random real-meteor positions same dates, 6-30 deg away, similar speed
    p=on[(sep(on.scl,on.bet,sl,b)>6)&(sep(on.scl,on.bet,sl,b)<35)&(abs(on.vg/v-1)<.2)]
    p=p.sample(min(400,len(p)),random_state=1)
    for r_ in p.itertuples():
        near=((sep(m[:,1],m[:,2],r_.scl,r_.bet)<8)&(abs((m[:,0]-s+180)%360-180)<20)&(abs(m[:,3]/r_.vg-1)<.15)).any()
        x,y=z(r_.scl,r_.bet,r_.vg); x-=1; out.append((x,y,near,-poisson.logsf(x-1,max(y,.5)) if x>0 else 0,r_.scl,r_.bet,r_.vg))
    o=pd.DataFrame(out,columns='n ex near ll scl bet vg'.split()); l0=-poisson.logsf(a0-1,b0)
    u=o[~o.near]; print(k,'lead',a0,round(b0,1),'nll %.1f'%l0,'| other positions',len(o),'unlisted',len(u),'median n/ex %.2f'%((u.n+.5)/(u.ex+.5)).median(),'max nll %.1f'%u.ll.max(),'n(nll>10)',(u.ll>10).sum(),'overdisp var',round(((u.n-u.ex)**2/u.ex.clip(lower=1)).mean(),2))
    print(u.sort_values('ll').tail(3).round(1).to_string(index=False,header=False))
    # orbit clustering: node/peri
    c=on[(sep(on.scl,on.bet,sl,b)<R)&(abs(on.vg/v-1)<.06)]
    print('  med q %.3f e %.3f i %.1f peri %.1f node %.1f; e>1 %.2f'%tuple(c[x].median() for x in['q','e','i','peri','node'])[:0] if False else ('  med',c[['q','e','i','peri','node']].median().round(3).to_dict(),'e>1',round((c.e>1).mean(),2),'radiant',c[['ra','de','vg']].median().round(1).to_dict(),'peak sol',round(c.sol.median(),2)))
