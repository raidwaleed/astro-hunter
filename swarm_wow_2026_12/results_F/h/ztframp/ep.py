import sys,time; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12'); from tools import *
d=pd.read_csv(sys.argv[1]); 
for i in range(0,len(d),100):
    t=time.time()
    try:
        b=epoch(d.source_id.values[i:i+100]); open(f'{sys.argv[2]}_{i}.bin','wb').write(b); print(i,len(b),b[:20],time.time()-t,flush=True)
    except Exception as e: print(i,'FAIL',e,flush=True)
