import pandas as pd,numpy as np,os
from astropy.time import Time; from astropy.coordinates import SkyCoord,EarthLocation; import astropy.units as u
rng=np.random.default_rng(0)
for n,P,T0,ra,de in(('B',.2700685,2852.17222,323.96681,37.23934),('C',.2608474,2602.81952,93.88867,83.01952)):
    if not os.path.exists(f'ztf{n}.csv'): print(n,'no file');continue
    d=pd.read_csv(f'ztf{n}.csv'); d=d[(d.catflags==0)]; m=d.mag-d.groupby('oid').mag.transform('median'); s=d.groupby('oid').mag.transform(lambda x:1.48*np.median(abs(x-np.median(x)))); k=abs(m)<np.maximum(5*s,.05); d,m,s=d[k],m[k].values,s[k].values
    t=Time(d.mjd.values+15/86400,format='mjd',scale='utc',location=EarthLocation.from_geodetic(-116.86,33.36,1700)); t=(t.tdb+t.light_travel_time(SkyCoord(ra*u.deg,de*u.deg))).jd-2457000
    def st(p,q=0,mm=m):
        x=(((t-T0)/p-q+.5)%1-.5)*p*1440; i=abs(x)<5; w=1/s[i]**2; return np.sum(mm[i]*w)/w.sum()*1e3,1/np.sqrt(w.sum())*1e3,i.sum()
    print(n,len(m),'sd mmag',np.median(s)*1e3,d.filtercode.value_counts().to_dict(),'primary (mmag,err,n)',np.round(st(P),2),'secondary',np.round(st(P,.5),2)); z=[st(P,q)[0]/st(P,q)[1] for q in np.linspace(.06,.44,20)]; print('  null phases SNR max',np.round(max(z),2),'sd',np.round(np.std(z),2)); print('  shift P by +-1.5e-7:',[np.round(st(P+x)[0]/st(P+x)[1],1) for x in np.linspace(-1.5e-7,1.5e-7,7)])
