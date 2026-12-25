import sys; sys.path.insert(0,'.')
import pandas as pd,numpy as np
from match import sep
from scipy.stats import poisson
def test(d,sol,scl,bet,vg,r=2.5,dv=.06,hw=1.5,show=True):
    s=sep(scl,bet,d.scl.values,d.bet.values); ds=(d.sol-sol+180)%360-180
    v=np.abs(d.vg/vg-1)<dv; c=(s<r)&v; ref=(s>2*r)&(s<15)&(np.abs(d.vg/vg-1)<.25)
    on=ds.abs()<=hw; off=(ds.abs()>hw+2)&(ds.abs()<20)
    n=(c&on).sum(); e=(c&off).sum()*max((ref&on).sum(),1)/max((ref&off).sum(),1); e=max(e,(ref&on).sum()*(1-np.cos(np.radians(r)))/(np.cos(np.radians(2*r))-np.cos(np.radians(15)))*dv/.25)
    p=poisson.sf(n-1,max(e,.02))
    if show: print(f'sol{sol} scl{scl:.0f} b{bet:.0f} v{vg:.0f}: n={n} exp {e:.2f} p {p:.1e} refon {(ref&on).sum()} per day {np.histogram(ds[c],np.arange(-9.5,10,1))[0].tolist()} yrs {d.yr[c&on].value_counts().to_dict()}')
    return n,e,p
if __name__=='__main__':
    d=pd.read_parquet(sys.argv[1]); D=pd.read_csv('mer_real_n.csv',keep_default_na=False)
    print('CONTROL known labels'); 
    for a in((266.7,208,10.5,42),(142,164.7,72.7,22),(208.9,297.9,26.2,61.4),(193,223,18,45)): test(d,*a)
    U=D[(D.mt=='')&(D.S>5)]; print('LEADS'); P=[];Q=[]
    rng=np.random.default_rng(0)
    for r in U.itertuples(): P.append(test(d,r.sol,r.scl,r.bet,r.vg))
    for t in(-14,-10,-7,7,10,14):
        Q+=[test(d,(r.sol+t)%360,r.scl,r.bet,r.vg,show=False) for r in U.itertuples()]
    P=np.array(P);Q=np.array(Q)
    for p in(.05,.01,.001,1e-4):print(p,'real',(P[:,2]<p).sum(),'of',len(P),' shifted null',(Q[:,2]<p).sum(),'of',len(Q))
    print('sum n',P[:,0].sum(),'exp',P[:,1].sum(),'null n',Q[:,0].sum(),Q[:,1].sum())
