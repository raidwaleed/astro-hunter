import sys;sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
for n,a,b in [('K216',251.204385,-28.067969),('I08005',120.669624,-24.078502)]:
  for s in ['I/284/out','II/336/apass9','I/259/tyc2']:
    try:
        L=[l for l in vizier_rows(s,a,b,4,3).splitlines() if l and l[0]!='#']
        if len(L)>3: print(n,s,{k:v.strip() for k,v in zip(L[0].split('\t'),L[3].split('\t')) if re.search('mag|Epoch|epoch|MJD|Psf',k) and v.strip() and k[:2]!='e_'},flush=True)
        else: print(n,s,'no row',flush=True)
    except Exception as e: print(n,s,repr(e)[:80],flush=True)
