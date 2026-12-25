import sys,time,json; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12'); from tools import *
import os
from concurrent.futures import ThreadPoolExecutor
def fetch(ra,dec,sid,r=1.5):
    f=f'ztf/{sid}.csv'
    if os.path.exists(f): return pd.read_csv(f)
    b=get('https://db.ztf.snad.space/api/v3/data/latest/circle/full/json',{'ra':ra,'dec':dec,'radius_arcsec':r},host='snad',tries=3,timeout=60,cache=False,ok404=True)
    j=json.loads(b) if b else {}
    rows=[(p['mjd'],p['mag'],p['magerr'],v['meta']['filter'],v['meta']['fieldid'],oid) for oid,v in j.items() for p in v['lc']]
    x=pd.DataFrame(rows,columns='mjd mag err filt field oid'.split()); x.to_csv(f,index=False); return x
if __name__=='__main__':
    d=pd.read_csv(sys.argv[1]); d=d[d.dec>-29]
    print(len(d),flush=True); t=time.time(); fails=0
    def go(r):
        try: return len(fetch(r.ra,r.dec,int(r.source_id)))
        except Exception as e: return repr(e)[:150]
    with ThreadPoolExecutor(3) as ex: o=list(ex.map(go,d.itertuples()))
    print('done',time.time()-t,'empty',sum(x==0 for x in o),'failed',[x for x in o if isinstance(x,str)][:3],sum(isinstance(x,str) for x in o))
