import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12'); from tools import *
for r,d in [(89.8543,-43.5119),(95.0220,-57.2458),(140.2664,-32.7164)]:
    try: c=vizier_cone(r,d,4); print(r,d,len(c)); [print('  ',k,v[:90]) for k,v in c.items() if any(w in (k+v).lower() for w in ('vari','puls','transient','outburst','tess','dor','asas','flare'))]
    except Exception as e: print(r,'FAIL',str(e)[:80])
