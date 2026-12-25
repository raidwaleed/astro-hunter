# depth and S/N per sector, and with each sector left out
import sys,pandas as pd,numpy as np,measure as M
from lc import load_star
d=pd.read_pickle('w7/pass_lists.pkl').set_index('tic')
for x in map(int,sys.argv[1:]):
    q=d.loc[x];_,segs=load_star(x,[],'w7/lc');c=M.clean_masked(segs,'det',q.p,q.t0,q.dur)
    f=lambda C:M.box(*(np.concatenate([a[k] for a in C]) for k in(1,2,3)),q.p,q.t0,q.dur)[:2]
    a,e=f(c);print(x,'P %.4f dur %.1f h'%(q.p,q.dur*24),'all: %.0f ppm, S/N %.1f'%(1e6*a,a/e))
    for i,s in enumerate(c):
        try: b=f([s]);o=f(c[:i]+c[i+1:]);print('  S%-3d %6.0f +- %4.0f   without it: %5.0f ppm S/N %.1f'%(s[0],1e6*b[0],1e6*b[1],1e6*o[0],o[0]/o[1]))
        except Exception as z: print('  S',s[0],'no transit in data')
