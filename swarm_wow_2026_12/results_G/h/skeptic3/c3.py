import sys;sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
d=gaia("select source_id,ra,dec,phot_g_mean_mag as g,bp_rp from gaiadr4.gaia_source where 1=contains(point('ICRS',ra,dec),circle('ICRS',190.24826,-31.73811,4)) and phot_g_mean_mag between 6.3 and 8.7 order by phot_g_mean_mag",big=True)
d['sep']=np.hypot((d.ra-190.248)*np.cos(np.radians(31.7)),d.dec+31.738);d.to_csv('c_cmp.csv',index=False);print(len(d))
