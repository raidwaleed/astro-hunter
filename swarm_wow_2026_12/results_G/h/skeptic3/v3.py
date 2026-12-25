import sys;sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
from concurrent.futures import ThreadPoolExecutor
D=(80.04421,-50.61488);C=(190.24826,-31.73811)
J=[('D',c,D) for c in ('J/A+A/692/A150/allskytg','J/A+A/692/A150/lops2tg','J/MNRAS/510/4308/table6','J/A+A/695/A75/met-poor','J/MNRAS/520/5635/tablea1','J/A+A/687/A177','J/ApJS/246/4/catalog','J/A+A/645/A69','I/360/binmass','J/MNRAS/522/29')]+[('C',c,C) for c in ('I/357/tboasb1c','I/357/tbosb1','I/360/binmass','J/ApJ/743/184/table1','J/AJ/152/19/table5','J/MNRAS/491/5248','J/A+A/692/A247/table1','J/A+A/704/A317','J/MNRAS/522/29','J/AJ/155/39/Variables','J/AJ/156/241/table4','J/MNRAS/427/2917/ptypes')]
def f(j):
    try:
        t=vizier_rows(j[1],*j[2],6);L=[l for l in t.splitlines() if l and not l.startswith('#')]
        return j[:2],(0,) if len(L)<4 else (len(L)-3,L[0][:330],L[3][:330])
    except Exception as e: return j[:2],('FAIL',repr(e)[:80])
with ThreadPoolExecutor(4) as ex:
    for r in ex.map(f,J): print(*r,flush=True)
