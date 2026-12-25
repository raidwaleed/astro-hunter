import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
from concurrent.futures import ThreadPoolExecutor
def r(a):
    try: return a, vizier_rows(*a)
    except Exception as e: return a,'FAIL '+repr(e)[:150]
P={'A':(311.12417,54.10186),'B':(300.51625,39.76556),'C':(58.20417,53.48361)}
J=[(c,)+P[k] for c in ('B/gcvs','B/vsx','I/239','B/wds') for k in 'ABC']
with ThreadPoolExecutor(3) as e:
    for a,o in e.map(r,J):
        print('##',a); print('\n'.join(l[:300] for l in o.splitlines() if l and l[0]!='#')[:1500] or o[:200],flush=True)
