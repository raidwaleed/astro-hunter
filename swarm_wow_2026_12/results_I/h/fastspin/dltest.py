import sys,time; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
t=time.time()
x=gaia("select number_mp,transit_id,epoch,g_mag,g_flux,g_flux_error,g_mag_reduced,phase_angle,ra,dec,x_gaia,y_gaia,z_gaia,level_of_confidence,fov from gaiadr4.sso_observation where number_mp in (491384,60716,335433,455213)"); print(time.time()-t,len(x)); print(x.head(12).to_string())
print(x.groupby('number_mp').transit_id.nunique())
