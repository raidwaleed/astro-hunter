import sys,os; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
os.environ['WOW_WORK']='/tmp/claude-0/s/352139736093/scratchpad/wow/s/s4'
from tools import *
for n,r,d,i,nm in [('J2022',305.71703,37.73899,2058001302926573568,['WDJ202252.04+374419.77']),('J0353',58.31558,9.94261,3302538209462061696,['WDJ035315.71+095633.81']),('J1620',245.03924,12.94648,4463278341254993920,['WDJ162009.53+125646.75'])]:
    print('#####',n,flush=True)
    try: claims(r,d,i,nm)
    except Exception as e: print('claims failed',repr(e)[:300])
