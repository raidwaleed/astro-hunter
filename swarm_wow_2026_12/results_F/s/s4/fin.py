from ana import *
import numpy as np
T0=58900.
for n,f0,hs in (('J2022',162.5650629,(1,)),('J0353',24.71403935,(1,2)),('J1620',59.002182,(1,))):
    L=ztf(n); G=gaia(n); D=[]
    S={}
    for l in L: S.setdefault(l[1],[]).append(l)
    for b,q in S.items(): D.append((np.concatenate([l[2] for l in q])+69.184/86400-T0,np.concatenate([l[3] for l in q])))
    for b in G: D.append((G[b][0]-T0,G[b][1]))
    def model(p,r=False):
        f=f0+p[0]*1e-5; fd=p[1]*1e-9; k=2; out=[]
        for t,y in D:
            ph=f*t+.5*fd*t*t; A=np.array([np.ones_like(t)]+[g(2*np.pi*h*ph) for h in hs for g in (np.cos,np.sin)]).T
            c=np.linalg.lstsq(A,y,rcond=None)[0]; x=y-A@c; out.append(x/W[len(out)])
        return np.concatenate(out)
    W=[1]*len(D); # scale
    res=[]
    for i,(t,y) in enumerate(D):
        ph=f0*t; A=np.array([np.ones_like(t)]+[g(2*np.pi*h*ph) for h in hs for g in (np.cos,np.sin)]).T; res.append(np.std(y-A@np.linalg.lstsq(A,y,rcond=None)[0]))
    W=res
    s1=least_squares(lambda p:model([p[0],0]),[0.]); e1=1/np.sqrt((s1.jac**2).sum()); f=f0+s1.x[0]*1e-5
    s=least_squares(model,[0.,0.],x_scale=[1,1],diff_step=1e-3); C=np.linalg.inv(s.jac.T@s.jac)
    P=1/f; print(n,'P=%.8f +- %.8f min; Pdot=%.2e +- %.2e s/s'%(1440/f,1440/f**2*e1*1e-5,-s.x[1]*1e-9/f**2,C[1,1]**.5*1e-9/f**2))
# leakage: neighbour of J2022
d=pd.read_csv('gaia_2058001307220831744.csv'); t=d.g_obs_time+55197-20/86400; F=d.g_flux; k=np.isfinite(F)&(abs(F-F.median())<5*1.4826*(F-F.median()).abs().median()); t=t[k].values-58500; y=(F[k]/F[k].median()).values-1
c,x,C=ls(t,y,np.full(len(t),1/np.var(y)),162.5650629); print('neighbour n',len(t),'flux',F.median(),'amp at P %.3f +- %.3f'%(np.hypot(c[1],c[2]),C[1,1]**.5),'rms',np.std(y))
