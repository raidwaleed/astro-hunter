import requests,numpy as np
from astropy.io import fits
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
ra,dec=7.56544,-22.40642
r=requests.get('https://www.legacysurvey.org/viewer/fits-cutout',params=dict(ra=ra,dec=dec,layer='ls-dr10',size=300,pixscale=0.262,bands='griz'),timeout=70); r.raise_for_status(); open('ls.fits','wb').write(r.content)
h=fits.open('ls.fits')[0]; d=h.data; c=(d.shape[1]-1)/2; y,x=np.indices(d[0].shape)
g=d[1][int(c)-6:int(c)+8,int(c)-6:int(c)+8]; yy,xx=np.unravel_index(d[1][140:160,140:160].argmax(),(20,20)); cy,cx=yy+140,xx+140; print('core pix',cx,cy,'cut centre',c)
R=np.hypot(x-cx,y-cy)*.262; sky=(R>27)&(R<38); fig,a=plt.subplots(1,2,figsize=(12,5))
for i,b in enumerate('griz'):
    s0=np.median(d[i][sky]); sd=1.4826*np.median(abs(d[i][sky]-s0)); I=d[i]-s0; m=[]
    for q in range(12):
        w=(R>=q)&(R<q+1); m.append(np.median(I[w]))
    m=np.array(m)/.262**2; sb=22.5-2.5*np.log10(np.clip(m,1e-6,None)); print(b,'SB 0..11"',sb.round(2)); a[0].plot(np.arange(12)+.5,sb,'o-',label=b)
a[0].invert_yaxis(); a[0].legend(); a[0].set_xlabel('radius (arcsec)'); a[0].set_ylabel('median mag/arcsec2')
I=d[0]+d[1]; I=I-np.median(I[sky]); a[1].imshow(np.arcsinh(I[70:231,70:231]/.02),origin='lower',cmap='gray'); a[1].set_title('g+r, 42 arcsec wide'); plt.savefig('ring.png',dpi=90)
