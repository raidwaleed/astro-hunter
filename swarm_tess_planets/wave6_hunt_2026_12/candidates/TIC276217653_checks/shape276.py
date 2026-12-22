"""Flat-bottomed (planet) against V-shaped (grazing or blended eclipse), and individual-sector fits at fixed ephemeris."""
import numpy as np,measure as M,batman
from lc import load_star
from scipy.optimize import minimize
P,T0,D=3.233186,1.5923,.0583
m,g=load_star(276217653,[],'cache');c=M.clean_masked(g,'det',P,T0,D);red=max(1,M.measure(g,P,T0,D)['red'])
t,r,e=(np.concatenate([x[k] for x in c]) for k in(1,2,3));e=e*red;x=M.phase_d(t,P,T0);k=abs(x)<.17;x,r,e=x[k],r[k],e[k]
def chi(y):
    A=np.sum((r-y)/e**2)/np.sum(1/e**2);return np.sum(((r-y-A)/e)**2)
def trap(q):
    d,w,f,s=q
    if not(0<w<.16 and 0<=f<=1):return 1e12
    h=abs(x-s);y=np.clip((w/2-h)/max(w/2*(1-f),1e-4),0,1);return chi(-d*y)
R={}
for n,f0 in(('V',0.),('free',.5),('box',.98)):
    b=min((minimize((lambda q:trap([q[0],q[1],f0,q[2]])) if n!='free' else trap,[5e-3,w,0.] if n!='free' else [5e-3,w,f0,0.],method='Nelder-Mead',options=dict(xatol=1e-6,fatol=1e-3,maxiter=6000)) for w in(.05,.06,.075,.09)),key=lambda z:z.fun);R[n]=b.fun;print(n,'chi2 %.1f'%b.fun,b.x.round(5))
print('none chi2 %.1f of %d'%(chi(0*x),len(x)));print('V minus free',round(R['V']-R['free'],2),'V minus box',round(R['V']-R['box'],2))
