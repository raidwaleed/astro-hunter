import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
import pandas as pd
d=tap('noirlab',"select table_name from tap_schema.tables where table_name like 'desi%' or table_name like 'sdss_dr17%' or table_name like 'sparcl%'");print(d.to_string())
for t,ra,dec in [('bhr',141.945500,7.362083)]:
    for T,rc,dc in [('desi_dr1.zpix','mean_fiber_ra','mean_fiber_dec'),('sdss_dr17.specobj','ra','dec')]:
        try: print(T,tap('noirlab',f"select {rc},{dc},z,zwarn{'' if 'desi' in T else 'ing'},spectype from {T} where q3c_radial_query({rc},{dc},{ra},{dec},0.006)".replace('spectype','class') if 'sdss' in T else f"select {rc},{dc},z,zwarn,spectype,subtype from {T} where q3c_radial_query({rc},{dc},{ra},{dec},0.006)"))
        except Exception as e: print(T,str(e)[:300])
