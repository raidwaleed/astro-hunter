import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
import concurrent.futures as cf
def a():
    d=gaia("select source_id,ra,dec,parallax,parallax_error,tentative_parallax_bias,pmra,pmra_error,pmdec,pmdec_error,phot_g_mean_mag,bp_rp,radial_velocity,radial_velocity_error,ruwe from gaiadr4.gaia_source where 1=contains(point('ICRS',ra,dec),circle('ICRS',33.8,59.5,4.5)) and phot_g_mean_mag<15 and parallax between 2.2 and 3.1 and parallax_error<0.06",big=True,budget_s=1200); d.to_csv(WORK+'/recheck/stock2.csv',index=False); return len(d)
def b(k):
    x=epoch([465093354131112960],k); open(WORK+f'/recheck/ns_{k}.csv','wb').write(x); return len(x)
def c():
    d=gaia("select * from gaiadr4.nss_two_body_orbit where source_id=465093354131112960",budget_s=1200); d.to_csv(WORK+'/recheck/ns_orbit.csv',index=False); return len(d)
J={'cluster':(a,),'rv':(b,'EPOCH_PARAMETERS_RVS_SINGLE'),'ast':(b,'EPOCH_ASTROMETRY'),'orb':(c,)}
with cf.ThreadPoolExecutor(2) as x:
    f={x.submit(*v):k for k,v in J.items()}
    for q in cf.as_completed(f):
        try: print(f[q],q.result(),flush=True)
        except Exception as e: print(f[q],'FAILED',repr(e)[:300],flush=True)
