import sys;sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
import json
for n,(ra,de,i) in {'D':(80.04421,-50.61488,4772544432132063616),'C':(190.24826,-31.73811,6160666115465003904)}.items():
    try: print(n,'dr4',dr4_lists(i),flush=True)
    except Exception as e: print('dr4 FAIL',repr(e)[:100])
    try:
        v=vizier_cone(ra,de,5); json.dump(v,open(f'viz_{n}.json','w'),indent=0); import re
        print(n,len(v));[print('  ',k,t[:110]) for k,t in v.items() if re.search(r'binar|variab|eclips|orbit|companion|planet|halo|metal|speckle|multipl|double|wide|kinem|accel|transit|poor|heartb|WDS|VSX|proper motion anom',t,re.I)]
    except Exception as e: print('viz FAIL',repr(e)[:150])
