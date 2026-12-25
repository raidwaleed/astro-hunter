import numpy as np,glob
from astropy.io import fits
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
fs=glob.glob('spoc/*0233190203*lc.fits')
fig,ax=plt.subplots(5,3,figsize=(16,13))
for k,(s,t0) in enumerate(((15,1722.669),(41,2431.76),(47,2605.62),(76,3380.49),(15,1722.669))):
    F=[f for f in fs if f's{s:04d}' in f or f'-s{s:04d}' in f]
    f=sorted(F,key=lambda f:'tess-spoc' in f)[-1 if k==4 else 0]
    with fits.open(f) as h:
        d=h[1].data;t=d['TIME'];q=d['QUALITY'];m=np.abs(t-t0)<1
        for j,c in enumerate(('SAP_FLUX','PDCSAP_FLUX','SAP_BKG')):
            y=np.asarray(d[c],float);b=np.isfinite(y)&m
            a=ax[k,j];n=max(1,int(round(10/1440/np.nanmedian(np.diff(t)))))
            Y=y[b];T=t[b];Q=q[b];L=len(T)//n*n
            if L:
                Yb=Y[:L].reshape(-1,n).mean(1);Tb=T[:L].reshape(-1,n).mean(1);Qb=(Q[:L].reshape(-1,n)>0).any(1)
                a.plot(Tb,Yb,'k.-',ms=4,lw=.4);a.plot(Tb[Qb],Yb[Qb],'r.',ms=5)
            a.set_title(f'S{s} {c} {"FFI" if "tess-spoc" in f else "2min"} red=flagged',fontsize=8)
            if j==0: print(s,f[-50:],'good',int((q[m]==0).sum()),'of',int(m.sum()),'flags',np.unique(q[m])[:12],'crowd',h[1].header.get('CROWDSAP'))
plt.tight_layout();plt.savefig('p5.png',dpi=58)
