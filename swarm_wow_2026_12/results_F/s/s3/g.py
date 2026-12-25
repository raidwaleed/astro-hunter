import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12'); from tools import *
import pandas as pd
P={'P2447040':(196.57399,53.65201),'P2455498':(260.0219,53.9508),'P31715':(159.9288,-0.7079)}
for n,(a,d) in P.items():
    try:
        r=gaia(f"select source_id,ra,dec,phot_g_mean_mag,phot_g_n_obs,phot_g_mean_flux_over_error,phot_variable_flag from gaiadr4.gaia_source where 1=contains(point('ICRS',ra,dec),circle('ICRS',{a},{d},0.0008))",budget_s=60); print(n,r.to_string(),flush=True)
        for s in r.source_id[:1]:
            e=epoch([int(s)],'EPOCH_PHOTOMETRY'); e=e if isinstance(e,pd.DataFrame) else pd.DataFrame(e); e.to_csv(f'gaia_{n}.csv'); print(e.shape,list(e)[:40]); print(e.head(3).to_string()[:1200],flush=True)
    except Exception as x: print(n,'FAIL',str(x)[:300],flush=True)
