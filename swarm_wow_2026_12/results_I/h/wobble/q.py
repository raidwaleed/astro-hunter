Q="""select source_id, transit_id, count(*) as n, avg(epoch) as t, avg(al_orbit_residual) as al, avg(al_orbit_residual*al_orbit_residual) as al2,
avg(ra) as ra, avg(dec) as dec, avg(position_angle_scan) as pa, avg(phase_angle) as ph, avg(g_mag) as g, avg(g_mag_reduced) as gr, avg(ac_orbit_residual) as ac,
avg(ra_error_systematic) as es, avg(dec_error_systematic) as ed, avg(ra_dec_correlation_systematic) as rs, avg(ra_error_random) as er, avg(dec_error_random) as edr, avg(ra_dec_correlation_random) as rr,
avg(x_gaia) as xg, avg(y_gaia) as yg, avg(z_gaia) as zg, avg(angular_size) as sz
from gaiadr4.sso_observation where source_id between %d and %d and al_orbit_residual is not null and obs_rejected_by_fit='false' group by source_id, transit_id"""
def rng(a,b): return -4284967296+10*a, -4284967296+10*b+9
