import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
from concurrent.futures import ThreadPoolExecutor
C={'J2022':(305.7170,37.7390),'J1620':(245.0392,12.9465),'J0353':(58.3156,9.9426)}
def f(a):
    k,s=a
    try:
        L=[l for l in vizier_rows(s,*C[k],5,5).splitlines() if l and l[0]!='#']
        return k,s,(dict((x.strip(),y.strip()) for x,y in zip(L[0].split('\t'),L[3].split('\t')) if y.strip()) if len(L)>3 else None)
    except Exception as e: return k,s,'FAIL '+str(e)[:60]
J=[(k,s) for s in('J/ApJS/204/5/table2','B/vsx/vsx','J/MNRAS/455/3413/table6','J/A+A/682/A5','I/358/varisum') for k in C]
with ThreadPoolExecutor(3) as p:
    for r in p.map(f,J): print(str(r)[:600],flush=True)
