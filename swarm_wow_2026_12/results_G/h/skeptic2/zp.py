import pandas as pd,io,numpy as np,requests,re
from lam import cone
x=cone(52.01533,29.47381,4000,False); 
try:
    d=pd.read_csv(io.StringIO(x.lstrip('\ufeff'))); print(len(d)); d=d[(d.obsdate=='2014-11-05')]; print('same date',len(d)); d.to_csv('zp.csv',index=False); print(d.groupby(['planid','spid']).size())
except Exception as e: print('FAIL',repr(e)[:200],x[:300])
