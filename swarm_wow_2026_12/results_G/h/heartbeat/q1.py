import sys,time
sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
t0=time.time()
q="""select n.source_id,n.solution_type,n.ra,n.dec,n.period,n.period_error,n.eccentricity,n.eccentricity_error,n.semi_amplitude_primary as k1,n.semi_amplitude_primary_error as k1e,n.semi_amplitude_secondary as k2,n.semi_amplitude_secondary_error as k2e,n.t_periastron,n.t_periastron_error,n.arg_periastron,n.arg_periastron_error,n.significance,n.flags,n.gof,n.efficiency,n.conf_spectro_period,n.rv_n_good_obs_primary as nrv,n.mass_ratio,n.inclination,
g.phot_g_mean_mag as g,g.bp_rp,g.parallax as plx,g.parallax_error as eplx,g.ruwe
from gaiadr4.nss_two_body_orbit as n join gaiadr4.gaia_source as g on g.source_id=n.source_id
where n.semi_amplitude_primary>0 and n.eccentricity>%s and n.eccentricity<=%s and n.period>1.5 and n.period<400 and g.phot_g_mean_mag<13.5 and n.eccentricity>4*n.eccentricity_error
and n.semi_amplitude_primary>8*n.semi_amplitude_primary_error"""
out=[]
for a,b in [(.3,.4),(.4,.5),(.5,.65),(.65,1)]:
    d=gaia(q%(a,b),big=True); print(a,b,len(d),round(time.time()-t0),flush=True); out.append(d)
d=pd.concat(out); d.to_csv('sb.csv',index=False)
print(d.solution_type.value_counts()); print(d.describe().T.to_string())
