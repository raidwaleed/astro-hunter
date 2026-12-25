import numpy as np,glob,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from astropy.io import fits
Z={'P2447040':.03002,'P2455498':.02983,'P31715':.02719}
fs=sorted(glob.glob('spec_P*.fits')); fig,ax=plt.subplots(len(fs),2,figsize=(16,3*len(fs)))
from scipy.optimize import curve_fit
for j,f in enumerate(fs):
    n=f.split('_')[1]; h=fits.open(f); t=h[1].data; l=10**t['loglam']/(1+Z[n]); y=t['flux']; m=t['model']; e=np.where(t['ivar']>0,1/np.sqrt(np.maximum(t['ivar'],1e-9)),1e3); zz=Z[n]
    ax[j,0].plot(l,y,lw=.6); ax[j,0].set_title(f); w=(l>6400)&(l<6800); ax[j,1].plot(l[w],y[w],lw=.8)
    # Ha+NII fit narrow only vs + broad
    w=(l>6420)&(l<6700); x,yy,ee=l[w],y[w],e[w]; G=lambda x,a,c,s:a*np.exp(-.5*((x-c)/s)**2); c0=299792.458
    def nar(x,a,b,v,s,k0,k1): 
        d=v/c0;return k0+k1*(x-6560)+G(x,a,6564.6*(1+d),s)+G(x,b,6585.3*(1+d),s*1.003)+G(x,b/3,6549.9*(1+d),s)
    def br(x,a,b,v,s,k0,k1,A,V,S): return nar(x,a,b,v,s,k0,k1)+G(x,A,6564.6*(1+V/c0),S)
    k=np.median(yy)
    p,_=curve_fit(nar,x,yy,[10,8,0,2.3,k,0],sigma=ee,maxfev=20000); c1=(((yy-nar(x,*p))/ee)**2).sum()
    try:
        q,C=curve_fit(br,x,yy,[8,6,0,2.3,k,0,4,0,25],sigma=ee,maxfev=40000); c2=(((yy-br(x,*q))/ee)**2).sum(); print(f,'narrow chi2 %.0f broad chi2 %.0f dof %d; Ha n %.1f NII %.1f sig %.2fA; broad amp %.2f+-%.2f FWHM %.0f km/s v %.0f'%(c1,c2,w.sum(),q[0],q[1],q[3],q[6],C[6,6]**.5,2.355*abs(q[8])/6564.6*c0,q[7]))
    except Exception as x: print(f,x)
    for nm,c in (('HeII4686',4687),('FeVII6087',6088.7),('FeX6375',6376.3),('FeXIV5303',5304.3),('OIII5007',5008.2)):
        i=abs(l-c)<12; o=(abs(l-c)>18)&(abs(l-c)<50); dl=np.gradient(l)[i]; r=y-m; print('   ',nm,'EW',round(float(((y[i]/np.median(y[o])-1)*dl).sum()),2),'A +-',round(float(np.sqrt(((e[i]/np.median(y[o])*dl)**2).sum())),2),end=';')
    print()
plt.tight_layout(); plt.savefig('spec.png',dpi=55)
