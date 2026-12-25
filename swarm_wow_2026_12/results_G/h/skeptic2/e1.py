import pandas as pd
d=pd.read_csv('lam_E_1.csv'); print(d.gaia_source_id.value_counts()); print(d[['ra','dec','designation']].drop_duplicates().head(3))
b=pd.read_csv('lam_B_1.csv').dropna(axis=1,how='all'); print(b[[c for c in ['obsid','designation','gaia_source_id','lmjd','band','snr','coadd','rv_b1','rv_r1','rv_br1','teff_lasp','logg_lasp','vsini_lasp','subproject'] if c in b]].to_string())
a=pd.read_csv('lam_A_1.csv').replace(-9999,float('nan')); print(a[['teff_lasp','logg_lasp','feh_lasp','vsini_lasp','teff_cnn','logg_cnn','feh_cnn','alpha_m_cnn','c_fe','n_fe']].describe().loc[['count','mean','std']].to_string())
a=pd.read_csv('lam_A_0.csv');print(a.T.dropna().to_string()[:4000])
