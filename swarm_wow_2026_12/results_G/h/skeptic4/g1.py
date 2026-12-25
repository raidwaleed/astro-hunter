import sys;sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
import pandas as pd;pd.set_option('display.width',250,'display.max_columns',60)
q=lambda ra,de,r:f"select source_id,ra,dec,parallax,parallax_error,pmra,pmdec,ruwe,phot_g_mean_mag as gmag,bp_rp,phot_bp_rp_excess_factor as bprpex,distance(point({ra},{de}),point(ra,dec)) as sep from gaiadr4.gaia_source where 1=contains(point(ra,dec),circle({ra},{de},{r/3600:.6f})) order by sep"
for n,ra,de,r in [('A',56.14178,-45.50044,30),('B1',274.6015,46.95593,20),('B2',24.81384,31.40533,20)]:
    try: print(n);print(gaia(q(ra,de,r)).to_string())
    except Exception as e: print('FAIL',repr(e)[:300])
