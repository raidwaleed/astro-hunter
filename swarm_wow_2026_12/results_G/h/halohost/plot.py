import sys,os
sys.path.insert(0,'/home/user/astro-hunter/swarm_tess_planets/wave6_hunt_2026_12');os.environ['NUMBA_CACHE_DIR']='nb';sys.dont_write_bytecode=True
import numpy as np,lc,search as S,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt,glob
from tess_stars2px import tess_stars2px_function_entry as f
def star(tic):
    z=np.load(f'lcs/{tic%100:02d}/{tic}.npz');s=[int(x) for x in z['sectors']];return lc.load_star(tic,s,'lcs')[1]
# args: out  tic:t0 ...
P=[a.split(':') for a in sys.argv[2:]];n=len(P)
fig,ax=plt.subplots(n,3,figsize=(15,2.4*n),squeeze=False)
for k,(tic,t0) in enumerate(P):
    tic=int(tic);t0=float(t0)
    g=min(star(tic),key=lambda g:np.min(np.abs(g['t']-t0)));t=g['t']
    ax[k,0].plot(t,g['sap'],'.',ms=2);ax[k,0].axvline(t0,c='r',lw=.4);ax[k,0].set_title(f'{tic} S{g["sector"]} raw')
    m=np.abs(t-t0)<1
    if m.any():
        for q,c in zip(('sml','det','lag'),('g','k','m')):
            if q in g: ax[k,1].plot(t[m],g[q][m],c+'.-',ms=4,lw=.4,label=q)
        ax[k,1].legend(fontsize=6);ax[k,1].set_title('detrended apertures')
        ax[k,2].plot(t[m],g['bkg'][m],'.-');ax[k,2].set_title('background')
        ax[k,1].axvline(t0,c='r',lw=.4)
plt.tight_layout();plt.savefig(sys.argv[1],dpi=60)
