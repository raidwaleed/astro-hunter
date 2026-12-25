import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
import pandas as pd
from concurrent.futures import ThreadPoolExecutor as T
c=pd.read_csv('wd_cands.csv').set_index('sdss_id')
def f(i):
    r=c.loc[i]
    try: return i,claims(float(r.ra),float(r.dec),int(r.gaia_dr3_source_id),())
    except Exception as e: return i,'FAILED '+repr(e)[:200]
with T(4) as p:
    for i,x in p.map(f,[58640185,55764036,57008599,80025249,62245378,78780631,60477185]): print('\n##',i,str(x)[:2500],flush=True)
