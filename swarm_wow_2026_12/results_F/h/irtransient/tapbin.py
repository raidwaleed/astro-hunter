import pandas as pd
from binv import binv
d=pd.read_csv('lc_tap.csv').drop_duplicates(['id','mjd']); out=[]
for k,g in d.groupby('id'):
    b=binv(g)
    if b is not None: b.insert(0,'id',k); out.append(b)
pd.concat(out).to_csv('lc_tapb.csv',index=False)
