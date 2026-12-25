import pandas as pd,numpy as np,glob
from astropy.timeseries import LombScargle as LS
rng=np.random.default_rng(1)
for f in sorted(glob.glob('ep_*.pkl')):
    d=pd.read_pickle(f);d=d[np.isfinite(d.g_mag)&np.isfinite(d.g_obs_time)];t,m=d.g_obs_time.values.astype(float),d.g_mag.values;e=1.086/d.g_flux_over_error.values
    s=1.48*np.median(abs(m-np.median(m)));ok=abs(m-np.median(m))<6*s;t,m,e=t[ok],m[ok],e[ok]
    fr=np.arange(.5,20,6e-5);L=LS(t,m,e);p=L.power(fr,method='fast');i=p.argmax();fine=fr[i]+np.arange(-2e-4,2e-4,1e-6);F=fine[L.power(fine).argmax()]
    nul=[]
    for _ in range(6):
        s=rng.permutation(len(m));nul.append(LS(t,m[s],e[s]).power(fr,method='fast').max())
    th=L.model_parameters(F);print(f[-24:-4],len(t),t.min(),t.max(),'std',round(m.std(),4),'err',round(np.median(e),4),'P',round(1/F,7),'pow',round(p[i],3),'nullmax',round(max(nul),3),'semi',round(np.hypot(th[1],th[2]),4),flush=True)
