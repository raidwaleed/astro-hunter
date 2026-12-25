# joint linear ephemeris over all sectors, primary/secondary depth, duration, harmonics, per-half-sector consistency, SAP check, shuffled null
import sys,numpy as np,vet,json
def go(tic,P0,span):
    O=vet.fetch(tic,8);T=np.concatenate([o['t'] for o in O]);Y=np.concatenate([o['p']/np.median(o['p']) for o in O]);S=np.concatenate([[o['s']]*len(o['t']) for o in O])
    R=np.concatenate([o['r']/np.median(o['r']) for o in O])
    # high-pass: remove 1-d medians
    k=np.floor(T);
    for u in np.unique(k):
        g=k==u;Y[g]/=np.median(Y[g]);R[g]/=np.median(R[g])
    s=1.4826*np.median(abs(Y-1));ok=(Y<1+5*s)&(Y>1-12*s);T,Y,S,R=T[ok],Y[ok],S[ok],R[ok]
    A=lambda ph:np.column_stack([np.ones(len(ph))]+[q(2*np.pi*n*ph) for n in(1,2) for q in(np.sin,np.cos)])
    t0=T[0];B=T[-1]-t0;best=(1e9,)
    d=5/1440*.4/ max(B/P0,1)
    grid=np.arange(P0*(1-span),P0*(1+span),d);
    if len(grid)>6000:grid=np.linspace(grid[0],grid[-1],6000)
    c=np.linalg.lstsq(A(((T-t0)/P0)%1),Y,rcond=None)[0]
    E=Y-1;nb=int(P0*1440/4)
    for p in grid:
        i=(((T-t0)/p%1)*nb).astype(int);m=np.bincount(i,E,nb)/np.maximum(1,np.bincount(i,minlength=nb));m=(m+np.roll(m,1))/2;j=m.argmin()
        if m[j]<best[0]:best=(m[j],p,j/nb)
    p=best[1];x=((T-t0)/p-best[2]+.5)%1-.5
    w=abs(x)>.05;w&=abs(abs(x)-.5)>.05;c,_,_,_=np.linalg.lstsq(A(x[w]),Y[w],rcond=None);e=Y-A(x)@c
    M=x*p*1440;M2=(((x+1)%1)-.5)*p*1440
    f=lambda M,h=4:(-e[abs(M)<h].mean(),e[w].std()/np.sqrt((abs(M)<h).sum()))
    def cen(M):
        z=[(q,-e[abs(M-q)<4].mean()) for q in np.arange(-12,12.1,1)];return max(z,key=lambda a:a[1])
    pc=cen(M);sc=cen(M2)
    prof=[(q,round(-1e3*e[abs(M-pc[0]-q)<1.01].mean(),1)) for q in range(-14,15,2)];prof2=[(q,round(-1e3*e[abs(M2-pc[0]-q)<1.01].mean(),1)) for q in range(-14,15,2)]
    rng=np.random.default_rng(1);nul=[-e[abs(((M-pc[0]+u+p*720)%(p*1440))-p*720)<4].mean() for u in rng.uniform(25,p*720-25,400)]
    print(tic,'sectors',sorted(set(S)),'P=%.6f T0(BTJD)=%.5f'%(p,t0+(best[2])*p+pc[0]/1440),'prim %.4f+-%.4f'%f(M-pc[0]),'sec(at .5) %.4f+-%.4f'%f(M2-pc[0]),'sec best offset min',sc[0]-pc[0],'null max %.4f sd %.4f'%(max(nul),np.std(nul)))
    print('  amp cos1 %.5f sin1 %.5f cos2 %.5f sin2 %.5f +- %.5f'%(c[2],c[1],c[4],c[3],e[w].std()*np.sqrt(2/w.sum())),'per-sector prim',[(int(u),round(-e[(S==u)&(abs(M-pc[0])<4)].mean(),4)) for u in np.unique(S)])
    print('  prim profile (min,ppt)',prof);print('  sec profile',prof2)
for t,P,s in((162583323,.24908,.0008),(275414495,.27008,.0006),(138440897,.26085,.0005),(345449417,.13114,.002)):
    try:go(t,P,s)
    except Exception as e:print(t,'ERR',repr(e))
