import sys,os; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12'); os.environ['WOW_WORK']='/tmp/claude-0/s/352139736093/scratchpad/wow/s/s4'
from tools import *
d=gaia('select * from gaiadr4.vari_short_timescale where source_id in (3302538209462061696,2058001302926573568,4463278341254993920)')
for i in d.index: print(d.loc[i].dropna().to_dict())
d=gaia('select * from gaiadr4.vari_classifier_result where source_id in (3302538209462061696,2058001302926573568,4463278341254993920)'); print(d.to_string())
