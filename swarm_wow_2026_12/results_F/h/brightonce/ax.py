import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12'); from tools import *
import xml.etree.ElementTree as E
for q in ['abs:"F stars" AND abs:brightening AND abs:Gaia','abs:"slow brightening" AND abs:"main sequence"','abs:engulfment AND abs:Gaia AND abs:outburst','abs:"gamma Doradus" AND abs:outburst','abs:"F-type" AND abs:outbursts AND abs:"main-sequence"','abs:"Gaia DR4" AND abs:outburst','abs:"delta Scuti" AND abs:outburst','abs:"tidal" AND abs:"mode" AND abs:"outbursts" AND abs:"F-type"']:
    try:
        r=E.fromstring(get('https://export.arxiv.org/api/query',{'search_query':q,'max_results':7,'sortBy':'submittedDate'},host='arxiv',tries=2,timeout=25)); n='{http://www.w3.org/2005/Atom}'
        print('==',q); [print('  ',e.find(n+'id').text[-13:],' '.join(e.find(n+'title').text.split())[:120]) for e in r.iter(n+'entry')]
    except Exception as x: print('FAIL',q,str(x)[:80])
