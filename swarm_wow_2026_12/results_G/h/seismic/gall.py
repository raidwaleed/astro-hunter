import os,sys; os.environ['WOW_WORK']='/tmp/claude-0/s/552795760201/scratchpad/wow'; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
import pandas as pd,numpy as np
from concurrent.futures import ThreadPoolExecutor
a=pd.read_pickle('master.pkl'); a=a[a.GaiaDR3.notna()]
ok=a.Mass.notna(); ids=a[ok].GaiaDR3.tolist(); print(len(ids))
ch=[ids[i:i+1900] for i in range(0,len(ids),1900)]
def f(j):
    k,c=j; s=','.join(c); r=[]
    q1=f"select n.dr3_source_id,n.angular_distance,g.source_id,g.parallax,g.parallax_error,g.pmra,g.pmdec,g.ra,g.dec,g.ruwe,g.phot_g_mean_mag,g.bp_rp,g.radial_velocity,g.radial_velocity_error,g.rv_nb_transits,g.rv_renormalised_gof,g.vbroad,g.vbroad_error,g.fraction_double_lined from gaiadr4.dr3_neighbourhood n join gaiadr4.gaia_source g on g.source_id=n.source_id where n.dr3_source_id in ({s})"
    cols='source_id,solution_type,period,period_error,eccentricity,eccentricity_error,semi_amplitude_primary,semi_amplitude_primary_error,center_of_mass_velocity,inclination,semi_major_axis,parallax,significance'
    q2=f"select {cols} from gaiadr4.nss_two_body_orbit where source_id in ({s})"
    for n,q in(('gs',q1),('orb',q2)):
        try: x=gaia(q,big=True); x.to_csv(f'chunks/{n}_{k}.csv',index=False); print(n,k,len(x),flush=True)
        except Exception as e: print('FAIL',n,k,str(e)[:200],flush=True)
os.makedirs('chunks',exist_ok=True)
with ThreadPoolExecutor(4) as e: list(e.map(f,enumerate(ch)))
print('ALLDONE')
