import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
r=gaia("select source_id,number_mp,denomination,type,spin_period,spin_period_error,ba_ratio,ba_ratio_error,ca_ratio,pole_long,pole_lat,pole_long2,pole_lat2,ba_ratio2,mag_phase_slope,extrapolated_mag,extrapolated_mag_error,phot_inversion_flags,phot_inv_sol_residuals,n_photometry_transits,n_observations,arc_length,taxonomic_class,ref_epoch_phot from gaiadr4.sso_source where spin_period is not null",big=True)
print(type(r),len(r))
import pandas as pd
d=pd.DataFrame(r); d.to_csv('spin.csv',index=False); print(d.describe().T.to_string())
