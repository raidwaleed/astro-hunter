import json,sys,numpy as np,pandas as pd
from astropy.time import Time
from geo import geom
C=173.144633
def load(n):
    L=[l for x in json.load(open(f'dl/mpc{n}.json')) for l in x['OBS80'].split('\n') if len(l)>=80 and l[14] not in 'sSrRvV' ]
    R=[]
    for l in L:
        m=l[65:70].strip()
        if not m: continue
        y,mo,d=l[15:32].split(); d=float(d)
        jd=Time(f'{y}-{mo}-{int(d):02d}',scale='utc').jd+d%1
        R.append((jd,float(m),l[77:80],l[70],len(m.split('.')[-1])if '.' in m else 0))
    o=pd.DataFrame(R,columns='jd mag stn band dec'.split()); o=o[o.jd>2453400].drop_duplicates()
    h,r=geom(n); g=np.array([[float(x[0]),float(x[3]),float(x[5]),float(x[8]),float(x[10])] for x in r])
    o['r']=np.interp(o.jd,g[:,0],g[:,1]); o['dl']=np.interp(o.jd,g[:,0],g[:,2]); o['al']=np.interp(o.jd,g[:,0],g[:,3])
    o['lam']=np.interp(o.jd,g[:,0],np.unwrap(g[:,4],period=360))
    o['t']=o.jd-o.dl/C-2457000; o['red']=o.mag-5*np.log10(o.r*o.dl)
    # apparitions: gaps>120 d
    o=o.sort_values('t'); o['app']=(o.t.diff()>120).cumsum(); o['sb']=o.stn+o.band
    return o.reset_index(drop=True)
def nuis(o):
    X=pd.get_dummies(o.sb).values.astype(float)
    A=pd.get_dummies(o.app).values.astype(float)[:,1:]
    return np.hstack([X,A,o.al.values[:,None]/20,(np.exp(-o.al.values/4))[:,None]])
def prep(o,minn=8,clip=3.5):
    o=o[o.groupby('sb').mag.transform('size')>=minn].copy()
    w=np.ones(len(o))
    for k in range(6):
        N=nuis(o); c=np.linalg.lstsq(N*w[:,None],o.red*w,rcond=None)[0]; o['res']=o.red-N@c
        s=o.groupby('sb').res.transform(lambda x:max(0.05,1.4826*np.median(abs(x-x.median())))); 
        s=np.where(o.groupby('sb').res.transform('size')<8,.3,s); o['s']=s; w=1/s
        k2=abs(o.res)<clip*s
        if k2.all(): break
        o=o[k2].copy(); w=w[k2.values]
    return o
def scan(o,f,ch=400,nh=1,mult=1):
    """delta chi2/chi2_0*(N) for sinusoid; residual-only LS"""
    t=o.t.values;y=o.res.values;w=1/o.s.values**2;w=w/w.sum();y=y-(w*y).sum();Y=(w*y*y).sum();P=np.empty(len(f))
    for i in range(0,len(f),ch):
        a=2*np.pi*f[i:i+ch,None]*t; c=np.cos(a);s=np.sin(a)
        Cm=c@w;Sm=s@w;YC=c@(w*y);YS=s@(w*y);CC=(c*c)@w-Cm**2;SS=1-(c*c)@w-Sm**2;CS=(c*s)@w-Cm*Sm
        P[i:i+ch]=(SS*YC**2+CC*YS**2-2*CS*YC*YS)/(CC*SS-CS**2)/Y
    return P
def lp(P,N,k=2): # log10 p single freq
    return (N-3)/2*np.log10(1-P)
def full(o,f,harm):
    """full fit with all nuisances; harm list of multiples of f. returns chi2, dof, coeffs"""
    w=1/o.s.values; N=nuis(o); B=[N]
    for h in harm:
        a=2*np.pi*f*h*o.t.values; B+= [np.cos(a)[:,None],np.sin(a)[:,None]]
    X=np.hstack(B); y=o.red.values
    c,_,rk,_=np.linalg.lstsq(X*w[:,None],y*w,rcond=None); r=(y-X@c)*w
    return (r**2).sum(),len(y)-rk,c[N.shape[1]:],N@c[:N.shape[1]]
def peaks(f,P,N,n=8,sep=.02):
    q=P.copy();out=[]
    for _ in range(n):
        i=q.argmax(); out.append((round(f[i],5),round(lp(q[i],N),1))); q[abs(f-f[i])<sep]=0
    return out
