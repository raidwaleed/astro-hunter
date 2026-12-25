import os,sys; os.environ['WOW_WORK']='/tmp/claude-0/s/552795760201/scratchpad/wow'; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
ids='2082162108874588672,2135043159268779648,2077379443754039424'
for q in (f"select source_id,nss_solution_type,significance from gaiadr3.nss_acceleration_astro where source_id in ({ids})",
 f"select source_id,nss_solution_type,significance from gaiadr3.nss_non_linear_spectro where source_id in ({ids})",
 f"select source_id,nss_solution_type,period,eccentricity from gaiadr3.nss_two_body_orbit where source_id in ({ids})",
 f"select source_id,solution_type,mass_solution_type,m1,m2,fluxratio from gaiadr4.nss_masses where source_id in ({ids})",
 f"select * from gaiadr4.nss_masses where source_id in ({ids})"):
    try: print(gaia(q).to_string()[:3000],flush=True)
    except Exception as e: print('FAILED',str(e)[:250],flush=True)
