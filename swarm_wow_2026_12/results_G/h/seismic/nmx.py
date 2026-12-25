import sys,numpy as np,pandas as pd
from ps import *; from dpi import meas_dnu
from scipy.optimize import minimize
a=pd.read_pickle('master.pkl').drop_duplicates('KIC').set_index('KIC')
def fit(f,p,nm0):
    b=max(1,int(len(f)/600)); n=len(f)//b*b; F=f[:n].reshape(-1,b).mean(1);P=p[:n].reshape(-1,b).mean(1)
    fN=283.2; sc=lambda x:np.sinc(x/2/fN)**2
    def mod(q):
        A1,b1,A2,b2,W,H,nm,s=q; e=np.exp
        return e(W)+sc(F)*(e(A1)/(1+(F/e(b1))**4)+e(A2)/(1+(F/e(b2))**4)+e(H)*e(-.5*((F-e(nm))/e(s))**2))
    def L(q):
        if not(.6<np.exp(q[6])/nm0<1.6 and .05<np.exp(q[7])/nm0<.3): return 1e12
        M=mod(q); return b*np.sum(np.log(M)+P/M)
    lo=np.median(P[(F>nm0*.25)&(F<nm0*.5)]); 
    x0=[np.log(lo*2),np.log(nm0*.3),np.log(lo*.7),np.log(nm0*.95),np.log(np.median(P[-20:])),np.log(np.median(P[abs(F-nm0)<.1*nm0])*.6),np.log(nm0),np.log(.12*nm0)]
    r=minimize(L,x0,method='Nelder-Mead',options=dict(maxiter=9000,maxfev=9000,adaptive=True,xatol=1e-4,fatol=1e-2)); r=minimize(L,r.x,method='Nelder-Mead',options=dict(maxiter=9000,maxfev=9000,adaptive=True))
    return np.exp(r.x[6]),np.exp(r.x[7])
for k in map(int,sys.argv[1:]):
    r=a.loc[k]; nm=r.Numax if r.Numax==r.Numax else r.lNu; t,y=load(k,win=2.5 if nm>60 else 12); d0=r.DNu if r.DNu==r.DNu else r.yDn
    res=[]
    for tt,yy in ((t,y),(t[:len(t)//2],y[:len(t)//2]),(t[len(t)//2:],y[len(t)//2:])):
        f,p=psd(tt,yy,max(1.,nm*.12),min(282,nm*4),os=2); x,s=fit(f,p,nm); D,ac=meas_dnu(f,p,x,d0); res.append((x,D))
    (n,D),h1,h2=res
    M=(n/3076)**3*(D/135.146)**-4*(r.Teff/5772)**1.5
    print(k,r.EvolSt,'numax %.2f (halves %.2f %.2f) cat APK3 %.2f'%(n,h1[0],h2[0],r.Numax),'Dnu %.3f (%.3f %.3f) cat %.3f'%(D,h1[1],h2[1],d0),'Mraw %.2f  catM %.2f'%(M,r.Mass),'M/cat %.3f'%(M/r.Mass),flush=True)
