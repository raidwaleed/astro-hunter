# is the full cycle 2/f? nested test with within-season shuffles of residuals, all bands together
from ana import *
n=sys.argv[1]; f=float(sys.argv[2]); T0=58500.
G=gaia(n); L=ztf(n); D={}
for l in L:
    b=l[1]; D.setdefault(b,[[],[],[]]); D[b][0].append(l[2]+69.184/86400); D[b][1].append(l[3]); D[b][2].append(np.full(len(l[3]),1/np.var(l[3])))
D={b:[np.concatenate(x) for x in v] for b,v in D.items()}
for b in ('g','bp','rp'): D['G_'+b]=[G[b][0],G[b][1],np.full(len(G[b][1]),1/np.var(G[b][1]))]
R={}
for b,(t,y,w) in D.items():
    c,x,C=ls(t-T0,y,w,f); A=np.array([np.ones_like(t),np.cos(2*np.pi*f*(t-T0)),np.sin(2*np.pi*f*(t-T0))]).T; r=y-A@c; w=np.full(len(t),1/np.var(r)); R[b]=(t,r,w)
def gain(ff,R): return {b:(w*(r-r.mean())**2).sum()-ls(t-T0,r,w,ff)[1] for b,(t,r,w) in R.items()}
for m in (0.5,1.5,2,1/3,3):
    g=gain(m*f,R); print(n,'extra power at %.3f f'%m,{b:round(v,1) for b,v in g.items()},'sum %.1f (dof %d)'%(sum(g.values()),2*len(g)))
for b,(t,r,w) in R.items():
    c,x,C=ls(t-T0,r,w,f/2); print('   f/2',b,'amp %.4f+-%.4f ph %.3f+-%.3f'%(np.hypot(c[1],c[2]),C[1,1]**.5,(np.arctan2(-c[2],c[1])/2/np.pi)%1,C[1,1]**.5/np.hypot(c[1],c[2])/6.283))
rng=np.random.default_rng(0); keys=list(R); m=[]
for k in range(4000):
    ff=0.5*f+rng.uniform(-3,3) ; m.append(sum(gain(ff,{b:R[b] for b in ('zg','zr','G_g')}).values()))
g=gain(f/2,{b:R[b] for b in ('zg','zr','G_g')}); print('  random freq within 3/d of f/2: max of 4000 %.1f, 99.9%% %.1f, at f/2 %.1f'%(max(m),np.percentile(m,99.9),sum(g.values())))
