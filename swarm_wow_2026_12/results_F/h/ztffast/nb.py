import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
for k,(ra,dec) in {'J2022':(305.7170,37.7390),'J1620':(245.0392,12.9465),'J2320':(350.1242,-17.9596),'J0353':(58.3156,9.9426)}.items():
    try:
        d=gaia(f"select source_id,ra,dec,parallax,parallax_error,pmra,pmdec,phot_g_mean_mag as g,bp_rp,ruwe,ipd_frac_multi_peak as mp,distance(point({ra},{dec}),point(ra,dec))*3600 as sep from gaiadr4.gaia_source where 1=contains(point(ra,dec),circle({ra},{dec},{12/3600.}))")
        print(k);print(d.sort_values('sep').round(4).to_string(),flush=True)
    except Exception as e: print(k,'FAIL',str(e)[:200],flush=True)
