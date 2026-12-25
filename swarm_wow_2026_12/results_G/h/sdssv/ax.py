import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
import re
for q in ['all:"SDSS-V" AND abs:"radial velocity" AND abs:binar','abs:"SDSS-V" AND abs:"compact"','abs:"SDSS-V" AND abs:"white dwarf" AND abs:binar','abs:"SDSS" AND abs:"DR20"','abs:"BOSS" AND abs:"radial velocity variab"']:
    try:
        x=get('https://export.arxiv.org/api/query',{'search_query':q,'sortBy':'submittedDate','sortOrder':'descending','max_results':25}).decode()
    except Exception as e: print(q,'FAIL',e); continue
    print('##',q)
    for e in x.split('<entry>')[1:]:
        print(re.search('<published>(.{10})',e)[1],re.search('<id>.*abs/(.*?)</id>',e)[1],re.sub(r'\s+',' ',re.search('<title>(.*?)</title>',e,re.S)[1])[:130])
