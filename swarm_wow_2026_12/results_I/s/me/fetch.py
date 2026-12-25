import sys,os
os.environ['WOW_WORK']='/tmp/claude-0/s/703135925861/scratchpad/wow'; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import gaia
q="select transit_id,epoch,al_orbit_residual,position_angle_scan,ra,dec,source_id from gaiadr4.sso_observation where source_id="
if sys.argv[1]=='ctl': sid=int(gaia("select source_id from gaiadr4.sso_source where number_mp=4337").source_id.iloc[0])
else: sid=int(sys.argv[1])
d=gaia(q+str(sid)); d.to_pickle(sys.argv[2]); print(sid,len(d))
