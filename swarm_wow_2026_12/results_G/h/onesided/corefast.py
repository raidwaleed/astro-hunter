import numpy as np, requests, threading, time
from io import BytesIO
from astropy.io import fits
L=threading.local()
def LS(M,y,rcond=None):
    A=M.T@M;A[np.diag_indices(len(A))]*=1+1e-10
    return (np.linalg.solve(A,M.T@y),)
def fetch(fn):
    if not hasattr(L,'s'): L.s=requests.Session()
    e=None
    for k in range(4):
        try:
            r=L.s.get("https://mast.stsci.edu/api/v0.1/Download/file/?uri=mast:TESS/product/"+fn,timeout=(15,60))
            if r.status_code==200 and r.content[:6]==b'SIMPLE': return r.content
            e=r.status_code
        except requests.RequestException as x: e=x
        time.sleep(2**k)
    raise RuntimeError(f'{fn} {e}')
def load(b):
    with fits.open(BytesIO(b),memmap=False) as h:
        d=h[1].data;t=np.asarray(d['TIME'],float)
        f=np.asarray(d['PDCSAP_FLUX'],float)
        if np.isfinite(f).sum()<5000: f=np.asarray(d['SAP_FLUX'],float)
        q=np.asarray(d['QUALITY']);hd=dict(teff=h[0].header.get('TEFF'),rad=h[0].header.get('RADIUS'),tmag=h[0].header.get('TESSMAG'),ra=h[0].header.get('RA_OBJ'),dec=h[0].header.get('DEC_OBJ'),crowd=h[1].header.get('CROWDSAP'))
    g=np.isfinite(t)&np.isfinite(f)&((q&0b1000010111111)==0)
    t,f=t[g],f[g]
    f=f/np.median(f)-1;b=np.floor((t-t[0])/DT+1e-6).astype(int);w=np.bincount(b);k=w>0
    f=np.bincount(b,f)[k]/w[k]
    return t[0]+(np.flatnonzero(k)+.5)*DT,f,hd
DT=6/1440.
def aspec(t,y,over=5):
    i=np.round((t-t[0])/DT).astype(int);n=i[-1]+1
    z=np.zeros(n);z[i]=y
    N=2**int(np.ceil(np.log2(n*over)))
    A=np.abs(np.fft.rfft(z,N))*2/len(y)
    return np.arange(len(A))/(N*DT),A
def harm(t,P,y,K):
    c=[np.ones_like(t)]
    for k in range(1,K+1): a=2*np.pi*k*t/P;c+= [np.cos(a),np.sin(a)]
    return np.array(c).T
def refineP(t,y,P):
    T=t[-1]-t[0];best=None
    ps=1/(1/P+np.linspace(-.15,.15,21)/T/ (1))
    s=slice(None,None,4)
    for p in ps:
        M=harm(t[s],p,y[s],8);c,*_=LS(M,y[s],rcond=None)
        r=np.var(y[s]-M@c)
        if best is None or r<best[0]: best=(r,p)
    return best[1]
def clean(t,y,P,flo=4.):
    """remove orbital curve (phase-binned template, no assumption on harmonics above flo) then high-pass"""
    g=np.abs(y-np.median(y))<20*np.std(y); t,y=t[g],y[g]
    P=refineP(t,y,P)
    K=min(40,int(60*P)); 
    M=harm(t,P,y,K);c,*_=LS(M,y,rcond=None);r=y-M@c
    # running-median style high pass per 0.35 d
    i=np.round((t-t[0])/DT).astype(int);n=i[-1]+1;z=np.zeros(n);w=np.zeros(n);z[i]=r;w[i]=1
    from scipy.ndimage import gaussian_filter1d as G
    sg=.12/DT; sm=G(z,sg)/np.maximum(G(w,sg),1e-3)
    r=r-sm[i]; s=1.4826*np.median(np.abs(r-np.median(r))); 
    k=np.abs(r)<6*max(s,np.std(r)/3)
    return t[k],r[k],P
