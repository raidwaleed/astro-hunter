import numpy as np, ctypes, json, os, rebound
from scipy.integrate._ivp import dop853_coefficients as D
H=os.path.dirname(os.path.abspath(__file__))
GMS=2.9591220828411956e-04
# Sun(+Mercury), Venus, EMB, Mars, Jup, Sat, Ura, Nep : DE440 mass ratios
ms=np.array([1+1/6023657.33,1/408523.719,1/332946.0487+1/27068703.24,1/3098703.59,1/1047.348625,1/3497.9018,1/22902.951,1/19412.26])
GM=GMS*ms; GMT=GM.sum()
T0=2451545.-550*365.25; DT=2.0
def table():
    f=H+'/planets.npy'
    if os.path.exists(f): return np.load(f)
    S=np.array([[float(x) for x in l.split(',')[2:8]] for l in open(H+'/planets.txt')])
    s0=np.vstack([S[0],S[2:]]); s0[0]=(S[0]*1+S[1]/6023657.33)/ms[0]
    com=(s0*ms[:,None]).sum(0)/ms.sum(); s0=s0-com
    N=int((2500000-T0)/DT)+2; tab=np.zeros((N,8,6)); tt=T0+DT*np.arange(N)
    for idx in [np.where(tt>=2451545)[0],np.where(tt<2451545)[0][::-1]]:
        sim=rebound.Simulation(); sim.G=GMS
        for i in range(8): sim.add(m=ms[i],x=s0[i,0],y=s0[i,1],z=s0[i,2],vx=s0[i,3],vy=s0[i,4],vz=s0[i,5])
        sim.t=2451545.; sim.integrator='ias15'; sim.dt=1. if tt[idx[1]]>tt[idx[0]] else -1.
        for k in idx:
            sim.integrate(tt[k]); 
            for i in range(8):
                p=sim.particles[i]; tab[k,i]=[p.x,p.y,p.z,p.vx,p.vy,p.vz]
    np.save(f,tab); return tab
TAB=np.ascontiguousarray(table()); L=ctypes.CDLL(H+'/libinteg.so'); dp=ctypes.POINTER(ctypes.c_double)
def P(a): return a.ctypes.data_as(dp)
_A=np.ascontiguousarray(D.A[:12,:12]);_B=np.array(D.B);_C=np.array(D.C[:12]);_E5=np.array(D.E5);_E3=np.array(D.E3)
L.setup.argtypes=[dp,ctypes.c_long,ctypes.c_double,ctypes.c_double]+[dp]*6
L.setup(P(TAB),len(TAB),T0,DT,P(GM),P(_A),P(_B),P(_C),P(_E5),P(_E3))
L.run.restype=ctypes.c_double
L.run.argtypes=[dp]+[ctypes.c_double]*4+[dp,dp,ctypes.c_long,ctypes.c_double,ctypes.c_double,dp,ctypes.c_double,ctypes.c_int]
def kep(e,q,dt,mu=GMS):
    "in-plane x,y,vx,vy from perihelion state, universal variables"
    v=np.sqrt(mu*(1+e)/q); al=(1-e)/q
    def st(z):
        if abs(z)<1e-3: return (1/6-z/120+z*z/5040-z**3/362880, .5-z/24+z*z/720-z**3/40320)
        if z>0: s=np.sqrt(z); return ((s-np.sin(s))/s**3,(1-np.cos(s))/z)
        s=np.sqrt(-z); return ((np.sinh(s)-s)/s**3,(np.cosh(s)-1)/-z)
    sm=np.sqrt(mu); F=lambda x:(lambda S,C:(1-al*q)*x**3*S+q*x)(*st(al*x*x))-sm*dt
    sg=1 if dt>=0 else -1; hi=sg*1.
    while sg*F(hi)<0: hi*=2
    from scipy.optimize import brentq
    x=brentq(F,0,hi,xtol=1e-14,rtol=1e-15) if dt!=0 else 0.
    S,C=st(al*x*x); f=1-x*x/q*C; g=dt-x**3*S/sm; X,Y=f*q,g*v; r=np.hypot(X,Y)
    fd=sm/(r*q)*x*(al*x*x*S-1); gd=1-x*x/r*C
    return X,Y,fd*q,gd*v
