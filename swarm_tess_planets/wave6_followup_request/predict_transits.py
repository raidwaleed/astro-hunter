import numpy as np,warnings;warnings.filterwarnings('ignore')
from astropy.utils import iers;iers.conf.auto_download=False;iers.conf.iers_degraded_accuracy='warn'
from astropy.time import Time;from astropy.coordinates import *;import astropy.units as u,sys
P4,T4=float(sys.argv[1]),float(sys.argv[2])
sites={'Chile (Cerro Tololo)':(-30.169,-70.804,2200),'South Africa (Sutherland)':(-32.38,20.81,1800),'Australia (Siding Spring)':(-31.273,149.064,1165)}
C={'TIC 276217653':(224.434704804,-40.7054075555,-43.7427,-61.7773,3.2331740,3777.9576,1.4),'TIC 410308061':(299.02853425774,-54.7155789949,120.502,-145.793,P4,T4,.96)}
for n,(ra,de,pr,pd,P,T0,D) in C.items():
    c=SkyCoord((ra+pr/3.6e6*27.3/np.cos(np.radians(de)))*u.deg,(de+pd/3.6e6*27.3)*u.deg);print(n,'epoch 2027.3',c.to_string('hmsdms',precision=1))
    a,b=Time('2027-01-10').jd-2457000,Time('2027-10-15').jd-2457000;k=np.arange(np.ceil((a-T0)/P),(b-T0)/P);bj=T0+k*P
    out=[]
    for s,(la,lo,h) in sites.items():
        L=EarthLocation(lat=la*u.deg,lon=lo*u.deg,height=h*u.m);t=Time(bj+2457000,format='jd',scale='tdb',location=L);t=t-t.light_travel_time(c)
        ok=np.ones(len(t),bool)
        for d in(-D/2-.75,0,D/2+.75):
            q=t+d*u.hour;f=AltAz(obstime=q,location=L);ok&=(c.transform_to(f).alt.deg>30)&(get_sun(q).transform_to(f).alt.deg<-12)
        f=AltAz(obstime=t,location=L);al=c.transform_to(f).alt.deg;m=get_body('moon',t,L);sep=m.transform_to(f).separation(c.transform_to(f)).deg
        for i in np.where(ok)[0]:out.append((t[i].utc.jd,t[i].utc.iso[:16],s,al[i],sep[i],bj[i]))
        print('  ',s,ok.sum(),'full transits; first',t[np.where(ok)[0][0]].utc.iso[:10] if ok.any() else None,'last',t[np.where(ok)[0][-1]].utc.iso[:10] if ok.any() else None)
    out.sort();import csv;csv.writer(open('vis_%s.csv'%n[4:],'w')).writerows([('jd_utc','mid_transit_utc','site','altitude_deg','moon_separation_deg','btjd_tdb')]+[('%.5f'%o[0],o[1],o[2],round(o[3]),round(o[4]),'%.4f'%o[5]) for o in out])
    for s in sites:
        for o in [o for o in out if o[2]==s][:5]:print('    ',o[1],o[2],'alt %.0f moon %.0f'%(o[3],o[4]))
