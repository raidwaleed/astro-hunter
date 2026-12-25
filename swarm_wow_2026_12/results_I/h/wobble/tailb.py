import sys,time; from conf import *
for a in sys.argv[2:]:
    n=int(a); o,_=load(n); w=windows(o['t']); W=w[-1]+1; N=len(w); f,c,c0=scan(o); b=best(f,c,c0,N); rng=np.random.default_rng(int(time.time()*1e6)%2**32); L_=[];G=[]; T=time.time()
    while time.time()-T<float(sys.argv[1]):
        k=len(L_)%2; off=rng.uniform(-60,60,W)[w] if k else np.zeros(N); sg=rng.choice([-1,1],W)[w]
        f2,c2,c02=scan(o,t=o['t']+off,y=o['y']*sg); z=best(f2,c2,c02,N); L_.append(z[1]);G.append(z[4]-z[1])
    L_,G=np.array(L_),np.array(G); u=np.quantile(L_,.1); ex=u-L_[L_<u]; p=0.1*np.exp(-(u-b[1])/ex.mean())
    print(n,'lp %.2f gap %.2f'%(b[1],b[4]-b[1]),'scrambles',len(L_),'lp as good',(L_<=b[1]).sum(),'min %.2f'%L_.min(),'exp-tail p %.1e  x8441 objects = %.2f'%(p,p*8441),'gap as good %d'%(G>=b[4]-b[1]).sum(),'joint exceed (lp<=obs+1 & gap>=obs-1) %d'%((L_<=b[1]+1)&(G>=b[4]-b[1]-1)).sum(),flush=True)
