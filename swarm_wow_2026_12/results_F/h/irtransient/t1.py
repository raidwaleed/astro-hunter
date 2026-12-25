import sys,time; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12'); from tools import *
d=tap('irsa',"select column_name,description from TAP_SCHEMA.columns where table_name='varwiseext'",budget_s=50); print(d.to_string(max_colwidth=90))
for q in ["select count(*) as n from varwiseext",
 "select top 3 * from varwiseext where contains(point('ICRS',ra,dec),circle('ICRS',233.7382,23.5035,0.05))=1",
 "select count(*) as n from neowiser_p1bs_psd where contains(point('ICRS',ra,dec),circle('ICRS',233.7382,23.5035,0.0014))=1"]:
    t=time.time()
    try: print(tap('irsa',q,budget_s=40).T.to_string(),time.time()-t)
    except Exception as e: print('ERR',str(e)[:300])
