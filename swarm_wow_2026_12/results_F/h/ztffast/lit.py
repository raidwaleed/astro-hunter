import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
from concurrent.futures import ThreadPoolExecutor
C={'J2022':(305.7170,37.7390),'J1620':(245.0392,12.9465),'J2320':(350.1242,-17.9596),'J0353':(58.3156,9.9426)}
def f(a):
    k,s=a
    try: 
        t=vizier_rows(s,*C[k],5,5); L=[l for l in t.splitlines() if l and l[0]!='#']
        return k,s,(dict((x.strip(),y.strip()) for x,y in zip(L[0].split('\t'),L[3].split('\t')) if y.strip()) if len(L)>3 else None)
    except Exception as e: return k,s,'FAIL '+str(e)[:80]
S=['J/MNRAS/508/3877/spec','J/MNRAS/508/3877/maincat','J/ApJS/249/18/table2','B/wd/catalog','V/154/sdss16']
with ThreadPoolExecutor(3) as p:
    for r in p.map(f,[(k,s) for s in S for k in C]): print(r,flush=True)
for k,(ra,dec) in C.items():
    b=get('https://skyserver.sdss.org/dr18/SkyServerWS/SearchTools/SqlSearch',{'cmd':f"select top 5 s.plate,s.mjd,s.fiberid,s.class,s.subclass,s.z from specobj s where s.ra between {ra-.002} and {ra+.002} and s.dec between {dec-.002} and {dec+.002}",'format':'csv'},timeout=20,tries=1) if 1 else ''
    print(k,b[:300],flush=True)
