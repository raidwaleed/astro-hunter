import sys;sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
from concurrent.futures import ThreadPoolExecutor as T
def r(a):
    n,src,ra,de,rad=a
    try:
        t=vizier_rows(src,ra,de,rad); L=[l for l in t.splitlines() if l and not l.startswith('#')]
        return n,src,'rows',max(0,len(L)-3*t.count('#Title: ') if 0 else len(L)),' || '.join(L[:8])[:1500]
    except Exception as e: return n,src,'FAIL',repr(e)[:200]
C=[('ctlVSX_HZHer','B/vsx/vsx',254.45755,35.34236,5),('C','B/vsx/vsx',137.13,0,1)]
C=[('ctl HZ Her','B/vsx/vsx',254.45755,35.34236,5)]
for n,a,b in [('A',56.14178,-45.50044),('B1',274.6015,46.95593),('B2',24.81384,31.40533)]:
    for s in ['B/vsx/vsx','B/wd/catalog','B/cb','J/MNRAS/508/3877/maincat','J/MNRAS/488/2892']: C.append((n,s,a,b,5))
# controls: Sirius-free: GD 71 (88.1146,+15.8870)
C+=[('ctl GD71','B/wd/catalog',88.11543,15.88624,8),('ctl GD71','J/MNRAS/508/3877/maincat',88.11543,15.88624,8),('ctl AM Her','B/cb',274.0546,49.8679,8)]
with T(4) as p:
    for x in p.map(r,C): print(x,flush=True)
