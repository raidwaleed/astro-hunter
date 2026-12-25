import sys,numpy as np,vet,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from concurrent.futures import ThreadPoolExecutor
L=[(int(q.split(',')[0]),float(q.split(',')[1])) for q in sys.argv[2:]]
with ThreadPoolExecutor(4) as p:D=list(p.map(lambda a:vet.fetch(a[0],4),L))
nc=6;fig,ax=plt.subplots(-(-len(L)//nc),nc,figsize=(18,3*-(-len(L)//nc)),squeeze=False)
for a,(t,P),O in zip(ax.flat,L,D):
    # refine P per star on first sector with 3-harmonic + min
    o=O[-1];best=None
    for p in P*(1+np.linspace(-.006,.006,241)):
        x=(o['t']-o['t'][0])/p%1;i=(x*50).astype(int);c=np.bincount(i,minlength=50);v=np.var(np.bincount(i,np.clip(o['p']/np.median(o['p']),.2,1.5),minlength=50)/np.maximum(c,1))
        if best is None or v>best[0]:best=(v,p)
    p=best[1];nb=60
    for o,c in zip(O,'kbrg'):
        x=(o['t']-o['t'][0])/p%1;i=(x*nb).astype(int);y=o['p']/np.median(o['p']);m=np.array([np.mean(y[i==k][abs(y[i==k]-np.median(y[i==k]))<4*np.std(y[i==k])]) if (i==k).sum()>2 else np.nan for k in range(nb)])
        s=np.nanargmin(m);a.plot((np.arange(2*nb)-s%nb+nb//2)%(2*nb)/nb,np.r_[m,m],c+'.',ms=3,label=f"s{o['s']}")
    a.set_title(f"{t} P={p:.5f} cr={O[-1]['crowd']:.2f}",fontsize=8);a.tick_params(labelsize=6);a.legend(fontsize=5)
fig.tight_layout();fig.savefig(sys.argv[1],dpi=65)
