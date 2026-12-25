import sys;sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
import threading
m=pd.read_csv('map.csv');T=[1734533812483812736,6033785806546839936,5698817012142459136]
ids=T+[int(x) for x in m.source_id if int(x) not in T]
def f(k):
    q=ids[k:k+12]
    try:
        r=requests.get(DATALINK,params={"ID":",".join(map(str,q)),"RETRIEVAL_TYPE":"EPOCH_PHOTOMETRY","RELEASE":"Gaia DR4","DATA_STRUCTURE":"DATAMODEL_STANDARD","FORMAT":"csv","VALID_DATA":"false"},timeout=100)
        if r.ok and r.content[:2]==b'PK': open(f'ep_{k}.bin','wb').write(r.content)
        print(k,r.status_code,len(r.content),r.content[:80],flush=True)
    except Exception as e: print(k,repr(e)[:100],flush=True)
for k in range(0,144,12): f(k)
