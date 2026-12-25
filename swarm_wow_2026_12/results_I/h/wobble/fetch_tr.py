import sys,os,time
sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12'); sys.path.insert(0,os.path.dirname(__file__))
from tools import gaia; from q import *
from concurrent.futures import ThreadPoolExecutor
D=os.path.join(os.path.dirname(__file__),'dl')
def f(a):
    p=f'{D}/tr_{a:06d}.parquet'
    if os.path.exists(p): return
    t=time.time()
    try:
        d=gaia(Q%rng(a,a+699),big=True,budget_s=400,cache=False)
        if len(d)>=50000: print('CAP',a,flush=True)
        d.to_parquet(p); print(a,len(d),round(time.time()-t),flush=True)
    except Exception as e: print('FAIL',a,repr(e)[:150],flush=True)
with ThreadPoolExecutor(3) as ex: list(ex.map(f,range(1,80000,700)))
