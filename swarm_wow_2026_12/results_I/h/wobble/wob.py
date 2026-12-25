import numpy as np,pandas as pd,ctypes,os,glob
from scipy.special import betainc,log_ndtr
from scipy.stats import beta
H=os.path.dirname(os.path.abspath(__file__))
L=ctypes.CDLL(H+'/fit.so'); P=np.ctypeslib.ndpointer(dtype=np.float64,flags='C')
I=np.ctypeslib.ndpointer(dtype=np.int32,flags='C')
L.scan.argtypes=[ctypes.c_int,I,ctypes.c_int,P,P,ctypes.c_double,P,P,P,P,ctypes.c_int,ctypes.c_double,ctypes.c_double,P]
F0,F1=1/120,2.5; S0=0.25
SB=pd.read_parquet(H+'/../../shared/sbdb.parquet',columns=['pdes','full_name','a','e','ma','per','epoch','H','diameter','rot_per','class']) if os.path.exists(H+'/../../shared/sbdb.parquet') else None
SB=SB[SB.pdes.astype(str).str.fullmatch(r'\d+')].copy(); SB['num']=SB.pdes.astype(int)
for c in ['a','e','ma','per','epoch','H','diameter','rot_per']: SB[c]=pd.to_numeric(SB[c],errors='coerce')
SB['n']=360/SB.per; SB=SB.drop_duplicates('num').set_index('num')
def num(sid): return int((sid+4284967296)//10)
def prep(d,n):
    """transit table of one object -> dict of arrays; y in km on the sky plane, along scan"""
    b=SB.loc[n]; d=d[d.n>=3].sort_values('t')
    t=d.t.values+0.0; jd=2455197.5+t
    M=np.radians((b.ma+b.n*(jd-b.epoch))%360); E=M.copy()
    for _ in range(30): E=E-(E-b.e*np.sin(E)-M)/(1-b.e*np.cos(E))
    r=b.a*(1-b.e*np.cos(E))
    a,de,pa=np.radians(d.ra.values),np.radians(d.dec.values),np.radians(d.pa.values)
    u=np.c_[np.cos(de)*np.cos(a),np.cos(de)*np.sin(a),np.sin(de)]; g=d[['xg','yg','zg']].values
    ug=(u*g).sum(1); disc=ug**2-(g**2).sum(1)+r**2; D=-ug+np.sqrt(np.maximum(disc,0.01))
    eR=np.c_[-np.sin(a),np.cos(a),0*a]; eD=np.c_[-np.sin(de)*np.cos(a),-np.sin(de)*np.sin(a),np.cos(de)]
    al=eR*np.sin(pa)[:,None]+eD*np.cos(pa)[:,None]
    pos=g+D[:,None]*u; sun=-(pos/np.linalg.norm(pos,axis=1)[:,None]); s=(sun*al).sum(1)
    rv=np.maximum(d.al2.values-d.al.values**2,0)/np.maximum(d.n.values-1,1)
    g_=d.g.values; med=np.nanmedian(rv)
    sig=np.sqrt(0.5*rv+0.5*med+S0**2)
    y=d.al.values; k=725.27*D/1000*1.0  # km per mas
    ok=np.abs(y-np.median(y))<6*1.4826*np.median(np.abs(y-np.median(y)))+1e-9
    o=dict(t=t-0.0057755*D,u=al,s=s,y=y*k,sig=sig*k,k=k,D=D,g=g_,gr=d.gr.values,tid=d.transit_id.values,mas=y,sm=sig,ph=d.ph.values,r=r)
    return {q:np.ascontiguousarray(v[ok]) for q,v in o.items()}
def scan(o,t=None,y=None,sig=None,F0=F0,F1=F1,os_=3,w=None):
    t=o['t'] if t is None else t; y=o['y'] if y is None else y; sig=o['sig'] if sig is None else sig
    w=windows(o['t']) if w is None else w; W=int(w.max())+1
    if W>64: raise ValueError
    T=max(np.ptp(t),200); df=1/(os_*T); F=int((F1-F0)/df); chi=np.empty(F)
    si=1/sig; wv=np.bincount(w,si**2,W); m=np.bincount(w,y*si**2,W)/wv
    res=y-m[w]; nin=np.bincount(w,minlength=W); 
    jit=np.sqrt(max(((res*si)**2).sum()/max(len(y)-W,1),1.0)); si=si/jit; wv=wv/jit**2   # within-window scatter sets the white part
    c2=max(np.median(m**2)*2.2-np.median(1/wv),(0.1*np.median(o['k']))**2)
    s=o['s']*si; Y=y*si
    L.scan(len(t),w.astype(np.int32),W,wv,np.ascontiguousarray(si),1/c2,np.ascontiguousarray(t-t.mean()),np.ascontiguousarray(o['u']*si[:,None]),np.ascontiguousarray(s),np.ascontiguousarray(Y),F,F0,df,chi)
    h=1/(wv+1/c2); a=np.bincount(w,s*si,W); b=np.bincount(w,Y*si,W)
    c0=(Y@Y-(b*b*h).sum())-(s@Y-(a*b*h).sum())**2/(s@s-(a*a*h).sum())
    return F0+df*np.arange(F),chi,c0
def logp(chi,c0,N):
    # log10 single-trial p: chi/c0 ~ Beta((N-7)/2, 3) under white noise
    return beta.logcdf(np.clip(chi/c0,1e-12,1),(N-7)/2,3)/np.log(10)
def best(f,chi,c0,N):
    i=int(np.argmin(chi)); lp=float(logp(chi[i],c0,N)); m=np.abs(f-f[i])>0.01
    j=int(np.argmin(np.where(m,chi,1e300)))
    return 1/f[i],lp,chi[i]/c0,1/f[j],float(logp(chi[j],c0,N))
def windows(t,gap=4.):
    return np.r_[0,np.cumsum(np.diff(t)>gap)]
def fitP(o,P):
    c,s=np.cos(2*np.pi*(o['t']-o['t'].mean())/P),np.sin(2*np.pi*(o['t']-o['t'].mean())/P)
    X=np.c_[o['u']*c[:,None],o['u']*s[:,None],o['s']]; W=X/o['sig'][:,None]
    U,S,V=np.linalg.svd(W,full_matrices=False); Si=np.where(S>1e-3*S[0],1/S,0)
    p=V.T@(Si*(U.T@(o['y']/o['sig']))); C=(V.T*Si**2)@V; return p,C,X@p
