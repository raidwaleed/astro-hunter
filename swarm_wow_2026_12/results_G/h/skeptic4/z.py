import sys;sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
for s,a,b in [('J/ApJS/249/18/table2',24.81384,31.40533),('J/ApJS/249/18/table2',274.6015,46.95593),('I/358/vclassre',24.81384,31.40533),('I/358/vst',24.81384,31.40533)]:
    try:print(s,a,[l[:200] for l in vizier_rows(s,a,b,4).splitlines() if l and l[0]!='#'][3:])
    except Exception as e:print(s,'FAIL',repr(e)[:120])
