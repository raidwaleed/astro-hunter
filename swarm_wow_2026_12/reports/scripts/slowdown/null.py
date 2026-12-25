# how often would the best period change look this strong if the pulse were perfectly steady? inject a steady pulse, same times and noise
import numpy as np,sys
src=open('pdot.py').read().split("print('N',len(y)")[0].replace("for _ in range(4):","for _ in range(0):"); exec(src)
z=np.load('pd.npz'); f,fd=float(z['f']),float(z['fd']); s=np.load('s.npy'); span=2741.; rng=np.random.default_rng(int(sys.argv[1]))
C,A0=design(f,fd,False); C=C/s; Q,_=np.linalg.qr(C.T); 
def proj(f,g): 
    p=2*np.pi*(f*x+.5*g*x*x); B=np.array([np.cos(p),np.sin(p)])/s; B=B-(B@Q)@Q.T; q,_=np.linalg.qr(B.T); return q
F=f+np.arange(-1,1.01,.1)/span; D=np.arange(-6,6.01,.4)/span**2; K=np.array([[proj(a,b) for b in D] for a in F]) # nf,nd,N,2
def stat(m):
    Y=m/s; Y=Y-Q@(Q.T@Y); g=np.einsum('fdnk,n->fdk',K,Y); g=(g**2).sum(-1); i,j=np.unravel_index(g.argmax(),g.shape); return g.max()-g[:,np.argmin(abs(D))].max(),D[j]/86400**2
real=stat(y); print('real data: gain %.0f nudot %.2e'%real)
p0=2*np.pi*(f*x+.5*fd*x*x); co=np.linalg.lstsq((np.vstack([C*1,np.array([np.cos(p0),np.sin(p0)])/s])).T,y/s,rcond=None)[0]; orb=(C.T@co[:-2])*s; res=y-orb-co[-2]*np.cos(p0)-co[-1]*np.sin(p0); amp=np.hypot(*co[-2:])
o1=[stat(orb+amp*np.cos(2*np.pi*f*x-rng.uniform(0,6.28))+rng.permutation(res)) for _ in range(300)]; o1=np.array(o1); print('steady pulse, 300 trials: largest gain %.1f, rms nudot %.1e'%(o1[:,0].max(),o1[:,1].std()))
o2=np.array([stat(orb+amp*np.cos(2*np.pi*(f*x-.5*4.94e-17*86400**2*x*x)-rng.uniform(0,6.28))+rng.permutation(res)) for _ in range(200)]); print('injected -4.94e-17, 200 trials: recovered %.2e +- %.1e, gain %.0f+-%.0f'%(o2[:,1].mean(),o2[:,1].std(),o2[:,0].mean(),o2[:,0].std()))
