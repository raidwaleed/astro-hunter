import numpy as np,io,fetch,pandas as pd,batman
from astropy.io import fits
from scipy.optimize import least_squares
q=pd.read_csv('allspoc.csv');f=q[(q.tic==129887847)&(q.sector==105)].file.iloc[0]
h=fits.open(io.BytesIO(fetch.get(f)));d=h[1].data;print({k:h[0].header[k] for k in('CAMERA','CCD','TEFF','RADIUS','TESSMAG')})
t=d['TIME'];m=np.isfinite(t)&(abs(t-4223.89)<.6)
Q=d['QUALITY'][m];print('quality flags in dip',np.unique(Q[abs(t[m]-4223.89)<.12],return_counts=True))
R=.80;M=.82
for col in('PDCSAP_FLUX','SAP_FLUX'):
    y=d[col][m].astype(float);x=t[m];g=np.isfinite(y)&(Q==0);x,y=x[g],y[g];g=x<4224.2;x,y=x[g],y[g]/np.median(y)
    sig=1.48*np.median(abs(np.diff(y)-np.median(np.diff(y))))/2**.5;u=x-4223.89
    def mod(p,ld=(.40,.22)):
        q=batman.TransitParams();q.t0=p[0];P=np.exp(p[1]);q.per=P;q.rp=p[2];q.a=4.208*(M*P**2)**(1/3)/R;q.inc=np.degrees(np.arccos(min(p[3]/q.a,1)));q.ecc=0;q.w=90;q.u=ld;q.limb_dark='quadratic'
        return batman.TransitModel(q,u,supersample_factor=3,exp_time=2/1440).light_curve(q)*np.polyval(p[4:],u)
    for b in(0,.5,.8,.9):
        r=least_squares(lambda p:np.arctan((y-mod([p[0],p[1],p[2],b,*p[3:]]))/sig/4)*4,[0,np.log(30),.075,0,0,1],x_scale=[.01,.3,.01,.01,.01,.001]);p=r.x
        print(col,'b',b,'chi2',round(2*r.cost),len(u),'T0',round(4223.89+p[0],4),'P(circ)',round(float(np.exp(p[1])),1),'rp/Rs',round(p[2],4),'Rp Re',round(p[2]*R*109.1,2))
    for a in np.arange(-.16,.17,.02):
        k=abs(u-a)<.01;print(f'{a*24:.1f}h {(np.mean(y[k])-1)*1e6:.0f}',end='; ')
    print()
