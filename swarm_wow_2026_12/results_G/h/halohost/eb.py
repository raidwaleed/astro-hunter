import sys;sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
d=gaia("select * from gaiadr4.vari_eclipsing_binary where source_id=1693818007850160896",budget_s=50).T;print(d.dropna().to_string())
