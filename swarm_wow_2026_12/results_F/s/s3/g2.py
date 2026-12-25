import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12'); from tools import *
import pandas as pd
import numpy as np,io
I={'P2447040':1563969464181577856,'P2455498a':1419322146836299392,'P2455498b':1419322146837882112}
for n,s in I.items():
    try:
        e=epoch([s],'EPOCH_PHOTOMETRY'); print(n,type(e),list(e)[:3] if isinstance(e,dict) else str(e)[:300]); 
        for k,v in (e.items() if isinstance(e,dict) else []):
            d=v if isinstance(v,pd.DataFrame) else pd.read_csv(io.StringIO(v if isinstance(v,str) else v.decode())); d.to_csv(f'gaia_{n}.csv'); print(k,d.shape,list(d)[:60]); print(d.head(2).T.to_string()[:1500])
    except Exception as x: print(n,'FAIL',str(x)[:300])
    sys.stdout.flush()
