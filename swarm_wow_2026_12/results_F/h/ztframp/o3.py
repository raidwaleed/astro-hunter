import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12'); from tools import *
for n,ra,dec,r in (('V496Sct?',280.9399,-7.6118,10),('lead',29.097555,59.160277,30),('V339Del',305.87784,20.76768,5)):
    for c in ('B/vsx/vsx','B/gcvs/gcvs_cat'):
        try: print(n,c,[l for l in vizier_rows(c,ra,dec,r).splitlines() if l and l[0]!='#'][3:6] ,flush=True)
        except Exception as e: print(n,c,'FAIL',str(e)[-80:],flush=True)
b=vizier_rows('B/vsx/vsx',29.097555,59.160277,30); print(b[-700:])
