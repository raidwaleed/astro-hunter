import numpy as np
from scipy.interpolate import RegularGridInterpolator as I
rows=[l.split() for l in open('tess/Table_DA')][2:]
N=[r for r in rows if len(r)>40]
hd='Teff logg M Mbol BC U B V R I J H Ks Yu Ju Hu Ku W1 W2 W3 W4 S36 S45 S58 S80 u g r i z gP rP iP zP yP G2 BP2 RP2 G3 BP3 RP3 FUV NUV us vs gs rs is zs Age'.split()
print(len(hd),len(N[0]));D=np.array([[float(x) for x in r[:49]] for r in N if len(r)>=49 and r[0][0].isdigit()])
T=np.unique(D[:,0]);g=np.unique(D[:,1]);print(len(T),g)
F={}
for k,n in enumerate(hd[:49]):
    a=np.full((len(T),len(g)),np.nan)
    a[np.searchsorted(T,D[:,0]),np.searchsorted(g,D[:,1])]=D[:,k];F[n]=I((T,g),a)
# A/E(B-V)
R=dict(FUV=8.0,NUV=7.9,u=4.24,g=3.30,r=2.29,i=1.70,z=1.26,gP=3.17,rP=2.27,iP=1.68,zP=1.32,yP=1.09,G3=2.5,BP3=3.1,RP3=1.7)
ST={'A':(1.907,.111,.0066,dict(FUV=(18.704,.1),NUV=(18.807,.08),g=(18.771,.03),r=(19.108,.03),i=(19.391,.03),z=(19.637,.03),G3=(18.896,.03),BP3=(18.877,.03),RP3=(19.031,.03))),
'B1':(1.463,.045,.0336,dict(FUV=(15.988,.1),NUV=(16.465,.08),gP=(17.345,.05))),
'B2':(1.038,.083,.0393,dict(FUV=(16.583,.1),NUV=(17.028,.08),u=(17.652,.05),g=(17.911,.05)))}
TT=np.linspace(8000,100000,1841);GG=np.linspace(7,9,161);X=np.stack(np.meshgrid(TT,GG,indexing='ij'),-1)
for n,(px,e,ebv,m) in ST.items():
    c0=0;pl=np.linspace(max(px-4*e,.2),px+4*e,41);best=np.full(X.shape[:2],1e9);
    Mm={k:F[k](X) for k in m}
    for p in pl:
        mu=5*np.log10(100/p);c=((p-px)/e)**2+sum(((v[0]-R[k]*ebv-mu-Mm[k])/v[1])**2 for k,v in m.items());best=np.fmin(best,c)
    i=np.unravel_index(np.nanargmin(best),best.shape);ok=best<best[i]+1;ok2=best<best[i]+4;M=F['M'](X)
    print(n,'chi2',best[i].round(1),'nb',len(m),'Teff',TT[i[0]],TT[ok.any(1)][[0,-1]],'logg',GG[i[1]].round(2),GG[ok.any(0)][[0,-1]],'M',M[i].round(3),'1s',np.nanmin(M[ok]).round(3),np.nanmax(M[ok]).round(3),'2s',np.nanmin(M[ok2]).round(3),np.nanmax(M[ok2]).round(3))
    mu=5*np.log10(100/px);P=X[i]
    print('   pred WD:',{k:round(float(F[k](P)[0]+mu+R.get(k,0)*ebv),2) for k in('gP','rP','iP','zP','yP','J','Ks','W1')})
