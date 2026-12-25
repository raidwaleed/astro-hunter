from t import *
import concurrent.futures as cf
Q=["select dr3_source_id,dr4_source_id,angular_distance,magnitude_difference from gaiadr4.dr3_neighbourhood where dr3_source_id=3379522027909476480 or dr4_source_id=3379522027909476352",
"select source_id,ra,dec,phot_g_mean_mag,bp_rp,parallax,parallax_error,ruwe,radial_velocity,radial_velocity_error,teff,logg,phot_variable_flag from gaiadr4.gaia_source where source_id in (3379522027909476352,3379522027909476480)",
"select * from gaiadr3.nss_two_body_orbit where source_id in (3379522027909476352,3379522027909476480,120581932685904128,1951974438885449984,1143749073667258240,5374644253706949632)"]
def f(q):
    try: return gaia(q).T.dropna().to_string()
    except Exception as e: return 'FAIL '+repr(e)[:300]
with cf.ThreadPoolExecutor(3) as x:
    for r in x.map(f,Q): print(r,'\n--',flush=True)
for s in (1951974438885449984,1143749073667258240,5374644253706949632,3379522027909476352):
    try: print(s,dr4_lists(s),flush=True)
    except Exception as e: print(s,'FAIL',repr(e)[:200])
