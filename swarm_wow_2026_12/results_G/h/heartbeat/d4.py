import sys
sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
ids="5390050335756327040,2049132405932583680,6160666115465003904,284970706429482752,2128705982262660224"
for q in (f"select source_id,classifier_name,classifier_best_class_name,classifier_best_class_prob,prob_hb,prob_ell,prob_ecl from gaiadr4.vari_classifier_result where source_id in ({ids})",f"select source_id,period,eccentricity from gaiadr4.rvs_two_body_orbit where source_id in ({ids})",f"select source_id,m1,m2,m2_lower,m2_upper,fluxratio,fluxratio_upper,combination_method from gaiadr4.nss_masses where source_id in ({ids})"):
    try: print(gaia(q,budget_s=50).to_string(),flush=True)
    except Exception as e: print('FAIL',repr(e)[:200],flush=True)
for i in ids.split(',')[:3]:
    try: print(i,dr4_lists(i),flush=True)
    except Exception as e: print(i,'lists FAIL',repr(e)[:100],flush=True)
