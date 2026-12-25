import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
s=gaia("select * from gaiadr4.sso_source where number_mp in (6051,14254,69235,161553,189252)")
print(s.T.to_string())
d=gaia("select * from gaiadr4.astrometric_satellite_detections where number_mp in (6051,14254)"); print(d.T.to_string())
d=gaia("select * from gaiadr4.astrometric_satellite_phys_model where number_mp in (6051,14254)"); print(d.T.to_string())
