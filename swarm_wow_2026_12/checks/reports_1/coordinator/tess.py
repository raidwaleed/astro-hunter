import requests,zipfile,io,glob,os,sys,numpy as np
from astropy.io import fits
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from concurrent.futures import ThreadPoolExecutor
T=[('L1',194.75461,-56.16373,11,1607.948),('L1',194.75461,-56.16373,37,2320.553),('L1',194.75461,-56.16373,100,4081.113),('L1',194.75461,-56.16373,101,4123.032),('L2',191.841854,-32.139301,64,3050.029)]
def dl(t):
    k,ra,de,s,_=t; f=f'raw/{k}_{s}.fits'
    if not os.path.exists(f):
        for i in range(4):
            try:
                r=requests.get('https://mast.stsci.edu/tesscut/api/v0.1/astrocut',params=dict(ra=ra,dec=de,x=13,y=13,sector=s),timeout=55)
                z=zipfile.ZipFile(io.BytesIO(r.content)); open(f,'wb').write(z.read(z.namelist()[0])); break
            except Exception as e: print(k,s,repr(e)[:80])
    return f
list(ThreadPoolExecutor(3).map(dl,T))
fig,ax=plt.subplots(5,2,figsize=(12,16))
for i,(k,ra,de,s,t0) in enumerate(T):
    f=f'raw/{k}_{s}.fits'
    if not os.path.exists(f): print('missing',f); continue
    h=fits.open(f); d=h[1].data; t=d['TIME']; q=d['QUALITY']; F=d['FLUX'].astype(float)
    ok=np.isfinite(t)&(q==0)&np.isfinite(F).all((1,2)); t=t[ok];F=F[ok]
    med=np.median(F,0); bgm=med<np.percentile(med,30); bg=np.median(F[:,bgm],1); F=F-bg[:,None,None]
    lc=F[:,5:8,5:8].sum((1,2)) # centre pixel 6
    w=0.095 if k=='L1' else 0.14
    m=abs(t-t0)<1.1; o=m&(abs(t-t0)>w+.03); n=m&(abs(t-t0)<w*.6)
    p=np.polyfit(t[o]-t0,lc[o],2); r=lc/np.polyval(p,t-t0)
    dt=np.median(np.diff(t)); sd=r[o].std()
    print(k,'S',s,'cadences in dip',n.sum(),'raw depth %.2f +- %.2f %%'%(100*(1-r[n].mean()),100*sd/np.sqrt(max(n.sum()*dt/(1/48),1))),'bkg change %.2f'%(bg[n].mean()/bg[o].mean()))
    # out-minus-in image with same baseline per pixel
    D=np.array([[np.polyval(np.polyfit(t[o]-t0,F[o,a,b],2),t[n]-t0).mean()-F[n,a,b].mean() for b in range(13)] for a in range(13)])
    sub=D[3:10,3:10].clip(0); yy,xx=np.mgrid[3:10,3:10]; ms=(np.median(F,0)-np.median(np.median(F,0)))[3:10,3:10].clip(0)
    print('   diff centroid x,y %.2f %.2f  peak'%((sub*xx).sum()/sub.sum(),(sub*yy).sum()/sub.sum()),np.unravel_index(D[3:10,3:10].argmax(),(7,7)),'(centre 3,3)')
    ax[i,0].plot(t[m]-t0,r[m],'.');ax[i,0].set_title(f'{k} S{s}'); ax[i,1].imshow(D,origin='lower'); ax[i,1].plot(6,6,'r+')
plt.tight_layout();plt.savefig('tess.png',dpi=55)
