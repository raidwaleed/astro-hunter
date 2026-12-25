# data for the page: one value set per sky cell (Mollweide, Galactic coordinates) and candidate positions
import numpy as np,json
from scipy.ndimage import gaussian_filter
from astropy_healpix import HEALPix
from astropy.coordinates import SkyCoord
import astropy.units as u
z=np.load('sky/cells.npz');E=np.load('sky/adj.npz')['E'];K=z['cool'];O=z['ours'];g=z['km'];ns=z['ns']
H=HEALPix(nside=16,order='nested',frame='icrs');c=H.healpix_to_skycoord(np.arange(3072));x=c.cartesian.xyz.value.T
# smooth over ~8 deg so single cells with 0 or 1 candidates do not dominate
d=np.degrees(np.arccos(np.clip(x@x.T,-1,1)));W=np.exp(-.5*(d/6)**2)*(d<18)
r=(W@K)/(W@E); print('smoothed ratio pct',np.percentile(r,[1,10,50,90,99]).round(2))
# regular grid in Galactic coordinates for drawing
L,B=np.meshgrid(np.arange(-178,180,4),np.arange(-88,90,4));s=SkyCoord(l=L.ravel()*u.deg,b=B.ravel()*u.deg,frame='galactic').icrs
i=H.lonlat_to_healpix(s.ra,s.dec)
out=dict(l=L[0].tolist(),b=B[:,0].tolist(),ratio=[round(float(v),2) for v in r[i]],ours=[int(v>0) for v in O[i]],sect=[int(v) for v in ns[i]],dw=[int(v) for v in g[i]])
l=z['l'];b=z['b'];w=(l>=260)&(l<300)&(abs(b)<15); print('region known/expected',K[w].sum(),E[w].sum().round(1),g[w].sum())
json.dump(out,open('sky/page.json','w'),separators=(',',':')); import os; print(os.path.getsize('sky/page.json'))
for n,l0,b0 in (('Cen',310,8),('Sco',345,5),('Sgr',10,-5),('Car',287,-5),('Vel',268,0),('Cyg',80,0),('Leo',220,60),('NGP',0,85)):
    k=H.lonlat_to_healpix(*(lambda q:(q.ra,q.dec))(SkyCoord(l=l0*u.deg,b=b0*u.deg,frame='galactic').icrs)); print(n,r[k].round(2),ns[k])
