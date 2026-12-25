import sys;sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
for n,ra,dec in [('sdB',313.25433,4.17639),('K216',251.20439,-28.06797),('I08',120.66962,-24.0785)]:
    try:
        c=vizier_cone(ra,dec,5);print(n,len(c))
        for k,v in c.items(): print('  ',k,v[:110],flush=True)
    except Exception as e: print(n,'FAIL',repr(e)[:200],flush=True)
