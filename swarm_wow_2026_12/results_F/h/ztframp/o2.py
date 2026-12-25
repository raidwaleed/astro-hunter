import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12'); from tools import *
d=pd.read_csv('ztfstat.csv').set_index('source_id')
for s in (2030133463486427776,4251920797307724288,4309647223653662976):
    x=d.loc[s]; print('##',s,x[['ra','dec','gmed','tr','bp_rp','parallax','parallax_error','pmra','pmdec','ruwe','zg_first','zg_last','zr_first','zr_last']].round(4).to_dict())
    try:
        L=[l for l in vizier_rows('B/vsx/vsx',x.ra,x.dec,3).splitlines() if l and l[0]!='#']; print('vsx','none' if len(L)<4 else L[3])
    except ArchiveError as e: print('vsx FAIL')
    try:
        r=requests.get('https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/detection.csv',params=dict(ra=x.ra,dec=x.dec,radius=0.0004,pagesize=500),timeout=20); p=pd.read_csv(io.StringIO(r.text)); p=p[p.psfFlux>0]
        p['m']=-2.5*np.log10(p.psfFlux)+8.9; p['f']=p.filterID.map(dict(zip(range(1,6),'grizy'))); p['yr']=(2010+(p.obsTime-55197)/365.25).astype(int); print(p.pivot_table(index='f',columns='yr',values='m',aggfunc='median').round(2).to_string(),flush=True)
    except Exception as e: print('ps1 FAIL',repr(e)[:80])
