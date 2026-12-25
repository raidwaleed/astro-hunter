import sys;sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
for c,ra,de in (('V/133/kic',295.34676,38.45795),('J/ApJS/244/18',295.34676,38.45795),('B/mk/mktypes',295.34676,38.45795),('III/135A/catalog',295.34676,38.45795),('J/A+A/657/A7/tablea1',190.24826,-31.73811),('J/ApJS/254/42',190.24826,-31.73811)):
    try:
        t=vizier_rows(c,ra,de,10 if c[0]!='I' else 60);L=[l for l in t.splitlines() if l and not l.startswith('#')];print(c,len(L),[l[:300] for l in L[:1]+L[3:5]])
    except Exception as e: print(c,'FAIL',repr(e)[:100])
