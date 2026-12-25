import glob,numpy as np
from astropy.io import fits
S={}
for f in sorted(glob.glob('../xsh/d/*.fits')):
    h=fits.open(f); H=h[0].header; w=h[1].data['WAVE'][0]*10; S.setdefault('U' if w[0]<4500 else 'V',[]).append((H['MJD-OBS'],w,h[1].data['FLUX'][0]))
L={'U':[('CaII K',3933.66),('Hdelta',4101.74),('Hgamma',4340.47),('HeI',4471.5),('HeII',4685.7),('Hbeta',4861.35)],'V':[('HeI',5875.6),('Halpha',6562.79),('HeI',6678.15),('CaII',8542.1),('OI',7774.0)]}
for a in 'UV':
    for n,l in L[a]:
        W=[]
        for m,w,y in S[a]:
            v=(w/l-1)*299792.458; k=abs(v)<900; c=np.median(y[(abs(v)>1100)&(abs(v)<2200)]); q=np.convolve(y-c,np.ones(3)/3,'same')[k]; vv=v[k]; hi=vv[q>q.max()/2]; W.append(np.ptp(hi)); 
        print(n,l,'FWHM median %.0f  min %.0f max %.0f km/s'%(np.median(W),min(W),max(W)))
