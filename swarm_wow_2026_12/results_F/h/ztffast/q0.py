import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
d=gaia("""select v.source_id,v.frequency,v.amplitude_estimate,v.mean_of_fov_abbe_values as abbe,v.number_of_fov_transits as nfov,g.ra,g.dec,g.parallax,g.parallax_over_error as poe,g.phot_g_mean_mag as gmag,g.bp_rp,g.ruwe,g.phot_g_mean_flux_over_error as fluxsnr,g.phot_g_n_obs as ngobs
from gaiadr4.vari_short_timescale v join gaiadr4.gaia_source g on g.source_id=v.source_id
where g.parallax_over_error>4 and g.bp_rp<1.0 and g.phot_g_mean_mag+5*log10((abs(g.parallax)+0.00001)/100)>4+4*g.bp_rp and g.phot_g_mean_mag+5*log10((abs(g.parallax)+0.00001)/100)>2.5 and g.dec>-30""",big=True,budget_s=900)
d.to_csv('short_wd.csv',index=False); print(d.shape); print(d.describe().T.to_string())
