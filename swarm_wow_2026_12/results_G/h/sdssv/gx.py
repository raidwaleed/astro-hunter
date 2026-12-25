import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
import pandas as pd
c=pd.read_csv('cands2.csv'); ids=c.gaia_dr3_source_id[c.gaia_dr3_source_id>0].astype(int).tolist(); print(len(c),len(ids))
def run(name,q):
    try: x=gaia(q); x.to_csv(name+'.csv',index=False); print(name,len(x),flush=True); return x
    except Exception as e: print(name,'FAILED',repr(e)[-300:],flush=True)
L=','.join(map(str,ids))
x=run('nb',f"select dr3_source_id,source_id as dr4_source_id,angular_distance,magnitude_difference from gaiadr4.dr3_neighbourhood where dr3_source_id in ({L})")
x=x.sort_values('angular_distance').drop_duplicates('dr3_source_id'); L4=','.join(map(str,x.dr4_source_id.astype(int)))
run('g4',f"select source_id,ra,dec,parallax,parallax_error,phot_g_mean_mag,bp_rp,ruwe,radial_velocity,radial_velocity_error,rv_nb_transits,rv_renormalised_gof,rv_assumed_sb2,rv_invalid_reason,vbroad from gaiadr4.gaia_source where source_id in ({L4})")
o=run('orb',f"select * from gaiadr4.nss_two_body_orbit where source_id in ({L4})")
run('orbs',f"select * from gaiadr4.nss_two_body_orbit_supp where source_id in ({L4})")
run('rvso',f"select * from gaiadr4.rvs_two_body_orbit where source_id in ({L4})")
run('eb',f"select * from gaiadr4.vari_eclipsing_binary where source_id in ({L4})")
