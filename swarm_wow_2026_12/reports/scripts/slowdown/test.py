import numpy as np,pandas as pd
src=open('/tmp/claude-0/s/692694774942/scratchpad/deep/pdot.py').read().split("print('N',len(y)")[0].replace("for _ in range(4):","for _ in range(0):"); exec(src)
D='/tmp/claude-0/s/692694774942/scratchpad/deep/more/'; z=np.load(D+'pred.npz'); f,fd,fc,pa,pb=[float(z[k]) for k in('f','fd','fc','pa','pb')]; s=np.load('/tmp/claude-0/s/692694774942/scratchpad/deep/s.npy')
C,A=design(f,fd); co,*_=np.linalg.lstsq((np.vstack([C,A])/s).T,y/s,rcond=None); nC=len(C)
import sys
n=pd.read_csv(D+(sys.argv[1] if len(sys.argv)>1 else 'phot.csv')); n=n[np.isfinite(n.mag)&(n.magerr<.3)&(n.zs<.05)&(n.see<4 if 'see' in n else True)&(abs(n.t-61269.265)>.2)].copy(); tt=n.t.values-T0
def orb(X,b,fr):
    i='gri'.index(b)*7; v=co[i+1:i+7]; return sum(v[2*(h-1)]*np.cos(2*np.pi*h*X/Po)+v[2*(h-1)+1]*np.sin(2*np.pi*h*X/Po) for h in(1,2,3))
o=np.array([orb(X,b,0) for X,b in zip(tt,n.flt)]); r=n.mag.values-o; B=np.array([(n.flt==b).values*1. for b in 'gri' if (n.flt==b).any()]); e=n.magerr.values; keep=np.ones(len(n),bool)
def fit(P,k,ss): M=(np.vstack([B,P])[:,k]/ss[k]).T; Q,R_=np.linalg.qr(M); v=np.linalg.solve(R_,Q.T@(r[k]/ss[k])); rs=r[k]/ss[k]-M@v; return v,np.linalg.inv(R_.T@R_),rs@rs,rs
def pul(f,fd): p=2*np.pi*(f*tt+.5*fd*tt*tt); return np.array([np.cos(p),np.sin(p),np.cos(2*p),np.sin(2*p)])
none=np.zeros((0,len(n)))
med=np.array([np.median(r[(n.flt==b).values]) for b in n.flt]); mad=np.array([1.4826*np.median(abs(r-med)[(n.flt==b).values]) for b in n.flt]); keep=abs(r-med)<4*mad   # median clipping, blind to the pulse
ss=np.hypot(e,.2)
for _ in range(8):
    v,V,c,rs=fit(none,keep,ss); j=np.sqrt(max(np.average((rs*ss[keep])**2-e[keep]**2),1e-4)); ss=np.hypot(e,j)
print('new points',keep.sum(),'of',len(n),n[keep].groupby('flt').size().to_dict(),'scatter without pulse %.3f'%j)
def phase(P,k,ss):
    v,V,c,_=fit(P[:2],k,ss); a,b=v[-2],v[-1]; A=np.hypot(a,b); return (np.arctan2(-b,-a)/2/np.pi)%1,np.sqrt((V[-1,-1]+V[-2,-2])/2)/A/2/np.pi,A,c
P=pul(f,fd); c0=fit(none,keep,ss)[2]; p,ep,Am,c1=phase(P,keep,ss); print('NEW DATA ALONE: brightest at phase %.3f +- %.3f, half-range %.3f mag, improvement %.0f'%(p,ep,Am,c0-c1)); 
X=np.average(tt[keep]); bp=((pb-pa)+(f-fc)*X+.5*fd*X*X+pa)%1; w=lambda d:(d+.5)%1-.5
print('mean date MJD %.0f; predicted A (slowdown) %.3f -> off by %+.3f; B (constant) %.3f -> off by %+.3f; A error from rate alone +-%.3f'%(X+T0,pa,w(p-pa),bp,w(p-bp),.5*.28/4.94*abs(fd)*X*X))
for nm,m in [(b,(n.flt==b).values) for b in 'gri']+[('first half',tt<np.median(tt)),('second half',tt>=np.median(tt))]:
    k=keep&m
    if k.sum()<20: print(nm,k.sum()); continue
    i=[q for q in range(len(B)) if (B[q][k]>0).any()]; B0=B; B=B0[i]; q=phase(P,k,ss); B=B0; print('%-12s N=%d phase %.3f +- %.3f  half-range %.2f'%(nm,k.sum(),q[0],q[1],q[2]))
# strength in blind search: is 244 s also the strongest period in the new data alone?
F=np.linspace(86400/4000,86400/108,600000); wv=1/ss[keep]**2; yy=r[keep].copy(); 
for b in 'gri':
    m=(n.flt[keep]==b).values
    if m.any(): yy[m]-=np.average(yy[m],weights=wv[m])
from astropy.timeseries import LombScargle
fi=f+fd*X; G=np.arange(21.6,800,1/(6*np.ptp(tt[keep]))); pw=LombScargle(tt[keep],yy,ss[keep]).power(G); k=np.argmax(pw); near=abs(G-G[k])<.05; sid=np.ones(len(G),bool)
for a in range(-4,5):
    for h in(1,2):
        for q_ in range(-3,4): sid&=abs(G-abs(h*fi+a*1.0027+q_/Po))>.06
print('strongest period in new data alone: %.4f s (power %.3f); expected %.4f s; next unrelated %.3f'%(86400/G[k],pw[k],86400/fi,pw[sid].max()))
n[keep].to_csv(D+'used_'+(sys.argv[1] if len(sys.argv)>1 else 'phot.csv'),index=False)
