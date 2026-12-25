import numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as p
from astropy.io import fits; from astropy.wcs import WCS; from astropy.wcs.utils import proj_plane_pixel_scales as pp
from scipy.optimize import curve_fit; from scipy.ndimage import maximum_filter
ra,de=224.60141,-37.50304
def G(X,A,x0,y0,sx,sy,t,b): 
    x,y=X; u=(x-x0)*np.cos(t)+(y-y0)*np.sin(t); v=-(x-x0)*np.sin(t)+(y-y0)*np.cos(t); return A*np.exp(-u**2/2/sx**2-v**2/2/sy**2)+b
def fit(a,x,y,px,beam):
    r=int(beam*1.1/px); y0,x0=int(round(y)),int(round(x)); s=np.s_[max(0,y0-r):y0+r+1,max(0,x0-r):x0+r+1]; yy,xx=np.indices(a.shape); q=a[s]
    P,C=curve_fit(G,(xx[s].ravel(),yy[s].ravel()),q.ravel(),p0=[np.nanmax(q),x,y,beam/2.355/px,beam/2.355/px,0,0],maxfev=5000); return P
fig,ax=p.subplots(1,4,figsize=(15,4)); cat={}
for k,(n,b) in enumerate((('NVSS_h',45),('SUMSS_h',60),('RACSlow_h',15),('RACSmid_h',12))):
    h=fits.open('radio/'+n+'.fits')[0]; a=np.nan_to_num(np.squeeze(h.data).astype(float))*1e3; w=WCS(h.header).celestial; px=pp(w)[1]*3600; x,y=w.all_world2pix([[ra,de]],0)[0]
    ax[k].imshow(a,origin='lower',vmin=-1,vmax=np.percentile(a,99.8),cmap='gray_r'); ax[k].plot(x,y,'o',mfc='none',mec='r',ms=22); ax[k].set_title(n+' (mJy/beam), 15 arcmin'); ax[k].axis('off')
    sig=1.4826*np.median(abs(a-np.median(a)))
    try:
        P=fit(a,x,y,px,b); print(f"{n} target: peak {P[0]:.2f} mJy, offset E {-(P[1]-x)*px:.1f}\" N {(P[2]-y)*px:.1f}\", fwhm {abs(P[3])*2.355*px:.0f}x{abs(P[4])*2.355*px:.0f}\", rms {sig:.2f}, beam-pixel value at position {a[int(round(y)),int(round(x))]:.2f}")
    except Exception as e: print(n,'fit failed',e)
    mx=(a==maximum_filter(a,int(b/px)))&(a>max(6*sig,2.5)); ys,xs=np.where(mx); sk=w.all_pix2world(np.c_[xs,ys],0); cat[n]=[(s[0],s[1],a[j,i]) for s,i,j in zip(sk,xs,ys)]
for r1,d1,f in cat['NVSS_h']:
    o=[]
    for n in ('SUMSS_h','RACSlow_h','RACSmid_h'):
        c=[(np.hypot((r2-r1)*np.cos(np.radians(d1)),d2-d1)*3600,g) for r2,d2,g in cat[n]]; c=[g for s,g in c if s<25]; o.append('%.1f'%max(c) if c else '-')
    print('NVSS %.4f %.4f %.1f mJy | SUMSS, RACS-low, RACS-mid:'%(r1,d1,f),o, '<== target' if np.hypot(r1-ra,d1-de)<.01 else '')
p.tight_layout(); p.savefig('radio.png',dpi=75)
