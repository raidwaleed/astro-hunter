from gx import *
g=pd.read_csv('good.csv');d=pd.read_csv('mrs_gaia.csv',dtype={'dr4_source_id':'Int64'});ids=[int(x) for x in d[d.uid.isin(g.uid.head(120))].dr4_source_id.dropna()]
I=','.join(map(str,ids))
def f(t):
    try:
        x=gaia(f"select * from gaiadr4.{t} where source_id in ({I})",big=True);x.to_csv(f'g5_{t}.csv',index=False);return t,len(x),x.source_id.tolist()[:40]
    except Exception as e:return t,'FAILED',str(e)[:200]
with ThreadPoolExecutor(3) as ex:
    for r in ex.map(f,['nss_two_body_orbit_supp','nss_non_linear_spectro','vari_compact_companion','bh_two_body_orbit','nss_acceleration_astro','nss_multiple_orbits','vari_eclipsing_binary','nss_masses']):print(r,flush=True)
