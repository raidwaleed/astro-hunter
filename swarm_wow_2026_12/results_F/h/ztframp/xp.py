import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12'); from tools import *
from concurrent.futures import ThreadPoolExecutor
def f(a):
    k,rel,i=a
    try:
        r=requests.get(DATALINK,params={"ID":str(i),"RETRIEVAL_TYPE":k,"RELEASE":rel,"DATA_STRUCTURE":"INDIVIDUAL","FORMAT":"csv","VALID_DATA":"false"},timeout=100,headers=UA)
        open(f'dl_{k}_{rel[-1]}.bin','wb').write(r.content); print(k,rel,r.status_code,len(r.content),r.content[:150],flush=True)
    except Exception as e: print(k,rel,'FAIL',repr(e)[:100],flush=True)
m=gaia("select * from gaiadr4.dr3_neighbourhood where dr4_source_id=506347305284704896",budget_s=40) if 0 else None
S=506347305284704896
with ThreadPoolExecutor(2) as ex: list(ex.map(f,[('XP_SAMPLED','Gaia DR4',S),('XP_SAMPLED','Gaia DR3',S),('EPOCH_PHOTOMETRY','Gaia DR4',S)]))
