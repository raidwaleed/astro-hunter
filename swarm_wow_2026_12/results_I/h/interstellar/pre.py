from lib import *
import pandas as pd
d=pd.read_parquet('targets.parquet').drop(columns=['p','yr']); a=[]
for r in d.itertuples():
    ng=[0 if x!=x else x for x in (r.A1,r.A2,r.A3)]+[G0,4.6142,2.15,5.093,2.808,0]
    y,t=go([r.e,r.q,r.tp,r.om,r.w,r.i],r.epoch,ng); a.append(invA(y)*1e6)
d['orig0']=a; d=d.sort_values('orig0'); d.to_parquet('targets.parquet')
pd.set_option('display.width',250)
print((d.orig0<0).sum(),(d.orig0<60).sum())
print(d[d.orig0<0][['full_name','e','q','i','om','w','tp','orig0','sigma_e','data_arc','n_obs_used','last_obs','A1','two_body']].to_string())
