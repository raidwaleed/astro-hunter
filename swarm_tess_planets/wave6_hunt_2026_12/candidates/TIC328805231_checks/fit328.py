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
N=sum(len(a[2]) for a in X);res=[]
for f in(1,1.25,1.5,2,2.5,3,4):
    B=(1e9,)
    for k in(.24,.26,.28,.32,.4,.5,.7,1.):
        for b in np.arange(0,1+k,.05 if k>.3 else .07):
            for dt in(.001,.004):
                c=chi(k,b,f,dt)
                if c<B[0]:B=(c,k,round(b,2),dt)
    res.append((f,)+B);print('speed x%.2f (density x%.1f, min ecc %.2f): chi2 %.0f k %.2f b %.2f'%(f,f**3,(f*f-1)/(f*f+1),B[0],B[1],B[2]),'N',N,flush=True)
f,c,k,b,dt=min(res,key=lambda r:r[1]);pr.rp=k;pr.a=aR0*f;pr.t0=dt;pr.inc=np.degrees(np.arccos(b/pr.a))
for e,s,h,y,sd,cad in X:
    md=1-batman.TransitModel(pr,h,supersample_factor=5,exp_time=cad,max_err=2).light_curve(pr);q=md>0;a=np.sum((1-y)[q]*md[q])/np.sum(md[q]**2);print('epoch %d S%d depth/mean %.2f +- %.2f'%(e,s,a,sd/np.sqrt(np.sum(md[q]**2))),'max model depth %.3f'%md.max())
