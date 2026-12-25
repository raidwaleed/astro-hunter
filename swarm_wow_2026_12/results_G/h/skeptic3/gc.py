import sys;sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
for ra,de,n in ((163.66883,-41.74887,'A'),(295.34676,38.45795,'B'),(190.24826,-31.73811,'C'),(80.04421,-50.61488,'D')):
    d=gaia(f"select source_id,ra,dec,parallax,pmra,pmdec,phot_g_mean_mag as g,bp_rp from gaiadr4.gaia_source where 1=contains(point('ICRS',ra,dec),circle('ICRS',{ra},{de},{90/3600})) order by phot_g_mean_mag")
    d['sep']=np.hypot((d.ra-ra)*np.cos(np.radians(de)),d.dec-de)*3600
    d.to_csv(f'nb_{n}.csv');print(n);print(d.drop(columns=['ra','dec']).head(14).to_string())
