import requests,io,re,pandas as pd,warnings;warnings.filterwarnings('ignore')
from astropy.io.votable import parse_single_table
from concurrent.futures import ThreadPoolExecutor
def q(p):
    for k in range(4):
        try:
            r=requests.get('https://datalab.noirlab.edu/sia/calibrated_all',params={'POS':f'{p[0]:.4f},{p[1]:.4f}','SIZE':'0.3,0.2','VERB':'2','FORMAT':'ALL'},timeout=40)
            if r.status_code==200: return parse_single_table(io.BytesIO(r.content)).to_table(use_names_over_ids=True).to_pandas()
        except Exception as e: pass
    print('fail',p)
pts=[(ra,1.72) for ra in (161.1,161.33,161.56)]
with ThreadPoolExecutor(4) as ex: T=pd.concat([t for t in ex.map(q,pts) if t is not None])
T=T.drop_duplicates('access_url');T=T[T.date_obs.str.startswith('2014-0')&(T.proctype=='InstCal')&(T.prodtype=='image')]
T['ref']=T.access_url.str.extract(r'siaRef=([^&]*)')[0];T['extn']=T.access_url.str.extract(r'extn=(\d+)')[0].astype(int);T['pos']=T.access_url.str.extract(r'POS=([^&]*)')[0]
T.to_pickle('hits_plan.pkl')
g=T.groupby(['date_obs','obs_bandpass','ref']).agg(ex=('extn',lambda x:sorted(set(x))),pos=('pos',lambda x:sorted(set(x))),e=('exptime','first'));pd.set_option('display.width',250,'display.max_colwidth',110);print(g.to_string())
