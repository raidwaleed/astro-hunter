import numpy as np,batman
from lc import load_star
P,T0=18.5057065,1615.0110208;R,Ms=.407,.408
aR0=4.2083*(Ms*(P)**2)**(1/3)/R   # a/R for a circular orbit, P in days
m,g=load_star(328805231,[],'cache');X=[]
for s in g:
    x,y=s['t'],s['det'];k=np.isfinite(x)&np.isfinite(y);x,y=x[k],y[k];y=y/np.median(y) if abs(np.median(y))>.5 else y+1
    n=np.round((x-T0)/P);h=(x-T0-n*P)
    for e in np.unique(n[abs(h)<.03]):
        q=(n==e)&(abs(h)<.25);o=q&(abs(h)>.04);c=np.polyfit(h[o],y[o],1);sd=np.std(y[o]-np.polyval(c,h[o]));X.append((int(e),s['sector'],h[q],y[q]/np.polyval(c,h[q]),sd,np.median(np.diff(x))))
print('a/R circular %.1f'%aR0,'epochs',[(a[0],a[1],len(a[2]),round(a[4],4),round(a[5]*1440,1)) for a in X])
pr=batman.TransitParams();pr.per=P;pr.ecc=0;pr.w=90;pr.u=[.25,.3];pr.limb_dark='quadratic'
def chi(k,b,f,dt,per=None,scale=None):
    pr.rp=k;pr.a=aR0*f;pr.t0=dt
    pr.inc=np.degrees(np.arccos(min(b/pr.a,1)));c=0
    for i,(e,s,h,y,sd,cad) in enumerate(X):
        md=batman.TransitModel(pr,h,supersample_factor=5,exp_time=cad,max_err=2).light_curve(pr);c+=np.sum(((y-md)/sd)**2)
    return c
N=sum(len(a[2]) for a in X)
for K in((.22,.24,.26,.28),(.3,.35,.4),(.5,.7,.85,1.)):
    o=[]
    for f in(1.5,2,2.5,3,4):
        B=min((chi(k,b,f,dt),k,round(b,2)) for k in K for b in np.arange(0,1+k,.08) for dt in(.001,.0025,.004));o.append((f,)+B)
    m=min(o,key=lambda r:r[1]);print('k %.2f-%.2f (R %.0f-%.0f Earth): best chi2 %.0f at k %.2f b %.2f speed x%.1f'%(K[0],K[-1],K[0]*.407*109.1,K[-1]*.407*109.1,m[1],m[2],m[3],m[0]),flush=True)
