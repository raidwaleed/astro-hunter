import pandas as pd,numpy as np,glob
C='id utc iau code sol lst ra sra de sde lam slam bet sbet vg svg a sa e se i peri node q sq dec azel ei vinit hb mmag qc nst st ei_ i_a x1 x2'.split()
C=['id','utc','iau','code','lst','ra','sra','de','sde','lam','slam','bet','sbet','vg','svg','a','sa','e','i','peri','node','q','sq','az','vavg','hb','he','qc','mfe','nst','st','elev','lon','dur','e2','se']
# printed fields: 1,3,5,6,8,9,10,11,12,13,14,15,16,17,24,25,26,28,30,32,38,39,56,63,69,75,81,82,85,86,65,71,79,26,27
N=['id','utc','code','sol','ra','sra','de','sde','lam','slam','bet','sbet','vg','svg','a','sa','e','i','peri','node','q','sq','az','svavg','shb','she','qc','mfe','nst','st','slat','slat2','F','e2','se']
fs=[]
for f in sorted(glob.glob('raw/*.csv')):
    d=pd.read_csv(f,sep=';',names=N,comment='#',na_values=['nan','...'],keep_default_na=True,low_memory=False)
    d['utc']=pd.to_datetime(d.utc.str[:10]+' '+d.utc.str[10:],errors='coerce'); fs.append(d)
d=pd.concat(fs); 
for c in N:
    if c not in('id','utc','code','st'): d[c]=pd.to_numeric(d[c],errors='coerce')
d['yr']=d.utc.dt.year; d['scl']=(d.lam-d.sol)%360
d=d.dropna(subset=['sol','ra','vg','utc']).drop_duplicates('id')
d.to_parquet('all.parquet'); print(len(d)); print(d.groupby('yr').size()); print(d[['sra','sde','qc','mfe','nst','se']].describe())
