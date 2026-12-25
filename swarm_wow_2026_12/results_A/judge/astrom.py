import sys; sys.path.insert(0,'.')
import numpy as np
from ast_ import rd,base,design
R,c,r,x=base(rd(6061439039372024320)); A=design(R); y=R[:,3]; w=1/(R[:,4]**2+.04**2)
def sol(B): W=np.sqrt(w); k,*_=np.linalg.lstsq(B*W[:,None],y*W,rcond=None); return k,(w*(y-B@k)**2).sum()
_,x0=sol(A); w*= (len(y)-5)/x0; _,x0=sol(A); s,cc=np.sin(R[:,1]),np.cos(R[:,1])
def lock(P,Tc): ph=np.sin(2*np.pi*(R[:,0]-Tc)/P); k,x=sol(np.c_[A,ph*s,ph*cc]); return x0-x,np.hypot(*k[5:])
P,T=41.918,4081.110
print('visits',len(y),'plx %.3f'%c[2]); print('locked to transit phase dchi2 %.0f a %.3f mas; quarter orbit off %.0f'%(*lock(P,T),lock(P,T+P/4)[0]))
print('phase scan',[(round(z,2),round(lock(P,T+z*P)[0])) for z in np.arange(-.25,.26,.05)])
Ps=1/np.linspace(1/1000,1/10,6000); f=[]
for p in Ps:
    a=2*np.pi*(R[:,0]-T)/p; f.append(x0-sol(np.c_[A,np.sin(a)*s,np.sin(a)*cc,np.cos(a)*s,np.cos(a)*cc])[1])
f=np.array(f); i=f.argmax(); far=abs(1/Ps-1/Ps[i])>.0015; print('blind peak P %.2f d dchi2 %.0f; next unrelated peak %.0f at %.1f d'%(Ps[i],f[i],f[far].max(),Ps[far][f[far].argmax()]))
rng=np.random.default_rng(1); y0=y.copy(); m=[]
for _ in range(300):
    k=sol(A)[0]; pass
res=y0-A@sol(A)[0]
for _ in range(300): y=A@sol(A)[0]*0+res[rng.permutation(len(res))]; xx=sol(A)[1]; ph=np.sin(2*np.pi*(R[:,0]-T)/P); m.append(xx-sol(np.c_[A,ph*s,ph*cc])[1])
print('300 shuffles, max dchi2 at the transit phase %.0f'%max(m))
