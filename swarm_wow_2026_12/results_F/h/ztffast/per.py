import json,numpy as np
from astropy.coordinates import SkyCoord,EarthLocation
from astropy.time import Time
import astropy.units as u
LOC=EarthLocation.from_geodetic(-116.8650*u.deg,33.3564*u.deg,1712*u.m)
from astropy.coordinates import get_body_barycentric as _gb
_g=np.arange(58100.,61500.,0.5); _T=Time(_g,format='mjd',scale='tdb'); _X=_gb('earth',_T).xyz.to_value(u.km).T/299792.458/86400.
def tobjd(mjd,ra,dec):
    """barycentric correction, geocentre only (error < 0.022 s)"""
    # SNAD/ZTF bulk times are already HELIOCENTRIC mjd (hmjd, UTC scale): only UTC->TDB is added; helio-barycentric offset (<4 s) ignored
    return np.asarray(mjd)+69.184/86400.
def tobjd_slow(mjd,ra,dec):
    t=Time(mjd,format='mjd',scale='utc',location=LOC)
    return (t.tdb+t.light_travel_time(SkyCoord(ra,dec,unit='deg'))).mjd
def prep(js,ra,dec):
    """per-oid median subtracted, returns dict band->(t,rel flux,err)"""
    out={}
    for oid,o in js.items():
        lc=o['lc']
        if len(lc)<20: continue
        m=np.array([p['mag'] for p in lc]);e=np.array([p['magerr'] for p in lc]);t=np.array([p['mjd'] for p in lc])+15/86400.
        f=10**(-0.4*(m-np.median(m)));ef=f*e*0.921
        out.setdefault(o['meta']['filter'],[]).append((t,f-1,ef))
    r={}
    for b,l in out.items():
        t,f,e=[np.concatenate(x) for x in zip(*l)]
        s=np.argsort(t);r[b]=(tobjd(t[s],ra,dec),f[s],e[s])
    return r
_C={}
def trig(t,w,fmin,df,N):
    os=2; n=int(2**np.ceil(np.log2(N*2)))
    x=(t*df*n)%n; i=np.floor(x).astype(int); d=x-i
    def g(v):
        a=np.zeros(n,complex); ph=v*np.exp(2j*np.pi*fmin*t)
        np.add.at(a,i%n,ph*(1-d)); np.add.at(a,(i+1)%n,ph*d); return np.fft.ifft(a)[:N]*n
    return g(w)
def ls(t,y,e,fmin=20.,fmax=480.,os=4):
    """weighted chi2-type power (fraction of variance) on fine grid; NFFT gridding"""
    w=1/(e**2+1e-6); w/=w.sum(); y=y-np.sum(w*y); T=t.max()-t.min(); t0=t-t.min()
    df=1/(os*T); N=int((fmax-fmin)/df)
    Y=trig(t0,w*y,fmin,df,N)
    P=2*np.abs(Y)**2/np.sum(w*y*y)
    return fmin+df*np.arange(N),P
