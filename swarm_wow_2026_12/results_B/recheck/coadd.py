import zipfile,io,sys,numpy as np,pandas as pd
C=299792.458
L0=np.array([846.98,850.49,854.77,860.07,866.74])  # H Paschen 17..13, vacuum nm
def load(f):
    z=zipfile.ZipFile(f); F=[];E=[]
    for n in z.namelist():
        d=pd.read_csv(io.BytesIO(z.read(n))); w=d.wavelength.values
        f_=d.flux.values.astype(float); e=d.flux_error.values.astype(float)
        m=np.nanmedian(f_)
        if not np.isfinite(m) or m<=0: continue
        F.append(f_/m); E.append(e/m)
    W=w; F=np.array(F);E=np.array(E); bad=~np.isfinite(F)|~np.isfinite(E)|(E<=0); F[bad]=0; E[bad]=1e9
    # one constant weight per epoch, so noise in the error array cannot bias the mean
    s=np.array([1.4826*np.median(np.abs(np.diff(x[b==0])))/2**.5 for x,b in zip(F,bad)])
    Wt=(~bad)/s[:,None]**2
    return W,F,Wt
def coadd(F,Wt,i): 
    w=Wt[i].sum(0); return (F[i]*Wt[i]).sum(0)/np.maximum(w,1e-9), 1/np.sqrt(np.maximum(w,1e-9))
def fit(W,f,e,vs,L=L0,widths=(0.25,0.4,0.6,0.9),deg=4):
    ok=(W>846.8)&(W<869.6)&((W<861.8)|(W>862.9))&(e<1e3)   # drop the interstellar band near 862.3
    x=(W-858)/12; P=np.vander(x,deg+1); best=[]
    for v in vs:
        c=np.inf
        for g in widths:
            lam=L*(1+v/C); T=np.zeros((len(W),2))
            for k,l in enumerate(lam):
                p=1/(1+((W-l)/g)**2)**1.0; T[:,0]+=p; T[:,1]+=p*(k-2)
            A=np.c_[P,-T][ok]/e[ok,None]; y=f[ok]/e[ok]
            s,_,_,_=np.linalg.lstsq(A,y,rcond=None)
            if s[deg+1]<=0: continue
            q=((y-A@s)**2).sum()
            if q<c: c=q
        best.append(c)
    b=np.array(best); flat=np.c_[P][ok]/e[ok,None]; y=f[ok]/e[ok]; s=np.linalg.lstsq(flat,y,rcond=None)[0]; q0=((y-flat@s)**2).sum()
    return b,q0,ok.sum()
if __name__=='__main__':
    W,F,Wt=load(sys.argv[1]); N=len(F); print('epochs',N)
    f,e=coadd(F,Wt,np.arange(N)); print('median S/N per pixel',np.median(f/e).round(1))
    vs=np.arange(-1500,1501,20.); b,q0,n=fit(W,f,e,vs); i=b.argmin(); print('chi2 flat',q0.round(1),'best',b[i].round(1),'n',n,'v',vs[i])
    o=np.argsort(b); near=np.abs(vs-vs[i])>200; print('second minimum v',vs[near][b[near].argmin()],'dchi2',(b[near].min()-b[i]).round(1))
    r=np.random.default_rng(1); vb=np.arange(-1000,1001,40.)
    bs=[vb[fit(W,*coadd(F,Wt,r.integers(0,N,N)),vb)[0].argmin()] for _ in range(60)]; print('bootstrap',np.percentile(bs,[5,16,50,84,95]))
    for h in (0,1): 
        q,_,_=fit(W,*coadd(F,Wt,np.arange(h,N,2)),vs); print('half',h,vs[q.argmin()])
    # null: random line spacings
    nul=[]
    for _ in range(40):
        L=np.sort(r.uniform(847.5,869,5)); q,q00,_=fit(W,f,e,np.arange(-1000,1001,100.),L=L); nul.append(q00-q.min())
    print('null dchi2 (random line sets) median/max',np.median(nul).round(1),np.max(nul).round(1),'real',(q0-b[i]).round(1))
    np.savez(sys.argv[1]+'.npz',W=W,f=f,e=e,vs=vs,b=b)
