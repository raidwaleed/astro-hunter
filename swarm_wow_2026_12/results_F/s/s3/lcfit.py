# L1: colour/flux trends, simple SN plausibility; L4 DESI retry not possible here
import json,numpy as np,pandas as pd
from astropy.cosmology import FlatLambdaCDM
f=pd.DataFrame(json.load(open('fp_170587117094174806.json'))); f.columns=[c[2:] for c in f]
for b in 'griz':
    q=f[(f.band==b)&(f.psfFluxErr<800)]; t=(q.midpointMjdTai-61300)/100; A=np.c_[np.ones(len(q)),t]/q.psfFluxErr.values[:,None]; C=np.linalg.inv(A.T@A); p=C@A.T@(q.psfFlux/q.psfFluxErr).values; print(b,len(q),'slope nJy/100d %.0f+-%.0f'%(p[1],C[1,1]**.5),'chi2 const-line',round((((q.psfFlux-p[0]-p[1]*t)/q.psfFluxErr)**2).sum(),1),'mean mag',round(31.4-2.5*np.log10(np.average(q.psfFlux,weights=q.psfFluxErr**-2)),2))
c=FlatLambdaCDM(70,.3)
for z in (.1,.15,.2,.25,.3,.4,.6,1,1.5): 
    mu=c.distmod(z).value; print(f'z={z}: M_i={22.84-mu:.1f} rest span>={172/(1+z):.0f} d, host M_VIS={26.93-mu:.1f}')
