import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12'); from tools import *
S=506347305284704896
for k in ('XP_SAMPLED','XP_CONTINUOUS','MCMC_GSPPHOT'):
    for st in ('DATAMODEL_STANDARD',):
        try: b=epoch([S],k,structure=st); open(f'{k}.bin','wb').write(b); print(k,len(b),b[:200],flush=True)
        except Exception as e: print(k,'FAIL',re.sub('<[^>]+>|\s+',' ',str(e))[:300],flush=True)
