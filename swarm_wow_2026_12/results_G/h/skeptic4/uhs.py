import sys;sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
try: print(tap('noirlab',"select schema_name from tap_schema.schemas where schema_name like '%uhs%' or schema_name like '%ukidss%' or schema_name like '%catwise%'",budget_s=60))
except Exception as e: print('noirlab',repr(e)[:200])
