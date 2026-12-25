import os,sys;os.environ['WOW_WORK']='/tmp/claude-0/s/552795760201/scratchpad/wow';sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
ra,dec,i=float(sys.argv[1]),float(sys.argv[2]),int(sys.argv[3])
r=claims(ra,dec,i,sys.argv[4:]);
for k,v in r.items(): print(k,':',str(v)[:3500])
