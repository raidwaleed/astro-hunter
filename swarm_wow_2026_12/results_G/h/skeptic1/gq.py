import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
import pandas as pd
pd.set_option('display.width',250,'display.max_columns',60)
for n,ra,dec,r in (("A",311.12417,54.10186,60),("B",300.51625,39.76556,75),("C",58.20417,53.48361,60),("D",291.22949,37.77549,25),("E",300.23840,45.02451,25)):
    try:
        d=gaia(f"select source_id,ra,dec,phot_g_mean_mag g,bp_rp,parallax,parallax_error pe,pmra,pmdec,ruwe,distance(point({ra},{dec}),point(ra,dec))*3600 as sep,radial_velocity,non_single_star from gaiadr4.gaia_source where 1=contains(point(ra,dec),circle({ra},{dec},{r/3600})) order by phot_g_mean_mag")
        print(n,len(d)); print(d.head(14).to_string(),flush=True)
    except Exception as e: print(n,"FAIL",repr(e)[:400],flush=True)
