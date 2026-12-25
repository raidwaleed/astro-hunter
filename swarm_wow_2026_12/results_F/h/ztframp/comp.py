import json,requests,sys
import numpy as np,pandas as pd
from ana import one,cut,stats
r=pd.read_csv('ztfstat.csv').set_index('source_id'); R=[]
leads=[506347305284704896,430940392672798976,465584286070056192]
ids=leads+[i for i in r[cut(r)].index if i not in leads]
for s in ids:
    x=r.loc[s]
    try: j=requests.get('https://db.ztf.snad.space/api/v3/data/latest/circle/full/json',params=dict(ra=x.ra,dec=x.dec,radius_arcsec=60),timeout=25).json()
    except Exception as e: print(s,'FAIL',repr(e)[:80],flush=True); continue
    P=[(p['mjd'],p['mag'],p['magerr'],v['meta']['filter'],v['meta']['coord']['ra'],v['meta']['coord']['dec']) for v in j.values() for p in v['lc']]
    d=pd.DataFrame(P,columns='mjd mag err filt ra dec'.split())
    dx=(d.ra-x.ra)*np.cos(np.radians(x.dec))*3600; dy=(d.dec-x.dec)*3600
    d=d[np.hypot(dx,dy)>4]; dx,dy=dx[d.index],dy[d.index]
    d['k']=(dx/2.5).round().astype(int).astype(str)+'_'+(dy/2.5).round().astype(int).astype(str)
    n=0
    for k,y in d.groupby('k'):
        o=one(y)
        if 'zr_ch' in o: o.update(source_id=s,k=k); R.append(o); n+=1
    print(s,'comparison stars',n,flush=True)
c=pd.DataFrame(R); c.to_csv('comp.csv',index=False)
two=c.zg_ch.notna(); print('comp r',len(c),'two-band',two.sum(),'pass',cut(c).sum(),'shuffled',cut(c,'nch','nrho').sum(),'max |ch_r|',c.zr_ch.abs().nlargest(5).round(2).tolist()); print(c.groupby('source_id').zr_ch.agg(['median','std','count']).round(3))
