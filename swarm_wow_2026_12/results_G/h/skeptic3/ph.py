import numpy as np, glob
from astropy.io import fits
from astropy.wcs import WCS
import warnings;warnings.filterwarnings('ignore')
def load(f,ra,dec):
    h=fits.open(f); d=h[1].data; t=d['TIME'].astype(float); F=d['FLUX'].astype(float); q=d['QUALITY']
    w=WCS(h[2].header); x,y=w.all_world2pix(ra,dec,0)
    ok=np.isfinite(t)&(q==0)&(np.nansum(F,axis=(1,2))!=0)&np.isfinite(F).all(axis=(1,2))
    return t[ok],F[ok],float(x),float(y),h
def phot(F,x,y,r=2.0,nb=0.3,xcl=None):
    ny,nx=F.shape[1:];yy,xx=np.mgrid[:ny,:nx]; m=np.hypot(xx-x,yy-y)<=r
    med=np.median(F,axis=0); far=np.hypot(xx-x,yy-y)>r+1.5
    thr=np.quantile(med[far],nb); b=far&(med<=thr)
    bg=np.median(F[:,b],axis=1)
    return F[:,m].sum(1)-m.sum()*bg,bg,F[:,m].sum(1),m,b
def binn(t,f,dt):
    i=np.floor(t/dt).astype(int);u,v,c=np.unique(i,return_inverse=True,return_counts=True)
    return np.bincount(v,t)/c,np.bincount(v,f)/c,c
