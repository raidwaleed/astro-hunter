import os,sys
os.environ['WOW_WORK']='/tmp/claude-0/s/552795760201/scratchpad/wow'
sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
d=gaia("select dr3_source_id,source_id,angular_distance,magnitude_difference from gaiadr4.dr3_neighbourhood where dr3_source_id in (2182552919272908416,444210776459268736,1312077947328500224)",budget_s=80);print(d.to_string(),flush=True)
for i in d.source_id: print(i,dr4_lists(i),flush=True)
