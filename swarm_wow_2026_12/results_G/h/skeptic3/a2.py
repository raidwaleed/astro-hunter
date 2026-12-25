from ph import *
from scipy.optimize import least_squares
from numpy.linalg import lstsq
P0=39.54105822;T0=2457936.875+4.7957101-2457000
R=(163.66887,-41.74887)
D={}
for s in (9,10,36,63,90,99,100,111):
    t,F,x,y,h=load(f'cut/A_{s}.fits',*R); f,bg,raw,m,b=phot(F,x,y)
    ok=bg<np.median(bg)+150; tb,fb,c=binn(t[ok],f[ok]/np.median(f[ok]),1/48); D[s]=(tb,fb,t,F,x,y)
# oscillation: out-of-pulse, detrended w/ 1.5 d running median
T=[];Y=[]
for s,(tb,fb,*_) in D.items():
    k=np.round((tb-T0)/P0); o=abs(tb-T0-P0*k)>0.8
    tr=np.array([np.median(fb[abs(tb-a)<1.0]) for a in tb]); r=fb-tr; g=o&(abs(r)<0.0025)
    T.append(tb[g]);Y.append(r[g])
T=np.concatenate(T);Y=np.concatenate(Y); fr=np.arange(0.3,3.2,1/3000/5)
def ls(T,Y,fr):
    out=[]
    for i in range(0,len(fr),500):
        a=2*np.pi*np.outer(fr[i:i+500],T); e=np.exp(1j*a)@Y; out.append(4*abs(e/len(T))**2)
    return np.sqrt(np.concatenate(out))
Yc=Y.copy();comp=[]
for i in range(4):
    A=ls(T,Yc,fr);f0=fr[A.argmax()];a=2*np.pi*f0*T;M=np.c_[np.cos(a),np.sin(a)];c=lstsq(M,Yc,rcond=None)[0];Yc=Yc-M@c
    comp.append((f0,np.hypot(*c)*1e6)); print('f=%.6f/d P=%.5f amp=%.0f ppm  f/forb=%.4f  noise %.0f'%(f0,1/f0,np.hypot(*c)*1e6,f0*P0,np.median(A)*1e6),flush=True)
# pulse time fits w/ asymmetric free shape: gaussian + linear + sinusoid at f1,f2
fs=[c[0] for c in comp[:3]]
res=[]
for s in (10,36,63,90,99,111):
    tb,fb=D[s][:2]; tp=T0+P0*np.round((np.median(tb)-T0)/P0); 
    c=[T0+P0*k for k in range(0,100) if D[s][0][0]<T0+P0*k<D[s][0][-1]][0]
    g=abs(tb-c)<2.5
    if s==10: g=(tb>c-2)&(tb<c+3)
    x,yv=tb[g]-c,fb[g]
    def mod(p,full=False):
        G=np.exp(-.5*((x-p[0])/p[1])**2); M=np.c_[G,np.ones_like(x),x,x**2]+0
        for q in fs[:2]: M=np.c_[M,np.cos(2*np.pi*q*x),np.sin(2*np.pi*q*x)]
        co=lstsq(M,yv,rcond=None)[0]; return (co,yv-M@co) if full else yv-M@co
    r=least_squares(mod,[0,.2]); co,rr=mod(r.x,True); cov=np.linalg.inv(r.jac.T@r.jac)*rr.var()*3
    k=round((c-T0)/P0); res.append((k,c+r.x[0],cov[0,0]**.5)); print(s,'cycle',k,'t=%.4f+-%.4f O-C=%.3f d  sigma=%.3f amp=%.0f ppm rms=%.0f'%(c+r.x[0],cov[0,0]**.5,r.x[0],r.x[1],co[0]*1e6,rr.std()*1e6))
    # difference image centroid
    t,F,xx,yy=D[s][2:]; on=abs(t-c-r.x[0])<.12; off=(abs(t-c-r.x[0])>.6)&(abs(t-c-r.x[0])<1.1)
    d=F[on].mean(0)-F[off].mean(0); d-=np.median(d); med=np.median(F[off],0);med=med-np.quantile(med,.3); Y0,X0=np.mgrid[:d.shape[0],:d.shape[1]]; w=np.hypot(X0-xx,Y0-yy)<2.6
    ce=lambda q:((q*X0)[w].sum()/q[w].sum(),(q*Y0)[w].sum()/q[w].sum())
    print('   star px (%.2f,%.2f) direct cen (%.2f,%.2f) diff cen (%.2f,%.2f)'%(xx,yy,*ce(med),*ce(d)),'diff/direct aperture %.4f'%(d[w].sum()/med[w].sum()))
k,tt,e=np.array(res).T; p,cv=np.polyfit(k,tt,1,cov=True); print('linear P=%.5f+-%.5f T0=%.4f'%(p[0],cv[0,0]**.5,p[1]),'resid',np.round(tt-np.polyval(p,k),4),'Gaia T0',T0)
np.savez('A.npz',**{f't{s}':D[s][0] for s in D},**{f'f{s}':D[s][1] for s in D},osc=np.array(comp))
