import numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from astropy.io import fits
fig,ax=plt.subplots(2,3,figsize=(16,9))
for r,(n) in enumerate(['J1620','J0353']):
    h=fits.open(f'spec_{n}.fits'); d=h[1].data; w=10.**d['loglam'].astype(float); F=d['flux'].astype(float); iv=d['ivar'].astype(float); sky=d['sky'].astype(float)
    for a,l0,hw in zip(ax[r],(6564.6,4862.7,4341.7),(130,130,90)):
        k=abs(w-l0)<hw; c=k&(abs(w-l0)>hw*.7); p=np.polyfit(w[c]-l0,F[c],1); C=np.polyval(p,w-l0)
        a.step(w[k],(F/C)[k],'k',lw=.8); a.plot(w[k],1/np.sqrt(np.maximum(iv[k],1e-9))/C[k],'g',lw=.5); a.axvline(l0,c='r',lw=.4); a.set_title(f'{n} {l0}')
        c2=k&(abs(w-l0)<12); ew=np.sum((1-F/C)[c2]*np.gradient(w)[c2]); e=np.sqrt(np.sum((np.gradient(w)[c2]/C[c2])**2/np.maximum(iv[c2],1e-9))); print(n,l0,'EW +-12A %.2f +- %.2f'%(ew,e),'S/N/pix %.1f'%np.median((F*np.sqrt(iv))[k]))
        if l0>6000:
            for q in np.where(abs(w-l0)<14)[0]: print('   %.1f %.3f +- %.3f sky %.1f'%(w[q],F[q]/C[q],iv[q]**-.5/C[q],sky[q]))
plt.savefig('zee.png',dpi=65)
