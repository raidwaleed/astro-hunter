import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12'); from tools import *
import numpy as np
P={'P2447040':(196.57399,53.65201),'P2455498':(260.0219,53.9508),'P31715':(159.9288,-0.7079)}
for k in range(2):
  for n,(a,d) in list(P.items()):
    try:
        q=tap('irsa',f"select ra,dec,mjd,w1mpro_ep,w2mpro_ep,saa_sep,qi_fact,moon_masked from allwise_p3as_mep where contains(point('ICRS',ra,dec),circle('ICRS',{a},{d},0.0009))=1",budget_s=55); q=q.sort_values('mjd'); q.to_csv(f'mep_{n}.csv'); q['v']=(q.mjd.diff()>30).cumsum(); print(n,q[q.qi_fact>0].groupby('v').agg(mjd=('mjd','median'),n=('mjd','size'),w1=('w1mpro_ep','median'),s1=('w1mpro_ep','std'),w2=('w2mpro_ep','median'),s2=('w2mpro_ep','std')).round(3).to_string(),flush=True); P.pop(n)
    except Exception as e: print(n,'FAIL',str(e)[:120],flush=True)
