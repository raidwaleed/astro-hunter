# forced aperture photometry of the target and reference stars on each cutout; no knowledge of the pulse used here
import numpy as np,pandas as pd,glob,warnings; warnings.filterwarnings('ignore')
from astropy.io import fits; from astropy.wcs import WCS; from astropy.time import Time; from astropy.coordinates import SkyCoord,EarthLocation; from multiprocessing import Pool
import astropy.units as U
D='/tmp/claude-0/s/692694774942/scratchpad/deep/sky/'; RA,DE=302.899379,-2.227928
R=pd.read_csv('/tmp/claude-0/s/692694774942/scratchpad/deep/more/ref.csv'); c=SkyCoord(R.ra.values*U.deg,R.dec.values*U.deg); sep=c.separation(SkyCoord(RA*U.deg,DE*U.deg)).arcsec
nn=np.sort(c[:,None].separation(c[None,:]).arcsec,axis=1)[:,1]; ref=np.where((R.phot_g_mean_mag>14.3)&(R.phot_g_mean_mag<17.3)&(nn>9)&(sep>10))[0]
def ap(a,x,y,r):
    x0,y0=int(round(x)),int(round(y)); h=26
    if x0<h or y0<h or x0>=a.shape[1]-h or y0>=a.shape[0]-h: return np.nan,np.nan
    s=a[y0-h:y0+h+1,x0-h:x0+h+1]; k=(np.arange(-5,5)+.5)/10; yy,xx=np.mgrid[-h:h+1,-h:h+1]; d=np.hypot(xx-(x-x0),yy-(y-y0)); w=np.zeros(s.shape); e=np.abs(d-r)<1; w[d<=r-1]=1
    for i,j in zip(*np.where(e)): w[i,j]=(np.hypot(xx[i,j]+k[None,:]-(x-x0),yy[i,j]+k[:,None]-(y-y0))<r).mean()
    b=s[(d>13)&(d<25)&np.isfinite(s)]; 
    for _ in range(4): m,q=np.median(b),1.4826*np.median(abs(b-np.median(b))); b=b[abs(b-m)<2.5*q]
    if not np.isfinite(s[w>0]).all(): return np.nan,np.nan
    return (w[w>0]*(s[w>0]-np.median(b))).sum(),b.std()*np.sqrt(w.sum())
def cen(a,x,y):
    for _ in range(5):
        x0,y0=int(round(x)),int(round(y)); 
        if x0<8 or y0<8 or x0>=a.shape[1]-8 or y0>=a.shape[0]-8: return np.nan,np.nan
        s=a[y0-7:y0+8,x0-7:x0+8]; yy,xx=np.mgrid[y0-7:y0+8,x0-7:x0+8]; w=np.exp(-((xx-x)**2+(yy-y)**2)/2/1.5**2)*(s-np.median(s)); x,y=(w*xx).sum()/w.sum(),(w*yy).sum()/w.sum()
    return x,y
def one(f):
    try:
        h=fits.open(f)[0]; a=h.data.astype(float); H=h.header; w=WCS(H); px=np.sqrt(abs(np.linalg.det(w.pixel_scale_matrix)))*3600; X,Y=w.all_world2pix(R.ra.values,R.dec.values,0); tx,ty=w.all_world2pix(RA,DE,0); see=float(H['QAFWHM'])/px
        a[a>=float(H.get('SATMASK',55000))]=np.nan
        C=np.array([cen(a,X[i],Y[i]) for i in ref]); dx,dy=np.nanmedian(C[:,0]-X[ref]),np.nanmedian(C[:,1]-Y[ref]); rm=1.4826*np.nanmedian(np.hypot(C[:,0]-X[ref]-dx,C[:,1]-Y[ref]-dy)); r=min(max(2.5,.8*see),5.5)
        F=[ap(a,X[i]+dx,Y[i]+dy,r)[0] for i in ref]; ft,et=ap(a,tx+dx,ty+dy,r); return dict(pid=f.split('/')[-1][:-5],mjd0=H['MJD-OBS'],exp=H['EXPTIME'],flt=H['FILTER'],see=float(H['QAFWHM']),px=px,gain=1.,dx=dx,dy=dy,rm=rm,ft=float(ft),et=float(et),F=F)
    except Exception as e: return dict(pid=f.split('/')[-1][:-5],err=repr(e)[:80])
if __name__=='__main__':
    with Pool(4) as p: L=p.map(one,sorted(glob.glob(D+'cut/*.fits')),chunksize=4)
    bad=[l for l in L if 'err' in l]; L=[l for l in L if 'err' not in l]; print('images',len(L),'failed',len(bad),bad[:2],'refs',len(ref)); out=[]
    for b in 'uvgriz':
        q=[l for l in L if l['flt']==b]
        if len(q)<6: continue
        M=-2.5*np.log10(np.array([l['F'] for l in q],float)); G=R.phot_g_mean_mag.values[ref]; m=np.nanmedian(M+0-np.nanmedian(M-G,axis=1)[:,None],axis=0); 
        for _ in range(8): zp=np.nanmedian(m-M,axis=1); res=M+zp[:,None]-m; m=m+np.nanmedian(res,axis=0); sd=1.4826*np.nanmedian(abs(res),axis=0)
        ok=sd<np.nanpercentile(sd,75); zp=np.nanmedian((m-M)[:,ok],axis=1); zs=1.4826*np.nanmedian(abs((m-M)[:,ok]-zp[:,None]),axis=1); print(b,len(q),'images; typical scatter of reference stars %.3f mag'%np.nanmedian(zs))
        for l,z,s in zip(q,zp,zs):
            l=dict(l); l.pop('F'); e=np.hypot(l['et'],np.sqrt(max(l['ft'],0)/l['gain'])); l.update(mag=z-2.5*np.log10(l['ft']) if l['ft']>0 else np.nan,magerr=1.0857*e/l['ft'] if l['ft']>0 else np.nan,zs=s); out.append(l)
    d=pd.DataFrame(out); t=Time(d.mjd0+d.exp/2/86400,format='mjd',scale='utc',location=EarthLocation.from_geodetic(149.0614,-31.2722,1165)); d['t']=(t.tdb+t.light_travel_time(SkyCoord(RA*U.deg,DE*U.deg),ephemeris='builtin')).mjd; d.to_csv(D+'phot.csv',index=False)
    g=d[np.isfinite(d.mag)]; print(len(g),'measured;',g.groupby('flt').mag.describe()[['count','min','50%','max']].round(2).to_string()); print('position offset rms px',g.dx.std().round(2),g.dy.std().round(2),'median error',g.magerr.median().round(3))
