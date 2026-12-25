import pandas as pd,sys,numpy as np
v=pd.read_pickle('cand_visits2.pkl'); g=pd.read_csv('g4.csv').set_index('source_id'); c=pd.read_csv('cj.csv').set_index('sdss_id')
for i in map(int,sys.argv[1:]):
    r=c.loc[i]; q=g.loc[int(r.gaia_dr3_source_id)] if int(r.gaia_dr3_source_id) in g.index else g.iloc[(abs(g.ra-r.ra)+abs(g.dec-r.dec)).argmin()]
    print(f"\n{i} DR4 {int(r.dr4_source_id)} {r.ra:.5f} {r.dec:.5f} G{r.g_mag:.2f} T{r['T']:.0f} R{r.R:.1f} m2 {r.m2min:.2f} | Gaia RV {q.radial_velocity:.1f}+-{q.radial_velocity_error:.1f} n{q.rv_nb_transits} gof {q.rv_renormalised_gof} vb {q.vbroad} ruwe {q.ruwe:.2f}")
    print(v[v.sdss_id==i][['mjd','fieldid','telescope','tai_beg','n_exp','snr','v','s','bn_v_r','bteff','blogg','xcsao_rxc','med','nf','nbig','spec_file']].round(2).to_string(index=False))
