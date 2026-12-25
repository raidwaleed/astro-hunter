import sys; sys.path.insert(0,'.')
import pandas as pd,numpy as np
from match import match,sep
from scipy.stats import poisson
_d=None
def data():
    global _d
    if _d is None:
        d=pd.read_parquet('clean.parquet').sort_values('jd').reset_index(drop=True); j=d.jd.values; dup=np.zeros(len(d),bool)
        for k in(1,2,3,4):
            a=(j[k:]-j[:-k])*86400<1.5
            dup[k:]|=a&(np.hypot(d.lat.values[k:]-d.lat.values[:-k],(d.lon.values[k:]-d.lon.values[:-k])*.7)<1.5)
        _d=d[~dup].reset_index(drop=True)
    return _d
def dsh(q1,e1,i1,O1,w1,q2,e2,i2,O2,w2,kind='SH'):
    i1,O1,w1,i2,O2,w2=map(np.radians,(i1,O1,w1,i2,O2,w2))
    dO=O2-O1
    I2=(2*np.sin((i2-i1)/2))**2+np.sin(i1)*np.sin(i2)*(2*np.sin(dO/2))**2
    c2=np.sqrt(np.maximum(1-I2/4,1e-9)); x=np.clip(np.cos((i1+i2)/2)*np.sin(dO/2)/c2,-1,1)
    adj=(dO+np.pi)%(2*np.pi)-np.pi; x=np.clip(np.cos((i1+i2)/2)*np.sin(adj/2)/c2,-1,1)
    P=w2-w1+2*np.arcsin(x)
    if kind=='SH': return np.sqrt((e2-e1)**2+(q2-q1)**2+I2+((e1+e2)/2*2*np.sin(P/2))**2)
    if kind=='H': return np.sqrt((e2-e1)**2+((q2-q1)/(q2+q1))**2+I2+((e1+e2)/2*2*np.sin(P/2))**2)
    I=2*np.arcsin(np.clip(np.sqrt(I2)/2,0,1))
    l1=O1+np.arctan2(np.cos(i1)*np.sin(w1),np.cos(w1)); l2=O2+np.arctan2(np.cos(i2)*np.sin(w2),np.cos(w2))
    b1=np.arcsin(np.sin(i1)*np.sin(w1)); b2=np.arcsin(np.sin(i2)*np.sin(w2))
    th=np.arccos(np.clip(np.sin(b1)*np.sin(b2)+np.cos(b1)*np.cos(b2)*np.cos(l1-l2),-1,1))
    return np.sqrt(((e2-e1)/(e2+e1))**2+((q2-q1)/(q2+q1))**2+(I/np.pi)**2+((e1+e2)/2*th/np.pi)**2)
def cm(x,p=360): 
    z=np.exp(2j*np.pi*x/p).mean(); return (np.angle(z)*p/2/np.pi)%p
def rep(sol,scl,bet,vg,r=2.,dv=.05,hw=3.,verbose=True):
    d=data(); s=sep(scl,bet,d.scl.values.astype(float),d.bet.values.astype(float)); ds=(d.sol-sol+180)%360-180
    core=(s<r)&(np.abs(d.vg/vg-1)<dv); ref=(s>r*2)&(s<14)&(np.abs(d.vg/vg-1)<.25)&(d.iau<0)
    on=core&(ds.abs()<=hw); m=d[on]
    b=np.arange(-20.5,21,1); h=np.histogram(ds[core],b)[0]; hr=np.histogram(ds[ref],b)[0]
    print(f'== sol{sol} scl{scl} bet{bet} vg{vg} n={on.sum()} labels {dict(m.code[m.iau>0].value_counts())}')
    print(' core/deg',h.tolist()); print(' ref/deg ',hr.tolist())
    off=core&(ds.abs()>hw+3)&(ds.abs()<hw+15); roff=ref&(ds.abs()>hw+3)&(ds.abs()<hw+15); ron=ref&(ds.abs()<=hw)
    for y in range(2019,2027):
        k=d.yr==y; e=max((off).sum()/roff.sum()*(ron&k).sum(),.01); n=(on&k).sum(); print(f' {y}:{n}/{e:.1f}(p{poisson.sf(n-1,e):.0e})',end='')
    print(); print(' sun-centred',f'{cm(m.scl.astype(float)):.1f} {m.bet.median():.1f} vg {m.vg.median():.2f}+-{m.vg.std():.2f} radiant scatter {np.sqrt((sep(scl,bet,m.scl.values.astype(float),m.bet.values.astype(float))**2).mean()):.2f} ra {cm(m.ra.astype(float)):.1f} dec {m.dec.median():.1f} N/S sites {(m.lat>0).sum()}/{(m.lat<0).sum()} stations {len(set(",".join(m.sta).split(",")))} err {m.er.median():.2f} hb {m.hb.median():.0f} pk {m.pk.median():.1f}')
    print(f' orbit a {np.median(m.a):.2f} q {m.q.median():.3f} e {m.e.median():.3f} i {m.i.median():.1f} w {cm(m.peri.astype(float)):.1f} O {cm(m.node.astype(float)):.1f} TJ {m.tj.median():.2f}')
    print(' MDC:',match(sol,scl,bet,vg,k=5,rad=10,dv=.2,ds=25))
    return m
def parents(q,e,i,w,O,n=6,nmc=1000,seed=0):
    N=pd.read_parquet('neo.parquet'); rng=np.random.default_rng(seed)
    for k,c in(('SH',.2),('H',.2),("D'",.1)):
        D=dsh(q,e,i,O,w,N.q.values,N.e.values,N.i.values,N.om.values,N.w.values,k); o=np.argsort(D)[:n]
        mins=[np.min(dsh(q,e,i,O,w,N.q.values,N.e.values,N.i.values,rng.uniform(0,360,len(N)),rng.uniform(0,360,len(N)),k)) for _ in range(nmc//20)]
        print(' ',k,'; '.join(f'{N.full_name.iloc[j].strip()} {D[j]:.3f}' for j in o),'| P(chance min<=best)',np.mean(np.array(mins)<=D[o[0]]),'median chance min',round(np.median(mins),3))
