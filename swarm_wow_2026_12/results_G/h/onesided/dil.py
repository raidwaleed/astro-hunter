"""For each lead: (a) comb variance explained vs 300 wrong orbital frequencies with the strongest peak kept as base (null);
(b) dilution test: single-frequency signal scaled by pulsator share vs comb, using all data and out-of-conjunction data only"""
from vet2 import *
L=[(277565268,1.096021,20.4058),(277565268,1.096021,9.7468),(428942240,1.053097,9.4333),(8669966,3.394316,13.6213),(459789367,.687377,51.2765),(66744681,1.570103,11.3419)]
I=pd.read_csv('idxs.csv')
def dc(t,F): return np.concatenate([[np.cos(2*np.pi*x*t),np.sin(2*np.pi*x*t)] for x in F]).T
def one(a):
    tic,P,f0=a;out=[]
    J=I[I.tic==tic]; J=J.iloc[-2:] if tic!=8669966 else J.iloc[[0,-1]]
    for fn,s in zip(J.file,J.sector):
        t,y,h=load(fetch(fn));t,r,_=clean(t,y,P);T=t[-1]-t[0];b=t-t.mean()
        # base frequency tuned
        fs=f0+np.linspace(-.5,.5,41)/T;f=fs[np.argmin([np.var(r-(M:=dc(b,[x]))@LS(M,r)[0]) for x in fs])]
        M=dc(b,[f]);r1=r-M@LS(M,r)[0];A0=np.hypot(*LS(M,r)[0])
        ks=[k for k in range(-4,5) if k]
        # matched power at base+k*fo via FFT-grid interpolation
        fq,A=aspec(t,r1,16);df=fq[1]
        pw=lambda fo:sum(A[int(round((f+k*fo)/df))]**2 for k in ks if f+k*fo>3)
        g=np.random.default_rng(tic+s);w=g.uniform(.6,1.6,1500)/P
        for q in (1,.5,2,1.5,2/3.,4/3.,.75,1.25,.8): w=w[abs(w-q/P)>1.2/T]
        z=np.array([pw(x) for x in w[:1000]]);S=pw(1/P)
        # dilution prediction: amplitude ~ 1/(1+y) relative or drop only in eclipses -> restrict to phases away from conjunctions
        c=harm(t,P,y[:len(t)] if False else r,1)
        ph=np.arange(400)/400;yy=np.interp(t,*load.__call__(fetch(fn))[:2]) if False else None
        t2,y2,_=load(fetch(fn));M2=harm(t2,P,y2,12);cc=LS(M2,y2)[0];curve=harm(ph*P,P,ph,12)@cc;p0=ph[curve.argmin()]
        x=((t/P-p0)%1);out_=((x>.12)&(x<.38))|((x>.62)&(x<.88))
        # out of eclipse: constant-amplitude fit vs quadrature halves
        q=[]
        for lo,hi in ((.12,.25),(.25,.38),(.62,.75),(.75,.88),(.42,.58),(-.08,.08)):
            m=((x>=lo)&(x<hi)) if lo>=0 else ((x>1+lo)|(x<hi));q.append(LS(dc(b[m],[f]),r[m])[0]@np.array([1,-1j]))
        q=np.array(q);tot=np.sqrt(np.sum(A[[int(round((f+k/P)/df)) for k in ks if f+k/P>3]]**2))/A0
        depth=(np.max(curve)-np.min(curve))
        out.append((tic,s,round(f,4),'comb power true/median wrong %.1f, wrong>=true %d/%d'%(S/np.median(z),np.sum(z>=S),len(z)),'sidelobe rms/central %.2f vs LC range %.2f'%(tot,depth),'complex amp(ppm) at phases .12-.25,.25-.38,.62-.75,.75-.88,.42-.58,-.08-.08:',np.round(abs(q)*1e6).astype(int).tolist(),np.round(np.degrees(np.angle(q/q[0]))).astype(int).tolist()))
    return out
for a in L:
    for o in one(a): print(*o,flush=True)
