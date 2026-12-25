import sys;sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
import json
pd.set_option('display.width',250,'display.max_columns',60)
P=[(313.254334,4.176389),(251.204385,-28.067969),(120.669624,-24.078502),(203.655879,-58.892329),(72.960276,-75.059797),(96.025799,-9.647804)]
w=' or '.join(f"1=contains(point('ICRS',ra,dec),circle('ICRS',{a},{b},0.006))" for a,b in P)
d=gaia(f"select source_id,ra,dec,phot_g_mean_mag,phot_bp_mean_mag,phot_rp_mean_mag,parallax,parallax_error,pmra,pmdec,ruwe from gaiadr4.gaia_source where {w}");d=d.sort_values('ra');print(d.to_string())
d.to_csv('gaia_nb.csv',index=False)
for a,b in P:
    try: print(a,b,json.dumps(vizier_cone(a,b,3),indent=0)[:3500])
    except Exception as e: print(repr(e)[:200])
