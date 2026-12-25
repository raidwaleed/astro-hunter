import sys;sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
from concurrent.futures import ThreadPoolExecutor as T
S=['II/246/out','II/328/allwise','II/365/catwise','II/363/unwise','II/319/las9','II/319/gcs9','II/335/galex_ais','II/349/ps1','V/154/sdss16']
C=[(n,s,a,b) for n,a,b in [('B1',274.6015,46.95593),('B2',24.81384,31.40533)] for s in S]+[('A',s,56.14178,-45.50044) for s in ['II/335/galex_ais','II/365/catwise','II/367/vhs_dr5','II/371/des_dr2']]
def f(x):
    n,s,a,b=x
    try:
        L=[l for l in vizier_rows(s,a,b,4).splitlines() if l and l[0]!='#']
        return n,s,[{h.strip():v.strip() for h,v in zip(L[0].split('\t'),l.split('\t')) if v.strip() and any(k in h.lower() for k in('mag','_ra','_de','flux','fuv','nuv','fw','class'))} for l in L[3:]]
    except Exception as e: return n,s,'FAIL',repr(e)[:150]
with T(4) as p:
    for r in p.map(f,C): print(str(r)[:900],flush=True)
