"""independent check: IAS15, all 8 planets as separate bodies, +-15 kyr, 10 clones of 797068; angle also with WHFast"""
from clones import *; from classify import gap
ep,S,_=clones('797068',10,seed=7); s=planets.get(ep)
for sg in (1,-1):
    sim,sun=base(ep,inner=False)
    X,w=run([q+sun for q in S],sim,sg*15000,300)
    m=np.array([MSUN]+MG); c=(X[:,:5]*m[None,:,None]).sum(1)/m.sum(); a,e,i,O,wp,Ma=elems(X,c[:,None],m.sum()); L=O+wp+Ma; ph=np.degrees(np.mod(L-L[:,[3]],2*np.pi))
    print(sg,'wall',round(w),'gaps',[round(gap(np.radians(ph[:,j]))[0]) for j in range(5,15)]); print('phi nominal each 500yr',ph[::10,5].round().astype(int)); print('a-aU',(a[::10,5]-a[::10,3]).round(2))
    print('min dist sampled AU',np.linalg.norm(X[:,5]-X[:,3],axis=1)[...,None].min() if 0 else np.linalg.norm(X[:,5:,:3]-X[:,[3],:3],axis=-1).min(0).round(2))
