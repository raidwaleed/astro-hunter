import requests,re,io,sys,pandas as pd
from lq import cone
from concurrent.futures import ThreadPoolExecutor
def f(a):
    n,ra,de=a;x,_=cone(ra,de,2,True)
    try:d=pd.read_csv(io.StringIO(x.lstrip('\ufeff')))
    except Exception as e: return n,x[:300]
    d.to_csv(f'lm_{n}.csv',index=False);return n,d
if __name__=='__main__':
    q=pd.read_csv('mrs_gaia.csv').drop_duplicates('uid').set_index('uid')
    with ThreadPoolExecutor(3) as ex:
        for n,d in ex.map(f,[(u,q.ra[u],q.dec[u]) for u in sys.argv[1:]]):
            print(n)
            if isinstance(d,str):print(d);continue
            if len(sys.argv)==2:print(list(d.columns)[:80])
            print(d.shape)
