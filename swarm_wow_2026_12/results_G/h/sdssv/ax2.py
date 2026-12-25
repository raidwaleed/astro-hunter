import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
import re
for q in ['abs:"double white dwarf" AND all:"SDSS-V"','all:"SDSS-V" AND abs:"white dwarf" AND (abs:binaries OR abs:"radial velocity")','abs:"double white dwarf" AND abs:SDSS','abs:"white dwarf" AND abs:"DR19"']:
    try: x=get('https://export.arxiv.org/api/query',{'search_query':q,'sortBy':'submittedDate','sortOrder':'descending','max_results':20}).decode()
    except Exception as e: print(q,'FAIL',repr(e)[:100]); continue
    print('##',q)
    for e in x.split('<entry>')[1:]: print(re.search('<published>(.{10})',e)[1],re.search('<id>.*abs/(.*?)</id>',e)[1],re.sub(r'\s+',' ',re.search('<title>(.*?)</title>',e,re.S)[1])[:130])
