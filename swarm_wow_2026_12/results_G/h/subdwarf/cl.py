import sys;sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import vizier_cone
for a in sys.argv[1:]:
    r,d=map(float,a.split(','))
    try:
        o=vizier_cone(r,d,4);print(a,len(o));print('  '+' | '.join(f'{k}: {v[:60]}' for k,v in o.items()))
    except Exception as e:print(a,'FAIL',e)
