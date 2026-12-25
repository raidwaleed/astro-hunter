import sys,json;sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
n,a,b=sys.argv[1],float(sys.argv[2]),float(sys.argv[3])
try:
    v=vizier_cone(a,b,3);json.dump(v,open(f'viz_{n}.json','w'),indent=0);print(n,len(v))
    for k,t in v.items(): print(' ',k,t[:90])
except Exception as e: print(n,repr(e)[:200])
try: print(n,'VSX',[l for l in vizier_rows('B/vsx/vsx',a,b,4).splitlines() if l and l[0]!='#'][3:])
except Exception as e: print(n,repr(e)[:200])
