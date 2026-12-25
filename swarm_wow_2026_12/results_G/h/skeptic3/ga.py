import sys;sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
import pandas as pd
pd.set_option('display.width',250,'display.max_rows',500)
ids='5390050335756327040,2049132405932583680,6160666115465003904'
d=gaia(f"select * from gaiadr4.nss_two_body_orbit where source_id in ({ids})")
print(d.T.dropna(how='all').to_string())
d=gaia(f"select * from gaiadr4.gaia_source where source_id in ({ids},4772544432132063616,4772544436427055616,4772544436428717952,1693818007850160896)")
d.T.to_csv('src.csv')
want=[c for c in d.columns if any(x in c for x in ['source_id','parallax','pm','radial_vel','rv_','ruwe','phot_g_mean_mag','bp_rp','teff','logg','mh','rad','ipd','lum','vbroad','non_single','variable','ra','dec','distance'])]
print(d[want].T.dropna(how='all').to_string())
