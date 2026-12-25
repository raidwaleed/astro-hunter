import sys,time; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12'); from tools import *
d=gaia("select top 5 * from gaiadr4.vari_summary where trimmed_range_mag_g_fov>0.8 and abbe_mag_g_fov<0.03")
print(d.T.to_string())
