import sys,json,gzip,os,time,glob
import numpy as np, scipy.fft as sf
from per import prep
OS=1.3;F0,F1=22.,300.
def specs(r,shuffle=None):
    T0=min(x[0].min() for x in r.values());T=max(x[0].max() for x in r.values())-T0
    df=1/(OS*T);N=int((F1-F0)/df);fc=F0+df*(N//2)
    n=sf.next_fast_len(int(N*1.3)); k=np.arange(N)-N//2
    cor=np.sinc(k/n)**2; S=np.zeros(N,np.float32); per={}
    for b,(t,f,e) in r.items():
        y=f-np.median(f); s=1.4826*np.median(np.abs(y)); g=np.abs(y)<6*max(s,1e-4)
        t,y,e=t[g]-T0,y[g],e[g]
        # remove nightly-scale trend: 30 d-binned mean
        kbin=np.floor(t/30).astype(int); u,iv=np.unique(kbin,return_inverse=True)
        w=1/(e**2+(0.3*s)**2)
        mu=np.bincount(iv,w*y)/np.bincount(iv,w); y=y-mu[iv]
        if shuffle is not None: 
            p=shuffle.permutation(len(y)); y=y[p]; w=w[p]
        W=w/w.sum(); y=y-np.sum(W*y)
        x=(t*df*n)%n; i=np.floor(x).astype(np.int64); d=x-i
        v=(W*y)*np.exp(2j*np.pi*((fc*t)%1.0))
        a=np.bincount(i%n,(v*(1-d)).real,n)+1j*np.bincount(i%n,(v*(1-d)).imag,n)
        a+=np.bincount((i+1)%n,(v*d).real,n)+1j*np.bincount((i+1)%n,(v*d).imag,n)
        Y=sf.ifft(a.astype(np.complex64),overwrite_x=True)*n
        Y=np.concatenate([Y[n-N//2:],Y[:N-N//2]])/cor
        var=np.sum(W*W*y*y)            # noise of weighted mean
        P=(Y.real**2+Y.imag**2)/var      # exp(1) under noise
        P=P.astype(np.float32); per[b]=P; S+=P
    return F0+df*np.arange(N),S,per
def run(r,shuffle=None):
    r={b:x for b,x in r.items() if b in('zg','zr') and len(x[0])>=60}
    if not r: return None
    F,S,per=specs(r,shuffle); i=int(S.argmax()); o=dict(f=F[i],S=float(S[i]),nb=len(r))
    for b,P in per.items():
        j=int(P.argmax()); o.update({f'n_{b}':len(r[b][0]),f'P_{b}':float(P[i]),f'pk_{b}':float(P[j]),f'f_{b}':F[j]})
    return o
def flashes(js):
    """points brighter by >0.4 mag and >8 sigma over a robust baseline"""
    out=[]
    for oid,o in js.items():
        lc=o['lc']
        if len(lc)<40: continue
        t=np.array([p['mjd'] for p in lc]);m=np.array([p['mag'] for p in lc]);e=np.array([p['magerr'] for p in lc])
        md=np.median(m);s=max(1.4826*np.median(abs(m-md)),0.01)
        for i in np.where((md-m>0.4)&(md-m>7*s)&(md-m>5*e))[0]:
            nn=np.where((abs(t-t[i])<0.1)&(t!=t[i]))[0]
            out.append((oid,o['meta']['filter'],o['meta']['fieldid'],float(t[i]),float(md),float(md-m[i]),float((md-m[i])/s),len(nn),';'.join(f'{(t[k]-t[i])*1440:.1f}:{md-m[k]:.2f}' for k in nn[:8])))
    return out
def work(a):
    sid,ra,dec,null=a
    try: js=json.load(gzip.open(f'lc/{sid}.json.gz'))
    except Exception: return None
    r=prep(js,ra,dec) if js else {}
    o=run(r) if r else None
    if o is None: return dict(sid=sid,S=np.nan),[]
    o['sid']=sid
    if null and int(str(sid)[-2:])%5==0:
        q=run(r,np.random.default_rng(int(str(sid)[-6:]) if str(sid).isdigit() else 1)); o['S0']=q['S'];o['P0_zg']=q.get('P_zg');o['P0_zr']=q.get('P_zr')
    fl=[(sid,)+x for x in flashes(js)]
    return o,fl
