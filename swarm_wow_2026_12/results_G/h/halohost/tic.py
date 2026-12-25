import sys,json,requests,numpy as np,pandas as pd,time
from concurrent.futures import ThreadPoolExecutor
def xm(rows):  # rows: list of (id,ra,dec) J2000
    out=[]
    req=dict(service='Mast.Tic.Crossmatch',data=dict(fields=[dict(name='ra',type='float'),dict(name='dec',type='float'),dict(name='source_id',type='string')],
      data=[dict(ra=float(a),dec=float(d),source_id=str(i)) for i,a,d in rows]),params=dict(raColumn='ra',decColumn='dec',radius=0.0011),format='json',pagesize=20000,page=1)
    for k in range(6):
        try:
            r=requests.post('https://mast.stsci.edu/api/v0/invoke',data={'request':json.dumps(req)},timeout=150)
            j=r.json()
            if 'data' in j: return pd.DataFrame(j['data'])
            print(str(j)[:200],flush=True)
        except Exception as e: print(repr(e)[:150],flush=True)
        time.sleep(3)
    raise RuntimeError('MAST TIC crossmatch failed')
def run(d):
    ra=d.ra-d.pmra*17.5/3.6e6/np.cos(np.radians(d.dec)); de=d.dec-d.pmdec*17.5/3.6e6
    R=list(zip(d.source_id,ra,de)); ch=[R[i:i+500] for i in range(0,len(R),500)]
    with ThreadPoolExecutor(4) as e: x=pd.concat(list(e.map(xm,ch)))
    return x
