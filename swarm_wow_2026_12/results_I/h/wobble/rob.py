import sys; from conf import *
for n in map(int,sys.argv[2:]):
    o,_=load(n); w=windows(o['t']); W=w[-1]+1; N=len(w); f,c,c0=scan(o); b=best(f,c,c0,N); P=b[0]
    p,C,mod=fitP(o,P); s=o['s']/o['sig']; r0=o['y']/o['sig']; r0=r0-s*(s@r0)/(s@s); r1=(o['y']-mod)/o['sig']; dc=np.bincount(w,r0**2-r1**2); o1=np.argsort(-dc)
    sz=np.bincount(w); print(n,SB.full_name[n],'P %.4f'%P,'window sizes top',np.sort(sz)[::-1][:8],'windows improved %d/%d'%((dc>0).sum(),W),'top3 windows share of dchi2 %.2f'%(dc[o1[:3]].sum()/dc.sum()))
    for k in (1,2,3,5):
        m=~np.isin(w,o1[:k]); q={a:np.ascontiguousarray(v[m]) for a,v in o.items()}; ww=np.unique(w[m],return_inverse=True)[1]; f1,c1,c01=scan(q,w=ww); bb=best(f1,c1,c01,m.sum()); near=np.abs(f1-1/P)<8e-4; print('   drop best',k,'windows: N',m.sum(),'best P %.4f lp %.1f; at P lp %.1f'%(bb[0],bb[1],logp(c1[near].min(),c01,m.sum())))
    rng=np.random.default_rng(11); L_=[];G=[];F=[]
    for k in range(int(sys.argv[1])):
        off=rng.uniform(-60,60,W)[w]; f2,c2,c02=scan(o,t=o['t']+off); z=best(f2,c2,c02,N); L_.append(z[1]);G.append(z[4]-z[1])
    # window-level permutation: residuals of whole windows sign-flipped and random
    S=[]
    for k in range(int(sys.argv[1])):
        sg=rng.choice([-1,1],W)[w]; f2,c2,c02=scan(o,y=o['y']*sg); z=best(f2,c2,c02,N); S.append(z[1])
    L_,G,S=map(np.array,(L_,G,S)); print('   time-scramble: lp as good %d/%d, lp&gap as good %d, median %.1f min %.1f | sign-flip by window: %d as good, median %.1f min %.1f'%((L_<=b[1]).sum(),len(L_),((L_<=b[1])&(G>=b[4]-b[1])).sum(),np.median(L_),L_.min(),(S<=b[1]).sum(),np.median(S),S.min()),flush=True)
