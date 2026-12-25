import io,contextlib,numpy as np
src=open('/tmp/claude-0/s/692694774942/scratchpad/deep/more/win.py').read().split("print('half-season windows")[0]; exec(src)
def best2(m,kd):   # finer; kd: allow slowdown
    b=(9e9,)
    for g in (np.linspace(-9,5,113) if kd else [0.]):
        for k in np.linspace(-1.5,1.5,301):
            p=2*np.pi*((f+k/2741)*x[m]+.5*g/2741**2*x[m]**2); B=np.array([np.cos(p),np.sin(p),np.ones(m.sum())])/s[m]; Q,_=np.linalg.qr(B.T); Y=q[m]/s[m]; v=((Y-Q@(Q.T@Y))**2).sum()
            if v<b[0]: b=(v,k,g)
    return b
from multiprocessing import Pool
rng=np.random.default_rng(5); m0=yr<2023; te=yr>=2023
def job(a):
    kd,seed=a; m=m0.copy()
    if seed: ix=np.random.default_rng(seed).choice(np.where(m0)[0],m0.sum()); 
    else: ix=np.where(m0)[0]
    B_=(9e9,)
    X,Y,S=x[ix],q[ix],s[ix]
    for g in (np.linspace(-8,0,33) if kd else [0.]):
        for k in np.linspace(-1.2,1.2,121):
            p=2*np.pi*((f+k/2741)*X+.5*g/2741**2*X**2); A=np.array([np.cos(p),np.sin(p)])/S; N=np.linalg.inv(A@A.T); c=N@(A@(Y/S)); v=((Y/S-c@A)**2).sum()
            if v<B_[0]: B_=(v,k,g,pm(c))
    F_,D_=f+B_[1]/2741,B_[2]/2741**2; r=ph(te,F_,D_); return B_[2]/2741**2/86400**2*1e17,((r[0]-B_[3]+.5)%1)-.5,r[1],r[2]
if __name__=='__main__':
    with Pool(4) as P:
        for kd,nm in((1,'with slowdown'),(0,'constant clock')):
            R=P.map(job,[(kd,0)]+[(kd,i) for i in range(1,41 if kd else 13)]); R=np.array(R); print('%s fitted to 2018-2022 only: rate %.2f +- %.2f; pulse in 2023-2025 arrives %+.3f cycle from the prediction (own error %.3f, prediction error %.3f), half-range %.2f'%(nm,R[0,0],R[1:,0].std(),R[0,1],R[0,2],R[1:,1].std(),R[0,3]))
