import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12'); from tools import *
S=506347305284704896
def t(n,f):
    try: r=f(); print('##',n); print(r.to_string() if hasattr(r,'to_string') else r,flush=True); return r
    except Exception as e: print('##',n,'FAIL',str(e)[:200],flush=True)
x=pd.read_csv('pre.csv').set_index('source_id').loc[S]; print(x.to_string())
t('gs',lambda: gaia(f"select * from gaiadr4.gaia_source where source_id={S}",budget_s=100).T.dropna())
t('cls',lambda: gaia(f"select * from gaiadr4.vari_classifier_result where source_id={S}",budget_s=60).T.dropna())
t('nb',lambda: gaia(f"select source_id,phot_g_mean_mag,bp_rp,parallax,parallax_error,pmra,pmdec,distance(point({x.ra},{x.dec}),point(ra,dec))*3600 as sep from gaiadr4.gaia_source where 1=contains(point(ra,dec),circle({x.ra},{x.dec},0.0166)) order by sep",budget_s=60))
def e():
    b=epoch([S]); open('ep_lead.bin','wb').write(b); return (len(b),b[:60])
t('epoch',e)
