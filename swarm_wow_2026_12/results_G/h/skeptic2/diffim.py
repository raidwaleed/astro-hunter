import numpy as np,glob
from astropy.io import fits; from astropy.wcs import WCS
P,T0=.2700685,2852.17222
for f in sorted(glob.glob('lc/*275414495*_tp.fits')):
    h=fits.open(f); d=h[1].data; t=d['TIME']; g=(d['QUALITY']==0)&np.isfinite(t); t=t[g]; F=d['FLUX'][g]; ap=h[2].data; w=WCS(h[2].header)
    m=((t-T0)/P); x=((m+.5)%1-.5)*P*1440; cy=np.floor(m+.5); D=[]
    for c in np.unique(cy):
        k=cy==c; i=k&(abs(x)<4.5); o=k&(abs(x)>9)&(abs(x)<35)
        if i.sum()>=3 and o.sum()>10 and np.isfinite(F[i]).all(): D.append(np.nanmean(F[o],0)-np.nanmean(F[i],0))
    D=np.array(D); lo,hi=np.nanpercentile(D,[2,98],0); M=np.nanmean(np.clip(D,lo,hi),0); E=np.nanstd(np.clip(D,lo,hi),0)/len(D)**.5
    px={n:w.all_world2pix([[r,q]],0)[0] for n,(r,q) in dict(tgt=(323.966815,37.239338),nb=None or (0,0)).items() if r}
    import pandas as pd; g4=pd.read_csv('g_nbB.csv')
    # PRF approx gaussian: fit flux of target & each bright neighbor in the difference image
    Y,X=np.mgrid[:M.shape[0],:M.shape[1]]; ok=np.isfinite(M)&(E>0)
    from gaiaxy import xy
    best={}
    def G(p,s=.85): return np.exp(-.5*((X-p[0])**2+(Y-p[1])**2)/s**2)
    out=[]
    for nm,p in xy(w).items():
        A=np.c_[G(p)[ok],np.ones(ok.sum())]/E[ok][:,None]; q,_,_,_=np.linalg.lstsq(A,M[ok]/E[ok],rcond=None); r=M[ok]/E[ok]-A@q; out.append((nm,round(q[0],2),round(r@r,1)))
    best=(1e9,)
    for x0 in np.arange(px['tgt'][0]-2.5,px['tgt'][0]+2.5,.1):
        for y0 in np.arange(px['tgt'][1]-2.5,px['tgt'][1]+2.5,.1):
            A=np.c_[G((x0,y0))[ok],np.ones(ok.sum())]/E[ok][:,None]; q=np.linalg.lstsq(A,M[ok]/E[ok],rcond=None)[0]; r=M[ok]/E[ok]-A@q
            if r@r<best[0] and q[0]>0: best=(r@r,x0,y0)
    print(h[0].header['SECTOR'],'necl',len(D),'npix',ok.sum(),'tgt pix',np.round(px['tgt'],2),'best chi2 %.1f at'%best[0],np.round(best[1:],2),'offset arcsec %.1f'%(21*np.hypot(best[1]-px['tgt'][0],best[2]-px['tgt'][1])),out)
