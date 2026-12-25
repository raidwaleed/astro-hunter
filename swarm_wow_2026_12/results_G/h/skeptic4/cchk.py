import sys;sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
import requests
from astroquery.mast import Catalogs
r=Catalogs.query_criteria(catalog='Tic',ID=38125059)[0];print({k:r[k] for k in('ID','HIP','ra','dec','Tmag','Teff','rad','mass')})
L=[l for l in vizier_rows('B/vsx/vsx',float(r['ra']),float(r['dec']),20).splitlines() if l and l[0]!='#'];print('VSX',L[3:])
Z=lambda q:[(h['id'],h['created'][:10],h['metadata']['title'][:110]) for h in requests.get('https://zenodo.org/api/records',params={'q':q,'size':10},timeout=40).json()['hits']['hits']]
for q in ['"HD 23484"','"4835899632154347520"','"WDJ034434.04-453001.55"','"WD J034434.04"','"2121629147470776704"','"303768056000635776"','"BMAM-V446"','"93024263"','SDSS-V DR20 double white dwarf','"double white dwarf" SDSS DR20 radial velocity variable']:
    try: print(q,Z(q))
    except Exception as e: print(q,'FAIL',repr(e)[:100])
