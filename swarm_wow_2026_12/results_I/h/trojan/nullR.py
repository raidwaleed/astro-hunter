"""random orbits: e,i,q-like object, a uniform +-3% round the object, M,node,peri random"""
from clones import *; from unw import *
rng=np.random.default_rng(3)
for name,res,a0,e,i in (('G3-like','6/-1',17.18,.8336,156.8),('XZ3-like','9/-2',14.19,.7819,172.1)):
    p,q=map(int,res.split('/-')); S=[el2st(a0*rng.uniform(.97,1.03),e,i,*rng.uniform(0,360,3)) for _ in range(100)]; out=[]
    for sg in (-1,1):
        sim,sun=base(T0); o,w=run([s+sun for s in S],sim,sg*20000,400,dt=.12); out.append(o)
    X=np.concatenate([out[0][::-1],out[1][1:]]); nn=400; cb,Mb=bary(X); H=elems(X,X[:,[0]],MSUN); B=elems(X,cb[:,None],Mb); R=[]
    for j in range(5,105):
        ph=angles(X,j,15,1,p,q,H,B)[0]; ph=np.where(np.isfinite(ph),ph,2.*np.arange(len(ph))); l,r=nowin(ph,nn,np.radians(330)); R.append(((nn-l)*50,(r-nn)*50,cycles(ph,l,r)/2))
    R=np.array(R); print(name,res,'random orbits librating >=1 kyr each side & >=5 cycles:',((R[:,0]>=1000)&(R[:,1]>=1000)&(R[:,2]>=5)).mean(),' >=10 kyr each side & >=20 cycles',((R[:,0]>=10000)&(R[:,1]>=10000)&(R[:,2]>=20)).mean(),flush=True)
