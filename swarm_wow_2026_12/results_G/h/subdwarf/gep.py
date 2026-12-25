import sys;sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import epoch
import pandas as pd
from concurrent.futures import ThreadPoolExecutor
b=pd.read_pickle('sample.pkl').set_index('TICID')
T=[int(x) for x in sys.argv[2:]]
ids=[b.GaiaEDR3[t] for t in T]
for a in range(0,len(ids),5):
    try:d=epoch(ids[a:a+5],'EPOCH_PHOTOMETRY');open(f'dl/ep_{sys.argv[1]}_{a}.bin','wb').write(d);print(a,len(d),d[:60])
    except Exception as e:print('FAIL',a,str(e)[:300])
