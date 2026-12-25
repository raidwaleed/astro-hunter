import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
c="source_id,number_mp,denomination,spin_period,spin_period_error,ba_ratio,ca_ratio,pole_long,pole_lat,mag_phase_slope,extrapolated_mag,phot_inversion_flags,phot_inv_sol_residuals,n_photometry_transits,taxonomic_class,ref_epoch_phot"
P=[]
for w in ["spin_period between -8.5 and -0.0001","spin_period between 0 and 8.5"]:
    r=gaia(f"select {c} from gaiadr4.sso_source where {w}",big=True); print(len(r)); P.append(r)
d=pd.concat(P); d.to_csv('spin85.csv',index=False)
a=d.spin_period.abs()
print(np.histogram(a,[0,.1,.5,1,1.5,2,2.1,2.2,2.3,2.5,3,3.5,4,5,6,7,8.5]))
print(pd.crosstab(d.phot_inversion_flags, pd.cut(a,[0,1,2,2.2,2.5,3,5,8.5])).to_string())
