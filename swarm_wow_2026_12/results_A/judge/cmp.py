import sys,os; sys.path.insert(0,'/tmp/claude-0/s/692694774942/scratchpad/wow/h/wdtess')
import pandas as pd,concurrent.futures as cf,time
from star import star
o='/tmp/claude-0/s/692694774942/scratchpad/wow/h/judge_A/'
nm,n=sys.argv[1],int(sys.argv[2]); ids=pd.read_csv(o+f'nb_{nm}.csv').source_id.tolist()[:n]; out={}
def f(s):
    for k in range(3):
        try: return s,star(s)
        except Exception as e: er=e; time.sleep(1)
    return s,None
t=time.time()
with cf.ThreadPoolExecutor(4) as ex:
    for s,d in ex.map(f,ids): out[s]=d
pd.to_pickle(out,o+f'cmp_{nm}.pkl'); print(nm,len(ids),'ok',sum(d is not None and len(d)>0 for d in out.values()),round(time.time()-t))
