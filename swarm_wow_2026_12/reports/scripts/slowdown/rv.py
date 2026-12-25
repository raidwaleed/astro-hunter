# orbital velocities and line strengths against orbital phase from the public X-shooter spectra
import glob,numpy as np
from astropy.io import fits; from astropy.time import Time; from astropy.coordinates import SkyCoord,EarthLocation; from scipy.optimize import curve_fit
co=SkyCoord(302.899379,-2.227928,unit='deg'); loc=EarthLocation.from_geodetic(-70.4045,-24.6272,2635); T0=float(np.load('pd.npz')['T0']); Po=.15559795347
R=[]
for f in sorted(glob.glob('../xsh/d/*.fits')):
    h=fits.open(f); H=h[0].header; w=h[1].data['WAVE'][0]*10; y=h[1].data['FLUX'][0]; ex=H.get('EXPTIME'); 
    T=Time(H['MJD-OBS']+ex/2/86400,format='mjd',scale='utc',location=loc); t=(T.tdb+T.light_travel_time(co,ephemeris='builtin')).mjd; bc=co.radial_velocity_correction('barycentric',obstime=T).to_value('km/s'); vis=w[0]>5000
    if (w[-1]<4500): continue
    line=6562.79 if vis else 4861.35
    v=(w/line-1)*299792.458*(1)+bc; k=abs(v)<1500; c=np.median(y[(abs(v)>1500)&(abs(v)<3000)]); g=lambda v,a,m,s:a*np.exp(-.5*((v-m)/s)**2)
    p,cv=curve_fit(g,v[k],y[k]-c,(np.nanmax(y[k]-c),0,200)); cen=((y[k]-c)*v[k]).sum()/(y[k]-c).sum()
    R.append((vis,t,(t-T0)/Po%1,p[1],np.sqrt(cv[1,1]),2.355*abs(p[2]),p[0]*abs(p[2]),c,cen,H['HIERARCH ESO OBS NAME'] if 'HIERARCH ESO OBS NAME' in H else '',ex))
for vis in (True,False):
    q=sorted([r for r in R if r[0]==vis],key=lambda r:r[2]); print('Halpha' if vis else 'Hbeta','phase  v  err  FWHM  strength cont'); 
    for r in q: print('  %.3f %7.1f %5.1f %5.0f %8.2e %8.2e'%r[2:8])
    ph=np.array([r[2] for r in q]); v=np.array([r[3] for r in q]); A=np.array([np.ones(len(ph)),np.sin(2*np.pi*ph),np.cos(2*np.pi*ph)]).T; a,res,*_=np.linalg.lstsq(A,v,rcond=None); print('  K=%.0f km/s gamma=%.0f rms=%.1f; phase of blue-to-red crossing %.3f'%(np.hypot(a[1],a[2]),a[0],np.std(v-A@a),(-np.arctan2(a[2],a[1])/2/np.pi)%1))
    s=np.array([r[6] for r in q]); b=np.linalg.lstsq(A,s,rcond=None)[0]; print('  line strength brightest at phase %.3f, semi-amplitude %.0f%%'%(np.arctan2(b[1],b[2])/2/np.pi%1,100*np.hypot(b[1],b[2])/b[0]))
