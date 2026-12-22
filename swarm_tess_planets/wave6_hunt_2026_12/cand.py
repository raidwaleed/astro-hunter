"""One line of facts per signal: Gaia neighbours within 21", DR4 single-star checks, ExoFOP entry, TCE entry."""
import sys,json,requests,pandas as pd,numpy as np,pixels
from dr4q import q
from concurrent.futures import ThreadPoolExecutor as T
tce=json.load(open('tce.json'));V=pd.read_pickle('vet.jsonl.pkl').set_index('tic')
def one(t):
    d=V.loc[t];L=[f'== {t} P={d.p:.6f} t0={d.t0:.4f} T={d.tmag:.2f} R={d.rad:.2f} {1000/d.parallax:.0f}pc dur/central={d.dur/(0.0757*d.rad*(d.p/d.mass)**(1/3)):.2f} TCE={tce.get(str(t))}']
    try:
        g=pixels.gaia_cone(d.ra,d.dec,25);g['sep']=3600*np.hypot((g.ra-d.ra)*np.cos(np.radians(d.dec)),g.dec-d.dec);g=g.sort_values('sep')
        gm=d.phot_g_mean_mag;L.append(' nb '+'; '.join(f"{r.sep:.1f}\" G{r.phot_g_mean_mag:.1f}(needs {100*d.depth_ppm/1e6*10**(.4*(r.phot_g_mean_mag-gm)):.0f}%)" for r in g.itertuples() if 0.05<r.sep<21 and d.depth_ppm/1e6*10**(.4*(r.phot_g_mean_mag-gm))<1.2))
    except Exception as e:L.append(' gaia '+repr(e)[:80])
    s=str(d.source_id)
    a=q(f"select ruwe,radial_velocity,radial_velocity_error,rv_nb_transits,rv_renormalised_gof,ipd_frac_multi_peak from gaiadr4.gaia_source where source_id={s}");L.append(' dr4 '+str(a).strip().replace('\n',' => '))
    b=[t for t in ('nss_two_body_orbit','nss_acceleration_astro','nss_multiplicity','nss_non_linear_spectro','vari_eclipsing_binary','vari_planetary_transit','gaia_exoplanet_candidates') if '\n1' in str(q(f"select count(*) as n from gaiadr4.{t} where source_id={s}"))];L.append(' dr4 tables '+str(b))
    try:
        j=requests.get(f'https://exofop.ipac.caltech.edu/tess/target.php?id={t}&json',timeout=40).json();L.append(f" exofop tois={j.get('tois')} ctois={j.get('ctois')} names={j['basic_info']['star_names']}")
    except Exception as e:L.append(' exofop '+repr(e)[:80])
    return '\n'.join(L)
with T(4) as ex:
    for x in ex.map(one,map(int,sys.argv[1:])):print(x,flush=True)
