import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12'); from tools import *
d=pd.read_csv('pre.csv').set_index('source_id')
for s in (506347305284704896,465584286070056192,430940392672798976):
    x=d.loc[s]
    try:
        c=vizier_cone(x.ra,x.dec,2); print('##',s,len(c)); print('\n'.join(k+'  '+v[:90] for k,v in c.items() if '/' in k),flush=True)
    except ArchiveError as e: print(s,'FAIL',str(e)[:200],flush=True)
