import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12'); from tools import *
import numpy as np
from concurrent.futures import ThreadPoolExecutor
def one(ab):
    a,b=ab
    for k in range(2):
        try: return gaia(f"""select v.source_id,v.median_mag_g_fov as m,v.min_mag_g_fov as mn,v.max_mag_g_fov as mx,v.abbe_mag_g_fov as ab,g.ra,g.dec,g.bp_rp,g.parallax,g.ag,g.teff from gaiadr4.vari_summary as v join gaiadr4.gaia_source as g using (source_id) where v.median_mag_g_fov between {a} and {b} and v.mad_mag_g_fov<0.012 and v.num_selected_g_fov>=20 and v.abbe_mag_g_fov<0.6 and v.pearson_mag_bp_rp>0.6 and v.in_vari_eclipsing_binary='f' and (v.median_mag_g_fov-v.min_mag_g_fov between 0.045 and 0.25 or v.max_mag_g_fov-v.median_mag_g_fov between 0.045 and 0.25) and g.bp_rp between 0.0 and 1.2 and g.parallax>0.3""",big=True,budget_s=170)
        except Exception as e: er=repr(e)[:200]
    print('FAIL',ab,er,flush=True);return None
E=[(12.5+.15*i,12.65+.15*i-1e-6) for i in range(8)]
with ThreadPoolExecutor(2) as ex: R=[x for x in ex.map(one,E) if x is not None]
d=pd.concat(R);d['MG']=d.m+5*np.log10(d.parallax/100) if 'np' in globals() else None;d.to_csv('bl.csv',index=False);print(len(R),len(d))
