from a import *
from scipy.optimize import minimize
tic=int(sys.argv[1]); NH=int(sys.argv[2]); combs=eval(sys.argv[3]); skip=eval(sys.argv[4])  # combs {f0:(kmin,kmax)}
fo,T0=np.load(f'orb_{tic}.npy'); L=load(tic); B={s:bin5(*v) for s,v in L.items() if s not in skip}
print('forb %.6f'%fo)
def flist(f0s): return [f+k*fo for f,(a,b) in zip(f0s,combs.values()) for k in range(a,b+1)]
keep={}
for s,(t,y) in B.items():
    t,y,r=orbres(t,y,fo,NH)
    def cost(f0s):
        A=design(t,flist(f0s),1); return np.sum((r-A@lsq(A,r))**2)/r.var()
    m=minimize(cost,list(combs),method='Nelder-Mead',options=dict(xatol=2e-5,fatol=1e-3,initial_simplex=np.array([list(combs)]+[[f+(.004 if i==j else 0) for i,f in enumerate(combs)] for j in range(len(combs))])))
    f0=m.x; A=design(t,flist(f0),1); c=lsq(A,r); rr=r-A@c
    sg=[np.sqrt(6)/np.pi/np.ptp(t)*rr.std()*3/np.sqrt(len(t))/1e-3 for _ in f0]
    amp=np.hypot(c[1::2],c[2::2])*1e3
    print('S',s,'f0',np.round(f0,5),'2*f1-f2 %.5f'%(2*f0[0]-f0[1] if len(f0)>1 else 0),'rms before/after %.2f %.2f'%(r.std()*1e3,rr.std()*1e3))
    i=0
    for f,(a,b) in zip(f0,combs.values()): print('   %.3f'%f,' '.join(f'{k}:{x:.2f}' for k,x in zip(range(a,b+1),amp[i:i+b-a+1]))); i+=b-a+1
    keep[s]=(t,y,r,f0,flist(f0),c)
# amplitude & phase vs orbital phase, for each comb: remove others, fit f0 in phase bins with phase referred to T0
nb=20
for j,f in enumerate(combs):
    print('comb',f); 
    for s,(t,y,r,f0,fl,c) in keep.items():
        A=design(t,fl,1); n=[(b-a+1) for a,b in combs.values()]; i0=1+2*sum(n[:j]); i1=i0+2*n[j]
        c2=c.copy(); c2[i0:i1]=0; q=r-A@c2; ph=((t-T0)*fo+.5/nb)%1; k=(ph*nb).astype(int); am=[];pp=[];er=[]
        for b in range(nb):
            g=k==b; D=np.array([np.ones(g.sum()),np.cos(2*np.pi*f0[j]*(t[g]-t[0])),np.sin(2*np.pi*f0[j]*(t[g]-t[0]))]).T
            cc=np.linalg.lstsq(D,q[g],rcond=None)[0]; am.append(np.hypot(cc[1],cc[2])*1e3); pp.append(np.degrees(np.arctan2(-cc[2],cc[1])))
        pp=np.array(pp); pp=(pp-pp[nb//4]+180)%360-180
        print(' S%d'%s,'A',' '.join('%.1f'%x for x in am)); print('     ph',' '.join('%4d'%x for x in pp))
    lc=np.array([np.mean(np.concatenate([v[1][((((v[0]-T0)*fo+.5/nb)%1)*nb).astype(int)==b] for v in keep.values()])) for b in range(nb)])
print('flux',np.round(lc,3))
# out of eclipse only: is the comb still there? chi2 single-frequency vs comb outside eclipse
for s,(t,y,r,f0,fl,c) in list(keep.items())[-1:]:
    ph=((t-T0)*fo+.5)%1-.5; g=(np.abs(ph)>0.12)&(np.abs(np.abs(ph)-.5)>0.12)
    for lab,F in (('single',list(f0)),('k+-1',[f+k*fo for f in f0 for k in(-1,0,1)]),('k+-2',[f+k*fo for f in f0 for k in(-2,-1,0,1,2)])):
        A=design(t[g],F,1); print('out-of-eclipse S',s,lab,'rms %.3f mmag'%((r[g]-A@lsq(A,r[g])).std()*1e3), 'n',g.sum(),'raw %.3f'%(r[g].std()*1e3))
