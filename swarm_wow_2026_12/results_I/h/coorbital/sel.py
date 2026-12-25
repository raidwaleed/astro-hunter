import pandas as pd,pyarrow.parquet as pq
W='/tmp/claude-0/s/703135925861/scratchpad/wow'
n=pq.read_schema(W+'/shared/sbdb.parquet').names
t=pd.read_parquet(W+'/shared/sbdb.parquet',columns=n)
P={'V':(0.72333,.01),'E':(1.0,.02),'M':(1.52368,.02)}
o=[]
for k,(a,d) in P.items():
    s=t[(t.a-a).abs()<d].copy(); s['pl']=k; o.append(s)
    y=s.first_obs.str[:4]
    print(k,len(s),'2024+',(y>='2024').sum(),s.condition_code.value_counts().to_dict())
o=pd.concat(o); o.to_parquet('../sel.parquet')
print(o[o.pdes.isin(['469219','2010 TK7','706765','2020 XL5','614689','2002 VE68','524522','5261','2023 FW13','2025 PN7'])].iloc[:,:].T.to_string())
print(o.epoch.value_counts().head(8))
