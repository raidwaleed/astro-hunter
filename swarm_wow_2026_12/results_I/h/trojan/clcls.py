import sys,numpy as np
from classify import *
from cls_pro import state
def one(name,P,dt,gapmin=20):
    X=np.load('cl_'+name.replace(' ','_')+'.npy'); n=X.shape[0]//2
    c,M=bary(X); a,e,i,O,w,Ma=elems(X,c[:,None],M); L=O+w+Ma; phi=L-L[:,[P]]; R=[]
    for j in range(5,X.shape[1]):
        ph=phi[:,j]; st=int(500/dt); l=r=n; go=True
        while go:
            go=False
            for s in (1,-1):
                l2,r2=(l,min(r+st,2*n)) if s==1 else (max(l-st,0),r)
                if (l2,r2)!=(l,r) and gap(ph[l2:r2+1])[0]>=gapmin: l,r=l2,r2; go=True
        k=int(5000/dt); now=ph[max(n-k,0):n+k+1]; R.append(((n-l)*dt/1e3,(r-n)*dt/1e3,state(ph[l:r+1]),state(now),360-gap(now)[0]))
    T=n*dt/1e3; b=np.array([r[0] for r in R]); f=np.array([r[1] for r in R]); from collections import Counter
    print(f'{name}: N={len(R)} T={T} kyr; coorbital all fwd {np.mean(f>=T-.6):.2f} all back {np.mean(b>=T-.6):.2f} both {np.mean((f>=T-.6)&(b>=T-.6)):.2f}; fwd pct5/50/95 {np.percentile(f,[5,50,95])} back {np.percentile(b,[5,50,95])}')
    print('   nominal',R[0],' type full',Counter(r[2] for r in R),' type +-5kyr',Counter(r[3] for r in R)); return R
if __name__=='__main__':
    for s in sys.argv[2:]: n,p=s.split(':'); one(n,PL[p],float(sys.argv[1]))
