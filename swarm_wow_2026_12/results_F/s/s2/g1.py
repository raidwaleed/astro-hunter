import sys;sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
d=gaia("select source_id,ra,dec,parallax,parallax_error,pmra,pmdec,phot_g_mean_mag as g,bp_rp,ruwe,phot_g_mean_flux_over_error as sn,phot_g_n_obs as n from gaiadr4.gaia_source where phot_g_mean_mag between 13.6 and 14.7 and bp_rp<-0.25 and dec>-35",big=True)
d.to_csv('blue.csv',index=False);print(len(d))
for i in (1734533812483812736,6033785806546839936,5698817012142459136):
    print(gaia(f"select source_id,ra,dec,parallax,parallax_error,pmra,pmdec,phot_g_mean_mag as g,phot_bp_mean_mag as bp,phot_rp_mean_mag as rp,bp_rp,ruwe,phot_g_mean_flux_over_error as sn from gaiadr4.gaia_source where source_id={i}").T.to_string(),flush=True)
for n,ra,dec in [('sdB',313.25433,4.17639),('K216',251.20439,-28.06797),('I08',120.66962,-24.0785)]:
    q=gaia(f"select source_id,ra,dec,phot_g_mean_mag as g,bp_rp,distance(point({ra},{dec}),point(ra,dec))*3600 as r from gaiadr4.gaia_source where 1=contains(point(ra,dec),circle({ra},{dec},0.025)) and phot_g_mean_mag<17.5 order by r")
    print(n);print(q.to_string(),flush=True)
