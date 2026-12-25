import sys; from wob import *; import time
from q import *; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12'); from tools import gaia
ids=[317,1509,3749,4337,720,1967,1770,1879,2871,379,22,3673,90,617,1717,2131,5905,4492,5426,8474,13123,22899,17246,55637,47171,134340,9069,18301,5232]
sid=','.join(str(-4284967296+10*i) for i in ids)
import os
d=pd.read_parquet(H+"/dl/controls.parquet") if os.path.exists(H+"/dl/controls.parquet") else gaia((Q%(0,1)).replace("source_id between 0 and 1","source_id in (%s)"%sid),big=True,budget_s=50); d.to_parquet(H+"/dl/controls.parquet")
print(len(d))
for i in ids:
    q=d[d.source_id==-4284967296+10*i]
    if len(q)<15 or i not in SB.index: print(i,len(q));continue
    o=prep(q,i); t=time.time(); f,c,c0=scan(o); b=best(f,c,c0,len(o['t']))
    p,C,_=fitP(o,b[0]); 
    print(i,SB.full_name[i].strip()[:26],'N',len(o['t']),'P %.4f d lp %.1f R %.2f | 2nd %.4f %.1f'%b,'A,B km %.1f %.1f'%(np.linalg.norm(p[:3]),np.linalg.norm(p[3:6])),'H',SB.H[i],'D',SB.diameter[i],'rot',SB.rot_per[i],round(time.time()-t,2),flush=True)
