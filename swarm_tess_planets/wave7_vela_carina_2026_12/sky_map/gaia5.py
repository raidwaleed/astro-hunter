# red and orange dwarfs per sky cell: aggregated on the Gaia server, split by healpix ranges
import requests,time,io,sys,pandas as pd
from concurrent.futures import ThreadPoolExecutor as T
U='https://gea.esac.esa.int/tap-server/tap/async'
def q(k):
    lo,hi=k*2**59//16*0+k*(12*2**59//24),(k+1)*(12*2**59//24)   # 24 equal parts of the sky
    Q=f"SELECT source_id/562949953421312 AS h5, COUNT(*) AS n FROM gaiadr3.gaia_source WHERE source_id>={lo} AND source_id<{hi} AND parallax>2.5 AND parallax_over_error>15 AND phot_g_mean_mag<15.4 AND bp_rp BETWEEN 1.25 AND 4.2 AND phot_g_mean_mag+5*log10(parallax)-10>6.5 GROUP BY h5"
    r=requests.post(U,data=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',PHASE='RUN',QUERY=Q),timeout=60); j=r.url; t=time.time()
    while time.time()-t<50:
        p=requests.get(j+'/phase',timeout=30).text.strip()
        if p not in('EXECUTING','QUEUED','PENDING'): break
        time.sleep(3)
    if p!='COMPLETED': return k,p,None
    return k,p,pd.read_csv(io.StringIO(requests.get(j+'/results/result',timeout=60).text))
with T(4) as p: R=list(p.map(q,(6,7,14,20)))
for k,s,d in R: print(k,s,None if d is None else (len(d),int(d.n.sum())))
g=[d for _,_,d in R if d is not None]
if g: pd.concat(g).to_csv('sky/gaia_h5fix.csv',index=False)
