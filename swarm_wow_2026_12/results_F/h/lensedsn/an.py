import pandas as pd,numpy as np
l=pd.read_csv('lenses.csv',low_memory=False)
for f in ['xm_real.csv','xm_null.csv']:
    try:d=pd.read_csv(f)
    except: continue
    d=d.drop_duplicates('oid');print(f,len(d),d.sid.value_counts().to_dict())
    z=d[d.sid<=1]
    for s in (0,1):
        q=d[d.sid==s];print(s,'n>=3',(q.n_det>=3).sum(),'n>=5&dt<250',((q.n_det>=5)&(q.deltamjd<250)&(q.deltamjd>5)).sum(),'n>=3&dt<250',((q.n_det>=3)&(q.deltamjd<250)&(q.deltamjd>1)).sum())
