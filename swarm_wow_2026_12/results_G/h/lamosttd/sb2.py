# search for a second set of lines: MRS B-arm spectra, combine in primary frame, subtract, co-add residuals in trial companion frame
import os
for k in('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ[k]='1'
import sys,numpy as np,pandas as pd
from astropy.io import fits
from scipy.ndimage import median_filter,gaussian_filter1d
from sp import many
u=sys.argv[1];d=pd.read_csv(f'lm_{u}.csv');c=d[(d.coadd==1)&(d.band=='B')&(d.snr>40)&(d.rv_br1>-900)]
print(sum(x is None for x in many(c.obsid,True)),'failed of',len(c))
C=299792.458
h=fits.open(f'sp/m{int(c.obsid.iloc[0])}.fits.gz');print([(x.name,len(x.data) if x.data is not None else 0) for x in h][:8],h[1].columns.names if len(h)>1 else '')
lg=np.linspace(np.log(4990),np.log(5320),6500);dv=(lg[1]-lg[0])*C
S=[];RV=[];
for r in c.itertuples():
    h=fits.open(f'sp/m{int(r.obsid)}.fits.gz')
    x=[k for k in h if k.name.upper().startswith('COADD_B')]
    if not x:continue
    q=x[0].data;n=q.names
    w=np.ravel(q['WAVELENGTH'] if 'WAVELENGTH' in n else 10**q['LOGLAM']).astype(float);f=np.ravel(q['FLUX']).astype(float)
    s=1e4/w;w=w/(1+2.735182e-4+131.4182/w**2+2.76249e8/w**4)
    g=np.interp(lg,np.log(w)-r.rv_br1/C,f)   # shift primary to rest
    cont=g.copy()
    for _ in range(4):
        cc=gaussian_filter1d(np.where(g<cont*0.985,cont,g),180);cont=cc
    S.append(g/cont-1);RV.append(r.rv_br1)
S=np.array(S);RV=np.array(RV);print(S.shape,'px km/s',round(dv,2),'line depth rms',S.std().round(3))
def analyse(S,K=None):
    T=np.median(S,0);R=S-T
    R=R-np.array([gaussian_filter1d(x,60) for x in R])
    t=T-gaussian_filter1d(T,60);g=np.median(RV) if K is None else K;out=[]
    for q in np.arange(-.0,2.6,.1):   # q=M1/M2 = K2/K1
        # companion rest frame shift relative to primary frame: v2-v1=-(1+q)(v1-gam)
        co=np.mean([np.interp(lg,lg-(1+q)*(v-g)*-1/C*1.0*1,x) for v,x in zip(RV,R)],0)
        m=np.abs(lg-lg.mean())<.028
        ccf=[np.sum(co[m]*np.roll(t,k)[m]) for k in range(-60,61)]
        out.append((q,np.max(ccf[50:71])/np.sum(t[m]**2),np.std(np.r_[ccf[:40],ccf[81:]])/np.sum(t[m]**2)))
    return np.array(out),T
gam=float(sys.argv[2])
o,T=analyse(S,gam);b=o[(o[:,1]/o[:,2]).argmax()];print('best q %.1f light frac %.3f noise %.4f'%tuple(b),'max frac',o[:,1].max().round(3))
for fr in(.03,.06,.12,.25):
    for q in(.7,1.0,1.4):
        inj=np.array([(1-fr)*s+fr*np.interp(lg,lg-(1+q)*(v-gam)/C,T) for v,s in zip(RV,S)]);oo,_=analyse(inj,gam);b=oo[(oo[:,1]/oo[:,2]).argmax()];print('inject',fr,q,'-> best q %.1f frac %.3f noise %.4f'%tuple(b))
