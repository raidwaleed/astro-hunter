import sys;sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
from concurrent.futures import ThreadPoolExecutor
S=1693818007850160896;ra,de=225.87251,68.54825
def pos(): return gaia(f"select g.source_id,g.ra,g.dec,g.phot_g_mean_mag,g.bp_rp,g.parallax,g.parallax_error,g.ruwe,g.phot_variable_flag,g.teff,g.logg,g.mh,g.radial_velocity,g.radial_velocity_error,g.ipd_frac_multi_peak,g.ag from gaiadr4.gaia_source as g where g.source_id={S}",budget_s=55).T.to_string()
def li(): return dr4_lists(S)
def ztf():
    p=gaia(f"select ra,dec from gaiadr3.gaia_source where source_id={S}",budget_s=40).iloc[0]
    t=get('https://irsa.ipac.caltech.edu/cgi-bin/ZTF/nph_light_curves',dict(POS=f'CIRCLE {p.ra:.6f} {p.dec:.6f} 0.0006',BAD_CATFLAGS_MASK=32768,FORMAT='csv'),timeout=70);open('ztf.csv','wb').write(t)
    d=pd.read_csv(io.BytesIO(t));o=[]
    for f,g in d.groupby('filtercode'):
        m=g.mag.median();s=1.4826*(g.mag-m).abs().median();b=g[(g.mag>m+max(4*s,.05))].sort_values('mjd');o.append((f,len(g),round(m,3),round(s,3),[(round(x-56999.5,2),round(y-m,3)) for x,y in zip(b.mjd,b.mag)][:25]))
    return o
def tx(): return vizier_rows('B/vsx/vsx',ra,de,10)[-500:]
def zen(): return [(q,[(h['id'],h['metadata']['title'][:80]) for h in requests.get('https://zenodo.org/api/records',params=dict(q=f'"{q}"',size=5),timeout=30,headers=UA).json()['hits']['hits']]) for q in (str(S),'233190203')]
def ep():
    b=epoch([S],'EPOCH_PHOTOMETRY');open('ep.zip','wb').write(b);return len(b),b[:300]
from concurrent.futures import as_completed
with ThreadPoolExecutor(6) as e:
    F={e.submit(f):f.__name__ for f in (pos,li,ztf,tx,zen,ep)}
    for f in as_completed(F):
        k=F[f]
        try: print('##',k,f.result(timeout=85),flush=True)
        except Exception as x: print('##',k,'FAILED',repr(x)[-200:],flush=True)
