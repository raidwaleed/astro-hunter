import requests,numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from astropy.io import fits
fig,ax=plt.subplots(4,1,figsize=(15,18))
for i,(n,p,m,f) in enumerate([('J0353',2679,54368,27),('J1620',2530,53881,426)]):
    fn=f'spec_{n}.fits'
    for u in [f'https://data.sdss.org/sas/dr17/sdss/spectro/redux/26/spectra/lite/{p}/spec-{p}-{m}-{f:04d}.fits',f'https://dr17.sdss.org/sas/dr17/sdss/spectro/redux/26/spectra/lite/{p}/spec-{p}-{m}-{f:04d}.fits']:
        try:
            r=requests.get(u,timeout=40); print(u,r.status_code,len(r.content))
            if r.ok: open(fn,'wb').write(r.content); break
        except Exception as e: print(repr(e)[:100])
    h=fits.open(fn)
    d=h[1].data; print(n,h[0].header.get('EXPTIME')); w=10**d['loglam']; F=d['flux'].astype(float); iv=d['ivar']; k=np.ones(5)/5; s=np.convolve(F,k,'same')
    ax[2*i].plot(w,s,'k',lw=.7); ax[2*i].set_title(n); ax[2*i].set_xlim(3800,9200); ax[2*i].set_ylim(0,np.percentile(s,99.5)*1.15)
    from scipy.ndimage import median_filter
    c=median_filter(F,301); ax[2*i+1].plot(w,np.convolve(F/c,k,'same'),'k',lw=.7); ax[2*i+1].set_xlim(3900,7000) ; ax[2*i+1].set_ylim(.6,1.3)
    for l in (6564.6,4862.7,4341.7,4102.9,3970): ax[2*i+1].axvline(l,c='r',lw=.4); ax[2*i].axvline(l,c='r',lw=.4)
plt.tight_layout(); plt.savefig('spec.png',dpi=70)