def state(el,ep):
    e,q,tp,om,w,i=el; x,y,vx,vy=kep(e,q,ep-tp); O,W,I=np.radians([om,w,i])
    cO,sO,cw,sw,ci,si=np.cos(O),np.sin(O),np.cos(W),np.sin(W),np.cos(I),np.sin(I)
    Pv=np.array([cO*cw-sO*sw*ci,sO*cw+cO*sw*ci,sw*si]);Q=np.array([-cO*sw-sO*cw*ci,-sO*sw+cO*cw*ci,cw*si])
    return np.r_[x*Pv+y*Q,vx*Pv+vy*Q]
def sun(ep):
    k=int(np.floor((ep-T0)/DT)); p=TAB[k,0];r=TAB[k+1,0]; s=(ep-T0)/DT-k
    h=lambda s:np.array([2*s**3-3*s*s+1,(s**3-2*s*s+s)*DT,-2*s**3+3*s*s,(s**3-s*s)*DT]); d=lambda s:np.array([(6*s*s-6*s)/DT,3*s*s-4*s+1,(-6*s*s+6*s)/DT,3*s*s-2*s])
    return np.r_[h(s)@np.array([p[:3],p[3:],r[:3],r[3:]]),d(s)@np.array([p[:3],p[3:],r[:3],r[3:]])]
def invA(y): return 2/np.linalg.norm(y[:3])-(y[3:]@y[3:])/GMT
def go(el,ep,ng,rtab=None,dir=-1,rmax=250.,tol=1e-11,mind=False,tstop=None):
    y=state(el,ep)+sun(ep); return goy(y,ep,ng,rtab,dir,rmax,tol,mind,tstop)
def goy(y,ep,ng,rtab=None,dir=-1,rmax=250.,tol=1e-11,mind=False,tstop=None):
    y=np.array(y,float); ng=np.array(ng,float); md=np.zeros(8)
    if rtab is None: a=(None,0,0.,1.)
    else: a=(P(rtab[0]),len(rtab[0]),rtab[1],rtab[2])
    t=L.run(P(y),ep,float(dir),rmax,tol,P(ng),*a,P(md) if mind else None,tstop or 0.,0 if tstop is None else 1)
    return (y,t,md) if mind else (y,t)
G0=0.1112620426
LAB={'e':0,'q':1,'tp':2,'node':3,'peri':4,'i':5}
def load(f):
    j=json.load(open(f)); o=j['orbit']; c=o.get('covariance'); ngd=dict(A1=0.,A2=0.,A3=0.,ALN=G0,NK=4.6142,NM=2.15,NN=5.093,R0=2.808,DT=0.)
    for m in o.get('model_pars',[]):
        if m['name'] in ngd: ngd[m['name']]=float(m['value'])
        elif m['name'] not in('AMRAT',) : ngd.setdefault('other',[]).append(m['name'])
    if c is None or 'data' not in c and 'elements' not in c: src=o; lab=None;C=None
    else:
        src=c if 'elements' in c else o; lab=c['labels']; C=np.array(c['data'],float)
    E={x['name']:float(x['value']) for x in src['elements'] if x['value'] is not None}
    ep=float(src['epoch']); el=np.array([E['e'],E['q'],E['tp'],E['om'],E['w'],E['i']])
    return dict(name=j['object']['fullname'],el=el,ep=ep,ng=ngd,lab=lab,C=C,o=o)
K=['A1','A2','A3','ALN','NK','NM','NN','R0','DT']
def clones(d,n,rng):
    out=[]; C=d['C']; lab=d['lab']
    nm=[{'om':'node','w':'peri','peri':'peri','node':'node'}.get(l,l) for l in lab]
    s=np.sqrt(np.diag(C)); s=np.where(s>0,s,1); R=C/np.outer(s,s); w,V=np.linalg.eigh((R+R.T)/2); w=np.clip(w,0,None); M=V*np.sqrt(w)
    for z in rng.standard_normal((n,len(s))):
        dx=(M@z)*s; el=d['el'].copy(); ng=dict(d['ng'])
        for l,v in zip(nm,dx):
            if l in LAB: el[LAB[l]]+=v
            elif l in ng: ng[l]+=v
        out.append((el,ng))
    return out
def rtab(d):
    if d['ng']['DT']==0: return None
    t0=d['el'][2]-4000; return (np.array([np.hypot(*kep(d['el'][0],d['el'][1],t-d['el'][2])[:2]) for t in t0+np.arange(0,8001,2.)]),t0,2.)
