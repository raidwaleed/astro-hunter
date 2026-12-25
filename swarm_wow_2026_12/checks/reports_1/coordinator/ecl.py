import requests,zipfile,io,os,numpy as np
from astropy.io import fits
from scipy.ndimage import median_filter
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from concurrent.futures import ThreadPoolExecutor
ra,de=(10+53/60+51.83/3600)*15,-(73+39/60+4.8/3600)
def dl(s):
    f=f'raw/L10_{s}.fits'
    if not os.path.exists(f):
        r=requests.get('https://mast.stsci.edu/tesscut/api/v0.1/astrocut',params=dict(ra=ra,dec=de,x=11,y=11,sector=s),timeout=50); z=zipfile.ZipFile(io.BytesIO(r.content)); open(f,'wb').write(z.read(z.namelist()[0]))
    return f
sec=[64,65]; list(ThreadPoolExecutor(2).map(dl,sec)); fig,ax=plt.subplots(1,2,figsize=(10,3.5))
for a,s in zip(ax,sec):
    d=fits.open(f'raw/L10_{s}.fits')[1].data; t=d['TIME'];F=d['FLUX'].astype(float); ok=(d['QUALITY']==0)&np.isfinite(t)&np.isfinite(F).all((1,2)); t,F=t[ok],F[ok]
    med=np.median(F,0); b=np.median(F[:,med<np.percentile(med,25)],1); y=(F-b[:,None,None])[:,4:7,4:7].sum((1,2)); bn=np.floor(t*72); u=np.unique(bn); T=np.array([t[bn==i].mean() for i in u]); y=np.array([np.median(y[bn==i]) for i in u])
    r=y/median_filter(y,91)-1; k=(abs(r)<6*1.48*np.median(abs(r)))&(b.mean()>-9); T,r=T[k],r[k]
    P=np.exp(np.arange(np.log(.4),np.log(3),2e-4))
    def bls(r):
        o=[]
        for p in P:
            ph=(T/p)%1; nb=int(max(8,round(p*24/1.5))); w=np.floor(ph*nb).astype(int); n=np.bincount(w,minlength=nb); m=np.bincount(w,r,minlength=nb)/np.maximum(n,1); o.append(np.max(np.where(n>5,-m*np.sqrt(n),-9)))
        return np.array(o)/r.std()
    A,B=bls(r),bls(-r); print('S',s,len(T),'best P %.4f S/N %.1f; flipped %.4f %.1f; near .848: %.1f'%(P[A.argmax()],A.max(),P[B.argmax()],B.max(),A[abs(P-.848)<.004].max()))
    ph=((T/.84794)%1*40).astype(int); m=[r[ph==i].mean()*1e6 for i in range(40)]; a.plot(np.arange(40)/40,m,'.-'); a.set_title(f'S{s}, P 0.84794 d, ppm'); print('  min %.0f ppm at phase %.2f'%(min(m),np.argmin(m)/40))
    ph=((T/(2*.84794))%1*40).astype(int); m=np.array([r[ph==i].mean()*1e6 for i in range(40)]); i=m.argmin(); print('  at 2P: %.0f and %.0f'%(m[i],m[[(i+19)%40,(i+20)%40,(i+21)%40]].min()))
plt.savefig('ecl.png',dpi=60)
