import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12'); from tools import *
for a in sys.argv[1:]:
    n,ra,de=a.split(','); 
    try:
        c=vizier_cone(float(ra),float(de),4); print('##',n,len(c)); print('; '.join(f'{k}:{t[:60]}' for k,t in c.items() if re.search(r'transient|flare|outburst|variab|TDE|tidal|AGN|Seyfert|quasar|QSO|nuclei|echo|coronal|supernova|IRAS|X-ray|XMM|eROSITA|ROSAT|Swift',t,re.I))[:2500])
    except Exception as e: print('##',n,'VizieR FAILED',str(e)[:150])
