import os,sys; os.environ['WOW_WORK']='/tmp/claude-0/s/552795760201/scratchpad/wow'; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
import pandas as pd
c=pd.read_csv('/home/user/astro-hunter/swarm_wow_2026_12/gaia_dr4_schema/columns.csv.gz')
print(c.columns.tolist())
g=c[c.iloc[:,0].astype(str).str.contains('gaia_source$')]
print(' '.join(g.iloc[:,1].astype(str)))
