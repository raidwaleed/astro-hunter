# the half-period tone as a separate clock: slowdown from it alone, 2018-2025 and 2018-2026
import io,contextlib,sys,json,numpy as np
from multiprocessing import Pool
src=open('/tmp/claude-0/s/692694774942/scratchpad/deep/more/final.py').read().split("print('scale 1 = average")[0]
with contextlib.redirect_stdout(io.StringIO()): exec(src)
Xo=d.t.values-T0; qo=y-co[:nC]@C                       # old: orbit and levels removed
def tone(X,Y,S,h,f_,fd_,extra=None):
    p=2*np.pi*h*(f_*X+.5*fd_*X*X); M=np.vstack([np.cos(p),np.sin(p)]+([extra] if extra is not None else []))/S; N_=M@M.T; b=np.linalg.solve(N_,M@(Y/S)); r=Y/S-b@M; return r@r,b,np.linalg.inv(N_)
v,V,c,_=fit(none,keep,ss); nB=[]; Xn=tt[keep]; Sn=ss[keep]
fl=n.flt.values[keep]; Mn=B[:,keep]                     # new: same level/orbit terms as fit()
def newres(): Q=(Mn/Sn).T; k_,*_=np.linalg.lstsq(Q,yy_/Sn,rcond=None); return yy_-k_@Mn
import inspect
yy_=r[keep]; qn=newres(); so=np.hypot(s,.17)
def scan(a):
    h,new,seed=a; X,Y,S=(np.r_[Xo,Xn],np.r_[qo,qn],np.r_[so,Sn]) if new else (Xo,qo,so)
    if seed: ix=np.random.default_rng(seed).choice(len(X),len(X)); X,Y,S=X[ix],Y[ix],S[ix]
    b=(9e9,); sp=np.ptp(Xo)
    for g in np.arange(-10,2.01,.25 if not seed else .5):
        fd_=g*1e-17*86400**2
        for k_ in np.arange(-.8,.801,.04 if not seed else .05):
            c=tone(X,Y,S,h,f+k_/sp,fd_)[0]
            if c<b[0]: b=(c,k_,g)
    c1=min(tone(X,Y,S,h,f+k_/sp,0)[0] for k_ in np.arange(-1.5,1.5,.03)); return b[2],c1-b[0],b[1]
if __name__=='__main__':
    J=[(h,nw,i) for h in(1,2) for nw in(0,1) for i in range(0,17)]
    with Pool(4) as P: R=dict(zip(J,P.map(scan,J,chunksize=2)))
    for h in(1,2):
        for nw in(0,1): a=np.array([R[(h,nw,i)][0] for i in range(1,17)]); print('%s, %s: slowdown %.2f +- %.2f x1e-17 Hz/s, improvement over constant %.0f'%({1:'main tone 244 s',2:'half-period tone 122 s'}[h],'2018-2026' if nw else '2018-2025',R[(h,nw,0)][0],a.std(),R[(h,nw,0)][1]))
