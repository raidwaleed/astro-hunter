import numpy as np,warnings;warnings.filterwarnings('ignore')
from astropy.utils import iers;iers.conf.auto_download=False;iers.conf.iers_degraded_accuracy='ignore'
from astropy.time import Time;from astropy.coordinates import SkyCoord,EarthLocation,AltAz,get_sun,get_body;import astropy.units as u
P,eP,T,eT,D=3.233195,7e-6,2461528.0590,.0045,1.4/24
c=SkyCoord(224.4347*u.deg,-40.7054*u.deg)
S={'La Silla':(-70.7345,-29.2567,2375),'Paranal':(-70.4042,-24.6272,2635)}
t0=Time('2026-12-23',scale='utc').jd;t1=Time('2027-09-01',scale='utc').jd
n=np.arange(np.ceil((t0-T)/P),(t1-T)/P)
bjd=T+n*P;sig=np.hypot(eT,n*eP)*1440
for k,(lo,la,h) in S.items():
    L=EarthLocation(lon=lo*u.deg,lat=la*u.deg,height=h*u.m);R=[]
    for i,b in enumerate(bjd):
        # BJD_TDB -> JD_UTC at the site
        t=Time(b,format='jd',scale='tdb',location=L);t=t-t.light_travel_time(c,'barycentric')
        w=t+np.array([-D/2-1/24,-D/2,0,D/2,D/2+1/24])*u.day   # transit with 1 h either side
        f=AltAz(obstime=w,location=L);a=c.transform_to(f).alt.deg;s=get_sun(w).transform_to(f).alt.deg
        if (a>30).all() and (s<-12).all():
            m=get_body('moon',t,L);sep=m.separation(SkyCoord(c.ra,c.dec)).deg;sun=get_sun(t);el=m.separation(SkyCoord(sun.ra,sun.dec)).deg;ill=(1-np.cos(np.radians(el)))/2
            R.append((t.utc.iso[:16],1/np.sin(np.radians(a[2])),a.min(),s.max(),ill,sep,sig[i]))
    print('==',k,len(R))
    for r in R:print('  mid %s UT  airmass %.2f  lowest alt %.0f  sun max %.0f  moon %.0f%% at %.0f deg  +-%.0f min'%(r[0],r[1],r[2],r[3],100*r[4],r[5],r[6]))
