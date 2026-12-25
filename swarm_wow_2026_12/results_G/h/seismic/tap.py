import requests,io,sys
from astropy.table import Table
U='https://vizier.cfa.harvard.edu/viz-bin/votable'
TAPS=['https://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync','http://tapvizier.u-strasbg.fr/TAPVizieR/tap/sync']
def tap(q,t=100):
    for u in TAPS:
        try:
            r=requests.post(u,data=dict(request='doQuery',lang='ADQL',format='csv',query=q,maxrec=2000000),timeout=t)
            if r.ok and '<VOTABLE' not in r.text[:300]: 
                import pandas as pd; return pd.read_csv(io.StringIO(r.text),low_memory=False)
            print(u,r.status_code,r.text[-300:])
        except Exception as e: print(u,repr(e)[:200])
