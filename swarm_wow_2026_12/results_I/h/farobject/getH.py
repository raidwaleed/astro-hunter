import pandas as pd,requests,os,numpy as np
from concurrent.futures import ThreadPoolExecutor
T=pd.read_pickle('hits_plan.pkl')
T=T[T.date_obs.str[:10].between('2014-03-01','2014-03-05')&T.extn.isin([45,46])].drop_duplicates(['date_obs','extn'])
print(len(T))
def g(r):
    fn=f"dl/hits/{r.date_obs[:16].replace(':','')}_{r.extn}.fits"
    if os.path.exists(fn): return
    ra=161.43 if r.extn==46 else 161.12
    for k in range(4):
        try:
            u=requests.get('https://datalab.noirlab.edu/svc/cutout',params={'col':'','siaRef':r.ref,'extn':r.extn,'POS':f'{ra},1.727','SIZE':'0.35,0.07'},timeout=60)
            if u.ok and len(u.content)>1e6: open(fn,'wb').write(u.content);return
        except Exception: pass
    print('fail',fn,flush=True)
with ThreadPoolExecutor(4) as ex: list(ex.map(g,T.itertuples()))
print('done')
