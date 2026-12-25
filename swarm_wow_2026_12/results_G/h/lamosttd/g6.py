from gx import *
from g3 import near
S='120581932685904128'
def f(q):
    try:return gaia(q)
    except Exception as e:return 'FAIL '+str(e)[:150]
Q=[f"select source_id,nss_solution_type,period,semi_amplitude_primary from gaiadr3.nss_two_body_orbit where source_id={S}",f"select source_id,nss_solution_type from gaiadr3.nss_acceleration_astro where source_id={S}",f"select source_id,nss_solution_type from gaiadr3.nss_non_linear_spectro where source_id={S}",f"select * from gaiadr4.gaia_source where source_id={S}"]
def v(s):
    try:return s,[l[:400] for l in vizier_rows(s,52.01533,29.47381,4,3).splitlines() if l and l[0]!='#'][:5]
    except Exception as e:return s,'FAIL '+str(e)[:80]
with ThreadPoolExecutor(4) as ex:
    a=[ex.submit(f,q) for q in Q]+[ex.submit(near,52.01533,29.47381,20)];b=[ex.submit(v,s) for s in('II/335','II/246','II/328','B/vsx','IX/68','V/164')]
    for i,x in enumerate(a):
        r=x.result()
        if i==3 and not isinstance(r,str):r=r.T.dropna().loc[lambda z:z.index.str.contains('ruwe|excess|parallax|teff|logg|mh|azero|radius|mass|non_single|has_|rv_|phot_g_mean|ipd|variab|bin')]
        print(getattr(r,'to_string',lambda:r)(),flush=True)
    for x in b:print(*x.result(),flush=True)
