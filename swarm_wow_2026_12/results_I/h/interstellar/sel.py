import pandas as pd, pyarrow.parquet as pq
f='../../shared/sbdb.parquet'
n=pq.read_schema(f).names; print(n)
d=pd.read_parquet(f)
print(len(d), d['class'].value_counts().to_string())
s=d[(d.e>0.98)]
s.to_parquet('sel.parquet')
print(len(s),(s.e>1).sum())
pd.set_option('display.width',250); pd.set_option('display.max_columns',40); pd.set_option('display.max_rows',500)
c=[x for x in ['full_name','class','e','q','i','sigma_e','data_arc','n_obs_used','condition_code','first_obs','last_obs','A1','A2'] if x in n]
ast=s[~s['class'].isin(['HYP','PAR','COM','HTC','ETc','JFc','CTc','JFC'])]
print(ast[c].sort_values('e').tail(40).to_string())
print(s[s.first_obs.astype(str)>'2024'][c].sort_values('e').to_string())
