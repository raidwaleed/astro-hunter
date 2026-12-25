import sys,os,warnings;warnings.filterwarnings('ignore')
from astroquery.mast import Observations as O
from concurrent.futures import ThreadPoolExecutor
import requests,numpy as np,pandas as pd
os.makedirs('spoc',exist_ok=True)
def go(tic):
    o=O.query_criteria(target_name=str(tic),obs_collection=['TESS','HLSP'],dataproduct_type='timeseries')
    o=o[[p in('SPOC','TESS-SPOC') for p in o['provenance_name']]]
    if len(o)==0: print(tic,'no SPOC');return
    p=O.get_product_list(o);u=sorted({x for x in p['dataURI'] if str(x).endswith('lc.fits') and 'fast' not in str(x)})
    print(tic,len(u),flush=True)
    def f(x):
        n='spoc/'+x.split('/')[-1]
        if not os.path.exists(n):
            r=requests.get('https://mast.stsci.edu/api/v0.1/Download/file',params={'uri':x},timeout=90);r.raise_for_status();open(n,'wb').write(r.content)
        return n
    with ThreadPoolExecutor(5) as e: print(tic,[n[-60:] for n in e.map(f,u)][:3])
for t in sys.argv[1:]: go(int(t))
