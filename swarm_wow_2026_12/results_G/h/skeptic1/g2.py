import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
from concurrent.futures import ThreadPoolExecutor
D,E=2052545186930924800,2082162108874588672; A=2182552919272908416
Q=[f"select * from gaiadr4.nss_two_body_orbit where source_id in ({D},{E},{A})",
f"select * from gaiadr4.nss_masses where source_id in ({D},{E})",
f"select * from gaiadr4.gaia_source where source_id in ({D},{E})",
f"select * from gaiadr3.nss_two_body_orbit where source_id in ({D},{E},{A})",
f"select source_id,parallax,parallax_error,ruwe,phot_g_mean_mag,radial_velocity,radial_velocity_error,rv_amplitude_robust,ipd_frac_multi_peak from gaiadr3.gaia_source where source_id in ({D},{E},{A},2182552919272908416)",
"select source_id,ra,dec,phot_g_mean_mag,parallax from gaiadr4.gaia_source where 1=contains(point('ICRS',ra,dec),circle('ICRS',58.20417,53.48361,0.0125))",
"select source_id,ra,dec,phot_g_mean_mag,parallax from gaiadr4.gaia_source where 1=contains(point('ICRS',ra,dec),circle('ICRS',291.22949,37.77549,0.004))",
f"select * from gaiadr4.rvs_two_body_orbit where source_id in ({D},{E})",
f"select * from gaiadr4.nss_acceleration_astro where source_id in ({D},{A})"]
def r(q):
    try: return q,gaia(q,budget_s=100)
    except Exception as e: return q,repr(e)[:300]
with ThreadPoolExecutor(3) as ex:
    for q,o in ex.map(r,Q):
        print('##',q[:120]); 
        if isinstance(o,str): print('FAIL',o)
        else: print(o.dropna(axis=1,how='all').T.to_string(),flush=True)
