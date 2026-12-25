import sys;sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
for n,a,b in [('A',56.14178,-45.50044),('B1',274.6015,46.95593),('B2',24.81384,31.40533)]:
    for s in ['J/MNRAS/508/3877/maincat','J/MNRAS/488/2892']:
        L=[l for l in vizier_rows(s,a,b,5).splitlines() if l and l[0]!='#']
        print(n,s,{h.strip():v.strip() for h,v in zip(L[0].split('\t'),L[3].split('\t')) if v.strip()})
def nz(ra,de,r):
    return [l for l in vizier_rows('B/vsx/vsx',ra,de,r).splitlines() if l and l[0]!='#'][3:]
print('VSX B2 60"',nz(24.81384,31.40533,60));print('VSX HD78643',nz(137.1,-0,1) if 0 else '')
