import sys
sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
P={int(l.split()[0]):(float(l.split()[-2]),float(l.split()[-1])) for l in open('tic_ids.txt')}
for t in (158406087,139103312,131133986):
    a,d=P[t]
    try: r=gaia(f"select source_id,phot_g_mean_mag as gm,3600*distance(point(ra,dec),point({a},{d})) as sep from gaiadr4.gaia_source where 1=contains(point(ra,dec),circle({a},{d},0.0167)) and phot_g_mean_mag<15.5",budget_s=60);print(t,r.sort_values('sep').to_string())
    except Exception as e: print(t,'FAIL',repr(e)[:100],flush=True)
