import sys;A=sys.argv[1:]
import os
sys.path.insert(0,'/home/user/astro-hunter/swarm_tess_planets/wave6_hunt_2026_12');os.environ['NUMBA_CACHE_DIR']='nb';sys.dont_write_bytecode=True
import numpy as np,lc,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
P=[a.split(':') for a in A[1:]];fig,ax=plt.subplots(len(P),2,figsize=(14,2.1*len(P)),squeeze=False)
for k,(tic,t0) in enumerate(P):
    tic=int(tic);t0=float(t0);z=np.load(f'lcs/{tic%100:02d}/{tic}.npz');sg=lc.load_star(tic,[int(x) for x in z['sectors']],'lcs')[1]
    g=min(sg,key=lambda g:np.min(np.abs(g['t']-t0)));t=g['t'];m=abs(t-t0)<1.5
    for q,c in zip(('sml','det','lag'),'gkm'):
        if q in g: ax[k,0].plot(t[m],g[q][m],c+'.-',ms=3,lw=.4)
    ax[k,0].axvline(t0,c='r',lw=.4);ax[k,0].set_title(f'{tic} S{g["sector"]} t={t0}');ax[k,1].plot(t[m],g['bkg'][m],'.-',ms=3);ax[k,1].plot(t[m],(g['sap'][m]-1)*np.nanstd(g['bkg'][m])/np.nanstd(g['sap'][m]),'r.',ms=2)
plt.tight_layout();plt.savefig(A[0],dpi=55)
