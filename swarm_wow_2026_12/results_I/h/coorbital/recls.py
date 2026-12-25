import numpy as np,pandas as pd,sys
from cls2 import *
pl,part=sys.argv[1:3]
z=np.load(f'../ts_{pl}_{part}.npz');t=pd.read_parquet(f'../p1_{pl}_{part}.parquet').drop(columns=['type','t0','t1','lo','hi','nrev','brack'])
d,yr=z['d'],z['yr'];c=pd.DataFrame([classify2(d[:,j],yr) for j in range(d.shape[1])])
t=pd.concat([t,c],axis=1);t.to_parquet(f'../c_{pl}_{part}.parquet');print(pl,part,t.type.value_counts().to_dict())
pd.set_option('display.width',250)
if part=='real' : print(t[t.type!='circ'].sort_values('type')[['pdes','type','t0','t1','lo','hi','ncyc','a','e','i','H','condition_code','sigma_a','data_arc','first_obs']].round(5).to_string() if pl!='M' else '')
