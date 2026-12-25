import pandas as pd,numpy as np
P='../../shared/sbdb.parquet'
import pyarrow.parquet as pq
names=pq.ParquetFile(P).schema.names
want=[c for c in ['full_name','pdes','spkid','class','epoch','e','a','q','i','om','w','ma','tp','H','M1','sigma_a','sigma_e','sigma_i','condition_code','first_obs','last_obs','data_arc','n_obs_used','two_body'] if c in names]
d=pd.read_parquet(P,columns=want)
pro=d[(d.i<=90)&((d.a.between(8.5,10.7))|(d.a.between(17.7,20.9))|(d.a.between(28.3,32.0)))]
ret=d[(d.i>90)&(d.a>0)&(d.a<80)]
for n,x in (('pro',pro),('ret',ret)):
    x=x.copy(); print(n,len(x)); print(x['class'].value_counts().to_string())
    print((x.sigma_a/x.a).describe(percentiles=[.1,.25,.5,.75]).to_string()); print('no sigma',x.sigma_a.isna().sum())
    x.to_csv(n+'.csv',index=False)
print(pro.groupby(pro.a.round(0)).size())
for s in ['2011 QF99','2014 YX49','2019 UO14','2015 BZ509','2001 QR322','2013 VZ70','514107']:
    print(d[d.full_name.str.contains(s,regex=False)|(d.pdes==s)][['full_name','a','e','i','sigma_a','last_obs']].to_string(header=False))
