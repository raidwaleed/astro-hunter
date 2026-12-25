import numpy as np
src=open('/tmp/claude-0/s/692694774942/scratchpad/deep/pdot.py').read().split("print('N',len(y)")[0].replace("for _ in range(4):","for _ in range(0):"); exec(src)
z=np.load('/tmp/claude-0/s/692694774942/scratchpad/deep/pd.npz'); f,fd=float(z['f']),float(z['fd']); s=np.load('/tmp/claude-0/s/692694774942/scratchpad/deep/s.npy')
C,A=design(f,fd); co,*_=np.linalg.lstsq((np.vstack([C,A])/s).T,y/s,rcond=None); q=y-co[:len(C)]@C; yr=2018+(d.t.values-58119)/365.25
pm=lambda c:(np.arctan2(-c[1],-c[0])/2/np.pi)%1
def ph(m,f,fd): p=2*np.pi*(f*x[m]+.5*fd*x[m]**2); B=np.array([np.cos(p),np.sin(p)])/s[m]; N=np.linalg.inv(B@B.T); c=N@(B@(q[m]/s[m])); a=np.hypot(*c); return pm(c),np.sqrt(N[0,0])/a/2/np.pi,a,np.sqrt(N[0,0])
print('half-season windows, clock = slowdown model (expected phase 0.105)'); 
for a in range(2018,2026):
    t_=np.median(yr[(yr>=a)&(yr<a+1)])
    for nm,m in(('early',(yr>=a)&(yr<t_)),('late',(yr>=t_)&(yr<a+1))):
        r_=ph(m,f,fd); print(a,nm,m.sum(),'phase %.3f +- %.3f  half-range %.3f +- %.3f'%r_)
def best(m):
    b=(9e9,)
    for k in np.linspace(-1.2,1.2,97):
        for g in np.linspace(-9,5,57):
            p=2*np.pi*((f+k/2741)*x[m]+.5*g/2741**2*x[m]**2); B=np.array([np.cos(p),np.sin(p),np.ones(m.sum())])/s[m]; Q,_=np.linalg.qr(B.T); Y=q[m]/s[m]; v=((Y-Q@(Q.T@Y))**2).sum()
            if v<b[0]: b=(v,k,g)
    return b
print('rate from part of the data (1e-17 Hz/s)')
for nm,m in(('2018-2022',yr<2023),('2018-2023',yr<2024),('2018-2024',yr<2025),('2020-2025',yr>=2020),('2021-2025',yr>=2021)):
    b=best(m); g=b[2]/2741**2/86400**2; F_=f+b[1]/2741; D_=b[2]/2741**2; print(nm,m.sum(),'%.2f'%(g*1e17),end='  '); 
    o=~m
    p0=ph(m,F_,D_)[0]; r_=ph(o,F_,D_); print('phase in fitted part %.3f; left-out part %.3f +- %.3f, half-range %.2f'%(p0,*r_[:3]))
