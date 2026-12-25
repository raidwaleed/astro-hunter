import sys;sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
pd.set_option('display.width',250)
ids='4835899632154347520,2121629147470776704,303768056000635776'
print(gaia(f"select * from gaiadr4.vari_short_timescale where source_id in ({ids})").T.to_string())
for t in ['vari_summary']:
    try: print(gaia(f"select * from gaiadr4.{t} where source_id in ({ids})").T.to_string()[:3500])
    except Exception as e: print(t,repr(e)[:200])
for i in ids.split(','): print(i,dr4_lists(i))
