import numpy as np
z=np.load('ps_2442382.npz'); f,S=z['f'],z['S']; df=f[1]; D,Ep=np.load('dn.npy'); nm=220.5
def sm(x,w): n=max(1,int(round(w/df))); n+=1-n%2; return np.convolve(x,np.ones(n)/n,'same')
# Li+24 style asymptotic: tan(th_p)=q tan(th_g); score sum of capped smoothed log-ish SNR at predicted modes, with rotation split +-ds*zeta
def modes(dpi,q,eg,d1,al=0.004):
    v=np.arange(172,268,.02); n0=nm/D-Ep
    x=v/D-Ep; n=x-al*(x-n0)**2   # inverse curvature approx
    thp=np.pi*(n-0.5-d1); thg=np.pi*(1e6/v/dpi-eg)
    F=np.sin(thp)*np.cos(thg)-q*np.cos(thp)*np.sin(thg)
    i=np.where(F[:-1]*F[1:]<0)[0]; vm=v[i]-F[i]*(v[i+1]-v[i])/(F[i+1]-F[i])
    tp=np.pi*(vm/D-Ep-al*(vm/D-Ep-n0)**2-.5-d1); zt=1/(1+q/(vm**2*1e-6*dpi/D)/(q*q*np.cos(tp)**2+np.sin(tp)**2)*1.0) if 0 else None
    # zeta
    N=D/(dpi*vm**2*1e-6); z=1/(1+q*N/(q*q*np.cos(tp)**2+np.sin(tp)**2)/1.0/(1) ) if 0 else None
    zeta=1/(1+ (N/q)**-1*0 + 1/(N)*(q)/(np.sin(tp)**2+q*q*np.cos(tp)**2)) if 0 else None
    # zeta = [1 + (1/q)*(1/N)... ]: Mosser+15: zeta=[1+ nu^2 dpi/(q dnu) * 1/(cos^2 thg/q^2... )]
    zeta=1/(1+q/N/(q*q*np.cos(tp)**2+np.sin(tp)**2)) if False else 1/(1+(q/(N*0+1)) * 0) if False else None
    tg=np.pi*(1e6/vm/dpi-eg)
    zz=1/(1+ (vm**2*1e-6*dpi/D)*q/(np.cos(tg)**2+q*q*np.sin(tg)**2)**1 *1.0) # d(thp)/d(thg) form
    return vm,zz
s=np.log1p(np.minimum(sm(S,.035),60)); base=np.median(s)
# mask l=0,2
n=np.arange(8,20); n0=nm/D-Ep
for k in n:
    v0=(k+Ep+.004*(k-n0)**2)*D
    s[(f>v0-.13*D-.6)&(f<v0+.7)]=base
def score(dpi,q,eg,d1,ds):
    vm,zz=modes(dpi,q,eg,d1); w=np.exp(-(vm-nm)**2/2/25**2)
    t=0
    if ds is None: return ((s[np.rint(vm/df).astype(int)]-base)*w).sum()/np.sqrt((w**2).sum())
    a=s[np.rint((vm+ds*zz)/df).astype(int)]-base; b=s[np.rint((vm-ds*zz)/df).astype(int)]-base; c=s[np.rint(vm/df).astype(int)]-base
    return ((a+b)*w).sum()/np.sqrt(2*(w**2).sum()), (c*w).sum()/np.sqrt((w**2).sum())
import itertools
dp=np.arange(70,125,.15); res=[]
for x in dp:
    b=(-9,)
    for eg in np.arange(0,1,.05):
        for d1 in (-.04,-.02,0,.02,.04):
            for q in (.13,.17):
                a=score(x,q,eg,d1,None)
                if a>b[0]: b=(a,x,q,eg,d1,0)
                for ds in (.15,.25,.35):
                    m,c=score(x,q,eg,d1,ds); 
                    for lab,vv in ((1,m),(2,(m*np.sqrt(2)+c)/np.sqrt(3))):
                        if vv>b[0]: b=(vv,x,q,eg,d1,ds*(1 if lab==1 else -1))
    res.append(b)
R=np.array(res); o=np.argsort(-R[:,0]); 
got=[]
for i in o:
    if all(abs(R[i,1]-g[1])>1 for g in got): got.append(R[i])
    if len(got)>8: break
print('score dpi q eg d01 split'); print(np.round(got,3)); np.save('dpi.npy',R)
