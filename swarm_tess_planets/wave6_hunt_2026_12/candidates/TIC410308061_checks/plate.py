import numpy as np,warnings;warnings.filterwarnings('ignore')
from astropy.io import fits;from astropy.wcs import WCS;import pixels
from scipy.ndimage import map_coordinates
h=fits.open('dss_poss2ukstu_blue.fits')[0];x=h.data.astype(float);w=WCS(h.header);bg=np.median(x);sd=1.4826*np.median(abs(x-bg))
yy,xx=np.mgrid[:x.shape[0],:x.shape[1]];dt=1976.5-2016;px=60*2/x.shape[0]
g=pixels.gaia_cone(299.0285,-54.7157,58)
def m(ra,de):
    X,Y=w.all_world2pix([[ra,de]],0)[0];k=np.hypot(xx-X,yy-Y)<1.5;return X,Y,(x[k].mean()-bg)/sd if k.any() else np.nan
print('bg',bg,'sd',sd,'"/pix',px)
for s in g.sort_values('phot_g_mean_mag').itertuples():
    if s.phot_g_mean_mag>20.6:continue
    a=m(s.ra+np.nan_to_num(s.pmra)*dt/3.6e6/np.cos(np.radians(s.dec)),s.dec+np.nan_to_num(s.pmdec)*dt/3.6e6);print('G %.1f bp-rp %.2f: %.1f sd'%(s.phot_g_mean_mag,g.loc[s.Index,'BP-RP'],a[2]))
X,Y,v=m(299.0285,-54.7157);x0,y0=w.all_world2pix([[299.02842+114*dt/3.6e6/np.cos(np.radians(54.7157)),-54.71577-142*dt/3.6e6]],0)[0]
d=np.hypot(X-x0,Y-y0);an=np.radians(np.arange(0,360,15));r=(map_coordinates(x,[y0+d*np.sin(an),x0+d*np.cos(an)],order=1)-bg)/sd
print('today spot %.1f sd at %.1f" from the 1976 image; ring at that distance median %.1f, all'%(v,d*px,np.median(r)),r.round(1))
