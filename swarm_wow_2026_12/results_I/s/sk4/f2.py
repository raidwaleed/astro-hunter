import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
pd.set_option('display.width',200)
s=gaia("select * from gaiadr4.sso_source where number_mp in (6051,14254,69235,161553,189252)")
c=[k for k in s if s[k].astype(str).str.len().max()<60]
print(s[c].T.to_string())
for t in ('detections','phys_model'):
  d=gaia(f"select * from gaiadr4.astrometric_satellite_{t} where number_mp in (6051,14254)"); print(t,len(d),d.head().T.to_string() if len(d) else '')
s[['number_mp','source_id']].to_csv('ids.csv',index=False)
