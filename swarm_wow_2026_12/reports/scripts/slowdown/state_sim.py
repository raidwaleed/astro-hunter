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

# simulate a constant clock whose phase follows brightness; how often does the slowdown fit better by as much as observed?
seed=int(sys.argv[2]); n=int(sys.argv[3])
def quick(yy):
    ys=yy/s
    def ch(df,k,g):
        M=(np.vstack([base,pul((f+df/span)*X+.5*g*fd*X*X+k*B)])/s).T; Q,_=np.linalg.qr(M); r=ys-Q@(Q.T@ys); return r@r
    o=lambda fn,x0,st: minimize(fn,x0,method='Nelder-Mead',options=dict(xatol=3e-3,fatol=.05,maxiter=160,initial_simplex=[x0]+[[a+(st[i] if i==j else 0) for i,a in enumerate(x0)] for j in range(len(x0))]))
    a=min((o(lambda v:ch(v[0],v[1],0),[x,-1.8],[.1,.2]) for x in(b0[0],)),key=lambda r:r.fun); c=min((o(lambda v:ch(v[0],0,v[1]),[x,.9],[.1,.15]) for x in(-.2,.2)),key=lambda r:r.fun); return a.fun-c.fun
v=opt(1,0); b0=(v[1],v[2]); P=np.vstack([base,pul((f+v[1]/span)*X+v[2]*B)]); c_,*_=np.linalg.lstsq((P/s).T,y/s,rcond=None); m=c_@P
rng=np.random.default_rng(seed); D=[quick(m+s*rng.standard_normal(len(y))) for _ in range(n)]; print('w',w,'observed',round(quick(y),1),'simulated',np.round(sorted(D),0).astype(int).tolist())
