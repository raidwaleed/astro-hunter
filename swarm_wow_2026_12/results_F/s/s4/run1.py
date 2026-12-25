from per import *
import sys
n=sys.argv[1]; L=ztf(n)
t0=58200
g=[l for l in L]
for sel in ('zg','zr','zi','all'):
    q=[l for l in g if sel=='all' or l[1]==sel]
    if not q: continue
    t=np.concatenate([l[2] for l in q])-t0; y=np.concatenate([l[3] for l in q])
    # error: use scatter
    w=np.concatenate([np.full(len(l[3]),1/np.var(l[3])) for l in q])
    T=np.ptp(t); df=1/(6*T); fmax=300.; nf=int((fmax-3)/df)
    P=power(t,y,w,3.,df,nf); f=3+df*np.arange(nf)
    o=np.argsort(P)[::-1]; got=[]
    for i in o:
        if all(abs(f[i]-x)>3/T for x in got): got.append(f[i]); print(n,sel,len(t),'f=%.6f P=%.6f min  dchi2=%.1f'%(f[i],1440/f[i],P[i]),'offset from top %.4f'%(f[i]-got[0]))
        if len(got)>5: break
    # null
    rng=np.random.default_rng(1); m=[]
    for k in range(int(sys.argv[2])):
        ys=np.concatenate([rng.permutation(l[3]) for l in q]); m.append(power(t,ys,w,3.,df,nf).max())
    if m: print('  shuffle max',np.round(sorted(m)[-5:],1),'N',len(m),flush=True)
