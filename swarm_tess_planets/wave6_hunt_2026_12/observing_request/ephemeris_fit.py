import numpy as np,measure as M
from lc import load_star
p0,t00,dur=3.233186,1.59232,.058256
m,s=load_star(276217653,[],'cache');c=M.clean_masked(s,'det',p0,t00,dur)
D=[]  # event-wise: n, dt(h), r, e, width
for x in c:
    t,r,e=x[1],x[2],x[3]
    n=np.round((t-t00)/p0);h=(t-t00-n*p0)*24
    for k in np.unique(n):
        j=(n==k)&(abs(h)<4)
        if (abs(h[j])<.8).sum()>=2:D.append((k,h[j],r[j],e[j],200/3600 if np.median(np.diff(t))<.004 else np.median(np.diff(np.sort(t[j])))*24))
own=[]
for sct,w in((11,.5),(38,1/6)):
    z=np.load(f'ho_276217653_{sct}.npz');h,r=z['h'],z['r']*1e-6;own.append((sct,h,r,w))
print('QLP events',len(D),'cycles',D[0][0],D[-1][0])
def shape(h,w,c):
    x=np.linspace(-w/2,w/2,7);return np.mean([np.clip((.70-abs(h+q-c))/.12,0,1) for q in x],0)
C=np.arange(-1,1.01,.02)
def prof(h,r,e,w):   # chi2 with free depth & level per centre: return arrays for summing at common depth
    out=[]
    for cc in C:
        f=shape(h,w,cc);wt=1/e**2;W=wt.sum();fm=(wt*f).sum()/W;rm=(wt*r).sum()/W;out.append(((wt*(f-fm)**2).sum(),(wt*(f-fm)*(r-rm)).sum()))
    return np.array(out)
Q=[(k,prof(h,r,e,w)) for k,h,r,e,w in D]
# own sectors: whole-sector fold, one point each at the mean cycle; error from out-of-transit scatter
nS={11:np.round((1610-t00)/p0),38:np.round((2347-t00)/p0)}
O=[]
for sct,h,r,w in own:
    q=abs(h)<4;e=1.4826*np.median(abs(r[q&(abs(h)>1.2)]))*np.ones(q.sum());O.append((nS[sct],prof(h[q],r[q],e,w)))
nb=np.mean([k for k,_ in Q])
def fit(Q,O):
    best=None
    for a in np.arange(-.4,.41,.02):         # shift (h) at QLP mean cycle
        for b in np.arange(-.6,.61,.03):     # extra drift (h) per 1000 cycles
            sff=sfr=0
            for k,p in Q+O:
                i=int(np.clip(round((a+b*(k-nb)/1000+1)/.02),0,100));sff+=p[i,0];sfr+=p[i,1]
            g=sfr**2/sff if sfr<0 else 0
            if best is None or g>best[0]:best=(g,a,b,-sfr/sff)
    return best
b0=fit(Q,O);print('best',b0);rng=np.random.default_rng(2);B=[]
for i in range(150):
    j=rng.integers(0,len(Q),len(Q));o=[(k,p) for k,p in O if True];B.append(fit([Q[x] for x in j],o)[1:3])
B=np.array(B);print('boot shift h',B[:,0].mean(),B[:,0].std(),'drift',B[:,1].mean(),B[:,1].std())
for n,lab in((nb,'QLP mean'),(1372,'2026-07'),(1448,'2027-03'),(1473,'2027-06')):
    x=B[:,0]+B[:,1]*(n-nb)/1000;print(lab,n,'mid BTJD %.4f'%(t00+n*p0+(b0[1]+b0[2]*(n-nb)/1000)/24),'+- %.0f min'%(60*x.std()),'vs quoted %.4f'%(3971.946+(n-1228)*3.23319))
