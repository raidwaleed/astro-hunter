import pandas as pd,numpy as np
from scipy.stats import poisson
d=pd.read_parquet('all.parquet'); r=np.radians
def sep(a,b,c,e): return np.degrees(np.arccos(np.clip(np.sin(r(b))*np.sin(r(e))+np.cos(r(b))*np.cos(r(e))*np.cos(r(a-c)),-1,1)))
S=set('AU NZ ZA BR CL AR NA PY UY BO PE MU RE ZW BW'.split())
d['south']=d.st.str[:2].isin(S)
q=d[(d.sra*np.cos(r(d.de))<1.5)&(d.sde<1.5)&(d.svg/d.vg<.07)&(d.qc>=4)].sort_values('utc').reset_index(drop=True)
L={'D':(132.8,245.9,-38.5,56.2),'A':(338.9,239.2,63.9,42.5),'B':(198.1,287.0,51.8,51.5),'C':(178.1,307.9,51.2,47.7),'J':(343.5,253.5,50.5,52.6)}
R=2.5
for k,(s,sl,b,v) in L.items():
    e=q.copy(); e['ds']=(e.sol-s+180)%360-180; e=e[abs(e.ds)<30]
    e['sp']=sep(e.scl,e.bet,sl,b); e['vo']=abs(e.vg/v-1)<.06
    if k=='D': tot=e[e.south]
    else: tot=e[~e.south]
    c=e[(e.sp<R)&e.vo].copy()
    # dedupe
    t=c.utc.astype('int64').to_numpy()/1e9 if str(c.utc.dtype).endswith('ns]') else c.utc.astype('datetime64[ns]').astype('int64').to_numpy()/1e9
    c['dup']=np.r_[False,np.diff(t)<8]; nd=(c.dup&(abs(c.ds)<3)).sum(); c=c[~c.dup]
    ring=e[(e.sp>5)&(e.sp<11)&e.vo]
    area=(1-np.cos(r(R)))/(np.cos(r(5))-np.cos(r(11)))
    print('=====',k,'core +-3d',(abs(c.ds)<=3).sum(),'dups removed',nd)
    bins=np.arange(-20,21,2)-1+0.0; bins=np.append(bins,bins[-1]+2)
    h=lambda x,w=None:np.histogram(x.ds,bins)[0]
    print('ds   ',(bins[:-1]+1).astype(int)); print('core ',h(c)); print('ring ',np.round(h(ring)*area,1)); print('tot k',np.round(h(tot)/1e3,1)); 
    with np.errstate(all='ignore'): print('per10k',np.round(h(c)/h(tot)*1e4,1))
    on=c[abs(c.ds)<2.5]; off=c[(abs(c.ds)>5)&(abs(c.ds)<14)]
    for y in range(2019,2027):
        T1=((tot.yr==y)&(abs(tot.ds)<2.5)).sum(); T2=((tot.yr==y)&(abs(tot.ds)>5)&(abs(tot.ds)<14)).sum()
        n=(on.yr==y).sum(); m=(off.yr==y).sum(); rg=((ring.yr==y)&(abs(ring.ds)<2.5)).sum()*area
        ex=m*T1/max(T2,1); print(y,'on',n,'exp dates %.1f ring %.1f'%(ex,rg),'T',T1,'excess/10k %.1f +- %.1f'%((n-ex)/max(T1,1)*1e4,max(n,1)**.5/max(T1,1)*1e4))
    ex=sum(((off.yr==y).sum()*((tot.yr==y)&(abs(tot.ds)<2.5)).sum()/max(((tot.yr==y)&(abs(tot.ds)>5)&(abs(tot.ds)<14)).sum(),1)) for y in range(2019,2027)); print('TOTAL on',len(on),'exp',round(ex,1),'ring',round((abs(ring.ds)<2.5).sum()*area,1),'p',poisson.sf(len(on)-1,ex))
    print('nights',on.utc.dt.date.value_counts().head(6).to_dict()); print('country',on.st.str[:2].value_counts().head(8).to_dict()); print('stations',on.st.str.split(',').explode().value_counts().head(4).to_dict(),'nuniq',on.st.str.split(',').explode().nunique()); print('GMN codes',on.code.value_counts(dropna=False).to_dict())
    print('labels within 8deg,3d:',e[(e.sp<8)&(abs(e.ds)<3)&e.vo].code.value_counts(dropna=False).head(6).to_dict())
    # strict
    for nm,m in [('strict',(e.sra*np.cos(r(e.de))<.4)&(e.sde<.4)&(e.svg/e.vg<.02)&(e.qc>10)),('3+st',(e.nst>=3)&(e.sde<.6)&(e.svg/e.vg<.03)),('loose rest',(e.sde>=.4)|(e.svg/e.vg>=.02))]:
        x=e[m&e.vo]; a=x[abs(x.ds)<2.5]; b2=x[(abs(x.ds)>5)&(abs(x.ds)<14)]; f=(abs(tot.ds)<2.5).sum()/((abs(tot.ds)>5)&(abs(tot.ds)<14)).sum()
        print(nm,[((a.sp<rr).sum(),round((b2.sp<rr).sum()*f,1)) for rr in(1,1.5,2.5,4)],'medsep %.2f'%a[a.sp<R].sp.median(),'Vmad %.2f'%(1.48*abs(a[a.sp<R].vg-a[a.sp<R].vg.median()).median()))
