import glob,numpy as np
from astropy.io import fits
def load(tic):
    R=[]
    for p in sorted(glob.glob(f'lc/{tic}_*.fits')):
        h=fits.open(p);d=h[1].data;g=(d['QUALITY']==0)&np.isfinite(d['PDCSAP_FLUX']);t=np.array(d['TIME'][g],float);f=np.array(d['PDCSAP_FLUX'][g],float);f/=np.median(f)
        # remove slow trend by 1-d bins, linear interpolation
        b=np.floor(t);u=np.unique(b);m=np.array([np.median(f[b==k]) for k in u]);c=np.array([t[b==k].mean() for k in u]);f/=np.interp(t,c,m)
        R.append((p,h[1].header.get('CROWDSAP'),t,f))
    return R
def depth(t,f,P,T0,hw):
    M=[np.ones_like(t)]
    for k in(1,2):M+=[np.cos(2*np.pi*k*(t-T0)/P),np.sin(2*np.pi*k*(t-T0)/P)]
    ph=((t-T0)/P+.5)%1-.5;w=hw/1440/P;box=lambda c:(abs((ph-c+.5)%1-.5)<w).astype(float)
    def dd(c):
        A=np.c_[np.array(M).T,-box(c)];q,_,_,_=np.linalg.lstsq(A,f,rcond=None);r=f-A@q;return q[-1],q[1:5],1.48*np.median(abs(r-np.median(r)))/np.sqrt(box(c).sum())
    return dd
for tic,P0 in((275414495,.2700687),(138440897,.2608474)):
    R=load(tic);t=np.concatenate([r[2] for r in R]);f=np.concatenate([r[3] for r in R]);g=abs(f-1)<6*1.48*np.median(abs(f-1));t,f=t[g],f[g]
    tm=t.mean();best=(0,)
    for P in np.linspace(P0-4e-6,P0+4e-6,41):   # period grid, then phase by binned dip
        ph=((t-tm)/P)%1;n=int(P*1440/4);k=(ph*n).astype(int);s=np.bincount(k,1-f,n)/np.bincount(k,minlength=n);s=np.convolve(np.r_[s[-1],s,s[0]],np.ones(3)/3,'valid')
        x=np.arange(n)/n;A=np.c_[np.ones(n),np.cos(2*np.pi*x),np.sin(2*np.pi*x),np.cos(4*np.pi*x),np.sin(4*np.pi*x)];s=s-A@np.linalg.lstsq(A,s,rcond=None)[0]
        if s.max()>best[0]:best=(s.max(),P,tm+(s.argmax()+.5)/n*P)
    _,P,T0=best;d=depth(t,f,P,T0,4);a=d(0);b=d(.5);nul=np.array([d(c)[0] for c in np.r_[np.linspace(.08,.42,18),np.linspace(.58,.92,18)]])
    print(tic,'P',round(P,7),'T0',round(T0,4),'prim',round(a[0]*1e3,2),'+-',round(a[2]*1e3,2),'sec',round(b[0]*1e3,2),'ppt; null phases sd',round(nul.std()*1e3,2),'max',round(nul.max()*1e3,2))
    for p,cr,t1,f1 in R:
        g=abs(f1-1)<.2;dd=depth(t1[g],f1[g],P,T0,4);print('  ',p,'crowd',cr,'prim %.1f sec %.1f'%(dd(0)[0]*1e3,dd(.5)[0]*1e3))
