import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
from concurrent.futures import ThreadPoolExecutor
P={'A':(311.12417,54.10186),'C':(58.20417,53.48361),'D':(291.22949,37.77549),'E':(300.23840,45.02451)}
def r(k):
    try: return k,vizier_cone(*P[k],r_arcsec=4)
    except Exception as e: return k,'FAIL '+repr(e)[:200]
with ThreadPoolExecutor(3) as e:
    for k,o in e.map(r,P):
        print('##',k,len(o)); 
        if isinstance(o,str): print(o)
        else:
            for c,t in o.items():
                if re.search(r'binar|puls|oscill|seism|giant|eclips|delta|cephei|TESS|Kepler|mass|companion|alpha|white|rotat|thick|young|merger',str(t),re.I) and re.match(r'J/|V/|B/',c): print('  ',c,str(t)[:100])
        sys.stdout.flush()
