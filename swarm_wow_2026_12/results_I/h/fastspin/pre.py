import pandas as pd,requests,os,sys
from concurrent.futures import ThreadPoolExecutor
L=pd.read_csv('listb.csv').iloc[:,0].tolist()[25:]
def g(n):
    fn=f'dl/mpc_{n}.json'
    if os.path.exists(fn): return
    try:
        r=requests.get("https://data.minorplanetcenter.net/api/get-obs",json={"desigs":[str(n)],"output_format":["ADES_DF"]},timeout=40,headers={"User-Agent":"python-research-client"})
        if r.ok: open(fn+'.p','w').write(r.text); os.replace(fn+'.p',fn)
    except Exception as e: print(n,repr(e)[:80],flush=True)
with ThreadPoolExecutor(3) as ex: list(ex.map(g,L[:400]))
