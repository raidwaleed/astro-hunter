import sys
sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
from concurrent.futures import ThreadPoolExecutor
P={int(l.split()[0]):(float(l.split()[-2]),float(l.split()[-1])) for l in open('tic_ids.txt')}
def f(a):
    t,s=a
    try: 
        r=vizier_rows(s,*P[t],8,5);return a,[l for l in r.splitlines() if l and not l.startswith('#')][:5]
    except Exception as e: return a,'FAIL '+repr(e)[:120]
S=['B/vsx/vsx','B/sb9/main','J/AJ/151/68','J/A+A/691/A242','J/ApJS/258/16','I/357/tbosb1','I/239/hip_main','I/358/veb']
with ThreadPoolExecutor(4) as ex:
    for a,r in ex.map(f,[(t,s) for t in (158406087,139103312,131133986,66521826) for s in S]):print(a,str(r)[:900],flush=True)
