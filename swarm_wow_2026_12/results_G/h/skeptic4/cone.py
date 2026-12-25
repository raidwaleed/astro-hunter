import sys;sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
for n,a,b in [('B2',24.81384,31.40533),('A',56.14178,-45.50044)]:
    try:
        d=vizier_cone(a,b,4);print(n,len(d),{k:v[:90] for k,v in d.items() if any(w in v.lower() for w in('dwarf','variab','binar','cataclys','subdwarf','reflection','sdss-v','ztf'))})
    except Exception as e:print(n,'FAIL',repr(e)[:150])
