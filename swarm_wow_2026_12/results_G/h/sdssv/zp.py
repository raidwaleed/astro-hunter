import numpy as np, pandas as pd
g=pd.read_pickle('boss_good.pkl')
# LOO reference: Gaia RV if finite, else median of the star's OTHER field-nights
g['fm']=g.fieldid.astype(np.int64)*100000+g.mjd
f=g.groupby('sdss_id'); g['ref']=np.where(np.isfinite(g.gaia_v_rad),g.gaia_v_rad,np.where(f.v.transform('size')>=3,f.v.transform('median'),np.nan))
g['res']=g.v-g.ref; ok=np.isfinite(g.res)
q=g[ok].assign(big=lambda x:(x.res.abs()>60)).groupby('fm').agg(n=('res','size'),med=('res','median'),fbig=('big','mean'),nbig=('big','sum'),p=('res',lambda x:(np.percentile(x,84)-np.percentile(x,16))/2))
q.to_csv('fieldnights.csv'); print('field-nights',len(q)); print(q.fbig.describe(percentiles=[.5,.9,.95,.99]))
print('|med|>15:',(q.med.abs()>15).sum(),' fbig>5% & nbig>=4:',((q.fbig>.05)&(q.nbig>=4)).sum())
print(q[(q.nbig>=4)].sort_values('fbig',ascending=False).head(30).round(2).to_string())