def peaks(t,r,P,nmax=20,fmin=4,fmax=90,snr=5.):
    T=t[-1]-t[0];out=[];F=[];res=r.copy();fo=1/P
    f,A=aspec(t,res)
    band=(f>fmin)&(f<fmax)
    bad=np.zeros(len(f),bool); sk=np.abs(f/fo-np.round(f/fo))*fo<.7/T; 
    for _ in range(nmax):
        f,A=aspec(t,res)
        X=np.where(band&~bad,A,0);j=int(np.argmax(X))
        l=(np.abs(f-f[j])<3);nz=np.median(A[l])*1.2
        if A[j]<snr*nz: break
        if 0<j<len(A)-1:
            a,b,c=A[j-1:j+2];de=.5*(a-c)/(a-2*b+c) if a-2*b+c else 0
        else: de=0
        f0=f[j]+np.clip(de,-1,1)*(f[1]-f[0])
        F.append(f0);out.append([f0,0,A[j]/nz])
        M=np.concatenate([[np.cos(2*np.pi*q*t),np.sin(2*np.pi*q*t)] for q in F]).T
        # one Gauss-Newton step on frequencies
        co,*_=LS(M,r,rcond=None)
        D=np.array([2*np.pi*(t-t.mean())*(-co[2*q]*M[:,2*q+1]+co[2*q+1]*M[:,2*q]) for q in range(len(F))]).T
        co2,*_=LS(np.c_[M,D],r,rcond=None)
        st=np.clip(co2[2*len(F):],-.2/T,.2/T);F=[a+b for a,b in zip(F,st)]
        M=np.concatenate([[np.cos(2*np.pi*q*t),np.sin(2*np.pi*q*t)] for q in F]).T
        co,*_=LS(M,r,rcond=None);res=r-M@co
        for q in range(len(F)): out[q][0]=F[q];out[q][1]=float(np.hypot(co[2*q],co[2*q+1]))
        bad|=np.abs(f-f[j])<.8/T
    return np.array(out).reshape(-1,3),T,float(np.std(res))
def score(pk,fo,T,tol=.25,rmin=.2):
    """weighted number of peak pairs split by k*fo (k=1,2,3), leaving out orbital harmonics"""
    if len(pk)<2: return 0,0,[]
    f,a,s=pk.T; ok=np.abs(f/fo-np.round(f/fo))*fo>.4/T
    f,a,s=f[ok],a[ok],s[ok];S=0;pr=[]
    for i in range(len(f)):
        for j in range(i):
            d=abs(f[i]-f[j]);rr=min(a[i],a[j])/max(a[i],a[j])
            if rr<rmin: continue
            for k in (1,2,3,4):
                e=(d-k*fo)*T
                if abs(e)<tol: S+=min(s[i],s[j],15)/5;pr.append((float(min(f[i],f[j])),k,float(rr),float(e)))
    return S,len(pr),pr
def pval(pk,fo,T,n=400,seed=1,**k):
    S,m,pr=score(pk,fo,T,**k)
    if S==0: return S,m,1.,pr
    g=np.random.default_rng(seed);x=fo*g.uniform(.6,1.6,n*2)
    for q in (1,.5,2,1.5,2/3.,4/3.,.75): x=x[np.abs(x-q*fo)>1/T]
    x=x[:n];z=np.array([score(pk,a,T,**k)[0] for a in x])
    return S,m,(1+np.sum(z>=S))/(1+len(z)),pr
def vscore(pk,fos,T,tol=.25,rmin=.2):
    f,a,s=pk.T;fos=np.atleast_1d(fos);out=np.zeros(len(fos))
    I,J=np.triu_indices(len(f),1)
    rr=np.minimum(a[I],a[J])/np.maximum(a[I],a[J]);g=rr>=rmin;I,J=I[g],J[g]
    if not len(I): return out
    d=np.abs(f[I]-f[J]);w=np.minimum(np.minimum(s[I],s[J]),15)/5
    ok=np.abs(f[None]/fos[:,None]-np.round(f[None]/fos[:,None]))*fos[:,None]>.4/T
    e=np.abs(d[None,:,None]-fos[:,None,None]*np.arange(1,5))*T<tol
    return ((e.sum(2)*ok[:,I]*ok[:,J])*w).sum(1)
def pval(pk,fo,T,n=400,seed=1,**k):
    S,m,pr=score(pk,fo,T,**k)
    if S==0: return S,m,1.,pr
    g=np.random.default_rng(seed);x=fo*g.uniform(.6,1.6,n*2)
    for q in (1,.5,2,1.5,2/3.,4/3.,.75): x=x[np.abs(x-q*fo)>1/T]
    z=vscore(pk,x[:n],T,**k)
    return S,m,(1+np.sum(z>=S))/(1+len(z)),pr
