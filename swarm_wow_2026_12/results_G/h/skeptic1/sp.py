from a import *
from scipy.optimize import least_squares
def run(tic,s,NH,fl,col):
    fo,T0=np.load(f'orb_{tic}.npy'); t,y=bin5(*load(tic,col)[s]); t,y,r=orbres(t,y,fo,NH); fl=np.array(fl,float)
    def res(f): A=design(t,f,1); return (r-A@lsq(A,r))
    o=least_squares(res,fl,x_scale=.01,diff_step=1e-5); rr=res(o.x)
    # red-noise factor: local residual spectrum around 1st freq
    A=design(t,o.x,1); a=lsq(A,r); amp=np.hypot(a[1::2],a[2::2]); T=np.ptp(t)
    n=np.array([np.median(spec(t,rr,np.linspace(f-.6,f+.6,150))) for f in o.x]); e=np.sqrt(6)/np.pi/T*n/amp*.8
    return fo,o.x,e,amp*1e3,n*1e3
for tic,s,NH,ks,f0 in ((428942240,19,30,(-4,-2,-1,0,2),9.433),(428942240,59,30,(-4,-2,-1,0,2),9.433),(277565268,57,45,(-3,-2,0,1,5),9.7468),(277565268,83,45,(-2,-1,0,1,2),19.4933),(274348764,55,30,(-2,-1,0,1),25.998)):
  for col in ('PDCSAP_FLUX','SAP_FLUX') if tic==277565268 else ('PDCSAP_FLUX',):
    fo=np.load(f'orb_{tic}.npy')[0]; ex=[3.723,3.83,5.682,5.739,13.303] if tic==428942240 else ([32.365,22.662,32.538,25.777,28.322,29.961,28.76] if tic==274348764 else ([19.4933+k*fo for k in range(-2,4)] if f0<10 else [9.7468+k*fo for k in (-3,-2,0,1,2,3,5)]))
    fo,x,e,a,n=run(tic,s,NH,[f0+k*fo for k in ks]+ex,col); i=ks.index(0)
    print(tic,s,col,'forb %.5f'%fo,' '.join('k%+d:%.4f/%.4f+-%.4f (a%.2f n%.2f)'%(k,(x[j]-x[i])/k,fo,np.hypot(e[j],e[i])/abs(k),a[j],n[j]) if k else 'f0 %.4f a%.2f'%(x[j],a[j]) for j,k in enumerate(ks)),flush=True)
