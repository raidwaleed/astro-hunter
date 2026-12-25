import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
s=gaia("select source_id,number_mp from gaiadr4.sso_source where number_mp in (6051,14254,69235,161553,189252)")
ids=','.join(map(str,s.source_id))
d=gaia(f"select * from gaiadr4.sso_observation where source_id in ({ids})",big=True)
d=d.merge(s,on='source_id'); d.to_parquet('main.parquet'); print(d.groupby('number_mp').agg({'transit_id':'nunique','epoch':['size','min','max'],'g_mag':'median'}))
print(d.iloc[0].to_string())
