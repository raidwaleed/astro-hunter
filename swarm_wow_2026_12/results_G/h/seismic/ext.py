import os,sys; os.environ['WOW_WORK']='/tmp/claude-0/s/552795760201/scratchpad/wow'; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
P={8845313:(300.23840,45.02451,'2082162108874588672'),11615984:(294.48145,49.67166,'2135043159268779648'),2442382:(291.22949,37.77549,None)}
ids='2082162108874588672,2135043159268779648'
def t(n,f):
    try: print('##',n); x=f(); print(x.to_string() if hasattr(x,'to_string') else str(x)[:3500],flush=True)
    except Exception as e: print('FAILED',str(e)[:200],flush=True)
t('dr3 nss',lambda:gaia(f"select source_id,nss_solution_type,period,eccentricity,semi_amplitude_primary from gaiadr3.nss_two_body_orbit where source_id in ({ids})"))
t('dr3 src',lambda:gaia(f"select source_id,non_single_star,ruwe,radial_velocity,radial_velocity_error,vbroad from gaiadr3.gaia_source where source_id in ({ids})"))
t('orb full',lambda:gaia(f"select * from gaiadr4.nss_two_body_orbit where source_id in ({ids})").dropna(axis=1,how='all').drop(columns=['correlations'],errors='ignore').T)
for k,(r,d,i) in P.items():
    t(f'{k} galex',lambda:vizier_rows('II/335/galex_ais',r,d,5))
    t(f'{k} neigh',lambda:gaia(f"select source_id,phot_g_mean_mag,distance(point({r},{d}),point(ra,dec))*3600 as sep from gaiadr4.gaia_source where 1=contains(point(ra,dec),circle({r},{d},0.006))"))
    if i: t(f'{k} claims',lambda:claims(r,d,i,(f'KIC {k}',)))
