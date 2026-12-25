import pandas as pd,numpy as np
from astropy.time import Time;from astropy.coordinates import SkyCoord,EarthLocation;import astropy.units as u
for t,P0,T0,ra,de in((275414495,.270069,2797.34831,323.966815,37.239338),(138440897,.260848,1842.70868,93.888674,83.019524)):
    try:d=pd.read_csv(f'dl/ztf_{t}.csv')
    except Exception as e:print(t,'FAIL',e);continue
    if not len(d):print(t,'no rows');continue
    d=d[d.catflags==0];d['m']=d.mag-d.groupby('oid').mag.transform('median');s=d.groupby('oid').m.transform(lambda x:1.4826*np.median(abs(x)));d=d[abs(d.m)<np.maximum(6*s,.08)]
    d['s']=np.maximum(s,.004);loc=EarthLocation.of_site('Palomar') if 0 else EarthLocation.from_geodetic(-116.86,33.36,1700)
    tm=Time(d.hjd.values,format='jd',scale='utc');T=d.hjd.values+69/86400-2457000
    print(t,len(d),d.groupby('filtercode').s.median().to_dict(),'span',T.min(),T.max())
    x=np.cos(4*np.pi*0);w=1/d.s.values**2;m=d.m.values
    best=[];g=np.arange(P0*(1-6e-5),P0*(1+6e-5),P0*P0*0.004/4000)
    for p in g:
        ph=((T-T0)/p+.5)%1-.5;i=abs(ph*p*1440)<5;W=w[i].sum();best.append((m[i]*w[i]).sum()/np.sqrt(W) if i.sum()>5 else 0)
    best=np.array(best);j=best.argmax();p=g[j];ph=((T-T0)/p+.5)%1-.5;i=abs(ph*p*1440)<5
    print('  best P %.7f SNR %.1f nin %d depth %.4f mag; flipped best %.1f; ntrial %d'%(p,best[j],i.sum(),(m[i]*w[i]).sum()/w[i].sum(),-best.min(),len(g)))
