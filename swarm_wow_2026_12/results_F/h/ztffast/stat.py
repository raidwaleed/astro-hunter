import pandas as pd
v=pd.read_csv('T_per.csv');v=v[v.S.notna()&(v.nb==2)];n=v[v.S0.notna()];print(len(v),len(n));print([(x,int((v.S>x).sum()),int((n.S0>x).sum())) for x in(18,20,22,25,30)])
f=pd.read_csv('old_T_fl.csv');g=pd.read_csv('old_A_fl.csv');f=pd.concat([f,g]);print('flash points',len(f),f.sid.nunique())
c=f.groupby('sid').size();s=f[f.sid.isin(c[c==1].index)];print('stars with one bright point',len(s),'with near-in-time obs',(s.nnear>0).sum());print(s[s.nnear>0].sort_values('sig',ascending=False).head(8).to_string())
