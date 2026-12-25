import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12'); from tools import *
from astropy.io import ascii
r=pd.concat([pd.read_csv('u2.csv'),pd.read_csv('d2.csv')]).set_index('source_id')
for i in map(int,sys.argv[1:]):
    x=r.loc[i]
    try:
        d=tap('irsa',f"select mjd,w1mpro,w1sigmpro,w2mpro,w2sigmpro,qual_frame,cc_flags from neowiser_p1bs_psd where 1=contains(point('ICRS',ra,dec),circle('ICRS',{x.ra},{x.dec},0.0008))",budget_s=50)
        d['e']=(d.mjd/20).round(); g=d.groupby((d.mjd.sort_values().diff()>20).cumsum()).agg(mjd=('mjd','median'),w1=('w1mpro','median'),w2=('w2mpro','median'),n=('w1mpro','size'),s=('w1mpro','std'))
        d.to_csv(f'neowise_{i}.csv',index=False)
        print(i,x.G,'dip',x.mjd0,x.mjd1); print(' '.join(f"{a.mjd:.0f}:{a.w1:.3f}/{a.w2:.3f}({a.s/a.n**.5:.3f})" for a in g.itertuples()),flush=True)
    except Exception as e: print(i,'FAIL',str(e)[:100],flush=True)
    try:
        t=tap('irsa',f"select j_m,h_m,k_m,w1mpro,w2mpro,w3mpro,w4mpro,w3snr,w4snr,ext_flg from allwise_p3as_psd where 1=contains(point('ICRS',ra,dec),circle('ICRS',{x.ra},{x.dec},0.0008))".replace('j_m,h_m,k_m','j_m_2mass,h_m_2mass,k_m_2mass'),budget_s=40); print('  AW',t.head(1).values.tolist(),flush=True)
    except Exception as e: print(i,'AW FAIL',str(e)[:100],flush=True)
