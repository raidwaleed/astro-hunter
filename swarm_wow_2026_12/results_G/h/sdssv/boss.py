import numpy as np, pandas as pd
z=np.load('dl/mwm_h1.npz'); d=pd.DataFrame({k:z[k] for k in z.files if z[k].ndim==1})
for c in d.columns:
    if d[c].dtype.kind=='O' or d[c].dtype.kind=='S': d[c]=d[c].str.decode('latin1').str.strip() if d[c].dtype==object else d[c]
print(len(d), d.sdss_id.nunique()); print(d.filetype.value_counts().head() if 'filetype' in d else '')
d['v']=d.xcsao_v_rad; d['e']=d.xcsao_e_v_rad
g=d[(d.snr>8)&(d.xcsao_rxc>6)&(d.zwarning_flags==0)&np.isfinite(d.v)&(d.e>0)&(d.v.abs()<1000)&(d.sdss_id>0)].copy()
print('good visits',len(g))
g=g.sort_values(['sdss_id','mjd']); 
n=g.groupby('sdss_id').v.transform('size'); g=g[n>=2]; print('stars>=2',g.sdss_id.nunique())
# realistic error: pairwise difference robust scatter per rxc / snr / teff bin
f=g.groupby('sdss_id'); g['dv']=f.v.diff(); g['de']=np.hypot(g.e,f.e.shift()); 
p=g[g.dv.notna()].copy(); p['tb']=pd.cut(p.xcsao_teff,[0,4000,5000,6500,8000,12000,1e6]); p['sb']=pd.cut(p.snr,[8,15,30,60,1e5])
r=p.groupby(['tb','sb'],observed=True).agg(n=('dv','size'),mad=('dv',lambda x:1.4826*np.median(np.abs(x-np.median(x)))),e=('de','median'),p99=('dv',lambda x:np.percentile(np.abs(x),99)))
print(r)
g.to_pickle('boss_good.pkl')
