import sys;sys.argv=['x'];from g3 import near;import pandas as pd
from concurrent.futures import ThreadPoolExecutor
q=pd.read_csv('slow_unlisted.csv',dtype={'dr4_source_id':str}).set_index('uid')
def f(u):
    r=q.loc[u];return u,near(r.ra,r.dec,12)
with ThreadPoolExecutor(3) as ex:
    for u,d in ex.map(f,['G15165441725877','G16581467027861','G16582696916566','G15162829803415','G14700334234114']): print(u);print(d.to_string(),flush=True)
