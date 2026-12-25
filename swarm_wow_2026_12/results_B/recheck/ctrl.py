import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
d=gaia("""select top 12 source_id,ra,dec,phot_g_mean_mag,bp_rp,parallax,radial_velocity,radial_velocity_error,rv_nb_transits from gaiadr4.gaia_source
where phot_g_mean_mag between 9 and 10.5 and bp_rp between -0.2 and -0.08 and radial_velocity is not null and radial_velocity_error<6 and parallax between 1 and 3""",budget_s=1500,big=True)
print(d.to_string(),flush=True); d.to_csv(WORK+'/recheck/ctrl.csv',index=False)
for s in d.source_id[:4]:
    try:
        b=epoch([int(s)],'EPOCH_SPECTRUM_RVS'); open(WORK+f'/recheck/ctrl_{s}.zip','wb').write(b); print(s,len(b),flush=True)
    except Exception as e: print(s,'FAILED',repr(e)[:200],flush=True)
