import requests,io,pandas as pd,numpy as np,time,os
from concurrent.futures import ThreadPoolExecutor
U='https://api.starglass.cfa.harvard.edu/public/dasch/dr7/'
def call(ep,**pl):
    for k in range(3):
        try:
            r=requests.post(U+ep,json=pl,timeout=25,headers={'Accept':'application/json'})
            if r.status_code==200: return r.json()
        except Exception as x: pass
        time.sleep(1+k)
    return None
def fr(x): return pd.read_csv(io.StringIO('\n'.join(x)),low_memory=False) if x else pd.DataFrame()
def one(a):
    n,ra,dec=a; p=f'raw/dasch_{n}.csv'
    if os.path.exists(p): return n,'cached'
    c=fr(call('querycat',refcat='apass',ra_deg=float(ra),dec_deg=float(dec),radius_arcsec=8.))
    if not len(c): return n,'no cat'
    c=c.sort_values('stdmag') if 'stdmag' in c else c; r=c.iloc[0]
    d=fr(call('lightcurve',refcat='apass',gsc_bin_index=int(r.gsc_bin_index),ref_number=int(r.ref_number)))
    if not len(d): return n,'no lc'
    d['cat_mag']=r.get('stdmag',np.nan); d.to_csv(p,index=False); return n,len(d),r.get('stdmag')
s=[('target',313.254334,4.176389)]
c=pd.read_csv('/home/user/astro-hunter/swarm_wow_2026_12/results_F/s/s2/comp.csv').drop_duplicates('id'); c=c[c.G.between(13.8,14.6)&(c.id!=1734533812483812736)].sample(28,random_state=3)
import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12'); import tools
if not os.path.exists('raw/comp_pos.csv'):
    q=tools.gaia('select source_id,ra,dec,phot_g_mean_mag,bp_rp from gaiadr4.gaia_source where source_id in (%s)'%','.join(map(str,c.id.astype('int64'))),budget_s=25); q.to_csv('raw/comp_pos.csv',index=False)
q=pd.read_csv('raw/comp_pos.csv'); s+=[(str(r.source_id),r.ra,r.dec) for r in q.itertuples()]
with ThreadPoolExecutor(6) as p:
    for x in p.map(one,s): print(*x,flush=True)
