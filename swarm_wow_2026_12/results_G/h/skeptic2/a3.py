from t import *
import concurrent.futures as cf
Q=dict(
 nbA="select source_id,designation,phot_g_mean_mag,bp_rp,parallax,pmra,pmdec,ruwe,distance(point(52.015337,29.473814),point(ra,dec))*3600 as sep from gaiadr4.gaia_source where 1=contains(point(ra,dec),circle(52.015337,29.473814,0.017))",
 nbB="select source_id,phot_g_mean_mag,bp_rp,parallax,parallax_error,ruwe,teff,logg,phot_variable_flag,distance(point(323.96681,37.23934),point(ra,dec))*3600 as sep from gaiadr4.gaia_source where 1=contains(point(ra,dec),circle(323.96681,37.23934,0.014))",
 nbC="select source_id,phot_g_mean_mag,bp_rp,parallax,parallax_error,ruwe,teff,logg,phot_variable_flag,distance(point(93.88867,83.01952),point(ra,dec))*3600 as sep from gaiadr4.gaia_source where 1=contains(point(ra,dec),circle(93.88867,83.01952,0.014))",
 nbD="select source_id,phot_g_mean_mag,bp_rp,parallax,parallax_error,ruwe,teff,logg,phot_variable_flag,distance(point(170.13362,-46.97504),point(ra,dec))*3600 as sep from gaiadr4.gaia_source where 1=contains(point(ra,dec),circle(170.13362,-46.97504,0.014))",
 E="select * from gaiadr4.gaia_source where source_id=3379522027909476352",
 A3="select * from gaiadr3.astrophysical_parameters where source_id=120581932685904128",
)
def f(k):
    try: d=gaia(Q[k]); d.to_csv(f'g_{k}.csv'); return k,(d.T.dropna().to_string() if len(d)==1 else d.sort_values('sep').to_string())
    except Exception as e: return k,'FAIL '+repr(e)[:300]
with cf.ThreadPoolExecutor(3) as x:
    for k,v in x.map(f,Q): print('==',k);print(v,flush=True)
