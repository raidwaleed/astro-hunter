import numpy as np
from astropy.time import Time; from astropy.coordinates import SkyCoord,EarthLocation; import astropy.units as u
from astropy.io import fits
def bj(mjdutc,ra,de,lon,lat,h):
    t=Time(mjdutc,format='mjd',scale='utc',location=EarthLocation.from_geodetic(lon,lat,h)); return (t.tdb+t.light_travel_time(SkyCoord(ra*u.deg,de*u.deg))).jd-2457000
P,T0=.2608474,2602.81952
for a,e in((4675122760,1200),(4675124119,1201),(4675125475,1502)):
    m=(a+e/2-33)/86400; b=bj(m,93.88867,83.01952,-105.82,32.78,2788); x=(b-T0)/P; print('C SDSS mid MJD %.4f phase %.3f +- %.3f'%(m,x%1,abs(x)*1.5e-7/P), '-sin=%.2f'%-np.sin(2*np.pi*x))
h=fits.open('mrsB.fits.gz')
P,T0=.2700685,2852.17222
for x in h:
    if x.name.startswith('R-'): 
        m=int(x.header['LMJM'])/1440-8/24; b=bj(m+10/1440,323.96681,37.23934,117.57,40.39,960); p=(b-T0)/P; print('B',x.name,m,'phase %.3f'%(p%1))
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
f,ax=plt.subplots(4,1,figsize=(13,15))
q=h['COADD_R'].data;w=q['WAVELENGTH'][0]/1.000276;fl=q['FLUX'][0];ax[0].plot(w,fl,lw=.6);ax[0].set_ylim(np.percentile(fl,.5)*.9,np.percentile(fl,99.8)*1.1);ax[0].set_title('B LAMOST MRS red')
q=h['COADD_B'].data;w=q['WAVELENGTH'][0]/1.000276;fl=q['FLUX'][0];ax[1].plot(w,fl,lw=.6);ax[1].set_ylim(np.percentile(fl,.5)*.9,np.percentile(fl,99.8)*1.1)
d=fits.open('sdC.fits')[1].data;w=10**d['loglam']/1.000277;ax[2].plot(w,d['flux'],lw=.6);ax[2].set_xlim(3800,5100);ax[2].set_title('C SDSS')
d=fits.open('lrsA.fits.gz')[1].data;ax[3].plot(d['WAVELENGTH'][0],d['FLUX'][0],lw=.6);ax[3].set_title('A LAMOST LRS');plt.tight_layout();plt.savefig('sp.png',dpi=70)
