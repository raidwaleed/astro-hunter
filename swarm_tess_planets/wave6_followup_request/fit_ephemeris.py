import sys,numpy as np;sys.path.insert(0,'.');import lc
from concurrent.futures import ThreadPoolExecutor
cfg={'410308061':([13,27,67,94,104],.892126,.0533,.96/24),'276217653':([65,102,103],3.23319,3971.946,1.4/24)}
rng=np.random.default_rng(3)
tic=sys.argv[1];S,P,T0,D=cfg[tic]
def g(s):
    if s==13 and tic=='410308061':
        import io;from astropy.io import fits
        u='https://archive.stsci.edu/missions/tess/tid/s0013/0000/0004/1030/8061/tess2019169103026-s0013-0000000410308061-0146-s_lc.fits'
        x=fits.open(io.BytesIO(lc.get(u)))[1].data;ok=(x['QUALITY']==0)&np.isfinite(x['SAP_FLUX'])&np.isfinite(x['TIME']);t=x['TIME'][ok].astype(float);f=x['SAP_FLUX'][ok].astype(float)
        n=len(t)//5*5;return s,dict(t=t[:n].reshape(-1,5).mean(1),sys=f[:n].reshape(-1,5).mean(1)/np.median(f))
    b=lc.get(lc.url(int(tic),s));return s,(lc.binned(b)[1] if b else {})
E=[]
for s,o in ThreadPoolExecutor(3).map(g,S):
    if not o: print(s,'no data');continue
    c0='sys' if 'sys' in o else 'det';k=np.isfinite(o[c0]);t=o['t'][k].astype(float);f=o[c0][k].astype(float);n0=len(E)
    for i in range(int((t[0]-T0)//P),int((t[-1]-T0)//P)+2):
        c=T0+i*P;a=abs(t-c)<4*D
        w=a&(abs(t-c)<D*.45);l=a&(t<c-D*.6);r=a&(t>c+D*.6)
        if w.sum()<3 or l.sum()<5 or r.sum()<5:continue
        x,y=t[a]-c,f[a];q=abs(x)>D*.7;p=np.polyfit(x[q],y[q],1);z=y-np.polyval(p,x);sd=1.4826*np.median(abs(z[q]-np.median(z[q])))
        ok=abs(z)<6*sd
        E.append((s,i,x[ok],z[ok],max(sd,1e-5)))
    print('S',s,len(E)-n0,'transits')
mid=round(np.average([e[1] for e in E]));dt=np.arange(-.03,.0301,.001)
span=max(abs(e[1]-mid) for e in E);dP=np.linspace(-.03/span,.03/span,121)
def tmpl(x):  # trapezoid smeared by 10-min bins
    a=abs(x);w=.007 if D<.05 else .008;return -np.clip((D/2+w-a)/(2*w),0,1)
# per event sums on a fine dt grid
fine=np.arange(-.062,.0621,.0005);A=np.empty((len(E),len(fine)));Bm=A.copy()
for j,(s,i,x,z,sd) in enumerate(E):
    for k,d in enumerate(fine):
        m=tmpl(x-d);m=m-m[abs(x)>D].mean() if 0 else m;A[j,k]=(m*z).sum()/sd**2;Bm[j,k]=(m*m).sum()/sd**2
n=np.array([e[1]-mid for e in E]);G=np.array([[np.clip(np.round((a+n*b-fine[0])/.0005).astype(int),0,len(fine)-1) for b in dP] for a in dt])
J=np.arange(len(E));AA=A[J,G];BB=Bm[J,G]
def best(w):
    a=(AA*w).sum(-1);b=(BB*w).sum(-1);q=np.where(a>0,a*a/b,0);i,j=np.unravel_index(q.argmax(),q.shape);return dt[i],dP[j],a[i,j]/b[i,j],q[i,j]**.5
r=best(np.ones(len(E)));bs=np.array([best(np.bincount(rng.integers(0,len(E),len(E)),minlength=len(E)))[:2] for _ in range(400)])
def rob(v):return (np.percentile(v,84)-np.percentile(v,16))/2
Pn=P+r[1];Tn=T0+mid*P+r[0]
print(tic,'P %.7f +- %.7f  T0(BTJD) %.4f +- %.4f depth %.0f ppm snr %.1f'%(Pn,rob(bs[:,1]),Tn,rob(bs[:,0]),r[2]*1e6,r[3]))
for s in dict.fromkeys(e[0] for e in E):
    w=np.array([e[0]==s for e in E]);a=(A[w].sum(0));b=Bm[w].sum(0);q=np.where(a>0,a*a/b,0);k=q.argmax()
    nn=np.mean(n[w]);print('  S%d own best offset from joint fit %.0f min (snr %.1f)'%(s,(fine[k]-r[0]-nn*r[1])*1440,q[k]**.5))
for T in (4500,4600,4700):
    m=(T-Tn)/Pn;print('  prediction error at BTJD',T,'%.0f min; shift from published ephemeris %.0f min'%(rob(bs[:,0]+m*bs[:,1])*1440,(r[0]+m*r[1])*1440))
