import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
import pandas as pd
pd.set_option('display.width',250,'display.max_columns',60)
for n,ra,dec,r in (("A",311.12417,54.10186,60),("B",300.51625,39.76556,75),("C",58.20417,53.48361,60),("D",291.22949,37.77549,25),("E",300.23840,45.02451,25)):
    try:
        d=gaia(f"select source_id,ra,dec,phot_g_mean_mag,bp_rp,parallax,parallax_error,pmra,pmdec,ruwe,radial_velocity from gaiadr4.gaia_source where 1=contains(point('ICRS',ra,dec),circle('ICRS',{ra},{dec},{r/3600}))").sort_values('phot_g_mean_mag')
        d['sep']=np.hypot((d.ra-ra)*np.cos(np.radians(dec)),d.dec-dec)*3600
        print(n,len(d)); print(d.head(14).round(3).to_string(),flush=True)
    except Exception as e: print(n,"FAIL",repr(e)[:900],flush=True)
