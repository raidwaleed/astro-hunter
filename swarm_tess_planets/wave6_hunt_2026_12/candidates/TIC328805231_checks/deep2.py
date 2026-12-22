import numpy as np,measure as M
from lc import load_star
P,T0=18.5057065,1615.0110208
for t in(328805231,421368582):
    m,g=load_star(t,[],'cache');print(t,'sectors',[s['sector'] for s in g],list(g[0].keys())[:12])
    A=[]
    for s in g:
        x=s['t'];y=s['det'];k=np.isfinite(x)&np.isfinite(y);x,y=x[k],y[k];y=y/np.median(y) if abs(np.median(y))>.5 else y+1
        w=np.array([np.median(y[abs(x-u)<.5]) for u in x]);y=y/w;sd=1.48*np.median(abs(y-1));A.append(np.c_[x,y,np.full(len(x),sd),np.full(len(x),s['sector'])])
    A=np.concatenate(A);n=np.round((A[:,0]-T0)/P);h=(A[:,0]-T0-n*P)*24
    for k in np.unique(n):
        q=(n==k)&(abs(h)<.8)
        if q.any():print('  epoch %d S%d BTJD %.2f sd %.4f:'%(k,A[q][0,3],T0+k*P,A[q][0,2]),' '.join('%.2f:%.3f'%(a,b) for a,b in zip(h[q],A[q][:,1])))
    f=((A[:,0]-T0)/P)%1;k0=np.minimum(f,1-f)*P*24>.8;bs=[]
    for c in np.arange(0,1,.0008):
        d=(f-c+.5)%1-.5;q=(abs(d)*P*24<.45)&k0
        if q.sum()>=3:bs.append((-(A[q][:,1]-1).mean()/(A[q][:,2].mean()/np.sqrt(q.sum())),c,-(A[q][:,1]-1).mean(),q.sum()))
    bs.sort(reverse=True);print('  other dips at the period (sig, phase, depth, n):',[tuple(round(float(v),3) for v in b) for b in bs[:4]],'phase cover',len(bs)/1250)
