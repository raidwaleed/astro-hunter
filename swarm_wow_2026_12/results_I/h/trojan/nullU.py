"""null: XS58 e,i,node,peri kept, a uniform 18.2-20.3 helio, M random -> how many look co-orbital +-100 kyr"""
from clones import *
import numpy as np
j=cov('797068'); rng=np.random.default_rng(5); ep=2461200.5
S=[el2st(rng.uniform(18.2,20.3),.0866,16.13,rng.uniform(0,360),rng.uniform(0,360),rng.uniform(0,360)) for _ in range(150)]
out=[]
for sg in (-1,1):
    sim,sun=base(ep); o,w=run([s+sun for s in S],sim,sg*1e5,1000,dt=.4); out.append(o)
np.save('cl_nullU.npy',np.concatenate([out[0][::-1],out[1][1:]])); print('done',w)
