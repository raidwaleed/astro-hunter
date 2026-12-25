# fake constant star: smoothed coadd (rest-aligned at a common velocity) + actual noise, 4 exposures; also shuffled epochs using nights' residuals
import numpy as np
from rvA import *
E=load('spec/full-spec-109074-60621-63050395805859940.fits')+load('spec/full-spec-109074-60622-63050395805859940.fits')
L=[1,2,3,4,5];rng=np.random.default_rng(4)
# get best shape: model from const fit
import rvA
from scipy.ndimage import gaussian_filter1d
al=[]
w=E[0][1]
tot=sum(e[2]*e[3] for e in E)/np.maximum(sum(e[3] for e in E),1e-9)
# smooth symmetric-ish template: median of coadd smoothed 6 pix
T=gaussian_filter1d(tot,5)
out=[]
for i in range(60):
    F=[]
    for e in E:
        # real residual noise: scale by ivar, with 2-pixel correlation similar to pipeline rebin
        n=rng.normal(size=len(w));n=np.convolve(n,[.25,.5,.25],'same')/np.sqrt(.375)
        F.append((e[0],w,T+np.where(e[3]>0,n/np.sqrt(np.maximum(e[3],1e-9)),0),e[3]))
    v,s,x,_=fit(F,L,groups=[0,0,1,1]);out.append(v[1]-v[0])
out=np.array(out);print('n',len(out),'rms',out.std().round(1),'max',abs(out).max().round(1))
