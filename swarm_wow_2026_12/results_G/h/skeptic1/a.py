import numpy as np,glob,sys
from astropy.io import fits
def load(tic,col='PDCSAP_FLUX'):
    out={}
    for f in sorted(glob.glob(f'lc/tess*{tic:016d}*_lc.fits')):
        h=fits.open(f); d=h[1].data; s=h[0].header['SECTOR']
        ok=(d['QUALITY']==0)&np.isfinite(d[col]); t=np.array(d['TIME'][ok],float); y=np.array(d[col][ok],float); y/=np.median(y)
        # slow trend: per half-orbit segment linear
        out[s]=(t,y); 
        if col=='PDCSAP_FLUX': print('S',s,len(t),'crowd',h[1].header['CROWDSAP'],'T',h[0].header['TESSMAG'],flush=True)
    return out
def design(t,fs,trend=6):
    x=2*(t-t.min())/(np.ptp(t))-1
    c=[x**k for k in range(trend)]
    for f in fs: c+= [np.cos(2*np.pi*f*t),np.sin(2*np.pi*f*t)]
    return np.array(c).T
def lsq(A,y): 
    G=A.T@A; return np.linalg.solve(G+1e-12*np.trace(G)/len(G)*np.eye(len(G)),A.T@y)
def spec(t,r,f):
    if len(f)<100:
        return 2*np.abs(np.exp(-2j*np.pi*np.outer(f,t-t[0]))@r)/len(t)
    dt=0.0025; k=np.rint((t-t[0])/dt).astype(int); N=2**18
    x=np.bincount(k,r,minlength=N)[:N]; F=2*np.abs(np.fft.rfft(x))/len(t)
    return np.interp(f,np.fft.rfftfreq(N,dt),F)
def bin5(t,y,m=3):
    n=len(t)//m*m; tt=t[:n].reshape(-1,m); yy=y[:n].reshape(-1,m); g=np.ptp(tt,axis=1)<0.01
    return tt[g].mean(1),yy[g].mean(1)
def clip(t,y,A,k=2):
    for _ in range(k):
        r=y-A@lsq(A,y); s=1.4826*np.median(np.abs(r)); g=np.abs(r)<6*s; t,y,A=t[g],y[g],A[g]
    return t,y,A
def orbres(t,y,fo,nh):
    A=design(t,fo*np.arange(1,nh+1)); t,y,A=clip(t,y,A); c=lsq(A,y); return t,y,y-A@c
