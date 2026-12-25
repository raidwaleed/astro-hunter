import sys;import numpy as np
A=sys.argv[:];sys.argv=['x','/dev/null','1:1'];
import os
sys.path.insert(0,'/home/user/astro-hunter/swarm_tess_planets/wave6_hunt_2026_12');os.environ['NUMBA_CACHE_DIR']='nb';sys.dont_write_bytecode=True
import lc,search as S,measure as M,json,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
R={json.loads(l)['tic']:json.loads(l) for l in open('real.jsonl')}
T=[int(x) for x in A[2:]];fig,ax=plt.subplots(len(T),2,figsize=(13,2.6*len(T)),squeeze=False)
for k,t in enumerate(T):
    o=R[t];z=np.load(f'lcs/{t%100:02d}/{t}.npz');seg=lc.load_star(t,[int(x) for x in z['sectors']],'lcs')[1]
    c=M.clean_masked(seg,'det',o['p'],o['t0'],o['dur']);tt=np.concatenate([x[1] for x in c]);r=np.concatenate([x[2] for x in c])
    ph=((tt-o['t0'])/o['p']+.25)%1-.25
    for a,n,l in ((ax[k,0],100,(-.25,.75)),(ax[k,1],40,(-3*o['dur']/o['p'],3*o['dur']/o['p']))):
        b=np.linspace(*l,n+1);i=np.digitize(ph,b);y=[np.median(r[i==j]) if (i==j).any() else np.nan for j in range(1,n+1)]
        a.plot((b[1:]+b[:-1])/2,np.array(y)*1e6,'k.-',ms=4,lw=.6);a.set_title(f'{t} P={o["p"]:.4f}')
plt.tight_layout();plt.savefig(A[1],dpi=60)
