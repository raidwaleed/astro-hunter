import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
q="select count(*) as n, count(spin_period) as nsp, sum(case when n_observations>=250 then 1 else 0 end) as n250 from gaiadr4.sso_source"
try: print(gaia(q))
except Exception as e: print(str(e)[:200])
r=gaia("select top 14 s.* from gaiadr4.sso_observation as s where s.number_mp=0 or s.source_id=-4284373000",big=False) if 0 else None
P=[]
for lo,hi in [(330,361),(361,400),(400,450),(450,5000)]:
    x=gaia(f"select source_id,number_mp,denomination,n_observations,arc_length from gaiadr4.sso_source where spin_period is null and n_observations>={lo} and n_observations<{hi}",big=True); print(lo,len(x)); P.append(x)
pd.concat(P).to_csv('null.csv',index=False)
