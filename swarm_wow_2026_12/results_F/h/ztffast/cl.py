import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
C={'J2022+3744':(305.7170,37.7390),'J2101+2935':(315.3480,29.5892),'J1620+1256':(245.0392,12.9465),'J2320-1757':(350.1242,-17.9596),'J0353+0956':(58.3156,9.9426)}
import re
from concurrent.futures import ThreadPoolExecutor
def f(k):
    try: c=vizier_cone(*C[k],4); return k,{a:b for a,b in c.items()}
    except Exception as e: return k,{'FAIL':str(e)[:80]}
with ThreadPoolExecutor(3) as p:
    for k,c in p.map(f,C): print('\n==',k,len(c)); print(' | '.join(f'{a}:{b[:55]}' for a,b in c.items() if re.search('white|dwarf|varia|magnet|rotat|FAIL|ZTF|puls|period|SDSS|spect|X-ray|radio|DESI|LAMOST',b,re.I)))
