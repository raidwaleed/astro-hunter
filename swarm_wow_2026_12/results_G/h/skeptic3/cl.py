import sys;sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
import json
for n,a in {'A':(163.66883,-41.74887,5390050335756327040,('TIC 158406087','TYC 7732-2225-1')),'B':(295.34676,38.45795,2049132405932583680,('TIC 139103312','HIP 96866','HD 186120')),'C':(190.24826,-31.73811,6160666115465003904,('TIC 131133986','HIP 61893')),'D':(80.04421,-50.61488,4772544432132063616,('TIC 219422823','TIC219422823','4772544432132063616'))}.items():
    r=claims(*a);json.dump(r,open(f'cl_{n}.json','w'),indent=0,default=str);print(n,'done',r.get('gaia_dr4_lists'),r['failed'],{k:v for k,v in r.items() if 'zenodo' in k},len(r.get('vizier',{})),flush=True)
