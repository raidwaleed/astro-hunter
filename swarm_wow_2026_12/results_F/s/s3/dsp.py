import numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from astropy.io import fits
from scipy.optimize import least_squares
c0=299792.458; fig,ax=plt.subplots(2,3,figsize=(17,8))
for j,(n,z,s) in enumerate((('P2447040',.03003,'52707'),('P31715',.0272,'51913'))):
    q=np.load(f'desi_{n}.npz'); t=fits.open(f'spec_{n}_{s}.fits')[1].data
    S={'SDSS':(10**t['loglam']/(1+z),t['flux'],t['ivar'])}
    w=np.concatenate([q[b+'w'] for b in 'BRZ']);f=np.concatenate([q[b+'f'] for b in 'BRZ']);iv=np.concatenate([q[b+'i'] for b in 'BRZ']); o=np.argsort(w); w=w/1.00028; S['DESI']=(w[o]/(1+z)*1.00028,f[o],iv[o])
    for nm,(l,y,i) in S.items():
        k=(i>0); l,y,i=l[k],y[k],i[k]; e=i**-.5; nn=np.median(y[(l>5600)&(l<5800)])
        for a,(lo,hi) in enumerate(((6400,6800),(4600,5100),(5250,6450))): 
            m=(l>lo)&(l<hi); ax[j,a].plot(l[m],y[m]/np.median(y[m])+(nm=='DESI')*.4,lw=.6,label=nm); ax[j,a].set_title(n); ax[j,a].legend()
        m=(l>6400)&(l<6700)&~((l>6485)&(l<6510)); x,yy,ee=l[m],y[m]/nn,e[m]/nn
        G=lambda a,c,s:a*np.exp(-.5*((x-c)/s)**2)
        def M(p): a,b,v,s,k0,k1,A,V,B=p; d=1+v/c0; return k0+k1*(x-6560)+G(a,6564.6*d,s)+G(b,6585.3*d,s)+G(b/3,6549.9*d,s)+G(A,6564.6*(1+V/c0),B/c0*6564.6)
        r0=least_squares(lambda p:(yy-M(np.r_[p,0,0,500]))/ee,[.3,.3,0,2,1,0],bounds=([0,0,-300,.7,0,-1],[50,50,300,5,99,1]))
        r=least_squares(lambda p:(yy-M(p))/ee,[.3,.3,0,2,1,0,.05,0,1200],bounds=([0,0,-300,.7,0,-1,0,-1500,600],[50,50,300,5,99,1,50,1500,4000])); p=r.x
        print(n,nm,'S/N %.0f'%np.median(yy/ee),'chi2 narrow %.0f broad %.0f n %d'%(2*r0.cost,2*r.cost,len(x)),'broad Ha EW %.2f FWHM %.0f v %.0f; narrow Ha EW %.2f NII %.2f'%(p[6]*p[8]/c0*6564.6*2.507/p[4],2.355*p[8],p[7],p[0]*p[3]*2.507/p[4],p[1]*p[3]*2.507/p[4]))
        for nm2,c in (('Hb',4862.7),('OIII5007',5008.2),('HeII4686',4687),('FeVII5721',5722.3),('FeVII6087',6088.7),('FeX6375',6376.3),('FeXIV5303',5304.3),('OI6300',6302)):
            i1=abs(l-c)<8; o1=(abs(l-c)>12)&(abs(l-c)<45); 
            if i1.sum()<3: continue
            pc=np.polyfit(l[o1]-c,y[o1],1); cc=np.polyval(pc,l[i1]-c); sc=np.std(y[o1]-np.polyval(pc,l[o1]-c)); dl=np.gradient(l)[i1]; print('  ',nm2,'%.2f+-%.2f'%(((y[i1]/cc-1)*dl).sum(),sc/cc.mean()*dl.mean()*i1.sum()**.5*1.5),end=';')
        print()
plt.tight_layout(); plt.savefig('dsp.png',dpi=55)
