import pandas as pd,numpy as np,glob
from astropy.timeseries import LombScargle as LS
rng=np.random.default_rng(1)
for f in sorted(glob.glob('ep_*.pkl')):
    d=pd.read_pickle(f);d=d[np.isfinite(d.g_mag)&np.isfinite(d.g_obs_time)];t,m=d.g_obs_time.values.astype(float),d.g_mag.values;e=1.086/d.g_flux_over_error.values
    ok=abs(m-np.median(m))<6*1.48*np.median(abs(m-np.median(m)));t,m,e=t[ok],m[ok],e[ok]
    fr=np.arange(.3,40,2e-5);L=LS(t,m,e);p=L.power(fr,method='fast');i=p.argmax()
    nul=[LS(t,m[(s:=rng.permutation(len(m)))],e[s]).power(fr,method='fast').max() for _ in range(15)]
    th=L.model_parameters(fr[i]);print(f[-24:-4],len(t),'t range',t.min(),t.max(),'std',m.std().round(4),'err',np.median(e).round(4),'P',round(1/fr[i],7),'pow',p[i].round(3),'null max',max(nul).round(3) if hasattr(max(nul),'round') else max(nul),'semi-amp',np.hypot(th[1],th[2]).round(4))
    for P in(1/fr[i],):
        for b in('bp','rp'):
            q=np.isfinite(d[b+'_mag'])&np.isfinite(d[b+'_obs_time']);x=LS(d[b+'_obs_time'][q],d[b+'_mag'][q]).model_parameters(1/P);print('   ',b,'semi-amp',np.hypot(x[1],x[2]).round(3))
