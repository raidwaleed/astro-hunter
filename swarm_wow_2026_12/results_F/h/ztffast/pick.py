import pandas as pd,numpy as np
d=pd.read_pickle('gf.pkl')
s=d[(d.Pwd>0.3)&(d.ex>2.0)&(d.Gmag<19.6)&(d.Gmag>13)&(d.dec>-27.5)&(d.bprp<0.5)&(d.sint>0.012)].copy()
print(len(s)); print(s.groupby(np.floor(s.Gmag)).size())
s=s.sort_values('ex',ascending=False)
s['rank']=np.arange(len(s))
s[['source_id','ra','dec','Gmag','bprp','MG','Plx','Pwd','ex','sint']].to_csv('targets.csv',index=False)
# comparison set: quiet white dwarfs of the same magnitudes
q=d[(d.Pwd>0.9)&(d.ex.abs()<1)&(d.Gmag.between(15,19))&(d.bprp<0.5)].sample(300,random_state=1)
q[['source_id','ra','dec','Gmag','bprp','MG','Plx','Pwd','ex','sint']].to_csv('quiet.csv',index=False)
