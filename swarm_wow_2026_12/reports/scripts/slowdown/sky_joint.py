# all timing together: ZTF 2018-2025 likelihood + SkyMapper 2015 phase, for several clocks
import io,contextlib,sys,numpy as np
from scipy.optimize import minimize
from multiprocessing import Pool
src=open('/tmp/claude-0/s/692694774942/scratchpad/deep/more/final.py').read().split("print('scale 1 = average")[0]
with contextlib.redirect_stdout(io.StringIO()): exec(src)
Xo=d.t.values-T0; qo=y-co[:nC]@C; S0=s; sp=np.ptp(Xo); X15=57197.-T0; Pw=2*np.pi*Xo/Po; Y=qo/S0; w=lambda z:(z+.5)%1-.5
def old(ph):
    p=2*np.pi*ph; M=(np.array([np.cos(p),np.sin(p),np.cos(2*p),np.sin(2*p),np.cos(p-Pw),np.sin(p-Pw),np.cos(p+Pw),np.sin(p+Pw)])/S0).T; Q,R_=np.linalg.qr(M); a=Q.T@Y; r=Y-Q@a; v=np.linalg.solve(R_,a); return r@r,(np.arctan2(-v[1],-v[0])/2/np.pi)%1
def clock(v,X): return (f+v[0]/sp)*X+.5*fd*v[1]*X*X+(v[2]/6/sp**3*X**3)
ref=lambda X:f*X+.5*fd*X*X
def tot(v,obs,e): c,pm=old(clock(v,Xo)); dl=w(obs-(pm-(clock(v,X15)-ref(X15)))); return c+(dl/e)**2,dl
def run(a):
    name,free,starts,obs,e=a; best=(9e9,)
    for st in starts:
        full=lambda u:[u[free.index(i)] if i in free else dict(zip(range(3),(0,0,0)))[i] for i in range(3)]
        x0=[st[i] for i in free]; stp=[.06,.05,.3]; r=minimize(lambda u:tot(full(u),obs,e)[0],x0,method='Nelder-Mead',options=dict(xatol=1e-4,fatol=1e-3,maxiter=500,initial_simplex=[x0]+[[x0[k]+(stp[free[k]] if k==m else 0) for k in range(len(free))] for m in range(len(free))]))
        if r.fun<best[0]: v=full(r.x); best=(r.fun,v,tot(v,obs,e)[1],old(clock(v,Xo))[0])
    return name,best
if __name__=='__main__':
    o,e=(.980,.024) if len(sys.argv)<2 else (float(sys.argv[1]),float(sys.argv[2]))
    J=[('constant',[0],[(x,0,0) for x in(-.6,-.3,0,.3,.6)],o,e),('steady slowdown',[0,1],[(x,g,0) for x in(-.2,0,.2) for g in(.8,1.,1.15)],o,e),('slowdown that changes',[0,1,2],[(x,1.,k) for x in(-.3,0,.3) for k in(-2,0,2)],o,e)]
    with Pool(3) as P:
        for n_,b in P.map(run,J): print('%-22s chi2 %.1f (ZTF part %.1f, 2015 miss %+.3f cycle = %+.0f s): shift %.3f, slowdown %.2f x1e-17 Hz/s at 2022, change %.3f'%(n_,b[0],b[3],b[2],b[2]*244.2,b[1][0],b[1][1]*fd/86400**2*1e17,b[1][2]))
