import requests,json,gzip,os,sys,time
from concurrent.futures import ThreadPoolExecutor
S=requests.Session()
def fetch(sid,ra,dec,r=1.8):
    p=f'lc/{sid}.json.gz'
    if os.path.exists(p): return 1
    for k in range(3):
        try:
            q=S.get('https://db.ztf.snad.space/api/v3/data/latest/circle/full/json',params=dict(ra=ra,dec=dec,radius_arcsec=r),timeout=30)
            if q.status_code==404: o={}
            elif q.status_code==200: o=q.json()
            else: time.sleep(1+k); continue
            with gzip.open(p+'.t','wt') as f: json.dump(o,f)
            os.rename(p+'.t',p); return 1
        except Exception as e: time.sleep(1+k)
    return 0
if __name__=='__main__':
    import pandas as pd
    os.makedirs('lc',exist_ok=True)
    d=pd.read_csv(sys.argv[1]); a=time.time()
    with ThreadPoolExecutor(int(sys.argv[2])) as p:
        n=0
        for i,x in enumerate(p.map(lambda r:fetch(*r),zip(d.source_id,d.ra,d.dec))):
            n+=x
            if i%200==0: print(i,n,time.time()-a,flush=True)
    print('DONE',n,len(d))
