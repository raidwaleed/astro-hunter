# pixel position of the 14.7" neighbour of TIC 346347677 in each target pixel file
import io,fetch,pandas as pd
from astropy.io import fits
from astropy.wcs import WCS
q=pd.read_csv('allspoc.csv')
for f in q[q.tic==346347677].file:
    h=fits.open(io.BytesIO(fetch.get(f.replace('_lc.fits','_tp.fits'))));w=WCS(h[2].header)
    print(f[18:23],'target',w.all_world2pix([[255.6424,-40.7576]],0)[0].round(2),'nb',w.all_world2pix([[255.6457,-40.7608]],0)[0].round(2))
