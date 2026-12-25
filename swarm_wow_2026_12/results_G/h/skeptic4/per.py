import numpy as np
from scipy.optimize import brentq
t=np.array([60621.288766,60621.302122,60622.219003,60622.233187])+450/86400
v=np.array([-118,-128,281,300.]);s=np.full(4,45.)   # conservative
G=6.674e-11;Ms=1.989e30
def m2min(K,P,m1):
    f=P*86400*(K*1e3)**3/(2*np.pi*G)/Ms
    return brentq(lambda m:m**3/(m1+m)**2-f,1e-5,1e7)
P=np.exp(np.linspace(np.log(.03),np.log(30),30000))
g=np.linspace(-120,120,25)  # systemic prior
best=[]
for p in P:
    a=2*np.pi*t/p;A=np.vstack([np.cos(a),np.sin(a)]).T/s[:,None];k=1e9
    # smallest K allowed with chi2<~4 scanning ridge
    for g0 in(-60,0,60,85):
        y=(v-g0)/s
        for lam in(0,.05,.2,1,3):
            x=np.linalg.solve(A.T@A+lam*np.eye(2)*.2,A.T@y);c=((A@x-y)**2).sum()
            if c<4:k=min(k,np.hypot(*x))
    best.append(k)
best=np.array(best);ok=best<1e8
for m1 in(.3,.4):
    M=np.array([m2min(k,p,m1) if o else 99 for k,p,o in zip(best,P,ok)])
    print('M1',m1,'minK',best[ok].min().round(),'longest P with M2min<1.4:',P[M<1.4].max().round(2),' <0.7:',P[M<.7].max().round(2))
    for p0 in(.05,.1,.25,.5,1,2,3):
        i=(abs(P/p0-1)<.12)&ok;print('  P~',p0,'min M2',M[i].min().round(2) if i.any() else None,'K',best[i].min().round() if i.any() else None)
print('200-K floor: M2 for K=200:',[(p,round(m2min(200,p,.35),2)) for p in(.05,.1,.2,.5,1,2,3)])
