import numpy as np,json
import fit
from fit import *
g=segs(219422823);c=[x for x in (S.clean_segment(y,'x') for y in g) if x]
def best(c):
    r=S.search(c,1.15,.8);return r['p'],r['snr']
print('real',best(c),flush=True)
fl=[dict(y,x=2-y['x']) for y in g];print('flipped',best([x for x in (S.clean_segment(y,'x') for y in fl) if x]),flush=True)
rng=np.random.default_rng(1);out=[]
for k in range(12):
    cc=[(t+o,r,e) for (t,r,e),o in zip(c,np.cumsum(rng.uniform(0,14,len(c))))];out.append(best(cc)[1])
print('12 sector-shifted (signal left in): snr',np.round(out,1),flush=True)
# signal masked, then shuffle in 4-h blocks
out=[]
for k in range(12):
    cc=[]
    for t,r,e in c:
        r=r.copy();m=np.abs(M.phase_d(t,3.969435,2181.11))<.05;r[m]=0;n=24;b=[r[i:i+n] for i in range(0,len(r),n)];rng.shuffle(b);cc.append((t,np.concatenate(b),e))
    out.append(best(cc)[1])
print('12 block-shuffled snr',np.round(out,1),flush=True)
# host test: a/R expected for each possible host, impact parameter free, dilution irrelevant to shape
pp,tt,dur=3.969435,2181.11,.057
cm=M.clean_masked(g,'x',pp,tt,dur);t,r,e=(np.concatenate([x[k] for x in cm]) for k in (1,2,3));x=M.phase_d(t,pp,tt);k=abs(x)<.2;x,y,ee=x[k],r[k]+1,e[k]
for name,R,Ms,frac in (('A (G 12.09)',1.15,.82,1),('close comp (G 15.80)',.55,.58,.045),('bg star (G 16.90)',1.0,.95,.012),('wide comp (G 16.09)',.5,.54,.035)):
    pm=batman.TransitParams();pm.per=pp;pm.ecc=0;pm.w=90;pm.limb_dark='quadratic';pm.u=[.25,.25];pm.t0=0;pm.a=4.2083*pp**(2/3)*(Ms/R**3)**(1/3)
    def mod(q):
        pm.t0=q[0];pm.rp=q[1];pm.inc=np.degrees(np.arccos(min(1,q[2]/pm.a)));l=batman.TransitModel(pm,x,supersample_factor=5,exp_time=10/1440).light_curve(pm);return 1+frac*(l-1)+q[3]
    B=None
    for b0 in (.1,.5,.85,.95):
        for r0 in (.03,.15,.3):
            q=least_squares(lambda q:(mod(q)-y)/ee,[0,r0,b0,0],bounds=([-.1,0,0,-.01],[.1,.9,1.6,.01]),x_scale=[.01,.02,.1,1e-4])
            if B is None or q.cost<B.cost:B=q
    C=np.sqrt(np.diag(np.linalg.pinv(B.jac.T@B.jac)));print('%s a/R %.1f chi2 %.1f n %d rp/rs %.3f+-%.3f b %.2f+-%.2f Rp %.1f Re'%(name,pm.a,2*B.cost,len(y),B.x[1],C[1],B.x[2],C[2],B.x[1]*R*109.1),flush=True)
