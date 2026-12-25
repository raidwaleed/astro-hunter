# do Gaia and Pan-STARRS prefer the ZTF spin-down? predictive test with no re-tuning, plus one joint fit
import numpy as np,pandas as pd
src=open('ext2.py').read().split("p0=fund(Z,f,fd)")[0]; exec(src)
q=np.load('ztfpost.npz'); F2,D2,H=q['F2'],q['D2'],q['H']; i,j=np.unravel_index(H.argmin(),H.shape); f,fd=F2[i],D2[j]
def clip(D):
    k=np.ones(len(D),bool)
    for b in set(D.b):
        m=(D.b==b).values; v=D.mag.values[m]; md=np.median(v); k[m]=abs(v-md)<4*1.4826*np.median(abs(v-md))+1e-9
    return D[k&(D.e.values<.35)]
Gs=clip(G); Ps=clip(P); Pg=Ps[Ps.b.isin(['ps1','ps2','ps3'])]
sets=[('Gaia G',Gs[Gs.b=='G']),('Gaia G+BP',Gs[Gs.b!='RP']),('PS1 g,r,i',Pg),('PS1 all',Ps)]
for n,D in sets:
    a=fund(D,f,fd); print('%-10s N=%d amp %.2f+- phase %.3f+-%.3f (expected 0.61) gain %.1f  scatter %.2f'%(n,len(D),a[2],a[0],a[1],a[3],a[4]))
# gain at the predicted phase only (1 free amplitude), against 4000 random (f,fd) that are NOT the solution
rng=np.random.default_rng(3)
def g1(D,f,fd,p):
    X=D.t.values-T0; m=D.mag.values; bs=sorted(set(D.b)); O=[(D.b.values==b)*1. for b in bs]
    for h in(1,2): O+=[np.cos(2*np.pi*h*X/Po),np.sin(2*np.pi*h*X/Po)]
    w=1/np.hypot(D.e.values,.19); Q,_=np.linalg.qr((np.array(O)*w).T); Y=m*w; Y=Y-Q@(Q.T@Y); t_=np.cos(2*np.pi*(f*X+.5*fd*X*X-p))*w; t_=t_-Q@(Q.T@t_); return (t_@Y)/np.sqrt(t_@t_)
for n,D in sets:
    r=np.array([g1(D,f+rng.uniform(-3,3),rng.uniform(-8,8)/span**2,rng.uniform()) for _ in range(4000)]); v=g1(D,f,fd,.611); print('%-10s strength at the predicted moment %.2f sigma; random clocks reach it %.2f%% of the time (their scatter %.2f)'%(n,v/r.std(),100*(r>=v).mean(),r.std()))
D=pd.concat([Gs[Gs.b=='G'],Pg]); r=np.array([g1(D,f+rng.uniform(-3,3),rng.uniform(-8,8)/span**2,rng.uniform()) for _ in range(4000)]); v=g1(D,f,fd,.611); print('both together %.2f sigma, %.3f%%'%(v/r.std(),100*(r>=v).mean()))
