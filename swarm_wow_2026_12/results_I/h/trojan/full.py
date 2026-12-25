from clones import *; from classify import gap
ep,S,_=clones('797068',5,seed=7)
for sg in (1,-1):
    sim,sun=base(ep,inner=True); X,w=run([q+sun for q in S],sim,sg*1000,20); m=np.array([1,0,0,0,0]+MG+[0]*5); c=(X[:,:]*m[None,:,None]).sum(1)/m.sum()
    a,e,i,O,wp,Ma=elems(X,c[:,None],m.sum()); L=O+wp+Ma; print(sg,round(w),np.degrees(np.mod(L[:,9]-L[:,7],2*np.pi))[::4].round(1))
