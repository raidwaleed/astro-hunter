from a import *
tic=int(sys.argv[1]); P0=float(sys.argv[2]); NH=int(sys.argv[3])
L=load(tic); B={s:bin5(*v) for s,v in L.items()}
# period: maximise harmonic power, joint
allt=np.concatenate([b[0] for b in B.values()]); ally=np.concatenate([b[1]-np.median(b[1]) for b in B.values()])
best=None
span=np.ptp(allt); fs=1/P0+np.linspace(-1,1,1201)*0.01
def ch(f,N=8):
    # phase-bin dispersion
    ph=(allt*f)%1; k=(ph*200).astype(int); n=np.bincount(k,minlength=200); m=np.bincount(k,ally,minlength=200)/np.maximum(n,1)
    return np.sum((ally-m[k])**2)
lo=np.array([ch(f) for f in fs]); f=fs[lo.argmin()]
for w in (2e-3,2e-4,3e-5):
    g=f+np.linspace(-w,w,401); q=np.array([ch(x) for x in g]); f=g[q.argmin()]
fo=f; k=((allt*fo%1)*200).astype(int); m=np.bincount(k,ally,minlength=200)/np.bincount(k,minlength=200)
T0=(m.argmin()+.5)/200/fo; print('forb',fo,'P',1/fo,'T0',T0,'min',m.min(),'max',m.max(),'at phase .5',np.roll(m,-m.argmin())[95:106].mean().round(5))
np.save(f'orb_{tic}.npy',[fo,T0])
fr=np.arange(3,75,0.01)
for s,(t,y) in B.items():
    t,y,r=orbres(t,y,fo,NH); rr=r.copy(); pk=[]
    for i in range(14):
        p=spec(t,rr,fr); j=p.argmax(); ff=fr[j]; g=np.linspace(ff-.01,ff+.01,41); q=spec(t,rr,g); ff=g[q.argmax()]; pk.append(ff)
        A=design(t,pk,1); c=lsq(A,r); rr=r-A@c
    a=np.hypot(c[1::2],c[2::2])*1e3; print('S',s,'rms res %.2f mmag'%(r.std()*1e3),' '.join(f'{x:.3f}:{b:.2f}({x/fo%1:.3f})' for x,b in zip(pk,a)),flush=True)
