import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12'); from tools import *
import warnings; warnings.filterwarnings('ignore')
for n,ra,de in (('V0168',226.8369,14.67878),('V0247',260.02196,53.95080),('V0630',159.92879,-.70789)):
    b=cutout(ra,de,'ls-dr10',size=200,out=f'{n}_ls.jpg')
    for s in ('J/ApJS/252/32','J/ApJ/961/211','J/A+A/695/A228','J/ApJS/258/21','V/154/sdss16','VII/294'):
        try:
            t=vizier_rows(s,ra,de,5,3); r=[l for l in t.splitlines() if l and l[0]!='#']; print(n,s,len(r),'|'.join(r[:1])[:200],'\n   ',(r[3] if len(r)>3 else '')[:260],flush=True)
        except Exception as e: print(n,s,'FAILED',str(e)[:80],flush=True)
