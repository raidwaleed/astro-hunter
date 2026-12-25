import numpy as np,batman
from scipy.optimize import least_squares
z=np.load('eph_38125059.npz');t,f,s,P,t0=(z[k] for k in('t','f','s','P','t0'));P=float(P);t0=float(t0)
n0=np.round((3700-t0)/P);t0=t0+n0*P
ph=lambda t,P,T:(t-T+P/2)%P-P/2
m=abs(ph(t,P,t0))<.3;t,f,s=t[m],f[m],s[m];sig=1.48*np.median(abs(f))
def mod(p,R=1.68,M=1.15):
    dP,dT,rp,b,off,ld=p;PP=P+dP*1e-3;a=4.208*(M*PP**2)**(1/3)/R;q=batman.TransitParams();q.t0=0;q.per=PP;q.rp=abs(rp);q.a=a;q.inc=np.degrees(np.arccos(min(abs(b)/a,1)));q.ecc=0;q.w=90;q.u=[.25,.25];q.limb_dark='quadratic'
    x=ph(t,PP,t0+dT);return batman.TransitModel(q,x,supersample_factor=3,exp_time=10/1440).light_curve(q)-1+off
for nm,R,M in(('primary',1.68,1.15),('companion star, R=.45 M=.45, diluted',.45,.45)):
    dil=1 if R>1 else .018
    best=None
    for b in(.1,.6,.9,.97):
        g=lambda p:np.arctan((f-(dil*(mod(p,R,M)-p[4])+p[4]))/sig/3)*3
        r=least_squares(g,[0,0,.025 if dil==1 else .2,b,0,0],x_scale=[.1,.01,.01,.1,1e-5,1],bounds=([-3,-.1,0,0,-.01,-1],[3,.1,1.5,2,.01,1]))
        if best is None or r.cost<best.cost: best=r
    J=np.linalg.pinv(best.jac.T@best.jac);e=np.sqrt(np.diag(J));p=best.x
    print(nm,'chi2',round(2*best.cost,1),len(t),'P',P+p[0]*1e-3,'+-',e[0]*1e-3,'T0',t0+p[1],e[1],'rp/Rs',p[2],e[2],'Rp Re',p[2]*R*109.1,'b',p[3],e[3])
x=ph(t,P,t0);n=np.round((t-t0)/P);
for k in(0,1): m=(n%2==k)&(abs(x)<.03);o=(n%2==k)&(abs(x)>.08);print('odd' if k else 'even',round((f[o].mean()-f[m].mean())*1e6),round(f[m].std()/m.sum()**.5*1e6))
