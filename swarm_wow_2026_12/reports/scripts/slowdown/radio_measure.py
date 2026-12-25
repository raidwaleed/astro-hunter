import glob,numpy as np,warnings; warnings.filterwarnings('ignore')
from astropy.io import fits; from astropy.wcs import WCS; from astropy.time import Time
ra,de=302.899379,-2.227928; pmra=pmde=0
V=[]
for f in sorted(glob.glob('rad/*.fits')):
    try: h=fits.open(f)
    except Exception as e: print(f,e); continue
    k=next(x for x in h if x.data is not None); d=np.squeeze(k.data).astype(float); H=k.header; w=WCS(H).celestial; x,y=w.all_world2pix(ra,de,0); x,y=int(round(float(x))),int(round(float(y)))
    if not(0<=y<d.shape[0] and 0<=x<d.shape[1]): print(f,'outside',d.shape,x,y); continue
    px=abs(w.wcs.cdelt[0])*3600 if w.wcs.cdelt[0]!=1 else 1; b=H.get('BMAJ',0)*3600; r=int(max(2,round(b/2/px))); R=int(20*b/px) if b else 60
    s=d[max(0,y-R):y+R,max(0,x-R):x+R]; s=s[np.isfinite(s)]; rms=1.4826*np.median(abs(s-np.median(s))); bx=d[y-1:y+2,x-1:x+2]
    print(f,H.get('ORIGFILE',H.get('OBJECT','')),H.get('DATE-OBS','')[:10],'%.2f GHz'%(H.get('CRVAL3',H.get('RESTFRQ',0))/1e9),'beam %.1f"'%b,H.get('BUNIT'),'at star %.3f mJy, rms %.3f mJy, brightest within one beam %.3f'%(d[y,x]*1e3,rms*1e3,np.nanmax(d[max(0,y-r):y+r+1,max(0,x-r):x+r+1])*1e3))
