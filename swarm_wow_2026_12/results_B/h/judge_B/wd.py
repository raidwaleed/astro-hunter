import sys,os; os.chdir('/tmp/claude-0/s/854750980278/scratchpad/wow/h/refute_B4'); sys.path.insert(0,'.')
import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from fit import *
f_,ax=plt.subplots(2,5,figsize=(18,8))
from scipy.optimize import least_squares
for k,(n,f) in enumerate([('J1700','spec-6026-56071-0226.fits'),('J1608','spec-4895-55708-0702.fits')]):
    w,fl,iv,s=spec(f); lines=('Hb','Hg','Hd','He','H8')
    o=fit(w,fl,iv,s,(20000,24000,27000)); print(n,o[:6]); res=o[6];b=o[7].x
    N=len(o[7].fun); c1=2*o[7].cost
    best=min((least_squares(lambda q:res([q[0],8.0,q[1]]),[t,.3],bounds=([1.41,-6],[3.19,6]),diff_step=1e-3) for t in (1.8,2.2,2.6)),key=lambda r:r.cost)
    print(n,'N',N,'chi2 free',c1,'chi2 logg=8.0',2*best.cost,'T',best.x[0]*1e4)
    for a,l,r1,r2 in zip(ax[k],lines,res(b,True),res([best.x[0],8.0,best.x[1]],True)):
        m=(abs(w-L[l])<win[l])&(iv>0); e=iv[m]**-.5; 
        a.plot(w[m],fl[m],'k',lw=.7);a.plot(w[m],fl[m]-r1*e,'r',label='logg free %.2f'%b[1]);a.plot(w[m],fl[m]-r2*e,'b--',label='logg 8.0');a.set_title(n+' '+l)
    ax[k,0].legend()
plt.tight_layout();plt.savefig('/tmp/claude-0/s/854750980278/scratchpad/wow/h/judge_B/wd.png',dpi=70)
