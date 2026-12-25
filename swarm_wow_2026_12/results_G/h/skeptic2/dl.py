import requests,sys,os,re
from concurrent.futures import ThreadPoolExecutor
from astroquery.mast import Observations as O
def one(tic):
    o=O.query_criteria(target_name=str(tic),obs_collection=['TESS','HLSP'],dataproduct_type='timeseries')
    print(tic,[(r['provenance_name'],r['sequence_number'],r['t_exptime']) for r in o],flush=True)
    o=o[[r['provenance_name'] in('SPOC','TESS-SPOC') for r in o]]
    if not len(o): return
    p=O.get_product_list(o); u=[]
    for r in p:
        f=r['productFilename']
        if f.endswith('_lc.fits') and 'fast' not in f or f.endswith('_tp.fits') and 'fast' not in f and tic in (275414495,): u.append((r['dataURI'],f))
    def g(x):
        d='lc/'+x[1]
        if not os.path.exists(d):
            q=requests.get('https://mast.stsci.edu/api/v0.1/Download/file',params={'uri':x[0]},timeout=170)
            if q.ok: open(d,'wb').write(q.content)
            else: print('fail',x[1],q.status_code)
    with ThreadPoolExecutor(4) as ex: list(ex.map(g,sorted(set(u))))
    print(tic,'files',len(set(u)),flush=True)
for t in map(int,sys.argv[1:]):
    try: one(t)
    except Exception as e: print(t,'ERR',repr(e)[:300],flush=True)
