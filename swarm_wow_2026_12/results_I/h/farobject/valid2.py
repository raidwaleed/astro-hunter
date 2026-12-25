# control for short-arc fits: truncate Rubin objects with multi-opposition arcs to first <=130 d Rubin (X05) season, compare with full JPL orbit
import pandas as pd,os,subprocess,sys
from fit import *
d=pd.read_parquet('tno2.parquet')
m=(d.yr<2025)&(d.last_obs>="2026-02-15")&(d.r>33)&(d.ab>38)&(d.rel<.002)&(d.H>2)
L=d[m].sample(min(70,int(m.sum())),random_state=3).pdes.tolist();print(int(m.sum()))
need=[l for l in L if not os.path.exists('obs/'+l.replace(' ','')+'.json')][:60]
if need: subprocess.run(['python3','getobs.py']+need,stdout=subprocess.DEVNULL,timeout=170)
n=0;inq=ina=0;hi=0;z=[]
for l in L:
    fn='obs/'+l.replace(' ','')+'.json'
    if not os.path.exists(fn): continue
    try:
        r=[x for x in load(l) if x[5]=='X05'];r.sort()
        if len(r)<8: continue
        t0=r[-1][0];best=None
        r=[x for x in r if x[0]<r[0][0]+135]
        if len(r)<7 or r[-1][0]-r[0][0]<60: continue
        f=fit(r);X=cl(f,2000,infl=True);a,e,q,i,om,w,rr=rv2el(X[:,:3].T,X[:,3:].T);t=d[d.pdes==l].iloc[0]
        sq=(q[0]-t.qb)/q[1:].std();sa=(1/a[0]-1/t.ab)/(1/a[1:]).std();z.append((sq,sa));n+=1
        print(l,len(r),'arc %.0f'%(r[-1][0]-r[0][0]),'true a %.1f q %.1f'%(t.ab,t.qb),'fit a %.1f q %.2f+-%.2f'%(a[0],q[0],q[1:].std()),'z_q %.1f z_1/a %.1f'%(sq,sa),flush=True)
    except Exception as ex: print(l,repr(ex)[:60])
z=np.array(z);print('N',n,'|z_q|<2',(abs(z[:,0])<2).mean(),'|z_a|<2',(abs(z[:,1])<2).mean(),'std',z.std(0))
