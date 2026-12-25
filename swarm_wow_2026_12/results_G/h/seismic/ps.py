import glob,numpy as np,sys
from astropy.io import fits
from astropy.timeseries import LombScargle
from scipy.ndimage import median_filter, uniform_filter1d
def load(k,win=2.0,col='PDCSAP_FLUX'):
    T,F=[],[]
    for f in sorted(glob.glob(f'lc/{k}/*.fits')):
        with fits.open(f) as h: d=h[1].data; t=np.array(d['TIME'],float); y=np.array(d[col],float); q=d['SAP_QUALITY']
        m=np.isfinite(t+y)&(q==0); t,y=t[m],y[m]
        if len(t)<200: continue
        # high-pass by quarter with gaps
        n=int(win/0.02043)|1
        tr=median_filter(y,n,mode='nearest'); tr=uniform_filter1d(tr,n//2|1,mode='nearest'); r=y/tr-1
        s=1.48*np.median(abs(r-np.median(r))); ok=abs(r)<4.5*s; T.append(t[ok]);F.append(r[ok]*1e6)
    return np.concatenate(T),np.concatenate(F)
def psd(t,y,fmin,fmax,os=5):
    # muHz, ppm^2/muHz
    Tb=(t.max()-t.min())*86400; df=1e6/Tb/os
    f=np.arange(fmin,fmax,df); p=LombScargle(t*86400,y).power(f*1e-6,normalization='psd',method='fast' )
    dt=np.median(np.diff(t))*86400
    return f,p*2*dt*1e-6*1.0
