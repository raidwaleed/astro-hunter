import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
from concurrent.futures import ThreadPoolExecutor as T
import re
P={'93024263':(56.14178,-45.50044,4835899632154347520),'116633596':(24.81384,31.40533,303768056000635776),'67617330':(274.6015,46.95593,2121629147470776704),'67848554':(281.27628,50.90334,2144580907240525568),'75983028':(77.43296,2.11418,3234830931961892224),'91797630':(70.32696,-60.50634,4677770416764876160)}
def f(k):
    ra,de,i=P[k]; out=[]
    try: out.append(('cone',str(vizier_cone(ra,de,5))[:2500]))
    except Exception as e: out.append(('cone FAILED',repr(e)[:150]))
    try: out.append(('dr4',str(dr4_lists(i))[:500]))
    except Exception as e: out.append(('dr4 FAILED',repr(e)[:150]))
    print('\n##',k,out,flush=True)
with T(6) as p: list(p.map(f,P))
