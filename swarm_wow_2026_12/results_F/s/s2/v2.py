import sys;sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
S={'sdB':(313.25433,4.17639,['J/A+A/600/A50','I/284/out','I/305/out','I/271','II/349/ps1','I/317/sample','J/MNRAS/410/2095','J/MNRAS/427/2180','II/335/galex_ais','II/246/out','I/350/gaiaedr3','J/MNRAS/497/67','I/353/gsc242','II/336/apass9']),'K216':(251.20439,-28.06797,['I/284/out','I/305/out','II/246/out','B/vsx/vsx','II/336/apass9','II/366/catv2021','B/denis/denis','I/353/gsc242']),'I08':(120.66962,-24.0785,['I/284/out','I/305/out','II/336/apass9','B/vsx/vsx','II/366/catv2021','I/353/gsc242','B/gcvs/gcvs_cat'])}
for n,(ra,dec,L) in S.items():
  for s in L:
    try:
        t=[l for l in vizier_rows(s,ra,dec,4,3).splitlines() if l and l[0]!='#']
        if len(t)>3: 
            print('\n',n,s,{k:v.strip() for k,v in zip(t[0].split('\t'),t[3].split('\t')) if v.strip() and k[:2]!='e_' and k[0]!='_'},flush=True)
        else: print(n,s,'no row',flush=True)
    except Exception as e: print(n,s,'FAIL',repr(e)[:90],flush=True)
