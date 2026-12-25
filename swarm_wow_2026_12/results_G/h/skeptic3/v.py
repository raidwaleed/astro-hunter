import sys;sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
from concurrent.futures import ThreadPoolExecutor
J=[(c,n,ra,de) for n,ra,de in (('C',190.24826,-31.73811),('D',80.04421,-50.61488),('A',163.66883,-41.74887),('B',295.34676,38.45795)) for c in ('B/vsx/vsx','B/wds/wds','J/MNRAS/506/2269','B/sb9/main','I/357/tbooc')]
def f(j):
    try:
        t=vizier_rows(j[0],j[2],j[3],8); L=[l for l in t.splitlines() if l and not l.startswith('#')]; return j[:2],len(L),[l[:260] for l in L[:5]]
    except Exception as e: return j[:2],'FAIL',repr(e)[:80]
with ThreadPoolExecutor(3) as ex:
    for r in ex.map(f,J): print(*r,flush=True)
