import requests,zipfile,io,os,time
import pandas as pd
from concurrent.futures import ThreadPoolExecutor
d=pd.read_csv('c_cmp.csv');d=d[d.sep>.05].sort_values('sep').head(45);os.makedirs('ccmp',exist_ok=True)
def one(r):
    for k in range(3):
        try:
            q=requests.get('https://mast.stsci.edu/tesscut/api/v0.1/astrocut',params=dict(ra=r.ra,dec=r.dec,x=13,y=13,units='px',sector=37),timeout=100)
            if q.status_code!=200: return (r.source_id,q.status_code)
            z=zipfile.ZipFile(io.BytesIO(q.content));open(f'ccmp/{r.source_id}.fits','wb').write(z.read(z.namelist()[0]));return 'ok'
        except Exception as e: time.sleep(3)
    return 'fail'
with ThreadPoolExecutor(6) as ex: print(list(ex.map(one,d.itertuples())))
