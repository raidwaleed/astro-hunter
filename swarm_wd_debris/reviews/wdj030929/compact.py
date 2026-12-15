"""Keep the IMAGE, FLAGS, VARIANCE, ZODI, WAVE and the 9 nearest ePSF rows for reproducibility."""
import numpy as np,pandas as pd
from astropy.io import fits
from astropy.wcs import WCS
from pathlib import Path
import hashlib
out=Path('compact');out.mkdir(exist_ok=True)
rows=[]
for filename in pd.read_csv('frames.csv').filename:
    path=Path(filename)
    if not path.is_file() or path.stat().st_size%2880 or path.stat().st_size<3800000:continue
    with fits.open(path) as hd:
        u=hd['IMAGE'].header
        w=WCS(u).celestial
        x,y=w.world_to_pixel_values(47.37202426,-69.07423262)
        z=hd['EPSF'].data
        dx=x+1-u['CRPIX1W']-z['XCENTER']
        dy=y+1-u['CRPIX2W']-z['YCENTER']
        wanted=np.argsort(np.hypot(dx,dy))[:9]
        hd['EPSF'].data=z[wanted]
        hd.writeto(out/path.name,overwrite=True,checksum=True)
        rows.append([filename,hashlib.sha256(path.read_bytes()).hexdigest()])
pd.DataFrame(rows,columns=['filename','raw_SHA256']).to_csv('retrieved.csv',index=False)
print('Retrieval count',len(rows))

