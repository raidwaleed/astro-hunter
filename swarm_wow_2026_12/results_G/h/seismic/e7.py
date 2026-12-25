import os,sys; os.environ['WOW_WORK']='/tmp/claude-0/s/552795760201/scratchpad/wow'; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
for k,r,d in((2442382,291.22949,37.77549),(8845313,300.2384,45.02451)):
    x=vizier_cone(r,d,3); x=x if isinstance(x,dict) else dict(x); print(k,len(x)); print('\n'.join(f'  {a} {b[:95]}' for a,b in x.items() if a.startswith('J/') and a.count('/')<=3),flush=True)
