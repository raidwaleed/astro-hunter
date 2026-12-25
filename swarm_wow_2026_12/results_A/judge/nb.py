import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
for nm,ra,dec in (('401',191.841854,-32.139301),('253',194.754610,-56.163730)):
    d=gaia(f"select source_id,ra,dec,phot_g_mean_mag as gmag,bp_rp,ruwe,phot_variable_flag as vf from gaiadr4.gaia_source where 1=contains(point('ICRS',ra,dec),circle('ICRS',{ra},{dec},0.3)) and phot_g_mean_mag between 13 and 15.3 and ruwe<1.4")
    d['r']=np.hypot((d.ra-ra)*np.cos(np.radians(dec)),d.dec-dec)*3600; d=d.sort_values('r'); d.to_csv(f'nb_{nm}.csv',index=False); print(nm,len(d)); print(d.head(4).to_string())
