import requests,sys,pandas as pd,io
sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
import os;os.environ['WOW_WORK']='/tmp/claude-0/s/552795760201/scratchpad/wow'
from tools import *
def show(tic,ra,dec):
    print('=====',tic,ra,dec)
    try:
        r=requests.get('https://www.aavso.org/vsx/index.php',params=dict(view='api.list',ra=ra,dec=dec,radius=0.02,format='json'),timeout=40);print('VSX',r.status_code,r.text[:500])
    except Exception as e: print('VSX FAILED',repr(e)[:150])
    for tab,c in (('pscomppars','pl_name,pl_orbper,pl_rade'),('toi','toi,tfopwg_disp,pl_orbper')):
        try: print(tab,tap('exoarchive',f"select {c},ra,dec from {tab} where ra between {ra-.02} and {ra+.02} and dec between {dec-.02} and {dec+.02}").to_dict('records'))
        except Exception as e: print(tab,'FAILED',repr(e)[:200])
    g=None
    try:
        g=gaia(f"select source_id,ra,dec,phot_g_mean_mag,bp_rp,parallax,pmra,pmdec,ruwe,radial_velocity,radial_velocity_error,rv_amplitude_robust,rv_chisq_pvalue,rv_nb_transits,non_single_star from gaiadr3.gaia_source where 1=contains(point(ra,dec),circle({ra},{dec},{60/3600.})) and phot_g_mean_mag<19"); g['sep']=3600*np.hypot((g.ra-ra)*np.cos(np.radians(dec)),g.dec-dec);print(g.sort_values('phot_g_mean_mag').head(9).round(4).to_string())
    except Exception as e: print('GAIA FAILED',repr(e)[:300])
    if g is None: return
    try:
        i3=int(g[g.sep<6].sort_values('phot_g_mean_mag').source_id.iloc[0]); n=gaia(f"select * from gaiadr4.dr3_neighbourhood where dr3_source_id={i3}"); i4=int(n[[c for c in n.columns if c!='dr3_source_id' and 'source_id' in c][0]].iloc[0]); print('DR3',i3,'DR4',i4)
        print('claims',str(claims(ra,dec,i4,[f'TIC {tic}']))[:3500])
    except Exception as e: print('claims FAILED',repr(e)[:300])
if __name__=='__main__':
    d=pd.concat([pd.read_csv(f) for f in ('tic_bright.csv','tic_bright2.csv') if os.path.exists(f)]).drop_duplicates('tic').set_index('tic')
    for t in map(int,sys.argv[1:]): show(t,d.ra[t],d.dec[t])
