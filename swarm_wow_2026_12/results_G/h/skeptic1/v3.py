import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
from concurrent.futures import ThreadPoolExecutor
A=(311.12417,54.10186);C=(58.20417,53.48361);D=(291.22949,37.77549);E=(300.23840,45.02451);B=(300.51625,39.76556)
J=[('J/A+A/703/A240',)+A,('J/ApJS/263/34',)+A,('V/124/catalog',)+A,('J/MNRAS/522/29/table2',)+C,('J/A+A/703/A240',)+B,('J/A+A/703/A240',)+C,('J/MNRAS/495/3087/catalog',)+D]
def r(a):
    try: return a,vizier_rows(*a)
    except Exception as e: return a,'FAIL '+repr(e)[:150]
with ThreadPoolExecutor(3) as e:
    for a,o in e.map(r,J): print('##',a[:2]); print('\n'.join(l[:260] for l in o.splitlines() if l and l[0]!='#')[:1300] or o[:120],flush=True)
for k,p in (('D',D),('E',E)):
    try:
        o=vizier_cone(*p,r_arcsec=3); print('##',k,len(o)); print([ (c,t[:70]) for c,t in o.items() if re.match('J/',c) and c.count('/')<=3])
    except Exception as x: print('FAIL',k,repr(x)[:150])
    sys.stdout.flush()
