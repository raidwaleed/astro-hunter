import sys;sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
from concurrent.futures import ThreadPoolExecutor
pd.set_option('display.width',250,'display.max_columns',80)
def a():
    return gaia("select * from gaiadr4.gaia_source where source_id in (4772544436427055616,4772544432132063616)",budget_s=80).T.to_string()
def b():
    ra,de=80.04417,-50.61483
    return gaia(f"select source_id,ra,dec,phot_g_mean_mag as g,bp_rp,parallax,pmra,pmdec,ruwe,distance(point(ra,dec),point({ra},{de}))*3600 as sep from gaiadr4.gaia_source where 1=contains(point(ra,dec),circle({ra},{de},0.0167)) order by sep",budget_s=80).to_string()
def c():
    o=''
    for q in ('all:"TIC 219422823"','all:"halo star" AND all:transiting AND all:TESS','abs:"halo" AND abs:"metal-poor" AND abs:"transiting" AND abs:planet','all:RAVEN AND all:TESS AND all:Lafarga'):
        try:
            t=get('https://export.arxiv.org/api/query',dict(search_query=q,max_results=12,sortBy='submittedDate')).decode()
            o+='\n## '+q+'\n'+'\n'.join(' '.join(x.split())[:130] for x in re.findall(r'<id>(.*?)</title>',t,re.S))
        except Exception as e:o+=f'\n{q} FAILED {e!r}'[:200]
    return o
def d():
    try:
        r=claims(80.044175,-50.614834,4772544432132063616,['TIC 219422823','219422823']);return str(r)[:5000]
    except Exception as e: return 'claims FAILED '+repr(e)[:300]
with ThreadPoolExecutor(4) as e:
    F=[e.submit(x) for x in (a,b,c,d)]
    for f in F:
        try: print(f.result(),flush=True)
        except Exception as x: print('FAILED',repr(x)[-300:],flush=True)
