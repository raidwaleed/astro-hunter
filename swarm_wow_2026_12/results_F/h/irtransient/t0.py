import sys,time; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12'); from tools import *
for q in ["select table_name from TAP_SCHEMA.tables where table_name like '%varwise%' or table_name like '%neowise%' or table_name like '%hecate%'",
 "select count(*) n from neowiser_p1bs_psd where contains(point('ICRS',ra,dec),circle('ICRS',233.7382,23.5035,0.0014))=1"]:
    t=time.time()
    try: print(tap('irsa',q,budget_s=50).to_string(),time.time()-t)
    except Exception as e: print('ERR',str(e)[:300])
