import glob
from fit import *
import pandas as pd,warnings;warnings.filterwarnings('ignore')
d=pd.concat([pd.read_pickle(g) for g in glob.glob('raw_*.pkl')]).drop_duplicates('access_url')
d['exptime']=pd.to_numeric(d.exptime,errors='coerce');d['s_ra']=pd.to_numeric(d.s_ra,errors='coerce');d['s_dec']=pd.to_numeric(d.s_dec,errors='coerce')
print(len(d),d.date_obs.astype(str).str[:4].value_counts().to_dict(),d.prodtype.value_counts().to_dict())
d=d[(d.exptime>=30)&d.date_obs.astype(str).str.match(r'20[12]\d-')].reset_index(drop=True)
t=Time([s[:19] for s in d.date_obs.astype(str)]).jd
f=fit(load('2026 DE92'));X=cl(f,30,infl=False);O,tt=obspos(t,'W84');P=np.array([np.array(predict(x,f['ep'],O,tt)) for x in X])
d['pra'],d['pde']=P[0,0],P[0,1];c=np.cos(np.radians(d.s_dec));d['sep']=np.hypot((d.pra-d.s_ra)*c,d.pde-d.s_dec);d['sig']=P[1:,0].std(0)*3600
z=d[(d.sep<1.05)].sort_values('date_obs');z.to_pickle('sia2.pkl')
u=z.assign(m=z.date_obs.str[:16]).drop_duplicates('m');print(len(z),len(u));print(u[['m','instrument_name','obs_bandpass','exptime','proctype','prodtype','s_ra','s_dec','sep','sig','pra','pde','proposal_id']].to_string(index=False))
