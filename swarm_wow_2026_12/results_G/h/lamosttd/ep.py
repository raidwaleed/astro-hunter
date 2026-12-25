from gx import *;import zipfile
d=pd.read_csv('mrs_gaia.csv',dtype={'dr4_source_id':'Int64'}).set_index('uid')
ids={u:int(d.dr4_source_id[u]) for u in('G17536660598405','G16175333281616')};print(ids)
def a(_):
    b=epoch(list(ids.values()),'EPOCH_ASTROMETRY');open('ep.bin','wb').write(b);print('epoch',len(b),b[:4],flush=True)
    if b[:2]==b'PK':
        z=zipfile.ZipFile(io.BytesIO(b));print(z.namelist());z.extractall('s/ep')
def b(_):
    for s in ids.values(): print(s,dr4_lists(s),flush=True)
def c(_):
    I=','.join(map(str,ids.values()))
    for t in('nss_two_body_orbit','rvs_two_body_orbit','nss_acceleration_astro','nss_non_linear_spectro'):print(t,gaia(f'select * from gaiadr4.{t} where source_id in ({I})').shape,flush=True)
def e(_):
    for u in ids:
        r=d.loc[u]
        for s in('II/335','II/246','II/328','I/355/paramp','V/164','IX/68'):
            try:
                t=vizier_rows(s,r.ra,r.dec,4,3);x=[l for l in t.splitlines() if l and l[0]!='#'];print(u,s,'\n    '.join(y[:700] for y in x[:5]),flush=True)
            except Exception as q:print(u,s,'FAIL',str(q)[:80],flush=True)
with ThreadPoolExecutor(4) as ex:
    for f in[ex.submit(q,0) for q in(a,b,c,e)]:
        try:f.result()
        except Exception as q:print('ERR',str(q)[:300],flush=True)
