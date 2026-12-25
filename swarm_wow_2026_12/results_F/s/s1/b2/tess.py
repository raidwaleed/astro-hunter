import requests,io,zipfile,sys,numpy as np
from astropy.io import fits
from astropy.wcs import WCS
ra,dec=89.8543,-43.5119
print(requests.get(f'https://mast.stsci.edu/tesscut/api/v0.1/sector?ra={ra}&dec={dec}',timeout=40).text[:900])
for s in (5,6,7,32,33):
    try:
        r=requests.get(f'https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra={ra}&dec={dec}&x=71&y=71&units=px&sector={s}',timeout=300);z=zipfile.ZipFile(io.BytesIO(r.content))
        h=fits.open(io.BytesIO(z.read(z.namelist()[0])),memmap=False);d=h[1].data;q=d['QUALITY'];t=d['TIME'];ok=((q&0b1000000010111111)==0)&np.isfinite(t)
        F=d['FLUX'][ok];t=t[ok];b=np.floor(t*4);ub=np.unique(b);C=np.array([np.nanmedian(F[b==k],0) for k in ub],'f4');T=np.array([t[b==k].mean() for k in ub])
        w=WCS(h[2].header);open(f't{s}.hdr','w').write(h[2].header.tostring(sep='\n'))
        np.savez_compressed(f't{s}.npz',t=T,f=C,hdr=h[2].header.tostring(sep='\n'),cam=h[1].header.get('CAMERA',0),ccd=h[1].header.get('CCD',0),full_t=t,tar=np.nansum(F[:,34:37,34:37],(1,2)));print(s,C.shape,h[0].header.get('CAMERA'),h[0].header.get('CCD'),flush=True)
    except Exception as e: print(s,'FAIL',repr(e)[:200],flush=True)
