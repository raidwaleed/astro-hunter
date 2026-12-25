import sys,json
from tf import run
from phot import *
# name sector pre0 pre1 fit0 fit1
J="""SN2021zny 43 1474.5 1475.5 1474.3 1483
SN2024iey 78 2436 2437.4 2435.9 2445
SN2024ywj 84 2599.5 2603 2599 2610
SN2024pjp 80 2494 2501 2493.7 2506
SN2024syh 82 2546 2549 2545.5 2559
SN2024lhh 79 2466 2473 2465 2480
SN2025ztn 97 2950.5 2956 2950 2968
SN2025abyc 97 2963.5 2974 2963 2982
SN2025acgk 97 2963.5 2974 2963 2988
SN2026aaxq 108 3294.3 3296.5 3294.1 3304.5
SN2026afco 109 3322.5 3324.5 3322.5 3332.5
SN2026afi 99 3046.4 3050 3046.3 3066
SN2026afrp 109 3325 3329 3322.5 3338
SN2022rky 55 1798 1804 1797.5 1816
SN2024gev 77 2396 2405 2396 2422""".splitlines()
N0=np.arange(.6,3.6,.2)
def fit(tb,F,S,basis_extra=None,grid=None):
    best=(1e99,)
    for t0 in (grid[0] if grid else np.arange(tb[0]+.5,tb[-1]-1.5,.25)):
        u=np.clip(tb-t0,0,None)
        for n in (grid[1] if grid else N0):
            A=np.c_[np.ones_like(tb),u**n]
            if basis_extra is not None:A=np.c_[A,basis_extra]
            c=np.linalg.lstsq(A/S[:,None],F/S,rcond=None)[0];x=(((F-A@c)/S)**2).sum()
            if (basis_extra is None or c[2]>0) and x<best[0]:best=(x,t0,n,c)
    return best
def stat(tb,F,S):
    b0=fit(tb,F,S);bb=(0,);
    for tc in np.arange(tb[0]+.5,tb[-1]-.5,.5):
        for w in (.25,.5,1.):
            g=np.exp(-.5*((tb-tc)/w)**2)
            if ((abs(tb-tc)<w).sum()<2):continue
            G=(np.unique(np.clip(b0[1]+np.array([-1,0,1.]),tb[0]+.25,None)),np.unique(np.clip(b0[2]+np.array([-.4,0,.4]),.4,4)))
            b=fit(tb,F,S,g,G)
            if b0[0]-b[0]>bb[0]:bb=(b0[0]-b[0],tc,w,b[3][2])
    return b0,bb
def binit(t,F,ok):
    s=pd.Series(F[ok]).groupby(np.floor(t[ok]*4));k=s.size()>=5;m=s.median()[k];return m.index.values/4+.125,m.values
if __name__=='__main__':
  for j in J[int(sys.argv[1])::2]:
    nm,s,*w=j.split();w=list(map(float,w))
    r=run(nm,s,w[0],w[1]);t,F,chi,_,(x,y),ref,d=r
    q=(t>w[2])&(t<w[3]);ok=q&(chi<8*np.median(chi[(t>w[0])&(t<w[1])]))
    if nm in('SN2024iey','SN2026afi'): ok=q
    tb,B=binit(t,F,ok);C=[]
    for cx in range(3,18,2):
        for cy in range(3,18,2):
            if np.hypot(cx-x,cy-y)>4.2 and ref[cy-1:cy+2,cx-1:cx+2].max()<np.percentile(ref,97): C.append(binit(t,run(nm,s,w[0],w[1],pos=(cx,cy))[1],ok)[1])
    C=np.array(C);S=1.4826*np.median(abs(C-np.median(C,0)),0);S=np.sqrt(S**2+.3**2)
    b0,bb=stat(tb,B,S);sh=b0[3][0]+b0[3][1]*np.clip(tb-b0[1],0,None)**b0[2]
    rng=np.random.default_rng(1);ii=rng.permutation(len(C))[:12]
    nf=[stat(tb,sh+C[i],S)[1][0] for i in ii];nr=[stat(tb,sh+C[i][::-1],S)[1][0] for i in ii]
    pk=B.max();inj=.12*pk*np.exp(-.5*((tb-b0[1]-1.5)/.5)**2);ni=[stat(tb,sh+C[i]+inj,S)[1][0] for i in ii]
    print(f"{nm} s{s} nb={len(tb)} chi2={b0[0]:.0f} t0={b0[1]:.2f} n={b0[2]:.1f} max={pk:.1f} medS={np.median(S):.2f} | bump dchi2={bb[0]:.1f} t={bb[1] if len(bb)>1 else 0:.2f} w={bb[2] if len(bb)>1 else 0} A={bb[3] if len(bb)>1 else 0:.1f} | null fwd>= {sum(v>=bb[0] for v in nf)}/12 max {max(nf):.0f}; rev {sum(v>=bb[0] for v in nr)}/12 max {max(nr):.0f}; inj12% med {np.median(ni):.0f} recovered {sum(v>max(nf) for v in ni)}/12",flush=True)
    pd.DataFrame(dict(btjd=tb+1000,flux=B,sig=S,model=sh)).to_csv(f'fit_{nm}.csv',index=False)
