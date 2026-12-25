import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12'); from tools import *
# lead plus known controls: V2659 Cyg, V339 Del, Gaia18cjb, PTF14jg, MGAB-V1347
ids='506347305284704896,1861652994654889856,1817026669528976768,3119733165713513088,465584286070056192,430940392672798976'
for q in (f"select source_id,ew_espels_halpha,ew_espels_halpha_uncertainty,ew_espels_halpha_probability,flags_espels_halpha from gaiadr4.ap_xp where source_id in ({ids})",f"select source_id,bp_n_transits,rp_n_transits,bp_chi_squared,bp_n_measurements,rp_chi_squared,rp_n_measurements from gaiadr4.xp_summary where source_id in ({ids})",f"select * from gaiadr4.dr3_neighbourhood where dr4_source_id=506347305284704896"):
    try: print(gaia(q,budget_s=60).to_string(),flush=True)
    except Exception as e: print('FAIL',str(e)[:200],flush=True)
