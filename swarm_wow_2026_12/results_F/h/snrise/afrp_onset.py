from bump import *
from scipy.optimize import least_squares
nm,s='SN2026afrp',109
def go(F,t,chi,S0,win,mask=None):
    ok=(t>win[0])&(t<win[1])&(chi<8*np.median(chi[(t>3325)&(t<3329)]))
    if mask is not None: ok&=mask
    tb,B=binit(t,F,ok);S=np.interp(tb,*S0)
    res=[]
    for t0 in np.arange(3327,3332,.1):
        x=min(((lambda A:(((B-A@np.linalg.lstsq(A/S[:,None],B/S,rcond=None)[0])/S)**2).sum())(np.c_[np.ones_like(tb),np.clip(tb-t0,0,None)**n]),n) for n in np.arange(.5,3,.1));res.append((x[0],t0,x[1]))
    r=np.array(res);i=r[:,0].argmin();rc=max(1,r[i,0]/(len(tb)-4));g=r[r[:,0]<r[i,0]+rc];return f'n={len(tb)} chi2={r[i,0]:.0f} t0={r[i,1]:.1f} [{g[:,1].min():.1f},{g[:,1].max():.1f}] idx={r[i,2]:.1f}'
d=pd.read_csv('fit_SN2026afrp.csv');S0=(d.btjd-1000,d.sig)
for K,rad,o,sig in [(0,5,1,.8),(0,7,2,.8),(3,7,2,.8),(3,6,2,.65),(6,8,2,1.)]:
    t,F,chi,g,*_=run(nm,s,3325,3329,K=K,rad=rad,order=o,sig=sig)
    print(K,rad,o,sig,'| all to 3336:',go(F,t,chi,S0,(3323,3336)),'| excluding 3330.3-3332 (pointing excursion):',go(F,t,chi,S0,(3323,3336),(t<3330.3)|(t>3332)))
    print('   flux 6h',[(q,round(float(np.median(F[(t>q)&(t<=q+.5)])),1)) for q in np.arange(3328,3333,.5)])
