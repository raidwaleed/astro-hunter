import sys,io,zipfile,requests,numpy as np,warnings; warnings.filterwarnings('ignore')
from astropy.io import fits
from astropy.timeseries import LombScargle
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
ra,dec,tag=sys.argv[1:4]; S=sys.argv[4].split(',')
F,A=plt.subplots(len(S),1,figsize=(16,2.6*len(S)),squeeze=False)
for s,a in zip(S,A[:,0]):
    r=requests.get(f'https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra={ra}&dec={dec}&x=21&y=21&units=px&sector={s}',timeout=100)
    z=zipfile.ZipFile(io.BytesIO(r.content)); h=fits.open(io.BytesIO(z.read([n for n in z.namelist() if n.endswith('.fits')][0]))); d=h[1].data
    ok=(d['QUALITY']==0)&(np.nansum(d['FLUX'],axis=(1,2))!=0); f=d['FLUX'][ok].astype(float); t=d['TIME'][ok]+56999.5
    if s in('32','33','34','35','61','62'): pass
    f=f-np.nanpercentile(f.reshape(len(f),-1),15,axis=1)[:,None,None]; T=np.nansum(f[:,8:13,8:13],axis=(1,2))
    k=round(1/24/np.median(np.diff(t))) or 1; n=len(T)//k*k; T=np.nanmean(T[:n].reshape(-1,k),1); t=t[:n].reshape(-1,k).mean(1)
    from scipy.ndimage import median_filter
    m=T/median_filter(T,49); g=np.abs(m-1)<.03; t,m=t[g],1000*(m[g]-1)
    np.savetxt(f'tess_{tag}_s{s}.csv',np.c_[t,m],delimiter=',',header='mjd,mmag_detrended_2d')
    fr=np.linspace(.6,11,8000); p=LombScargle(t,m).power(fr,normalization='psd'); amp=np.sqrt(4*p/len(t)); o=np.argsort(amp)[::-1]; pk=[]
    for i in o:
        if all(abs(fr[i]-q[0])>.12 for q in pk): pk.append((round(fr[i],2),round(amp[i],2)))
        if len(pk)==5: break
    print('S',s,round(t[0]),round(t[-1]),'rms mmag',round(1.4826*np.median(abs(m-np.median(m))),2),'p2p',round(np.median(abs(np.diff(m)))/.954,2),pk,flush=True)
    a.plot(t,m,'k-',lw=.6); a.set_ylim(-20,20); a.set_title(f'{tag} S{s}',fontsize=8)
plt.tight_layout(); plt.savefig(f'tess_{tag}.png',dpi=55)
