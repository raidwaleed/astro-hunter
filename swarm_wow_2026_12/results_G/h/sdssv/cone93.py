import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
from concurrent.futures import ThreadPoolExecutor as T
P={'93024263':(56.14178,-45.50044),'67617330':(274.6015,46.95593),'67848554':(281.27628,50.90334),'116633596':(24.81384,31.40533)}
def f(k):
    try: x=vizier_cone(*P[k],5); return k,[(a,str(b)[:75]) for a,b in x.items() if a.startswith('J/') and a.count('/')==3 or a.startswith('B/')]
    except Exception as e: return k,'FAILED '+repr(e)[:200]
with T(4) as p:
    for r in p.map(f,P): print(r,flush=True)
