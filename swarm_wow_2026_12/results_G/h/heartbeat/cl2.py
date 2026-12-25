import sys,json
sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
from concurrent.futures import ThreadPoolExecutor
T=[158406087,139103312,131133986,27529113,66521826,175146262,405590521]
tc=pd.concat([pd.read_csv(f) for f in ('targ.csv','targ2.csv','targ3.csv')]).drop_duplicates('tic').set_index('tic')
ids=','.join(str(tc.loc[t].source_id) for t in T)
def g(): 
    a=gaia(f"select source_id,ra,dec,parallax,phot_g_mean_mag,bp_rp,ruwe,radial_velocity from gaiadr4.gaia_source where source_id in ({ids})");a.to_csv('lead_pos.csv',index=False);return a.to_string()
def m():
    a=gaia(f"select * from gaiadr4.nss_masses where source_id in ({ids})");a.to_csv('lead_mass.csv',index=False);return a.T.to_string()
def o():
    a=gaia(f"select * from gaiadr4.nss_two_body_orbit where source_id in ({ids})");a.to_csv('lead_orb.csv',index=False);return a[['source_id','solution_type','period','period_error','t_periastron','t_periastron_error','eccentricity','eccentricity_error','arg_periastron','semi_amplitude_primary','semi_amplitude_secondary','inclination','rv_n_good_obs_primary']].T.to_string()
def v(t):
    r=tc.loc[t];q=requests.post('https://mast.stsci.edu/api/v0/invoke',data={'request':json.dumps({"service":"Mast.Catalogs.Filtered.Tic","format":"json","params":{"columns":"*","filters":[{"paramName":"ID","values":[str(t)]}]}})},timeout=40).json()['data'][0]
    out=f"{t} HIP {q['HIP']} TYC {q['TYC']} Teff {q['Teff']} R {q['rad']} M {q['mass']} lum {q['lumclass']} ebv {q['ebv']} ra {q['ra']} {q['dec']}\n"
    try: out+=str(vizier_cone(q['ra'],q['dec'],5))
    except Exception as e: out+='VIZIER FAIL '+repr(e)[:200]
    return out
def safe(f,*a):
    try: return f(*a)
    except Exception as e: return f'FAIL {f.__name__} {e!r}'[:300]
with ThreadPoolExecutor(6) as ex:
    fs=[ex.submit(safe,g),ex.submit(safe,m),ex.submit(safe,o)]+[ex.submit(safe,v,t) for t in T]
    for f in fs: print(f.result(),flush=True);print('---')
