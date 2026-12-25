import pandas as pd,numpy as np,re
d=pd.read_parquet('../../shared/sbdb.parquet')
iscom=d.full_name.str.contains(r'^\s*(?:\d+[PDIC]|[CPDAXI])/',regex=True)|d['class'].isin(['COM','HYP','PAR','JFc','JFC','HTC','ETc','CTc'])
d['comet']=iscom
for c in ['q','e','i','om','w','tp','epoch','a','t_jup']: d[c]=pd.to_numeric(d[c],errors='coerce')
Q=d.q*(1+d.e)/(1-d.e)
keep=d[iscom|((d.t_jup<3.05)&~d['class'].isin(['TJN','TNO','MBA','OMB','IMB']))|(d['class'].isin(['CEN','OMB'])&(d.e>0.25)&(d.t_jup<3.05))]
keep=keep[(keep.condition_code.astype(str).ne('E'))&keep.i.notna()]
print(len(keep),keep.groupby('comet')['class'].value_counts())
keep.to_parquet('cand.parquet')
for s in ['1988 A1','1996 Q1','2015 F3','2019 Y1','1844 Y1','2019 Y4','53P','42P','2002 A1','2002 A2','2016 J1','2023 V5']:
    print(d[iscom&d.full_name.str.contains(s,regex=False)][['full_name','pdes','class','q','e','i','om','w','tp','epoch','two_body','data_arc','sigma_e']].to_string(header=False))
