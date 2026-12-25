import glob,numpy as np,warnings,re; warnings.filterwarnings('ignore')
from astropy.io import fits; from astropy.wcs import WCS; from astropy.coordinates import SkyCoord
RA,DE=302.899379,-2.227928; c=SkyCoord(RA,DE,unit='deg')
for f in sorted(glob.glob('P*EXPMAP8000.FTZ')):
    h=fits.open(f); w=WCS(h[0].header); x,y=[int(round(float(v))) for v in w.world_to_pixel(c)]; a=h[0].data; n=a.shape; near=a[max(0,y-20):y+21,max(0,x-20):x+21] if 0<=x<n[1] and 0<=y<n[0] else np.zeros(1)
    v=a[y,x] if 0<=x<n[1] and 0<=y<n[0] else None; i=fits.getdata(f.replace('EXPMAP','IMAGE_')); yy,xx=np.indices(i.shape); px=abs(h[0].header['CDELT1'])*3600; r=np.hypot(xx-x,yy-y)*px
    s=(r<30); b=(r>60)&(r<150)&(a>0); ex=a[s].mean(); print(f[:21],'pix',x,y,'of',n,'exposure here %s s (max on axis %.0f), covered part of 30" circle %.0f%%, counts %d, expected %.1f'%(v,a.max(),100*(a[s]>0).mean(),i[s].sum(),(i[b].sum()/a[b].sum()*a[s].sum()) if b.sum() and a[b].sum()>0 else np.nan))
