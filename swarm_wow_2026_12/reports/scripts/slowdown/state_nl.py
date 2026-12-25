# Could a constant clock whose pulse phase depends on brightness mimic the slowdown?
import io,contextlib,sys,numpy as np
from scipy.optimize import minimize
src=open('/tmp/claude-0/s/692694774942/scratchpad/deep/pdot.py').read().split("print('N',len(y)")[0].replace("for _ in range(4):","for _ in range(0):")
with contextlib.redirect_stdout(io.StringIO()): exec(src)
z=np.load('/tmp/claude-0/s/692694774942/scratchpad/deep/pd.npz'); f,fd=float(z['f']),float(z['fd']); s=np.load('/tmp/claude-0/s/692694774942/scratchpad/deep/s.npy')
C,A=design(f,fd); co,*_=np.linalg.lstsq((np.vstack([C,A])/s).T,y/s,rcond=None); q=y-co@np.vstack([C,A]); X=d.t.values-float(z['T0']); Po=0.15559795347; span=np.ptp(X)
w=int(sys.argv[1]); W=np.exp(-.5*((X[:,None]-X[None,:])/w)**2)/s[None,:]**2; np.fill_diagonal(W,0)      # leave each point out of its own brightness
B=(W@q)/W.sum(1); base=np.vstack([C,B[None,:]])
def pul(ph):
    p=2*np.pi*ph; o=2*np.pi*X/Po; return np.array([g(a) for a in(p,p-o,p+o,2*p) for g in(np.cos,np.sin)])
def chi(df,k,g):   # df in cycles over span, k cycles per mag, g curvature relative to best
    M=(np.vstack([base,pul((f+df/span)*X+.5*g*fd*X*X+k*B)])/s).T; Q,_=np.linalg.qr(M); r=y/s-Q@(Q.T@(y/s)); return r@r
def opt(fk,fg):
    best=(9e9,)
    for df in np.arange(-1.5,1.51,.25):
        for k in ((-3,-1.5,0,1.5,3) if fk else (0,)):
            for g in ((0,.5,1) if fg else (0,)):
                c=chi(df,k,g); 
                if c<best[0]: best=(c,df,k,g)
    S=[(best[1:])]
    def un(v): i=iter(v); return next(i),(next(i) if fk else 0.),(next(i) if fg else 0.)
    x0=[S[0][0]]+([S[0][1]] if fk else [])+([S[0][2]] if fg else [])
    r=minimize(lambda v:chi(*un(v)),x0,method='Nelder-Mead',options=dict(xatol=1e-3,fatol=1e-2,maxiter=400,initial_simplex=[x0]+[[a+(.15 if i==j else 0) for i,a in enumerate(x0)] for j in range(len(x0))])); return r.fun,*un(r.x)

# non-linear dependence on brightness: phase = k1 B + k2 B^2, constant clock
def chi2_(df,k,k2,g=0.):
    M=(np.vstack([base,B[None,:]**2,pul((f+df/span)*X+.5*g*fd*X*X+k*B+k2*B*B)])/s).T; Q,_=np.linalg.qr(M); r=y/s-Q@(Q.T@(y/s)); return r@r
def nm(fn,x0,st): return minimize(fn,x0,method='Nelder-Mead',options=dict(xatol=1e-3,fatol=1e-2,maxiter=700,initial_simplex=[x0]+[[a+(st[i] if i==j else 0) for i,a in enumerate(x0)] for j in range(len(x0))]))
r=min((nm(lambda v:chi2_(*v),[a,b,c],[.15,.3,3]) for a in(-.4,0,.4) for b in(-1.8,-.8) for c in(-8,0,8)),key=lambda r:r.fun)
t=nm(lambda v:chi2_(v[0],0,0,v[1]),[0,1],[.1,.1]); u=nm(lambda v:chi2_(v[0],v[2],v[3],v[1]),[0,1,0,0],[.1,.1,.2,2])
print('smoothing %d d: curved brightness law chi2 %.0f (k1 %.2f k2 %.1f); slowdown %.0f (x%.2f); slowdown + curved law %.0f (x%.2f)'%(w,r.fun,r.x[1],r.x[2],t.fun,t.x[1],u.fun,u.x[1]))
