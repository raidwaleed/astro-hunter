# predictions for SkyMapper 2015, from the ZTF 2018-2025 data only; bootstrap for the errors
import io,contextlib,sys,numpy as np
from multiprocessing import Pool
src=open('/tmp/claude-0/s/692694774942/scratchpad/deep/more/final.py').read().split("print('scale 1 = average")[0]
with contextlib.redirect_stdout(io.StringIO()): exec(src)
Xo=d.t.values-T0; qo=y-co[:nC]@C; S0=s; sp=np.ptp(Xo); X15=57200.-T0; Pw=2*np.pi*Xo/Po
def bas(f_,fd_,ix): p=2*np.pi*(f_*Xo[ix]+.5*fd_*Xo[ix]**2); return np.array([np.cos(p),np.sin(p),np.cos(2*p),np.sin(2*p),np.cos(p-Pw[ix]),np.sin(p-Pw[ix]),np.cos(p+Pw[ix]),np.sin(p+Pw[ix])])
from scipy.optimize import minimize
def one(a):
    seed,kd=a; ix=np.arange(len(Xo)) if seed==0 else np.random.default_rng(seed).choice(len(Xo),len(Xo)); Y=qo[ix]/S0[ix]
    def c(v):
        M=(bas(f+v[0]/sp,fd*(v[1] if kd else 0),ix)/S0[ix]).T; Q,_=np.linalg.qr(M); r=Y-Q@(Q.T@Y); return r@r
    b=min((minimize(c,[x0]+([1.] if kd else []),method='Nelder-Mead',options=dict(xatol=1e-4,fatol=1e-3,maxiter=150,initial_simplex=[[x0]+([1.] if kd else []),[x0+.05]+([1.] if kd else [])]+([[x0,1.06]] if kd else []))) for x0 in((0.,) if kd else(-.5,0,.5))),key=lambda r:r.fun)
    f_,fd_=f+b.x[0]/sp,fd*(b.x[1] if kd else 0); M=(bas(f_,fd_,ix)/S0[ix]).T; v=np.linalg.lstsq(M,Y,rcond=None)[0]; pm=(np.arctan2(-v[1],-v[0])/2/np.pi)%1
    # phase of maximum in 2015 measured on the fixed reference clock (f,fd)
    return (pm+(f-f_)*X15+.5*(fd-fd_)*X15**2)%1,b.fun
if __name__=='__main__':
    w=lambda z:(z+.5)%1-.5
    with Pool(4) as P:
        for kd,n_ in((1,48),(0,24)):
            R=P.map(one,[(i,kd) for i in range(n_+1)]); p0=R[0][0]; e_=np.array([w(r[0]-p0) for r in R[1:]]); print('%s: maximum of the 244 s tone at phase %.3f on the fixed reference clock, bootstrap error %.3f (68%% range %.3f)'%('SLOWDOWN' if kd else 'CONSTANT PERIOD',p0,e_.std(),np.diff(np.percentile(e_,[16,84]))[0]/2))
