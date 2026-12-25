import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
from astropy.coordinates import SkyCoord,search_around_sky
import astropy.units as u
d=gaia("select a.name,a.source_id,s.ra,s.dec,s.phot_g_mean_mag from gaiadr4.science_alerts a join gaiadr4.gaia_source s on a.source_id=s.source_id",big=True)
print(len(d));d.to_csv('gaia_alerts.csv',index=False)
l=pd.read_csv('lenses.csv',low_memory=False);c=SkyCoord(d.ra.values*u.deg,d.dec.values*u.deg)
for sh in (0,1/60):
    i,j,s,_=search_around_sky(c,SkyCoord(l.ra.values*u.deg,(l.dec.values+sh)*u.deg),5*u.arcsec);print(sh,len(i))
    m=d.iloc[i].reset_index(drop=True);m['sep']=s.arcsec
    for k in ['name','z','typ','grade','ref']: m['l_'+k]=l.iloc[j][k].astype(str).str[:30].values
    print(m.to_string())
