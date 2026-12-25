import pandas as pd,numpy as np,glob
from astropy.timeseries import LombScargle as LS
from scipy.optimize import curve_fit
RV={'2121629147470776704':[(60439.3995,185),(60442.4174,-190)],'303768056000635776':[(60255.1679,-160),(60591.2826,195),(60615.2801,37),(60615.2948,-107),(60615.3083,-185)]}
P0={'2121629147470776704':.1555926,'303768056000635776':.1480252}
for f in glob.glob('ep_*.pkl'):
    d=pd.read_pickle(f);i=str(d.source_id.iloc[0])
    if i not in RV:continue
    d=d[np.isfinite(d.g_mag)];t,m=d.g_obs_time.values,d.g_mag.values
    g=lambda t,a,P,T,b:b-a*np.cos(2*np.pi*(t-T)/P)
    b=None
    for k in range(6):
        p,C=curve_fit(g,t,m,[.1,P0[i],2700+k*P0[i]/6,m.mean()])
        if p[0]>0 and(b is None or ((m-g(t,*p))**2).sum()<b[2]):b=(p,C,((m-g(t,*p))**2).sum())
    p,C,_=b;print(i,'P',p[1],'+-',C[1,1]**.5,'semi',p[0])
    for x,v in RV[i]:
        tt=x+450/86400-55197.0;ph=((tt-p[2])/p[1])%1;print('  MJD',x,'phase after max light',round(ph,3),'+-',round((tt-p[2])/p[1]**2*C[1,1]**.5,3),'v',v,'expected sign',round(-np.sin(2*np.pi*ph),2))
