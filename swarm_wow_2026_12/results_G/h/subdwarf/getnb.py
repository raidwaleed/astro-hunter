import sys;sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import gaia
d=gaia("select source_id,ra,dec from gaiadr3.gaia_source where source_id in (1951974473245189632)")
NB={275414495:(float(d.ra[0]),float(d.dec[0]))};open('tools_nb.py','w').write('NB='+repr(NB))
