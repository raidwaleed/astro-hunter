import sys;sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
import requests
for tic,ra,de,i in ((219422823,80.044208,-50.614882,4772544432132063616),(233190203,225.86751,68.55147,1693818007850161024)):
    try: print(tic,{k:v for k,v in claims(ra,de,i,[f'TIC {tic}',str(tic)]).items()})
    except Exception as e: print('FAILED',repr(e)[:200])
