import requests,pandas as pd
from concurrent.futures import ThreadPoolExecutor
t=pd.read_csv('targets.csv').set_index('source_id');f=pd.concat([pd.read_csv('old_T_fl.csv'),pd.read_csv('old_A_fl.csv')])
c=f.groupby('sid').size();s=f[f.sid.isin(c[c==1].index)&(f.nnear>0)].sort_values('sig',ascending=False).head(12)
def q(r):
    try:
        x=requests.get('https://ssp.imcce.fr/webservices/skybot/api/conesearch.php',params={'-ep':r.mjd+2400000.5+15/86400,'-ra':t.ra[r.sid],'-dec':t.dec[r.sid],'-rd':60/3600.,'-mime':'text','-output':'basic','-loc':'I41','-filter':0,'-objFilter':111,'-from':'client'},timeout=40)
        return r.sid,r.mjd,round(r.med-r.dm,2),x.status_code,[l[:110] for l in x.text.splitlines() if l and l[0]!='#'][:4]
    except Exception as e: return r.sid,r.mjd,'FAIL',str(e)[:60]
with ThreadPoolExecutor(2) as p:
    for r in p.map(q,s.itertuples()): print(r,flush=True)
