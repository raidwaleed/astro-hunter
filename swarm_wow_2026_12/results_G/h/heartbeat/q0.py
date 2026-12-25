import sys,time
sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
t=time.time()
print(gaia("select top 5 source_id,solution_type,period,eccentricity,t_periastron,arg_periastron,significance,flags,conf_spectro_period from gaiadr4.nss_two_body_orbit where eccentricity>0.6 and semi_amplitude_primary>20").to_string(),time.time()-t)
