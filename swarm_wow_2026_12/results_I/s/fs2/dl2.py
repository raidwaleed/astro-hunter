# polite downloader: 3 connections, keeps only the needed columns
import sys,os,json,time,requests,pandas as pd
from concurrent.futures import ThreadPoolExecutor
K=['mag','band','obstime','stn','rmsmag']; S=requests.Session(); S.headers['User-Agent']='python-research-client'
def one(n):
    fn=f'obs/{n}.parquet'
    if os.path.exists(fn): return 0
    for k in range(4):
        try:
            r=S.get("https://data.minorplanetcenter.net/api/get-obs",json={"desigs":[str(n)],"output_format":["ADES_DF"]},timeout=60)
            if r.ok:
                d=pd.DataFrame(r.json()[0]['ADES_DF']); d=d[[c for c in K if c in d]].astype('string'); d=d[d.mag.notna()]; d.to_parquet(fn+'.tmp'); os.replace(fn+'.tmp',fn); return 1
            if r.status_code in(429,503): time.sleep(20*(k+1))
        except Exception as e: err=e
        time.sleep(3*(k+1))
    open('dlfail.txt','a').write(f'{n}\n'); return -1
if __name__=='__main__':
    L=[int(x) for x in open(sys.argv[1])]; t=time.time()
    with ThreadPoolExecutor(3) as ex:
        for i,x in enumerate(ex.map(one,L)):
            if i%50==0: print(i,len(L),round(time.time()-t),flush=True)
    open('dl.done','a').write(sys.argv[1]+'\n')
