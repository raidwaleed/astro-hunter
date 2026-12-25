import pandas as pd,numpy as np
d=pd.read_csv('T_per.csv');t=pd.read_csv('targets.csv');g=pd.read_csv('gaia_st.csv').drop_duplicates('source_id')
d=d.merge(t,left_on='sid',right_on='source_id').merge(g[['source_id','frequency','amplitude_estimate']],on='source_id',how='left')
v=d[d.S.notna()&(d.nb==2)]; n=v[v.S0.notna()]
print(len(d),len(v),len(n)); 
for x in(18,19,20,21,22,24,27): print(x,'real',(v.S>x).sum(),'null',(n.S0>x).sum(),'x',round(len(v)/max(len(n),1),2),end=' | ')
print(); v=v.assign(P=1440/v.f,Pg=1440/v.frequency)
print(v[(v.S>19.5)].sort_values('S',ascending=False).head(45)[['sid','ra','dec','Gmag','bprp','MG','ex','P','S','P_zg','P_zr','n_zg','n_zr','Pg']].round(3).to_string())
