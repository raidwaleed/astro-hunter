import numpy as np,zipfile,io,glob
from astropy.io import fits
from scipy.optimize import least_squares
import sys;D=sys.argv[1]+'/'
P0,T0=6.42667,2460781.2557
z=zipfile.ZipFile(D+'hd80/c.zip');h=fits.open(io.BytesIO(z.read(z.namelist()[0])));d=h[1].data
t=d['TIME']+2457000;fl=d['FLUX'];q=(d['QUALITY']==0)&np.isfinite(t)
med=np.nanmedian(fl[q],0);yy,xx=np.mgrid[:15,:15];r=np.hypot(yy-7,xx-7)
print('peak pix',np.unravel_index(np.nanargmax(np.where(r<4,med,0)),med.shape))
def lc(rad):
    ap=r<=rad;bg=np.nanpercentile(fl.reshape(len(fl),-1),10,axis=1);return (np.nansum(fl*ap,axis=(1,2))-bg*ap.sum())
A={}
for rad in(2,3):
    f=lc(rad);A[rad]=(t[q],f[q]/np.nanmedian(f[q]))
L=[('s80',*A[3]),('s80r2',*A[2])]
for s in(91,92):
    e=fits.open(glob.glob(D+f'hdfits/*s00{s}*')[0])[1].data
    for col in('PDCSAP_FLUX','SAP_FLUX'):
        k=(e['QUALITY']==0)&np.isfinite(e[col])&np.isfinite(e['TIME']);L.append((f's{s}{col[:3]}',e['TIME'][k]+2457000,e[col][k]/np.median(e[col][k])))
def fit(t,f,tc,w=0.45):
    m=abs(t-tc)<w;x,y=t[m]-tc,f[m]
    if len(x)<30 or x.min()>-0.3 or x.max()<0.3 or np.diff(np.sort(x)).max()>0.06:return None
    n=max(1,len(x)//130);x=x[:len(x)//n*n].reshape(-1,n).mean(1);y=np.median(y[:len(y)//n*n].reshape(-1,n),1)
    def M(p):  # smooth symmetric trapezoid-like dip + quadratic
        u=abs(x-p[0]);g=1/(1+np.exp((u-p[1])/abs(p[2])));return p[4]+p[5]*x+p[6]*x*x-p[3]*g
    s=least_squares(lambda p:M(p)-y,[0,.13,.025,max(.01,1-y.min()),1,0,0],loss='soft_l1',f_scale=.001)
    J=np.linalg.pinv(s.jac.T@s.jac)*np.mean(s.fun**2);return tc+s.x[0],np.sqrt(J[0,0]),s.x[3],24*2*(s.x[1]+3*abs(s.x[2]))
for ph,nm in((0,'pri'),(.532,'sec')):
    R=[]
    for name,tt,ff in L:
        for n in range(-52,8):
            tc=T0+(n+ph)*P0
            if tt.min()<tc<tt.max():
                g=fit(tt,ff,tc)
                if g:print(nm,name,n,round(g[0],5),'+-%.5f'%g[1],'depth%% %.2f'%(100*g[2]),'dur h %.1f'%g[3]);R.append((name,n,*g))
    for S in(('s80','s91PDC','s92PDC'),('s80r2','s91SAP','s92SAP')):
        k=[x for x in R if x[0] in S]
        n=np.array([x[1] for x in k]);c=np.array([x[2] for x in k]);p,C=np.polyfit(n,c,1,cov=True);print(nm,S,'P %.6f +- %.6f'%(p[0],C[0,0]**.5),'T0 %.5f +- %.5f'%(p[1],C[1,1]**.5),'resid min',np.round(1440*(c-np.polyval(p,n)),1))
