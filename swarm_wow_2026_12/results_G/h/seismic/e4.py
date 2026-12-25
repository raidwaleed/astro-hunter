import os,sys; os.environ['WOW_WORK']='/tmp/claude-0/s/552795760201/scratchpad/wow'; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
print(gaia("select source_id,ra,dec,phot_g_mean_mag,bp_rp,parallax,parallax_error,pmra,pmra_error,pmdec,pmdec_error,ruwe from gaiadr4.gaia_source where source_id in (2052545186930924800,2052545186929822336)").T.to_string())
try: print(gaia("select * from gaiadr4.nss_resolved_pair where source_id_primary=2052545186930924800 or source_id_secondary=2052545186930924800").T.to_string()[:3000])
except Exception as e: print('pair FAILED',str(e)[:300])
import numpy as np
