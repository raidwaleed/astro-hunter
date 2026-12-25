import sys,numpy as np
exec(open('fold.py').read().split('def depth')[0])
P=1.0960185;fo=1/P;f0=19.4933
p,cr,t,f=[x for x in load(277565268) if x[0].endswith(sys.argv[1]+'.fits')][0]
b=np.floor(t*1440/6);u,i=np.unique(b,return_inverse=True);n=np.bincount(i);t=np.bincount(i,t)/n;f=np.bincount(i,f)/n
for it in range(4):
    T=t-t.mean();A=np.c_[np.ones_like(t),T,T**2,*[g(2*np.pi*k*fo*T) for k in range(1,31) for g in(np.cos,np.sin)]]
    q=np.linalg.lstsq(A,f,rcond=None)[0];r=f-A@q;g=abs(r)<5*1.48*np.median(abs(r));t,f=t[g],f[g]
T=t-t.mean();m=(A@q);x=np.linspace(0,P,400);H=np.array([sum(q[3+2*(k-1)]*np.cos(2*np.pi*k*fo*z)+q[4+2*(k-1)]*np.sin(2*np.pi*k*fo*z) for k in range(1,31)) for z in x]);z0=x[H.argmin()]
ph=((T-z0)/P)%1;r=r[g]*1e3
def comb(f0):  # joint fit of comb k=-4..4, then amplitude against orbital phase
    out=[]
    for c in np.arange(0,1,.1):
        w=abs((ph-c+.5)%1-.5)<.06;B=np.c_[np.cos(2*np.pi*f0*T[w]),np.sin(2*np.pi*f0*T[w])];s=np.linalg.lstsq(B,r[w],rcond=None)[0];out.append((np.hypot(*s),np.degrees(np.arctan2(*s[::-1]))))
    return out
print(p,'phase 0,.1,...'); o=comb(f0);print(' amp',[round(a,2) for a,_ in o]);print(' phase',[int(b) for _,b in o])
nul=[max(a for a,_ in comb(z))-min(a for a,_ in comb(z)) for z in np.random.default_rng(2).uniform(15,30,60)];print(' amp range real %.2f, 60 random freq median %.2f max %.2f'%(max(a for a,_ in o)-min(a for a,_ in o),np.median(nul),max(nul)))
